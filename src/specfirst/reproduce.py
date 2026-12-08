"""Reproduction kits (real-6, ADR-042): the machine's decisions-to-ADaM step held to a
public reference ADaM that another method made from the same public SDTM.

A kit of tier D holds no document and no table. Its gold is a decision vector over a
frozen catalog and house (`standard`), each record citing the line of the public program
that built the reference (the admiral templates for pharmaverseadam). The check:

    assemble   the pinned files from the fetch cache, every SHA-256 checked
    read       every .rda file of the kit through base R (`specfirst.rda`)
    compile    the decision records over the kit's standard (`score.candidate.Machine`,
               the chain of the scorer: the compiler, yamaa), the datasets that
               `build.compile` names, on the kit's SDTM
    compare    each dataset with the reference by its keys (`KEYS`), record by record
               and variable by variable (`compare`)
    explain    every difference against gold/exceptions.yaml (`explain`): an entry for
               each one, each entry's proof run, no entry without a difference

What is compared. Rows are matched by the keys of the dataset. A variable of both sides
is compared on the matched rows: numbers within 1e-10, text, dates and flags exactly; an
empty text and a missing value are apart (a difference of form the exceptions name). A
datetime of the reference in UTC is compared with our datetime without a zone as the
same wall time: R keeps a datetime as seconds in a zone, admiral writes UTC, and our
datetimes have none (ADR-042). A variable only one side has, and a row only one side
has, is a difference too.

The proofs of gold/exceptions.yaml (the kinds of `PROOFS`). A proof selects records by
conditions over one side's values (`Condition`) and must select exactly the records it
explains, no more and no fewer:

    not_built      a variable of the reference that the build does not have
    not_reference  a variable of the build that the reference does not have
    rows           the rows only the reference (or only the build) has: exactly those
                   the conditions select
    cells          the cells of one variable that differ: exactly those of the rows the
                   conditions select
    blank          every differing cell is an empty text on one side and missing on the
                   other
    relabel        with the map applied to the reference's values, the variable is equal
    input          the reference's value is that of another input's column (`from`,
                   joined by `by`) on every differing row, and ours is not

An entry has a class (`CLASSES`) and, for a gap of the catalog, the record of
standard/BACKLOG.yaml that asks for it (`backlog`). The check says what holds; the
report prints every entry with its count.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from specfirst import kit as kits
from specfirst import rda
from specfirst.machine.compare import kind as storage_kind
from specfirst.paths import build_dir

TOLERANCE = 1e-10
# The keys a reference dataset's records are matched by. A name of `DERIVED` is a key
# made from the row, not a column.
KEYS = {
    "ADSL": ("USUBJID",),
    "ADAE": ("USUBJID", "AESEQ"),
    "ADVS": ("USUBJID", "PARAMCD", "DTYPE", "ATPTN", "_RECORD"),
}


def _record(row: dict) -> object:
    """ADVS: the collected record a row is, by VSSEQ, ADT and VISITNUM. A row that no
    collected record makes (no VSSEQ: an average, a derived parameter) is its date, visit
    number and analysis visit: the template averages by analysis visit and date, and two
    averages may share a date. An end-of-treatment record (DTYPE LOV) is one per subject,
    parameter and timepoint on both sides, whichever record it repeats: it has no record
    part, and the record it repeats is compared as its values (VSSEQ, ADT, VISITNUM, AVAL)
    are (ADR-042, decision 9)."""
    if row.get("DTYPE") == "LOV":
        return None
    names = ("VSSEQ", "ADT", "VISITNUM") if row.get("VSSEQ") is not None else \
        ("VSSEQ", "ADT", "VISITNUM", "AVISIT")
    return "|".join(str(row.get(name)) for name in names)


DERIVED: dict[str, Callable[[dict], object]] = {"_RECORD": _record}
CLASSES = ("catalog_gap", "template_rule", "form", "input", "not_in_reference")
PROOFS = ("not_built", "not_reference", "rows", "cells", "blank", "relabel", "input")
FORMAT = 0

Out = Callable[[str], None]


class ReproduceError(RuntimeError):
    """The kit cannot be read, built or compared."""


# ---- values ----------------------------------------------------------------------------


def _plain(value: object) -> object:
    """A value as the comparison sees it: a date as its ISO text, a datetime as its wall
    time without a zone, every number as a float."""
    import datetime as dt

    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, dt.datetime):
        return value.replace(tzinfo=None).isoformat()
    if isinstance(value, dt.date):
        return value.isoformat()
    return value


def column_kind(table, name: str) -> str:
    """The logical kind of a column; a datetime in UTC is a datetime (see the module)."""
    found = storage_kind(table.schema.field(name).type)
    return "timestamp" if found in ("timestamp", "timestamp in zone UTC") else found


def same(one: object, two: object) -> bool:
    if one is None or two is None:
        return one is None and two is None
    if isinstance(one, float) and isinstance(two, float):
        if one != one or two != two:  # NaN equals only NaN
            return one != one and two != two
        return one == two or abs(one - two) <= TOLERANCE
    return one == two


def rows_of(table, keys: tuple[str, ...]) -> dict[tuple, dict]:
    """The rows of a table by their key; a key twice is refused. A key of `DERIVED` is
    made from the row."""
    missing = [key for key in keys if key not in table.column_names and key not in DERIVED]
    if missing:
        raise ReproduceError(f"no key column {', '.join(missing)}")
    columns = {name: [_plain(v) for v in table.column(name).to_pylist()]
               for name in table.column_names}
    found: dict[tuple, dict] = {}
    for i in range(table.num_rows):
        row = {name: values[i] for name, values in columns.items()}
        key = tuple(DERIVED[name](row) if name in DERIVED and name not in row else row[name]
                    for name in keys)
        if key in found:
            raise ReproduceError(f"the key {keys} = {key} is there twice")
        found[key] = row
    return found


# ---- comparison ------------------------------------------------------------------------


@dataclass
class VariableDiff:
    variable: str
    side: str  # both | reference | built: where the variable is
    cells: int = 0  # cells compared
    differ: list[tuple] = field(default_factory=list)  # keys of the rows that differ
    kinds: tuple[str, str] | None = None  # (reference, built) when they differ


@dataclass
class DatasetDiff:
    dataset: str
    keys: tuple[str, ...]
    rows_reference: int
    rows_built: int
    only_reference: list[tuple] = field(default_factory=list)
    only_built: list[tuple] = field(default_factory=list)
    variables: dict[str, VariableDiff] = field(default_factory=dict)
    reference_rows: dict[tuple, dict] = field(default_factory=dict)
    built_rows: dict[tuple, dict] = field(default_factory=dict)

    @property
    def matched(self) -> int:
        return self.rows_reference - len(self.only_reference)

    def equal_variables(self) -> list[str]:
        return sorted(v.variable for v in self.variables.values()
                      if v.side == "both" and not v.differ)


def working(name: str) -> bool:
    """A working column of ours (`_NAME`): never compared, never listed."""
    return name.startswith("_")


def compare(dataset: str, reference, built, keys: tuple[str, ...] | None = None) -> DatasetDiff:
    keys = keys or KEYS[dataset]
    ours = built.select([name for name in built.column_names if not working(name)])
    ref_rows, our_rows = rows_of(reference, keys), rows_of(ours, keys)
    diff = DatasetDiff(dataset, keys, reference.num_rows, ours.num_rows,
                       reference_rows=ref_rows, built_rows=our_rows)
    diff.only_reference = sorted(set(ref_rows) - set(our_rows), key=_order)
    diff.only_built = sorted(set(our_rows) - set(ref_rows), key=_order)
    matched = sorted(set(ref_rows) & set(our_rows), key=_order)
    names = list(dict.fromkeys([*reference.column_names, *ours.column_names]))
    for name in names:
        if name in keys:
            continue
        if name not in ours.column_names:
            diff.variables[name] = VariableDiff(name, "reference")
            continue
        if name not in reference.column_names:
            diff.variables[name] = VariableDiff(name, "built")
            continue
        found = VariableDiff(name, "both", cells=len(matched))
        kinds = column_kind(reference, name), column_kind(ours, name)
        if kinds[0] != kinds[1] and "null" not in kinds:
            found.kinds = kinds
        for key in matched:
            one, two = ref_rows[key][name], our_rows[key][name]
            if found.kinds is not None and not (one is None and two is None):
                found.differ.append(key)
            elif not same(one, two):
                found.differ.append(key)
        diff.variables[name] = found
    return diff


def _order(key: tuple) -> tuple:
    return tuple((value is None, str(type(value)), value if value is not None else 0)
                 for value in key)


# ---- the exceptions --------------------------------------------------------------------


@dataclass(frozen=True)
class Condition:
    """One test of a row's value: `equals`, `in`, `missing`, `present` or `matches`."""

    column: str
    test: str
    value: object = None

    def holds(self, row: dict) -> bool:
        value = row.get(self.column)
        if self.test == "missing":
            return value is None
        if self.test == "present":
            return value is not None
        if self.test == "equals":
            return same(_plain(self.value), value)
        if self.test == "in":
            return any(same(_plain(item), value) for item in self.value)
        if self.test == "matches":
            return isinstance(value, str) and re.search(str(self.value), value) is not None
        raise ReproduceError(f"condition {self.test!r} is not known")


