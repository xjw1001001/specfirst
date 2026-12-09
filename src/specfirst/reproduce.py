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
conditions over one side's values (`Condition`) and, with `absent`, by what the other
side lacks: the rows whose values of `by` no row of the other side meeting its
conditions has (a record the reference does not make because it has no record of the
kind it takes). Its share is what it selects of the difference:

    not_built      a variable of the reference that the build does not have
    not_reference  a variable of the build that the reference does not have
    rows           rows only the reference (or only the build) has: the conditions
                   select no matched row
    cells          cells of one variable that differ: the conditions select no equal cell
    blank          every cell of its share is an empty text on one side and missing on
                   the other
    relabel        on every matched row it selects, and on every matched row whose
                   reference value the map names, selected or not, the map applied to the
                   reference's value gives ours; the map, with the values it does not
                   name left as they are, gives no two values one label. It reads the
                   reference's side
    input          on every cell of its share the reference's value is that of another
                   input's column (`from`, joined by `by`), and ours is not
    follows        the cell is a copy: on each side, its value is that of the one other
                   row of the same side that has the row's values of `of.by` (which name
                   the subject, the dataset's first key) and of the variable `cause` and
                   meets the conditions `of.where` (the record the cause names). `of`
                   reads keys of the dataset only, and finds without the cause several
                   records, of which the cause picks one. The cell of that record is
                   equal on both sides, or an entry that is not `follows` explains it,
                   or the row is one only that side has: records that copy each other,
                   all changed, hold nothing.
                   Every cell of its share is on a row where the cause differs too, and
                   the cause's cell there is explained by an entry of the same class and
                   backlog that is not `follows`, directly or through a chain of them (a
                   loop grounds nothing): AVAL of an end-of-treatment record, the value
                   of the record its VSSEQ names, where that record is another than the
                   reference's

Several entries may share one place (the rows one side has, or the differing cells of a
variable), each with its own class: every row or cell of the place is in the share of
exactly one entry, and every entry has a share. An entry alone at its place explains all
of it. A variable one side lacks has one entry. An entry may name a list of `variables`,
one entry each. A condition names a column of the side it reads.

Our values. A proof reads the reference's side; where it leaves ours open (`PINNED`: the
cells of `cells` and `input`, a variable only we have, rows only we have) the entry pins
them: `ours` is the digest of our values in its share (`digest`: each value with its
kind, and the kind of the column), and a change of our build there fails the entry. A
pin holds our values to those of the build the entry was written on, whose values the
comment of the entry states; it does not show that they are right. A blank or a relabel
fixes ours by the reference's value; a `follows` holds ours to the value of the record
its cause names, as it holds the reference's.

