"""A trace of the files that the steps before a run open (issue #44, item 3;
docs/decisions/ADR-031.md, decision 11).

The reader's side of the isolation is the deny rules, the probe and the
canary scan (ADR-010, decisions 4 and 5). This is the builder's side: the
steps of a run before the reader starts (the task builder, the copy of the
oracle, the tools; `specfirst.harness.runs.run`) are recorded through a
Python audit hook (PEP 578: `sys.addaudithook`), and `examine` holds what
they opened and listed against what a task may be built from:

    twin/ of the kit             never opened, never listed
    gold/ of the kit             opened only for the files the stage and the
                                 input set list (`task.considered`), and the
                                 oracle file, which the run copies for `bin/ask`;
                                 never listed
    another kit beside the kit   nothing: the folder that holds the kit holds
                                 the other kits, a sealed one among them (a
                                 folder there with a kit.yaml)
    a sealed folder              nothing: the folder of the seed, and any other
                                 folder the run names

The events are `open` (every `open`, `os.open`, and what `shutil` and
`pathlib` do with them) and the listing of a folder (`os.listdir`,
`os.scandir`, which `glob` and `rglob` use). A hook cannot be removed
(PEP 578), so one hook is added once per process and records only inside
`recording`. Code that reads a file without `open` (a C library with its
own file calls, such as Arrow's) is not seen: the steps before a run have
none, they copy files and read YAML and JSON.

The result is in every run record (`inputs.trace`), so that a record of an
exam on a sealed kit can show it beside the score.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

OPEN = "open"
LISTS = ("os.listdir", "os.scandir")
ORACLE = "gold/oracle.yaml"  # the run copies it for bin/ask (PLAN.md section 11.3)
_STATE: dict = {"hooked": False, "events": None}


def _hook(event: str, args: tuple) -> None:
    events = _STATE["events"]
    if events is None or (event != OPEN and event not in LISTS):
        return
    path = args[0] if args else None
    try:
        if path is None and event in LISTS:
            path = "."
        if isinstance(path, os.PathLike):
            path = os.fspath(path)
        if isinstance(path, bytes):
            path = os.fsdecode(path)
    except (TypeError, ValueError):
        return
    if isinstance(path, str):  # a file descriptor names no path
        events.append((event, path))


@contextmanager
def recording() -> Iterator[list[tuple[str, str]]]:
    """Record every file opened and every folder listed inside the block, as
    (event, path) in the order they happen."""
    if _STATE["events"] is not None:
        raise RuntimeError("a trace is being recorded already")
    if not _STATE["hooked"]:
        sys.addaudithook(_hook)
        _STATE["hooked"] = True
    events: list[tuple[str, str]] = []
    _STATE["events"] = events
    try:
        yield events
    finally:
        _STATE["events"] = None


def _forms(folder: Path) -> set[str]:
    """A folder as the events may name it: as given, and with its links resolved."""
    return {os.path.normpath(os.path.abspath(folder)).replace(os.sep, "/"),
            os.path.realpath(folder).replace(os.sep, "/")}


def _within(path: str, folders: set[str]) -> str | None:
    """The path below one of the folders (`` for the folder itself), or None."""
    for folder in sorted(folders, key=len, reverse=True):
        if path == folder:
            return ""
        if path.startswith(folder.rstrip("/") + "/"):
            return path[len(folder.rstrip("/")) + 1:]
    return None


def _is_kit(folder: Path, known: dict[Path, bool]) -> bool:
    """Whether a folder beside the kit is a kit (it holds a kit.yaml); asked once each."""
    if folder not in known:
        known[folder] = (folder / "kit.yaml").is_file()
    return known[folder]


def examine(events: list[tuple[str, str]], kit_dir: Path, gold: set[str],
            sealed: dict[str, Path] | None = None, apart: tuple[Path, ...] = ()) -> dict:
    """Hold recorded events against what a task may be built from.

    `gold` are the files of the kit's gold/ that may be opened, by their path
    in the kit; `sealed` folders that nothing may open, by a name for the
    record; `apart` folders that may lie beside the kit and are the run's
    own (its run folder, its tasks). Returns what a run record holds:

        kit        the files of the kit that were opened, a count
        gold       those of them in gold/, by path
        sealed     what was opened or listed in a place that is sealed
        problems   why the steps are not those of a clean build
    """
    kit = _forms(kit_dir)
    beside = _forms(kit_dir.parent)
    own = [_forms(folder) for folder in apart]
    places = {name: _forms(folder) for name, folder in sorted((sealed or {}).items())}
    kits: dict[Path, bool] = {}
    opened: set[str] = set()
    gold_opened: set[str] = set()
    hits: set[str] = set()
    problems: set[str] = set()
    for event, given in events:
        path = os.path.normpath(os.path.abspath(given)).replace(os.sep, "/")
        did = "opened" if event == OPEN else "listed"
        below = _within(path, kit)
        if below is None:
            # Outside the kit: the run's own folders are its own, wherever they lie.
            if any(_within(path, folders) is not None for folders in own):
                continue
            for name, folders in places.items():
                inside = _within(path, folders)
                if inside is not None:
                    hits.add(f"{name}: {did} {inside or '.'}")
                    problems.add(f"{name}: {did} {inside or '.'}; nothing of it may be")
            outside = _within(path, beside)
            if outside and _is_kit(kit_dir.parent / outside.split("/", 1)[0], kits):
                hits.add(f"beside the kit: {did} {outside}")
                problems.add(f"beside the kit: {did} {outside}; another kit is never read "
                             "before a run")
            continue
        top = below.split("/", 1)[0]
        if event == OPEN and below:
            opened.add(below)
        if top == "twin":
            hits.add(f"twin: {did} {below}")
            problems.add(f"twin: {did} {below}; the twin is never read before a run")
        elif top == "gold":
            if event == OPEN and below in gold:
                gold_opened.add(below)
            else:
                problems.add(f"gold: {did} {below}, which is not a file the stage and the "
                             "input set list")
    return {"kit": len(opened), "gold": sorted(gold_opened), "sealed": sorted(hits),
            "problems": sorted(problems)}
