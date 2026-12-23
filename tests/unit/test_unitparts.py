"""The unit suite of a gate in parts (ADR-034, fifth amendment; specfirst.unitparts).

Each test runs the check on a small checkout of its own, with a defect planted in it or in
the split: a test that is missing or runs twice, a part that fails, dies, hangs or ends
without a report must each fail the check and be named (rule R5).
"""

from __future__ import annotations

import contextlib
import os
import re
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
from collections.abc import Iterable, Iterator
from pathlib import Path

import pytest

from specfirst import gates, resources, unitparts

FINE = "def test_one():\n    pass\n\n\ndef test_two():\n    pass\n"
MEMINFO = "MemTotal: 16000000 kB\nMemAvailable: {} kB\n"
# A limit only stops a test that hangs: a test that passes never waits for it. What must not be
# waited for lasts far longer, so a test that did wait for it is seen on a slow machine too.
HANG_S = 300.0
STAYS_S = 900


@pytest.fixture(autouse=True)
def machine(tmp_path, monkeypatch) -> Iterator[Path]:
    """The temporary folder of the machine, one of this test: nothing stays in the real one."""
    folder = tmp_path / "machine"
    folder.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(folder))
    monkeypatch.setenv("TMPDIR", str(folder))
    # Else `run`, called in this process, would turn a SIGTERM meant for this pytest
    # (`resources cancel`) into one failed test (review V14).
    before = signal.signal(signal.SIGTERM, lambda number, frame: os._exit(128 + number))
    yield folder
    signal.signal(signal.SIGTERM, before)


@pytest.fixture
def suite(tmp_path):
    """Write a small checkout with the given test files; the folder."""
    def write(files: dict[str, str], conftest: str = "") -> Path:
        root = tmp_path / "home" / "checkout"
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


def gone(pid: int) -> bool:
    """Whether the process has ended (a zombie nobody waited for has)."""
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] == "Z"
    except OSError:
        return True


def soon(what, seconds: float = HANG_S) -> bool:
    until = time.monotonic() + seconds
    while not what() and time.monotonic() < until:
        time.sleep(0.1)
    return bool(what())


def end_left(pids: Iterable[str], folder: Path) -> None:
    """Kill what a failed test left: a part with its report in `folder`, or a sleep of 900 s. A
    process of anyone else that has got one of these pids is left alone."""
    for pid in pids:
        with contextlib.suppress(OSError):
            command = Path(f"/proc/{pid}/cmdline").read_bytes()
            if str(folder).encode() in command or f"time.sleep({STAYS_S})".encode() in command:
                os.kill(int(pid), signal.SIGKILL)


def plenty(tmp_path: Path, monkeypatch, kb: int = 15_000_000) -> None:
    """Plant the memory available, so that a test of two parts at once does not ask the machine."""
    (tmp_path / "meminfo").write_text(MEMINFO.format(kb), encoding="ascii")
    monkeypatch.setenv("SPECFIRST_MEMINFO", str(tmp_path / "meminfo"))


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
    # The part it is missing from is named, its output shown and its folder kept (review V4).
    assert named(lines, "part 2 of 2: FAILED")
    assert named(lines, "1 passed in ") and named(lines, "part 2 of 2", "kept")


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


def test_a_test_that_ends_without_a_result_fails(suite):
    # Planted: pytest ends the test and no hook gives it a category (review V1).
    root = suite({"test_a.py": FINE}, conftest="""
        import pytest

        @pytest.hookimpl(tryfirst=True)
        def pytest_report_teststatus(report):
            if report.nodeid.endswith("test_two"):
                return "", "", ""
    """)
    ok, lines = check(root)
    assert not ok and named(lines, "tests/test_a.py::test_two", "without a result")


@pytest.mark.parametrize("name, value", [
    ("PYTEST_ADDOPTS", "--setup-only"), ("PYTEST_ADDOPTS", "-k test_one"),
    ("PYTEST_PLUGINS", "drops_a_test")], ids=["setup-only", "k", "plugin"])
