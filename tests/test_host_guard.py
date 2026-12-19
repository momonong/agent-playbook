from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

if sys.platform == "linux":
    from scripts import host_guard as guard


@unittest.skipUnless(sys.platform == "linux", "Linux coretemp and systemd")
class HostGuardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.chip = self.root / "class/hwmon/hwmon9"
        self.chip.mkdir(parents=True)
        (self.chip / "name").write_text("coretemp\n")
        for n, label in enumerate(("Package id 0", "Core 0", "Core 1"), 1):
            (self.chip / f"temp{n}_label").write_text(label)
            (self.chip / f"temp{n}_input").write_text("50000")
        cpu = self.root / "devices/system/cpu/cpu0/thermal_throttle"
        cpu.mkdir(parents=True)
        self.counter = cpu / "package_throttle_count"
        self.counter.write_text("3753")
        (cpu / "core_throttle_count").write_text("0")
        self.sensors = guard.Sensors(self.root)
        self.state = self.root / "state"

    def test_new_throttle_or_hot_core_alone_trips_protection(self):
        sample = self.sensors.read()
        self.assertEqual(guard.action(sample, 3753, 0), "run")
        self.counter.write_text("3754")
        self.assertEqual(guard.action(self.sensors.read(), 3753, 0), "emergency")
        hot = self.chip / "temp3_input"
        for value, streak, want in [(79999, 4, "run"), (80000, 1, "run"),
                                    (80000, 3, "reduce"), (85000, 1, "cooling"),
                                    (94999, 1, "cooling"), (95000, 1, "emergency")]:
            hot.write_text(str(value))
            self.assertEqual(guard.action(self.sensors.read(), 3754, streak), want)

    def test_bad_or_disappearing_inputs_never_grant_admission(self):
        path = self.chip / "temp2_input"
        for bad in ("-1", "0", "garbage"):
            path.write_text(bad)
            with self.assertRaises(ValueError):
                self.sensors.read()
        path.unlink()
        with self.assertRaises(OSError):
            self.sensors.read()
        with self.assertRaises(ValueError):
            guard.Sensors(self.state)

    def test_busy_host_and_temperature_spike_reset_continuous_cooldown(self):
        gate = guard.Admission(cooling=True)
        self.assertFalse(gate.ready(69000, 0.2, 0))
        self.assertFalse(gate.ready(70000, 0.2, 29))
        self.assertFalse(gate.ready(60000, 0.2, 30))
        self.assertFalse(gate.ready(60000, 0.2, 59))
        self.assertTrue(gate.ready(60000, 0.2, 60))
        self.assertFalse(guard.Admission().ready(50000, 0.9, 0))
        self.assertTrue(guard.Admission().ready(69999, 0.1, 0))
        self.assertFalse(guard.Admission().ready(70000, 0.1, 0))

    def test_lock_contention_across_directories_and_release(self):
        self.state.mkdir()
        command = [sys.executable, "-c",
                   "import sys;sys.path.insert(0,sys.argv[1]);from scripts.host_guard import lock;"
                   "from pathlib import Path;import time;"
                   "handle=lock(Path(sys.argv[2]),time.monotonic());handle.close()",
                   str(Path(__file__).resolve().parents[1]), str(self.state)]
        with guard.lock(self.state, 0):
            busy = subprocess.run(command, cwd=self.root, capture_output=True, timeout=3)
            self.assertNotEqual(busy.returncode, 0)
            self.assertIn(b"TimeoutError", busy.stderr)
        subprocess.run(command, cwd=self.root, check=True, timeout=3)

    def test_quota_must_be_effective_before_exec(self):
        path = self.root / "cpu.max"
        for invalid in ("max 100000", "300000 100000", "0 0"):
            path.write_text(invalid)
            with self.assertRaises(ValueError):
                guard.verify_quota(self.root, 2)
        path.write_text("200000 100000")
        guard.verify_quota(self.root, 2)
        with self.assertRaises(ValueError):
            guard.verify_quota(self.root, 1)

    def test_preflight_latches_until_matching_ack_even_after_cooling(self):
        (self.chip / "temp1_input").write_text("95000")
        self.state.mkdir()
        with self.assertRaises(guard.Hold):
            guard.admit(self.state, self.sensors, 0)
        state = guard.load(self.state)
        self.assertEqual(state["status"], "emergency")
        (self.chip / "temp1_input").write_text("46000")
        for ack in (None, "wrong"):
            with self.assertRaises(guard.Hold):
                guard.admit(self.state, self.sensors, 0, ack)
        self.assertEqual(guard.load(self.state), state)
        with self.assertRaises(TimeoutError):
            guard.admit(self.state, self.sensors, 0, state["event"])

    def test_hot_85_stays_in_cooling_across_commands(self):
        self.state.mkdir()
        (self.chip / "temp1_input").write_text("85000")
        with self.assertRaises(TimeoutError):
            guard.admit(self.state, self.sensors, 0)
        self.assertEqual(guard.load(self.state)["status"], "cooling")
        (self.chip / "temp1_input").write_text("45000")
        with self.assertRaises(TimeoutError):
            guard.admit(self.state, self.sensors, 0)

    def test_corrupted_state_is_not_treated_as_idle(self):
        self.state.mkdir()
        for data in ("broken", "{}", '{"status": "oops"}'):
            (self.state / "state.json").write_text(data)
            with self.assertRaises(ValueError):
                guard.load(self.state)

    def test_sustained_heat_reduces_once_then_stops_without_restart(self):
        self.state.mkdir()
        self.assertEqual(self.simulate([81, 81, 60, 80, 81, 84, 83, 85]), 75)
        self.assertEqual(self.reductions, [6])
        self.assertEqual(guard.load(self.state)["status"], "cooling")
        self.assertEqual(guard.load(self.state)["peak_mC"], 85000)

    def test_short_task_cannot_hide_a_final_trip_or_a_child_failure(self):
        self.state.mkdir()
        self.assertEqual(self.simulate([95], exit_code=0), 78)
        self.assertEqual(guard.load(self.state)["status"], "emergency")
        self.assertEqual(self.simulate([50], exit_code=17), 17)
        self.assertNotIn("PRIVATE_ARGUMENT", (self.state / "events.jsonl").read_text())

    def test_interrupted_job_requires_review_before_reuse(self):
        self.state.mkdir()
        guard.record(self.state, "running", self.sensors.read())
        with self.assertRaises(guard.Hold):
            guard.admit(self.state, self.sensors, 0)

    @patch("os.getloadavg", return_value=(0.0, 0.0, 0.0))
    def test_status_distinguishes_active_lock_from_lost_owner_without_writes(self, load):
        self.assertEqual(guard.status(self.state, self.sensors)["gate"], "available")
        self.assertFalse(self.state.exists())
        self.state.mkdir()
        with guard.lock(self.state, 0):
            guard.record(self.state, "running", self.sensors.read())
            self.assertEqual(guard.status(self.state, self.sensors)["gate"], "busy")
        self.assertEqual(guard.status(self.state, self.sensors)["gate"], "hold")
        guard.record(self.state, "idle", self.sensors.read())
        self.counter.write_text("3754")
        self.assertEqual(guard.status(self.state, self.sensors)["gate"], "hold")

    def test_cannot_acknowledge_an_existing_scope(self):
        self.state.mkdir()
        record = guard.record(self.state, "running", self.sensors.read(), unit="owned")
        with patch.object(guard, "populated", return_value=True):
            with self.assertRaises(guard.Hold):
                guard.admit(self.state, self.sensors, 0, record["event"])

    def test_ack_is_bound_to_event_and_requires_full_cooldown(self):
        self.state.mkdir()
        state = guard.record(self.state, "emergency", self.sensors.read())
        with patch("time.monotonic", side_effect=[0, 0, 29, 29, 30]), \
                patch("time.sleep") as sleep, patch.object(guard, "load_ratio", return_value=0):
            sample = guard.admit(self.state, self.sensors, 60, state["event"])
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(sample.count, 3753)

    def test_new_throttle_between_runs_blocks_next_job(self):
        self.state.mkdir()
        guard.record(self.state, "idle", self.sensors.read())
        self.counter.write_text("3754")
        with self.assertRaises(guard.Hold):
            guard.admit(self.state, self.sensors, 0)
        self.assertEqual(guard.load(self.state)["status"], "emergency")

    def test_android_vms_are_distinguished_from_docker(self):
        vm = self.root / "123"
        vm.mkdir()
        (vm / "comm").write_text("qemu-system-x86\n")
        cmd = vm / "cmdline"
        cmd.write_bytes(b"qemu-system-x86_64\0-kernel\0linuxkit\0")
        self.assertFalse(guard.android_active(self.root))
        cmd.write_bytes(b"/sdk/emulator/qemu/linux-x86_64/qemu-system-x86_64\0-avd\0Quest\0")
        self.assertTrue(guard.android_active(self.root))
        self.state.mkdir()
        with patch.object(guard, "android_active", return_value=True):
            with self.assertRaises(TimeoutError):
                guard.admit(self.state, self.sensors, 0, check_android=True)

    def test_time_budget_and_signals_return_failure_after_cleanup(self):
        self.state.mkdir()
        with patch("time.monotonic", side_effect=[0, 60, 61]):
            self.assertEqual(self.simulate([55]), 124)
        self.assertEqual(self.simulate([51], exit_code=-15), 143)

    def test_sensor_failure_cleans_up_and_holds(self):
        self.state.mkdir()
        with self.assertRaises(OSError):
            self.simulate([None])
        self.assertEqual(guard.load(self.state)["status"], "emergency")
        self.assertTrue(self.closed)

    def simulate(self, temperatures, exit_code=None):
        case = self
        case.reductions = []
        case.closed = False
        case.index = 0

        class Task:
            unit = "test"

            def start(self, command, timeout):
                case.assertEqual(command, ["PRIVATE_ARGUMENT"])

            def reduce(self):
                case.reductions.append(case.index)

            def poll(self):
                return exit_code

            def close(self):
                case.closed = True

        class Feed:
            def read(self):
                temp = temperatures[case.index]
                case.index += 1
                if temp is None:
                    raise OSError("sensor disconnected")
                return guard.Sample(49000, temp * 1000, 3753)

        with patch("time.sleep", return_value=None):
            result = guard.supervise(self.state, Feed(), self.sensors.read(), Task(),
                                     ["PRIVATE_ARGUMENT"], "build", 60)
        self.assertTrue(case.closed)
        return result
