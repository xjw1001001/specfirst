"""The unit suite of a gate in parts (ADR-034, fifth amendment; specfirst.unitparts).

Each test runs the check on a small checkout of its own, with a defect planted in it or in
the split: a test that is missing or runs twice, a part that fails, dies, hangs or ends
without a report must each fail the check and be named (rule R5).
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

from specfirst import gates, resources, unitparts

FINE = "def test_one():\n    pass\n\n\ndef test_two():\n    pass\n"
MEMINFO = "MemTotal: 16000000 kB\nMemAvailable: {} kB\n"


@pytest.fixture
def suite(tmp_path):
    """Write a small checkout with the given test files; the folder."""
    def write(files: dict[str, str], conftest: str = "") -> Path:
        root = tmp_path / "checkout"
        (root / "tests").mkdir(parents=True)
        (root / "pyproject.toml").write_text(
            '[tool.pytest.ini_options]\ntestpaths = ["tests"]\naddopts = "-ra"\n'
            'markers = ["evidence: needs the cache"]\n', encoding="ascii")
        (root / "tests" / "conftest.py").write_text(textwrap.dedent(conftest), encoding="ascii")
        for name, text in files.items():
            (root / "tests" / name).write_text(textwrap.dedent(text), encoding="ascii")
        return root
    return write


def check(root: Path, **options) -> tuple[bool, list[str]]:
    said: list[str] = []
    ok = unitparts.run(root, said.append, **options)
    return ok, "\n".join(said).split("\n")


def named(lines: list[str], *words: str) -> bool:
    return any(all(word in line for word in words) for line in lines)


# ---- complete --------------------------------------------------------------------------


def test_every_collected_test_runs_once_and_the_total_reads_as_pytest_writes_it(suite):
    files = {f"test_{name}.py": FINE for name in "abcde"}
    files["test_p.py"] = """
        import warnings
        import pytest

        @pytest.mark.parametrize("n", range(3))
        def test_n(n):
            pass

        def test_skipped():
            pytest.skip("not here")

        @pytest.mark.evidence
        def test_of_the_cache():
            raise AssertionError("not selected")

        @pytest.mark.xfail
        def test_known():
            raise AssertionError

        @pytest.mark.xfail
        def test_no_longer():
            pass

        def test_warns():
            warnings.warn("old form")
    """
    root = suite(files)
    ok, lines = check(root, parts=3)
    assert ok, lines
    assert re.fullmatch(r"14 passed, 1 skipped, 1 deselected, 1 xfailed, 1 xpassed, 1 warning in "
                        r"\d+\.\d\ds( \(\d+:\d\d:\d\d\))?", lines[-1]), lines
    # The line of pytest itself, in one process, has the same counts.
    alone = subprocess.run([sys.executable, "-m", "pytest", "-m", "not evidence", "-q",
                            "-p", "no:cacheprovider"], cwd=root, capture_output=True, text=True)
    assert alone.stdout.strip().split("\n")[-1].split(" in ")[0] == lines[-1].split(" in ")[0]
    for number in (1, 2, 3):
        assert named(lines, f"part {number} of 3", "passed")
    # The reason of a skip and the text of a warning stay in the log.
    assert named(lines, "SKIPPED", "not here") and named(lines, "UserWarning: old form")


def test_a_collected_test_that_did_not_run_is_named(suite):
    # Planted: a hook drops a test from the parts and not from the collection.
    root = suite({"test_a.py": FINE, "test_b.py": FINE}, conftest="""
        def pytest_collection_modifyitems(config, items):
            if not config.option.collectonly:
                items[:] = [item for item in items if item.nodeid != "tests/test_b.py::test_two"]
    """)
    ok, lines = check(root, parts=2)
    assert not ok
    assert named(lines, "tests/test_b.py::test_two", "did not run")
    assert not named(lines, "tests/test_a.py::test_one", "did not run")


def test_a_test_that_ran_twice_is_named(suite, monkeypatch):
    root = suite({"test_a.py": FINE, "test_b.py": FINE})
    monkeypatch.setattr(unitparts, "split", lambda files, weights, parts: [
        ["tests/test_a.py", "tests/test_b.py"], ["tests/test_b.py"]])
    ok, lines = check(root, parts=2)
    assert not ok
    assert named(lines, "tests/test_b.py::test_one", "ran 2 times", "part 1", "part 2")
    assert not named(lines, "tests/test_a.py::test_one", "times")


def test_a_file_that_the_split_leaves_out_is_named(suite, monkeypatch):
    root = suite({"test_a.py": FINE, "test_b.py": FINE})
    monkeypatch.setattr(unitparts, "split", lambda files, weights, parts: [["tests/test_a.py"]])
    ok, lines = check(root)
    assert not ok and named(lines, "tests/test_b.py::test_one", "did not run")


def test_a_part_that_ends_without_a_report_fails_and_names_the_test_it_was_in(suite):
    # Exit code 0, and no word of the tests after it.
    root = suite({"test_a.py": FINE, "test_b.py": "import os\n\n\ndef test_ends():\n"
                                                  "    os._exit(0)\n\n\ndef test_z():\n    pass\n"})
    ok, lines = check(root, parts=2)
    assert not ok
    assert named(lines, "part", "without a report", "tests/test_b.py::test_ends")
    assert named(lines, "tests/test_b.py::test_z", "did not run")


def test_a_part_with_a_bad_exit_code_fails_although_its_tests_passed(suite):
    root = suite({"test_a.py": FINE, "test_b.py": FINE}, conftest="""
        import atexit, os

        def pytest_configure(config):
            if not config.option.collectonly and "tests/test_b.py" in config.args:
                atexit.register(os._exit, 7)
    """)
    ok, lines = check(root, parts=2)
    assert not ok
    assert named(lines, "part", "exit code 7")
    assert lines[-1].startswith("4 passed in ")


# ---- the same verdict ------------------------------------------------------------------


@pytest.mark.parametrize("body, word", [
    ("""
        def test_x():
            assert "left" == "right"
     """, "failed"),
    ("""
        import pytest

        @pytest.fixture
        def broken():
            raise ValueError("left")

        def test_x(broken):
            pass
     """, "error"),
    ("""
        import pytest

        @pytest.fixture
        def late():
            yield
            raise ValueError("left")

        def test_x(late):
            pass
     """, "error"),
], ids=["call", "setup", "teardown"])
def test_a_test_that_fails_fails_the_check_with_its_output(suite, body, word):
    root = suite({"test_a.py": FINE, "test_b.py": body})
    ok, lines = check(root, parts=2)
    assert not ok
    assert named(lines, "tests/test_b.py::test_x", word, "part")
    assert named(lines, "left")  # pytest's own account of it
    assert named([lines[-1]], f"1 {word}")


def test_an_error_while_collecting_fails_and_no_part_starts(suite):
    root = suite({"test_a.py": FINE, "test_b.py": "import no_such_module\n"})
    ok, lines = check(root)
    assert not ok
    assert named(lines, "No module named 'no_such_module'")
    assert not named(lines, "part 1")


def test_a_suite_without_a_test_fails(suite):
    ok, lines = check(suite({"test_a.py": "x = 1\n"}))
    assert not ok and named(lines, "no test")


def test_a_part_ended_by_a_signal_fails_and_is_named(suite):
    # As the kernel ends a process when memory runs out.
    root = suite({"test_a.py": FINE, "test_b.py": """
        import os, signal

        def test_dies():
            os.kill(os.getpid(), signal.SIGKILL)
    """})
    ok, lines = check(root, parts=2)
    assert not ok
    assert named(lines, "part", "signal 9", "tests/test_b.py::test_dies")
    assert named(lines, "part", "2 passed")  # the other part ended as it would have


def test_a_part_that_hangs_is_stopped_with_every_process_under_it(suite, tmp_path):
    pids = tmp_path / "pids"
    root = suite({"test_a.py": FINE, "test_b.py": f"""
        import os, subprocess, sys, time

        def test_hangs():
            child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"],
                                     start_new_session=True)
            open({str(pids)!r}, "w").write(f"{{os.getpid()}} {{child.pid}}")
            time.sleep(600)
    """})
    began = time.monotonic()
    ok, lines = check(root, parts=2, silent_s=12.0)
    assert not ok and time.monotonic() - began < 90
    assert named(lines, "part", "no test ended for 12 s", "tests/test_b.py::test_hangs")
    assert named(lines, "time.sleep(600)") or named(lines, "in test_hangs")  # where it stood
    for pid in pids.read_text().split():
        assert not Path(f"/proc/{pid}").exists() or "Z" in Path(
            f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]


def test_strict_turns_a_skip_into_a_failure_in_every_part(suite, monkeypatch):
    guard = """
        import os, pytest

        def test_needs():
            if os.environ.get("SPECFIRST_STRICT") == "1":
                pytest.fail("not installed")
            pytest.skip("not installed")
    """
    root = suite({"test_a.py": guard, "test_b.py": guard})
    monkeypatch.delenv("SPECFIRST_STRICT", raising=False)
    ok, lines = check(root, parts=2)
    assert ok and lines[-1].startswith("2 skipped in ")
    monkeypatch.setenv("SPECFIRST_STRICT", "1")
    ok, lines = check(root, parts=2)
    assert not ok and lines[-1].startswith("2 failed in ")


# ---- the split ---------------------------------------------------------------------------


def test_the_split_depends_on_the_names_and_the_weights_alone():
    files = [f"tests/unit/test_{name}.py" for name in "abcdefgh"]
    # The five files without a weight count 40 each: less than the first in all.
    weights = {files[0]: 400.0, files[5]: 30.0, files[6]: 29.0, "tests/unit/test_gone.py": 900.0}
    found = unitparts.split(files, weights, 3)
    assert found == unitparts.split(files[::-1], weights, 3)
    assert sorted(name for part in found for name in part) == files  # each once, none left out
    assert found[0] == [files[0]]  # the heaviest first, alone
    assert all(part == sorted(part) for part in found)
    # More parts than files: no empty part.
    assert unitparts.split(files[:2], {}, 5) == [[files[0]], [files[1]]]


def test_the_number_of_parts_at_a_time_changes_no_part(suite, every_processor):
    root = suite({f"test_{name}.py": FINE for name in "abcde"})
    seen = []
    for workers in (1, 3):
        ok, lines = check(root, parts=3, workers=workers)
        assert ok
        seen.append(sorted(re.sub(r" in [\d.]+ ?s", "", line) for line in lines
                           if re.match(r"part \d", line)))
        assert not (root / "build").exists() and not (root / ".pytest_cache").exists()
    assert seen[0] == seen[1]


def test_the_weights_of_the_repository_read(root):
    weights = unitparts.load_weights(root)
    assert weights and all(name.startswith("tests/") and value > 0
                           for name, value in weights.items())


# ---- its own place, its processors, memory -------------------------------------------------


def test_each_part_has_a_temporary_folder_of_its_own_not_beside_the_checkout(suite, tmp_path):
    # Beside the checkout the harness refuses a tasks folder.
    told = tmp_path / "told"
    told.mkdir()
    probe = f"""
        import os, tempfile
        from pathlib import Path

        def test_where(tmp_path, pytestconfig):
            text = f"{{tempfile.gettempdir()}}\\n{{tmp_path}}\\n{{pytestconfig.cache._cachedir}}"
            Path({str(told)!r}, Path(__file__).stem).write_text(text)
    """
    root = suite({"test_a.py": probe, "test_b.py": probe})
    ok, lines = check(root, parts=2)
    assert ok, lines
    a, b = (told.joinpath(name).read_text().split("\n") for name in ("test_a", "test_b"))
    for one, other in zip(a, b, strict=True):
        assert one != other and not one.startswith(str(root.parent))
        assert not Path(one).exists()  # deleted when the parts have passed


def test_the_folder_of_a_part_that_failed_is_kept_and_named(suite, tmp_path):
    root = suite({"test_a.py": "def test_x(tmp_path):\n    (tmp_path / 'mine').write_text('m')\n"
                               "    raise ValueError\n", "test_b.py": FINE})
    ok, lines = check(root, parts=2)
    assert not ok
    kept = next(line for line in lines if "kept" in line).split()[-1]
    assert list(Path(kept).rglob("mine"))


def test_parts_run_at_the_same_time(suite, tmp_path, monkeypatch, every_processor):
    (tmp_path / "meet").mkdir()
    (tmp_path / "meminfo").write_text(MEMINFO.format(15_000_000), encoding="ascii")
    monkeypatch.setenv("SPECFIRST_MEMINFO", str(tmp_path / "meminfo"))
    text = """
        import time
        from pathlib import Path

        def test_meets_the_other():
            here = Path({!r})
            (here / Path(__file__).stem).write_text("here")
            until = time.monotonic() + 30
            while len(list(here.iterdir())) < 2 and time.monotonic() < until:
                time.sleep(0.05)
            assert len(list(here.iterdir())) == 2
    """.format(str(tmp_path / "meet"))
    ok, lines = check(suite({"test_a.py": text, "test_b.py": text}), parts=2)
    assert ok, lines


ALONE = """
    import time
    from pathlib import Path

    def test_is_alone():
        here = Path({!r})
        assert list(here.iterdir()) == []
        (here / Path(__file__).stem).write_text("here")
        time.sleep(1)
        (here / Path(__file__).stem).unlink()