TESTS = ("equals", "in", "missing", "present", "matches")


def condition(item: object, where: str) -> Condition:
    if not isinstance(item, dict) or "column" not in item:
        raise ReproduceError(f"{where}: a condition names its 'column' and one test")
    tests = [name for name in TESTS if name in item]
    if len(tests) != 1 or set(item) - {"column", *TESTS}:
        raise ReproduceError(f"{where}: a condition has exactly one of {', '.join(TESTS)}")
    test = tests[0]
    if test in ("missing", "present") and item[test] is not True:
        raise ReproduceError(f"{where}: '{test}' takes true")
    if test == "in" and not isinstance(item[test], list):
        raise ReproduceError(f"{where}: 'in' takes a list")
    return Condition(str(item["column"]), test, item[test])


@dataclass(frozen=True)
class Entry:
    dataset: str
    variable: str | None  # None: an entry of rows
    side: str  # reference | built: whose rows the conditions read
    klass: str
    proof: dict
    backlog: str | None
    sources: tuple[str, ...]
    where: str

    @property
    def kind(self) -> str:
        return self.proof["kind"]

    def conditions(self) -> list[Condition]:
        return [condition(item, self.where) for item in self.proof.get("where") or []]


def load_exceptions(path: Path) -> list[Entry]:
    data = yaml.safe_load(path.read_text(encoding="ascii"))
    if not isinstance(data, dict) or data.get("exceptions") != FORMAT:
        raise ReproduceError(f"{path.name}: expected 'exceptions: {FORMAT}'")
    found = []
    for dataset, items in sorted((data.get("adam") or {}).items()):
        for i, item in enumerate(items or []):
            where = f"adam.{dataset}[{i}]"
            if not isinstance(item, dict):
                raise ReproduceError(f"{where}: expected a mapping")
            unknown = set(item) - {"variable", "rows", "class", "proof", "backlog", "sources"}
            if unknown:
                raise ReproduceError(f"{where}: unknown key {', '.join(sorted(unknown))}")
            klass, proof = item.get("class"), item.get("proof")
            if klass not in CLASSES:
                raise ReproduceError(f"{where}: class must be one of {', '.join(CLASSES)}")
            if not isinstance(proof, dict) or proof.get("kind") not in PROOFS:
                raise ReproduceError(f"{where}: proof.kind must be one of {', '.join(PROOFS)}")
            rows = item.get("rows")
            if (item.get("variable") is None) == (rows is None):
                raise ReproduceError(f"{where}: an entry names a 'variable' or 'rows'")
            if rows is not None and rows not in ("reference", "built"):
                raise ReproduceError(f"{where}: 'rows' is reference or built")
            if rows is not None and proof["kind"] != "rows":
                raise ReproduceError(f"{where}: an entry of rows has the proof 'rows'")
            if klass == "catalog_gap" and not item.get("backlog"):
                raise ReproduceError(f"{where}: a gap of the catalog names its backlog record")
            side = rows or proof.get("side", "reference")
            entry = Entry(dataset, item.get("variable"), side, klass, proof,
                          item.get("backlog"), tuple(item.get("sources") or ()), where)
            entry.conditions()  # each condition must parse
            found.append(entry)
    return found


