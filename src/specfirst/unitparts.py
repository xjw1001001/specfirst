"""The unit suite in parts that run at the same time (ADR-034, fifth amendment).

    python -m specfirst.unitparts [--write-weights]

The check "unit tests" of a gate. It collects the suite as `python -m pytest -m
"not evidence"` does, splits the collected test files into PARTS parts, runs
each part in a pytest process of its own, up to AT_ONCE at a time, and holds
what ran to what was collected: every test, by its node ID, exactly once.

The split depends on the names of the files and on tests/unit-weights.json
alone. How many parts run at once depends on the processors this process may
use and on the memory available, and changes no part. By hand, run it under
`python -m specfirst.resources hold JOB -- ...`; `--write-weights` writes the
seconds each file took into tests/unit-weights.json when the suite passes.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Sequence
from pathlib import Path

from specfirst import resources
from specfirst.paths import repo_root

PARTS = 24
AT_ONCE = 4
WEIGHTS = Path("tests") / "unit-weights.json"
# Seconds of a file that WEIGHTS does not name: the mean of the suite when it was measured.
DEFAULT_WEIGHT = 40.0
# A part more starts while this much memory is available for each part then running, and
# this much beside them. The largest file held 0.52 GB, and one process that ran the
# whole suite 0.67 GB (docs/reports/ops-3.md).
PART_GB = 0.75
SPARE_GB = 1.0
# A part in which no test ends for this long is stopped. The longest test took 582 s with
# seven busy processors; with sixteen it may take two or three times as long.
SILENT_S = 3600.0
POLL_S = 0.2
NAMED = 50  # how many tests are named for one kind of problem
# What a shell may hold that changes which tests pytest runs: no part sees it.
SHELL_OPTIONS = ("PYTEST_ADDOPTS", "PYTEST_PLUGINS")

# The order of pytest's last line; a category it does not hold follows by name.
ORDER = ("failed", "passed", "skipped", "deselected", "xfailed", "xpassed", "warnings", "error")
FAILS = ("failed", "error", "subtests failed")
PLURAL = {"error": "errors", "warnings": "warnings"}
SINGULAR = {"warnings": "warning"}


# -- the split -----------------------------------------------------------------------


def load_weights(root: Path) -> dict[str, float]:
    """Seconds by test file, from WEIGHTS; empty when the checkout has no such file."""
    path = root / WEIGHTS
    if not path.is_file():
        return {}
    try:
        found = json.loads(path.read_text(encoding="ascii"))
    except ValueError as error:
        raise ValueError(f"{WEIGHTS.as_posix()}: {error}") from None
    if not isinstance(found, dict) or not all(
            type(value) in (int, float) and value > 0 for value in found.values()):
        raise ValueError(f"{WEIGHTS.as_posix()}: not an object of seconds above 0 by test file")
    return found


def split(files: Iterable[str], weights: dict[str, float], parts: int) -> list[list[str]]:
    """The files in at most `parts` parts of about the same weight, the heaviest part first.

    The heaviest file goes first, each to the part that is lightest so far; names decide
    between equals. Each file is in one part, whole: its tests share fixtures.
    """
    loads = [(0.0, number) for number in range(parts)]
    found: list[list[str]] = [[] for _ in loads]
    for name in sorted(set(files), key=lambda name: (-weights.get(name, DEFAULT_WEIGHT), name)):
        load, number = min(loads)
        loads[number] = (load + weights.get(name, DEFAULT_WEIGHT), number)
        found[number].append(name)
    heaviest = sorted(loads, key=lambda each: (-each[0], each[1]))
    return [sorted(found[number]) for _, number in heaviest if found[number]]


# -- one pytest process ----------------------------------------------------------------


def _started_in(folder: Path) -> list[int]:
    """The processes whose temporary folder is this one or lies in it, whoever their parent is."""
    mark = f"TMPDIR={folder}".encode()
    found = []
    for name in os.listdir("/proc") if Path("/proc").is_dir() else ():
        if name.isdigit():
            with contextlib.suppress(OSError):
                given = Path("/proc", name, "environ").read_bytes().split(b"\0")
                if any(each == mark or each.startswith(mark + b"/") for each in given):
                    found.append(int(name))
    return found


def _kill(pids: Iterable[int]) -> None:
    for pid in pids:
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)


class Part:
    """One pytest process, with a folder of its own for all it writes."""

    def __init__(self, root: Path, folder: Path, name: str, arguments: Sequence[str],
                 silent_s: float):
        self.name, self.folder, self.silent_s = name, folder, silent_s
        self.report = folder / "report.jsonl"
        self.output = folder / "output.txt"
        self.temporary = folder / "t"
        self.temporary.mkdir(parents=True)
        self.report.touch()
        self.stopped = False
        self.began = self.heard = time.monotonic()
        self.seconds = 0.0
        self._size = 0
        # Python prints where each thread stands shortly before the part is stopped.
        stands = max(silent_s - 60, silent_s / 2)
        environ = {name: value for name, value in os.environ.items() if name not in SHELL_OPTIONS}
        with open(self.output, "wb") as output:
            self.process = subprocess.Popen(
                [sys.executable, "-m", "pytest", "-m", "not evidence", "-q",
                 "-p", "specfirst.unitreport", f"--unit-report={self.report}",
                 f"--unit-runner={os.getpid()}",
                 f"--basetemp={self.temporary / 'pytest'}", "-o", f"cache_dir={folder / 'cache'}",
                 "-o", f"faulthandler_timeout={stands}", *arguments],
                cwd=root, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                env=dict(environ, PYTHONUNBUFFERED="1", TMPDIR=str(self.temporary)))

    def ended(self) -> bool:
        """Whether the process has ended; one that was silent too long is stopped first."""
        now = time.monotonic()
        size = self.report.stat().st_size
        if size != self._size:
            self._size, self.heard = size, now
        if self.process.poll() is None:
            if now - self.heard <= self.silent_s:
                return False
            self.stopped = True
        self.stop()
        self.seconds = now - self.began
        return True

    def stop(self) -> None:
        """End the process if it still runs, first of all, and every process it left."""
        if self.process.poll() is None:
            _kill(resources._tree(self.process.pid))
            self.process.wait()
        for _ in range(10):  # one of them may start another while it is looked for
            left = _started_in(self.temporary)
            if not left:
                break
            _kill(left)
            time.sleep(0.05)

    def read(self) -> Read:
        return Read(self)

    def text(self) -> str:
        return self.output.read_text(encoding="utf-8", errors="replace")


class Read:
    """The report of a part that has ended, and what is wrong with it."""

    def __init__(self, part: Part):
        self.collected: list[str] = []
        self.deselected = 0
        self.skipped: list[str] = []  # files and classes skipped whole, while collecting
        self.ran: list[str] = []
        self.seconds: Counter[str] = Counter()  # by test file
        self.counts: Counter[str] = Counter()
        self.problems: list[str] = []
        last, status = None, None  # the test it was in; the exit status it wrote
        for line in part.report.read_text(encoding="utf-8").split("\n")[:-1]:
            entry = json.loads(line)
            if "collected" in entry:
                self.collected, self.deselected = entry["collected"], entry["deselected"]
                self.skipped = entry["skipped"]
            elif "start" in entry:
                last = entry["start"]
            elif "end" in entry:
                name, last = entry["end"], None
                self.ran.append(name)
                self.seconds[name.split("::")[0]] += entry["s"]
                self.counts.update(entry["as"])
                self.problems += [f"{name}: {category} ({part.name})" for category in entry["as"]
                                  if category in FAILS]
                if not entry["as"]:
                    self.problems.append(f"{name}: ended without a result ({part.name})")
            elif "exit" in entry:
                status = entry["exit"]
                self.counts["warnings"] += entry["warnings"]
        code = part.process.returncode
        where = f" in {last}" if last else ""
        if part.stopped:
            self.problems.append(f"{part.name}: no test ended for {part.silent_s:.0f} s{where}; "
                                 "the part was stopped with every process under it")
        elif code < 0:
            self.problems.append(f"{part.name}: ended by signal {-code}{where} (the kernel sends "
                                 "signal 9 when memory runs out)")
        elif status is None:
            self.problems.append(f"{part.name}: ended without a report{where}, exit code {code}")
        elif code != 0:
            self.problems.append(f"{part.name}: exit code {code}")


# -- the check -------------------------------------------------------------------------


def _processors() -> int:
    if hasattr(os, "sched_getaffinity"):
        return len(os.sched_getaffinity(0))
    return os.cpu_count() or 1


def _another_fits(running: int) -> tuple[bool, str]:
    """Whether memory has room for a part more beside those running; and a line that says so."""
    available = resources.available_memory()
    needed = PART_GB * (running + 1) + SPARE_GB
    if running == 0 or available is None or available >= needed * resources.GB:
        return True, ""
    held = "one part" if running == 1 else f"{running} parts"
    return False, (f"memory available: {available / resources.GB:.1f} GB, a part more needs "
                   f"{needed:.2f} GB: {held} at a time for now")


def _counted(counts: Counter[str]) -> str:
    """The counts as pytest's last line gives them."""
    names = [name for name in ORDER if counts[name]]
    names += sorted(name for name in counts if counts[name] and name not in ORDER)
    return ", ".join(
        f"{counts[name]} {(SINGULAR if counts[name] == 1 else PLURAL).get(name, name)}"
        for name in names) or "no tests ran"