def test_options_of_the_shell_do_not_change_which_tests_run(suite, monkeypatch, name, value):
    root = suite({"test_a.py": FINE, "test_b.py": "def test_x():\n    assert False\n"})
    (root / "drops_a_test.py").write_text(
        "def pytest_collection_modifyitems(items):\n"
        "    items[:] = [item for item in items if 'test_x' not in item.name]\n")
    monkeypatch.setenv("PYTHONPATH", str(root), prepend=os.pathsep)
    monkeypatch.setenv(name, value)
    ok, lines = check(root, parts=2)
    assert not ok and named(lines, "tests/test_b.py::test_x", "failed")
    assert lines[-1].startswith("1 failed, 2 passed in ")


def test_a_file_skipped_as_a_whole_is_counted_with_its_reason(suite):
    root = suite({"test_a.py": FINE,
                  "test_b.py": "import pytest\n\npytest.importorskip('no_such_module')\n\n\n"
                               "def test_x():\n    pass\n"})
    ok, lines = check(root, parts=2)
    assert ok and lines[-1].startswith("2 passed, 1 skipped in ")
    assert named(lines, "SKIPPED", "tests/test_b.py", "no_such_module")


def test_a_test_that_ran_and_was_not_collected_is_named(suite):
    root = suite({"test_a.py": FINE}, conftest="""
        def pytest_collection_modifyitems(config, items):
            if config.option.collectonly:
                del items[1:]
    """)
    ok, lines = check(root)
    assert not ok and named(lines, "tests/test_a.py::test_two", "was not collected")


def test_a_test_collected_twice_is_named(suite):
    root = suite({"test_a.py": FINE}, conftest="""
        def pytest_collection_modifyitems(config, items):
            if config.option.collectonly:
                items.append(items[0])
    """)
    ok, lines = check(root)
    assert not ok and named(lines, "tests/test_a.py::test_one", "collected 2 times")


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


class Clock:
    """The time and the sleep of `unitparts` in one test. The clock stands until `event`; then
    `jump` seconds have passed, and from there on it goes with the sleeps of the code. So the
    limit of a silent part passes when the test wants it, not while a busy machine still starts
    the part (some seconds here, over 12 s when it is ten times slower). An event that never
    comes stops the clock for HANG_S, not for good."""

    def __init__(self, event, jump: float) -> None:
        self.event, self.jump, self.passed = event, jump, 0.0
        self.last = time.monotonic() + HANG_S

    def monotonic(self) -> float:
        if not self.passed and (self.event() or time.monotonic() > self.last):
            self.passed = self.jump
        return self.passed

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)
        if self.passed:
            self.passed += seconds


def test_a_part_that_hangs_is_stopped_with_every_process_under_it(suite, tmp_path, machine,
                                                                  monkeypatch):
    pids = tmp_path / "pids"
    root = suite({"test_a.py": FINE, "test_b.py": f"""
        import os, subprocess, sys, time

        def test_hangs():
            sleep = [sys.executable, "-c", "import time; time.sleep({STAYS_S})"]
            child = subprocess.Popen(sleep, start_new_session=True)
            # And one whose parent has ended: it is under this process no more (review V9).
            starts = ("import subprocess as s; n = s.DEVNULL; "
                      f"print(s.Popen({{sleep!r}}, stdout=n, stderr=n).pid)")
            orphan = subprocess.run([sys.executable, "-c", starts], capture_output=True,
                                    text=True).stdout.strip()
            # And one that knows nothing of this part's folder.
            bare = subprocess.Popen(sleep, env={{}}, start_new_session=True)
            open({str(pids)!r}, "w").write(
                f"{{os.getpid()}} {{child.pid}} {{orphan}} {{bare.pid}}")
            time.sleep({STAYS_S})
    """})

    def hangs() -> bool:
        """All four run, and Python has printed where the test stands (6 s after it began)."""
        return pids.exists() and len(pids.read_text().split()) == 4 and any(
            "in test_hangs" in output.read_text(encoding="utf-8", errors="replace")
            for output in machine.glob("specfirst-parts-*/*/output.txt"))

    clock = Clock(hangs, 11.0)
    monkeypatch.setattr(unitparts, "time", clock)
    began = time.monotonic()
    try:
        ok, lines = check(root, parts=2, silent_s=12.0)
        # By the clock of the check: not before 12 s, and not much later.
        assert not ok and 12 <= clock.passed < 60
        assert time.monotonic() - began < STAYS_S  # it waited for none of the four
        assert named(lines, "part", "no test ended for 12 s", "tests/test_b.py::test_hangs")
        assert named(lines, "in test_hangs")  # where it stood
        assert len(pids.read_text().split()) == 4
        for pid in pids.read_text().split():
            assert soon(lambda pid=int(pid): gone(pid)), pid
    finally:
        end_left(pids.read_text().split() if pids.exists() else [], tmp_path)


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