@dataclass
class Explained:
    entry: Entry
    count: int  # cells, rows or 1 for a whole variable
    problems: list[str] = field(default_factory=list)


@dataclass
class Explanation:
    explained: list[Explained] = field(default_factory=list)
    unexplained: list[str] = field(default_factory=list)  # differences no entry explains

    @property
    def problems(self) -> list[str]:
        return self.unexplained + [f"{item.entry.where}: {problem}"
                                   for item in self.explained for problem in item.problems]

    @property
    def ok(self) -> bool:
        return not self.problems


InputTables = dict[str, object]  # name -> Arrow table, for the proof `input`


def _selected(rows: dict[tuple, dict], conditions: list[Condition]) -> set[tuple]:
    return {key for key, row in rows.items() if all(c.holds(row) for c in conditions)}


def _keys_text(keys: set[tuple] | list[tuple], limit: int = 3) -> str:
    shown = sorted(keys, key=_order)[:limit]
    more = len(keys) - len(shown)
    return ", ".join(str(key) for key in shown) + (f" and {more} more" if more > 0 else "")


def _prove(entry: Entry, diff: DatasetDiff, inputs: InputTables) -> Explained:
    kind = entry.kind
    if entry.variable is None:
        rows = diff.reference_rows if entry.side == "reference" else diff.built_rows
        only = set(diff.only_reference if entry.side == "reference" else diff.only_built)
        chosen = _selected({key: rows[key] for key in only}, entry.conditions())
        all_chosen = _selected(rows, entry.conditions())
        found = Explained(entry, len(chosen))
        if not only:
            found.problems.append(f"no row only the {entry.side} has: the entry explains nothing")
        if all_chosen != only:
            missed, more = only - all_chosen, all_chosen - only
            if missed:
                found.problems.append(f"{len(missed)} rows only the {entry.side} has are not "
                                      f"selected: {_keys_text(missed)}")
            if more:
                found.problems.append(f"{len(more)} rows selected are matched rows: "
                                      f"{_keys_text(more)}")
        return found
    variable = diff.variables.get(entry.variable)
    if variable is None:
        return Explained(entry, 0, [f"{diff.dataset} has no variable {entry.variable}"])
    if kind == "not_built":
        ok = variable.side == "reference"
        return Explained(entry, 1, [] if ok else [f"{entry.variable} is built"])
    if kind == "not_reference":
        ok = variable.side == "built"
        return Explained(entry, 1, [] if ok else [f"the reference has {entry.variable}"])
    if variable.side != "both":
        return Explained(entry, 0, [f"{entry.variable} is not on both sides"])
    differ = set(variable.differ)
    found = Explained(entry, len(differ))
    if not differ:
        found.problems.append(f"{entry.variable} does not differ: the entry explains nothing")
        return found
    ref, ours = diff.reference_rows, diff.built_rows
    name = entry.variable
    if kind == "cells":
        rows = ref if entry.side == "reference" else ours
        matched = {key: rows[key] for key in set(ref) & set(ours)}
        chosen = _selected(matched, entry.conditions())
        if chosen != differ:
            missed, more = differ - chosen, chosen - differ
            if missed:
                found.problems.append(f"{len(missed)} differing cells not selected: "
                                      f"{_keys_text(missed)}")
            if more:
                found.problems.append(f"{len(more)} selected cells are equal: {_keys_text(more)}")
    elif kind == "blank":
        bad = {key for key in differ
               if not ({ref[key][name], ours[key][name]} == {"", None})}
        if bad:
            found.problems.append(f"{len(bad)} cells differ by more than an empty text: "
                                  f"{_keys_text(bad)}")
    elif kind == "relabel":
        mapping = entry.proof.get("map")
        if not isinstance(mapping, dict) or not mapping:
            found.problems.append("relabel needs a 'map'")
            return found
        values = sorted(mapping.values(), key=str)
        if len(set(map(str, values))) != len(values):
            found.problems.append("the map gives two values one label: it is not a relabel")
        bad = {key for key in differ
               if not same(_plain(mapping.get(ref[key][name], ref[key][name])), ours[key][name])}
        if bad:
            found.problems.append(f"{len(bad)} cells differ under the map: {_keys_text(bad)}")
        unused = {value for value in mapping
                  if not any(ref[key][name] == value for key in differ)}
        if unused:
            found.problems.append(f"the map names values no differing cell has: "
                                  f"{sorted(map(str, unused))}")
    elif kind == "input":
        found.problems.extend(_input_problems(entry, diff, differ, inputs))
    else:
        found.problems.append(f"the proof {kind} is not one of a variable on both sides")
    return found