def _took(seconds: float) -> str:
    """Seconds as pytest's last line gives them."""
    if seconds < 60:
        return f"{seconds:.2f}s"
    return f"{seconds:.2f}s ({datetime.timedelta(seconds=int(seconds))})"


def _sections(text: str) -> list[str]:
    """What pytest wrote between its dots and its last line: warnings, reasons of skips."""
    lines = text.rstrip("\n").split("\n")
    first = next((at for at, line in enumerate(lines) if line.startswith("=====")), len(lines))
    return lines[first:-1]


def _differences(collected: list[str], ran: dict[str, list[str]]) -> list[str]:
    """How the tests that ran are not the tests collected, each exactly once."""
    twice = [f"{name}: ran {len(parts)} times ({', '.join(parts)})"
             for name, parts in sorted(ran.items()) if len(parts) > 1]
    missing = [f"{name}: did not run" for name in sorted(set(collected) - set(ran))]
    unknown = [f"{name}: ran and was not collected" for name in sorted(set(ran) - set(collected))]
    same = [f"{name}: collected {count} times"
            for name, count in sorted(Counter(collected).items()) if count > 1]
    found = []
    for kind in (missing, twice, unknown, same):
        found += kind[:NAMED]
        if len(kind) > NAMED:
            found.append(f"... and {len(kind) - NAMED} more: {kind[-1].split(': ', 1)[1]}")
    return found


