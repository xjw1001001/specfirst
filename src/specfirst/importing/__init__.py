"""A study's own folder as a kit (`specfirst kit import`; import-1, issue #69, ADR-052).

    tables    the readers of the SDTM: XPT, sas7bdat, Dataset-JSON
    text      a document as anchored ASCII text
    draft     the draft design, from DM, EX and the trial design datasets
    folder    the import: a folder read, checked and written as a kit
    build     an imported kit built from a file of decision records

This file holds what the rest of the package asks of a kit folder: whether it was
imported, and what may be done with it. An imported study may be confidential: nothing
here, and no message of the package, shows a value of the data or a sentence of a document.
"""

from __future__ import annotations

import re
from pathlib import Path

KEY = "imported"  # the key of kit.yaml
TIER = "E"
SPLIT = "imported"
FORMAT = 1
GENERATOR = f"import-{FORMAT}"
DESIGN = "design/draft.yaml"  # the draft design (`draft`): only an imported kit has one
FLAG = "--allow-imported"
FLAG_HELP = ("make a reader's task of an imported kit: the reader sends the documents of the "
             "study to the provider of its model (ADR-052)")


def manifest_of(kit_dir: Path | str) -> dict | None:
    """The kit.yaml of a folder that is an imported kit, else None."""
    import yaml

    path = Path(kit_dir) / "kit.yaml"
    try:  # any word of a command line can come here: one too long for a path is no kit
        if not path.is_file():
            return None
        # A sign that an edit by hand brought in hides no mark: `changed` names the file.
        held = yaml.safe_load(path.read_bytes().decode("ascii", "backslashreplace"))
    except (OSError, ValueError, yaml.YAMLError):
        return None
    return held if is_imported(held) else None


def is_imported(manifest: object) -> bool:
    """Any one of the marks is enough: a kit.yaml edited by hand is still not to be read."""
    if not isinstance(manifest, dict):
        return False
    files = manifest.get("files")
    return (KEY in manifest or manifest.get("tier") == TIER or manifest.get("split") == SPLIT
            or manifest.get("generator") == GENERATOR
            or isinstance(files, dict) and DESIGN in files)


def name_of(kit_dir: Path | str) -> str:
    """The name of a kit folder, also of one given as `.`."""
    return Path(kit_dir).resolve().name


def no_gold(kit_dir: Path | str, done: str = "scored against it") -> str | None:
    """Why a command that needs gold refuses this folder, or None when it is not imported."""
    if manifest_of(kit_dir) is None:
        return None
    return (f"{name_of(kit_dir)} is an imported kit: it has no gold, so nothing can be "
            f"{done} (ADR-052)")


def guard(kit_dir: Path | str, manifest: object, allowed: bool) -> str | None:
    """Why no reader's task is made of this kit, or None. The one guard of ADR-052: every
    task of every reader is written by `harness.task.build`, which asks here."""
    if allowed or not is_imported(manifest):
        return None
    return (f"{name_of(kit_dir)} is an imported kit. A reader sends its documents to the "
            f"provider of the model. If you may do that, add {FLAG} (ADR-052)")


# What a problem of a reader's output file is, in the words of `harness.outputs` and
# `harness.answers` that hold no text of the reader.
_KINDS = ("missing", "not UTF-8", "not JSON", "has no anchor", "cites the document",
          "a second record", "is not a decision this task asks for", "the value is not one of",
          "is filled by the machine", "no question", "the catalog has no entry",
          "they must be the same questions")
_PLACE = re.compile(r"[a-z]+\.jsonl(?::[0-9]+)?(?=: )")
# A hit of the canary scan (`harness.canary.Hit.line`): its place, the text, its source.
_HIT = re.compile(r"(.*?): holds '.*' \(from ([^()]*)\)\Z", re.S)
_WHERE = re.compile(r"transcript:\d+|workspace:out/[a-z]+\.jsonl")  # else a name of the reader's
_REPEATS = ("\n## Documents\n", "\n## The draft design\n")  # of the kit's README


def mark_of(manifest: object) -> dict:
    """What a run's record says of its kit besides its name and split: that it was imported,
    whichever mark its kit.yaml has left (`shown`)."""
    return {KEY: True} if is_imported(manifest) else {}


def is_shown(record: dict) -> bool:
    """Whether the screen may show what a run's files hold: not of an imported kit. What a
    reader wrote can be a sentence of the study, and an error can quote the request (ADR-052,
    decision 5). run.json, beside the run's other files, has the text."""
    kit = record.get("kit") or {}
    return not (kit.get(KEY) or kit.get("split") == SPLIT)


def shown_problems(record: dict, problems: list[str]) -> list[str]:
    """The problems of a reader's output files as the screen may show them: of an imported
    kit the place and the kind."""
    if is_shown(record):
        return problems
    found = []
    for problem in problems:
        place = _PLACE.match(problem)
        kind = next((kind for kind in _KINDS if kind in problem), "not as the task asks")
        found.append(f"{place[0] if place else 'the answer'}: {kind} (its text: run.json)")
    return found


def shown_hits(record: dict, hits: list[str]) -> list[str]:
    """The hits of the canary scan as the screen may show them: of an imported kit the place
    and the file the text stands in."""
    if is_shown(record):
        return hits
    found = [_HIT.match(hit) for hit in hits]
    return [f"{hit[1] if _WHERE.fullmatch(hit[1]) else 'a file of the reader'}: holds a text "
            f"from {hit[2]} (run.json has it)" if hit else "a hit (its text: run.json)"
            for hit in found]


