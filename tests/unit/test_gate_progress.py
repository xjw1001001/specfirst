"""The resume points of a gate run (issue #54): build/gates/<wp>/progress.jsonl."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap

from specfirst import gates
from specfirst.gates import Check, run_gate


def progress(repo) -> list[dict]:
    path = repo / "build" / "gates" / "demo" / gates.PROGRESS
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def passing(ctx):
    return True


def failing(ctx):
    return False


def test_each_check_leaves_a_line_when_it_starts_and_when_it_ends(repo, git):
    checks = (Check("one", "cmd", passing), Check("two", "cmd", failing))
    assert run_gate(repo, "demo", checks, echo=lambda line: None) == 1
    commit = git(repo, "rev-parse", "HEAD")
    lines = progress(repo)
    assert all(line["wp"] == "demo" and line["commit"] == commit for line in lines)
    seconds = [line.pop("seconds") for line in lines if "seconds" in line]
    assert len(seconds) == 2 and all(isinstance(value, float) for value in seconds)
    rest = [{key: value for key, value in line.items() if key not in ("wp", "commit")}
            for line in lines]
    assert rest == [
        {"event": "start", "checks": 2},
        {"check": "one", "number": 1, "of": 2, "result": "started"},
        {"check": "one", "number": 1, "of": 2, "result": "PASS"},
        {"check": "two", "number": 2, "of": 2, "result": "started"},
        {"check": "two", "number": 2, "of": 2, "result": "FAIL"},
        {"event": "end", "result": "FAIL"},
    ]


def test_a_run_that_is_killed_names_the_check_it_stopped_in(repo, root):
    """The planted stop: the second of three checks kills the run."""
    code = textwrap.dedent("""
        import os, signal, sys
        from pathlib import Path
        from specfirst.gates import Check, run_gate

        def fine(ctx):
            return True

        def dies(ctx):
            os.kill(os.getpid(), signal.SIGKILL)

        run_gate(Path(sys.argv[1]), "demo", (Check("one", "cmd", fine),
                 Check("two", "cmd", dies), Check("three", "cmd", fine)))
    """)
    env = {**os.environ, "PYTHONPATH": str(root / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([sys.executable, "-c", code, str(repo)], env=env, capture_output=True)
    assert done.returncode == -9
    lines = progress(repo)
    assert lines[-1]["check"] == "two" and lines[-1]["result"] == "started"
    assert (lines[-1]["number"], lines[-1]["of"]) == (2, 3)
    assert lines[-2]["check"] == "one" and lines[-2]["result"] == "PASS"
    assert not any(line.get("check") == "three" or line.get("event") == "end" for line in lines)


def test_a_new_run_begins_a_new_file(repo):
    checks = (Check("one", "cmd", passing),)
    assert run_gate(repo, "demo", checks, echo=lambda line: None) == 0
    assert run_gate(repo, "demo", checks, echo=lambda line: None) == 0
    lines = progress(repo)
    assert [line.get("event") for line in lines] == ["start", None, None, "end"]
    assert lines[-1]["result"] == "PASS"


def test_a_gate_that_stops_before_its_checks_says_so(repo):
    (repo / "README.md").write_bytes(b"edited after the commit\n")
    checks = (Check("one", "cmd", passing),)
    assert run_gate(repo, "demo", checks, echo=lambda line: None, require_clean=True) == 1
    assert [(line.get("event"), line.get("result")) for line in progress(repo)] == [
        ("start", None), ("end", "FAIL")]
