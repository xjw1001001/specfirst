"""The reader of the round records `docs/rounds/<unit>/round-<NNN>.json` (issue #47).

The progress page (`specfirst progress`, issue #48, ADR-040) reads the round
records and nothing else of the runs. Everything it knows of their format is
in this module, so that the format lands in one place: the folder and file
names, the splits, which number is the score of a round, and how two rounds
pair.

The format is `specfirst/round@0` (ADR-039; standard/schemas/round.schema.json
from the round session). A record holds the runs of one split
(`conditions.split`: train, dev, test or sealed) and one line per set of runs
that pair (ADR-031, decision 3): the input selection, the arm, the stage, the
condition, the reader adapter and the model. The score of a round on the page
is the twin's gold cells right, of all (`build.twin.cells`), of the line of
arm R on the input set `docs`; when a round has more than one such line, the
one with the most kits, then by stage, condition, adapter and model. A round
with no such line, or none with cells, has no score.

Two rounds pair, and their scores may be subtracted, by
`specfirst.harness.units.pairing` itself: the record's conditions and its
scored line are put in the shape of a run record (`as_run`).

Every record passes the content check of issue #47 again before its numbers
are used (issue #48, acceptance 3): a committed round file that holds a kit
ID stops the build. The check is the round session's
`specfirst.score.rounds.content_problems` when it is on the commit that runs
the build (given the exported tree as `root` when it takes one), and always
the kit-ID check of this module beside it: the round session's check holds a
committed record to the closed lists and its schema, and it names a kit ID as
one only for the kits it is given.
"""

from __future__ import annotations

import inspect
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

