"""The split plan of generated kits, and the kits that are no longer blind for a unit
(PLAN.md section 6.7; issue #37; docs/decisions/ADR-041.md).

    kits.SPLIT_PLAN   the split of kit n of a set: four train, three dev, three test
    kits/seen.yaml    the seen list: dev and test kits whose failure a person or the
                      improver read beyond the aggregate scores, per unit

A seen kit is named in the repository by its split and the `seed_sha256` of
its kit.yaml, nothing else. Its reference (its number in the set and its ID)
stays beside the seed file, outside every checkout, in `<seed file>.kits.yaml`.
Later scores of that unit on that kit are reported as seen, not blind
(`seen_count`, and the column `seen` of a score's lines by unit).

    format: 1
    seen:
    - kit: <the kit's seed_sha256, 64 hexadecimal digits>
      split: dev | test
      unit: <a unit of the catalog>
      by: person | improver
      read: transcript | records | failures
      date: YYYY-MM-DD

The rows are sorted by kit and unit, one row per kit and unit. A row is never
removed: a kit read once stays seen for that unit.

    specfirst gen seen [check]                 the list against its format, counts by unit
    specfirst gen seen add --kit DIR --unit U --by person|improver
                           --read transcript|records|failures --date YYYY-MM-DD
                           --seed-file FILE [--number N]
"""

from __future__ import annotations

import datetime
import hashlib
import re
from collections.abc import Iterable
from pathlib import Path

import yaml

SEEN = "kits/seen.yaml"
FORMAT = 1
SEEN_SPLITS = ("dev", "test")
BY = ("person", "improver")
READ = ("transcript", "records", "failures")
KEYS = ("kit", "split", "unit", "by", "read", "date")
HEX = re.compile(r"^[0-9a-f]{64}$")
DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
REFS_SUFFIX = ".kits.yaml"
MAX_NUMBER = 1000  # the kits of a set that `add` tries when no number is given
# A seen kit is named here by the SHA-256 of "<seed>/kit-<n>": that is only as safe as
# the seed is hard to guess. A dev, test or sealed seed holds at least 128 bits of
# randomness; `add` refuses a seed file of fewer than 32 characters.
MIN_SEED = 32
SEED_COMMAND = 'python3 -c "import secrets; print(secrets.token_hex(32))"'

HEADER = """\
# The seen list (issue #37; docs/decisions/ADR-041.md; specfirst.gen.splits): dev and
# test kits whose failure a person or the improver read beyond the aggregate scores,
# per unit. Later scores of that unit on that kit are reported as seen, not blind. A
# kit is named by its split and the seed_sha256 of its kit.yaml only; its number and
# ID stay beside its seed file, outside the repository. Written by `specfirst gen seen
# add`; a row is never removed.
"""


class SeenError(ValueError):
    """A kit that cannot be marked seen as asked."""


def path_of(root: Path) -> Path:
    return root / SEEN


def load(root: Path) -> list[dict]:
    """The rows of the seen list (none when the file is missing)."""
    path = path_of(root)
    if not path.is_file():
        return []
    raw = yaml.safe_load(path.read_text(encoding="ascii")) or {}
    rows = raw.get("seen") if isinstance(raw, dict) else None
    return [row for row in rows or [] if isinstance(row, dict)]


def units_known(root: Path) -> set[str]:
    """The units of every version of the catalog."""
    found: set[str] = set()
    for path in sorted((root / "standard").glob("catalog@*/catalog.yaml")):
        found |= set((yaml.safe_load(path.read_text(encoding="ascii")) or {}).get("units")
                     or {})
    return found