@contextlib.contextmanager
def _sigterm_ends_the_check() -> Iterator[None]:
    """SIGTERM ends this process through its `finally`: the parts stop, their folder goes."""
    if (threading.current_thread() is not threading.main_thread()
            or signal.getsignal(signal.SIGTERM) is not signal.SIG_DFL):
        yield
        return

    def end(number: int, frame: object) -> None:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)  # a second one does not cut this short
        raise SystemExit(128 + number)

    signal.signal(signal.SIGTERM, end)
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, signal.SIG_DFL)


@_sigterm_ends_the_check()
def run(root: Path, out: Callable[[str], None], parts: int = PARTS, workers: int = AT_ONCE,
        silent_s: float = SILENT_S, seconds: dict[str, float] | None = None) -> bool:
    """Run the unit suite of the checkout in parts; whether every test ran once and passed.

    `seconds`, when given, receives the seconds each test file took.
    """
    weights = load_weights(root)
    # Under the temporary folder of the machine: the harness refuses a tasks folder beside
    # the checkout, so a part's folder may not lie there.
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-parts-"))
    kept = False
    running: list[Part] = []
    try:
        began = time.monotonic()
        whole = Part(root, scratch / "collect", "the collection", ["--collect-only"], silent_s)
        running.append(whole)
        while not whole.ended():
            time.sleep(POLL_S)
        running.clear()
        suite = whole.read()
        if suite.problems or not suite.collected:
            for line in whole.text().rstrip("\n").split("\n"):
                out(line)
            for line in suite.problems or ["no test was collected"]:
                out(line)
            return False
        of_file: dict[str, list[str]] = {}
        for name in suite.collected:
            of_file.setdefault(name.split("::")[0], []).append(name)
        files = split(of_file, weights, parts)
        most = max(1, min(workers, _processors()))
        out(f"{len(suite.collected)} tests collected; {len(files)} parts, at most {most} at a time")

        for line in whole.text().split("\n"):
            if line.startswith("SKIPPED"):  # a file or a class skipped whole: it is in no part
                out(line)
        ran: dict[str, list[str]] = {}
        counts = Counter(deselected=suite.deselected, skipped=len(suite.skipped))
        problems: list[str] = []
        waiting = list(enumerate(files, 1))
        expected = {f"part {number} of {len(files)}":
                    Counter(name for file in names for name in of_file.get(file, ()))
                    for number, names in waiting}
        said: set[int] = set()
        while waiting or running:
            while waiting and len(running) < most:
                fits, short = _another_fits(len(running))
                if not fits:
                    if len(running) not in said:
                        out(short)
                        said.add(len(running))
                    break
                number, names = waiting.pop(0)
                running.append(Part(root, scratch / f"{number:02d}",
                                    f"part {number} of {len(files)}", names, silent_s))
            for part in [part for part in running if part.ended()]:
                running.remove(part)
                found = part.read()
                bad = bool(found.problems) or Counter(found.ran) != expected[part.name]
                for line in part.text().rstrip("\n").split("\n") if bad else _sections(part.text()):
                    out(line)
                out(f"{part.name}: {'FAILED, ' if bad else ''}{_counted(found.counts)} "
                    f"in {part.seconds:.1f} s")
                problems += found.problems
                counts += found.counts
                for name in found.ran:
                    ran.setdefault(name, []).append(part.name)
                if seconds is not None:
                    seconds.update(found.seconds)
                if bad:
                    kept = True
                else:
                    shutil.rmtree(part.folder, ignore_errors=True)
            time.sleep(POLL_S)
        problems += _differences(suite.collected, ran)
        for line in problems:
            out(line)
        if kept:
            out(f"the folders of the parts that failed are kept: {scratch}")
        out(f"{_counted(counts)} in {_took(time.monotonic() - began)}")
        return not problems and not kept
    finally:
        for part in running:
            part.stop()
        if not kept:
            shutil.rmtree(scratch, ignore_errors=True)


def write_weights(root: Path, seconds: dict[str, float]) -> None:
    """The seconds of each file, at least 0.1, by name."""
    found = {name: max(round(took, 1), 0.1) for name, took in sorted(seconds.items())}
    (root / WEIGHTS).write_bytes((json.dumps(found, indent=1) + "\n").encode("ascii"))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m specfirst.unitparts",
                                     description="The unit suite in parts, as a gate runs it.")
    parser.add_argument("--write-weights", action="store_true",
                        help=f"write the seconds of each file to {WEIGHTS.as_posix()} "
                             "when the suite passes")
    options = parser.parse_args(argv)
    root = repo_root()
    seconds: dict[str, float] = {}
    passed = run(root, lambda line: print(line, flush=True), seconds=seconds)
    if passed and options.write_weights:
        write_weights(root, seconds)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
