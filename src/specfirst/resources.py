"""Resources of the machine before a heavy job (issue #54, docs/decisions/ADR-034.md).

- `require(job, ...)`: a floor of free disk and of available memory per job,
  from one table (FLOORS). Under the floor the job does not start, and the
  refusal gives the numbers.
- `heavy(job)`: the heavy-job lock of the machine. It is the file and the
  flock(2) lock of `flock /run/lock/specfirst-heavy.lock <command>`
  (util-linux, flock(1)), so a job that takes it here and a job wrapped by
  hand exclude each other. A job whose caller already holds the lock (the
  wrapper is one of its ancestors) does not take it again. The wait has a
  limit, and who holds the lock is written beside it.

Only the standard library is used: scripts call this module with the system
Python before the environment of a checkout exists.

    python3 -m specfirst.resources report
    python3 -m specfirst.resources require JOB [--path LABEL=PATH]... [--workers N]
    python3 -m specfirst.resources hold JOB -- COMMAND...
    python3 -m specfirst.resources lock --fd N --job JOB --pid PID
    python3 -m specfirst.resources release --pid PID
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

try:  # not on Windows; there `heavy` takes no lock and says so
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None  # type: ignore[assignment]

GB = 1000**3

# The exit code of a job that was refused: nothing was started (EX_TEMPFAIL of sysexits.h).
REFUSED = 75


class Refused(RuntimeError):
    """A job that must not start: under a floor, or the lock was not free in time."""


# -- floors ----------------------------------------------------------------------


@dataclass(frozen=True)
class Floor:
    disk_gb: float    # free space on every folder the job writes to
    memory_gb: float  # available memory, per worker
    host_gb: float    # free space on the host drive that holds the WSL disk


# One table. A clean clone with its environment and cache takes about 5 GB
# (docs/lessons.md, lesson 73); a run of CDISC CORE takes up to 3 GB with one
# worker (lesson 32, specfirst.gen.gate.CORE_RUN_MEMORY_MB). The floors are
# what a job needs to start, not what the machine should have left.
FLOORS: dict[str, Floor] = {
    "clean-clone": Floor(disk_gb=8.0, memory_gb=2.0, host_gb=8.0),
    "gate": Floor(disk_gb=2.0, memory_gb=1.0, host_gb=2.0),
    "build": Floor(disk_gb=2.0, memory_gb=1.0, host_gb=2.0),
    "core": Floor(disk_gb=0.5, memory_gb=2.0, host_gb=0.5),
}
_FIELDS = {"disk": "disk_gb", "memory": "memory_gb", "host": "host_gb"}


def floor(job: str, environ: dict[str, str] | None = None) -> tuple[Floor, bool]:
    """The floor of a job, and whether SPECFIRST_FLOORS changed it.

    SPECFIRST_FLOORS holds `job.kind=GB` entries separated by commas, where
    kind is disk, memory or host: `clean-clone.disk=20,gate.memory=0.5`. An
    entry it cannot read is an error, not a floor of zero.
    """
    if job not in FLOORS:
        raise Refused(f"no floor is defined for the job '{job}'; defined: "
                      f"{', '.join(sorted(FLOORS))}")
    found = FLOORS[job]
    text = (os.environ if environ is None else environ).get("SPECFIRST_FLOORS", "").strip()
    changed = False
    for entry in filter(None, (part.strip() for part in text.split(","))):
        match = re.fullmatch(r"([a-z-]+)\.(disk|memory|host)=([0-9]+(?:\.[0-9]+)?)", entry)
        if match is None or match.group(1) not in FLOORS:
            raise Refused(f"SPECFIRST_FLOORS: cannot read '{entry}' (job.kind=GB, kind one of "
                          f"disk, memory, host; jobs: {', '.join(sorted(FLOORS))})")
        if match.group(1) == job:
            found = Floor(**{**found.__dict__, _FIELDS[match.group(2)]: float(match.group(3))})
            changed = True
    return found, changed


def free_bytes(path: Path) -> int:
    """Free bytes for a writer without privileges on the file system that holds `path`.

    `path` need not exist yet: the nearest folder above it that does is asked.
    """
    probe = Path(os.path.abspath(path))
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    if hasattr(os, "statvfs"):
        found = os.statvfs(probe)
        return found.f_bavail * found.f_frsize
    return shutil.disk_usage(probe).free  # pragma: no cover (Windows)


_MEMINFO = Path("/proc/meminfo")
_VM_STAT_PAGE = re.compile(r"page size of (\d+) bytes")
_VM_STAT_LINE = re.compile(r"^Pages (free|inactive|speculative|purgeable):\s+(\d+)\.", re.M)


def meminfo_available(text: str) -> int | None:
    """MemAvailable of /proc/meminfo in bytes: it counts the cache that can be reclaimed."""
    match = re.search(r"^MemAvailable:\s+(\d+) kB", text, re.M)
    return int(match.group(1)) * 1024 if match else None


def vm_stat_available(text: str) -> int | None:
    """Available memory from macOS's `vm_stat`: free, speculative, inactive and purgeable pages."""
    page = _VM_STAT_PAGE.search(text)
    pages = {name: int(count) for name, count in _VM_STAT_LINE.findall(text)}
    if page is None or "free" not in pages:
        return None
    return int(page.group(1)) * sum(pages.values())