FOLDER = "docs/rounds"
SCHEMA = "specfirst/round@0"
FILE = re.compile(r"^round-([0-9]{3})\.json$")
UNIT = re.compile(r"^[a-z][a-z0-9-]*$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
KINDS = ("module", "table_family")
SPLITS = ("train", "dev", "test", "sealed")
TRAINING = ("train", "dev")  # the column "Train" of the page
TESTING = ("test", "sealed")  # the column "Test" of the page
# The line whose cells are the score of a round: the reader's arm on the documents alone
# (PLAN.md section 9.2; the sets `person` and `extra` are lines of their own, ADR-039).
SCORED_ARM = "R"
SCORED_SELECTION = "docs"
SCORED_DATASET = "twin"
KEY_FIELDS = ("selection", "arm", "stage", "condition", "adapter", "model")
THEIRS = "specfirst.score.rounds"
NOTES = ("README.md",)  # the files directly in docs/rounds/ that are notes, not records


class RoundError(ValueError):
    """A committed round file that cannot be read, or that fails the content check."""


# -- the content check (issue #47, item 9) ------------------------------------------


def _kit_id_pattern() -> re.Pattern[str]:
    """A generated kit ID: `sf` and six characters of the generator's alphabet, as
    `specfirst.gen.pgfix` draws the study code (lower case in a kit ID)."""
    from specfirst.gen.pgfix import _BASE32

    letters = "".join(sorted(set(_BASE32.lower())))
    return re.compile(r"(?<![A-Za-z0-9])[Ss][Ff][" + re.escape(letters)
                      + re.escape(letters.upper()) + r"]{6}(?![A-Za-z0-9])")


KIT_ID = _kit_id_pattern()


def _strings(value: object, where: tuple = ()) -> list[tuple[tuple, str, str]]:
    """Every key and string value of a record: (its path, key or value, the text)."""
    found: list[tuple[tuple, str, str]] = []
    if isinstance(value, dict):
        for key, inner in value.items():
            found.append((where, "key", str(key)))
            found += _strings(inner, (*where, str(key)))
    elif isinstance(value, list):
        for number, inner in enumerate(value):
            found += _strings(inner, (*where, number))
    elif isinstance(value, str):
        found.append((where, "value", value))
    return found


def _shown(path: tuple) -> str:
    """A path that never repeats a refused string: a key with a kit ID is shown as `?`."""
    return "/".join("?" if isinstance(part, str) and KIT_ID.search(part) else str(part)
                    for part in path) or "<root>"


def kit_id_problems(record: dict) -> list[str]:
    """No string of a record, key or value, has the form of a kit ID. The problems name
    the place, never the string."""
    return [f"{_shown(path)} ({where}): a kit ID"
            for path, where, text in _strings(record) if KIT_ID.search(text)]


def content_check(root: Path | None = None) -> tuple[str, Callable[[dict], list[str]]]:
    """The content check to run, and its name: the round session's when it is on this
    commit, and the kit-ID check of this module always. `root` is the tree of the commit
    the page is built from; the round session's check is given it when it takes a `root`,
    else it reads the standard of the checkout that runs it (review of site-1, pass 2,
    P2-3; ADR-040, "Not covered")."""
    try:
        from specfirst.score.rounds import content_problems as theirs  # type: ignore
    except ModuleNotFoundError as error:
        if error.name not in (THEIRS, "specfirst.score"):
            raise
        return f"{__name__}.kit_id_problems (until {THEIRS} is on main)", kit_id_problems
    takes_root = "root" in inspect.signature(theirs).parameters

    def both(record: dict) -> list[str]:
        found = (theirs(record, root=root) if takes_root and root is not None
                 else theirs(record))
        return sorted(set(found) | set(kit_id_problems(record)))

    where = "on the commit" if takes_root and root is not None else "on the checkout"
    return f"{THEIRS}.content_problems ({where}) and {__name__}.kit_id_problems", both


# -- one round ----------------------------------------------------------------------


@dataclass(frozen=True)
class Round:
    path: str  # from the root of the repository, POSIX
    unit: str
    kind: str
    number: int
    split: str
    conditions: dict  # unit, core, machine, commit, specfirst, catalog, house, split, freeze
    line: dict | None  # the scored line's KEY_FIELDS; None: no line of arm R on docs
    lines: int  # lines of arm R on docs
    right: int | None  # the twin's gold cells right, of `of`, on the scored line
    of: int | None
    # The scored line's outputs on the twin: gold, produced, strict and lenient, nested
    # (ADR-040, amendment of site-2); None with the cells.
    outputs: dict | None = None

    @property
    def unit_hash(self) -> str:
        return str(self.conditions["unit"])

    @property
    def share(self) -> Fraction | None:
        if self.right is None or not self.of:
            return None
        return Fraction(self.right, self.of)


def _count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def scored_line(lines: list) -> tuple[dict | None, int]:
    """The line whose cells are the score, and how many lines of arm R on docs there are."""
    chosen = [line for line in lines if isinstance(line, dict)
              and line.get("arm") == SCORED_ARM and line.get("selection") == SCORED_SELECTION]
    if not chosen:
        return None, 0
    chosen.sort(key=lambda line: (-(line.get("kits") if _count(line.get("kits")) else 0),
                                  *(str(line.get(name)) for name in KEY_FIELDS[2:])))
    return chosen[0], len(chosen)


def _cells(line: dict | None) -> tuple[int | None, int | None]:
    if line is None or line.get("build") is None:
        return None, None
    build = line["build"]
    data = build.get(SCORED_DATASET) if isinstance(build, dict) else None
    cells = data.get("cells") if isinstance(data, dict) else None
    if not isinstance(cells, dict):
        raise RoundError(f"the scored line has no build.{SCORED_DATASET}.cells")
    right, of = cells.get("right"), cells.get("of")
    if not (_count(right) and _count(of) and right <= of):
        raise RoundError(f"build.{SCORED_DATASET}.cells of the scored line: right {right!r} "
                         f"of {of!r} is not a share")
    return right, of


OUTPUT_CLASSES = ("strict", "lenient", "produced", "gold")  # each within the next


def _outputs(line: dict | None) -> dict | None:
    """The scored line's outputs on the twin (`specfirst.score.build`: a strict output is
    lenient, a lenient one produced, a produced one in gold; outputs that wait are not in
    gold). None when the line has no build, as its cells."""
    if line is None or line.get("build") is None:
        return None
    data = line["build"].get(SCORED_DATASET)
    outputs = data.get("outputs") if isinstance(data, dict) else None
    if not isinstance(outputs, dict):
        raise RoundError(f"the scored line has no build.{SCORED_DATASET}.outputs")
    counts = [outputs.get(name) for name in OUTPUT_CLASSES]
    nested = all(a <= b for a, b in zip(counts, counts[1:], strict=False)) \
        if all(_count(n) for n in counts) else False
    if not nested:
        raise RoundError(f"build.{SCORED_DATASET}.outputs of the scored line: strict, "
                         f"lenient, produced, gold {counts!r} are not counts each within "
                         "the next")
    return dict(zip(OUTPUT_CLASSES, counts, strict=True))


def is_note(path: str) -> bool:
    """A note directly in docs/rounds/, by its name (NOTES), is no record. Any other file
    there is read as one and refused by its place, so a stray file stops the build (review
    of read-1d, P2-N3)."""
    return path in {f"{FOLDER}/{name}" for name in NOTES}


def parse(path: str, data: bytes, check: Callable[[dict], list[str]] | None = None) -> Round:
    """One committed round file, by its path from the root and its bytes. A message names
    the file by its path, a part with the form of a kit ID shown as `?` (review of read-1d,
    P2-N3)."""
    parts = path.split("/")
    prefix = FOLDER.split("/")
    shown = _shown(tuple(parts))
    place = f"{shown}: a round file is {FOLDER}/<unit>/round-<NNN>.json"
    if parts[:len(prefix)] != prefix or len(parts) != len(prefix) + 2:
        raise RoundError(place)
    unit, name = parts[-2], parts[-1]
    matched = FILE.match(name)
    if not matched or not UNIT.match(unit):
        raise RoundError(place)
    try:
        record = json.loads(data.decode("ascii"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RoundError(f"{shown}: not ASCII JSON ({error})") from None
    if not isinstance(record, dict):
        raise RoundError(f"{shown}: not a JSON object")
    found = (check or content_check()[1])(record)
    if found:
        raise RoundError(f"{shown}: the content check refuses it: " + "; ".join(found))
    if record.get("schema") != SCHEMA:
        raise RoundError(f"{shown}: not a record of {SCHEMA}")
    if record.get("unit") != unit:
        raise RoundError(f"{shown}: names the unit {record.get('unit')!r}, its folder "
                         f"{_shown((unit,))!r}")
    if not _count(record.get("round")) or record["round"] != int(matched.group(1)):
        raise RoundError(f"{shown}: names the round {record.get('round')!r}")
    if record.get("kind") not in KINDS:
        raise RoundError(f"{shown}: kind {record.get('kind')!r} is not one of {', '.join(KINDS)}")
    conditions = record.get("conditions")
    if not isinstance(conditions, dict):
        raise RoundError(f"{shown}: no conditions")
    if conditions.get("split") not in SPLITS:
        raise RoundError(f"{shown}: conditions.split {conditions.get('split')!r} is not one "
                         f"of {', '.join(SPLITS)}")
    for name in ("unit", "core", "machine"):
        if not HEX64.match(str(conditions.get(name) or "")):
            raise RoundError(f"{shown}: conditions.{name} is not a SHA-256")
    lines = record.get("lines")
    if not isinstance(lines, list):
        raise RoundError(f"{shown}: no lines")
    line, count = scored_line(lines)
    try:
        right, of = _cells(line)
        outputs = _outputs(line)
    except RoundError as error:
        raise RoundError(f"{shown}: {error}") from None
    return Round(path=path, unit=unit, kind=record["kind"], number=record["round"],
                 split=conditions["split"], conditions=conditions,
                 line=None if line is None else {k: line.get(k) for k in KEY_FIELDS},
                 lines=count, right=right, of=of, outputs=outputs)


def newest(rounds: list[Round], splits: tuple[str, ...]) -> tuple[Round | None, Round | None]:
    """The newest round of a group of splits and the one before it, by round number."""
    chosen = sorted((r for r in rounds if r.split in splits), key=lambda r: r.number)
    return (chosen[-1] if chosen else None, chosen[-2] if len(chosen) > 1 else None)


def as_run(found: Round) -> dict:
    """A round's conditions and scored line in the shape of a run record, as
    `specfirst.harness.units.pairing` reads one (record version 2)."""
    line = found.line or {}
    return {"units": {found.unit: found.conditions["unit"]},
            "core": found.conditions["core"], "machine": found.conditions["machine"],
            "inputs": {"selection": line.get("selection")},
            "reader": {"model": line.get("model"), "adapter": line.get("adapter")},
            "arm": line.get("arm"), "stage": line.get("stage"),
            "condition": line.get("condition")}


def pairing(first: Round, second: Round) -> list[str]:
    """Why a train score and a test score may not be subtracted: the pairing rule of
    ADR-031, decision 3, by `specfirst.harness.units.pairing`. Empty: they pair."""
    from specfirst.harness import units

    missing = [f"round {r.number:03d}: no line of arm {SCORED_ARM} on {SCORED_SELECTION}"
               for r in (first, second) if r.line is None]
    return missing or units.pairing(as_run(first), as_run(second), first.unit)