def _input_problems(entry: Entry, diff: DatasetDiff, differ: set[tuple],
                    inputs: InputTables) -> list[str]:
    """The reference's value is the other input's on every differing row (and ours is not)."""
    source, by = entry.proof.get("from"), entry.proof.get("by")
    if not isinstance(source, str) or "." not in source or not isinstance(by, list) or not by:
        return ["input needs 'from' (<input>.<column>) and 'by' (the columns to join)"]
    table_name, column = source.split(".", 1)
    table = inputs.get(table_name)
    if table is None or column not in table.column_names:
        return [f"no input column {source}"]
    lookup = rows_of(table.select([*by, column]), tuple(by))
    problems, bad, ours_too = [], set(), set()
    name = entry.variable
    for key in differ:
        row = diff.reference_rows[key]
        found = lookup.get(tuple(row.get(part) for part in by))
        value = None if found is None else found[column]
        if not same(value, row[name]):
            bad.add(key)
        if same(value, diff.built_rows[key][name]):
            ours_too.add(key)
    if bad:
        problems.append(f"{len(bad)} cells of the reference are not {source}: {_keys_text(bad)}")
    if ours_too:
        problems.append(f"{len(ours_too)} of our cells are {source} too: {_keys_text(ours_too)}")
    return problems


def explain(diffs: dict[str, DatasetDiff], entries: list[Entry],
            inputs: InputTables | None = None) -> Explanation:
    """Every difference against the entries: one entry each, each proof held."""
    inputs = inputs or {}
    made = Explanation()
    by_place: dict[tuple, list[Entry]] = {}
    for entry in entries:
        place = (entry.dataset, entry.variable, None if entry.variable else entry.side)
        by_place.setdefault(place, []).append(entry)
    for place, listed in sorted(by_place.items(), key=lambda item: str(item[0])):
        if len(listed) > 1:
            made.unexplained.append(f"{place[0]}.{place[1] or 'rows of ' + str(place[2])}: "
                                    f"{len(listed)} entries, one is allowed")
    for dataset in sorted({entry.dataset for entry in entries} - set(diffs)):
        made.unexplained.append(f"{dataset}: entries for a dataset that is not compared")
    for name, diff in sorted(diffs.items()):
        for side, only in (("reference", diff.only_reference), ("built", diff.only_built)):
            if only and (name, None, side) not in by_place:
                who = "the reference" if side == "reference" else "our build"
                made.unexplained.append(f"{name}: {len(only)} rows only {who} has: "
                                        f"{_keys_text(only)}")
        for variable in diff.variables.values():
            if (variable.side == "both" and not variable.differ):
                continue
            if (name, variable.variable, None) not in by_place:
                if variable.side == "both":
                    kinds = f" (kinds {variable.kinds[0]} and {variable.kinds[1]})" \
                        if variable.kinds else ""
                    made.unexplained.append(
                        f"{name}.{variable.variable}: {len(variable.differ)} of "
                        f"{variable.cells} cells differ{kinds}: {_keys_text(variable.differ)}")
                else:
                    where = "the reference" if variable.side == "reference" else "our build"
                    made.unexplained.append(f"{name}.{variable.variable}: only {where} has it")
    for entry in entries:
        if entry.dataset in diffs:
            made.explained.append(_prove(entry, diffs[entry.dataset], inputs))
    return made


