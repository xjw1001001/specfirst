"""Resources before a heavy job (issue #54): the floors, the heavy-job lock.

Every lock here is a file of the test's own. The lock of the machine is
never taken: tests/conftest.py points SPECFIRST_HEAVY_LOCK at a temporary
file for every test.
"""

from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from specfirst import cdisccore, cli, resources
from specfirst.resources import GB, Refused

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="flock and /proc are Linux's")

# A test waits for an event: a line of the job, a file, a process that ends. A limit only stops
# one that hangs, and a test that passes never waits for it, so it is long: limits of 15 and
# 20 s and a pause of 0.5 s failed four gates on a busy machine on 2026-12-23, and the code was
# right each time.
HANG_S = 300.0
# This process must be there until its test ends it, so it lasts longer than any limit.
STAYS = ["sleep", "900"]


def fake_statvfs(free: dict[str, float], default_gb: float = 500.0):
    """os.statvfs with planted free space: the longest folder of `free` that holds the path."""

    def statvfs(path):
        text = str(path)
        best = max((key for key in free if text == key or text.startswith(key.rstrip("/") + "/")),
                   key=len, default=None)
        gb = default_gb if best is None else free[best]
        return SimpleNamespace(f_bavail=int(gb * GB) // 4096, f_frsize=4096)

    return statvfs


@pytest.fixture
def machine(monkeypatch, tmp_path):
    """A machine with plenty of everything, not under WSL; tests plant what is small."""
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal: 16238712 kB\nMemFree: 200000 kB\nMemAvailable: 15393996 kB\n",
                       encoding="ascii")
    monkeypatch.setattr(resources, "_MEMINFO", meminfo)
    monkeypatch.setattr(resources, "host_drive", lambda: None)
    monkeypatch.delenv("SPECFIRST_FLOORS", raising=False)
    return SimpleNamespace(meminfo=meminfo, tmp=tmp_path)


# -- floors ------------------------------------------------------------------------


def test_every_job_has_a_floor_and_an_unknown_job_is_refused():
    assert set(resources.FLOORS) == {"clean-clone", "gate", "build", "core"}
    assert resources.FLOORS["clean-clone"].disk_gb == 8.0
    assert resources.FLOORS["core"].memory_gb == 2.0
    with pytest.raises(Refused, match="no floor is defined for the job 'nap'"):
        resources.require("nap")


def test_above_the_floor_the_lines_give_the_numbers(machine, monkeypatch):
    build = machine.tmp / "build"
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({str(machine.tmp): 912.7}))
    lines = resources.require("gate", [("the build path", build)])
    assert lines == ["912.7 GB free on the build path, floor 2 GB",
                     "15.8 GB of memory available, floor 1 GB"]


def test_a_planted_small_statvfs_refuses_the_job(machine, monkeypatch):
    clone = machine.tmp / "clones"
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({str(machine.tmp): 5.1}))
    with pytest.raises(Refused) as refused:
        resources.require("clean-clone", [("the build path", clone)])
    assert str(refused.value) == ("refused: clean-clone: 5.1 GB free on the build path, "
                                  "8 GB needed")
    # The same disk is enough for a job with a lower floor.
    assert resources.require("gate", [("the build path", clone)])


def test_a_refused_job_does_no_work(machine, monkeypatch, capsys):
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({str(machine.tmp): 0.3}))
    ran = []
    code = cli._heavy(machine.tmp, "gate", "demo", machine.tmp / "build", lambda: ran.append(1))
    assert code == resources.REFUSED == 75 and ran == []
    assert "refused: gate: 0.3 GB free on the build path, 2 GB needed" in capsys.readouterr().out
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({}))
    assert cli._heavy(machine.tmp, "gate", "demo", machine.tmp / "build", lambda: 0) == 0


def test_memory_is_what_is_available_not_what_is_free(machine):
    # MemFree is small and MemAvailable large: the cache can be reclaimed, the job starts.
    assert resources.require("gate")
    machine.meminfo.write_text("MemFree: 14000000 kB\nMemAvailable: 600000 kB\n",
                               encoding="ascii")
    with pytest.raises(Refused, match="0.6 GB of memory available, 1 GB needed"):
        resources.require("gate")


def test_the_memory_floor_is_per_worker(machine):
    machine.meminfo.write_text("MemAvailable: 5000000 kB\n", encoding="ascii")
    assert resources.require("core", workers=2)
    with pytest.raises(Refused, match=r"5.1 GB of memory available, 8 GB needed \(4 workers\)"):
        resources.require("core", workers=4)


def test_a_system_without_the_number_is_not_refused_for_memory(machine):
    machine.meminfo.unlink()  # Linux here: no vm_stat is tried
    assert resources.require("gate") == ["available memory: not known on this system, "
                                         "not checked"]


def test_under_wsl_the_host_drive_of_the_disk_is_held_to_its_floor(machine, monkeypatch):
    mount = machine.tmp / "mnt"
    host, data, inside = mount / "c", mount / "d" / "work" / "build", machine.tmp / "scratch"
    for folder in (host, data, inside):
        folder.mkdir(parents=True)
    monkeypatch.setenv("SPECFIRST_DRIVE_MOUNT", str(mount))
    monkeypatch.setattr(resources, "host_drive", lambda: (host, "registry"))
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({str(host): 5.1}))
    # A folder on a Windows drive does not grow the WSL disk: the host drive is not asked.
    assert len(resources.require("clean-clone", [("the folder of the clone", data)])) == 2
    with pytest.raises(Refused) as refused:
        resources.require("clean-clone", [("the folder of the clone", inside)])
    assert str(refused.value) == (
        "refused: clean-clone: 5.1 GB free on the host drive C: that holds the WSL disk "
        "(registry), 8 GB needed")


def test_floors_can_be_set_for_a_run_and_a_bad_entry_is_an_error(machine, monkeypatch):
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({}, default_gb=50.0))
    monkeypatch.setenv("SPECFIRST_FLOORS", "gate.disk=80, clean-clone.memory=1")
    with pytest.raises(Refused, match=r"50.0 GB free on x, 80 GB needed \(from SPECFIRST_FLOORS\)"):
        resources.require("gate", [("x", machine.tmp)])
    assert resources.require("build", [("x", machine.tmp)])  # another job keeps its floor
    for bad in ("gate.disk", "gate.cpu=1", "nap.disk=1", "gate.disk=-1"):
        monkeypatch.setenv("SPECFIRST_FLOORS", bad)
        with pytest.raises(Refused, match="SPECFIRST_FLOORS: cannot read"):
            resources.require("gate")


def test_core_refuses_to_run_under_its_memory_floor(machine, monkeypatch, root, tmp_path):
    python = tmp_path / "core" / "bin" / "python"
    source = tmp_path / "core" / "source"
    python.parent.mkdir(parents=True)
    source.mkdir()
    python.write_text("", encoding="ascii")
    (source / "core.py").write_text("", encoding="ascii")
    monkeypatch.setattr(cdisccore, "python_path", lambda root: python)
    monkeypatch.setattr(cdisccore, "source_dir", lambda root: source)
    started = []
    monkeypatch.setattr(cdisccore.subprocess, "run", lambda *a, **k: started.append(a))
    machine.meminfo.write_text("MemAvailable: 900000 kB\n", encoding="ascii")
    with pytest.raises(cdisccore.CoreError, match="refused: core: 0.9 GB of memory available, "
                                                  "2 GB needed"):
        cdisccore.validate(root, [], tmp_path / "report")
    assert started == []


# -- the sources of the numbers ----------------------------------------------------

# `reg query HKCU\...\Lxss /s` prints one block per distribution (typed here in its
# format, with folders that no machine of ours has).
LXSS = (
    "\r\n"
    "HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Lxss\r\n"
    "    DefaultDistribution    REG_SZ    {11111111-1111-1111-1111-111111111111}\r\n"
    "\r\n"
    "HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Lxss\\{1111}\r\n"
    "    State    REG_DWORD    0x1\r\n"
    "    DistributionName    REG_SZ    other-distribution\r\n"
    "    BasePath    REG_SZ    \\\\?\\E:\\wsl\\other\r\n"
    "\r\n"
    "HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Lxss\\{2222}\r\n"
    "    State    REG_DWORD    0x1\r\n"
    "    DistributionName    REG_SZ    Ubuntu-24.04\r\n"
    "    BasePath    REG_SZ    D:\\wsl\\Ubuntu 24\r\n"
    "\r\n"
)


def test_the_host_drive_is_read_from_the_registry_listing():
    assert resources.lxss_drive(LXSS, "Ubuntu-24.04") == "d"
    assert resources.lxss_drive(LXSS, "other-distribution") == "e"
    assert resources.lxss_drive(LXSS, "no-such-distribution") is None


def test_the_host_drive_can_be_named_and_is_none_outside_wsl(monkeypatch, tmp_path):
    resources.host_drive.cache_clear()
    monkeypatch.setattr(resources, "is_wsl", lambda: False)
    assert resources.host_drive() is None
    resources.host_drive.cache_clear()
    monkeypatch.setattr(resources, "is_wsl", lambda: True)
    monkeypatch.setenv("SPECFIRST_HOST_DRIVE", str(tmp_path))
    assert resources.host_drive() == (tmp_path, "SPECFIRST_HOST_DRIVE")
    resources.host_drive.cache_clear()