def available_memory() -> int | None:
    """Available memory in bytes; None where the system gives no such number."""
    try:
        return meminfo_available(_MEMINFO.read_text(encoding="ascii"))
    except OSError:
        pass
    if sys.platform == "darwin":  # pragma: no cover (not run on macOS here)
        try:
            done = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            return None
        return vm_stat_available(done.stdout) if done.returncode == 0 else None
    return None


# -- the host drive of the WSL disk ------------------------------------------------


def is_wsl() -> bool:
    try:
        return "microsoft" in Path("/proc/version").read_text(encoding="ascii",
                                                              errors="replace").lower()
    except OSError:
        return False


def _drive_mount() -> str:
    return os.environ.get("SPECFIRST_DRIVE_MOUNT", "/mnt").rstrip("/")


def on_windows_drive(path: Path) -> bool:
    """Whether a path under WSL lies on a mounted Windows drive, not in the WSL disk."""
    return re.match(rf"^{re.escape(_drive_mount())}/[a-z](/|$)", os.path.abspath(path)) is not None


def lxss_drive(text: str, distribution: str) -> str | None:
    """The drive letter of a distribution's BasePath in the output of `reg query ...\\Lxss /s`."""
    for block in re.split(r"\r?\n\s*\r?\n", text):
        values = dict(re.findall(r"^\s+(\w+)\s+REG_\w+\s+(.*?)\s*$", block, re.M))
        if values.get("DistributionName") == distribution:
            match = re.search(r"([A-Za-z]):\\", values.get("BasePath", ""))
            return match.group(1).lower() if match else None
    return None


_LXSS = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Lxss"


@lru_cache(maxsize=1)
def host_drive() -> tuple[Path, str] | None:
    """Under WSL, the mounted Windows drive that holds this distribution's disk, and how it
    was found: `SPECFIRST_HOST_DRIVE`, `registry`, or `assumed` (drive c).

    Free space inside the WSL disk is not free space on the host: the disk
    file grows with what is written and does not shrink (lesson 73). Only the
    drive letter leaves this function, never the folder of the disk.
    """
    if not is_wsl():
        return None
    named = os.environ.get("SPECFIRST_HOST_DRIVE", "").strip()
    if named:
        return Path(named), "SPECFIRST_HOST_DRIVE"
    mount = _drive_mount()
    reg = shutil.which("reg.exe") or f"{mount}/c/Windows/System32/reg.exe"
    distribution = os.environ.get("WSL_DISTRO_NAME", "")
    if distribution and os.path.isfile(reg):
        try:
            done = subprocess.run([reg, "query", _LXSS, "/s"], capture_output=True, timeout=20,
                                  cwd=os.path.dirname(reg))
            letter = lxss_drive(done.stdout.decode("utf-8", "replace"), distribution)
        except (OSError, subprocess.SubprocessError):
            letter = None
        if letter and os.path.isdir(f"{mount}/{letter}"):
            return Path(f"{mount}/{letter}"), "registry"
    if os.path.isdir(f"{mount}/c"):
        return Path(f"{mount}/c"), "assumed"
    return None


