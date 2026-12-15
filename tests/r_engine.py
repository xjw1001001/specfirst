"""The R engine in a test (issue #63): a test that runs it calls `need()` first.

Where Rscript is not on the path, or the pinned R library does not load (SPECFIRST_R_LIBS
unset, or naming a folder that does not hold the library of env/r-packages.lock), the
test is skipped with that reason; under SPECFIRST_STRICT=1, which a gate sets for the test
folders it runs strictly (tests/methods, tests/pilot, ...), it fails: those never pass by
skipping. A gate's unit tests and `make test` run without it, so there a missing library
skips; every gate checks the library first (`specfirst doctor`). The check is the one
`specfirst doctor` makes (env/check_r.R over the packages of env/r-packages.txt), made once
per test session.

This guard is for tests only. The engine itself (specfirst.machine.rengine) asks for
Rscript alone and raises its own error where the R process fails, so no command and no
gate check skips the R engine because of it.
"""

from __future__ import annotations

import functools
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from specfirst.doctor import read_list

ROOT = Path(__file__).resolve().parent.parent
REASON = "the pinned R library does not load"


@functools.cache
def missing() -> str | None:
    """Why the R engine cannot run in this test session, or None."""
    if shutil.which("Rscript") is None:
        return "Rscript is not installed"
    packages = read_list(ROOT / "env" / "r-packages.txt")
    done = subprocess.run(["Rscript", "--vanilla", str(ROOT / "env" / "check_r.R"), *packages],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode == 0:
        return None
    said = [line.strip() for line in (done.stdout + done.stderr).split("\n") if line.strip()]
    return (f"{REASON} ({said[-1] if said else f'exit {done.returncode}'}): source "
            "scripts/env.sh, and run make install where the library is missing")


def need() -> None:
    """Skip the test where the R engine cannot run, with the reason; fail under a gate."""
    reason = missing()
    if reason is None:
        return
    if os.environ.get("SPECFIRST_STRICT") == "1":
        pytest.fail(reason)
    pytest.skip(reason)