def test_the_host_drive_is_asked_of_windows_when_nobody_names_it(monkeypatch, tmp_path):
    """`reg.exe` is a stand-in here, so that no Windows program has to start."""
    for folder in ("bin", "mnt/c", "mnt/d"):
        (tmp_path / folder).mkdir(parents=True)
    reg = tmp_path / "bin" / "reg.exe"
    (tmp_path / "listing").write_text(LXSS, encoding="ascii")
    reg.write_text(f"#!/bin/sh\ncat '{tmp_path / 'listing'}'\n", encoding="ascii")
    reg.chmod(0o755)
    monkeypatch.setenv("PATH", f"{reg.parent}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("SPECFIRST_DRIVE_MOUNT", str(tmp_path / "mnt"))
    monkeypatch.delenv("SPECFIRST_HOST_DRIVE")
    monkeypatch.setattr(resources, "is_wsl", lambda: True)
    for distribution, found in (("Ubuntu-24.04", ("d", "registry")), ("other", ("c", "assumed"))):
        monkeypatch.setenv("WSL_DISTRO_NAME", distribution)
        resources.host_drive.cache_clear()
        assert resources.host_drive() == (tmp_path / "mnt" / found[0], found[1])
    resources.host_drive.cache_clear()


def test_no_test_asks_windows_for_the_host_drive(monkeypatch):
    """tests/conftest.py names a folder for every test. Without it each job a test starts asks
    a program of Windows, which took over 20 s on 2026-12-23 and failed two gates."""
    resources.host_drive.cache_clear()
    monkeypatch.setattr(resources, "is_wsl", lambda: True)
    drive, how = resources.host_drive()
    resources.host_drive.cache_clear()
    assert how == "SPECFIRST_HOST_DRIVE" and drive.is_dir()


VM_STAT = """Mach Virtual Memory Statistics: (page size of 16384 bytes)
Pages free:                               10000.
Pages active:                            300000.
Pages inactive:                           20000.
Pages speculative:                         3000.
Pages throttled:                              0.
Pages wired down:                        100000.
Pages purgeable:                           4000.
"""


def test_available_memory_on_macos_counts_purgeable_pages():
    assert resources.vm_stat_available(VM_STAT) == 16384 * (10000 + 20000 + 3000 + 4000)
    assert resources.vm_stat_available("no such output") is None
    assert resources.meminfo_available("MemFree: 5 kB\n") is None


def test_free_bytes_asks_the_nearest_folder_that_exists(tmp_path, monkeypatch):
    # The folder asked is held, not two readings of a disk that other jobs write to: the free
    # bytes of /tmp moved by 4096 between two calls in a gate on the shared machine (lesson 158).
    asked = []

    def statvfs(path):
        asked.append(Path(path))
        return SimpleNamespace(f_bavail=7, f_frsize=4096)

    monkeypatch.setattr(resources.os, "statvfs", statvfs)
    assert resources.free_bytes(tmp_path / "not" / "yet" / "made") == 7 * 4096
    assert resources.free_bytes(tmp_path) == 7 * 4096
    assert asked == [tmp_path, tmp_path]


def test_the_report_gives_numbers_and_a_line_per_slot_and_for_core(machine, monkeypatch,
                                                                    tmp_path):
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({}, default_gb=912.7))
    monkeypatch.setattr(resources.os, "cpu_count", lambda: 32)
    monkeypatch.delenv("SPECFIRST_HEAVY_SLOTS", raising=False)
    lines = resources.report(tmp_path)
    assert lines[0].startswith("912.7 GB free on the build path; 912.7 GB free on the temporary "
                               "folder; 15.8 GB of memory available")
    first, *others = resources.slot_files()
    assert len(others) == 3  # the second amendment: four slots
    assert lines[1:] == [f"heavy lock slot 0 {first} (processors 0-3): free",
                         *(f"heavy lock slot {k} {path} (processors {4 * k}-{4 * k + 3}): free"
                           for k, path in enumerate(others, start=1)),
                         f"CORE lock {resources.core_lock_file()}: free"]
    with resources.heavy("report demo", lambda line: None):
        assert resources.report(tmp_path)[1] == (f"heavy lock slot 0 {first} (processors 0-3): "
                                                 "held by the caller")


# -- the heavy-job lock ------------------------------------------------------------


def environment(lock: Path, root: Path, **more: str) -> dict[str, str]:
    env = {**os.environ, "SPECFIRST_HEAVY_LOCK": str(lock), "PYTHONPATH": str(root / "src"),
           "PYTHONDONTWRITEBYTECODE": "1"}
    env.pop("SPECFIRST_HEAVY_WAIT", None)
    env.update(more)
    return env


def hold(job: str, *command: str) -> list[str]:
    return [sys.executable, "-m", "specfirst.resources", "hold", job, "--", *command]


def until(done, seconds: float = HANG_S) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if done():
            return True
        time.sleep(0.02)
    return False


@pytest.fixture
def lock(tmp_path, monkeypatch) -> Path:
    """One slot: the tests of the lock itself, as flock(1) and the code share it."""
    path = tmp_path / "lockdir" / "heavy.lock"
    path.parent.mkdir()
    monkeypatch.setenv("SPECFIRST_HEAVY_LOCK", str(path))
    monkeypatch.setenv("SPECFIRST_HEAVY_SLOTS", "1")
    return path


@pytest.fixture
def slots(tmp_path, monkeypatch) -> list[Path]:
    """The two slots of the heavy lock (the amendment of ADR-034), files of the test.

    No reserve of memory for slot 1 unless a test plants one, and no
    processors set unless a test asks (tests/conftest.py turns that off). A
    wait in this process lasts at most two minutes (tests/conftest.py).
    """
    path = tmp_path / "lockdir" / "heavy.lock"
    path.parent.mkdir()
    monkeypatch.setenv("SPECFIRST_HEAVY_LOCK", str(path))
    monkeypatch.setenv("SPECFIRST_HEAVY_SLOTS", "2")
    monkeypatch.setenv("SPECFIRST_SLOT_RESERVE", "0")
    return [path, path.with_name("heavy.1.lock")]


@pytest.fixture
def four_slots(tmp_path, monkeypatch) -> list[Path]:
    """The four slots of the second amendment of ADR-034, files of the test, as `slots`."""
    path = tmp_path / "lockdir" / "heavy.lock"
    path.parent.mkdir()
    monkeypatch.setenv("SPECFIRST_HEAVY_LOCK", str(path))
    monkeypatch.setenv("SPECFIRST_HEAVY_SLOTS", "4")
    monkeypatch.setenv("SPECFIRST_SLOT_RESERVE", "0")
    return [path] + [path.with_name(f"heavy.{k}.lock") for k in range(1, 4)]


def spoken(command: list[str], env: dict[str, str], out: Path) -> subprocess.Popen:
    """Start a job whose lines go to a file, so that a test can wait for one of them."""
    with out.open("w", encoding="utf-8") as lines:
        return subprocess.Popen(command, env=env, stdout=lines, text=True)


def says_it_waits(out: Path) -> bool:
    """The line of a job of the code that has found every slot held, before it sleeps."""
    return "; waiting up to " in out.read_text(encoding="utf-8")


def waits(job: subprocess.Popen, seen) -> bool:
    """Whether the job waits; `seen` is the event that shows it. A job that ends first fails
    at once, not at the limit."""
    assert until(lambda: seen() or job.poll() is not None)
    # One that goes on all the same would do it now. This pause can only miss that on a slow
    # machine; no test needs it to pass.
    time.sleep(0.5)
    return job.poll() is None


class Slept:
    """The time of `resources` in a test of how long it waits: only its own sleeps count. So the
    wait is exact on any machine, where a limit in real time would let a longer one pass."""

    def __init__(self) -> None:
        self.passed, self.waits = 0.0, []

    def __getattr__(self, name: str):
        return getattr(time, name)

    def monotonic(self) -> float:
        return self.passed

    def waited(self, seconds: float) -> None:
        self.waits.append(seconds)
        self.passed += seconds
        assert len(self.waits) < 50, "the wait does not end"

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)
        self.waited(seconds)


def a_holder(tmp_path: Path, name: str) -> tuple[str, Path, Path]:
    """A shell command that says it started, then holds until it is released."""
    started, go = tmp_path / f"{name}.started", tmp_path / f"{name}.release"
    order = tmp_path / "order"
    script = (f"echo yes > '{started}'; while [ ! -e '{go}' ]; do sleep 0.02; done; "
              f"echo {name} >> '{order}'")
    return script, started, go


def test_the_lock_file_is_the_one_of_the_machine_unless_named(monkeypatch, tmp_path):
    monkeypatch.delenv("SPECFIRST_HEAVY_LOCK")
    assert str(resources.DEFAULT_LOCK) == "/run/lock/specfirst-heavy.lock"
    if resources.DEFAULT_LOCK.parent.is_dir():
        assert resources.lock_file() == resources.DEFAULT_LOCK
    monkeypatch.setenv("SPECFIRST_HEAVY_LOCK", str(tmp_path / "x.lock"))
    assert resources.lock_file() == tmp_path / "x.lock"


@pytest.mark.parametrize("first, second", [("code", "code"), ("hand", "code"), ("code", "hand")])
def test_of_two_heavy_jobs_the_second_waits_then_runs(lock, root, tmp_path, first, second):
    """In code and by hand (`flock FILE command`) the same lock: either way round."""
    env = environment(lock, root)
    script, started, go = a_holder(tmp_path, "first")
    order = tmp_path / "order"

    def job(how: str, name: str, command: str) -> list[str]:
        if how == "hand":
            return ["flock", str(lock), "sh", "-c", command]
        return hold(name, "sh", "-c", command)

    one = subprocess.Popen(job(first, "first", script), env=env, stdout=subprocess.PIPE,
                           text=True)
    try:
        assert until(started.exists)
        said = tmp_path / "second.out"
        two = spoken(job(second, "second", f"echo second >> '{order}'"), env, said)
        # flock(1) says nothing: it is seen with the lock's file open and no lock on it.
        assert waits(two, lambda: says_it_waits(said) if second == "code"
                     else resources.waiting_by_hand(lock) == [two.pid])
        assert not order.exists()
        if first == "code":
            note = json.loads(resources.holder_file(lock).read_text(encoding="utf-8"))
            assert note["pid"] == one.pid and note["job"] == "first"
            # The second amendment: the checkout the code runs from and the start of the
            # process, for `cancel`; no command line. `hold` names its checkout too (J3 c).
            assert set(note) == {"pid", "job", "since", "checkout", "root", "start"}
            assert note["root"] == str(resources.code_root())
            assert note["checkout"] == resources.code_root().name
            assert note["start"] == resources.process_start(one.pid)
        go.write_text("", encoding="ascii")
        two.wait(timeout=HANG_S)
        out_two = said.read_text(encoding="utf-8")
        out_one = one.communicate(timeout=HANG_S)[0]
    finally:
        go.write_text("", encoding="ascii")
        one.wait(timeout=HANG_S)
    assert one.returncode == 0 and two.returncode == 0
    assert order.read_text(encoding="ascii").split() == ["first", "second"]  # then it runs
    if first == "code":
        assert f"heavy lock {lock}: taken" in out_one
    if second == "code":
        who = (f"pid {one.pid}: first in {root.name}, since " if first == "code"
               else f"pid {one.pid} (flock), wrapped by hand")
        assert f"heavy lock {lock}: held by {who}" in out_two
        assert "waiting up to 360 min" in out_two and "taken after" in out_two
    assert not resources.holder_file(lock).exists()  # the note goes with the lock