# ---- the kit ---------------------------------------------------------------------------


def work_dir(root: Path, kit_id: str) -> Path:
    return build_dir(root) / "reproduce" / kit_id


def load(root: Path, kit_id: str) -> kits.Kit:
    kit = kits.load_kit(root, kit_id)
    if kit.tier != "D" or not kit.compile:
        raise ReproduceError(f"{kit_id}: not a reproduction kit (tier D with build.compile)")
    return kit


def read_folder(root: Path, kit: kits.Kit, folder: str, work: Path,
                dest: Path | None = None) -> dict[str, object]:
    """Every .rda file the kit lists under `folder`, by its stem, as Arrow tables; from the
    assembled kit in `dest` (build/kits/<kit> unless given)."""
    dest = dest or kits.assembled_dir(root, kit.id)
    found = {}
    for item in sorted(kit.files, key=lambda item: item.path):
        if item.path.startswith(folder + "/") and item.path.endswith(".rda"):
            stem = item.path[len(folder) + 1:-len(".rda")]
            found[stem] = rda.read_one(root, dest / item.path, work / folder)
    return found


def records(root: Path, kit: kits.Kit) -> list[dict]:
    """The kit's decision vector: its records of the catalog, one per decision."""
    found = []
    for name in kit.decisions:
        path = kits.manifest_path(root, kit.id).parent / name
        for line in path.read_text(encoding="ascii").splitlines():
            if line.strip():
                found.append(json.loads(line))
    return found


def vector(found: list[dict]) -> list[dict]:
    """What the compiler takes: id, unit and value of every record with a value."""
    return [{"id": r["id"], "unit": r["unit"], "value": r["value"]} for r in found
            if r.get("value") is not None and not r["id"].startswith("custom:")]