def test_the_numbers_are_those_of_the_amendment(tmp_path, monkeypatch):
    # ADR-034, fifth amendment, decisions 2 to 5: a change of one is a change of the decision.
    assert (unitparts.PARTS, unitparts.DEFAULT_WEIGHT, unitparts.AT_ONCE) == (24, 40.0, 4)
    assert unitparts.SILENT_S == 3600.0
    for running, least_gb in ((1, 2.5), (2, 3.25), (3, 4.0)):
        for more, fits in ((0.01, True), (-0.01, False)):
            plenty(tmp_path, monkeypatch, int((least_gb + more) * 1000**3 / 1024))
            assert unitparts._another_fits(running)[0] is fits, (running, more)


@pytest.mark.parametrize("text", ['{"tests/test_a.py": 0}', '{"tests/test_a.py": "9"}', "[9]",
                                  '{"tests/test_a.py": '], ids=["zero", "text", "list", "cut"])
def test_a_weights_file_that_cannot_be_read_is_named(suite, text):
    root = suite({"test_a.py": FINE})
    (root / "tests" / "unit-weights.json").write_text(text, encoding="ascii")
    with pytest.raises(ValueError, match="tests/unit-weights.json"):
        check(root)


def test_by_hand_the_exit_code_is_the_verdict_and_weights_come_from_a_run_that_passed(
        suite, monkeypatch, capsys):
    root = suite({"test_a.py": FINE, "test_b.py": "def test_x():\n    assert False\n"})
    monkeypatch.setenv("SPECFIRST_ROOT", str(root))
    assert unitparts.main(["--write-weights"]) == 1
    assert not (root / "tests" / "unit-weights.json").exists()
    (root / "tests" / "test_b.py").write_text(FINE)
    assert unitparts.main(["--write-weights"]) == 0
    assert sorted(unitparts.load_weights(root)) == ["tests/test_a.py", "tests/test_b.py"]
    assert "4 passed in " in capsys.readouterr().out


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
    plenty(tmp_path, monkeypatch)
    text = """
        import time
        from pathlib import Path

        def test_meets_the_other():
            here = Path({!r})
            (here / Path(__file__).stem).write_text("here")
            until = time.monotonic() + {}
            while len(list(here.iterdir())) < 2 and time.monotonic() < until:
                time.sleep(0.05)
            assert len(list(here.iterdir())) == 2
    """.format(str(tmp_path / "meet"), HANG_S)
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
    plenty(tmp_path, monkeypatch, 1_200_000)
    text = ALONE.format(str(tmp_path / "meet"))
    ok, lines = check(suite({f"test_{name}.py": text for name in "abc"}), parts=3)
    assert ok, lines
    assert lines[-1].startswith("3 passed in ")
    assert named(lines, "memory available", "one part at a time")


def test_no_more_parts_at_a_time_than_processors(suite, tmp_path, monkeypatch, every_processor):
    (tmp_path / "meet").mkdir()
    plenty(tmp_path, monkeypatch)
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


GATE = ("import sys; from pathlib import Path; from specfirst import unitparts; "
        "unitparts.run(Path(sys.argv[1]), print, parts=2)")


@pytest.mark.parametrize("sent, times", [
    (signal.SIGTERM, 1), (signal.SIGTERM, 40), (signal.SIGKILL, 1)],
    ids=["SIGTERM", "SIGTERM again and again", "SIGKILL"])