def test_the_lock_is_freed_when_its_holder_is_killed(lock, root, tmp_path):
    env = environment(lock, root)
    script, started, _ = a_holder(tmp_path, "killed")
    holder = subprocess.Popen(hold("killed", "sh", "-c", script), env=env,
                              stdout=subprocess.DEVNULL, start_new_session=True)
    try:
        assert until(started.exists)
        assert subprocess.run(["flock", "-n", str(lock), "true"]).returncode == 1  # held
        os.kill(holder.pid, signal.SIGKILL)  # the holder only: its command lives on
        holder.wait(timeout=HANG_S)
        done = subprocess.run(hold("next", "echo", "ran"), env=env, capture_output=True,
                              text=True, timeout=HANG_S)
        assert done.returncode == 0 and done.stdout.splitlines()[-1] == "ran"
        assert "waiting" not in done.stdout  # at once, while the command still runs
        assert f"heavy lock {lock}: taken" in done.stdout
    finally:  # the command is not released first: it could end before the signal comes
        os.killpg(holder.pid, signal.SIGKILL)


def test_a_lock_kept_after_its_taker_ended_is_held(lock, tmp_path):
    """The clean-clone script's lock: `resources lock --fd N` (here `flock 9`) takes it
    on the script's open file and ends. /proc/locks then leaves the lock out, and a
    state read from it alone said "free" (lesson 126)."""
    started, go = tmp_path / "started", tmp_path / "go"
    lock.touch()
    keeper = subprocess.Popen(
        ["bash", "-c", f"exec 9<'{lock}' && flock -x 9 && : > '{started}' && "
                       f"while [ ! -e '{go}' ]; do sleep 0.05; done"])
    try:
        assert until(started.exists)
        assert subprocess.run(["flock", "-n", str(lock), "true"]).returncode == 1  # held
        expected = f"held by pid {keeper.pid} (bash), on an open file whose taker has ended"
        assert resources._state(lock) == expected
    finally:
        go.write_text("", encoding="ascii")
        keeper.wait(timeout=HANG_S)
    assert resources._state(lock) == "free"


def test_the_wait_has_a_limit(lock, root, tmp_path):
    script, started, go = a_holder(tmp_path, "slow")
    holder = subprocess.Popen(["flock", str(lock), "sh", "-c", script])
    try:
        assert until(started.exists)
        ran = tmp_path / "ran"
        done = subprocess.run(hold("late", "sh", "-c", f"echo yes > '{ran}'"), capture_output=True,
                              env=environment(lock, root, SPECFIRST_HEAVY_WAIT="0.4"), text=True,
                              timeout=HANG_S)
    finally:
        go.write_text("", encoding="ascii")
        holder.wait(timeout=HANG_S)
    assert done.returncode == 75 and not ran.exists()
    assert "; waiting up to 0 s\n" in done.stdout  # 0.4 s, not 0.4 min
    # How long it took is the machine's: 0 s here, 1 s and more on a busy one.
    assert re.search(rf"^refused: late: the heavy lock {re.escape(str(lock))} was not free after "
                     r"\d+ (s|min); held by pid ", done.stdout, re.M), done.stdout
    assert "(flock), wrapped by hand" in done.stdout


@pytest.mark.parametrize("outer", ["hand", "code", "hand, file closed"])
def test_a_job_whose_caller_holds_the_lock_does_not_take_it_again(lock, root, outer):
    """The wrapper is an ancestor: found although the job did not inherit its open file."""
    inner = hold("inner", "echo", "ran inside")
    if outer == "code":
        command = hold("outer", *inner)
    elif outer == "hand":
        command = ["flock", str(lock), *inner]
    else:
        command = ["flock", str(lock), "sh", "-c", 'exec 3<&- 4<&- 5<&-; exec "$@"', "sh", *inner]
    done = subprocess.run(command, env=environment(lock, root, SPECFIRST_HEAVY_WAIT="2"),
                          capture_output=True, text=True, timeout=HANG_S)
    assert done.returncode == 0, done.stdout + done.stderr
    lines = done.stdout.splitlines()
    assert lines[-1] == "ran inside"
    assert lines[-2].startswith(f"heavy lock {lock}: held by the caller (pid ")
    assert lines[-2].endswith("; not taken again")


def test_in_one_process_the_lock_is_taken_once(lock):
    said: list[str] = []
    with resources.heavy("outer", said.append) as outer:
        assert outer.fd is not None and resources.holding_ancestor(lock) == os.getpid()
        assert resources.report()[1].startswith(f"heavy lock slot 0 {lock} (processors ")
        assert resources.report()[1].endswith("): held by the caller")
        with resources.heavy("inner", said.append) as inner:
            assert inner.fd is None and inner.ancestor == os.getpid()
        assert resources.read_holder(lock)["job"] == "outer"  # the inner job left the note
    assert resources.holding_ancestor(lock) is None and resources.read_holder(lock) is None
    assert said == [f"heavy lock {lock}: taken",
                    f"heavy lock {lock}: held by the caller (pid {os.getpid()}); not taken again"]


def test_a_note_of_a_holder_that_ended_is_not_believed(lock, tmp_path):
    script, started, go = a_holder(tmp_path, "hand")
    resources.holder_file(lock).parent.mkdir(exist_ok=True)
    resources.holder_file(lock).write_text('{"pid": 1, "job": "old", "since": "then"}\n',
                                           encoding="utf-8")
    holder = subprocess.Popen(["flock", str(lock), "sh", "-c", script])
    try:
        assert until(started.exists)
        assert resources.describe_holder(lock) == f"pid {holder.pid} (flock), wrapped by hand"
    finally:
        go.write_text("", encoding="ascii")
        holder.wait(timeout=HANG_S)


def test_the_lock_can_be_put_on_an_open_file_of_a_shell(lock, root, tmp_path):
    """What scripts/clean_clone_gate.sh does: the shell keeps the lock after the helper ends."""
    env = environment(lock, root)
    started, go = tmp_path / "started", tmp_path / "release"
    script = (
        f': >> "{lock}"; exec 9< "{lock}"; '
        f'"{sys.executable}" -m specfirst.resources lock --fd 9 --job "a script" --pid $$ '
        f'--checkout here || exit $?; echo yes > "{started}"; '
        f'while [ ! -e "{go}" ]; do sleep 0.02; done; '
        f'"{sys.executable}" -m specfirst.resources release --pid $$'
    )
    shell = subprocess.Popen(["bash", "-c", script], env=env, stdout=subprocess.PIPE, text=True)
    try:
        assert until(started.exists)
        assert resources.holds_lock(shell.pid, lock)
        assert resources.describe_holder(lock).startswith(f"pid {shell.pid}: a script in here, ")
        assert subprocess.run(["flock", "-n", str(lock), "true"]).returncode == 1
    finally:
        go.write_text("", encoding="ascii")
        shell.wait(timeout=HANG_S)
    assert shell.returncode == 0 and not resources.holder_file(lock).exists()
    assert subprocess.run(["flock", "-n", str(lock), "true"]).returncode == 0


def test_a_thread_waits_for_the_lock_without_a_signal(lock, monkeypatch):
    """Outside the main thread there is no alarm: the wait asks again until its limit."""
    import fcntl

    lock.write_bytes(b"")
    first = os.open(lock, os.O_RDONLY)
    second = os.open(lock, os.O_RDONLY)
    fcntl.flock(first, fcntl.LOCK_EX)
    results: list[bool] = []
    clock = Slept()
    monkeypatch.setattr(resources, "time", clock)
    try:
        thread = threading.Thread(target=lambda: results.append(
            resources._flock_within(second, 0.3)))
        thread.start()
        thread.join(timeout=HANG_S)
        assert results == [False] and clock.passed == pytest.approx(0.3)
        threading.Timer(0.2, lambda: os.close(first)).start()
        thread = threading.Thread(target=lambda: results.append(
            resources._flock_within(second, HANG_S)))
        thread.start()
        thread.join(timeout=HANG_S)
        assert results == [False, True]
    finally:
        os.close(second)


def test_the_wait_in_the_main_thread_ends_by_an_alarm_and_restores_the_handler(lock,
                                                                               monkeypatch):
    import fcntl

    lock.write_bytes(b"")
    first = os.open(lock, os.O_RDONLY)
    second = os.open(lock, os.O_RDONLY)
    fcntl.flock(first, fcntl.LOCK_EX)
    before = signal.getsignal(signal.SIGALRM)
    asked: list[float] = []
    setitimer = signal.setitimer

    def seen(which: int, seconds: float):
        asked.append(seconds)
        return setitimer(which, seconds)

    monkeypatch.setattr(signal, "setitimer", seen)
    try:
        began = time.monotonic()
        assert resources._flock_within(second, 0.3) is False
        assert time.monotonic() - began > 0.25
        # When it rings is the kernel's and the machine's; what is asked of it is the code's.
        assert asked == [0.3, 0]
        assert signal.getsignal(signal.SIGALRM) is before
        os.close(first)
        assert resources._flock_within(second, 5) is True
    finally:
        os.close(second)