def problems(root: Path) -> list[str]:
    """Why the seen list is not in its format."""
    path = path_of(root)
    if not path.is_file():
        return [f"no {SEEN}"]
    raw = yaml.safe_load(path.read_text(encoding="ascii")) or {}
    if not isinstance(raw, dict) or set(raw) != {"format", "seen"}:
        return [f"{SEEN}: the keys are format and seen"]
    found = []
    if raw["format"] != FORMAT:
        found.append(f"{SEEN}: format {raw['format']!r}, not {FORMAT}")
    rows = raw["seen"] or []
    if not isinstance(rows, list):
        return found + [f"{SEEN}: `seen` is not a list"]
    units = units_known(root)
    keys = []
    for number, row in enumerate(rows, start=1):
        where = f"{SEEN}: row {number}"
        if not isinstance(row, dict) or set(row) != set(KEYS):
            found.append(f"{where}: the keys are {', '.join(KEYS)}")
            continue
        if not HEX.match(str(row["kit"])):
            found.append(f"{where}: the kit is not 64 hexadecimal digits (its seed_sha256)")
        if row["split"] not in SEEN_SPLITS:
            found.append(f"{where}: the split {row['split']!r} is not dev or test")
        if row["unit"] not in units:
            found.append(f"{where}: {row['unit']!r} is no unit of the catalog")
        if row["by"] not in BY:
            found.append(f"{where}: `by` is {row['by']!r}, not one of {', '.join(BY)}")
        if row["read"] not in READ:
            found.append(f"{where}: `read` is {row['read']!r}, not one of {', '.join(READ)}")
        if not DATE.match(str(row["date"])):
            found.append(f"{where}: the date {row['date']!r} is not YYYY-MM-DD")
        keys.append((str(row["kit"]), str(row["unit"])))
    if len(set(keys)) != len(keys):
        found.append(f"{SEEN}: a kit and unit stand in more than one row")
    if keys != sorted(keys):
        found.append(f"{SEEN}: the rows are not sorted by kit and unit")
    splits: dict[str, set[str]] = {}
    for row in rows:
        if isinstance(row, dict):
            splits.setdefault(str(row.get("kit")), set()).add(str(row.get("split")))
    if any(len(named) > 1 for named in splits.values()):
        found.append(f"{SEEN}: a kit is given two splits")
    return found


def seen_splits(root: Path) -> dict[str, str]:
    """The split of every kit of the seen list, by its seed_sha256."""
    return {str(row.get("kit")): str(row.get("split")) for row in load(root)}


def seen_units(root: Path, kit_sha256: str | None) -> tuple[str, ...]:
    """The units for which a kit is seen."""
    if not kit_sha256:
        return ()
    return tuple(sorted({str(row.get("unit")) for row in load(root)
                         if row.get("kit") == kit_sha256}))


def seen_count(rows: Iterable[dict], unit: str, kit_sha256s: Iterable[str]) -> tuple[int, int]:
    """How many of the kits a unit was scored on are seen for it: (seen, kits)."""
    kits = sorted(set(kit_sha256s))
    seen = {str(row.get("kit")) for row in rows if row.get("unit") == unit}
    return sum(1 for kit in kits if kit in seen), len(kits)


