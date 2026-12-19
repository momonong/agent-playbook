"""Explicit Linux integration check on the approved 4090, using only sleeping tasks."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import host_guard as guard


def wait_until(condition, seconds=8):
    deadline = time.monotonic() + seconds
    while not condition():
        if time.monotonic() >= deadline:
            raise TimeoutError("scope failed to reach required state")
        time.sleep(0.1)


def check_trip(root, sensors, first):
    """Read actual limits inside the task, including a setsid child."""
    sample_file = root / "limits"
    command = ["/usr/bin/python3", "-I", "-c", """
import os, time, sys
from pathlib import Path
if os.fork() == 0:
    os.setsid()
    limit = Path("/sys/fs/cgroup" + Path("/proc/self/cgroup").read_text().strip()[3:]) / "cpu.max"
    with open(sys.argv[1], "w") as out:
        for _ in range(100):
            print(limit.read_text().strip(), file=out, flush=True)
            time.sleep(0.1)
else:
    time.sleep(12)
""", str(sample_file)]

    class Warm:
        readings = iter((80, 81, 82, 83, 85))

        def read(self):
            sample = sensors.read()
            return guard.Sample(sample.package, max(sample.hottest, next(self.readings) * 1000),
                                sample.count)

    scope = guard.Scope()
    code = guard.supervise(root, Warm(), first, scope, command, "test", 15)
    assert code == 75 and guard.load(root)["status"] == "cooling"
    limits = {int(n) / int(d) for n, d in
              (line.split() for line in sample_file.read_text().splitlines())}
    assert limits == {1, 2} and not guard.populated(scope.unit), limits
    print("Real CPU quota 2 -> 1; synthetic trip stopped whole scope, including setsid child")


def check_orphan(root, sensors, first):
    scope = guard.Scope()
    child = os.fork()
    if child == 0:
        try:
            guard.supervise(root, sensors, first, scope,
                            ["/usr/bin/python3", "-I", "-c",
                             "import sys,time,pathlib;pathlib.Path(sys.argv[1]).touch();time.sleep(15)",
                             str(root / "started")], "test", 20)
        finally:
            os._exit(1)
    try:
        wait_until(lambda: (root / "started").exists())
        os.kill(child, 9)
        _, status = os.waitpid(child, 0)
        assert os.waitstatus_to_exitcode(status) == -9
        wait_until(lambda: not guard.populated(scope.unit))
        assert guard.load(root)["status"] == "running"
        print("Lost supervisor: scope drained, durable hold retained")
    finally:
        if guard.populated(scope.unit):
            subprocess.run(["systemctl", "--user", "stop", scope.unit], check=True, timeout=8)


if __name__ == "__main__":
    sensors = guard.Sensors()
    for check in (check_orphan, check_trip):
        with tempfile.TemporaryDirectory() as state:
            root = Path(state)
            first = guard.admit(root, sensors, time.monotonic() + 120)
            check(root, sensors, first)