# -- two slots and the CORE lock (the amendment of ADR-034) ------------------------


def released(*holders: tuple[subprocess.Popen, Path]) -> None:
    for _, go in holders:
        go.write_text("", encoding="ascii")
    for process, _ in holders:
        process.wait(timeout=HANG_S)


def held_by_hand(path: Path, tmp_path: Path, name: str) -> tuple[subprocess.Popen, Path]:
    script, started, go = a_holder(tmp_path, name)
    process = subprocess.Popen(["flock", str(path), "sh", "-c", script])
    assert until(started.exists)
    return process, go


def test_the_slots_are_the_lock_and_a_numbered_file_beside_it(monkeypatch, tmp_path):
    monkeypatch.delenv("SPECFIRST_HEAVY_SLOTS", raising=False)
    monkeypatch.delenv("SPECFIRST_HEAVY_LOCK")
    assert resources.SLOTS == 4
    if resources.DEFAULT_LOCK.parent.is_dir():
        assert resources.slot_files() == [Path("/run/lock/specfirst-heavy.lock"),
                                          Path("/run/lock/specfirst-heavy.1.lock"),
                                          Path("/run/lock/specfirst-heavy.2.lock"),
                                          Path("/run/lock/specfirst-heavy.3.lock")]
        assert resources.core_lock_file() == Path("/run/lock/specfirst-core.lock")
    monkeypatch.setenv("SPECFIRST_HEAVY_LOCK", str(tmp_path / "x.lock"))
    assert resources.slot_files() == [tmp_path / "x.lock", tmp_path / "x.1.lock",
                                      tmp_path / "x.2.lock", tmp_path / "x.3.lock"]
    monkeypatch.setenv("SPECFIRST_HEAVY_SLOTS", "2")
    assert resources.slot_files() == [tmp_path / "x.lock", tmp_path / "x.1.lock"]
    assert resources.core_lock_file() == tmp_path / "specfirst-core.lock"
    monkeypatch.setenv("SPECFIRST_HEAVY_SLOTS", "1")
    assert resources.slot_files() == [tmp_path / "x.lock"]
    for bad in ("0", "two", "-1", "1.5"):
        monkeypatch.setenv("SPECFIRST_HEAVY_SLOTS", bad)
        with pytest.raises(Refused, match="SPECFIRST_HEAVY_SLOTS"):
            resources.slot_files()
    # Slot k runs on processors 4k to 4k+3, those the machine has.
    assert resources.slot_cpus(0, 32) == [0, 1, 2, 3]
    assert resources.slot_cpus(1, 32) == [4, 5, 6, 7]
    assert resources.slot_cpus(1, 6) == [4, 5]
    assert resources.slot_cpus(1, 4) == []
    # Slots 2 and 3: the files and processors of the slots run by hand before them.
    assert resources.slot_cpus(2, 32) == [8, 9, 10, 11]
    assert resources.slot_cpus(3, 32) == [12, 13, 14, 15]
    assert resources.slot_cpus(3, 14) == [12, 13]
    assert resources.slot_cpus(2, 8) == []


@pytest.mark.parametrize("first", ["hand", "code"])
def test_with_slot_0_held_a_second_job_takes_slot_1_at_once(slots, root, tmp_path, first):
    env = environment(slots[0], root)
    order = tmp_path / "order"
    script, started, go = a_holder(tmp_path, "first")
    command = (["flock", str(slots[0]), "sh", "-c", script] if first == "hand"
               else hold("first", "sh", "-c", script))
    one = subprocess.Popen(command, env=env, stdout=subprocess.DEVNULL)
    try:
        assert until(started.exists)
        two = subprocess.run(hold("second", "sh", "-c", f"echo second >> '{order}'"), env=env,
                             capture_output=True, text=True, timeout=HANG_S)
        assert not resources.holder_file(slots[1]).exists()  # its note went with it
    finally:
        released((one, go))
    assert two.returncode == 0, two.stdout + two.stderr
    assert "waiting" not in two.stdout  # at once: a job that waits says so first
    assert f"heavy lock {slots[1]}: taken (slot 1)" in two.stdout
    assert order.read_text(encoding="ascii").split() == ["second", "first"]


@pytest.mark.parametrize("freed", [0, 1])
def test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed(slots, root, tmp_path,
                                                                          freed):
    env = environment(slots[0], root)
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    ran = tmp_path / "ran"
    try:
        said = tmp_path / "third.out"
        job = spoken(hold("third", "sh", "-c", f"echo yes > '{ran}'"), env, said)
        assert waits(job, lambda: says_it_waits(said)) and not ran.exists()
        released(holders[freed])
        job.wait(timeout=HANG_S)
        out = said.read_text(encoding="utf-8")
    finally:
        released(*holders)
    assert job.returncode == 0 and ran.exists(), out
    assert (f"heavy lock {slots[0]}: held by pid {holders[0][0].pid} (flock), wrapped by hand; "
            f"heavy lock {slots[1]}: held by pid {holders[1][0].pid} (flock), wrapped by hand; "
            "waiting up to 360 min") in out
    assert f"heavy lock {slots[freed]}: taken after " in out and f"(slot {freed})" in out


def test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0(slots, root, tmp_path,
                                                                         monkeypatch):
    """Slot 1 asks the job's floor of memory and a reserve for the job in slot 0 to grow."""
    monkeypatch.setenv("SPECFIRST_SLOT_RESERVE", "99999")
    env = environment(slots[0], root)
    holder = held_by_hand(slots[0], tmp_path, "slot0")
    ran = tmp_path / "ran"
    try:
        said = tmp_path / "big.out"
        job = spoken(hold("big", "sh", "-c", f"echo yes > '{ran}'"), env, said)
        assert waits(job, lambda: says_it_waits(said))
        assert not ran.exists()  # slot 1 was free, and not kept
        assert not resources.holder_file(slots[1]).exists()
        released(holder)
        job.wait(timeout=HANG_S)
        out = said.read_text(encoding="utf-8")
    finally:
        released(holder)
    assert job.returncode == 0 and ran.exists(), out
    assert f"heavy lock {slots[1]}: free, but " in out
    assert "needed with the reserve of 99999 GB of slot 1 (SPECFIRST_SLOT_RESERVE)" in out
    assert f"heavy lock {slots[0]}: taken after " in out and "(slot 0)" in out


def test_slot_1_asks_the_floor_of_the_job_and_4_gb_more(machine, slots, tmp_path, monkeypatch,
                                                        capsys):
    """Item 3 of the amendment: the job's own floor of memory and the reserve, 4 GB by default.

    At 4.5 GB available a gate (floor 1 GB) does not keep slot 1, 5 GB being
    needed, and is refused with the reason; a job without a floor keeps it
    (4 GB). `specfirst gate` and `build` ask slot 1 with the floor of their job.
    """
    monkeypatch.delenv("SPECFIRST_SLOT_RESERVE")
    monkeypatch.setenv("SPECFIRST_HEAVY_WAIT", "1")
    assert resources.SLOT_RESERVE_GB == 4.0
    machine.meminfo.write_text(f"MemAvailable: {int(4.5 * GB) // 1024} kB\n", encoding="ascii")
    why = "4.5 GB of memory available, 5 GB needed with the reserve of 4 GB of slot 1"
    holder = held_by_hand(slots[0], tmp_path, "slot0")
    try:
        ran: list[int] = []
        code = cli._heavy(machine.tmp, "gate", "demo", machine.tmp / "build",
                          lambda: ran.append(1))
        lines = capsys.readouterr().out.splitlines()
        assert code == resources.REFUSED and ran == [], lines
        assert lines[0] == f"heavy lock {slots[1]}: free, but {why}; waiting for slot 0"
        # The refusal, maybe hours later, still says why slot 1 was not kept.
        assert lines[-1].startswith("refused: gate demo: no slot of the heavy lock ")
        assert lines[-1].endswith(f"; heavy lock {slots[1]}: free, but {why}")
        said: list[str] = []
        with resources.heavy("no floor", said.append) as held:
            assert held.slot == 1
        assert said == [f"heavy lock {slots[1]}: taken (slot 1)"]
    finally:
        released(holder)


def test_a_reserve_or_floor_that_cannot_be_read_refuses_the_job_at_once(slots, monkeypatch):
    """Read when the job starts, whether slot 0 is free or not (review G5 of the amendment)."""
    said: list[str] = []
    monkeypatch.setenv("SPECFIRST_SLOT_RESERVE", "lots")
    with pytest.raises(Refused, match="^refused: early: SPECFIRST_SLOT_RESERVE: 'lots' is not "
                                      "a number of GB$"):
        resources.acquire("early", said.append)
    monkeypatch.setenv("SPECFIRST_SLOT_RESERVE", "0")
    monkeypatch.setenv("SPECFIRST_FLOORS", "gate.memory=much")
    with pytest.raises(Refused, match="^refused: early: SPECFIRST_FLOORS: cannot read "
                                      "'gate.memory=much'"):
        resources.acquire("early", said.append, floor_of="gate")
    assert said == [] and not slots[0].exists()  # no slot was asked


