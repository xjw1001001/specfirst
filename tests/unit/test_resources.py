"""Resources before a heavy job (issue #54): the floors, the heavy-job lock.

Every lock here is a file of the test's own. The lock of the machine is
never taken: tests/conftest.py points SPECFIRST_HEAVY_LOCK at a temporary
file for every test.
"""

from __future__ import annotations

import json
import os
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


def test_free_bytes_asks_the_nearest_folder_that_exists(tmp_path):
    assert resources.free_bytes(tmp_path / "not" / "yet" / "made") == resources.free_bytes(tmp_path)


def test_the_report_gives_numbers_and_the_state_of_the_lock(machine, monkeypatch, tmp_path):
    monkeypatch.setattr(resources.os, "statvfs", fake_statvfs({}, default_gb=912.7))
    lines = resources.report(tmp_path)
    assert lines[0].startswith("912.7 GB free on the build path; 912.7 GB free on the temporary "
                               "folder; 15.8 GB of memory available")
    assert lines[1] == f"heavy lock {resources.lock_file()}: free"


# -- the heavy-job lock ------------------------------------------------------------


def environment(lock: Path, root: Path, **more: str) -> dict[str, str]:
    env = {**os.environ, "SPECFIRST_HEAVY_LOCK": str(lock), "PYTHONPATH": str(root / "src"),
           "PYTHONDONTWRITEBYTECODE": "1"}
    env.pop("SPECFIRST_HEAVY_WAIT", None)
    env.update(more)
    return env


def hold(job: str, *command: str) -> list[str]:
    return [sys.executable, "-m", "specfirst.resources", "hold", job, "--", *command]


def until(done, seconds: float = 20.0) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if done():
            return True
        time.sleep(0.02)
    return False


@pytest.fixture
def lock(tmp_path, monkeypatch) -> Path:
    path = tmp_path / "lockdir" / "heavy.lock"
    path.parent.mkdir()
    monkeypatch.setenv("SPECFIRST_HEAVY_LOCK", str(path))
    monkeypatch.delenv("SPECFIRST_HEAVY_WAIT", raising=False)
    return path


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
        two = subprocess.Popen(job(second, "second", f"echo second >> '{order}'"), env=env,
                               stdout=subprocess.PIPE, text=True)
        time.sleep(0.5)
        assert two.poll() is None and not order.exists()  # the second waits
        if first == "code":
            note = json.loads(resources.holder_file(lock).read_text(encoding="utf-8"))
            assert note["pid"] == one.pid and note["job"] == "first"
            assert set(note) == {"pid", "job", "since"}
        go.write_text("", encoding="ascii")
        out_two = two.communicate(timeout=20)[0]
        out_one = one.communicate(timeout=20)[0]
    finally:
        go.write_text("", encoding="ascii")
        one.wait(timeout=20)
    assert one.returncode == 0 and two.returncode == 0
    assert order.read_text(encoding="ascii").split() == ["first", "second"]  # then it runs
    if first == "code":
        assert f"heavy lock {lock}: taken" in out_one
    if second == "code":
        who = (f"pid {one.pid}: first, since " if first == "code"
               else f"pid {one.pid} (flock), wrapped by hand")
        assert f"heavy lock {lock}: held by {who}" in out_two
        assert "waiting up to 360 min" in out_two and "taken after" in out_two
    assert not resources.holder_file(lock).exists()  # the note goes with the lock


def test_the_lock_is_freed_when_its_holder_is_killed(lock, root, tmp_path):
    env = environment(lock, root)
    script, started, go = a_holder(tmp_path, "killed")
    holder = subprocess.Popen(hold("killed", "sh", "-c", script), env=env,
                              stdout=subprocess.DEVNULL, start_new_session=True)
    try:
        assert until(started.exists)
        assert subprocess.run(["flock", "-n", str(lock), "true"]).returncode == 1  # held
        os.kill(holder.pid, signal.SIGKILL)  # the holder only: its command lives on
        holder.wait(timeout=20)
        began = time.monotonic()
        done = subprocess.run(hold("next", "echo", "ran"), env=env, capture_output=True,
                              text=True, timeout=20)
        assert done.returncode == 0 and done.stdout.splitlines()[-1] == "ran"
        assert time.monotonic() - began < 10
        assert f"heavy lock {lock}: taken" in done.stdout
    finally:
        go.write_text("", encoding="ascii")
        os.killpg(holder.pid, signal.SIGKILL)


def test_the_wait_has_a_limit(lock, root, tmp_path):
    script, started, go = a_holder(tmp_path, "slow")
    holder = subprocess.Popen(["flock", str(lock), "sh", "-c", script])
    try:
        assert until(started.exists)
        ran = tmp_path / "ran"
        done = subprocess.run(hold("late", "sh", "-c", f"echo yes > '{ran}'"), capture_output=True,
                              env=environment(lock, root, SPECFIRST_HEAVY_WAIT="0.4"), text=True,
                              timeout=20)
    finally:
        go.write_text("", encoding="ascii")
        holder.wait(timeout=20)
    assert done.returncode == 75 and not ran.exists()
    assert f"refused: late: the heavy lock {lock} was not free after 0 s; held by pid " in \
        done.stdout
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
                          capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stdout + done.stderr
    lines = done.stdout.splitlines()
    assert lines[-1] == "ran inside"
    assert lines[-2].startswith(f"heavy lock {lock}: held by the caller (pid ")
    assert lines[-2].endswith("; not taken again")


def test_in_one_process_the_lock_is_taken_once(lock):
    said: list[str] = []
    with resources.heavy("outer", said.append) as outer:
        assert outer.fd is not None and resources.holding_ancestor(lock) == os.getpid()
        assert resources.report()[1] == f"heavy lock {lock}: held by the caller"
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
        holder.wait(timeout=20)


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
        shell.wait(timeout=20)
    assert shell.returncode == 0 and not resources.holder_file(lock).exists()
    assert subprocess.run(["flock", "-n", str(lock), "true"]).returncode == 0


def test_a_thread_waits_for_the_lock_without_a_signal(lock):
    """Outside the main thread there is no alarm: the wait asks again until its limit."""
    import fcntl

    lock.write_bytes(b"")
    first = os.open(lock, os.O_RDONLY)
    second = os.open(lock, os.O_RDONLY)
    fcntl.flock(first, fcntl.LOCK_EX)
    results: list[bool] = []
    try:
        thread = threading.Thread(target=lambda: results.append(
            resources._flock_within(second, 0.3)))
        thread.start()
        thread.join(timeout=10)
        assert results == [False]
        threading.Timer(0.2, lambda: os.close(first)).start()
        thread = threading.Thread(target=lambda: results.append(
            resources._flock_within(second, 10)))
        thread.start()
        thread.join(timeout=20)
        assert results == [False, True]
    finally:
        os.close(second)


def test_the_wait_in_the_main_thread_ends_by_an_alarm_and_restores_the_handler(lock):
    import fcntl

    lock.write_bytes(b"")
    first = os.open(lock, os.O_RDONLY)
    second = os.open(lock, os.O_RDONLY)
    fcntl.flock(first, fcntl.LOCK_EX)
    before = signal.getsignal(signal.SIGALRM)
    try:
        began = time.monotonic()
        assert resources._flock_within(second, 0.3) is False
        assert 0.25 < time.monotonic() - began < 5
        assert signal.getsignal(signal.SIGALRM) is before
        os.close(first)
        assert resources._flock_within(second, 5) is True
    finally:
        os.close(second)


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