# -- require -----------------------------------------------------------------------


def _gb(count: float) -> str:
    return f"{count / GB:.1f} GB"


def _floor_gb(count: float) -> str:
    return f"{count:.2f}".rstrip("0").rstrip(".") + " GB"


def require(
    job: str,
    paths: Sequence[tuple[str, Path]] = (),
    workers: int = 1,
    environ: dict[str, str] | None = None,
) -> list[str]:
    """Hold the machine to the floor of `job`; the lines of what was measured.

    `paths` are the folders the job writes to, each with the words that name
    it in a message ("the build path"). Under WSL a folder inside the WSL
    disk is also held to the floor of the host drive that holds the disk.
    Memory is the floor times `workers`. Raises Refused under a floor.
    """
    found, changed = floor(job, environ)
    note = " (from SPECFIRST_FLOORS)" if changed else ""
    lines: list[str] = []
    problems: list[str] = []

    def hold(free: int, needed_gb: float, where: str) -> None:
        lines.append(f"{_gb(free)} free on {where}, floor {_floor_gb(needed_gb)}{note}")
        if free < needed_gb * GB:
            problems.append(f"{_gb(free)} free on {where}, {_floor_gb(needed_gb)} needed{note}")

    inside = False
    for label, path in paths:
        hold(free_bytes(path), found.disk_gb, label)
        inside = inside or not on_windows_drive(path)
    host = host_drive() if inside and found.host_gb > 0 else None
    if host is not None:
        drive, how = host
        letter = drive.name.upper()
        hold(free_bytes(drive), found.host_gb,
             f"the host drive {letter}: that holds the WSL disk ({how})")
    memory = available_memory()
    needed = found.memory_gb * max(1, workers)
    if memory is None:
        lines.append("available memory: not known on this system, not checked")
    else:
        per = f" ({workers} workers)" if workers > 1 else ""
        lines.append(f"{_gb(memory)} of memory available, floor {_floor_gb(needed)}{per}{note}")
        if memory < needed * GB:
            problems.append(f"{_gb(memory)} of memory available, {_floor_gb(needed)} needed"
                            f"{per}{note}")
    if problems:
        raise Refused(f"refused: {job}: " + "; ".join(problems))
    return lines


# -- the heavy-job lock ------------------------------------------------------------

DEFAULT_LOCK = Path("/run/lock/specfirst-heavy.lock")
DEFAULT_WAIT_S = 6 * 3600.0


def lock_file() -> Path:
    """SPECFIRST_HEAVY_LOCK, or the machine's lock; in the temporary folder where /run/lock
    does not exist."""
    named = os.environ.get("SPECFIRST_HEAVY_LOCK", "").strip()
    if named:
        return Path(named)
    if DEFAULT_LOCK.parent.is_dir():
        return DEFAULT_LOCK
    return Path(tempfile.gettempdir()) / DEFAULT_LOCK.name


def wait_limit() -> float:
    text = os.environ.get("SPECFIRST_HEAVY_WAIT", "").strip()
    if not text:
        return DEFAULT_WAIT_S
    try:
        return max(0.0, float(text))
    except ValueError:
        raise Refused(f"SPECFIRST_HEAVY_WAIT: '{text}' is not a number of seconds") from None


def holder_file(lock: Path) -> Path:
    return lock.with_name(lock.name + ".holder")


def _same_file(first: os.stat_result, second: os.stat_result) -> bool:
    return (first.st_dev, first.st_ino) == (second.st_dev, second.st_ino)


def holds_lock(pid: int, lock: Path, proc: Path = Path("/proc")) -> bool:
    """Whether the process has an open file on `lock` that carries an exclusive flock.

    /proc/<pid>/fdinfo/<fd> shows the locks of an open file. The lock of
    flock(1) stays with the open file its command inherits, so the wrapper
    and every process that kept the file descriptor hold it.
    """
    try:
        wanted = os.stat(lock)
        names = os.listdir(proc / str(pid) / "fd")
    except OSError:
        return False
    for name in names:
        try:
            if not _same_file(os.stat(proc / str(pid) / "fd" / name), wanted):
                continue
            info = (proc / str(pid) / "fdinfo" / name).read_text(encoding="ascii",
                                                                 errors="replace")
        except OSError:
            continue
        for line in info.splitlines():
            if line.startswith("lock:") and "FLOCK" in line and "WRITE" in line:
                return True
    return False