def test_a_planted_memory_is_read_and_named(machine, slots, tmp_path, monkeypatch, capsys):
    """SPECFIRST_MEMINFO: the memory a test plants for a process it starts (K2 of review pass 5).

    Every message that gives memory says where it came from; slot 1 reads it too.
    """
    planted = tmp_path / "planted-meminfo"
    planted.write_text("MemTotal: 4000000 kB\nMemAvailable: 3000000 kB\n", encoding="ascii")
    monkeypatch.setenv("SPECFIRST_MEMINFO", str(planted))
    assert resources.memory_source() == (planted, " (SPECFIRST_MEMINFO)")
    assert resources.available_memory() == 3000000 * 1024  # not the 15.8 GB of `machine`
    assert resources.require("core")[-1] == ("3.1 GB of memory available (SPECFIRST_MEMINFO), "
                                             "floor 2 GB")
    monkeypatch.setenv("SPECFIRST_FLOORS", "core.memory=4")
    with pytest.raises(Refused) as refused:
        resources.require("core")
    assert str(refused.value) == ("refused: core: 3.1 GB of memory available (SPECFIRST_MEMINFO), "
                                  "4 GB needed (from SPECFIRST_FLOORS)")
    assert resources.report()[0].endswith("; 3.1 GB of memory available (SPECFIRST_MEMINFO)")
    monkeypatch.delenv("SPECFIRST_FLOORS")
    monkeypatch.setenv("SPECFIRST_SLOT_RESERVE", "4")
    monkeypatch.setenv("SPECFIRST_HEAVY_WAIT", "1")
    holder = held_by_hand(slots[0], tmp_path, "slot0")
    try:
        with pytest.raises(Refused, match="^refused: planted: no slot of the heavy lock "):
            resources.acquire("planted", print, floor_of="core")
    finally:
        released(holder)
    assert capsys.readouterr().out.splitlines()[0] == (
        f"heavy lock {slots[1]}: free, but 3.1 GB of memory available (SPECFIRST_MEMINFO), "
        "6 GB needed with the reserve of 4 GB of slot 1 (SPECFIRST_SLOT_RESERVE); "
        "waiting for slot 0")
    said: list[str] = []  # a slot taken says so too: `hold` prints no other line (L2, pass 6)
    with resources.heavy("planted", said.append) as held:
        assert held.slot == 0
    assert said == [f"heavy lock {slots[0]}: taken (slot 0, memory from {planted} "
                    "(SPECFIRST_MEMINFO))"]
    monkeypatch.delenv("SPECFIRST_MEMINFO")
    assert resources.memory_source() == (machine.meminfo, "")
    assert resources.require("core")[-1] == "15.8 GB of memory available, floor 2 GB"


@pytest.mark.parametrize(("content", "reason"), [
    (None, "cannot read {}: No such file or directory"),
    (b"MemTotal: 2000000 kB\nMemAvailable: 3000 MB\n", "{} has no line 'MemAvailable: <n> kB'"),
    # A byte order mark, as PowerShell writes a file (L1 of review pass 6).
    (bytes([0xEF, 0xBB, 0xBF]) + b"MemAvailable: 3000000 kB\n", "{} is not ASCII text"),
], ids=["missing", "no-kB-line", "not-ascii"])
def test_a_planted_memory_that_gives_no_number_refuses_the_job_at_once(machine, slots,
                                                                       monkeypatch, content,
                                                                       reason):
    """Not the memory of the machine instead, nor no check of memory; doctor says why."""
    planted = machine.tmp / "planted-meminfo"
    if content is not None:
        planted.write_bytes(content)
    monkeypatch.setenv("SPECFIRST_MEMINFO", str(planted))
    why = "SPECFIRST_MEMINFO: " + reason.format(planted)
    with pytest.raises(Refused) as refused:
        resources.require("core")
    assert str(refused.value) == why
    said: list[str] = []
    with pytest.raises(Refused) as refused:  # slot 0 is free: refused before it is taken
        resources.acquire("early", said.append, floor_of="core")
    assert str(refused.value) == f"refused: early: {why}"
    assert said == [] and not slots[0].exists()
    assert resources.report()[0].endswith(f"; {why}")


def test_a_job_under_a_wrapper_of_slot_1_takes_no_slot(slots, root, tmp_path):
    """`flock <slot 1> ...` by hand is found as well as slot 0: no second slot, no wait."""
    holder = held_by_hand(slots[0], tmp_path, "slot0")
    try:
        done = subprocess.run(["flock", str(slots[1]), *hold("inner", "echo", "ran inside")],
                              env=environment(slots[0], root, SPECFIRST_HEAVY_WAIT="2"),
                              capture_output=True, text=True, timeout=HANG_S)
    finally:
        released(holder)
    assert done.returncode == 0, done.stdout + done.stderr
    lines = done.stdout.splitlines()
    assert lines[-1] == "ran inside"
    assert lines[-2].startswith(f"heavy lock {slots[1]}: held by the caller (pid ")


def test_with_no_slot_free_in_time_the_job_is_refused(slots, root, tmp_path):
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    ran = tmp_path / "ran"
    try:
        done = subprocess.run(hold("late", "sh", "-c", f"echo yes > '{ran}'"),
                              env=environment(slots[0], root, SPECFIRST_HEAVY_WAIT="0.4"),
                              capture_output=True, text=True, timeout=HANG_S)
    finally:
        released(*holders)
    assert done.returncode == 75 and not ran.exists()
    assert "; waiting up to 0 s\n" in done.stdout
    both = re.escape(f"({slots[0]}, {slots[1]})")
    assert re.search(rf"^refused: late: no slot of the heavy lock {both} was free after "
                     r"\d+ (s|min); ", done.stdout, re.M), done.stdout


@pytest.mark.parametrize("behind", [False, True])
def test_a_wait_ends_at_its_limit_and_not_later(slots, root, tmp_path, monkeypatch, behind):
    """Both slots held: the job waits a second at a time, first in the queue for slot 0 and
    behind another job asleep, and at last for what is left of its limit."""
    clock = Slept()

    def in_vain(fd: int, seconds: float) -> bool:
        clock.waited(seconds)
        return False

    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    older = None
    try:
        if behind:
            out = tmp_path / "older.out"
            older = spoken(hold("older", "true"), environment(slots[0], root), out)
            assert waits(older, lambda: says_it_waits(out))
        monkeypatch.setattr(resources, "time", clock)
        monkeypatch.setattr(resources, "_flock_within", in_vain)
        with pytest.raises(Refused, match=r" was free after 2 s; ") as refused:
            resources.acquire("late", lambda line: None, wait_s=2.25)
    finally:
        released(*holders)
        if older is not None:
            older.wait(timeout=HANG_S)
    assert clock.waits == [1.0, 1.0, 0.25]
    assert ("; 1 job of the code ahead of it in the queue" in str(refused.value)) is behind


def test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not(machine, slots, root,
                                                                      tmp_path, monkeypatch):
    """Item 4 of the second amendment. A waiter by hand sleeps in flock(2) and takes a slot the
    moment it is let go; a job of the code asks a slot after the first every second (5 seconds
    before the third amendment), so it comes after (lesson 155). doctor names the waiters by
    hand, and the waiting line says that they come first. A job of the code waits on slot 0
    asleep in flock(2) too, and is not one."""
    # The report names slot 1's processors only on a machine that has them; CI has 4 (lesson 157).
    monkeypatch.setattr(resources.os, "cpu_count", lambda: 32)
    env = environment(slots[0], root)
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    by_hand = subprocess.Popen(["flock", str(slots[1]), "true"])
    job = None
    try:
        assert until(lambda: resources.waiting_by_hand(slots[1]) == [by_hand.pid])
        job = subprocess.Popen(hold("code", "true"), env=env, stdout=subprocess.PIPE, text=True)
        first = job.stdout.readline()
        assert until(lambda: ticket_of(job.pid) is not None)
        assert resources.waiting_by_hand(slots[0]) == []  # the job of the code is not named
        lines = resources.report()
    finally:
        released(*holders)
        by_hand.wait(timeout=HANG_S)
        if job is not None:
            job.communicate(timeout=HANG_S)
    assert first == (f"heavy lock {slots[0]}: held by pid {holders[0][0].pid} (flock), wrapped "
                     f"by hand; heavy lock {slots[1]}: held by pid {holders[1][0].pid} (flock), "
                     "wrapped by hand (1 waiting by hand, who take it before this job); "
                     "waiting up to 360 min\n")
    assert lines[2] == (f"heavy lock slot 1 {slots[1]} (processors 4-7): held by pid "
                        f"{holders[1][0].pid} (flock), wrapped by hand; waiting by hand: pid "
                        f"{by_hand.pid}")
    assert lines[1].endswith("wrapped by hand")  # slot 0: none by hand
    assert job.returncode == 0
    assert ticket_of(job.pid) is None  # review J2 of pass 4; a ticket from the third amendment


# -- cancel: a job of this checkout, by its name ------------------------------------


def plant_waiting(process: subprocess.Popen, job: str, root: Path, start: int | None) -> Path:
    """The note a job of the code leaves while it waits for a slot, planted for `process`."""
    note = resources.waiting_folder() / f"{process.pid}.json"
    note.parent.mkdir(exist_ok=True)
    note.write_text(json.dumps({"pid": process.pid, "job": job, "since": "2026-12-09T03:31:11Z",
                                "checkout": root.name, "root": str(root), "start": start}),
                    encoding="ascii")
    return note


def test_cancel_stops_a_waiting_job_of_this_checkout_and_says_so(slots, root, tmp_path):
    """`python -m specfirst.resources cancel JOB`: the job and every process under it."""
    env = environment(slots[0], root)
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    ran = tmp_path / "ran"
    try:
        job = subprocess.Popen(hold("mine", "sh", "-c", f"echo yes > '{ran}'"), env=env,
                               stdout=subprocess.PIPE, text=True)
        assert until(lambda: ticket_of(job.pid) is not None)  # the ticket is the waiting note
        note = ticket_of(job.pid)
        recorded = json.loads(note.read_text(encoding="ascii"))
        began = resources.process_start(job.pid)  # while it lives
        done = subprocess.run([sys.executable, "-m", "specfirst.resources", "cancel", "mine"],
                              env=env, capture_output=True, text=True, timeout=HANG_S)
        code = job.wait(timeout=HANG_S)
        again = subprocess.run([sys.executable, "-m", "specfirst.resources", "cancel", "mine"],
                               env=env, capture_output=True, text=True, timeout=HANG_S)
    finally:
        released(*holders)
    assert recorded["root"] == str(root) and began is not None and recorded["start"] == began
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.splitlines() == [f"SIGTERM sent to pid {job.pid}: mine, waiting for a "
                                        f"slot, in {root.name}; and to every process under it"]
    assert code == -signal.SIGTERM and not ran.exists() and not note.exists()
    assert again.returncode == 1
    assert again.stdout.splitlines() == ["no job named 'mine' of this checkout holds or waits "
                                         "for a slot"]


