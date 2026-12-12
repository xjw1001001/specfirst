"""The ledger of kit sets (review N5 of read-1d; docs/decisions/ADR-046.md, decision 8).

For each line of a unit and split, the kit sets of any two rounds are equal or share no
kit: two records whose kit sets differ by one kit would give that kit's counts by
subtraction. A committed record holds counts only (ADR-016, decision 4), so the rule is
held where the kits are known, in a ledger outside every checkout:

    JSON Lines, ASCII, LF, append-only; one canonical line (sorted keys, no blanks) per
    round record written:
        count    the lines before it
        before   the SHA-256 of every byte before it
        unit, split, round
        lines    per line key (selection, arm, stage, condition, adapter, model) the
                 sorted IDs of the kits whose runs the line scored

The ledger holds the rounds whose record says so (`conditions.kit_sets` "ledger": a dev or
test round of `round record --ledger`). `before_write` holds such a round before its
record is written; `append` adds its line after; `check` holds a ledger against the
committed records. A train round holds no kit sets (null); a round of the exam job
("seeds": a dev or test seed of kits/seeds/, every sealed round) holds the rule through
exam-2 (ADR-041, decisions 11 and 14) and takes no ledger. No message names a kit: a
line is shown by its key, a kit set by its size.

An edited line with a later line breaks the chain; an edited last line is seen when its
kit counts disagree with its committed record, not when only its IDs change.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

KEY_FIELDS = ("selection", "arm", "stage", "condition", "adapter", "model")
LEDGER = "ledger"  # conditions.kit_sets of a round the ledger holds
FIELDS = {"count", "before", "unit", "split", "round", "lines"}
RESTORE = "restore the ledger or start a new split"


class LedgerError(RuntimeError):
    """The ledger cannot take a line."""


def sha256_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def text_of(entry: dict) -> str:
    """The canonical line of an entry: sorted keys, no blanks, ASCII, a line end."""
    return json.dumps(entry, sort_keys=True, ensure_ascii=True, separators=(",", ":")) + "\n"


def _key_of(fields: dict) -> tuple:
    return tuple(fields.get(name) for name in KEY_FIELDS)


def shown(key: tuple) -> str:
    """A line key as a person reads it (labels of closed lists only)."""
    return " ".join("-" if part is None else str(part) for part in key)


def _lines(kit_sets: dict[tuple, list[str]]) -> list[dict]:
    return [{"key": dict(zip(KEY_FIELDS, key, strict=True)), "kits": sorted(set(kits))}
            for key, kits in sorted(kit_sets.items(), key=lambda item: json.dumps(
                list(item[0])))]


def append(path: Path, unit: str, split: str, number: int,
           kit_sets: dict[tuple, list[str]]) -> None:
    """Append the line of one round. The ledger is never rewritten."""
    data = path.read_bytes() if path.exists() else b""
    if data and not data.endswith(b"\n"):
        raise LedgerError(f"the ledger {path.name} does not end with a line end: it was "
                          "changed by hand; " + RESTORE)
    entry = {"count": data.count(b"\n"), "before": sha256_of(data), "unit": unit,
             "split": split, "round": number, "lines": _lines(kit_sets)}
    with open(path, "ab") as handle:
        handle.write(text_of(entry).encode("ascii"))


def _well_formed(entry: object) -> bool:
    if not isinstance(entry, dict) or set(entry) != FIELDS:
        return False
    if not (isinstance(entry["count"], int) and isinstance(entry["round"], int)
            and isinstance(entry["before"], str) and isinstance(entry["unit"], str)
            and isinstance(entry["split"], str) and isinstance(entry["lines"], list)):
        return False
    return all(isinstance(line, dict) and set(line) == {"key", "kits"}
               and isinstance(line["key"], dict) and set(line["key"]) == set(KEY_FIELDS)
               and isinstance(line["kits"], list)
               and all(isinstance(kit, str) for kit in line["kits"])
               for line in entry["lines"])


def read(path: Path) -> tuple[list[dict], list[str]]:
    """The entries of a ledger, and the problems of its chain and its form."""
    data = path.read_bytes() if path.exists() else b""
    entries: list[dict] = []
    problems: list[str] = []
    if data and not data.endswith(b"\n"):
        problems.append("the ledger does not end with a line end: it was changed by hand")
    offset = 0
    for number, raw in enumerate(data.splitlines(keepends=True), start=1):
        where = f"ledger line {number}"
        try:
            entry = json.loads(raw.decode("ascii"))
        except (UnicodeDecodeError, ValueError):
            entry = None
        if not _well_formed(entry):
            problems.append(f"{where}: not a line of the ledger (ADR-046, decision 8)")
        elif text_of(entry).encode("ascii") != raw:
            problems.append(f"{where}: not in the canonical form (sorted keys, no blanks)")
        else:
            if entry["count"] != number - 1:
                problems.append(f"{where}: `count` is not the number of lines before it")
            if entry["before"] != sha256_of(data[:offset]):
                problems.append(f"{where}: `before` is not the SHA-256 of the lines before "
                                "it (a line before it was changed)")
            entries.append(entry)
        offset += len(raw)
    return entries, problems


def committed(root: Path) -> list[dict]:
    """The round records in the checkout's docs/rounds/<unit>/, by unit and round."""
    found = []
    for path in sorted((root / "docs" / "rounds").glob("*/round-*.json")):
        try:
            record = json.loads(path.read_text(encoding="ascii"))
        except (UnicodeDecodeError, ValueError):
            continue
        if isinstance(record, dict):
            found.append(record)
    return sorted(found, key=lambda record: (str(record.get("unit")),
                                             int(record.get("round") or 0)))