def _parent(pid: int, proc: Path = Path("/proc")) -> int | None:
    try:
        stat = (proc / str(pid) / "stat").read_text(encoding="ascii", errors="replace")
    except OSError:
        return None
    # pid (comm) state ppid ...; comm may hold spaces and brackets.
    fields = stat.rsplit(")", 1)[-1].split()
    return int(fields[1]) if len(fields) > 1 and fields[1].isdigit() else None


def holding_ancestor(lock: Path, pid: int | None = None, proc: Path = Path("/proc")) -> int | None:
    """This process or the nearest ancestor that holds the lock; None when none does."""
    current = os.getpid() if pid is None else pid
    seen: set[int] = set()
    while current and current > 0 and current not in seen:
        seen.add(current)
        if holds_lock(current, lock, proc):
            return current
        current = _parent(current, proc) or 0
    return None


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True


def _locks_pid(lock: Path, proc: Path = Path("/proc")) -> int | None:
    """The process /proc/locks names for the flock on the file: the one that took it."""
    try:
        wanted = os.stat(lock)
        text = (proc / "locks").read_text(encoding="ascii", errors="replace")
    except OSError:
        return None
    key = f"{os.major(wanted.st_dev):02x}:{os.minor(wanted.st_dev):02x}:{wanted.st_ino}"
    for line in text.splitlines():
        fields = line.split()
        if "->" not in fields and "FLOCK" in fields and key in fields:
            pid = fields[fields.index(key) - 1]
            return int(pid) if pid.lstrip("-").isdigit() else None
    return None