def test_cancel_stops_only_its_own_job_and_by_its_exact_name(slots, root, tmp_path,
                                                            monkeypatch):
    """The two cases of 2026-12-09: a job of the same name in another checkout, and a name
    that holds the one asked (a pattern matched another session's script). A note of the code
    before the second amendment records no checkout: not stopped, and the line says why."""
    mine, other, longer, older = (subprocess.Popen(STAYS) for _ in range(4))
    try:
        plant_waiting(mine, "gate gen-1a", root, resources.process_start(mine.pid))
        plant_waiting(other, "gate gen-1a", tmp_path / "specfirst-other",
                      resources.process_start(other.pid))
        plant_waiting(longer, "clean-clone gate gen-1a", root, resources.process_start(longer.pid))
        (resources.waiting_folder() / f"{older.pid}.json").write_text(json.dumps(
            {"pid": older.pid, "job": "gate gen-1a", "since": "2026-12-09T03:31:11Z",
             "checkout": root.name}), encoding="ascii")
        said: list[str] = []
        assert resources.cancel("gate gen-1a", out=said.append, root=root) == 1
        assert mine.wait(timeout=HANG_S) == -signal.SIGTERM
        assert other.poll() is None and longer.poll() is None and older.poll() is None
        assert resources.cancel("gen-1a", out=said.append, root=root) == 0
        monkeypatch.setattr(resources, "code_root", lambda: None)
        nowhere: list[str] = []
        assert resources.cancel("gate gen-1a", out=nowhere.append) == 0
        assert other.poll() is None and longer.poll() is None and older.poll() is None
    finally:
        for process in (mine, other, longer, older):
            process.kill()
            process.wait()
    assert sorted(said) == sorted([
        f"SIGTERM sent to pid {mine.pid}: gate gen-1a, waiting for a slot, in {root.name}; and "
        "to every process under it",
        f"not stopped: pid {other.pid}: gate gen-1a, waiting for a slot, in specfirst-other: a "
        "job of another checkout",
        f"not stopped: pid {older.pid}: gate gen-1a, waiting for a slot, in {root.name}: its "
        "checkout is not recorded",
        "no job named 'gen-1a' of this checkout holds or waits for a slot"])
    assert sorted(nowhere) == sorted([
        f"not stopped: pid {other.pid}: gate gen-1a, waiting for a slot, in specfirst-other: this "
        "code is not in a checkout",
        f"not stopped: pid {older.pid}: gate gen-1a, waiting for a slot, in {root.name}: this "
        "code is not in a checkout"])


def gone(pid: int) -> bool:
    """The process has ended: no such pid, or a zombie its new parent has yet to reap."""
    try:
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="ascii", errors="replace")
    except OSError:
        return True
    return stat.rsplit(")", 1)[-1].split()[0] == "Z"


def test_cancel_stops_a_holder_only_with_holder(slots, root, tmp_path):
    env = environment(slots[0], root)
    child, go = tmp_path / "child", tmp_path / "go"
    script = f"echo $$ > '{child}'; while [ ! -e '{go}' ]; do sleep 0.02; done"
    job = subprocess.Popen(hold("holding", "sh", "-c", script), env=env,
                           stdout=subprocess.DEVNULL)
    try:
        assert until(lambda: child.exists() and child.read_text(encoding="ascii").strip())
        under = int(child.read_text(encoding="ascii"))
        said: list[str] = []
        assert resources.cancel("holding", out=said.append, root=root) == 0
        time.sleep(0.2)
        assert job.poll() is None
        assert resources.cancel("holding", holder=True, out=said.append, root=root) == 1
        code = job.wait(timeout=HANG_S)
        assert until(lambda: gone(under))  # the process under the job, too
    finally:
        released((job, go))
    where = f"holding slot 0 ({slots[0]}), in {root.name}"
    assert said == [f"not stopped: pid {job.pid}: holding, {where}: a holder is stopped only "
                    "with --holder",
                    f"SIGTERM sent to pid {job.pid}: holding, {where}; and to every process "
                    "under it"]
    assert code == -signal.SIGTERM and not resources.holder_file(slots[0]).exists()
    assert subprocess.run(["flock", "-n", str(slots[0]), "true"]).returncode == 0


def test_cancel_stops_no_process_but_the_one_recorded(slots, root):
    """A pid is used again after its process ends: the start time recorded must match. The note
    names no live job then and is removed (review J2 of pass 4); a note with no start is kept."""
    reused, unknown = subprocess.Popen(STAYS), subprocess.Popen(STAYS)
    try:
        note = plant_waiting(reused, "old job", root, resources.process_start(reused.pid) + 1)
        kept = plant_waiting(unknown, "older job", root, None)
        said: list[str] = []
        assert resources.cancel("old job", out=said.append, root=root) == 0
        assert resources.cancel("older job", out=said.append, root=root) == 0
        time.sleep(0.2)
        assert reused.poll() is None and unknown.poll() is None
        assert not note.exists() and kept.exists()
    finally:
        for process in (reused, unknown):
            process.kill()
            process.wait()
    assert said == [f"not stopped: pid {reused.pid}: old job, waiting for a slot, in {root.name}: "
                    "the process is not the one recorded (its start time differs; its note is "
                    "removed)",
                    f"not stopped: pid {unknown.pid}: older job, waiting for a slot, in "
                    f"{root.name}: the process is not the one recorded (its start time is not "
                    "recorded)"]


# -- waiters in order (the third amendment of ADR-034) ------------------------------

SINCE = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ"


def ticket_of(pid: int) -> Path | None:
    """The ticket of a job of the code that waits, `q-<arrival>-<pid>.json` (item 1)."""
    folder = resources.waiting_folder()
    found = sorted(folder.glob(f"q-*-{pid}.json")) if folder.is_dir() else []
    return found[0] if found else None


def tickets_left() -> list[str]:
    folder = resources.waiting_folder()
    return sorted(path.name for path in folder.glob("q-*.json")) if folder.is_dir() else []


def ended(*jobs: subprocess.Popen | None) -> None:
    """Kill what a failed test left running."""
    for job in jobs:
        if job is not None and job.poll() is None:
            job.kill()
            job.wait()


def test_a_later_job_does_not_take_a_slot_before_an_older_waiter(slots, root, tmp_path):
    """Items 2 and 3. Slot 0 is held and slot 1 is free, but the reserve keeps the older job from
    slot 1, so it waits for slot 0. A later job comes that slot 1 would let in. Before the
    amendment it asked every slot as it came and took slot 1 before the older one: a job that
    waited lost the slots to later ones, and three jobs waited 4 to 6 hours on 2026-12-15. Now
    the later job finds the older one's ticket and waits behind it, though a slot is free that
    it could keep (the order is strict, not covered). When slot 0 is let go the older job takes
    it, and then the later job slot 1. Nothing here hangs on how fast a process starts."""
    env = environment(slots[0], root)
    holder = held_by_hand(slots[0], tmp_path, "slot0")
    scripts = {name: a_holder(tmp_path, name) for name in ("older", "later")}
    out = tmp_path / "later.out"
    older = later = None
    try:
        older = subprocess.Popen(hold("older", "sh", "-c", scripts["older"][0]),
                                 env={**env, "SPECFIRST_SLOT_RESERVE": "99999"},
                                 stdout=subprocess.PIPE, text=True)
        said = [older.stdout.readline(), older.stdout.readline()]  # its ticket is written
        later = spoken(hold("later", "sh", "-c", scripts["later"][0]), env, out)
        assert until(lambda: "this job is number " in out.read_text(encoding="utf-8")
                     or scripts["later"][1].exists())
        time.sleep(2.0)  # two looks of the later job at the queue; no pass needs them
        jumped = scripts["later"][1].exists()
        released(holder)
        assert until(scripts["older"][1].exists)  # the older job took slot 0
        assert until(scripts["later"][1].exists)  # then the later one took slot 1
        released((older, scripts["older"][2]), (later, scripts["later"][2]))
        out_older = older.communicate(timeout=HANG_S)[0]
        out_later = out.read_text(encoding="utf-8")
    finally:
        released(holder)
        for name in scripts:
            scripts[name][2].write_text("", encoding="ascii")
        ended(older, later)
    assert not jumped, "the later job took slot 1 while the older one waited"
    assert said[0].startswith(f"heavy lock {slots[1]}: free, but "), said
    assert said[1].endswith("; waiting up to 360 min\n"), said
    assert f"heavy lock {slots[0]}: taken after " in out_older and "queue" not in out_older
    assert (f"heavy lock queue: this job is number 2; ahead of it: pid {older.pid}: older in "
            f"{root.name}, since ") in out_later
    assert f"heavy lock {slots[1]}: taken after " in out_later  # once the older one had a slot
    assert tickets_left() == []  # each removed its own


