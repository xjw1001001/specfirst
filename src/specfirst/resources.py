"""Resources of the machine before a heavy job (issue #54, docs/decisions/ADR-034.md).

- `require(job, ...)`: a floor of free disk and of available memory per job,
  from one table (FLOORS). Under the floor the job does not start, and the
  refusal gives the numbers.
- `heavy(job)`: a slot of the heavy-job lock of the machine. Slot 0 is the
  file and the flock(2) lock of `flock /run/lock/specfirst-heavy.lock
  <command>` (util-linux, flock(1)), so a job that takes it here and a job
  wrapped by hand exclude each other; slots 1 to 3 are
  /run/lock/specfirst-heavy.<k>.lock beside it (the amendments of ADR-034).
  A job takes any free slot, and one after the first only with the job's
  floor of memory and a reserve for the job in slot 0 to grow. It then runs
  on the processors of its slot (slot k: 4k to 4k+3). A job whose caller
  already holds a slot (the wrapper is one of its ancestors) takes none. The
  wait has a limit; who holds a slot is written beside it. Who waits for one
  holds a ticket in the folder specfirst-waiting beside them, and the waiters
  take the slots in the order they came (the third amendment).
- `core_lock(job)`: one run or step of CDISC CORE at a time in the machine,
  whatever slots the gates that start them hold (lesson 32); a step of a gate
  holds it around all its runs.
- `cancel(job)`: stop a job of this checkout, named exactly, that holds or
  waits for a slot; a holder only when asked.

Only the standard library is used: scripts call this module with the system
Python before the environment of a checkout exists.

    python3 -m specfirst.resources report
    python3 -m specfirst.resources require JOB [--path LABEL=PATH]... [--workers N]
    python3 -m specfirst.resources hold JOB -- COMMAND...
    python3 -m specfirst.resources slot-paths
    python3 -m specfirst.resources lock --fd N [--fd M] --job JOB --pid PID [--floor JOB]
    python3 -m specfirst.resources release --pid PID
    python3 -m specfirst.resources cancel JOB [--holder]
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


def memory_source() -> tuple[Path, str]:
    """The file memory is read from, and the note each message that gives memory then carries.

    SPECFIRST_MEMINFO names a file in the form of /proc/meminfo in its place: how a test
    plants the memory that a process it starts reads, as the floors and the reserve of a
    slot see it, instead of reading the machine twice (review pass 5, K2; lesson 158).
    """
    named = os.environ.get("SPECFIRST_MEMINFO", "").strip()
    return (Path(named), " (SPECFIRST_MEMINFO)") if named else (_MEMINFO, "")


def available_memory() -> int | None:
    """Available memory in bytes; None where the system gives no such number.

    A file SPECFIRST_MEMINFO names must give the number: otherwise Refused.
    """
    path, note = memory_source()
    try:
        found = meminfo_available(path.read_text(encoding="ascii"))
    except OSError as error:
        if note:
            raise Refused(f"SPECFIRST_MEMINFO: cannot read {path}: {error.strerror}") from None
    except UnicodeDecodeError:
        if note:
            raise Refused(f"SPECFIRST_MEMINFO: {path} is not ASCII text") from None
        raise
    else:
        if note and found is None:
            raise Refused(f"SPECFIRST_MEMINFO: {path} has no line 'MemAvailable: <n> kB'")
        return found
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
    memory, source = available_memory(), memory_source()[1]
    needed = found.memory_gb * max(1, workers)
    if memory is None:
        lines.append("available memory: not known on this system, not checked")
    else:
        per = f" ({workers} workers)" if workers > 1 else ""
        lines.append(f"{_gb(memory)} of memory available{source}, floor {_floor_gb(needed)}"
                     f"{per}{note}")
        if memory < needed * GB:
            problems.append(f"{_gb(memory)} of memory available{source}, {_floor_gb(needed)} "
                            f"needed{per}{note}")
    if problems:
        raise Refused(f"refused: {job}: " + "; ".join(problems))
    return lines


# -- the heavy-job lock ------------------------------------------------------------

DEFAULT_LOCK = Path("/run/lock/specfirst-heavy.lock")
DEFAULT_WAIT_S = 6 * 3600.0

# The amendments of ADR-034. Four heavy jobs at once were measured to fit on this
# machine (16.6 GB; a job's process tree at most 2.63 GB, CORE included, the rest
# of the machine at most 1.35 GB: 4.76 GB left; a fifth would leave 2.1 GB). Slot k
# runs on processors SLOT_CPUS*k to SLOT_CPUS*k+3. A job in a slot after the first
# needs its floor of memory and SLOT_RESERVE_GB more: room for the job in slot 0 to
# grow to its peak, with a margin. Three jobs at their peaks leave 7.39 GB, so the
# reserve refuses a fourth only past the peaks measured.
SLOTS = 4
SLOT_CPUS = 4
SLOT_RESERVE_GB = 4.0
# How long the first waiter in the queue waits on slot 0 before it asks the other slots
# again, and how often a waiter behind it looks at the queue (5 s before the third
# amendment).
SLOT_POLL_S = 1.0


def lock_file() -> Path:
    """Slot 0: SPECFIRST_HEAVY_LOCK, or the machine's lock; in the temporary folder where
    /run/lock does not exist."""
    named = os.environ.get("SPECFIRST_HEAVY_LOCK", "").strip()
    if named:
        return Path(named)
    if DEFAULT_LOCK.parent.is_dir():
        return DEFAULT_LOCK
    return Path(tempfile.gettempdir()) / DEFAULT_LOCK.name


def slot_count() -> int:
    """SLOTS, or SPECFIRST_HEAVY_SLOTS (1: the one lock of before)."""
    text = os.environ.get("SPECFIRST_HEAVY_SLOTS", "").strip()
    if not text:
        return SLOTS
    if not text.isdigit() or int(text) < 1:
        raise Refused(f"SPECFIRST_HEAVY_SLOTS: '{text}' is not a number of slots (1 or more)")
    return int(text)


def slot_files() -> list[Path]:
    """The files of the slots: slot 0, then `<name>.<k><suffix>` beside it."""
    first = lock_file()
    return [first] + [first.with_name(f"{first.stem}.{k}{first.suffix}")
                      for k in range(1, slot_count())]


def core_lock_file() -> Path:
    """The lock of CDISC CORE, beside slot 0."""
    return lock_file().with_name("specfirst-core.lock")


def slot_cpus(slot: int, count: int | None = None) -> list[int]:
    """The processors of a slot that the machine has (`count`: os.cpu_count())."""
    count = (os.cpu_count() or 1) if count is None else count
    return [cpu for cpu in range(SLOT_CPUS * slot, SLOT_CPUS * (slot + 1)) if cpu < count]


def _cpus_label(cpus: Sequence[int]) -> str:
    return f"{cpus[0]}-{cpus[-1]}" if len(cpus) > 1 else str(cpus[0])


def slot_reserve_gb() -> tuple[float, bool]:
    """SLOT_RESERVE_GB, or SPECFIRST_SLOT_RESERVE; and whether the variable set it."""
    text = os.environ.get("SPECFIRST_SLOT_RESERVE", "").strip()
    if not text:
        return SLOT_RESERVE_GB, False
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", text) is None:
        raise Refused(f"SPECFIRST_SLOT_RESERVE: '{text}' is not a number of GB")
    return float(text), True


def _slot_memory(slot: int, floor_of: str | None) -> str | None:
    """None when slot `slot` (> 0) may be taken; otherwise the numbers that say why not."""
    reserve, named = slot_reserve_gb()
    base = floor(floor_of)[0].memory_gb if floor_of in FLOORS else 0.0
    needed = base + reserve
    memory = available_memory()
    if memory is None or memory >= needed * GB:
        return None
    note = " (SPECFIRST_SLOT_RESERVE)" if named else ""
    return (f"{_gb(memory)} of memory available{memory_source()[1]}, {_floor_gb(needed)} needed "
            f"with the reserve of {_floor_gb(reserve)} of slot {slot}{note}")


def _pin(slot: int, pid: int) -> list[int]:
    """Move `pid` (0: this thread) to the processors of the slot; those it was moved to.

    SPECFIRST_HEAVY_PIN=0 leaves the processors as they are (tests/conftest.py).
    """
    if os.environ.get("SPECFIRST_HEAVY_PIN", "1").strip() == "0":
        return []
    if not hasattr(os, "sched_setaffinity"):  # pragma: no cover (macOS)
        return []
    cpus = slot_cpus(slot)
    if not cpus:
        return []
    try:
        os.sched_setaffinity(pid, cpus)
    except OSError:
        return []
    return cpus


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


def _lock_key(lock: Path) -> str | None:
    """The file as /proc/locks and fdinfo name it: major:minor:inode."""
    try:
        wanted = os.stat(lock)
    except OSError:
        return None
    return f"{os.major(wanted.st_dev):02x}:{os.minor(wanted.st_dev):02x}:{wanted.st_ino}"


def _locks_pid(lock: Path, proc: Path = Path("/proc")) -> int | None:
    """The process /proc/locks names for the flock on the file: the one that took it."""
    key = _lock_key(lock)
    try:
        text = (proc / "locks").read_text(encoding="ascii", errors="replace")
    except OSError:
        return None
    for line in text.splitlines():
        fields = line.split()
        if key is not None and "->" not in fields and "FLOCK" in fields and key in fields:
            pid = fields[fields.index(key) - 1]
            return int(pid) if pid.lstrip("-").isdigit() else None
    return None


def _keeper(lock: Path, proc: Path = Path("/proc")) -> int | None:
    """The first process (lowest pid) whose open file carries the flock on the file.

    /proc/locks leaves out a lock whose taker has ended, and every waiter behind
    it: Linux has no pid to show for it. That is the lock of the clean-clone
    script, which `resources lock --fd N` takes on the script's open file and
    ends. The fdinfo of an open file shows the locks granted on it, never a
    wait (lesson 126).
    """
    key = _lock_key(lock)
    if key is None:
        return None
    try:
        pids = sorted(int(entry) for entry in os.listdir(proc) if entry.isdigit())
    except OSError:
        return None
    for pid in pids:
        base = proc / str(pid) / "fdinfo"
        try:
            names = os.listdir(base)
        except OSError:
            continue
        for name in names:
            try:
                text = (base / name).read_text(encoding="ascii", errors="replace")
            except OSError:
                continue
            for line in text.splitlines():
                fields = line.split()
                if (fields[:1] == ["lock:"] and "FLOCK" in fields and "WRITE" in fields
                        and key in fields):
                    return pid
    return None


def _comm(pid: int, proc: Path = Path("/proc")) -> str | None:
    try:
        return (proc / str(pid) / "comm").read_text(encoding="ascii", errors="replace").strip()
    except OSError:
        return None


def process_start(pid: int, proc: Path = Path("/proc")) -> int | None:
    """When the process started, in clock ticks since boot (field 22 of /proc/<pid>/stat).

    With the pid it names one process: a pid is used again after its process ends.
    """
    try:
        stat = (proc / str(pid) / "stat").read_text(encoding="ascii", errors="replace")
    except OSError:
        return None
    fields = stat.rsplit(")", 1)[-1].split()  # from field 3, the state
    return int(fields[19]) if len(fields) > 19 and fields[19].isdigit() else None


def code_root() -> Path | None:
    """The checkout this code was loaded from: a job's own, and the one `cancel` stops jobs of.

    The clean-clone script runs this module from its checkout (PYTHONPATH), and
    every checkout has an environment of its own (scripts/env.sh).
    """
    found = Path(__file__).resolve().parents[2]
    return found if (found / "PLAN.md").is_file() else None


def waiting_by_hand(lock: Path, proc: Path = Path("/proc")) -> list[int]:
    """The processes of flock(1) that wait for the lock: an open file on it carries no lock.

    They sleep in flock(2) and take the lock the moment it is let go, before the
    first waiter of the code, which asks a slot after the first every SLOT_POLL_S
    seconds (lesson 155). A job of the code is never named: its command is not flock.
    """
    try:
        wanted = os.stat(lock)
        pids = sorted(int(entry) for entry in os.listdir(proc) if entry.isdigit())
    except OSError:
        return []
    found = []
    for pid in pids:
        if _comm(pid, proc) != "flock":
            continue
        base = proc / str(pid)
        try:
            names = os.listdir(base / "fd")
        except OSError:
            continue
        on_file = holding = False
        for name in names:
            try:
                if not _same_file(os.stat(base / "fd" / name), wanted):
                    continue
                info = (base / "fdinfo" / name).read_text(encoding="ascii", errors="replace")
            except OSError:
                continue
            on_file = True
            holding = holding or any(line.startswith("lock:") and "FLOCK" in line
                                     for line in info.splitlines())
        if on_file and not holding:
            found.append(pid)
    return found


def read_holder(lock: Path) -> dict | None:
    try:
        found = json.loads(holder_file(lock).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return found if isinstance(found, dict) and isinstance(found.get("pid"), int) else None


def _named(note: dict) -> str:
    """A job of the code as a note names it: pid, job, checkout by its folder's name, since."""
    where = f" in {note['checkout']}" if note.get("checkout") else ""
    since = note.get("since", "?")
    return f"pid {note.get('pid', '?')}: {note.get('job', '?')}{where}, since {since}"