def repeated(kit_dir: Path | str) -> str:
    """What the README of an imported kit repeats of its documents: entries of the contents,
    page headers. The reader has the documents, so none of it is a canary."""
    held = (Path(kit_dir) / "README.md").read_text(encoding="ascii")
    start, end = (held.find(head) for head in _REPEATS)
    return held[start:end] if 0 <= start < end else ""


# The arguments that take an imported kit: command -> names. Every other argument of every
# command refuses one, so a command that is added later refuses it too until it stands here
# (tests/unit/test_import_commands.py gives a kit to each argument of each parser).
# `kit import --out` has a message of its own: it replaces no folder.
# `compile --adam` and `--sdtm` are paths written into the specs, and none is opened.
TAKES = {"run task": {"kit"}, "run arm": {"kit"}, "run api": {"kit"}, "build": {"kit"},
         "kit import": {"out"}, "compile": {"adam", "sdtm"}}
# The commands whose words are read by a parser of their own, none of which takes a kit.
OWN_PARSER = ("gen", "score", "exam", "round", "pushcheck", "ask", "unit")
_NO_GOLD = "it has no gold, so nothing can be {} (ADR-052)"
WHY = {"score": _NO_GOLD.format("scored against it"), "round": _NO_GOLD.format("scored against it"),
       "rebuild": _NO_GOLD.format("rebuilt from it"), "edit": _NO_GOLD.format("edited"),
       "view": "`view` shows a kit of the repository; `build KIT --decisions FILE --into DIR` "
               "writes the pages of this one (ADR-052)"}


def _refuses(command: str, kit: Path) -> str:
    why = WHY.get(command.split()[0], f"`specfirst {command}` does not take one (ADR-052)")
    return f"{name_of(kit)} is an imported kit: {why}"


def _kits_in(value: object, holds: bool) -> list[Path]:
    """The imported kits an argument names: the folder itself, or with `holds` one in it."""
    if isinstance(value, (list, tuple)):
        return [kit for item in value for kit in _kits_in(item, holds)]
    if not isinstance(value, (str, Path)):
        return []
    folder = Path(value)
    found = [folder] if manifest_of(folder) is not None else []
    try:
        inside = sorted(folder.iterdir()) if holds and folder.is_dir() else []
    except (OSError, ValueError):
        inside = []
    return found + [path for path in inside if manifest_of(path) is not None]


def refused_words(given: list[str]) -> str | None:
    """Why a command with a parser of its own does not start on the words it is given."""
    if not given or given[0] not in OWN_PARSER:
        return None
    command = " ".join(given[:2])
    for before, word in zip(given, given[1:], strict=False):
        option, _, value = word.partition("=") if word.startswith("--") else (before, "", word)
        kits = _kits_in(value, option.startswith("--k") or command == "score kits")
        if kits:
            return _refuses(command, kits[0])
    return None


def refused_values(command: str, values: dict) -> str | None:
    """Why a command does not start on its parsed arguments."""
    for name, value in sorted(values.items()):
        kits = _kits_in(value, name == "kits")
        if kits and name not in TAKES.get(command, ()):
            return _refuses(command, kits[0])
    return None


def refused_run(given: dict) -> str | None:
    """Why `specfirst run <what>` does not start on its arguments, or None: the check of the
    command line, before anything is written or a reader is looked for.
    `harness.task.build` and `harness.runs` hold the same rules for every other caller."""
    what, kit = given.get("what"), given.get("kit")
    manifest = manifest_of(kit) if kit else None
    if manifest is not None and (f"run {what}" not in TAKES or given.get("score")
                                 or given.get("arm") == "C"):
        return no_gold(kit)
    refused = refused_values(f"run {what}", given)
    if refused or manifest is None:
        return refused
    if given.get("keep"):
        return (f"{name_of(kit)} is an imported kit: a run on it is never kept, since the "
                "kept runs are files of the repository (ADR-052)")
    return guard(kit, manifest, bool(given.get("allow_imported"))) or refused_change(kit)


def changed(kit_dir: Path | str) -> list[str]:
    """The files of a kit folder that are not those its kit.yaml lists, each with why."""
    from specfirst.gen import kits as genkits

    folder = Path(kit_dir)
    if not (folder / genkits.MANIFEST).read_bytes().isascii():
        return [f"{genkits.MANIFEST}: changed"]
    listed, held = genkits.read_manifest(folder).get("files") or {}, genkits.all_files(folder)
    return sorted([f"{path}: missing" for path in set(listed) - set(held)]
                  + [f"{path}: not listed" for path in set(held) - set(listed)]
                  + [f"{path}: changed" for path in set(listed) & set(held)
                     if listed[path] != held[path]])


def refused_change(kit_dir: Path | str) -> str | None:
    """One line that names the files of a changed kit, or None."""
    found = changed(kit_dir)
    if not found:
        return None
    more = f" and {len(found) - 3} more" if len(found) > 3 else ""
    return (f"{name_of(kit_dir)} is not the kit that was imported: {'; '.join(found[:3])}"
            f"{more}. Import the study again")


def around(path: Path | str) -> Path | None:
    """The imported kit a path lies in, or None."""
    here = Path(path).resolve()
    return next((folder for folder in (here, *here.parents)
                 if manifest_of(folder) is not None), None)