@pytest.mark.parametrize("how", ["ended", "zombie", "pid used again", "unreadable", "no start"])
def test_a_ticket_of_a_waiter_that_has_ended_holds_up_nobody(slots, root, how):
    """Item 4. A ticket older than any other, of a waiter ended by a signal: its process is gone,
    or is a zombie its parent has not reaped, or its pid is another process's now; or a ticket
    that cannot be read, or one that records no start, whose pid is a live process (review Q3 of
    pass 1, R1 of pass 2). A job that arrives with a slot free takes it at once, as with no
    waiter, and removes the ticket."""
    live = how in ("pid used again", "unreadable", "no start")
    process = subprocess.Popen(STAYS if live else ["true"])
    done = None
    try:
        if how == "ended":
            process.wait()
            start = 4242
        elif how == "zombie":
            assert until(lambda: gone(process.pid))  # ended and not reaped: a zombie
            start = resources.process_start(process.pid)
            assert start is not None
        else:
            start = resources.process_start(process.pid) + (how == "pid used again")
        folder = resources.waiting_folder()
        folder.mkdir()
        ticket = folder / f"q-{1:020d}-{process.pid}.json"
        note = {"pid": process.pid, "job": "killed", "since": "2026-12-15T09:00:00Z",
                "checkout": "elsewhere", "start": start, "arrival": 1, "waiter": process.pid,
                "waiter_start": start}
        if how == "no start":
            del note["start"], note["waiter_start"]
        ticket.write_text("{\"pid\": " if how == "unreadable" else json.dumps(note),
                          encoding="ascii")
        done = subprocess.run(hold("next", "echo", "ran"), capture_output=True, text=True,
                              timeout=HANG_S,
                              env=environment(slots[0], root, SPECFIRST_HEAVY_WAIT="10"))
        alive = process.poll() is None
    finally:
        process.kill()
        process.wait()
    assert done.returncode == 0 and done.stdout.splitlines()[-1] == "ran", done.stdout
    assert "waiting" not in done.stdout and "queue" not in done.stdout
    assert f"heavy lock {slots[0]}: taken (slot 0)" in done.stdout
    assert not ticket.exists() and tickets_left() == []
    assert alive == live  # passed over, not stopped


def test_a_free_slot_with_no_waiter_is_taken_at_once_and_no_ticket_written(slots, root, tmp_path):
    """Item 3. With no ticket a job takes a free slot at once and writes none (the folder of the
    tickets is not even made). The waiting note of a job of code before the amendment,
    `<pid>.json`, has no place in the queue and holds up nobody."""
    env = environment(slots[0], root)
    holder = held_by_hand(slots[0], tmp_path, "slot0")
    old = subprocess.Popen(STAYS)
    folder = resources.waiting_folder()
    try:
        alone = subprocess.run(hold("alone", "echo", "ran"), env=env, capture_output=True,
                               text=True, timeout=HANG_S)
        made = folder.exists()
        plant_waiting(old, "an old waiter", root, resources.process_start(old.pid))
        beside = subprocess.run(hold("beside", "echo", "ran"), env=env, capture_output=True,
                                text=True, timeout=HANG_S)
        left = sorted(path.name for path in folder.iterdir())
    finally:
        released(holder)
        old.kill()
        old.wait()
    assert not made
    for done in (alone, beside):
        assert done.returncode == 0 and done.stdout.splitlines()[-1] == "ran", done.stdout
        assert "waiting" not in done.stdout and "queue" not in done.stdout
        assert f"heavy lock {slots[1]}: taken (slot 1)" in done.stdout
    assert left == [f"{old.pid}.json"]


def test_waiters_take_the_slots_in_the_order_they_came_and_doctor_lists_them(slots, root,
                                                                            tmp_path):
    """Items 2 and 5. Three jobs wait, both slots held by hand. doctor lists them in the order
    they came, and apart a waiter of code before the amendment. Each slot let go goes to the
    first in the queue: slot 1 to the first; then slot 0 to the second, as the third asks no
    slot while the second waits; then slot 1, let go by the first, to the third."""
    env = environment(slots[0], root)
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    names = ("first", "second", "third")
    scripts = {name: a_holder(tmp_path, name) for name in names}
    said = {name: tmp_path / f"{name}.out" for name in names}
    jobs: dict[str, subprocess.Popen] = {}
    old = subprocess.Popen(STAYS)
    try:
        for name in names:
            jobs[name] = spoken(hold(name, "sh", "-c", scripts[name][0]), env, said[name])
            # Its ticket is written and it has counted who is ahead: the next one may come.
            told = "; waiting up to " if name == "first" else "this job is number "
            assert until(lambda out=said[name], told=told: told in out.read_text(encoding="utf-8"))
        plant_waiting(old, "an old waiter", root, resources.process_start(old.pid))
        lines = resources.report()
        released(holders[1])
        assert until(scripts["first"][1].exists)  # the first took slot 1
        released(holders[0])
        assert until(scripts["second"][1].exists)  # the second took slot 0
        released((jobs["first"], scripts["first"][2]))  # the first lets slot 1 go
        assert until(scripts["third"][1].exists)
        released(*((jobs[name], scripts[name][2]) for name in ("second", "third")))
        outs = {name: out.read_text(encoding="utf-8") for name, out in said.items()}
    finally:
        released(*holders)
        for name in names:
            scripts[name][2].write_text("", encoding="ascii")
        ended(*jobs.values(), old)
    pids = {name: job.pid for name, job in jobs.items()}
    queue = [line for line in lines if line.startswith("heavy lock queue ")]
    assert [re.sub(SINCE, "T", line) for line in queue] == [
        f"heavy lock queue {place}: pid {pids[name]}: {name} in {root.name}, since T"
        for place, name in enumerate(names, start=1)]
    assert lines[-1] == ("heavy lock waiting without a place in the queue (code before the third "
                         f"amendment of ADR-034): pid {old.pid}: an old waiter in {root.name}, "
                         "since 2026-12-09T03:31:11Z")
    assert "queue" not in outs["first"]
    assert f"heavy lock {slots[1]}: taken after " in outs["first"]
    assert f"heavy lock {slots[0]}: taken after " in outs["second"]
    assert f"heavy lock {slots[1]}: taken after " in outs["third"]
    ahead = {name: f"pid {pids[name]}: {name} in {root.name}, since T" for name in names}
    assert re.sub(SINCE, "T", outs["second"]).splitlines()[1] == (
        f"heavy lock queue: this job is number 2; ahead of it: {ahead['first']}")
    assert re.sub(SINCE, "T", outs["third"]).splitlines()[1] == (
        f"heavy lock queue: this job is number 3; ahead of it: {ahead['first']}; "
        f"{ahead['second']}")
    assert tickets_left() == []


def test_a_waiter_refused_at_the_limit_says_who_is_ahead_and_removes_its_ticket(slots, root,
                                                                               tmp_path):
    """Item 5: the refusal at the wait limit names the jobs ahead in the queue; item 4: the job
    removes its own ticket, and the older one's stays."""
    env = environment(slots[0], root)
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    older = None
    try:
        older = subprocess.Popen(hold("older", "true"), env=env, stdout=subprocess.PIPE,
                                 text=True)
        older.stdout.readline()
        mine = tickets_left()
        late = subprocess.run(hold("late", "true"), capture_output=True, text=True, timeout=HANG_S,
                              env=environment(slots[0], root, SPECFIRST_HEAVY_WAIT="1.5"))
        left = tickets_left()
    finally:
        released(*holders)
        if older is not None:
            older.communicate(timeout=HANG_S)
        ended(older)
    assert late.returncode == 75, late.stdout
    refusal = late.stdout.splitlines()[-1]
    assert refusal.startswith(f"refused: late: no slot of the heavy lock ({slots[0]}, {slots[1]}) "
                              "was free after ")
    assert refusal.endswith("; 1 job of the code ahead of it in the queue")
    assert len(mine) == 1 and mine[0].endswith(f"-{older.pid}.json") and left == mine
    assert tickets_left() == []


def test_a_waiter_whose_ticket_is_removed_writes_it_again(slots, root, tmp_path):
    """Item 4: a ticket removed while its job waits (by hand, say) comes back with the same
    arrival, so the job keeps its place."""
    env = environment(slots[0], root)
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    job = None
    try:
        job = subprocess.Popen(hold("waits", "true"), env=env, stdout=subprocess.PIPE, text=True)
        job.stdout.readline()
        ticket = ticket_of(job.pid)
        ticket.unlink()
        back = until(ticket.exists)
    finally:
        released(*holders)
        if job is not None:
            job.communicate(timeout=HANG_S)
        ended(job)
    assert back and job.returncode == 0
    assert tickets_left() == []


def test_a_waiter_that_cannot_write_its_ticket_says_so_and_waits_without_a_place(slots, root,
                                                                                tmp_path):
    """Item 1 (review Q4 of pass 1): where the ticket cannot be written (here a file stands in
    place of the folder of the tickets) the job says so once, before it says that it waits, and
    waits without a place: it asks the slots as the code before the amendment did."""
    env = environment(slots[0], root)
    folder = resources.waiting_folder()
    folder.write_text("not a folder\n", encoding="ascii")
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    job = None
    try:
        job = subprocess.Popen(hold("homeless", "true"), env=env, stdout=subprocess.PIPE,
                               text=True)
        first = job.stdout.readline()
        released(holders[1])
        out = job.communicate(timeout=HANG_S)[0]
    finally:
        released(*holders)
        ended(job)
    assert first == (f"heavy lock queue: cannot write the ticket of this job in {folder} (Not a "
                     "directory); it waits without a place in the queue\n")
    assert out.splitlines()[0].endswith("; waiting up to 360 min"), out
    assert "cannot write" not in out  # once
    assert f"heavy lock {slots[1]}: taken after " in out and job.returncode == 0
    assert folder.read_text(encoding="ascii") == "not a folder\n"


def test_no_ticket_is_written_without_the_start_of_its_process(slots, monkeypatch):
    """Item 1: a ticket records the start of the process that waits, read from /proc. One without
    it is not live (item 4) and every waiter would remove it each second; so where /proc is, a
    job whose start cannot be read writes no ticket, not even when it looks again, says why, and
    waits without a place (the base session's check after review pass 2)."""
    monkeypatch.setattr(resources, "process_start", lambda pid, proc=Path("/proc"): None)
    queue = resources._Queue(os.getpid(), "startless", "here")
    why = queue.enter()
    ahead = queue.ahead()  # it looks again: no ticket either
    left = tickets_left()
    queue.leave()
    assert why == "the start of this process cannot be read in /proc"
    assert ahead == [] and left == []