# ---- the gold vector -------------------------------------------------------------------

# The anchor of a citation of a program: a line, or the first and the last line.
_ANCHOR = re.compile(r"^L([1-9][0-9]*)(?:-L([1-9][0-9]*))?$")


def cited_lines(text: str, anchor: str) -> str | None:
    """The lines an anchor L<n> or L<first>-L<last> names, or None when it names none."""
    match = _ANCHOR.match(anchor)
    if not match:
        return None
    first, last = int(match[1]), int(match[2] or match[1])
    lines = text.splitlines()
    if last < first or last > len(lines):
        return None
    return "\n".join(lines[first - 1:last])


def _squeeze(text: str) -> str:
    """Blanks do not count, as in the quote check of machine.decisions."""
    return "".join(str(text).split())


def record_problems(root: Path, kit: kits.Kit, found: list[dict], folder: Path) -> list[str]:
    """Why the gold vector is not one a reproduction kit may hold.

    Every record fits the record schema of the kit's catalog, its statement is the
    rendering of its value, its value an alternative of the entry and, when `default`,
    the house's default (machine.decisions.catalog_problems). A decision is answered once.
    A citation of a program of the kit names a line or a range of lines, and its quote
    stands in those lines (blanks do not count); with a SHA-256, it is the pinned one. A
    citation of the house quotes its STANDARD.md. A stated record cites a program.
    """
    from specfirst.compile import catalog as catalogs
    from specfirst.compile import house as houses
    from specfirst.compile import records as schema
    from specfirst.machine import decisions as held

    catalog = catalogs.load(catalogs.default_dir(root, kit.standard[0]))
    house = houses.load(houses.default_dir(root, kit.standard[1]))
    documents = {doc.id: doc.file for doc in kit.documents}
    pinned = {entry.path: entry.sha256 for entry in kit.files}
    quotes = held.kit_quotes(root, kit, folder)
    texts: dict[str, str] = {}
    problems: list[str] = []
    seen: set[tuple[str, str]] = set()
    for record in found:
        name = f"{record.get('id')} ({record.get('unit')})"
        key = (str(record.get("id")), str(record.get("unit")))
        if key in seen:
            problems.append(f"{name}: answered twice")
        seen.add(key)
        problems += [f"{name}: {problem}" for problem in schema.problems(catalog, record, root)]
        if record.get("value") is not None:
            problems += held.catalog_problems(record, catalog, house)
        cited_programs = 0
        for citation in record.get("citations") or []:
            doc, anchor, quote = citation.get("doc"), citation.get("anchor"), citation.get("quote")
            if doc == held.HOUSE_DOCUMENT:
                if not quotes.found(doc, str(quote)):
                    problems.append(f"{name}: the quote {quote!r} is not in the house's "
                                    "STANDARD.md")
                continue
            if doc not in documents:
                problems.append(f"{name}: the citation names {doc!r}, no document of the kit")
                continue
            cited_programs += 1
            path = documents[doc]
            if citation.get("sha256") not in (None, pinned.get(path)):
                problems.append(f"{name}: the citation of {doc} has a SHA-256 that is not the "
                                "pinned one")
            if path not in texts:
                texts[path] = (folder / path).read_text(encoding="utf-8")
            lines = cited_lines(texts[path], str(anchor))
            if lines is None:
                problems.append(f"{name}: the anchor {anchor!r} of {doc} names no lines "
                                "(L<n> or L<first>-L<last>)")
            elif not _squeeze(quote) or _squeeze(quote) not in _squeeze(lines):
                problems.append(f"{name}: the quote {quote!r} is not in {doc} {anchor}")
        if record.get("status") == "stated" and not cited_programs:
            problems.append(f"{name}: stated, and cites no program of the kit")
    return problems


# ---- the build -------------------------------------------------------------------------


def build(root: Path, kit: kits.Kit, found: list[dict], sdtm: dict[str, object],
          machine=None):
    """The datasets of `build.compile`, compiled from the records over the kit's standard
    and run on its SDTM by the chain of the scorer (score.candidate.Machine). A machine
    that is given builds the same vector on the same data once (tests/reproduce)."""
    from specfirst.score import candidate

    machine = machine or candidate.Machine(root, datasets=kit.compile, pair=kit.standard)
    made = machine.build(vector(found), candidate.Data(f"{kit.id}/sdtm", sdtm=sdtm), arms=[])
    if not made.ok:
        raise ReproduceError(f"the build failed: {made.failure}")
    missing = [name for name in kit.compile if name not in made.adam]
    if missing:
        raise ReproduceError(f"the build made no {', '.join(missing)}")
    return made