def _split_of(record: dict) -> str:
    return str((record.get("conditions") or {}).get("split"))


def _sets(entry: dict) -> dict[tuple, set[str]]:
    return {_key_of(line["key"]): set(line["kits"]) for line in entry["lines"]}


def overlaps(entries: list[dict], unit: str, split: str, number: int,
             kit_sets: dict[tuple, list[str]] | dict[tuple, set[str]]) -> list[str]:
    """For each line of a round: the earlier rounds of the line, unit and split whose kit
    set shares a kit with the round's without being equal."""
    found = []
    for entry in entries:
        if entry["unit"] != unit or entry["split"] != split or entry["round"] == number:
            continue
        earlier = _sets(entry)
        for key, kits in sorted(kit_sets.items(), key=lambda item: json.dumps(list(item[0]))):
            ours, theirs = set(kits), earlier.get(key)
            if theirs is None or not ours & theirs or ours == theirs:
                continue
            found.append(
                f"round {number:03d} of {unit} ({split}), line {shown(key)}: "
                f"{len(ours & theirs)} of its {len(ours)} kits are in round "
                f"{entry['round']:03d} ({len(theirs)} kits), and the two sets are not equal: "
                "a kit's counts would follow by subtraction (ADR-046, decision 8)")
    return found


def against_committed(entries: list[dict], records: list[dict]) -> list[str]:
    """Each committed round the ledger holds has one line in it, with the same line keys
    and the same number of kits per line."""
    index: dict[tuple, dict] = {}
    found = []
    for entry in entries:
        where = (entry["unit"], entry["split"], entry["round"])
        if where in index:
            found.append(f"round {entry['round']:03d} of {entry['unit']} ({entry['split']}) "
                         "stands twice in the ledger")
        index[where] = entry
    for record in records:
        if not holds(record):
            continue
        split = _split_of(record)
        where = (str(record.get("unit")), split, int(record.get("round") or 0))
        named = f"round {where[2]:03d} of {where[0]} ({split})"
        entry = index.get(where)
        if entry is None:
            found.append(f"the ledger has no line for {named}: " + RESTORE)
            continue
        ours = {_key_of(line): int(line.get("kits") or 0) for line in record.get("lines") or []}
        theirs = {key: len(kits) for key, kits in _sets(entry).items()}
        if ours != theirs:
            found.append(f"the ledger's line for {named} differs from its committed record "
                         "(its line keys or the kits of a line)")
    return found


def holds(record: dict) -> bool:
    """Whether the ledger holds the round of this record (`conditions.kit_sets`)."""
    return (record.get("conditions") or {}).get("kit_sets") == LEDGER


def _inside(root: Path, path: Path) -> str | None:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return None


def before_write(root: Path, path: Path | None, record: dict,
                 kit_sets: dict[tuple, list[str]],
                 records: list[dict]) -> tuple[list[str], str | None]:
    """What refuses a round before its record is written, and a note. A round the ledger
    holds needs it (`--ledger FILE`); a train round and a round of the exam job take none."""
    unit, number, split = str(record["unit"]), int(record["round"]), _split_of(record)
    if not holds(record):
        return [], None
    if path is None:
        return [f"a {split} round needs --ledger FILE, the ledger of kit sets outside every "
                "checkout (ADR-046, decision 8)"], None
    inside = _inside(root, path)
    if inside is not None:
        return [f"the ledger names kit IDs: it lies outside every checkout, not in {inside}"], \
            None
    prior = [other for other in records
             if str(other.get("unit")) == unit and _split_of(other) == split
             and holds(other)]
    if not path.exists() or path.stat().st_size == 0:
        state = "missing" if not path.exists() else "empty"
        if prior:
            return [f"the ledger {path.name} is {state}, and {unit} has {len(prior)} "
                    f"committed {split} round{'s' if len(prior) > 1 else ''}: {RESTORE}"], None
        return [], f"the ledger {path.name} is started with this round"
    entries, problems = read(path)
    problems += against_committed(
        [entry for entry in entries if entry["unit"] == unit and entry["split"] == split],
        prior)
    if any(entry["unit"] == unit and entry["split"] == split and entry["round"] == number
           for entry in entries):
        problems.append(f"round {number:03d} of {unit} ({split}) is in the ledger already")
    problems += overlaps(entries, unit, split, number, kit_sets)
    return problems, None


def check(path: Path, records: list[dict]) -> list[str]:
    """The ledger against the committed records: its chain, a line per committed round it
    holds, and every pair of rounds of a line."""
    entries, problems = read(path)
    problems += against_committed(entries, records)
    for at, entry in enumerate(entries):
        problems += overlaps(entries[:at], entry["unit"], entry["split"], entry["round"],
                             _sets(entry))
    return problems