def test_the_helper_of_the_script_waits_in_the_queue_for_the_script(slots, root, tmp_path):
    """The clean-clone script's `resources lock --fd N --pid $$` (unchanged): the helper waits in
    the queue; its ticket names the script for `cancel` and the helper as the process that
    waits, so the ticket is live while the helper is."""
    env = environment(slots[0], root)
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(slots)]
    started = tmp_path / "started"
    script = (f': >> "{slots[0]}"; : >> "{slots[1]}"; exec 8< "{slots[0]}" 9< "{slots[1]}"; '
              f'"{sys.executable}" -m specfirst.resources lock --fd 8 --fd 9 --job "a script" '
              f'--pid $$ --checkout here || exit $?; echo yes > "{started}"; '
              f'"{sys.executable}" -m specfirst.resources release --pid $$')
    shell = subprocess.Popen(["bash", "-c", script], env=env, stdout=subprocess.PIPE, text=True)
    try:
        assert until(lambda: tickets_left() != [])
        ticket = resources.waiting_folder() / tickets_left()[0]
        note = json.loads(ticket.read_text(encoding="ascii"))
        released(holders[1])
        assert until(started.exists)
    finally:
        released(*holders)
        shell.communicate(timeout=HANG_S)
        ended(shell)
    waiter = int(ticket.name[:-len(".json")].rsplit("-", 1)[1])
    assert note["pid"] == shell.pid and note["job"] == "a script" and note["checkout"] == "here"
    assert waiter != shell.pid and note["waiter"] == waiter  # the helper
    assert shell.returncode == 0 and tickets_left() == []


SHOW_CPUS = [sys.executable, "-c", "import os; print(sorted(os.sched_getaffinity(0)))"]


def more_processors_than(count: int):
    """Run only with more than `count` processors: `count` is the highest processor a test
    expects, so the machine has every processor of the slots it names, and no set it expects is
    the one the job starts with (`every_processor`, all of them). The skip says what the test
    needs (review H1 of the amendment, J1 of pass 4: a skip fails the gate ops-1)."""
    return pytest.mark.skipif((os.cpu_count() or 1) <= count
                              or not hasattr(os, "sched_getaffinity"),
                              reason=f"more than {count} processors are needed")


@more_processors_than(7)
def test_a_job_runs_on_the_processors_of_its_slot(slots, root, tmp_path, monkeypatch,
                                                  every_processor):
    assert len(every_processor) >= 8  # neither set below is the one the job starts with
    monkeypatch.setenv("SPECFIRST_HEAVY_PIN", "1")
    env = environment(slots[0], root)
    alone = subprocess.run(hold("alone", *SHOW_CPUS), env=env, capture_output=True, text=True,
                           timeout=HANG_S)
    assert alone.stdout.splitlines()[-1] == "[0, 1, 2, 3]", alone.stdout + alone.stderr
    assert f"heavy lock {slots[0]}: taken (slot 0, processors 0-3)" in alone.stdout
    holder = held_by_hand(slots[0], tmp_path, "slot0")
    try:
        beside = subprocess.run(hold("beside", *SHOW_CPUS), env=env, capture_output=True,
                                text=True, timeout=HANG_S)
    finally:
        released(holder)
    assert beside.stdout.splitlines()[-1] == "[4, 5, 6, 7]", beside.stdout + beside.stderr
    assert f"heavy lock {slots[1]}: taken (slot 1, processors 4-7)" in beside.stdout


@more_processors_than(15)
def test_slots_2_and_3_run_on_processors_8_to_15(four_slots, root, tmp_path, monkeypatch,
                                                  every_processor):
    """Item 1 of the second amendment: slot k on processors 4k to 4k+3 for every slot."""
    assert len(every_processor) >= 16  # neither set below is the one the job starts with
    monkeypatch.setenv("SPECFIRST_HEAVY_PIN", "1")
    env = environment(four_slots[0], root)
    holders = [held_by_hand(path, tmp_path, f"slot{k}") for k, path in enumerate(four_slots[:2])]
    try:
        third = subprocess.run(hold("third", *SHOW_CPUS), env=env, capture_output=True,
                               text=True, timeout=HANG_S)
        holders.append(held_by_hand(four_slots[2], tmp_path, "slot2"))
        fourth = subprocess.run(hold("fourth", *SHOW_CPUS), env=env, capture_output=True,
                                text=True, timeout=HANG_S)
    finally:
        released(*holders)
    assert third.stdout.splitlines()[-1] == "[8, 9, 10, 11]", third.stdout + third.stderr
    assert f"heavy lock {four_slots[2]}: taken (slot 2, processors 8-11)" in third.stdout
    assert fourth.stdout.splitlines()[-1] == "[12, 13, 14, 15]", fourth.stdout + fourth.stderr
    assert f"heavy lock {four_slots[3]}: taken (slot 3, processors 12-15)" in fourth.stdout


@more_processors_than(4)
def test_in_one_process_the_processors_come_back_when_the_slot_goes(slots, monkeypatch,
                                                                    every_processor):
    monkeypatch.setenv("SPECFIRST_HEAVY_PIN", "1")
    before = os.sched_getaffinity(0)
    assert before == every_processor and {0, 1, 2, 3} < before
    with resources.heavy("pinned", lambda line: None) as held:
        assert held.slot == 0 and os.sched_getaffinity(0) == {0, 1, 2, 3}
    assert os.sched_getaffinity(0) == before


def test_two_runs_of_core_never_overlap(slots, tmp_path):
    core = resources.core_lock_file()
    assert core == slots[0].parent / "specfirst-core.lock"
    holder = held_by_hand(core, tmp_path, "core")
    said: list[str] = []
    try:
        with pytest.raises(Refused, match=f"refused: a second run: the CORE lock {core} was "
                                          "not free after"):
            with resources.core_lock("a second run", said.append, wait_s=0.3):
                pass
    finally:
        released(holder)
    assert said == [f"CORE lock {core}: held by pid {holder[0].pid} (flock), wrapped by hand; "
                    "waiting up to 0 s"]
    said.clear()
    with resources.core_lock("the step", said.append) as outer:
        assert outer.fd is not None
        with resources.core_lock("a run of the step", said.append) as inner:
            assert inner.fd is None  # held by this process: not taken again, and nothing said
    assert said == [f"CORE lock {core}: taken"]
    assert subprocess.run(["flock", "-n", str(core), "true"]).returncode == 0


def test_a_run_of_core_holds_the_core_lock(machine, monkeypatch, root, tmp_path, slots):
    """`cdisccore.validate` outside a gate (`specfirst gen check`) takes it too."""
    python = tmp_path / "core" / "bin" / "python"
    source = tmp_path / "core" / "source"
    python.parent.mkdir(parents=True)
    source.mkdir()
    python.write_text("", encoding="ascii")
    (source / "core.py").write_text("", encoding="ascii")
    monkeypatch.setattr(cdisccore, "python_path", lambda root: python)
    monkeypatch.setattr(cdisccore, "source_dir", lambda root: source)
    held: list[bool] = []

    def run(*args, **kwargs):
        held.append(resources.holding_ancestor(resources.core_lock_file()) == os.getpid())
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(cdisccore.subprocess, "run", run)
    with pytest.raises(cdisccore.CoreError, match="exited 1"):
        cdisccore.validate(root, [], tmp_path / "report")
    assert held == [True]
    assert resources.holding_ancestor(resources.core_lock_file()) is None


def test_the_gate_check_passes_in_slot_1(machine, monkeypatch, slots, tmp_path):
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({}, default_gb=912.7))
    holder = held_by_hand(slots[0], tmp_path, "slot0")
    said: list[str] = []
    try:
        # Code that does not take slot 1 waits for slot 0, which the test holds:
        # a short wait makes that a failure, not a wait (lesson 125).
        with resources.heavy("gate demo", lambda line: None, wait_s=10) as held:
            assert held.slot == 1
            assert resources.gate_check(machine.tmp, said.append) is True
    finally:
        released(holder)
    assert said[-1] == f"heavy lock {slots[1]}: held for this run by pid {os.getpid()}"


# -- the check `resources` of the gate ops-1 ---------------------------------------


def test_the_gate_check_passes_under_the_lock_and_fails_outside_it(machine, monkeypatch, lock):
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({}, default_gb=912.7))
    said: list[str] = []
    assert resources.gate_check(machine.tmp, said.append) is False
    assert said[-1] == f"heavy lock {lock}: NOT held for this run; `specfirst gate` takes it"
    assert not any(line.startswith("refused") for line in said)

    said.clear()
    with resources.heavy("gate demo", lambda line: None):
        assert resources.gate_check(machine.tmp, said.append) is True
    assert [line.split(":")[0] for line in said[:4]] == ["build", "clean-clone", "core", "gate"]
    assert said[4].startswith("planted floor (gate.disk=99999999): refused: gate: 912.7 GB free "
                              "on the build path, 99999999 GB needed (from SPECFIRST_FLOORS)")
    assert said[5] == f"heavy lock {lock}: held for this run by pid {os.getpid()}"


def test_the_gate_check_fails_on_a_machine_under_a_floor(machine, monkeypatch, lock):
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({}, default_gb=5.1))
    said: list[str] = []
    with resources.heavy("gate demo", lambda line: None):
        assert resources.gate_check(machine.tmp, said.append) is False
    assert any(line.startswith("refused: clean-clone: 5.1 GB free on the build path, 8 GB needed")
               for line in said)
    assert said[0].startswith("build: 5.1 GB free on the build path, floor 2 GB")


def test_the_gate_check_fails_when_the_planted_floor_is_not_refused(machine, monkeypatch, lock):
    # A disk larger than the planted floor stands for a `require` that compares nothing.
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({}, default_gb=1e9))
    said: list[str] = []
    with resources.heavy("gate demo", lambda line: None):
        assert resources.gate_check(machine.tmp, said.append) is False
    assert "planted floor: the job was NOT refused" in said