def pending_problems(found: list[dict], pending: dict[str, tuple]) -> list[str]:
    """An ADaM element the build leaves out waits for a record that does not apply; any
    other is a decision the gold vector lacks."""
    allowed = {(r["id"], r["unit"]) for r in found if r.get("status") == "not_applicable"}
    problems = []
    for element, keys in sorted(pending.items()):
        if element.startswith("adam:") and not set(map(tuple, keys)) <= allowed:
            waits = ", ".join(f"{k[0]} ({k[1]})" for k in keys if tuple(k) not in allowed)
            problems.append(f"{element} is left out: it waits for {waits}")
    return problems


# ---- the run ---------------------------------------------------------------------------


@dataclass
class Outcome:
    kit: str
    records: int = 0
    record_problems: list[str] = field(default_factory=list)
    pending: dict[str, tuple] = field(default_factory=dict)
    pending_problems: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    diffs: dict[str, DatasetDiff] = field(default_factory=dict)
    explanation: Explanation = field(default_factory=Explanation)
    backlog_problems: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not (self.record_problems or self.pending_problems or self.explanation.problems
                    or self.backlog_problems)


def backlog_problems(root: Path, entries: list[Entry]) -> list[str]:
    """Every backlog record an entry names is a record of standard/BACKLOG.yaml."""
    from specfirst.compile import backlog

    try:
        known = {str(record.get("id")) for record in backlog.load(root)}
    except (OSError, yaml.YAMLError) as error:
        return [f"{backlog.FILE}: {error}"]
    return [f"{entry.where}: the backlog record {entry.backlog} is not in {backlog.FILE}"
            for entry in entries if entry.backlog and entry.backlog not in known]


def reference_name(dataset: str) -> str:
    """The file stem of a reference dataset: adsl.rda holds ADSL."""
    return dataset.lower()


def check(root: Path, kit: kits.Kit, folder: Path, sdtm: dict[str, object],
          reference: dict[str, object], entries: list[Entry] | None = None,
          found: list[dict] | None = None, machine=None) -> Outcome:
    """Build the kit's datasets on `sdtm` and hold them to `reference` (stem -> table).
    `entries` and `found` (the decision records) default to the kit's own files."""
    found = records(root, kit) if found is None else found
    outcome = Outcome(kit.id, records=len(found))
    outcome.record_problems = record_problems(root, kit, found, folder)
    made = build(root, kit, found, sdtm, machine)
    outcome.pending = dict(made.pending)
    outcome.pending_problems = pending_problems(found, made.pending)
    outcome.warnings = list(made.warnings)
    for name in kit.compile:
        table = reference.get(reference_name(name))
        if table is None:
            raise ReproduceError(f"the kit has no reference {reference_name(name)}.rda")
        outcome.diffs[name] = compare(name, table, made.adam[name])
    if entries is None:
        entries = load_exceptions(folder / kit.exceptions) if kit.exceptions else []
    outcome.explanation = explain(outcome.diffs, entries, {**sdtm, **reference})
    outcome.backlog_problems = backlog_problems(root, entries)
    return outcome


def run(root: Path, kit_id: str, out: Out = print) -> int:
    """`specfirst reproduce <kit>`: assemble, read, build, compare, explain, report."""
    import shutil

    try:
        kit = load(root, kit_id)
    except (kits.KitError, ReproduceError) as error:
        out(f"reproduce {kit_id}: {error}")
        return 1
    folder = kits.assembled_dir(root, kit.id)
    problems = kits.assemble(root, kit, folder)
    if problems:
        for problem in problems:
            out(f"reproduce {kit_id}: {problem}")
        out(f"reproduce {kit_id}: NOT assembled ({len(problems)} problems)")
        return 1
    work = work_dir(root, kit.id)
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    try:
        sdtm = read_folder(root, kit, kit.sdtm, work)
        reference = read_folder(root, kit, kit.reference, work)
        outcome = check(root, kit, folder, sdtm, reference)
    except (rda.RdaError, ReproduceError, OSError, yaml.YAMLError) as error:
        out(f"reproduce {kit_id}: {error}")
        return 1
    lines = report_lines(outcome)
    for line in lines:
        out(line)
    (work / "report.txt").write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    (work / "report.json").write_text(json.dumps(report_data(outcome), indent=1, sort_keys=True)
                                      + "\n", encoding="ascii", newline="\n")
    return 0 if outcome.ok else 1


