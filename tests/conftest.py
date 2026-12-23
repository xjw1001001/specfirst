"""Shared fixtures."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from specfirst.paths import repo_root

# Variables that tell git which repository, or which config file, to use. `eval "$(python -m
# specfirst.paths)"` exports GIT_DIR and GIT_WORK_TREE of the checkout; in a
# test run that inherits them, a test's `git init` in a temporary folder
# re-initialises the real repository and writes core.worktree into its
# config, and its `git add` and `git commit` act on the real worktree
# (lesson 98). No test needs them: specfirst's own git calls pass their
# environment explicitly (specfirst.paths.git_env).
GIT_LOCATION = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE",
                "GIT_PREFIX", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS")
for _name in GIT_LOCATION:
    os.environ.pop(_name, None)


@pytest.fixture(scope="session")
def root() -> Path:
    return repo_root(Path(__file__).resolve().parent)


@pytest.fixture(autouse=True)
def _a_heavy_lock_of_the_tests(tmp_path_factory, monkeypatch):
    """No test takes the heavy-job lock of the machine (specfirst.resources).

    Code under test that takes the lock, in this process or in one it starts,
    gets a file of this test session (and its slots and CORE lock beside it).
    A suite that runs under the machine's lock therefore never waits for it a
    second time. Nor does a slot taken in a test move this process or a test's
    command to the processors of that slot: a test that tests it asks for it.
    And no wait in a test lasts hours: code that should have found a lock free,
    or held by its caller, and waits instead fails the test within two minutes.
    Under `flock` by hand the test run holds a slot of the machine all the
    while (lesson 125). Memory is the machine's unless a test plants it
    (SPECFIRST_MEMINFO).

    Nor does a test ask Windows which drive holds the disk of WSL. The floors of
    a job would, by a Windows program (`reg.exe`), and on 2026-12-23 two tests
    failed because Windows needed over 20 s to start it. A folder of the test
    session stands for the drive.
    """
    monkeypatch.delenv("SPECFIRST_MEMINFO", raising=False)
    monkeypatch.setenv("SPECFIRST_HEAVY_LOCK", str(tmp_path_factory.getbasetemp() / "heavy.lock"))
    monkeypatch.setenv("SPECFIRST_HEAVY_PIN", "0")
    monkeypatch.setenv("SPECFIRST_HEAVY_WAIT", "120")
    drive = tmp_path_factory.getbasetemp() / "c"
    drive.mkdir(exist_ok=True)
    monkeypatch.setenv("SPECFIRST_HOST_DRIVE", str(drive))


@pytest.fixture
def every_processor():
    """This process, and what it starts, on every processor of the machine during the test.

    A test of the processors of a slot then never starts on the processors it
    expects, as a run under `taskset -c 4-7` or in slot 0 would (review G1 of
    the amendment of ADR-034): the set seen is the one the code set.
    """
    before = os.sched_getaffinity(0)
    os.sched_setaffinity(0, range(os.cpu_count() or 1))
    try:
        yield os.sched_getaffinity(0)
    finally:
        os.sched_setaffinity(0, before)


@pytest.fixture
def git(tmp_path, monkeypatch):
    """Run git in a sandbox: no user or system configuration, a fixed identity.

    The variables are set in the environment, so code under test that calls
    git sees the same sandbox.
    """
    config = tmp_path / "gitconfig-empty"
    config.write_text("", encoding="ascii")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.invalid")
        monkeypatch.setenv(f"GIT_{role}_DATE", "2026-01-01T00:00:00+00:00")

    def run(cwd: Path, *args: str) -> str:
        done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
        assert done.returncode == 0, f"git {' '.join(args)}: {done.stderr}"
        return done.stdout.strip()

    return run


@pytest.fixture
def repo(tmp_path, git) -> Path:
    """An empty git repository on branch main with one commit."""
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "--quiet", "-b", "main")
    (path / "README.md").write_bytes(b"demo\n")
    git(path, "add", "README.md")
    git(path, "commit", "--quiet", "-m", "first")
    return path


@pytest.fixture
def named_by_git_variables(tmp_path, git) -> SimpleNamespace:
    """A repository with a linked worktree, and the variables that name it.

    `eval "$(python -m specfirst.paths)"` exports GIT_DIR and GIT_WORK_TREE
    of a worktree like these. A test or a script run in that shell must not
    write into it (lesson 98). `state()` is what such a write would change:
    the common config, the worktree's commit, its index and the refs.
    """
    main = tmp_path / "named"
    main.mkdir()
    git(main, "init", "--quiet", "-b", "main")
    (main / "a.md").write_bytes(b"a\n")
    git(main, "add", "a.md")
    git(main, "commit", "--quiet", "-m", "named")
    worktree = tmp_path / "named-worktree"
    git(main, "worktree", "add", "--quiet", "-b", "track/named", str(worktree))
    env = {"GIT_DIR": str(main / ".git" / "worktrees" / worktree.name),
           "GIT_WORK_TREE": str(worktree)}

    def state() -> tuple:
        index = main / ".git" / "worktrees" / worktree.name / "index"
        return ((main / ".git" / "config").read_bytes(), index.read_bytes(),
                git(worktree, "rev-parse", "HEAD"), git(main, "for-each-ref"),
                git(worktree, "status", "--porcelain"))

    return SimpleNamespace(main=main, worktree=worktree, env=env, state=state)