def describe_holder(lock: Path, proc: Path = Path("/proc")) -> str:
    """Who holds the lock, in words that carry no path and no command line."""
    note = read_holder(lock)
    if note is not None and _alive(note["pid"]) and holds_lock(note["pid"], lock, proc):
        return _named(note)
    pid = _locks_pid(lock, proc)
    name = _comm(pid, proc) if pid is not None and pid > 0 else None
    if name is not None:
        return f"pid {pid} ({name}), wrapped by hand"
    keeper = _keeper(lock, proc)
    if keeper is not None:
        return f"pid {keeper} ({_comm(keeper, proc) or '?'}), on an open file whose taker has ended"
    if pid is None or pid <= 0:
        return "a process this one cannot name"
    return f"pid {pid} (ended; a process it started holds the lock), wrapped by hand"


def _note(pid: int, job: str, checkout: str | None) -> dict:
    """Who holds or waits: the job's name, its checkout (the folder's name for people, the full
    path for `cancel`) and the process with its start, so that a pid used again is not it."""
    note: dict = {"pid": pid, "job": job,
                  "since": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if checkout:
        note["checkout"] = checkout
    root = code_root()
    if root is not None:
        note["root"] = str(root)
    start = process_start(pid)
    if start is not None:
        note["start"] = start
    return note


def _write_note(target: Path, note: dict) -> OSError | None:
    """Write a note whole, so a reader finds the old one or the new; the error, if it cannot."""
    try:
        scratch = target.with_name(f"{target.name}.{os.getpid()}")
        scratch.write_text(json.dumps(note, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(scratch, target)
    except OSError as error:
        return error  # a holder's note is for people; the lock does not depend on it
    return None


def _write_holder(lock: Path, pid: int, job: str, checkout: str | None) -> None:
    _write_note(holder_file(lock), _note(pid, job, checkout))


def waiting_folder() -> Path:
    """Where a job of the code that waits for a slot holds its ticket, beside the slots."""
    return lock_file().with_name("specfirst-waiting")


# -- the queue of the waiters (the third amendment of ADR-034) ----------------------
#
# A job of the code that waits writes a ticket, q-<arrival>-<pid>.json: the arrival is
# CLOCK_MONOTONIC in nanoseconds, one clock for every process of the machine that a
# change of the wall clock does not move; the pid is the process that waits. The queue
# is the live tickets in the order of (arrival, pid), and only the first asks the slots.
# A ticket is also the job's waiting note (the second amendment, item 5): `cancel`
# reads it. Code before the amendment wrote <pid>.json, a note with no place.

_TICKET = re.compile(r"q-(\d+)-(\d+)\.json")
_OLD_NOTE = re.compile(r"\d+\.json")


def ticket_name(arrival: int, pid: int) -> str:
    return f"q-{arrival:020d}-{pid}.json"


@dataclass(frozen=True)
class Ticket:
    arrival: int  # time.monotonic_ns() when the job began to wait
    pid: int      # the process that waits
    path: Path
    note: dict    # the waiting note: pid, job, checkout, root and start of the job, for cancel

    @property
    def place(self) -> tuple[int, int]:
        return self.arrival, self.pid


def _waits(pid: int, start: int | None, proc: Path = Path("/proc")) -> bool:
    """Whether the process of a ticket still waits: it lives, is not a zombie, and started
    when its ticket says (a pid is used again). Without /proc: whether the pid exists."""
    if not proc.is_dir():  # pragma: no cover (macOS)
        return _alive(pid)
    try:
        stat = (proc / str(pid) / "stat").read_text(encoding="ascii", errors="replace")
    except OSError:
        return False
    fields = stat.rsplit(")", 1)[-1].split()  # from field 3, the state
    if not fields or fields[0] in ("Z", "X"):
        return False
    return start is None or (len(fields) > 19 and fields[19] == str(start))


def tickets(remove: bool = False, proc: Path = Path("/proc")) -> list[Ticket]:
    """The live tickets in the order of the queue.

    A ticket that is not live (its process has ended, is a zombie or is another
    process now; or the ticket cannot be read, or records no start where /proc
    tells it) is left out; with `remove` it is also removed, as every waiter does
    when it looks (item 4), so a waiter ended by a signal holds up the queue for
    one look. doctor removes nothing.
    """
    folder = waiting_folder()
    try:
        names = os.listdir(folder)
    except OSError:
        return []
    started_known = proc.is_dir()  # without /proc (macOS) no start is recorded
    live = []
    for name in names:
        match = _TICKET.fullmatch(name)
        if match is None:
            continue
        path = folder / name
        note = _read_note(path)
        if note is None and not path.exists():
            continue  # its job has just taken a slot
        start = (note or {}).get("waiter_start")
        pid = int(match.group(2))
        recorded = isinstance(start, int)
        if note is not None and (recorded or not started_known) \
                and _waits(pid, start if recorded else None, proc):
            live.append(Ticket(int(match.group(1)), pid, path, note))
        elif remove:
            with contextlib.suppress(OSError):
                path.unlink()
    return sorted(live, key=lambda ticket: ticket.place)


def _waiting_by_old_code(proc: Path = Path("/proc")) -> list[dict]:
    """The waiting notes, <pid>.json, of live jobs of code before the third amendment."""
    folder = waiting_folder()
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return []
    found = []
    for name in names:
        note = _read_note(folder / name) if _OLD_NOTE.fullmatch(name) else None
        start = (note or {}).get("start")
        if note is not None and _waits(note["pid"], start if isinstance(start, int) else None,
                                       proc):
            found.append(note)
    return found


class _Queue:
    """A job's place in the queue: no ticket until it waits; then one, removed when it leaves.

    `holder` is the process its note names for `cancel` and doctor (the clean-clone
    script); the process that waits, and makes the ticket live, is this one.
    """

    def __init__(self, holder: int, job: str, checkout: str | None) -> None:
        self.holder, self.job, self.checkout = holder, job, checkout
        self.pid = os.getpid()
        self.arrival: int | None = None
        self.path: Path | None = None
        self.note: dict = {}

    def enter(self) -> str | None:
        """Write the ticket; why not, when it cannot be written. The job then waits without a
        place: no other waiter, doctor or `cancel` sees it, so a later job may take a slot
        first; it waits behind the tickets it can read (none, if it cannot read the folder)."""
        self.arrival = time.monotonic_ns()
        self.path = waiting_folder() / ticket_name(self.arrival, self.pid)
        self.note = {**_note(self.holder, self.job, self.checkout), "arrival": self.arrival,
                     "waiter": self.pid, "waiter_start": process_start(self.pid)}
        return self._write()

    def _write(self) -> str | None:
        assert self.path is not None
        if self.note.get("waiter_start") is None and Path("/proc").is_dir():
            # Not live without it (item 4): every waiter would remove it each second.
            return "the start of this process cannot be read in /proc"
        with contextlib.suppress(OSError):
            self.path.parent.mkdir(mode=0o777, exist_ok=True)
        error = _write_note(self.path, self.note)
        return None if error is None else (error.strerror or type(error).__name__)

    def ahead(self) -> list[Ticket]:
        """The live tickets ahead of this job's; all of them before it has one."""
        live = tickets(remove=True)
        if self.path is None or self.arrival is None:
            return live
        if not any(ticket.path == self.path for ticket in live):
            self._write()  # removed while the job waits: again, with its first arrival
        return [ticket for ticket in live if ticket.place < (self.arrival, self.pid)]

    def leave(self) -> None:
        if self.path is not None:
            with contextlib.suppress(OSError):
                self.path.unlink()
            self.path = None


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
    slot: int = 0
    cpus_before: set[int] | None = None  # this process's processors, to give back


def _open(lock: Path) -> int:
    # As flock(1) opens it: read only, created when missing.
    return os.open(lock, os.O_RDONLY | os.O_CREAT | os.O_NOCTTY, 0o666)


def _state(lock: Path) -> str:
    """free, held by the caller, or held by whom (no path, no command line)."""
    if holding_ancestor(lock) is not None:
        return "held by the caller"
    if _locks_pid(lock) is not None or _keeper(lock) is not None:
        return f"held by {describe_holder(lock)}"
    return "free"


def _states(locks: Sequence[Path], short: dict[int, str] | None = None) -> str:
    """The state of each slot; `short`: why a slot that was free was let go. A slot after the
    first says how many wait for it by hand: they take it before a job of the code."""
    short = short or {}

    def state(slot: int, lock: Path) -> str:
        found = _state(lock)
        found = f"free, but {short[slot]}" if found == "free" and slot in short else found
        waiting = len(waiting_by_hand(lock)) if slot > 0 else 0
        if waiting:
            found += f" ({waiting} waiting by hand, who take it before this job)"
        return found

    return "; ".join(f"heavy lock {lock}: {state(slot, lock)}" for slot, lock in enumerate(locks))


def _jobs(count: int) -> str:
    return f"{count} job{'' if count == 1 else 's'}"


def _take(job: str, locks: list[Path], fds: list[int], out: Callable[[str], None],
          limit: float, floor_of: str | None, queue: _Queue) -> tuple[int, float | None]:
    """Put the lock on the first free slot that the job may take; the slot and the wait.

    A job that finds no live ticket asks every slot without waiting, in order,
    and takes the first free one at once. A slot after the first is let go
    again when the memory is under the job's floor and the reserve. Otherwise
    the job writes its ticket, says that it waits, and waits in the queue (the
    third amendment): while a live ticket is older than its own it asks no slot
    and looks again every SLOT_POLL_S seconds; first in the queue, it asks every
    slot, waits on slot 0 as `flock` by hand waits, and asks again every
    SLOT_POLL_S seconds. It leaves the queue when it takes a slot, is refused
    at the limit, or anything else ends the wait. Jobs by hand and jobs of code
    before the amendment have no ticket and still take a slot when they ask
    first (lessons 108 and 155).
    """
    assert fcntl is not None
    started = time.monotonic()
    told = False
    short: dict[int, str] = {}  # slot let go: why, the last time

    def ask() -> int | None:
        """The first slot free that the job may keep, every slot asked without waiting."""
        for slot, fd in enumerate(fds):
            if not _flock_now(fd):
                continue
            why = _slot_memory(slot, floor_of) if slot > 0 else None
            if why is None:
                return slot
            fcntl.flock(fd, fcntl.LOCK_UN)
            if slot not in short:
                out(f"heavy lock {locks[slot]}: free, but {why}; waiting for slot 0")
            short[slot] = why
        return None

    try:
        while True:
            ahead = queue.ahead()
            if not ahead:
                slot = ask()
                if slot is not None:
                    return slot, (time.monotonic() - started) if told else None
            if queue.path is None:  # it waits from now: its ticket first
                trouble = queue.enter()
                if trouble is not None:
                    out(f"heavy lock queue: cannot write the ticket of this job in "
                        f"{waiting_folder()} ({trouble}); it waits without a place in the queue")
                ahead = queue.ahead()
            if not told:
                out(f"{_states(locks, short)}; waiting up to {_span(limit)}")
                if ahead:
                    out(f"heavy lock queue: this job is number {len(ahead) + 1}; ahead of it: "
                        + "; ".join(_named(ticket.note) for ticket in ahead))
                told = True
            left = limit - (time.monotonic() - started)
            if left <= 0:
                spent = _span(time.monotonic() - started)
                queued = f"; {_jobs(len(ahead))} of the code ahead of it in the queue" if ahead \
                    else ""
                if len(locks) == 1:
                    raise Refused(f"refused: {job}: the heavy lock {locks[0]} was not free after "
                                  f"{spent}; held by {describe_holder(locks[0])}{queued}")
                names = ", ".join(str(lock) for lock in locks)
                raise Refused(f"refused: {job}: no slot of the heavy lock ({names}) was free "
                              f"after {spent}; {_states(locks, short)}{queued}")
            if ahead:
                time.sleep(min(SLOT_POLL_S, left))
            elif _flock_within(fds[0], min(SLOT_POLL_S, left)):
                return 0, time.monotonic() - started
    finally:
        queue.leave()


def _settings(job: str, floor_of: str | None) -> list[Path]:
    """The files of the slots, with the reserve, the floor and the memory of slot 1 read now.

    A value that cannot be read refuses the job at once, whether slot 0 is
    free or not, and not only when slot 1 is asked, maybe hours later, with
    the slot then taken.
    """
    try:
        locks = slot_files()
        if len(locks) > 1:
            slot_reserve_gb()
            if floor_of in FLOORS:
                floor(floor_of)
            available_memory()  # a file SPECFIRST_MEMINFO names that gives no number
    except Refused as error:
        raise Refused(f"refused: {job}: {error}") from None
    return locks


def acquire(
    job: str,
    out: Callable[[str], None] = say,
    wait_s: float | None = None,
    fd: int | None = None,
    pid: int | None = None,
    checkout: str | None = None,
    lock: Path | None = None,
    fds: Sequence[int] | None = None,
    floor_of: str | None = None,
) -> Held:
    """Take a slot of the heavy-job lock, or find that the caller holds one.

    With `fds`, one open file per slot in their order (`fd`: slot 0 only),
    the lock is put on the file of the slot taken, which the calling process
    keeps after this one ends (a shell script: `exec 8<slot0 9<slot1`, then
    `python3 -m specfirst.resources lock --fd 8 --fd 9`); `pid` is then the
    process the note beside the lock names and the one moved to the slot's
    processors. `floor_of` names the job of FLOORS whose memory floor a slot
    after the first asks, with the reserve. `lock` names a single file instead
    of the slots (no reserve, no processors). Raises Refused when the wait
    limit passes.
    """
    if lock is not None:
        return _exclusive(job, lock, out, wait_s, "heavy lock", fd=fd, pid=pid,
                          checkout=checkout)
    locks = _settings(job, floor_of)
    if fcntl is None:  # pragma: no cover (Windows)
        out(f"heavy lock {locks[0]}: this system has no flock; not taken")
        return Held(locks[0], None, None, None)
    limit = wait_limit() if wait_s is None else wait_s
    for slot, path in enumerate(locks):
        ancestor = holding_ancestor(path)
        if ancestor is not None:
            out(f"heavy lock {path}: held by the caller (pid {ancestor}); not taken again")
            return Held(path, None, ancestor, None, slot=slot)
    if fd is not None:
        fds = [fd]
    own = fds is None
    opened = [_open(path) for path in locks] if fds is None else list(fds)[:len(locks)]
    locks = locks[:len(opened)]
    holder = os.getpid() if pid is None else pid
    try:
        slot, waited = _take(job, locks, opened, out, limit, floor_of,
                             _Queue(holder, job, checkout))
    except BaseException:
        if own:
            for number in opened:
                os.close(number)
        raise
    if own:
        for other, number in enumerate(opened):
            if other != slot:
                os.close(number)
    _write_holder(locks[slot], holder, job, checkout)
    before = os.sched_getaffinity(0) if pid is None and hasattr(os, "sched_getaffinity") else None
    cpus = _pin(slot, 0 if pid is None else pid)
    planted, note = memory_source()
    parts = ([f"slot {slot}"] if len(locks) > 1 else []) + (
        [f"processors {_cpus_label(cpus)}"] if cpus else []) + (
        [f"memory from {planted}{note}"] if note else [])  # a variable left set shows
    where = f" ({', '.join(parts)})" if parts else ""
    after = f" after {_span(waited)}" if waited is not None else ""
    out(f"heavy lock {locks[slot]}: taken{after}{where}")
    return Held(locks[slot], opened[slot], None, holder, own, slot=slot,
                cpus_before=before if cpus else None)


def _exclusive(job: str, lock: Path, out: Callable[[str], None], wait_s: float | None,
               label: str, fd: int | None = None, pid: int | None = None,
               checkout: str | None = None, quiet_held: bool = False) -> Held:
    """Take one lock file (or find that this process or an ancestor holds it)."""
    if fcntl is None:  # pragma: no cover (Windows)
        out(f"{label} {lock}: this system has no flock; not taken")
        return Held(lock, None, None, None)
    limit = wait_limit() if wait_s is None else wait_s
    ancestor = holding_ancestor(lock)
    if ancestor is not None:
        if not quiet_held:
            out(f"{label} {lock}: held by the caller (pid {ancestor}); not taken again")
        return Held(lock, None, ancestor, None)
    own = fd is None
    if fd is None:
        fd = _open(lock)
    try:
        started = time.monotonic()
        if not _flock_now(fd):
            out(f"{label} {lock}: held by {describe_holder(lock)}; waiting up to "
                f"{_span(limit)}")
            if not _flock_within(fd, limit):
                raise Refused(f"refused: {job}: the {label} {lock} was not free after "
                              f"{_span(time.monotonic() - started)}; held by "
                              f"{describe_holder(lock)}")
            out(f"{label} {lock}: taken after {_span(time.monotonic() - started)}")
        else:
            out(f"{label} {lock}: taken")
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
    if held.cpus_before is not None:
        with contextlib.suppress(OSError):
            os.sched_setaffinity(0, held.cpus_before)
        held.cpus_before = None


@contextlib.contextmanager
def heavy(
    job: str,
    out: Callable[[str], None] = say,
    wait_s: float | None = None,
    checkout: str | None = None,
    floor_of: str | None = None,
) -> Iterator[Held]:
    """Hold a slot of the heavy-job lock while the block runs."""
    held = acquire(job, out, wait_s, checkout=checkout, floor_of=floor_of)
    try:
        yield held
    finally:
        release(held)


@contextlib.contextmanager
def core_lock(
    job: str,
    out: Callable[[str], None] = say,
    wait_s: float | None = None,
) -> Iterator[Held]:
    """Hold the lock of CDISC CORE while the block runs: one run or step of CORE at a time.

    Held by this process or an ancestor (the step of the gate around its
    runs), it is not taken again and nothing is said. That is per process,
    not per thread: the first block to end lets the lock go, so threads that
    run CORE need one block around all of them, as the step of the gate has
    (specfirst.gen.gate.core_check).
    """
    held = _exclusive(job, core_lock_file(), out, wait_s, "CORE lock", quiet_held=True)
    try:
        yield held
    finally:
        release(held)


# -- stopping one's own job --------------------------------------------------------


def _read_note(path: Path) -> dict | None:
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return found if isinstance(found, dict) and isinstance(found.get("pid"), int) else None


def _notes() -> list[tuple[str, Path, dict, bool]]:
    """Every note of a job of the code: what it does, its file, the note, whether it holds."""
    found = []
    for slot, lock in enumerate(slot_files()):
        note = read_holder(lock)
        if note is not None:
            found.append((f"holding slot {slot} ({lock})", holder_file(lock), note, True))
    folder = waiting_folder()
    for path in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        note = _read_note(path)
        if note is not None:
            found.append(("waiting for a slot", path, note, False))
    return found


def _tree(pid: int, proc: Path = Path("/proc")) -> list[int]:
    """The process and every process under it, the process first."""
    children: dict[int, list[int]] = {}
    try:
        pids = sorted(int(entry) for entry in os.listdir(proc) if entry.isdigit())
    except OSError:
        pids = []
    for each in pids:
        parent = _parent(each, proc)
        if parent is not None:
            children.setdefault(parent, []).append(each)
    found: list[int] = []
    todo = [pid]
    while todo:
        current = todo.pop(0)
        if current not in found:
            found.append(current)
            todo.extend(children.get(current, []))
    return found


def _forget(path: Path, pid: int) -> None:
    """Remove a note when it still names the process."""
    note = _read_note(path)
    if note is not None and note["pid"] == pid:
        with contextlib.suppress(OSError):
            path.unlink()


def cancel(job: str, holder: bool = False, out: Callable[[str], None] = say,
           root: Path | None = None) -> int:
    """Stop the jobs named `job`, the name as given, of this checkout; how many were signalled.

    The second amendment of ADR-034. A job's note names its checkout (the full
    path, `root`) and its process with its start. A job of another checkout, or
    whose checkout is not recorded, is never stopped, nor a process that is not
    the one recorded (a pid is used again), nor a job that holds a slot unless
    `holder`. SIGTERM goes to the job's process and every process under it; the
    clean-clone script then deletes its clone and lets its slot go, which can
    take minutes. A note that names no live job (its process has ended, or its
    pid is another process's now) is removed: a job ended by a signal leaves
    its note (review J2 of pass 4). `root`: this checkout (`code_root`).
    """
    mine = root if root is not None else code_root()
    stopped = 0
    named = False
    for what, path, note, holds in _notes():
        if note.get("job") != job:
            continue
        named = True
        pid = note["pid"]
        recorded = note.get("root")
        place = note.get("checkout") or (Path(recorded).name if recorded else "a checkout "
                                         "not recorded")
        name = f"pid {pid}: {job}, {what}, in {place}"
        if mine is None or not recorded or Path(recorded) != Path(mine):
            why = ("this code is not in a checkout" if mine is None
                   else "its checkout is not recorded" if not recorded
                   else "a job of another checkout")
            out(f"not stopped: {name}: {why}")
            continue
        if not _alive(pid):
            _forget(path, pid)
            out(f"not stopped: {name}: it has ended (its note is removed)")
            continue
        start = note.get("start")
        if start is None:
            out(f"not stopped: {name}: the process is not the one recorded (its start time is "
                "not recorded)")
            continue
        if process_start(pid) != start:
            _forget(path, pid)
            out(f"not stopped: {name}: the process is not the one recorded (its start time "
                "differs; its note is removed)")
            continue
        if holds and not holder:
            out(f"not stopped: {name}: a holder is stopped only with --holder")
            continue
        for member in _tree(pid):
            if member != os.getpid():
                with contextlib.suppress(OSError):
                    os.kill(member, signal.SIGTERM)
        _forget(path, pid)
        out(f"SIGTERM sent to {name}; and to every process under it")
        stopped += 1
    if not named:
        out(f"no job named '{job}' of this checkout holds or waits for a slot")
    return stopped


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
    try:
        memory = available_memory()
    except Refused as error:  # doctor never fails on the numbers
        parts.append(str(error))
    else:
        parts.append(f"{_gb(memory)} of memory available{memory_source()[1]}"
                     if memory is not None else "available memory not known")
    lines = ["; ".join(parts)]
    try:
        locks = slot_files()
    except Refused as error:
        return [*lines, str(error)]
    for slot, lock in enumerate(locks):
        cpus = slot_cpus(slot)
        where = f"processors {_cpus_label(cpus)}" if cpus else "no processors of its own here"
        state = "no flock on this system" if fcntl is None else _state(lock)
        waiting = waiting_by_hand(lock) if fcntl is not None else []
        if waiting:
            state += "; waiting by hand: " + ", ".join(f"pid {pid}" for pid in waiting)
        lines.append(f"heavy lock slot {slot} {lock} ({where}): {state}")
    core = core_lock_file()
    state = "no flock on this system" if fcntl is None else _state(core)
    lines.append(f"CORE lock {core}: {state}")
    return lines + queue_report()


def queue_report() -> list[str]:
    """The waiters of the code in the order of the queue, one line each, then those of code
    before the third amendment, which have no place in it; nothing when none waits."""
    lines = [f"heavy lock queue {place}: {_named(ticket.note)}"
             for place, ticket in enumerate(tickets(), start=1)]
    old = _waiting_by_old_code()
    if old:
        lines.append("heavy lock waiting without a place in the queue (code before the third "
                     "amendment of ADR-034): " + "; ".join(_named(note) for note in old))
    return lines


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
    locks = slot_files()
    held = next(((lock, holder) for lock in locks
                 if (holder := holding_ancestor(lock)) is not None), None)
    if held is None:
        names = " or ".join(str(lock) for lock in locks)
        out(f"heavy lock {names}: NOT held for this run; `specfirst gate` takes it")
        ok = False
    else:
        out(f"heavy lock {held[0]}: held for this run by pid {held[1]}")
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
    commands.add_parser("report", help="free disk, available memory, the slots, the CORE lock")
    commands.add_parser("lock-path", help="print the path of slot 0 of the heavy lock")
    commands.add_parser("slot-paths", help="print the paths of the slots, one per line")
    p_require = commands.add_parser("require", help="hold the machine to the floor of a job")
    p_require.add_argument("job")
    p_require.add_argument("--path", action="append", default=[], metavar="LABEL=PATH")
    p_require.add_argument("--workers", type=int, default=1)
    p_hold = commands.add_parser("hold", help="run a command under the heavy lock")
    p_hold.add_argument("job")
    p_hold.add_argument("rest", nargs=argparse.REMAINDER, metavar="-- COMMAND")
    p_lock = commands.add_parser("lock", help="put a slot of the heavy lock on an open file of "
                                              "the caller: one --fd per slot, in their order")
    p_lock.add_argument("--fd", type=int, action="append", required=True)
    p_lock.add_argument("--job", required=True)
    p_lock.add_argument("--pid", type=int, required=True)
    p_lock.add_argument("--checkout")
    p_lock.add_argument("--floor", choices=sorted(FLOORS),
                        help="the job whose memory floor a slot after the first asks")
    p_release = commands.add_parser("release", help="remove the note beside the slot")
    p_release.add_argument("--pid", type=int, required=True)
    p_cancel = commands.add_parser("cancel", help="stop a job of this checkout, named exactly, "
                                                  "that holds or waits for a slot")
    p_cancel.add_argument("job")
    p_cancel.add_argument("--holder", action="store_true",
                          help="stop it also when it holds a slot")
    args = parser.parse_args(argv)
    try:
        if args.command == "report":
            for line in report():
                print(line)
            return 0
        if args.command == "lock-path":
            print(lock_file())
            return 0
        if args.command == "slot-paths":
            for path in slot_files():
                print(path)
            return 0
        if args.command == "require":
            for line in require(args.job, _paths(args.path), args.workers):
                print(f"resources: {line}")
            return 0
        if args.command == "lock":
            acquire(args.job, fds=args.fd, pid=args.pid, checkout=args.checkout,
                    floor_of=args.floor)
            return 0
        if args.command == "release":
            for path in slot_files():
                remove_holder(path, args.pid)
            return 0
        if args.command == "cancel":
            return 0 if cancel(args.job, holder=args.holder) else 1
        rest = args.rest[1:] if args.rest[:1] == ["--"] else args.rest
        if not rest:
            parser.error("hold: no command")
        # The note names the checkout, as a gate's does (review J3 c of pass 4).
        here = code_root()
        with heavy(args.job, checkout=here.name if here is not None else None,
                   floor_of=args.job if args.job in FLOORS else None):
            sys.stdout.flush()
            return subprocess.call(rest)
    except Refused as error:
        print(error)
        return REFUSED


if __name__ == "__main__":
    sys.exit(main())
