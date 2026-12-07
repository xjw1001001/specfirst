"""docs/lessons.md: the numbers of the lessons (issue #58, docs/decisions/ADR-035.md).

The file is one table numbered by row, and the tracks add rows in parallel.
Two checks keep the numbers usable as names (`lesson 62` in a comment, a
report or another lesson):

    problems(text)          the numbers are 1, 2, 3, ... with none twice and
                            none left out, every row has its cells, and a
                            split is one of SPLITS. The unit tests run it on
                            the file of the checkout.
    against(text, base, main)
                            a number this branch added is not on main already
                            under another row. `python -m specfirst.lessons
                            --against origin/main` runs it on the merge base.

A row has four cells, or five: the fifth, "Split", says in which split the
kit lay that the lesson was found on (PLAN.md section 6.7), or `real` for a
study of real data. A row without the cell renders with an empty one.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from specfirst.paths import git_env, repo_root

FILE = "docs/lessons.md"
HEADER = ("#", "Found in", "What went wrong, or would have", "The check that catches it",
          "Split")
SPLITS = ("train", "dev", "test", "sealed", "real")
_CELL = re.compile(r"(?<!\\)\|")
_RULE = re.compile(r"^:?-{3,}:?$")
_ROW_START = re.compile(r"^\s*\|\s*\d")  # a row of a lesson


@dataclass(frozen=True)
class Lesson:
    number: int
    found_in: str
    split: str  # "" when the row has no fifth cell or an empty one
    line: int  # of the file, counted from 1
    text: str  # the row as written


def _cells(line: str) -> list[str] | None:
    """The cells of a table row, or None when the line is no row."""
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|") or len(line) < 2:
        return None
    return [cell.strip() for cell in _CELL.split(line[1:-1])]


def parse(text: str) -> tuple[list[Lesson], list[str]]:
    """The rows of the table, and why the table cannot be read as one."""
    lessons: list[Lesson] = []
    problems: list[str] = []
    header = False
    for number, line in enumerate(text.splitlines(), start=1):
        cells = _cells(line)
        if cells is None:
            if _ROW_START.match(line):
                problems.append(f"line {number}: a row begins and ends with |; this one "
                                "does not end with it")
            continue
        if not header:
            # The header without "Split" is the form before ADR-035: other refs still have it.
            if tuple(cells) not in (HEADER, HEADER[:-1]):
                problems.append(f"line {number}: the header must be | {' | '.join(HEADER)} |")
            header = True
            continue
        if all(_RULE.match(cell) for cell in cells):
            continue
        if len(cells) not in (len(HEADER) - 1, len(HEADER)):
            problems.append(f"line {number}: a row has {len(HEADER) - 1} cells, or "
                            f"{len(HEADER)} with a split; this one has {len(cells)} "
                            "(write a | inside a cell as \\|)")
            continue
        if not cells[0].isdigit():
            problems.append(f"line {number}: the first cell must be the lesson's number, "
                            f"not '{cells[0]}'")
            continue
        split = cells[4] if len(cells) == len(HEADER) else ""
        lessons.append(Lesson(int(cells[0]), cells[1], split, number, line.strip()))
    if not header:
        problems.append("no table found")
    return lessons, problems


def problems(text: str) -> list[str]:
    """Why the numbers of the lessons cannot serve as names."""
    lessons, found = parse(text)
    seen: dict[int, int] = {}
    for lesson in lessons:
        if lesson.number in seen:
            found.append(f"line {lesson.line}: lesson {lesson.number} is on line "
                         f"{seen[lesson.number]} already; renumber the later one")
        seen.setdefault(lesson.number, lesson.line)
        if not lesson.found_in:
            found.append(f"line {lesson.line}: lesson {lesson.number} does not say where "
                         "it was found")
        if lesson.split and lesson.split not in SPLITS:
            found.append(f"line {lesson.line}: lesson {lesson.number} has the split "
                         f"'{lesson.split}'; it is one of {', '.join(SPLITS)}, or empty")
    expected = 1
    for lesson in lessons:
        if lesson.number in seen and seen[lesson.number] != lesson.line:
            continue  # the second of a pair: reported above
        if lesson.number != expected:
            found.append(f"line {lesson.line}: lesson {lesson.number} follows lesson "
                         f"{expected - 1}; the next number is {expected}")
        expected = lesson.number + 1
    return found


def against(text: str, base: str, main: str, name: str = "main") -> list[str]:
    """Why the lessons this branch added cannot be merged into `main` as numbered.

    `base` is the file at the merge base of the branch and main, `main` the
    file on main now. A lesson is new when the merge base has no row of its
    number. A new number that main holds too is a second lesson of that
    number once the two are merged. A branch that merged main and renumbered
    its own lessons has main as its merge base, and nothing is reported.
    """
    here, _ = parse(text)
    old = {lesson.number: lesson for lesson in parse(base)[0]}
    there = {lesson.number: lesson for lesson in parse(main)[0]}
    last = max(there, default=0)
    # A row the merge base has keeps its number: a branch renumbers the rows it added.
    found = [f"lesson {lesson.number} was found in {old[lesson.number].found_in} at the "
             f"merge base; here that number is a row found in {lesson.found_in}: keep the "
             "numbers of the rows the branch did not add"
             for lesson in here
             if lesson.number in old and old[lesson.number].found_in != lesson.found_in]
    # The same row on both sides (a cherry-pick, a squashed merge) is one lesson.
    new = [lesson for lesson in here if lesson.number not in old
           and not (lesson.number in there and there[lesson.number].text == lesson.text)]
    if not any(lesson.number in there for lesson in new):
        return found
    for position, lesson in enumerate(new, start=1):
        target = last + position
        if lesson.number in there:
            found.append(f"lesson {lesson.number} is on {name} already (found in "
                         f"{there[lesson.number].found_in}); renumber to {target}")
        elif lesson.number != target:
            found.append(f"lesson {lesson.number} then follows as {target}")
    return found


# ---- the command --------------------------------------------------------------------------


def _git(root: Path, *args: str) -> str | None:
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                          env={**os.environ, **git_env(root)})
    return done.stdout if done.returncode == 0 else None


def run(root: Path, ref: str | None = None, warn_only: bool = False,
        out: Callable[[str], None] = print, head: str | None = None) -> int:
    """Check the file of the checkout; with `ref`, also against the lessons of that ref.

    With `head` the file is read from that commit, not from the checkout: the
    checkout of a pull request is its merge with the base branch, where the
    numbers the branch added can no longer be told from those of the base.
    """
    if head:
        text = _git(root, "show", f"{head}:{FILE}")
        if text is None:
            out(f"lessons: {head} cannot be read (a shallow clone? fetch its history)")
            return 2
    else:
        text = (root / FILE).read_text(encoding="ascii")
    found = problems(text)
    lessons, _ = parse(text)
    if ref:
        base_commit = (_git(root, "merge-base", head or "HEAD", ref) or "").strip()
        main = _git(root, "show", f"{ref}:{FILE}")
        base = _git(root, "show", f"{base_commit}:{FILE}") if base_commit else None
        if main is None or base is None:
            out(f"lessons: {ref} or its merge base with {head or 'HEAD'} cannot be read "
                "(a shallow clone? fetch the branch with its history)")
            return 2
        clashes = against(text, base, main, ref)
        if clashes and warn_only:
            for line in clashes:
                out(f"::warning file={FILE}::{line}")
            clashes = []
        found += clashes
    for line in found:
        out(f"lessons: {line}")
    if not found:
        last = max((lesson.number for lesson in lessons), default=0)
        compared = f", and none of the new ones is on {ref}" if ref else ""
        out(f"lessons: {len(lessons)} rows, numbered 1 to {last}{compared}")
    return 1 if found else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m specfirst.lessons",
                                     description=__doc__.split("\n", 1)[0])
    parser.add_argument("--against", metavar="REF",
                        help="also compare the lessons this branch added with those of REF")
    parser.add_argument("--warn-only", action="store_true",
                        help="print a clash with REF as a warning and do not fail on it")
    parser.add_argument("--head", metavar="REF",
                        help="read the lessons from REF, not from the checkout (the head "
                             "of a pull request, whose checkout is a merge)")
    args = parser.parse_args(argv)
    return run(repo_root(), args.against, args.warn_only, head=args.head)


if __name__ == "__main__":
    sys.exit(main())
