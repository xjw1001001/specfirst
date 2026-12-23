"""scripts/clean_clone_gate.sh on a repository made for the test (issues #54, N1).

The repository under test holds a stand-in install and a stand-in
`specfirst`, so a run takes a second: what is tested is the script, its
lock, its floor and its end, not a gate. The lock is a file of the test.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import time
from contextlib import suppress
from pathlib import Path
from types import SimpleNamespace

import pytest

from specfirst import resources

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="the script is run under Linux")

# A test waits for an event: a line of the log, a file, a process that ends. A limit only stops
# one that hangs, and a test that passes never waits for it, so it is long: a run of the script
# takes a second or two here and took 24 s on a busy machine on 2026-12-23.
HANG_S = 300.0
# What the script must not wait for lasts far longer than that limit: a script that waits for it
# is stopped at the limit, and the test fails.
STAYS_S = 900
# How long the script waits for its log writer, in seconds, where a process keeps the output
# open. Not the default of 10, and in minutes it would be over HANG_S. A shorter wait could end
# before a busy machine lets the writer write the last lines.
TEE_S = "9"

ENV_SH = """\
specfirst() {
  case "$1" in
    fetch) echo "stand-in fetch" ;;
    gate)
      mkdir -p "build/gates/$2"
      GATE_BODY
      echo "GATE $2: PASS" | tee "build/gates/$2/gate.log"
      ;;
  esac
}
"""


def until(done, seconds: float = HANG_S) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if done():
            return True
        time.sleep(0.02)
    return False


@pytest.fixture
def clean_clone(tmp_path, git, root, monkeypatch):
    """A checkout that holds the script, and a way to run it on a stand-in repository."""
    checkout = tmp_path / "checkout"
    (checkout / "scripts").mkdir(parents=True)
    shutil.copy(root / "scripts" / "clean_clone_gate.sh", checkout / "scripts")
    (checkout / "src").symlink_to(root / "src")
    clones = tmp_path / "clones"
    clones.mkdir()
    lock = tmp_path / "lockdir" / "heavy.lock"
    lock.parent.mkdir()
    for name in ("SPECFIRST_FLOORS", "SPECFIRST_HEAVY_WAIT", "SPECFIRST_TEE_WAIT",
                 "SPECFIRST_KEEP_CLONE", "SPECFIRST_SLOT_RESERVE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("SPECFIRST_HEAVY_LOCK", str(lock))
    # One slot unless a test asks for two (the amendment of ADR-034).
    monkeypatch.setenv("SPECFIRST_HEAVY_SLOTS", "1")
    monkeypatch.setenv("TMPDIR", str(clones))
    log = checkout / "build" / "gates" / "demo" / "clean-clone.log"

    def repository(install: str = 'echo "stand-in install"', gate: str = ":") -> tuple[Path, str]:
        path = tmp_path / "repository"
        (path / "env").mkdir(parents=True)
        (path / "scripts").mkdir()
        git(path, "init", "--quiet", "-b", "main")
        (path / "env" / "install.sh").write_text(install + "\n", encoding="ascii")
        (path / "scripts" / "env.sh").write_text(ENV_SH.replace("GATE_BODY", gate),
                                                 encoding="ascii")
        git(path, "add", ".")
        git(path, "commit", "--quiet", "-m", "stand-in")
        return path, git(path, "rev-parse", "HEAD")

    def command(path: Path, commit: str, by_hand: bool = False) -> list[str]:
        script = ["bash", str(checkout / "scripts" / "clean_clone_gate.sh"), "demo", str(path),
                  commit]
        return ["flock", str(lock), *script] if by_hand else script

    def run(path: Path, commit: str, by_hand: bool = False, **env: str):
        done = subprocess.run(command(path, commit, by_hand), env={**os.environ, **env},
                              capture_output=True, text=True, timeout=HANG_S)
        return done.returncode, log.read_text(encoding="utf-8")

    def lock_is_free(path: Path = lock) -> bool:
        return subprocess.run(["flock", "-n", str(path), "true"]).returncode == 0

    return SimpleNamespace(repository=repository, command=command, run=run, log=log, lock=lock,
                           slot1=lock.with_name("heavy.1.lock"), clones=clones, checkout=checkout,
                           lock_is_free=lock_is_free, tmp=tmp_path)


@pytest.fixture
def left_behind(tmp_path):
    """An install that leaves a process behind which keeps the output open, until the test ends."""
    pidfile = tmp_path / "left-behind.pid"

    def pid() -> int:
        return int(pidfile.read_text(encoding="ascii"))

    yield SimpleNamespace(install=f"sleep {STAYS_S} &\necho $! > '{pidfile}'", pid=pid)
    if pidfile.exists():
        with suppress(ProcessLookupError):
            os.kill(pid(), signal.SIGKILL)


def says_it_waits(env, job: subprocess.Popen) -> bool:
    """Whether the script waits for the lock, by its line in the log; not if it has ended."""
    assert until(lambda: job.poll() is not None
                 or (env.log.exists() and "waiting up to" in env.log.read_text()))
    return job.poll() is None


TWO_SLOTS = {"SPECFIRST_HEAVY_SLOTS": "2", "SPECFIRST_SLOT_RESERVE": "0"}
needs_eight = pytest.mark.skipif((os.cpu_count() or 1) < 8, reason="processors 0 to 7 are needed")


def held_by_hand(env, tmp: Path):
    """Another job that holds the lock, wrapped by hand, until `release` exists."""
    started, release = tmp / "other.started", tmp / "other.release"
    script = f"echo yes > '{started}'; while [ ! -e '{release}' ]; do sleep 0.02; done"
    process = subprocess.Popen(["flock", str(env.lock), "sh", "-c", script])
    assert until(started.exists)
    return process, release


@pytest.mark.parametrize("by_hand", [False, True])
def test_a_run_takes_the_lock_holds_the_floor_and_deletes_its_clone(clean_clone, by_hand):
    env = clean_clone
    code, log = env.run(*env.repository(), by_hand=by_hand)
    assert code == 0, log
    lines = log.splitlines()
    assert lines[0] == "clean clone gate demo"
    if by_hand:
        assert lines[1].startswith(f"heavy lock {env.lock}: held by the caller (pid ")
    else:
        assert lines[1] == f"heavy lock {env.lock}: taken"
    assert lines[2].startswith("resources: ") and lines[2].endswith(
        f" GB free on the folder of the clone ({env.clones}), floor 8 GB")
    assert any(line.endswith(" GB of memory available, floor 2 GB") for line in lines[3:5])
    # The lock and the floor come before the first step.
    assert lines.index(lines[2]) < next(i for i, line in enumerate(lines) if line[:2] == "$ ")
    assert "clean clone gate demo: PASS" in log and "GATE demo: PASS" in log
    assert lines[-1].startswith("clone deleted: ") and list(env.clones.iterdir()) == []
    assert (env.checkout / "build/gates/demo/clone/gate.log").read_text() == "GATE demo: PASS\n"
    assert env.lock_is_free() and not Path(str(env.lock) + ".holder").exists()


def test_under_the_floor_nothing_is_cloned(clean_clone):
    """The planted floor: more free disk is asked for than any machine has."""
    env = clean_clone
    code, log = env.run(*env.repository(), SPECFIRST_FLOORS="clean-clone.disk=99999")
    assert code == 75
    lines = log.splitlines()
    assert lines[0] == "clean clone gate demo" and lines[1] == f"heavy lock {env.lock}: taken"
    assert lines[2].startswith("refused: clean-clone: ")
    assert f" GB free on the folder of the clone ({env.clones}), 99999 GB needed " \
           "(from SPECFIRST_FLOORS)" in lines[2]
    assert len(lines) == 3 and "$ " not in log
    assert list(env.clones.iterdir()) == []
    assert env.lock_is_free() and not Path(str(env.lock) + ".holder").exists()


def test_a_second_job_waits_for_the_lock_then_runs(clean_clone):
    env = clean_clone
    path, commit = env.repository()
    other, release = held_by_hand(env, env.tmp)
    try:
        job = subprocess.Popen(env.command(path, commit), stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
        assert says_it_waits(env, job)
        time.sleep(0.3)  # a script that goes on all the same would clone now; no pass needs it
        assert job.poll() is None and list(env.clones.iterdir()) == []
        release.write_text("", encoding="ascii")
        assert job.wait(timeout=HANG_S) == 0
    finally:
        release.write_text("", encoding="ascii")
        other.wait(timeout=HANG_S)
    log = env.log.read_text(encoding="utf-8")
    assert f"heavy lock {env.lock}: held by pid {other.pid} (flock), wrapped by hand; " \
           "waiting up to 360 min" in log
    assert "taken after" in log and "clean clone gate demo: PASS" in log


def test_the_wait_for_the_lock_has_a_limit(clean_clone):
    env = clean_clone
    other, release = held_by_hand(env, env.tmp)
    try:
        code, log = env.run(*env.repository(), SPECFIRST_HEAVY_WAIT="0.4")
    finally:
        release.write_text("", encoding="ascii")
        other.wait(timeout=HANG_S)
    assert code == 75 and list(env.clones.iterdir()) == []
    assert f"refused: clean-clone demo: the heavy lock {env.lock} was not free after" in log
    assert "$ " not in log


@pytest.mark.parametrize("by_hand", [False, True])
def test_a_process_left_behind_keeps_neither_the_script_nor_the_lock(clean_clone, left_behind,
                                                                     by_hand):
    """Review N1 of clone-cleanup: a step leaves a process that keeps the output open.

    Before, the script waited for it and the caller's lock with it; here it would
    wait 900 s, and `run` stops it after 300 s. How long the script takes is the
    machine's. The output of the run is read through a pipe here, as a caller
    would read it.
    """
    env = clean_clone
    path, commit = env.repository(install=left_behind.install)
    code, log = env.run(path, commit, by_hand=by_hand, SPECFIRST_TEE_WAIT=TEE_S)
    os.kill(left_behind.pid(), 0)  # the script has ended and it is still there
    assert env.lock_is_free()  # and does not hold the lock
    assert code == 0 and "clean clone gate demo: PASS" in log
    lines = log.splitlines()
    assert lines[-2].startswith("clone deleted: ") and list(env.clones.iterdir()) == []
    assert lines[-1] == (f"log writer stopped after {TEE_S} s: a process that a step left "
                         "behind keeps the output open")


def test_with_slot_0_held_the_script_takes_slot_1(clean_clone):
    env = clean_clone
    path, commit = env.repository()
    other, release = held_by_hand(env, env.tmp)
    try:
        code, log = env.run(path, commit, **TWO_SLOTS)
        assert env.lock_is_free(env.slot1)  # given back when the script ended
    finally:
        release.write_text("", encoding="ascii")
        other.wait(timeout=HANG_S)
    assert code == 0, log
    lines = log.splitlines()
    assert lines[1] == f"heavy lock {env.slot1}: taken (slot 1)"
    assert "waiting" not in log and "clean clone gate demo: PASS" in log
    assert not Path(str(env.slot1) + ".holder").exists()


def test_the_script_wrapped_by_hand_in_slot_1_leaves_no_slot_behind(clean_clone, left_behind):
    """`flock <slot 1> scripts/clean_clone_gate.sh ...`: the script closes the open file of
    slot 1 it inherits as well as that of slot 0 (review pass 3, G2 b, whose test this is)."""
    env = clean_clone
    path, commit = env.repository(install=left_behind.install)
    done = subprocess.run(["flock", str(env.slot1), *env.command(path, commit)],
                          env={**os.environ, **TWO_SLOTS, "SPECFIRST_TEE_WAIT": TEE_S},
                          capture_output=True, text=True, timeout=HANG_S)
    log = env.log.read_text(encoding="utf-8")
    os.kill(left_behind.pid(), 0)  # the process left behind is still there
    assert done.returncode == 0, log
    assert f"heavy lock {env.slot1}: held by the caller (pid " in log
    assert env.lock_is_free(), "slot 0 is held"
    assert env.lock_is_free(env.slot1), "slot 1 is held by the process left behind"


def test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone(clean_clone):
    """Item 3 of the amendment: slot 1 asks the floor of a clean clone and the reserve.

    The memory the script reads is planted (SPECFIRST_MEMINFO), 1 GB, not read
    by the test and again by the script on a machine where other jobs run
    (K2 of review pass 5, lesson 158). The floor and the reserve are each
    seven tenths of it. Slot 1 then needs more than there is, and without the
    floor it would not; the script waits for slot 0 and is refused, with the
    reason, before it clones. On the memory of the machine itself slot 1
    would be taken.
    """
    env = clean_clone
    meminfo = env.tmp / "meminfo"
    meminfo.write_text("MemTotal: 2000000 kB\nMemAvailable: 1000000 kB\n", encoding="ascii")
    part = 0.7 * 1000000 * 1024 / resources.GB
    path, commit = env.repository()
    other, release = held_by_hand(env, env.tmp)
    try:
        code, log = env.run(path, commit, SPECFIRST_HEAVY_SLOTS="2",
                            SPECFIRST_SLOT_RESERVE=f"{part:.2f}",
                            SPECFIRST_FLOORS=f"clean-clone.memory={part:.2f}",
                            SPECFIRST_HEAVY_WAIT="1", SPECFIRST_MEMINFO=str(meminfo))
    finally:
        release.write_text("", encoding="ascii")
        other.wait(timeout=HANG_S)
    assert code == 75, log
    assert f"{part:.2f}" == "0.72"
    assert (f"heavy lock {env.slot1}: free, but 1.0 GB of memory available (SPECFIRST_MEMINFO), "
            "1.44 GB needed with the reserve of 0.72 GB of slot 1 (SPECFIRST_SLOT_RESERVE); "
            "waiting for slot 0") in log
    assert "refused: clean-clone demo: no slot of the heavy lock " in log
    assert list(env.clones.iterdir()) == []


def test_a_process_left_behind_keeps_neither_slot(clean_clone, left_behind):
    """Review N1 of clone-cleanup in slot 1: no step inherits an open file of any slot."""
    env = clean_clone
    path, commit = env.repository(install=left_behind.install)
    other, release = held_by_hand(env, env.tmp)
    try:
        code, log = env.run(path, commit, SPECFIRST_TEE_WAIT=TEE_S, **TWO_SLOTS)
    finally:
        release.write_text("", encoding="ascii")
        other.wait(timeout=HANG_S)
    os.kill(left_behind.pid(), 0)  # it is still there
    assert env.lock_is_free(env.slot1) and env.lock_is_free()
    assert code == 0 and f"heavy lock {env.slot1}: taken (slot 1)" in log


@needs_eight
def test_the_script_and_its_gate_run_on_the_processors_of_the_slot(clean_clone, every_processor):
    assert len(every_processor) >= 8  # the script does not start on 4-7 (review J1 of pass 4)
    env = clean_clone
    seen = env.tmp / "cpus"
    path, commit = env.repository(gate=f"grep Cpus_allowed_list /proc/self/status > '{seen}'")
    other, release = held_by_hand(env, env.tmp)
    try:
        code, log = env.run(path, commit, SPECFIRST_HEAVY_PIN="1", **TWO_SLOTS)
    finally:
        release.write_text("", encoding="ascii")
        other.wait(timeout=HANG_S)
    assert code == 0, log
    assert f"heavy lock {env.slot1}: taken (slot 1, processors 4-7)" in log
    assert seen.read_text(encoding="ascii").split() == ["Cpus_allowed_list:", "4-7"]


def test_git_variables_of_the_caller_reach_no_repository(clean_clone, named_by_git_variables):
    """Lesson 98: the script called from a shell where `python -m specfirst.paths` was evaluated."""
    env, named = clean_clone, named_by_git_variables
    before = named.state()
    path, commit = env.repository()
    code, log = env.run(path, commit, **named.env)
    assert code == 0 and "clean clone gate demo: PASS" in log, log
    assert named.state() == before


def test_a_run_without_a_process_left_behind_does_not_wait(clean_clone):
    """The wait it must not make is 900 s long; `run` stops the script after 300 s."""
    env = clean_clone
    path, commit = env.repository()
    code, log = env.run(path, commit, SPECFIRST_TEE_WAIT=str(STAYS_S))
    assert code == 0 and "log writer" not in log


def test_term_to_the_group_during_the_gate_deletes_the_clone_and_frees_the_lock(clean_clone):
    env = clean_clone
    under_way = env.tmp / "gate.started"
    path, commit = env.repository(gate=f"echo yes > '{under_way}'; sleep {STAYS_S}")
    job = subprocess.Popen(env.command(path, commit), stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        # The gate itself says that it runs; its line in the log comes from another process.
        assert until(lambda: under_way.exists() or job.poll() is not None)
        assert job.poll() is None and not env.lock_is_free()
        os.killpg(job.pid, signal.SIGTERM)
        assert job.wait(timeout=HANG_S) == 143
    finally:
        if job.poll() is None:
            os.killpg(job.pid, signal.SIGKILL)
            job.wait()
    log = env.log.read_text(encoding="utf-8")
    assert "$ specfirst gate demo" in log
    assert "clone deleted: " in log and "PASS" not in log
    assert list(env.clones.iterdir()) == []
    assert env.lock_is_free() and not Path(str(env.lock) + ".holder").exists()


def test_term_to_the_group_while_waiting_for_the_lock_ends_the_script(clean_clone):
    env = clean_clone
    path, commit = env.repository()
    other, release = held_by_hand(env, env.tmp)
    try:
        job = subprocess.Popen(env.command(path, commit), stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, start_new_session=True)
        assert says_it_waits(env, job)
        os.killpg(job.pid, signal.SIGTERM)
        assert job.wait(timeout=HANG_S) == 143
        assert list(env.clones.iterdir()) == []
    finally:
        release.write_text("", encoding="ascii")
        other.wait(timeout=HANG_S)
    assert env.lock_is_free()


def test_a_wait_that_is_not_a_number_is_refused(clean_clone):
    env = clean_clone
    path, commit = env.repository()
    done = subprocess.run(env.command(path, commit), capture_output=True, text=True,
                          env={**os.environ, "SPECFIRST_TEE_WAIT": "soon"})
    assert done.returncode == 2
    assert "SPECFIRST_TEE_WAIT is not a number of seconds: soon" in done.stderr


def test_slots_that_cannot_be_read_stop_the_script_with_the_reason(clean_clone):
    env = clean_clone
    path, commit = env.repository()
    done = subprocess.run(env.command(path, commit), capture_output=True, text=True,
                          env={**os.environ, "SPECFIRST_HEAVY_SLOTS": "two"}, timeout=HANG_S)
    assert done.returncode == 2
    assert ("(python3 -m specfirst.resources slot-paths): SPECFIRST_HEAVY_SLOTS: 'two' is not "
            "a number of slots (1 or more)") in done.stderr
