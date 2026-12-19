#!/usr/bin/python3 -I
"""One heavy foreground job per Linux workstation account. See guides/engineering.md."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import pwd
import re
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass


class Hold(RuntimeError):
    """The operator must review a thermal trip or a lost supervisor."""


@dataclass(frozen=True)
class Sample:
    package: int
    hottest: int
    count: int


class Sensors:
    """4090 desktop: one Intel package. Require both DTS and throttle counters."""
    def __init__(self, root=Path("/sys")):
        chips = [p.parent for p in (root / "class/hwmon").glob("hwmon*/name")
                 if p.read_text().strip() == "coretemp"]
        if len(chips) != 1:
            raise ValueError("expected one coretemp chip")
        labels = {p.read_text().strip(): p.with_name(p.name.replace("_label", "_input"))
                  for p in chips[0].glob("temp*_label")}
        self.package = labels.get("Package id 0")
        self.cores = [p for label, p in labels.items() if label.startswith("Core ")]
        cpu = root / "devices/system/cpu"
        self.counters = [p / name for p in cpu.glob("cpu[0-9]*/thermal_throttle")
                         for name in ("core_throttle_count", "package_throttle_count")]
        if not self.package or not self.cores or not self.counters:
            raise ValueError("missing coretemp or thermal_throttle inputs")

    def read(self):
        temps = [int(p.read_text()) for p in [self.package, *self.cores]]
        counts = [int(p.read_text()) for p in self.counters]
        if min(temps) <= 0 or min(counts) < 0:
            raise ValueError("invalid thermal sample")
        return Sample(temps[0], max(temps), sum(counts))


def action(sample, previous_count, warm_samples):
    if sample.hottest >= 95000 or sample.count != previous_count:
        return "emergency"
    if sample.hottest >= 85000:
        return "cooling"
    if sample.hottest >= 80000 and warm_samples >= 3:
        return "reduce"
    return "run"


class Admission:
    def __init__(self, cooling=False):
        self.cooling = cooling
        self.since = None

    def ready(self, hottest, load_per_cpu, now):
        if hottest >= 70000 or load_per_cpu >= 0.75:
            self.since = None
            return False
        if self.since is None:
            self.since = now
        return not self.cooling or now - self.since >= 30


def pause(deadline):
    left = deadline - time.monotonic()
    if left <= 0:
        raise TimeoutError("busy or cooling; no job started")
    time.sleep(min(1, left))


def lock(root, deadline):
    handle = (root / "guard.lock").open("a")
    try:
        while True:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return handle
            except BlockingIOError:
                pause(deadline)
    except BaseException:
        handle.close()
        raise


def load(root):
    try:
        data = json.loads((root / "state.json").read_text())
    except FileNotFoundError:
        return {}
    if (not isinstance(data, dict) or data.get("status") not in
            ("idle", "running", "cooling", "emergency") or
            not isinstance(data.get("count"), int) or not data.get("boot") or
            not data.get("event")):
        raise ValueError("invalid guard state; inspect before running")
    return data


def boot_id():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def record(root, status, sample, **details):
    data = dict(status=status, boot=boot_id(), event=uuid.uuid4().hex[:12],
                timestamp=int(time.time()), count=sample.count,
                package_mC=sample.package, hottest_mC=sample.hottest, **details)
    line = json.dumps(data, ensure_ascii=False) + "\n"
    with tempfile.NamedTemporaryFile(dir=root, mode="w", delete=False) as tmp:
        tmp.write(line)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, root / "state.json")
    with (root / "events.jsonl").open("a") as log:
        log.write(line)
    return data


def load_ratio():
    return os.getloadavg()[0] / (os.cpu_count() or 1)


def status(root, sensors):
    busy = False
    try:
        with (root / "guard.lock").open("rb") as handle:
            fcntl.flock(handle, fcntl.LOCK_SH | fcntl.LOCK_NB)
    except BlockingIOError:
        busy = True
    except FileNotFoundError:
        pass
    state = load(root)
    sample = sensors.read()
    previous = state["count"] if state.get("boot") == boot_id() else sample.count
    if busy:
        gate = "busy"
    elif (state.get("status") in ("running", "emergency")
          or action(sample, previous, 0) == "emergency"):
        gate = "hold"
    elif state.get("status") == "cooling" or not Admission().ready(sample.hottest, load_ratio(), 0):
        gate = "waiting"
    else:
        gate = "available"
    return dict(gate=gate, last=state, package_mC=sample.package, hottest_mC=sample.hottest,
                count=sample.count, load1=os.getloadavg()[0])


def android_active(proc=Path("/proc")):
    # Docker Desktop also uses QEMU. Only inspect local emulator candidates.
    for p in proc.glob("[0-9]*"):
        try:
            if p.stat().st_uid != os.getuid():
                continue
            if not (p / "comm").read_bytes().startswith((b"qemu-system-", b"emulator")):
                continue
            args = (p / "cmdline").read_bytes().split(b"\0")
            if b"-avd" in args or b"/emulator/qemu/" in args[0]:
                return True
        except (FileNotFoundError, ProcessLookupError):
            continue  # exited while inspecting the snapshot
    return False


def admit(root, sensors, deadline, ack=None, *, check_android=False):
    state = load(root)
    held = state.get("status") in ("emergency", "running")
    if held and ack != state["event"]:
        raise Hold("manual review required; see playbook-heavy status")
    if ack is not None and not held:
        raise Hold("no matching event to acknowledge")
    if held and state.get("unit") and populated(state["unit"]):
        raise Hold("previous scope still active")
    gate = Admission(held or state.get("status") == "cooling")
    previous = state.get("count") if state.get("boot") == boot_id() else None
    while True:
        sample = sensors.read()
        level = action(sample, sample.count if previous is None else previous, 0)
        previous = sample.count
        if level == "emergency":
            record(root, "emergency", sample, reason="temperature or new throttling")
            raise Hold("thermal trip; see playbook-heavy status")
        if level == "cooling" and not gate.cooling:
            record(root, "cooling", sample, reason="hot before launch")
            gate.cooling = True
        if (gate.ready(sample.hottest, load_ratio(), time.monotonic())
                and not (check_android and android_active())):
            return sample
        pause(deadline)


def verify_quota(group, cores):
    limit, period = map(int, (group / "cpu.max").read_text().split())
    if not 0 < limit <= cores * period:
        raise ValueError("CPU quota was not applied")


def scope_path(unit):
    if not re.fullmatch(r"playbook-heavy-[a-f0-9]{32}\.scope", unit):
        raise ValueError("invalid scope name")
    uid = os.getuid()
    return (Path("/sys/fs/cgroup/user.slice") / f"user-{uid}.slice" /
            f"user@{uid}.service" / "app.slice" / unit)


def populated(unit):
    try:
        return "populated 1" in (scope_path(unit) / "cgroup.events").read_text()
    except FileNotFoundError:
        return False


def enter(unit, parent, command):
    """systemd-run --scope execs us in place, retaining cwd, environment and stdio."""
    import select

    group = scope_path(unit)
    actual = Path("/sys/fs/cgroup" + Path("/proc/self/cgroup").read_text().strip().removeprefix("0::"))
    if actual != group or os.getppid() != parent:
        raise ValueError("wrong supervisor or cgroup")
    verify_quota(group, 2)
    # A SIGKILL cannot be caught by the supervisor. Keep one small witness in
    # this scope to stop even detached descendants if its supervisor disappears.
    owner = os.pidfd_open(parent)
    if os.getppid() != parent:
        raise ValueError("supervisor exited during launch")
    if os.fork() == 0:
        with open(os.devnull, "r+b") as null:
            for fd in (0, 1, 2):
                os.dup2(null.fileno(), fd)
        select.select([owner], [], [])
        os.execv("/usr/bin/systemctl", ["systemctl", "--user", "--no-block", "stop", unit])
    os.close(owner)
    os.execvp(command[0], command)


class Scope:
    def __init__(self):
        self.unit = "playbook-heavy-" + uuid.uuid4().hex + ".scope"
        self.proc = None

    def start(self, command, timeout):
        self.proc = subprocess.Popen([
            "/usr/bin/systemd-run", "--user", "--quiet", "--scope", "--slice=app.slice",
            "--unit=" + self.unit, "--description=Playbook managed task",
            "-p", "CPUQuota=200%", "-p", "TimeoutStopSec=3s",
            "-p", f"RuntimeMaxSec={timeout + 10}s", "/usr/bin/python3", "-I",
            str(Path(__file__).resolve()), "_enter", self.unit, str(os.getpid()), *command,
        ], start_new_session=True)

    def poll(self):
        return self.proc.poll()

    def reduce(self):
        subprocess.run(["/usr/bin/systemctl", "--user", "set-property", "--runtime",
                        self.unit, "CPUQuota=100%"], check=True, timeout=3)
        verify_quota(scope_path(self.unit), 1)

    def close(self):
        if self.proc is None:
            return
        if not populated(self.unit) and self.proc.poll() is None:
            self.proc.terminate()  # launch cancelled before entering the scope
        if populated(self.unit):
            subprocess.run(["/usr/bin/systemctl", "--user", "stop", self.unit],
                           check=True, timeout=8)
        self.proc.wait(timeout=4)
        if populated(self.unit):
            raise RuntimeError("owned scope still populated")


def supervise(root, sensors, initial, task, command, kind, timeout):
    sample = initial
    peak = sample.hottest
    streak = 0
    quota = 2
    started = time.monotonic()
    info = dict(project=Path.cwd().name, kind=kind, unit=task.unit)
    record(root, "running", sample, quota=quota, **info)
    status, reason, code = "emergency", "supervision failure", 78
    try:
        task.start(command, timeout)
        while True:
            result = task.poll()
            sample = sensors.read()
            peak = max(peak, sample.hottest)
            streak = streak + 1 if sample.hottest >= 80000 else 0
            level = action(sample, initial.count, streak)
            if level in ("cooling", "emergency"):
                status, reason = level, "temperature or new throttling"
                code = 78 if level == "emergency" else 75
                break
            if result is not None:
                status, reason = "idle", "exited"
                code = result if result >= 0 else 128 - result
                break
            left = started + timeout - time.monotonic()
            if left <= 0:
                status, reason, code = "idle", "timeout", 124
                break
            if level == "reduce" and quota == 2:
                task.reduce()
                quota = 1
                record(root, "running", sample, quota=quota, reason="reduced", **info)
            time.sleep(min(1, left))
    except KeyboardInterrupt:
        status, reason, code = "idle", "interrupted", 130
    finally:
        # On cleanup failure leave the durable 'running' marker for review.
        task.close()
        record(root, status, sample, reason=reason, peak_mC=peak, quota=quota,
               elapsed_s=round(time.monotonic() - started, 2), exit_code=code, **info)
        print(f"playbook-heavy: {status}, {reason}, peak={peak/1000:g}°C, exit={code}",
              file=sys.stderr)
    return code


def interrupted(signum, frame):
    raise KeyboardInterrupt


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("status")
    ack = modes.add_parser("acknowledge", help="only after explicit operator approval")
    ack.add_argument("event")
    run = modes.add_parser("run")
    run.add_argument("--wait", type=int, default=120, help="max lock/admission wait in seconds")
    run.add_argument("--timeout", type=int, default=3600, help="task time budget in seconds")
    run.add_argument("kind", choices=("build", "browser", "emulator", "render", "compute", "test"))
    run.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if args.mode == "run":
        if not args.command or not 0 <= args.wait <= 900 or not 1 <= args.timeout <= 86400:
            parser.error("require command, 0..900s wait and 1..86400s timeout")
    return args


def main(argv):
    if argv and argv[0] == "_enter":
        enter(argv[1], int(argv[2]), argv[3:])
    args = parse(argv)
    # Stable across worktrees, HOME overrides and private temporary directories.
    root = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".local/state/agent-playbook/heavy"
    if args.mode == "status":
        print(json.dumps(status(root, Sensors()), ensure_ascii=False))
        return 0
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if root.is_symlink() or root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        raise ValueError("guard state must be a private directory")
    for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupted)
    deadline = time.monotonic() + getattr(args, "wait", 120)
    with lock(root, deadline):
        sensors = Sensors()
        if args.mode == "acknowledge":
            sample = admit(root, sensors, deadline, args.event)
            unit = load(root).get("unit")
            if unit and populated(unit):
                raise Hold("previous scope still active")
            record(root, "idle", sample, reason="acknowledged", previous=args.event)
            return 0
        initial = admit(root, sensors, deadline, check_android=args.kind in ("build", "emulator"))
        return supervise(root, sensors, initial, Scope(), args.command, args.kind, args.timeout)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (Hold, TimeoutError, OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"playbook-heavy: {exc}", file=sys.stderr)
        sys.exit(75 if isinstance(exc, TimeoutError) else 78)
    except KeyboardInterrupt:
        sys.exit(130)