def test_a_gate_that_is_stopped_leaves_no_part_behind(suite, tmp_path, machine, monkeypatch,
                                                      every_processor, sent, times):
    """A signal to the gate alone. SIGTERM: it stops its parts, also one that hangs, and deletes
    their folder. SIGKILL: each part ends by itself at its next test, not after its 900, which
    take 900 s."""
    plenty(tmp_path, monkeypatch)
    pause = STAYS_S if sent == signal.SIGTERM else 1
    text = f"""
        import os, time, pytest
        from pathlib import Path

        @pytest.mark.parametrize("n", range({STAYS_S}))
        def test_long(n):
            Path({str(tmp_path)!r}, f"pid-{{os.getpid()}}").write_text("x")
            time.sleep({pause})
    """
    root = suite({"test_a.py": text, "test_b.py": text})
    gate = subprocess.Popen([sys.executable, "-c", GATE, str(root)], stdout=subprocess.DEVNULL)
    try:
        assert soon(lambda: len(list(tmp_path.glob("pid-*"))) == 2)
        pids = [int(path.name.split("-")[1]) for path in tmp_path.glob("pid-*")]
        for _ in range(times):
            gate.send_signal(sent)
            time.sleep(0.005)
        gate.wait(timeout=HANG_S)
        assert soon(lambda: all(gone(pid) for pid in pids))
        if sent == signal.SIGTERM:
            assert not list(machine.iterdir())
            # One that comes after the clean-up ends Python as it always does.
            assert gate.returncode in (128 + signal.SIGTERM, *[-signal.SIGTERM] * (times > 1))
    finally:
        gate.kill()
        gate.wait()
        end_left((path.name.split("-")[1] for path in tmp_path.glob("pid-*")), tmp_path)


def test_after_the_check_sigterm_does_again_what_it_did(suite):
    text = ("import signal, sys; from pathlib import Path; from specfirst import unitparts; "
            "unitparts.run(Path(sys.argv[1]), lambda line: None); "
            "print(signal.getsignal(signal.SIGTERM) is signal.SIG_DFL)")
    done = subprocess.run([sys.executable, "-c", text, str(suite({"test_a.py": FINE}))],
                          capture_output=True, text=True)
    assert done.stdout == "True\n", done.stderr


def test_a_part_whose_gate_ended_before_it_began_runs_no_test(suite, tmp_path):
    root = suite({"test_a.py": f"def test_x():\n    open({str(tmp_path / 'ran')!r}, 'w')\n"})
    ended = subprocess.Popen([sys.executable, "-c", ""])
    ended.wait()
    done = subprocess.run([sys.executable, "-m", "pytest", "-p", "specfirst.unitreport",
                           f"--unit-report={tmp_path / 'report'}", f"--unit-runner={ended.pid}"],
                          cwd=root, capture_output=True, text=True)
    assert done.returncode != 0 and not (tmp_path / "ran").exists()


def test_a_check_stopped_after_a_part_failed_has_named_its_folder(suite, tmp_path, machine):
    # The first part fails, the second is still running when the check ends (review V15).
    root = suite({"test_a.py": "def test_x():\n    assert False\n", "test_b.py": FINE})
    said: list[str] = []

    def out(line: str) -> None:
        said.append(line)
        if "kept" in line:
            raise OSError("no space left on the disk")

    with pytest.raises(OSError):
        unitparts.run(root, out, parts=2)
    assert named(said, "part 1 of 2", "kept") and Path(said[-1].split()[-1]).is_dir()


def test_when_the_check_itself_breaks_its_parts_are_stopped_and_their_folder_deleted(
        suite, tmp_path, machine, monkeypatch, every_processor):
    plenty(tmp_path, monkeypatch)
    root = suite({"test_a.py": f"""
        import os, time
        from pathlib import Path

        def test_long():
            Path({str(tmp_path / "pid")!r}).write_text(str(os.getpid()))
            time.sleep(600)
    """, "test_b.py": f"""
        import time
        from pathlib import Path

        def test_waits_for_the_other():
            while not Path({str(tmp_path / "pid")!r}).exists():
                time.sleep(0.1)
    """})

    def out(line: str) -> None:
        if line.startswith("part "):
            raise OSError("no space left on the disk")

    with pytest.raises(OSError):
        unitparts.run(root, out, parts=2)
    assert gone(int((tmp_path / "pid").read_text())) and not list(machine.iterdir())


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
    assert "python -m specfirst.unitparts" in log  # what a person types to run the same check
    assert re.search(r"^part 1 of 2: ", log, re.M) and re.search(r"^part 2 of 2: ", log, re.M)
    assert re.search(r"^1 failed, 2 passed in ", log, re.M)
    assert resources.FLOORS["gate"].memory_gb >= 1.0
