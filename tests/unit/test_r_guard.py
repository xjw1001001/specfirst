"""The tests that run the R engine, where the pinned R library does not load (issue #63).

With Rscript on the path but SPECFIRST_R_LIBS unset, or naming a folder that is not the
library, such a test is skipped with that reason, as it is without Rscript; under
SPECFIRST_STRICT=1, which a gate sets for the test folders it runs strictly, it fails:
those never pass by skipping (tests/r_engine.py).
These tests run the tests of tests/unit/test_rengine.py in a pytest of their own.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TESTS = ROOT / "tests"
REASON = "the pinned R library does not load"
# The guard on Rscript alone, written so that this file does not hold it.
RSCRIPT_ALONE = re.compile(r"rengine\.available\(\)")


def _rengine_tests(tmp_path: Path, name: str, **env: str | None) -> subprocess.CompletedProcess:
    given = dict(os.environ)
    for key, value in env.items():
        if value is None:
            given.pop(key, None)
        else:
            given[key] = value
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-rsf", "-p", "no:cacheprovider",
         f"--basetemp={tmp_path / name}", str(TESTS / "unit" / "test_rengine.py")],
        cwd=ROOT, env=given, capture_output=True, text=True, encoding="utf-8",
        errors="replace")


def _counts(done: subprocess.CompletedProcess) -> dict[str, int]:
    last = [line for line in done.stdout.split("\n") if line.strip()][-1]
    return {word: int(number) for number, word in re.findall(r"(\d+) (\w+)", last)}


@pytest.fixture
def rscript():
    if shutil.which("Rscript") is None:
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail("Rscript is not installed")
        pytest.skip("Rscript is not installed: without it the R tests skip already")


def test_without_the_pinned_library_the_r_tests_skip_with_the_reason(rscript, tmp_path):
    empty = tmp_path / "no-library"
    empty.mkdir()
    for name, library in (("empty", str(empty)), ("unset", None)):
        done = _rengine_tests(tmp_path, name, SPECFIRST_R_LIBS=library, R_LIBS_USER=library,
                              SPECFIRST_STRICT=None)
        counts = _counts(done)
        assert done.returncode == 0 and "failed" not in counts, done.stdout[-3000:]
        assert counts.get("skipped", 0) >= 1 and counts.get("passed", 0) >= 1, done.stdout
        skipped = [line for line in done.stdout.split("\n") if line.startswith("SKIPPED")]
        assert skipped and all(REASON in line for line in skipped), done.stdout[-3000:]


def test_under_a_gate_a_missing_library_fails_and_is_not_skipped(rscript, tmp_path):
    empty = tmp_path / "no-library"
    empty.mkdir()
    done = _rengine_tests(tmp_path, "strict", SPECFIRST_R_LIBS=str(empty),
                          R_LIBS_USER=str(empty), SPECFIRST_STRICT="1")
    counts = _counts(done)
    assert done.returncode != 0 and counts.get("failed", 0) >= 1, done.stdout[-3000:]
    assert "skipped" not in counts, done.stdout[-3000:]
    assert REASON in done.stdout, done.stdout[-3000:]


def test_no_test_guards_the_r_engine_on_rscript_alone():
    """A test that runs the R engine asks `r_engine.need()` (or `r_engine.missing()`),
    which also loads the pinned library; the engine's own `available()` asks only for
    Rscript on the path, and a test guarded by it fails where the library does not load."""
    found = []
    for path in sorted(TESTS.rglob("*.py")):
        for number, line in enumerate(path.read_text(encoding="utf-8").split("\n"), start=1):
            if RSCRIPT_ALONE.search(line):
                found.append(f"{path.relative_to(ROOT).as_posix()}:{number}")
    assert found == []