def read_holder(lock: Path) -> dict | None:
    try:
        found = json.loads(holder_file(lock).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return found if isinstance(found, dict) and isinstance(found.get("pid"), int) else None


def describe_holder(lock: Path, proc: Path = Path("/proc")) -> str:
    """Who holds the lock, in words that carry no path and no command line."""
    note = read_holder(lock)
    if note is not None and _alive(note["pid"]) and holds_lock(note["pid"], lock, proc):
        where = f" in {note['checkout']}" if note.get("checkout") else ""
        return f"pid {note['pid']}: {note.get('job', '?')}{where}, since {note.get('since', '?')}"
    pid = _locks_pid(lock, proc)
    if pid is None or pid <= 0:
        return "a process this one cannot name"
    try:
        name = (proc / str(pid) / "comm").read_text(encoding="ascii", errors="replace").strip()
    except OSError:
        name = "ended; a process it started holds the lock"
    return f"pid {pid} ({name}), wrapped by hand"


def _write_holder(lock: Path, pid: int, job: str, checkout: str | None) -> None:
    note = {"pid": pid, "job": job,
            "since": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if checkout:
        note["checkout"] = checkout
    target = holder_file(lock)
    try:
        scratch = target.with_name(f"{target.name}.{os.getpid()}")
        scratch.write_text(json.dumps(note, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(scratch, target)
    except OSError:
        pass  # the note is for people; the lock does not depend on it


def remove_holder(lock: Path, pid: int) -> bool:
    """Remove the note beside the lock when it names `pid`."""
    note = read_holder(lock)
    if note is None or note["pid"] != pid:
        return False
    with contextlib.suppress(OSError):
        holder_file(lock).unlink()
    return True


class _Alarm(Exception):
    pass


def _flock_within(fd: int, seconds: float) -> bool:
    """A blocking flock that gives up after `seconds`: it queues like flock(1) does."""
    assert fcntl is not None
    if seconds <= 0:
        return _flock_now(fd)
    main = threading.current_thread() is threading.main_thread()
    if not main or not hasattr(signal, "setitimer"):
        deadline = time.monotonic() + seconds
        while not _flock_now(fd):
            if time.monotonic() >= deadline:
                return False
            time.sleep(min(1.0, seconds))
        return True

    def ring(signum, frame):
        raise _Alarm

    before = signal.signal(signal.SIGALRM, ring)
    try:
        signal.setitimer(signal.ITIMER_REAL, seconds)
        fcntl.flock(fd, fcntl.LOCK_EX)
        signal.setitimer(signal.ITIMER_REAL, 0)
        return True
    except _Alarm:
        # The alarm may have come just after the lock: asking again costs nothing.
        return _flock_now(fd)
    finally:
        with contextlib.suppress(_Alarm):
            signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, before)


def _flock_now(fd: int) -> bool:
    assert fcntl is not None
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    return True


def _span(seconds: float) -> str:
    return f"{seconds / 60:.0f} min" if seconds >= 120 else f"{seconds:.0f} s"


def say(line: str) -> None:
    """Print at once: a line about a wait must be seen while the wait lasts."""
    print(line, flush=True)


@dataclass
class Held:
    lock: Path
    fd: int | None        # the open file that carries the lock; None: not taken here
    ancestor: int | None  # the process that already held it
    pid: int | None       # the process the note beside the lock names
    own_fd: bool = True   # whether release closes the file


def acquire(
    job: str,
    out: Callable[[str], None] = say,
    wait_s: float | None = None,
    fd: int | None = None,
    pid: int | None = None,
    checkout: str | None = None,
    lock: Path | None = None,
) -> Held:
    """Take the heavy-job lock, or find that the caller holds it.

    With `fd` the lock is put on that open file, which the calling process
    keeps after this one ends (a shell script: `exec 9<lock`, then
    `python3 -m specfirst.resources lock --fd 9`); `pid` is then the process
    the note beside the lock names. Raises Refused when the wait limit passes.
    """
    lock = lock_file() if lock is None else lock
    if fcntl is None:  # pragma: no cover (Windows)
        out(f"heavy lock {lock}: this system has no flock; not taken")
        return Held(lock, None, None, None)
    limit = wait_limit() if wait_s is None else wait_s
    ancestor = holding_ancestor(lock)
    if ancestor is not None:
        out(f"heavy lock {lock}: held by the caller (pid {ancestor}); not taken again")
        return Held(lock, None, ancestor, None)
    own = fd is None
    if fd is None:
        # As flock(1) opens it: read only, created when missing.
        fd = os.open(lock, os.O_RDONLY | os.O_CREAT | os.O_NOCTTY, 0o666)
    try:
        started = time.monotonic()
        if not _flock_now(fd):
            out(f"heavy lock {lock}: held by {describe_holder(lock)}; waiting up to "
                f"{_span(limit)}")
            if not _flock_within(fd, limit):
                raise Refused(f"refused: {job}: the heavy lock {lock} was not free after "
                              f"{_span(time.monotonic() - started)}; held by "
                              f"{describe_holder(lock)}")
            out(f"heavy lock {lock}: taken after {_span(time.monotonic() - started)}")
        else:
            out(f"heavy lock {lock}: taken")
    except BaseException:
        if own:
            os.close(fd)
        raise
    holder = os.getpid() if pid is None else pid
    _write_holder(lock, holder, job, checkout)
    return Held(lock, fd, None, holder, own)


def release(held: Held) -> None:
    if held.fd is None:
        return
    if held.pid is not None:
        remove_holder(held.lock, held.pid)
    if held.own_fd:
        os.close(held.fd)  # the lock goes with the open file
    held.fd = None


@contextlib.contextmanager
def heavy(
    job: str,
    out: Callable[[str], None] = say,
    wait_s: float | None = None,
    checkout: str | None = None,
) -> Iterator[Held]:
    """Hold the heavy-job lock while the block runs."""
    held = acquire(job, out, wait_s, checkout=checkout)
    try:
        yield held
    finally:
        release(held)


# -- report and command line -------------------------------------------------------


def report(root: Path | None = None) -> list[str]:
    """What `specfirst doctor` prints: the numbers, no judgement."""
    places: list[tuple[str, Path]] = []
    if root is not None:
        places.append(("the build path", root / "build"))
    places.append(("the temporary folder", Path(tempfile.gettempdir())))
    parts = [f"{_gb(free_bytes(path))} free on {label}" for label, path in places]
    host = host_drive()
    if host is not None:
        parts.append(f"{_gb(free_bytes(host[0]))} free on the host drive "
                     f"{host[0].name.upper()}: of the WSL disk ({host[1]})")
    memory = available_memory()
    parts.append(f"{_gb(memory)} of memory available" if memory is not None
                 else "available memory not known")
    lock = lock_file()
    if fcntl is None:  # pragma: no cover (Windows)
        state = "no flock on this system"
    elif holding_ancestor(lock) is not None:
        state = "held by the caller"
    elif _locks_pid(lock) is not None:
        state = f"held by {describe_holder(lock)}"
    else:
        state = "free"
    return ["; ".join(parts), f"heavy lock {lock}: {state}"]


def gate_check(root: Path, out: Callable[[str], None] = print) -> bool:
    """The check `resources` of the gate ops-1, on the machine as it is.

    Every job of the table can start here; a planted floor that no disk
    meets is refused; and the run itself is under the heavy-job lock.
    """
    places = [("the build path", root / "build"),
              ("the temporary folder", Path(tempfile.gettempdir()))]
    ok = True
    for job in sorted(FLOORS):
        try:
            out(f"{job}: " + "; ".join(require(job, places)))
        except Refused as error:
            out(str(error))
            ok = False
    planted = {"SPECFIRST_FLOORS": "gate.disk=99999999"}
    try:
        require("gate", places, environ=planted)
    except Refused as error:
        out(f"planted floor ({planted['SPECFIRST_FLOORS']}): {error}")
    else:
        out("planted floor: the job was NOT refused")
        ok = False
    lock = lock_file()
    holder = holding_ancestor(lock)
    if holder is None:
        out(f"heavy lock {lock}: NOT held for this run; `specfirst gate` takes it")
        ok = False
    else:
        out(f"heavy lock {lock}: held for this run by pid {holder}")
    return ok


def _paths(entries: list[str]) -> list[tuple[str, Path]]:
    found = []
    for entry in entries:
        label, _, path = entry.partition("=")
        if not path:
            raise Refused(f"--path: '{entry}' is not LABEL=PATH")
        found.append((label, Path(path)))
    return found


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m specfirst.resources", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("report", help="free disk, available memory, the heavy lock")
    commands.add_parser("lock-path", help="print the path of the heavy lock")
    p_require = commands.add_parser("require", help="hold the machine to the floor of a job")
    p_require.add_argument("job")
    p_require.add_argument("--path", action="append", default=[], metavar="LABEL=PATH")
    p_require.add_argument("--workers", type=int, default=1)
    p_hold = commands.add_parser("hold", help="run a command under the heavy lock")
    p_hold.add_argument("job")
    p_hold.add_argument("rest", nargs=argparse.REMAINDER, metavar="-- COMMAND")
    p_lock = commands.add_parser("lock", help="put the heavy lock on an open file of the caller")
    p_lock.add_argument("--fd", type=int, required=True)
    p_lock.add_argument("--job", required=True)
    p_lock.add_argument("--pid", type=int, required=True)
    p_lock.add_argument("--checkout")
    p_release = commands.add_parser("release", help="remove the note beside the lock")
    p_release.add_argument("--pid", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "report":
            for line in report():
                print(line)
            return 0
        if args.command == "lock-path":
            print(lock_file())
            return 0
        if args.command == "require":
            for line in require(args.job, _paths(args.path), args.workers):
                print(f"resources: {line}")
            return 0
        if args.command == "lock":
            acquire(args.job, fd=args.fd, pid=args.pid, checkout=args.checkout)
            return 0
        if args.command == "release":
            remove_holder(lock_file(), args.pid)
            return 0
        rest = args.rest[1:] if args.rest[:1] == ["--"] else args.rest
        if not rest:
            parser.error("hold: no command")
        with heavy(args.job):
            sys.stdout.flush()
            return subprocess.call(rest)
    except Refused as error:
        print(error)
        return REFUSED


if __name__ == "__main__":
    sys.exit(main())