def write(root: Path, rows: list[dict]) -> Path:
    ordered = sorted(rows, key=lambda row: (str(row["kit"]), str(row["unit"])))
    body = yaml.safe_dump({"format": FORMAT, "seen": [
        {key: row[key] for key in KEYS} for row in ordered]}, sort_keys=False,
        default_flow_style=False, width=100)
    path = path_of(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(HEADER + body, encoding="ascii", newline="\n")
    return path


def refs_path(seed_file: Path) -> Path:
    return seed_file.with_name(seed_file.name + REFS_SUFFIX)


def _number_of(seed: str, kit_sha256: str, number: int | None) -> int | None:
    """The number of a kit in the set of a seed, from its seed_sha256; 0: the kit of
    the seed itself (`gen kit`)."""
    from specfirst.gen import kits

    def digest(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    candidates = [number] if number is not None else [0, *range(1, MAX_NUMBER + 1)]
    for candidate in candidates:
        text = seed if candidate == 0 else kits.kit_seed(seed, candidate)
        if digest(text) == kit_sha256:
            return candidate
    return None


def add(root: Path, kit_dir: Path, unit: str, by: str, read: str, date: str,
        seed_file: Path, number: int | None = None) -> dict:
    """Mark a kit seen for a unit: a row of the seen list in the checkout, and the kit's
    reference beside its seed file."""
    from specfirst.gen import kits
    from specfirst.gen.command import read_seed

    if by not in BY or read not in READ:
        raise SeenError(f"`by` is one of {', '.join(BY)} and `read` one of {', '.join(READ)}")
    if unit not in units_known(root):
        raise SeenError(f"{unit} is no unit of the catalog")
    try:
        datetime.date.fromisoformat(date)
    except ValueError as error:
        raise SeenError(f"the date {date!r} is not YYYY-MM-DD") from error
    manifest = kits.read_manifest(kit_dir)
    split, kit_sha256 = manifest.get("split"), str(manifest.get("seed_sha256"))
    if split not in SEEN_SPLITS:
        raise SeenError(f"the kit is {split}: only a dev or test kit is marked seen (a train "
                        "kit is never blind; a sealed kit is read only at its exam)")
    seed = read_seed(root, None, str(seed_file))
    if len(seed.strip()) < MIN_SEED:
        raise SeenError(f"the seed file holds fewer than {MIN_SEED} characters: a dev, test "
                        "or sealed seed holds at least 128 bits of randomness, or its kits "
                        "can be found from their seed_sha256 here. Make one with: "
                        + SEED_COMMAND)
    found = _number_of(seed, kit_sha256, number)
    if found is None:
        raise SeenError("the seed file is not the seed of this kit (no kit of its set has "
                        "this seed_sha256)")
    rows = load(root)
    if any(row.get("kit") == kit_sha256 and row.get("unit") == unit for row in rows):
        raise SeenError(f"the kit is already seen for {unit}")
    if any(row.get("kit") == kit_sha256 and row.get("split") != split for row in rows):
        raise SeenError("the seen list has this kit with another split")
    row = {"kit": kit_sha256, "split": split, "unit": unit, "by": by, "read": read,
           "date": date}
    # The reference first: when it cannot be written, the list has no row that a second
    # `add` would refuse as already seen.
    refs = refs_path(Path(seed_file).expanduser().resolve())
    known = (yaml.safe_load(refs.read_text(encoding="ascii")) or {}) if refs.is_file() else {}
    listed = dict(known.get("kits") or {})
    listed[kit_sha256] = {"number": found, "id": str(manifest.get("id")), "split": split}
    refs.write_text("# The kits of the seed file beside this one that a checkout names by "
                    "their seed_sha256 only\n# (specfirst.gen.splits; issue #37).\n"
                    + yaml.safe_dump({"kits": dict(sorted(listed.items()))}, sort_keys=False,
                                     default_flow_style=False), encoding="ascii", newline="\n")
    write(root, rows + [row])
    return row


def lines(root: Path) -> list[str]:
    """The seen list by unit and split, and its problems."""
    rows = load(root)
    said = [f"seen list {SEEN}: {len(rows)} rows, {len({row.get('kit') for row in rows})} kits"]
    by_unit: dict[str, dict[str, int]] = {}
    for row in rows:
        by_unit.setdefault(str(row.get("unit")), {}).setdefault(str(row.get("split")), 0)
        by_unit[str(row.get("unit"))][str(row.get("split"))] += 1
    for unit, counts in sorted(by_unit.items()):
        said.append(f"  {unit}: " + ", ".join(f"{split} {counts.get(split, 0)}"
                                               for split in SEEN_SPLITS))
    found = problems(root)
    said += [f"problem: {problem}" for problem in found]
    said.append("seen list: " + ("ok" if not found else f"{len(found)} problems"))
    return said