An entry has a class (`CLASSES`) and, for a gap of the catalog, the record of
standard/BACKLOG.yaml that asks for it (`backlog`). The check says what holds; the
report prints every entry with its count.
"""

from __future__ import annotations

import hashlib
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
PROOFS = ("not_built", "not_reference", "rows", "cells", "blank", "relabel", "input",
          "follows")
# The proofs whose entries may share a place.
SHARED = ("rows", "cells", "blank", "relabel", "input", "follows")
# The proofs that leave our values open: their entries pin them (`ours`), as do entries
# of the rows only our build has. A `follows` holds ours to the record its cause names.
PINNED = ("cells", "input", "not_reference")
_PIN = re.compile(r"^sha256:[0-9a-f]{16}$")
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


def _canon(value: object) -> object:
    """A value for a digest, with its kind: a number ("n") to 12 significant digits (the
    comparison's tolerance is far below; NaN and the infinities by name), a text ("s"),
    a flag ("b"); a missing value is null. A value of another type is refused by name."""
    if value is None:
        return None
    if isinstance(value, bool):
        return ["b", value]
    if isinstance(value, int | float):
        return ["n", format(float(value), ".12g")]
    if isinstance(value, str):
        return ["s", value]
    raise ReproduceError(f"a value of type {type(value).__name__} has no digest: {value!r}")


def digest(items: object) -> str:
    """The pin of values: the first 16 hex digits of the SHA-256 of their JSON."""
    text = json.dumps(items, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(text.encode("ascii")).hexdigest()[:16]


def rows_digest(rows: dict[tuple, dict], keys, kinds: dict[str, str]) -> str:
    """The digest of whole rows, by their keys in order, with the kind of each column."""
    return digest({"kinds": kinds,
                   "rows": [[[_canon(part) for part in key],
                             {name: _canon(value) for name, value in rows[key].items()}]
                            for key in sorted(keys, key=_order)]})


def cells_digest(rows: dict[tuple, dict], keys, name: str, kind: str) -> str:
    """The digest of one variable's values on the rows of `keys`, in order, with the kind
    of its column."""
    return digest({"kind": kind,
                   "cells": [[[_canon(part) for part in key], _canon(rows[key].get(name))]
                             for key in sorted(keys, key=_order)]})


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
    reference_columns: tuple[str, ...] = ()
    built_columns: tuple[str, ...] = ()
    built_kinds: dict[str, str] = field(default_factory=dict)  # the kind of each column
    built_sha256: str = ""  # the digest of every row we built (P1 compares it)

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
    built_kinds = {name: column_kind(ours, name) for name in ours.column_names}
    diff = DatasetDiff(dataset, keys, reference.num_rows, ours.num_rows,
                       reference_rows=ref_rows, built_rows=our_rows,
                       reference_columns=tuple(reference.column_names),
                       built_columns=tuple(ours.column_names), built_kinds=built_kinds,
                       built_sha256=rows_digest(our_rows, our_rows, built_kinds))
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
    ours: str | None = None  # the pin of our values in its share

    @property
    def kind(self) -> str:
        return self.proof["kind"]

    @property
    def pins(self) -> bool:
        """Whether its proof leaves our values open, so that the entry pins them."""
        return self.kind in PINNED or (self.variable is None and self.side == "built")

    def conditions(self) -> list[Condition]:
        return [condition(item, self.where) for item in self.proof.get("where") or []]

    def absent(self) -> tuple[tuple[str, ...], list[Condition]] | None:
        """`absent`: the columns of `by` and the conditions on the other side's rows."""
        found = self.proof.get("absent")
        if found is None:
            return None
        return (tuple(found["by"]),
                [condition(item, self.where) for item in found.get("where") or []])

    def of(self) -> tuple[tuple[str, ...], list[Condition]]:
        """A `follows`: the columns `by` its record shares with the row, and the
        conditions `where` that record meets."""
        found = self.proof["of"]
        return (tuple(found["by"]),
                [condition(item, self.where) for item in found.get("where") or []])

    @property
    def place(self) -> tuple:
        return (self.dataset, self.variable, None if self.variable else self.side)


def _names(item: dict) -> list[str] | None:
    """The variables of an entry: its `variable`, or each of its list `variables`; None
    for an entry of rows. A malformed entry is refused."""
    given = [key for key in ("variable", "variables", "rows") if item.get(key) is not None]
    names = item.get("variables")
    if len(given) != 1 or (names is not None and not (
            isinstance(names, list) and names and all(isinstance(n, str) for n in names))):
        raise ReproduceError("an entry names a 'variable', a list 'variables' or 'rows'")
    if item.get("rows") is not None:
        return None
    return names or [item["variable"]]


def _proof_problem(proof: dict) -> str | None:
    if proof["kind"] == "follows":
        if not isinstance(proof.get("cause"), str):
            return "follows names its 'cause', a variable of both sides"
        found = proof.get("of")
        if not (isinstance(found, dict) and not set(found) - {"by", "where"}
                and isinstance(found.get("by"), list) and found["by"]
                and all(isinstance(name, str) for name in found["by"])):
            return ("follows names 'of': 'by', the columns the record its cause names shares "
                    "with the row, and 'where', the conditions that record meets")
    if proof["kind"] == "relabel" and proof.get("side", "reference") != "reference":
        return "a relabel reads the reference's value: its side is the reference"
    absent = proof.get("absent")
    if absent is not None and not (
            isinstance(absent, dict) and not set(absent) - {"by", "where"}
            and isinstance(absent.get("by"), list) and absent["by"]):
        return "absent names 'by' (columns of both sides) and 'where' (conditions)"
    return None


def _pins(item: dict, names: list[str] | None, where: str) -> dict[str | None, str]:
    """The pins of an entry's `ours`: one text, or for a list `variables` one per name."""
    ours = item.get("ours")
    if ours is None:
        return {}
    if item.get("variables") is not None:
        if not isinstance(ours, dict) or set(ours) - set(names or []):
            raise ReproduceError(f"{where}: 'ours' of a list of variables maps some of them "
                                 "to their pins")
        found = {str(name): pin for name, pin in ours.items()}
    else:
        found = {(names or [None])[0]: ours}
    for pin in found.values():
        if not isinstance(pin, str) or not _PIN.match(pin):
            raise ReproduceError(f"{where}: a pin is 'sha256:' and 16 hex digits")
    return found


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
            unknown = set(item) - {"variable", "variables", "rows", "class", "proof",
                                   "backlog", "sources", "ours"}
            if unknown:
                raise ReproduceError(f"{where}: unknown key {', '.join(sorted(unknown))}")
            klass, proof = item.get("class"), item.get("proof")
            if klass not in CLASSES:
                raise ReproduceError(f"{where}: class must be one of {', '.join(CLASSES)}")
            if not isinstance(proof, dict) or proof.get("kind") not in PROOFS:
                raise ReproduceError(f"{where}: proof.kind must be one of {', '.join(PROOFS)}")
            try:
                names = _names(item)
            except ReproduceError as error:
                raise ReproduceError(f"{where}: {error}") from None
            rows = item.get("rows")
            if rows is not None and rows not in ("reference", "built"):
                raise ReproduceError(f"{where}: 'rows' is reference or built")
            if rows is not None and proof["kind"] != "rows":
                raise ReproduceError(f"{where}: an entry of rows has the proof 'rows'")
            if klass == "catalog_gap" and not item.get("backlog"):
                raise ReproduceError(f"{where}: a gap of the catalog names its backlog record")
            problem = _proof_problem(proof)
            if problem:
                raise ReproduceError(f"{where}: {problem}")
            if proof.get("side") not in (None, "reference", "built") or (
                    rows is not None and proof.get("side") not in (None, rows)):
                raise ReproduceError(f"{where}: proof.side is reference or built (for rows, "
                                     "the side of 'rows')")
            side = rows or proof.get("side", "reference")
            pins = _pins(item, names, where)
            for name in names or [None]:
                entry = Entry(dataset, name, side, klass, proof, item.get("backlog"),
                              tuple(item.get("sources") or ()),
                              f"{where}.{name}" if item.get("variables") else where,
                              pins.get(name))
                if entry.ours is not None and not entry.pins:
                    raise ReproduceError(f"{where}: 'ours' pins our values where the proof "
                                         f"leaves them open ({', '.join(PINNED)}, rows only "
                                         "we have)")
                entry.conditions()  # each condition must parse
                entry.absent()
                if entry.kind == "follows":
                    entry.of()
                    if dataset in KEYS:
                        problem = _of_problem(entry, KEYS[dataset])
                        if problem:
                            raise ReproduceError(f"{where}: {problem}")
                found.append(entry)
    return found


@dataclass
class Explained:
    entry: Entry
    count: int  # cells, rows or 1 for a whole variable
    problems: list[str] = field(default_factory=list)
    share: set[tuple] = field(default_factory=set)  # the keys it explains
    ours: str | None = None  # the digest of our values in its share, for an entry that pins
    # A `follows`: on each side, the row each cell of its share copies.
    named: dict[str, dict[tuple, tuple]] = field(default_factory=dict)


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


def _select(entry: Entry, rows: dict[tuple, dict], other: dict[tuple, dict]) -> set[tuple]:
    """The keys of `rows` the entry's conditions select; with `absent`, only those whose
    values of `by` no row of the other side meeting its conditions has."""
    chosen = _selected(rows, entry.conditions())
    absent = entry.absent()
    if absent is None:
        return chosen
    by, where = absent
    present = {tuple(row.get(name) for name in by) for row in other.values()
               if all(c.holds(row) for c in where)}
    return {key for key in chosen if tuple(rows[key].get(name) for name in by) not in present}


def _sides(entry: Entry, diff: DatasetDiff) -> tuple[dict[tuple, dict], dict[tuple, dict]]:
    """The rows the entry's conditions read, and the other side's."""
    if entry.side == "reference":
        return diff.reference_rows, diff.built_rows
    return diff.built_rows, diff.reference_rows


def _prove(entry: Entry, diff: DatasetDiff, inputs: InputTables, alone: bool = True) \
        -> Explained:
    """The entry's share of its place and the problems of its proof. An entry `alone`
    at its place must select all of it; entries that share a place are held to cover it
    together (`_shared_problems`)."""
    kind = entry.kind
    columns = _column_problems(entry, diff)
    if columns:
        return Explained(entry, 0, columns)
    rows, other = _sides(entry, diff)
    if entry.variable is None:
        only = set(diff.only_reference if entry.side == "reference" else diff.only_built)
        chosen = _select(entry, rows, other)
        found = Explained(entry, len(chosen & only), share=chosen & only)
        if not only:
            found.problems.append(f"no row only the {entry.side} has: the entry explains nothing")
            return found
        missed, more = only - chosen, chosen - only
        if alone and missed:
            found.problems.append(f"{len(missed)} rows only the {entry.side} has are not "
                                  f"selected: {_keys_text(missed)}")
        if more:
            found.problems.append(f"{len(more)} rows selected are matched rows: "
                                  f"{_keys_text(more)}")
        if not alone and not found.share:
            found.problems.append(f"it selects none of the {len(only)} rows only the "
                                  f"{entry.side} has: the entry explains nothing")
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
    if not differ:
        return Explained(entry, 0, [f"{entry.variable} does not differ: the entry explains "
                                    "nothing"])
    ref, ours = diff.reference_rows, diff.built_rows
    selected = _select(entry, {key: rows[key] for key in set(ref) & set(ours)}, other)
    share = selected & differ
    found = Explained(entry, len(share), share=share)
    narrowed = bool(entry.proof.get("where") or entry.proof.get("absent"))
    if alone and (kind == "cells" or narrowed) and differ - selected:
        found.problems.append(f"{len(differ - selected)} differing cells not selected: "
                              f"{_keys_text(differ - selected)}")
    if kind == "cells" and selected - differ:
        found.problems.append(f"{len(selected - differ)} selected cells are equal: "
                              f"{_keys_text(selected - differ)}")
    if not alone and not share:
        found.problems.append(f"it selects none of the {len(differ)} differing cells: the "
                              "entry explains nothing")
    name = entry.variable
    if kind == "cells":
        pass
    elif kind == "blank":
        bad = {key for key in share
               if not ({ref[key][name], ours[key][name]} == {"", None})}
        if bad:
            found.problems.append(f"{len(bad)} cells differ by more than an empty text: "
                                  f"{_keys_text(bad)}")
    elif kind == "relabel":
        matched = set(ref) & set(ours)
        found.problems.extend(_relabel_problems(entry, ref, ours, matched, selected, share))
    elif kind == "input":
        found.problems.extend(_input_problems(entry, diff, share, inputs))
    elif kind == "follows":
        found.problems.extend(_follows_problems(entry, diff, share, found.named))
    else:
        found.problems.append(f"the proof {kind} is not one of a variable on both sides")
    return found


def _of_problem(entry: Entry, keys: tuple[str, ...]) -> str | None:
    """`of` of a `follows` reads keys of the dataset only, the subject (its first key)
    among `by`: the record copied is one of the row's own subject, picked by keys and the
    cause, never by a value that may differ (reviews F7, F8)."""
    by, where = entry.of()
    if entry.variable in (entry.proof["cause"], *by, *(c.column for c in where)):
        return f"the record of a follows is found by {entry.variable} itself"
    if keys[0] not in by:
        return (f"'of.by' leaves out {keys[0]}: a follows copies a record of the row's own "
                "subject")
    read = [n for n in (*by, *(c.column for c in where)) if n not in keys]
    if read:
        return (f"'of' reads {', '.join(dict.fromkeys(read))}, not a key of "
                f"{entry.dataset}: the record copied is picked by keys and the cause")
    return None


def _follows_problems(entry: Entry, diff: DatasetDiff, share: set[tuple],
                      named: dict[str, dict[tuple, tuple]]) -> list[str]:
    """On each side, every cell of the share is the value of the one other row that has
    the row's values of `of.by` and of the cause and meets `of.where`, among several that
    `of` alone finds (the cause picks it); `of` reads keys only; the cause differs on each
    row of the share. The rows found go into `named`, by side, for `_copy_problems`."""
    problem = _proof_problem(entry.proof)
    if problem:
        return [problem]
    name, cause_name = entry.variable, entry.proof["cause"]
    by, where = entry.of()
    cause = diff.variables.get(cause_name)
    if cause is None or cause.side != "both":
        return [f"the cause {cause_name} is not a variable of both sides"]
    problem = _of_problem(entry, diff.keys)
    if problem:
        return [problem]
    problems = []
    bad = share - set(cause.differ)
    if bad:
        problems.append(f"{len(bad)} cells differ where {cause_name} does not: "
                        f"{_keys_text(bad)}")
    columns = set(diff.reference_columns) & set(diff.built_columns)
    lost = [n for n in (*by, *(c.column for c in where)) if n not in columns]
    if lost:
        return [*problems, f"'of' names {', '.join(lost)}, not a column of both sides"]
    link = (*by, cause_name)
    for side, rows in (("reference", diff.reference_rows), ("built", diff.built_rows)):
        records: dict[tuple, list[tuple]] = {}
        alone: dict[tuple, set[tuple]] = {}  # the records `of` finds without the cause
        for key, row in rows.items():
            if row.get(cause_name) is not None and all(c.holds(row) for c in where):
                records.setdefault(tuple(row.get(n) for n in link), []).append(key)
                alone.setdefault(tuple(row.get(n) for n in by), set()).add(key)
        none, several, other, unpicked = set(), set(), set(), set()
        copies = named.setdefault(side, {})
        for key in share:
            row = rows[key]
            found = [k for k in records.get(tuple(row.get(n) for n in link), []) if k != key]
            if len(alone.get(tuple(row.get(n) for n in by), set()) - {key}) < 2:
                unpicked.add(key)
            if not found:
                none.add(key)
            elif len(found) > 1:
                several.add(key)
            else:
                copies[key] = found[0]
                if not same(row.get(name), rows[found[0]].get(name)):
                    other.add(key)
        who = "the reference" if side == "reference" else "our build"
        if unpicked:
            problems.append(f"{len(unpicked)} cells of {who} find their record by 'of' alone, "
                            f"not by {cause_name}: {_keys_text(unpicked)}")
        if none:
            problems.append(f"{len(none)} cells of {who} name no other record by "
                            f"{cause_name} and {', '.join(by)}: {_keys_text(none)}")
        if several:
            problems.append(f"{len(several)} cells of {who} name several records by "
                            f"{cause_name} and {', '.join(by)}: {_keys_text(several)}")
        if other:
            problems.append(f"{len(other)} cells of {who} are not the {name} of the record "
                            f"their {cause_name} names: {_keys_text(other)}")
    return problems


def _relabel_problems(entry: Entry, ref: dict[tuple, dict], ours: dict[tuple, dict],
                      matched: set[tuple], selected: set[tuple], share: set[tuple]) \
        -> list[str]:
    """The map gives ours on every selected matched row, equal or not, and on every
    matched row whose reference value it names, selected or not; with the values it does
    not name left as they are, it gives no two values one label (values compared as the
    comparison sees them: 4 and 4.0 are one)."""
    mapping, name = entry.proof.get("map"), entry.variable
    if entry.side != "reference":
        return ["a relabel reads the reference's value: its side is the reference"]
    if not isinstance(mapping, dict) or not mapping:
        return ["relabel needs a 'map'"]
    plain = {_plain(key): _plain(value) for key, value in mapping.items()}
    written = {_plain(key): key for key in mapping}
    problems = []
    if len(plain) != len(mapping):
        problems.append("the map names a value twice")

    def mapped(value: object) -> object:
        return plain.get(value, value)

    labels: dict[object, set] = {}
    for value in {ref[key][name] for key in selected} | set(plain):
        labels.setdefault(mapped(value), set()).add(value)
    if any(len(values) > 1 for values in labels.values()):
        problems.append("the map gives two values one label: it is not a relabel")
    held = selected | {key for key in matched if ref[key][name] in plain}
    bad = {key for key in held if not same(mapped(ref[key][name]), ours[key][name])}
    if bad:
        problems.append(f"{len(bad)} cells differ under the map, selected or of a value it "
                        f"names: {_keys_text(bad)}")
    unused = set(plain) - {ref[key][name] for key in share}
    if unused:
        problems.append(f"the map names values no differing cell has: "
                        f"{sorted(str(written[value]) for value in unused)}")
    return problems


def _column_problems(entry: Entry, diff: DatasetDiff) -> list[str]:
    """A condition names a column of the side it reads; `absent` reads `by` on both sides
    and its conditions on the other."""
    if entry.side == "reference":
        own, other, who = diff.reference_columns, diff.built_columns, "the reference"
    else:
        own, other, who = diff.built_columns, diff.reference_columns, "our build"
    problems = [f"a condition names {c.column}, no column of {who}"
                for c in entry.conditions() if c.column not in own]
    absent = entry.absent()
    if absent is not None:
        by, where = absent
        problems += [f"absent's 'by' names {name}, not a column of both sides"
                     for name in by if name not in own or name not in other]
        problems += [f"absent's condition names {c.column}, no column of the other side"
                     for c in where if c.column not in other]
    return problems


def _pin(entry: Entry, diff: DatasetDiff, found: Explained) -> None:
    """Our values in the entry's share against its pin (`ours`)."""
    rows = diff.built_rows
    kinds = diff.built_kinds
    if entry.variable is None:
        made, what = rows_digest(rows, found.share, kinds), f"{len(found.share)} rows"
    elif entry.variable not in diff.built_columns:
        return
    elif entry.kind == "not_reference":
        made = cells_digest(rows, rows, entry.variable, kinds[entry.variable])
        what = f"{len(rows)} cells"
    else:
        made = cells_digest(rows, found.share, entry.variable, kinds[entry.variable])
        what = f"{len(found.share)} cells"
    found.ours = made
    if entry.ours is None:
        found.problems.append(f"our values in its {what} are not pinned (ours: {made})")
    elif entry.ours != made:
        found.problems.append(f"our values in its {what} are not those pinned: {made}, "
                              f"pinned {entry.ours}")


def _grounded(by_variable: dict[tuple, list[Explained]], dataset: str, variable: str,
              seen: frozenset, reason: tuple) -> set[tuple]:
    """The differing cells of a variable that an entry other than `follows` of the class
    and backlog `reason` explains, or a `follows` of them whose cause's cell on the row is
    grounded in turn; a loop grounds nothing."""
    found: set[tuple] = set()
    for item in by_variable.get((dataset, variable), []):
        if (item.entry.klass, item.entry.backlog) != reason:
            continue
        if item.entry.kind != "follows":
            found |= item.share
        elif variable not in seen:
            found |= item.share & _grounded(by_variable, dataset, item.entry.proof["cause"],
                                            seen | {variable}, reason)
    return found


def _copy_problems(items: list[Explained], diffs: dict[str, DatasetDiff]) -> None:
    """Each record a `follows` copies, on each side: its cell is equal on both sides, or
    explained by an entry that is not `follows`, or on a row only that side has (whose
    entry holds it). A copy of a cell that only a `follows` explains holds nothing: records
    that name each other, all changed, would explain each other."""
    held: dict[tuple, set[tuple]] = {}
    for item in items:
        if item.entry.variable is not None and item.entry.kind != "follows":
            held.setdefault((item.entry.dataset, item.entry.variable), set()).update(item.share)
    for item in items:
        entry = item.entry
        if entry.kind != "follows" or item.problems or entry.dataset not in diffs:
            continue
        diff = diffs[entry.dataset]
        differ = set(diff.variables[entry.variable].differ)
        explained = held.get((entry.dataset, entry.variable), set())
        for side in ("reference", "built"):
            bad = {key for key, other in item.named.get(side, {}).items()
                   if other in differ and other not in explained}
            if bad:
                who = "the reference" if side == "reference" else "our build"
                item.problems.append(
                    f"{len(bad)} cells of {who} copy a record whose {entry.variable} differs "
                    f"and is explained by no entry but a follows: {_keys_text(bad)}")


def _ground_problems(items: list[Explained]) -> None:
    """Each cell a `follows` explains: its cause's cell on the row has a proof of its own,
    of the same class and backlog."""
    by_variable: dict[tuple, list[Explained]] = {}
    for item in items:
        if item.entry.variable is not None:
            by_variable.setdefault((item.entry.dataset, item.entry.variable), []).append(item)
    for item in items:
        entry = item.entry
        if entry.kind != "follows" or not item.share or item.problems:
            continue
        cause = entry.proof["cause"]
        bad = item.share - _grounded(by_variable, entry.dataset, cause,
                                     frozenset({entry.variable}),
                                     (entry.klass, entry.backlog))
        if bad:
            item.problems.append(f"{len(bad)} cells follow {cause} where no entry of its class "
                                 f"and backlog but a follows explains its cell (a loop, or "
                                 f"none): {_keys_text(bad)}")


def _shared_problems(place: tuple, diff: DatasetDiff, items: list[Explained]) -> list[str]:
    """Entries that share a place: every row or cell of it in exactly one share."""
    dataset, variable, side = place
    if variable is None:
        whole = set(diff.only_reference if side == "reference" else diff.only_built)
        who = "the reference" if side == "reference" else "our build"
        head, what = dataset, f"rows only {who} has"
    else:
        found = diff.variables.get(variable)
        if found is None or found.side != "both":
            return []
        head, what, whole = f"{dataset}.{variable}", "differing cells", set(found.differ)
    seen: set[tuple] = set()
    twice: set[tuple] = set()
    for item in items:
        twice |= seen & item.share
        seen |= item.share
    problems = []
    if whole - seen:
        problems.append(f"{head}: {len(whole - seen)} {what} no entry selects: "
                        f"{_keys_text(whole - seen)}")
    if twice:
        problems.append(f"{head}: {len(twice)} {what} two entries select: {_keys_text(twice)}")
    return problems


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
        by_place.setdefault(entry.place, []).append(entry)
    for place, listed in sorted(by_place.items(), key=lambda item: str(item[0])):
        if len(listed) > 1 and any(entry.kind not in SHARED for entry in listed):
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
    shared: dict[tuple, list[Explained]] = {}
    for entry in entries:
        if entry.dataset in diffs:
            item = _prove(entry, diffs[entry.dataset], inputs,
                          alone=len(by_place[entry.place]) == 1)
            if entry.pins and not item.problems:
                _pin(entry, diffs[entry.dataset], item)
            made.explained.append(item)
            shared.setdefault(entry.place, []).append(item)
    _copy_problems(made.explained, diffs)
    _ground_problems(made.explained)
    for place, items in sorted(shared.items(), key=lambda item: str(item[0])):
        if len(items) > 1 and all(item.entry.kind in SHARED for item in items):
            made.unexplained.extend(_shared_problems(place, diffs[place[0]], items))
    return made


def pinned(diffs: dict[str, DatasetDiff], entries: list[Entry],
           inputs: InputTables | None = None) -> list[Entry]:
    """The entries with `ours` set to our values in their shares now: what the writer of
    the exceptions records once those values are checked (a pin of an entry whose proof
    fails stays unset)."""
    import dataclasses

    made = iter(explain(diffs, [dataclasses.replace(e, ours=None) for e in entries],
                        inputs).explained)
    found = []
    for entry in entries:
        if entry.dataset not in diffs:
            found.append(entry)
            continue
        item = next(made)
        found.append(dataclasses.replace(entry, ours=item.ours) if entry.pins else entry)
    return found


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
    built: dict[str, object] = field(default_factory=dict, repr=False)  # name -> our table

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
        outcome.built[name] = made.adam[name]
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
            "built_sha256": diff.built_sha256,
        }
    entries = [{"dataset": item.entry.dataset,
                "variable": item.entry.variable or f"rows of {item.entry.side}",
                "class": item.entry.klass, "proof": item.entry.kind, "count": item.count,
                "backlog": item.entry.backlog, "holds": not item.problems,
                "ours": item.ours, "problems": item.problems}
               for item in outcome.explanation.explained]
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
