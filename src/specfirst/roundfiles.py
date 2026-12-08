"""The reader of the round records `docs/rounds/<unit>/round-<NNN>.json` (issue #47).

The progress page (`specfirst progress`, issue #48, ADR-040) reads the round
records and nothing else of the runs. Everything it knows of their format is
in this module, so that the format lands in one place: the folder and file
names, the splits, the conditions that make two rounds pair, and which
number is the score of a round.

The format is the round session's (ADR-039). Until its writer is on main,
this module follows the invented example of issue #47; the test fixture
`tests/unit/progress_fixtures/round-005.json` is that example.

Every record passes the content check of issue #47 again before its numbers
are used (issue #48, acceptance 3): a committed round file that holds a kit
ID stops the build. The check is the round session's
`specfirst.score.round.content_problems`; until that is on main, the stub
`content_problems` of this module stands in for it, under the same name.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

FOLDER = "docs/rounds"
FILE = re.compile(r"^round-([0-9]{3,})\.json$")
UNIT = re.compile(r"^[a-z][a-z0-9-]*$")
SPLITS = ("train", "dev", "test")
TRAINING = ("train", "dev")  # the column "Train" of the page: train or dev
TEST = "test"
# The arm whose cells are the score of a round: the reader's (PLAN.md section 9.2).
SCORED_ARM = "R"
# What two rounds share when a train score and a test score may be subtracted (the
# pairing rule of ADR-031, decision 3, on the conditions of a round record).
PAIRED = ("unit", "core", "machine", "selection", "model", "adapter")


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


def _strings(value: object, where: str = "") -> list[tuple[str, str]]:
    """Every key and string value of a record, with where it stands."""
    found: list[tuple[str, str]] = []
    if isinstance(value, dict):
        for key, inner in value.items():
            path = f"{where}.{key}" if where else str(key)
            found.append((path + " (key)", str(key)))
            found += _strings(inner, path)
    elif isinstance(value, list):
        for number, inner in enumerate(value):
            found += _strings(inner, f"{where}[{number}]")
    elif isinstance(value, str):
        found.append((where, value))
    return found


def content_problems(record: dict) -> list[str]:
    """A stub of the round session's content check (issue #47, item 9), under its name:
    a round record names no kit. The round session's check refuses more (a seed, a
    decision ID beside a class or status of a dev kit, the canaries of the runs); this
    stub holds the case that issue #48 plants."""
    return [f"{where}: a kit ID ({KIT_ID.search(text).group(0)})"  # type: ignore[union-attr]
            for where, text in _strings(record) if KIT_ID.search(text)]


def content_check() -> tuple[str, Callable[[dict], list[str]]]:
    """The content check to run, and its name: the round session's when it is there."""
    try:
        from specfirst.score.round import content_problems as theirs  # type: ignore
    except ImportError:
        return f"{__name__}.content_problems (stub)", content_problems
    return "specfirst.score.round.content_problems", theirs


# -- one round ----------------------------------------------------------------------


@dataclass(frozen=True)
class Round:
    path: str  # from the root of the repository, POSIX
    unit: str
    number: int
    split: str
    conditions: dict  # unit, core, machine, commit, model, adapter, selection
    right: int | None  # cells right, of `of`, of the scored arm
    of: int | None

    @property
    def unit_hash(self) -> str | None:
        value = self.conditions.get("unit")
        return value if isinstance(value, str) and value else None

    @property
    def share(self) -> Fraction | None:
        if self.right is None or not self.of:
            return None
        return Fraction(self.right, self.of)


def _cells(record: dict) -> tuple[int | None, int | None]:
    arm = (record.get("arms") or {}).get(SCORED_ARM)
    cells = arm.get("cells") if isinstance(arm, dict) else None
    if not isinstance(cells, dict):
        return None, None
    right, of = cells.get("right"), cells.get("of")
    if not (isinstance(right, int) and isinstance(of, int)) or isinstance(right, bool) \
            or isinstance(of, bool) or of < 0 or not 0 <= right <= of:
        raise RoundError(f"arms.{SCORED_ARM}.cells: right {right!r} of {of!r} is not a share")
    return right, of


def parse(path: str, data: bytes, check: Callable[[dict], list[str]] | None = None) -> Round:
    """One committed round file, by its path from the root and its bytes."""
    parts = path.split("/")
    prefix = FOLDER.split("/")
    if parts[:len(prefix)] != prefix or len(parts) != len(prefix) + 2:
        raise RoundError(f"{path}: a round file is {FOLDER}/<unit>/round-<NNN>.json")
    unit, name = parts[-2], parts[-1]
    matched = FILE.match(name)
    if not matched or not UNIT.match(unit):
        raise RoundError(f"{path}: a round file is {FOLDER}/<unit>/round-<NNN>.json")
    try:
        record = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RoundError(f"{path}: not JSON ({error})") from None
    if not isinstance(record, dict):
        raise RoundError(f"{path}: not a JSON object")
    found = (check or content_check()[1])(record)
    if found:
        raise RoundError(f"{path}: the content check refuses it: " + "; ".join(found))
    if record.get("unit") != unit:
        raise RoundError(f"{path}: names the unit {record.get('unit')!r}, its folder {unit!r}")
    if record.get("round") != int(matched.group(1)) or isinstance(record.get("round"), bool):
        raise RoundError(f"{path}: names the round {record.get('round')!r}")
    if record.get("split") not in SPLITS:
        raise RoundError(f"{path}: split {record.get('split')!r} is not one of "
                         f"{', '.join(SPLITS)}")
    conditions = record.get("conditions")
    if not isinstance(conditions, dict):
        raise RoundError(f"{path}: no conditions")
    try:
        right, of = _cells(record)
    except RoundError as error:
        raise RoundError(f"{path}: {error}") from None
    return Round(path=path, unit=unit, number=record["round"], split=record["split"],
                 conditions=conditions, right=right, of=of)


def is_round_file(path: str) -> bool:
    return path.startswith(FOLDER + "/") and path.endswith(".json")


def newest(rounds: list[Round], splits: tuple[str, ...]) -> tuple[Round | None, Round | None]:
    """The newest round of a split group and the one before it, by round number."""
    chosen = sorted((r for r in rounds if r.split in splits), key=lambda r: r.number)
    return (chosen[-1] if chosen else None, chosen[-2] if len(chosen) > 1 else None)


def adapter(conditions: dict) -> object:
    """The reader adapter of a round; a round that names a model and no adapter was read
    by the CLI, as `specfirst.harness.units.adapter_of` reads a run record."""
    from specfirst.harness.units import DEFAULT_ADAPTER

    if conditions.get("adapter"):
        return conditions["adapter"]
    return DEFAULT_ADAPTER if conditions.get("model") else None


def _paired_value(conditions: dict, name: str) -> object:
    return adapter(conditions) if name == "adapter" else conditions.get(name)


def pairing(first: Round, second: Round) -> list[str]:
    """Why a train score and a test score may not be subtracted: the pairing rule of
    ADR-031, decision 3, on the conditions of the two rounds. Empty: they pair."""
    found = []
    for name in PAIRED:
        one, other = _paired_value(first.conditions, name), _paired_value(second.conditions,
                                                                          name)
        if one != other or one in (None, ""):
            found.append(f"{name}: {one} against {other}")
    return found