"""


def test_with_memory_short_the_parts_run_one_after_the_other_and_all_of_them(
        suite, tmp_path, monkeypatch, every_processor):
    (tmp_path / "meet").mkdir()
    (tmp_path / "meminfo").write_text(MEMINFO.format(1_200_000), encoding="ascii")
    monkeypatch.setenv("SPECFIRST_MEMINFO", str(tmp_path / "meminfo"))
    text = ALONE.format(str(tmp_path / "meet"))
    ok, lines = check(suite({f"test_{name}.py": text for name in "abc"}), parts=3)
    assert ok, lines
    assert lines[-1].startswith("3 passed in ")
    assert named(lines, "memory available", "one part at a time")


def test_no_more_parts_at_a_time_than_processors(suite, tmp_path, every_processor):
    (tmp_path / "meet").mkdir()
    os.sched_setaffinity(0, {0})
    text = ALONE.format(str(tmp_path / "meet"))
    ok, lines = check(suite({"test_a.py": text, "test_b.py": text}), parts=2)
    assert ok, lines


def test_the_parts_stay_on_the_processors_of_the_slot(suite, every_processor):
    cpus = sorted(every_processor)[-2:]
    os.sched_setaffinity(0, cpus)
    text = f"import os\n\n\ndef test_cpus():\n    assert os.sched_getaffinity(0) == {set(cpus)}\n"
    ok, lines = check(suite({"test_a.py": text, "test_b.py": text}), parts=2)
    assert ok, lines


def test_a_gate_that_is_stopped_leaves_no_part_behind(suite, tmp_path):
    """SIGTERM to the gate alone: its parts end by themselves at their next test."""
    text = f"""
        import os, time, pytest
        from pathlib import Path

        @pytest.mark.parametrize("n", range(200))
        def test_long(n):
            Path({str(tmp_path)!r}, f"pid-{{os.getpid()}}").write_text("x")
            time.sleep(0.3)
    """
    root = suite({"test_a.py": text, "test_b.py": text})
    gate = subprocess.Popen([sys.executable, "-c",
                             "import sys; from pathlib import Path; from specfirst import "
                             "unitparts; unitparts.run(Path(sys.argv[1]), print, parts=2)",
                             str(root)],
                            stdout=subprocess.DEVNULL)
    until = time.monotonic() + 30
    while len(list(tmp_path.glob("pid-*"))) < 2 and time.monotonic() < until:
        time.sleep(0.1)
    pids = [int(path.name.split("-")[1]) for path in tmp_path.glob("pid-*")]
    assert len(pids) == 2
    gate.send_signal(signal.SIGTERM)
    gate.wait(timeout=20)
    until = time.monotonic() + 20
    while any(Path(f"/proc/{pid}").exists() for pid in pids) and time.monotonic() < until:
        time.sleep(0.1)
    assert not any(Path(f"/proc/{pid}").exists() for pid in pids)


# ---- the gate ------------------------------------------------------------------------------


def test_the_check_of_a_gate_runs_the_parts(suite):
    root = suite({"test_a.py": FINE, "test_b.py": "def test_x():\n    assert False\n"})
    said: list[str] = []
    ctx = gates.Context(root, "demo", said.append)
    try:
        assert gates._unit_tests(ctx) is False
    finally:
        ctx.close()
    log = (root / "build" / "gates" / "demo" / "gate.log").read_text(encoding="utf-8")
    assert "tests/test_b.py::test_x" in log and "assert False" in log
    assert re.search(r"^part 1 of 2: ", log, re.M) and re.search(r"^part 2 of 2: ", log, re.M)
    assert re.search(r"^1 failed, 2 passed in ", log, re.M)
    assert resources.FLOORS["gate"].memory_gb >= 1.0
