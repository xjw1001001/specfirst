"""The gate ops-1 (issues #49 and #54, review finding N1 of clone-cleanup).

Its check of the planted defects reads a JUnit report: here the report is
planted, with a test missing, skipped or failed (rule R5).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from specfirst import gates


def report(tmp_path: Path, names: list[str], inner: dict[str, str] | None = None) -> Path:
    cases = []
    for name in names:
        child = (inner or {}).get(name)
        cases.append(f'<testcase classname="tests.unit.demo" name="{name}" time="0.1">'
                     f'{child or ""}</testcase>')
    path = tmp_path / "ops-tests.xml"
    path.write_text('<?xml version="1.0" encoding="utf-8"?>\n<testsuites><testsuite name="pytest">'
                    + "".join(cases) + "</testsuite></testsuites>\n", encoding="utf-8")
    return path


def test_the_gate_names_its_checks():
    names = [check.name for check in gates.GATES["ops-1"]]
    assert names == ["environment", "lint", "unit tests", "resources", "planted defects", "hook",
                     "pushed tree", "ASCII"]


def test_every_acceptance_test_is_a_test_of_the_files_the_gate_runs(root):
    # A file, or one test of a file (`path::name`).
    text = "".join((root / name.split("::")[0]).read_text(encoding="ascii")
                   for name in gates.OPS_TEST_FILES)
    for name in gates.OPS_ACCEPTANCE:
        assert f"\ndef {name}(" in text, name
    assert len(set(gates.OPS_ACCEPTANCE)) == len(gates.OPS_ACCEPTANCE)


def test_a_report_with_every_acceptance_test_passed_has_no_problem(tmp_path):
    names = [*gates.OPS_ACCEPTANCE, "test_another"]
    # A test with parameters runs once for each: its name carries the parameter.
    names[0] = names[0] + "[code]"
    assert gates.ops_problems(report(tmp_path, names)) == []


def test_an_acceptance_test_that_did_not_run_is_a_problem(tmp_path):
    gone = "test_under_the_floor_nothing_is_cloned"
    names = [name for name in gates.OPS_ACCEPTANCE if name != gone]
    assert gates.ops_problems(report(tmp_path, names)) == [
        f"the acceptance test {gone} did not run"]


def test_a_skipped_or_failed_test_is_a_problem(tmp_path):
    names = list(gates.OPS_ACCEPTANCE)
    inner = {names[1]: '<skipped message="not Linux" />', names[2]: '<failure message="no" />'}
    assert sorted(gates.ops_problems(report(tmp_path, names, inner))) == sorted(
        [f"{names[1]}: skipped", f"{names[2]}: failure"])


def test_a_test_run_never_writes_into_the_repository_that_git_variables_name(
        root, named_by_git_variables):
    """Lesson 98: a run of the tests in a shell where `python -m specfirst.paths` was evaluated.

    The test runs one test whose fixture makes a repository of its own with
    `git init`, `git add` and `git commit`, with GIT_DIR and GIT_WORK_TREE of
    another repository's worktree in its environment.
    """
    named = named_by_git_variables
    before = named.state()
    done = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q",
                           "tests/unit/test_gates.py::test_gate_names_the_commit"],
                          cwd=root, env={**os.environ, **named.env}, capture_output=True,
                          text=True, timeout=300)
    assert done.returncode == 0, done.stdout[-3000:] + done.stderr[-2000:]
    assert named.state() == before


def test_no_report_is_a_problem(tmp_path):
    assert gates.ops_problems(tmp_path / "none.xml") == [
        f"no test report at {tmp_path / 'none.xml'}"]