# ---- the report ------------------------------------------------------------------------


def report_data(outcome: Outcome) -> dict:
    """What the report says, as data: per dataset its counts and its variables by state,
    per entry its count and whether its proof holds."""
    datasets = {}
    for name, diff in sorted(outcome.diffs.items()):
        states: dict[str, list[str]] = {"equal": [], "differ": [], "not_built": [],
                                        "not_in_reference": []}
        for variable in diff.variables.values():
            if variable.side == "reference":
                states["not_built"].append(variable.variable)
            elif variable.side == "built":
                states["not_in_reference"].append(variable.variable)
            elif variable.differ:
                states["differ"].append(variable.variable)
            else:
                states["equal"].append(variable.variable)
        datasets[name] = {
            "keys": list(diff.keys), "rows_reference": diff.rows_reference,
            "rows_built": diff.rows_built, "matched": diff.matched,
            "only_reference": len(diff.only_reference), "only_built": len(diff.only_built),
            "variables": {state: sorted(names) for state, names in states.items()},
            "cells_differ": {v.variable: len(v.differ) for v in diff.variables.values()
                             if v.differ},
        }
    entries = [{"dataset": item.entry.dataset,
                "variable": item.entry.variable or f"rows of {item.entry.side}",
                "class": item.entry.klass, "proof": item.entry.kind, "count": item.count,
                "backlog": item.entry.backlog, "holds": not item.problems,
                "problems": item.problems} for item in outcome.explanation.explained]
    return {"kit": outcome.kit, "records": outcome.records, "ok": outcome.ok,
            "record_problems": outcome.record_problems,
            "backlog_problems": outcome.backlog_problems,
            "pending": {k: [list(key) for key in v] for k, v in sorted(outcome.pending.items())},
            "pending_problems": outcome.pending_problems, "warnings": outcome.warnings,
            "datasets": datasets, "entries": entries,
            "unexplained": outcome.explanation.unexplained}


def report_lines(outcome: Outcome) -> list[str]:
    data = report_data(outcome)
    lines = [f"reproduce {outcome.kit}: {outcome.records} decision records, "
             f"{len(outcome.record_problems)} problems"]
    lines += [f"  record: {problem}" for problem in outcome.record_problems]
    left = sorted(k for k in outcome.pending if k.startswith("adam:"))
    lines.append(f"left out (a record that does not apply): {len(left)} elements"
                 + (f": {', '.join(left)}" if left else ""))
    lines += [f"  pending: {problem}" for problem in outcome.pending_problems]
    lines += [f"BACKLOG {problem}" for problem in outcome.backlog_problems]
    for name, made in data["datasets"].items():
        states = made["variables"]
        lines.append(
            f"{name}: rows {made['rows_reference']} reference, {made['rows_built']} built, "
            f"{made['matched']} matched ({made['only_reference']} only in the reference, "
            f"{made['only_built']} only built); variables {len(states['equal'])} equal, "
            f"{len(states['differ'])} differ, {len(states['not_built'])} not built, "
            f"{len(states['not_in_reference'])} not in the reference")
        lines.append(f"  equal: {' '.join(states['equal'])}")
        for variable in states["differ"]:
            lines.append(f"  differ: {variable} in {made['cells_differ'][variable]} of "
                         f"{made['matched']} rows")
    by_class: dict[str, int] = {}
    for item in data["entries"]:
        by_class[item["class"]] = by_class.get(item["class"], 0) + 1
        said = "holds" if item["holds"] else "FAILS: " + "; ".join(item["problems"])
        backlog = f" [{item['backlog']}]" if item["backlog"] else ""
        lines.append(f"exception {item['dataset']}.{item['variable']}: {item['class']}, "
                     f"{item['proof']}, {item['count']}{backlog}: {said}")
    lines.append("exceptions by class: " + (", ".join(f"{k} {v}" for k, v in
                                                       sorted(by_class.items())) or "none"))
    lines += [f"UNEXPLAINED {line}" for line in outcome.explanation.unexplained]
    lines.append(f"reproduce {outcome.kit}: {'PASS' if outcome.ok else 'FAIL'} "
                 f"({len(outcome.explanation.unexplained)} unexplained, "
                 f"{sum(1 for i in data['entries'] if not i['holds'])} proofs failed, "
                 f"{len(outcome.record_problems)} record problems, "
                 f"{len(outcome.pending_problems)} left out)")
    return lines
