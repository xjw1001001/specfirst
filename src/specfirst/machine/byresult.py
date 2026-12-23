"""The check by result: a decision record of a hand-written study, held by its ADaM.

PLAN.md section 5.2, rule 2: for a catalog decision the spec fragment is a
pure function of the value. "For a real study whose spec was written by
hand, the check is by result: swapping in the compiled fragment must leave
the ADaM unchanged." std-2a (ADR-025) makes that check for the pilot.

How a fragment is swapped in. The reference build is the kit's own yamaa
project (Pilot 7's specifications). For a group of decision records, one
child spec is written beside each specification a fragment of the group
writes into; its `parent` is that specification, so yamaa composes the two
as it composes Pilot 7's own layers. The child holds:

- the fragment's columns and intermediates, as compiled
  (`compiler.fragment_of`). A fragment column with the name of a variable
  of the reference replaces that variable's derivation;
- the house's fixed rules a fragment reads and the reference does not hold
  (`bring`: columns and intermediates of the house parent spec, named in
  the sockets file, copied as they stand);
- the sockets (`take`): how a variable of the reference takes the value a
  fragment computes, where the two differ in form only: the fragment's
  working column the variable takes (`from`), the empty text for a missing
  value (`missing: "''"`), or the reference's storage type (`type`, which
  must be the type of the reference's specification). A socket may take a
  variable by the house parent's own derivation of it (`house: true`), a
  fixed rule of the house that reads fragment columns, with the reference's
  text for a missing value: the empty text, or N for a flag the reference
  stores Y and N where the house stores Y and no value (std-2c2, ADR-025
  amended). A socket that takes a variable by a derivation in the
  reference's own terms carries a rule of the reference, never form only, so
  it names the custom record it stands for (`record`); every socket gives
  its reason (`why`);
- the working columns a fragment reads that a custom record writes, in the
  reference's terms (`give`, with the custom record).

Then the project is built in memory and every dataset is compared with the
reference build, cell by cell (`compare.compare_tables`: 1e-10 for
numbers, text and dates exactly). A record is covered when the build of
its group leaves every cell unchanged, so does the build of all groups at
once, and its probe changes at least one cell: the group built again with
every column the record's fragment writes as a missing value. A fragment
whose probe changes nothing reaches no compared cell (a socket that names
its columns in a dead branch, say), so the check would hold for any value:
it is `inert`, not covered, unless an other value of the record (below)
changes a cell: where the record's value means what a missing value means
(an event without a start date not emergent, a flag's N for no value), the
probe cannot tell them apart, and the other value shows that the fragment
reaches a compared cell (std-2c2). A child spec that cannot be placed beside its
parent (a project that names the specification in another folder) fails
the build.

Records are grouped when one fragment reads a working column or an
intermediate that another writes (the treatment end date reads the
end-of-study record), or when one socket reads the columns of two
(treatment emergence reads the start and the end of the window).

A record whose fragment writes the rows of a dataset (the pilot's
pop.adsl.subjects writes the house's row template `subjects`, where Pilot 7
keeps the subjects of ADSL in its own row template `treated-subjects`) is
taken by a socket of rows (`rows`, keyed by the dataset; BACKLOG
i36.byresult-rows, ADR-025, amendment under ADR-051, step 2). The child spec
holds one row template with the ID of the reference's (`row`), the filter of
the house parent's (`house`) and the derivations the fragments of the group
write into the house's; yamaa composes it with the reference's field by
field, so its dataset stays the reference's. The working columns the house's
filter or the fragments read are brought from the house as any other
(`bring`), from the layer the compile takes for the kit's SDTM
(`house_parts`). A name the house's filter reads counts as taken by the
socket, so the record is built and covered as any record. Its probe writes
its derivations in the row template as missing values too, and builds the
dataset of the socket alone, compared with the reference's: the reference's
other specifications may refuse that dataset without its subjects (Pilot
7's ADQSNPIX looks up ADSL for every subject of QS). What a socket of
rows may not do is `rows_problems`; the file's reader refuses a key given
twice, two sockets of rows on one dataset among them (`read_sockets`).

What the sockets file may not do (`problems`): name a variable the
reference does not have; take a variable from nothing a fragment of the
vector writes; leave a record whose fragment writes into ADaM untaken (its
columns would be added and read by nothing, so the check would hold for
any value); let two fragments write one name; bring a name the reference
already has, that a fragment writes, or that nothing reads. A record whose
decision the reference takes outside ADaM (in its ARS data subsets, say)
is listed under `outside` with the elements of the ARS file that take it,
and counted apart: it is never built, so it may not write a variable of
the reference, feed a checked fragment or a socket, or read what a checked
fragment writes; and each element it names must exist, read a variable its
fragment reads, and select the values of the record's list
(`outside_problems`).

Other values (`others`): every other value of a record (the alternatives
with their examples, `compiler.other_values`) is swapped in the same way,
and the changed cells are counted. A value that changes nothing on these
data cannot be told from the record's own (the data do not separate them
at ADaM); a value whose fragment the reference cannot build (a column it
lacks) is `fails`. Report only.
"""

from __future__ import annotations

import copy
import dataclasses
import json
import re
import shutil
import tempfile
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from specfirst import kit as kits
from specfirst.compile import catalog as catalogs
from specfirst.compile import compiler
from specfirst.compile import house as houses
from specfirst.machine import compare, runner
from specfirst.machine import decisions as records_of
from specfirst.paths import build_dir

Out = Callable[[str], None]
Key = tuple[str, str]
SOCKETS_VERSION = 0
_WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
# The project file of a spliced build, beside the kit's own project file.
PROJECT = "project.byresult.yaml"
CHILD = "{stem}.byresult.yaml"
# The prefix of a fragment column renamed so that a socket can read it.
RENAMED = "_SF_"
# How a build of a group came out.
SAME, CHANGED, FAILS = "same", "changed", "fails"


class ByResultError(RuntimeError):
    """The check cannot be made: no sockets file, no standard, or the reference does not build."""


# ---- the sockets file -----------------------------------------------------------------


@dataclass(frozen=True)
class Take:
    dataset: str
    variable: str
    source: str | None  # the fragment column the variable takes
    missing: str | None  # the reference's text for a missing value, as a literal
    derivation: object | None  # a derivation in the reference's terms
    why: str
    type: str | None = None  # the reference's storage type of the variable
    # The custom record whose rule a derivation carries: a derivation is a rule of the
    # reference, never only a difference of form, so it stands for a custom record.
    record: str | None = None
    # The variable takes the house parent's own derivation of it (a fixed rule of the
    # house) and its type, filled in from the house (`with_house`).
    house: bool = False
    house_derivation: object | None = None
    house_type: str | None = None

    def reads(self) -> set[str]:
        """The names of fragment columns the socket reads."""
        if self.derivation is not None:
            return words(self.derivation)
        if self.house:
            return words(self.house_derivation) - {self.variable}
        return {self.source or self.variable}


@dataclass(frozen=True)
class Outside:
    """A record whose decision the reference takes outside ADaM: the elements of its ARS
    file that take it (data subsets, analysis groupings)."""

    ars: tuple[str, ...]
    why: str


@dataclass(frozen=True)
class Give:
    """A working column a fragment reads, given in the reference's terms for a custom record."""

    dataset: str
    name: str
    derivation: object
    type: str | None
    record: str  # the custom record whose rule it is
    why: str


@dataclass(frozen=True)
class Rows:
    """A socket of rows (ADR-025, amendment under ADR-051, step 2): the reference's row
    template of a dataset (`row`), and the house parent's row template that the fragments
    write and that stands in for it (`house`), with the house's filter (filled in from the
    house, `with_house`)."""

    dataset: str
    row: str  # the ID of the reference's row template
    house: str  # the ID of the house parent's row template the fragments write
    why: str
    filter: str | None = None

    @property
    def label(self) -> str:
        """How the reach of a record names the socket: a name the house's filter reads
        counts as taken by it (decision 4)."""
        return f"{self.dataset}.rows:{self.row}"

    def reads(self) -> set[str]:
        """The identifiers of the house's filter (a superset of the names it reads)."""
        return words(self.filter)


@dataclass(frozen=True)
class Sockets:
    path: str
    takes: dict[tuple[str, str], Take]
    bring: dict[str, dict[str, tuple[str, ...]]]  # dataset -> columns, intermediates
    outside: dict[str, Outside]  # entry ID -> where the reference takes the decision
    gives: dict[tuple[str, str], Give] = field(default_factory=dict)
    rows: dict[str, Rows] = field(default_factory=dict)  # dataset -> its socket of rows

    def aside(self) -> set[str]:
        """The entries never built: those taken outside ADaM."""
        return set(self.outside)


def _strings(node: object) -> list[str]:
    if isinstance(node, str):
        return [node]
    if isinstance(node, dict):
        return [text for value in node.values() for text in _strings(value)]
    if isinstance(node, list):
        return [text for value in node for text in _strings(value)]
    return []


def words(node: object) -> set[str]:
    """The identifiers in the texts of a spec element (a superset of the names it reads)."""
    return {word for text in _strings(node) for word in _WORD.findall(text)}


def parse_sockets(data: object, path: str) -> tuple[Sockets, list[str]]:
    """The sockets of a kit, and what is wrong with the file."""
    problems: list[str] = []
    if not isinstance(data, dict) or data.get("sockets") != SOCKETS_VERSION:
        return Sockets(path, {}, {}, {}), [f"{path}: expected `sockets: {SOCKETS_VERSION}`"]
    unknown = sorted(set(data) - {"sockets", "datasets", "outside", "rows"})
    if unknown:
        problems.append(f"{path}: unknown key {', '.join(unknown)}")
    takes: dict[tuple[str, str], Take] = {}
    gives: dict[tuple[str, str], Give] = {}
    bring: dict[str, dict[str, tuple[str, ...]]] = {}
    maps = {"datasets": "a dataset to its sockets",
            "outside": "an entry ID to the elements of the ARS file that take it",
            "rows": "a dataset to its socket of rows"}
    for key, what in maps.items():
        if not isinstance(data.get(key) or {}, dict):
            problems.append(f"{path}: `{key}` maps {what}")
            data = {**data, key: {}}
    for dataset, part in sorted((data.get("datasets") or {}).items()):
        if not isinstance(part, dict) or set(part) - {"bring", "take", "give"}:
            problems.append(f"{path}: {dataset} may hold `bring`, `take` and `give` only")
            continue
        for name, spec in sorted((part.get("give") or {}).items()):
            where = f"{path}: {dataset}.give.{name}"
            if not isinstance(spec, dict) or set(spec) - {"derivation", "type", "record",
                                                          "why"}:
                problems.append(f"{where}: a given column holds derivation, type, record, why")
                continue
            if not str(name).startswith("_"):
                problems.append(f"{where}: a given column is a working column (`_` first)")
            missing = [key for key in ("derivation", "record", "why") if not spec.get(key)]
            if missing:
                problems.append(f"{where}: a given column needs {', '.join(missing)}")
            elif not str(spec["record"]).startswith("custom:"):
                problems.append(f"{where}: a given column stands for a custom record")
            gives[(dataset, name)] = Give(dataset, name, spec.get("derivation"),
                                          spec.get("type"), str(spec.get("record") or ""),
                                          str(spec.get("why") or ""))
        brought = part.get("bring") or {}
        if not isinstance(brought, dict) or set(brought) - {"columns", "intermediates"}:
            problems.append(f"{path}: {dataset}.bring names `columns` and `intermediates`")
            brought = {}
        bring[dataset] = {name: tuple(brought.get(name) or ())
                          for name in ("columns", "intermediates")}
        for variable, spec in sorted((part.get("take") or {}).items()):
            where = f"{path}: {dataset}.{variable}"
            if not isinstance(spec, dict) or set(spec) - {"from", "missing", "derivation",
                                                          "type", "record", "house", "why"}:
                problems.append(f"{where}: a socket may hold from, missing, derivation, type, "
                                "record, house, why")
                continue
            why = spec.get("why")
            if not isinstance(why, str) or not why.strip():
                problems.append(f"{where}: a socket gives its reason (`why`)")
            if "derivation" in spec and ({"from", "missing"} & set(spec)):
                problems.append(f"{where}: a derivation stands alone")
            # A derivation is a rule of the reference: it names the custom record whose rule
            # it is (review of std-2a, F1); a record names nothing without a derivation.
            if "derivation" in spec and not str(spec.get("record") or "").startswith("custom:"):
                problems.append(f"{where}: a derivation carries a rule of the reference and "
                                "names the custom record it stands for (`record`)")
            if "record" in spec and "derivation" not in spec:
                problems.append(f"{where}: `record` names the rule of a derivation")
            # The texts of a missing value that are a difference of form: the empty text,
            # and N for a flag (a name ending in FL) that the reference stores Y and N where
            # the house stores Y and no value (std-2c2).
            if "missing" in spec and spec["missing"] != "''" and not (
                    spec["missing"] == "'N'" and variable.endswith("FL")):
                problems.append(f"{where}: `missing` is the empty text (''), N ('N') for a "
                                "flag, or a derivation with its custom record")
            if "house" in spec and (spec["house"] is not True or {"from", "derivation",
                                                                   "record"} & set(spec)):
                problems.append(f"{where}: `house: true` takes the house's own derivation, "
                                "with no `from`, `derivation` or `record`")
            if not ({"from", "missing", "derivation", "type", "house"} & set(spec)):
                problems.append(f"{where}: a socket takes `from` a column, gives the text for "
                                "a `missing` value, a `derivation`, the house's own "
                                "derivation or the reference's `type`")
            if "type" in spec and not (isinstance(spec["type"], str) and spec["type"]):
                problems.append(f"{where}: `type` names a type")
            takes[(dataset, variable)] = Take(dataset, variable, spec.get("from"),
                                              spec.get("missing"), spec.get("derivation"),
                                              str(why or ""), spec.get("type"),
                                              spec.get("record"), spec.get("house") is True)
    outside: dict[str, Outside] = {}
    for entry, spec in sorted((data.get("outside") or {}).items()):
        ars = spec.get("ars") if isinstance(spec, dict) else None
        why = spec.get("why") if isinstance(spec, dict) else None
        if (not isinstance(spec, dict) or set(spec) - {"ars", "why"}
                or not isinstance(ars, list) or not ars
                or not all(isinstance(item, str) and item for item in ars)
                or not isinstance(why, str) or not why.strip()):
            problems.append(f"{path}: outside.{entry} names the elements of the ARS file that "
                            "take it (`ars`) and why")
            continue
        outside[entry] = Outside(tuple(ars), why)
    rows: dict[str, Rows] = {}
    for dataset, spec in sorted((data.get("rows") or {}).items()):
        where = f"{path}: rows.{dataset}"
        if (not isinstance(spec, dict) or set(spec) - {"row", "house", "why"}
                or not all(isinstance(spec.get(key), str) and spec[key]
                           for key in ("row", "house"))):
            problems.append(f"{where} names the reference's row template (`row`), the house "
                            "parent's it stands in for (`house`) and why, nothing else")
            continue
        # A socket without its reason is refused by `rows_problems`, with the section's
        # other refusals.
        why = spec.get("why")
        rows[str(dataset)] = Rows(str(dataset), spec["row"], spec["house"],
                                  why if isinstance(why, str) else "")
    return Sockets(path, takes, bring, outside, gives, rows), problems


def _twice(node: object, where: str = "") -> list[str]:
    """The keys given twice in one mapping of a YAML file, by place: yaml.safe_load keeps
    the last and says nothing, so a second socket of rows on one dataset would hide the
    first (ADR-025, amendment under ADR-051, step 2)."""
    found = []
    if isinstance(node, yaml.MappingNode):
        keys = [str(key.value) for key, _ in node.value]
        for key in sorted({key for key in keys if keys.count(key) > 1}):
            at = f"{where}.{key}" if where else key
            found.append(f"{at}: two sockets of rows on one dataset" if where == "rows"
                         else f"{at}: given twice")
        for key, value in node.value:
            found += _twice(value, f"{where}.{key.value}" if where else str(key.value))
    elif isinstance(node, yaml.SequenceNode):
        for index, value in enumerate(node.value):
            found += _twice(value, f"{where}[{index}]")
    return found


def read_sockets(text: str, path: str) -> tuple[Sockets, list[str]]:
    """The sockets of the text of a sockets file, and what is wrong with it: a key given
    twice, and `parse_sockets`."""
    twice = [f"{path}: {problem}" for problem in _twice(yaml.compose(text))]
    sockets, problems = parse_sockets(yaml.safe_load(text), path)
    return sockets, twice + problems


def load_sockets(root: Path, kit: kits.Kit) -> Sockets:
    if not kit.sockets:
        raise ByResultError(f"the kit {kit.id} names no sockets file (build.sockets)")
    path = root / "kits" / kit.id / kit.sockets
    sockets, problems = read_sockets(path.read_text(encoding="ascii"), kit.sockets)
    if problems:
        raise ByResultError("; ".join(problems))
    return sockets


def with_house(sockets: Sockets, house: houses.House,
               sdtm: Mapping[str, Collection[str]] | None = None) -> Sockets:
    """The sockets with what they take from the house: the house parent's derivation and
    type of every variable taken from the house (`house: true`; a variable the house parent
    does not derive keeps none), with the layers the compile takes for the kit's SDTM
    (`sdtm`, `house_parts`); and the filter of the house's row template of every socket of
    rows (none where the house lacks the row template or its filter)."""
    takes = {}
    for key, take in sockets.takes.items():
        if take.house and take.house_derivation is None:
            column = house_parts(house, key[0], sdtm)[0].get(key[1]) or {}
            take = dataclasses.replace(take, house_derivation=column.get("derivation"),
                                       house_type=column.get("type"))
        takes[key] = take
    rows = {}
    for dataset, socket in sockets.rows.items():
        if socket.filter is None:
            found = (house_rows(house, dataset).get(socket.house) or {}).get("filter")
            socket = dataclasses.replace(socket, filter=found if isinstance(found, str)
                                         else None)
        rows[dataset] = socket
    return dataclasses.replace(sockets, takes=takes, rows=rows)


# ---- the decisions --------------------------------------------------------------------


@dataclass
class Decision:
    """A catalog record of a module, with its fragment's ADaM part."""

    key: Key
    value: dict
    adam: dict[str, dict]  # dataset -> body (columns, intermediates, rows)

    @property
    def label(self) -> str:
        return f"{self.key[0]} ({self.key[1]})"

    def written(self) -> dict[str, set[str]]:
        """Per dataset, the column names and intermediate IDs the fragment writes."""
        found = {}
        for dataset, body in self.adam.items():
            names = {column["name"] for column in body.get("columns") or []}
            names |= {item["id"] for item in body.get("intermediates") or []}
            found[dataset] = names
        return found

    def read(self) -> dict[str, set[str]]:
        return {dataset: words(body) - self.written()[dataset]
                for dataset, body in self.adam.items()}


def module_records(records: list[dict]) -> list[dict]:
    """The records of catalog entries of a module (unit mod-...), with a value."""
    return [r for r in records if not r["id"].startswith("custom:")
            and r["unit"].startswith("mod-") and isinstance(r.get("value"), dict)]


def decision_of(catalog: catalogs.Catalog, record: dict, value: dict | None = None) -> Decision:
    value = record["value"] if value is None else value
    fragment = compiler.fragment_of(catalog, record["id"], value)
    return Decision((record["id"], record["unit"]), value,
                    copy.deepcopy(fragment.get("adam") or {}))


# ---- the reference --------------------------------------------------------------------


@dataclass
class Reference:
    """The kit assembled in a work folder, its plans and its build."""

    folder: Path  # the assembled kit
    project: str  # the kit's project file, relative to folder
    sdtm: str
    plans: dict[str, runner.SpecPlan]  # by dataset, built
    order: list[str]  # the datasets in the project's order
    # The columns of each SDTM file of the kit, by file stem: which layers of the house the
    # compile takes (`house_parts`; ADR-029, decision 5).
    sdtm_columns: dict[str, set[str]] | None = None

    def columns(self, dataset: str) -> set[str]:
        spec = self.plans[dataset].specification
        return {column["name"] for column in spec.get("columns") or []}

    def intermediates(self, dataset: str) -> set[str]:
        spec = self.plans[dataset].specification
        return {item["id"] for item in spec.get("intermediates") or []}

    def outputs(self, dataset: str) -> set[str]:
        return set(self.plans[dataset].columns)

    def rows(self, dataset: str) -> set[str]:
        """The IDs of the row templates of the reference's specification of a dataset."""
        spec = self.plans[dataset].specification
        return {str(row.get("id")) for row in spec.get("rows") or []}

    def type_of(self, dataset: str, variable: str) -> str | None:
        """The storage type the reference's specification gives a variable."""
        if dataset not in self.plans:
            return None
        spec = self.plans[dataset].specification
        return next((column.get("type") for column in spec.get("columns") or []
                     if column["name"] == variable), None)


def reference(root: Path, kit: kits.Kit, folder: Path) -> Reference:
    problems = kits.assemble(root, kit, folder)
    if problems:
        raise ByResultError("the kit cannot be assembled: " + "; ".join(problems[:3]))
    try:
        plans = runner.run_project(folder, kit.project, kit.sdtm)
    except runner.RunnerError as error:
        raise ByResultError(f"the reference does not build: {error}") from error
    try:
        columns = compiler.sdtm_columns(folder / kit.sdtm)
    except compiler.CompileError as error:
        raise ByResultError("the kit's SDTM cannot be read: "
                            + "; ".join(error.problems)) from error
    return Reference(folder, kit.project, kit.sdtm, {plan.name: plan for plan in plans},
                     [plan.name for plan in plans], columns)


# ---- the problems of a vector and its sockets -----------------------------------------


def house_parts(house: houses.House, dataset: str,
                sdtm: Mapping[str, Collection[str]] | None = None) -> tuple[dict, dict]:
    """The columns and intermediates of the house parent spec of a dataset, by name; a
    column of a layer the compile includes for a variable the kit's SDTM lacks (`sdtm`, the
    columns of each SDTM file; `compiler.without_layers`, ADR-029, decision 5) stands in
    place of the parent's: for the pilot, _SCRNFAILDM by the arm code."""
    meta = house.adam.get(dataset)
    if meta is None:
        return {}, {}
    parent = house.read(meta["parent"])
    columns = {column["name"]: column for column in parent.get("columns") or []}
    for _variable, relative in compiler.without_layers(meta, sdtm):
        for column in house.read(relative).get("columns") or []:
            columns[column["name"]] = column
    return columns, {item["id"]: item for item in parent.get("intermediates") or []}


def house_rows(house: houses.House, dataset: str) -> dict[str, dict]:
    """The row templates of the house parent spec of a dataset, by ID."""
    meta = house.adam.get(dataset)
    if meta is None:
        return {}
    parent = house.read(meta["parent"])
    return {str(row.get("id")): row for row in parent.get("rows") or []}


def templates(decision: Decision, dataset: str) -> list[str]:
    """The IDs of the row templates a decision's fragment writes in a dataset."""
    return [str(row.get("id")) for row in (decision.adam.get(dataset) or {}).get("rows") or []]


_QUOTED = re.compile(r"'(?:[^']|'')*'")
_FILTER_NAME = re.compile(r"(?<![\w.])[A-Za-z_][A-Za-z0-9_]*(?![\w.(])")
_LANGUAGE = frozenset({"AND", "OR", "NOT", "IS", "NULL", "IN", "LIKE", "BETWEEN", "TRUE",
                       "FALSE"})


def filter_names(text: str | None) -> set[str]:
    """The names of its own dataset a filter reads: its identifiers outside quoted texts,
    but the words of the language, functions and the names of another dataset (DM.ARMCD)."""
    if not text:
        return set()
    bare = _QUOTED.sub("''", text)
    return {name for name in _FILTER_NAME.findall(bare) if name.upper() not in _LANGUAGE}


def problems(decisions: list[Decision], sockets: Sockets, ref: Reference,
             house: houses.House, custom: dict[str, frozenset[str]] | None = None,
             others: list[Decision] = ()) -> list[str]:
    """What makes the check of these decisions with these sockets meaningless or wrong.

    `custom`: the kit's custom records, the only records a socket's derivation or a given
    column may stand for, each with its binds: a socket's record binds the socket's variable
    (`adam:<dataset>.<variable>`), a given column's a variable of its dataset (review of
    std-2a, pass 2, G5). `others`: the decisions with the other values of the records; a
    given column may serve their fragments only.
    """
    custom = custom or {}
    found = []
    sockets = with_house(sockets, house, ref.sdtm_columns)
    checked = [d for d in decisions if d.key[0] not in sockets.aside()]
    away = [d for d in decisions if d.key[0] in sockets.outside]
    read: dict[str, set[str]] = {}
    for decision in [*checked, *others]:
        for dataset, names in decision.read().items():
            read.setdefault(dataset, set()).update(names)
    written: dict[str, set[str]] = {}
    for decision in checked:
        for dataset, names in decision.written().items():
            if dataset not in ref.plans:
                found.append(f"{decision.label} writes into {dataset}, which the reference "
                             "does not build")
                continue
            twice = sorted(names & written.get(dataset, set()))
            if twice:
                found.append(f"{decision.label}: another fragment of the vector writes "
                             f"{dataset} {twice} too")
            written.setdefault(dataset, set()).update(names)
            clash = sorted(name for name in names if name.startswith("_")
                           and name in ref.columns(dataset) | ref.intermediates(dataset))
            if clash:
                found.append(f"{decision.label}: the reference already has {clash}")
    socket_reads: dict[str, set[str]] = {}
    for (dataset, variable), take in sorted(sockets.takes.items()):
        if dataset not in ref.plans or variable not in ref.outputs(dataset):
            found.append(f"socket {dataset}.{variable}: not a variable of the reference")
            continue
        if take.house and take.house_derivation is None:
            found.append(f"socket {dataset}.{variable}: the house parent does not derive it")
        socket_reads.setdefault(dataset, set()).update(take.reads())
        if not take.reads() & written.get(dataset, set()):
            found.append(f"socket {dataset}.{variable}: reads nothing a fragment of the "
                         "vector writes")
        if take.record is not None and take.record not in custom:
            found.append(f"socket {dataset}.{variable}: {take.record} is not a custom record "
                         "of the kit")
        elif take.record is not None and f"adam:{dataset}.{variable}" not in custom[take.record]:
            found.append(f"socket {dataset}.{variable}: {take.record} does not bind "
                         f"adam:{dataset}.{variable}, the variable its rule gives")
        stored = ref.type_of(dataset, variable)
        if take.type is not None and take.type != stored:
            found.append(f"socket {dataset}.{variable}: `type` {take.type} is not the "
                         f"reference's ({stored})")
    for dataset, parts in sorted(sockets.bring.items()):
        columns, intermediates = house_parts(house, dataset, ref.sdtm_columns)
        # What a brought name may serve: a fragment of the vector or of an other value, the
        # house's filter of a socket of rows, or another brought name.
        serves = set(read.get(dataset, set()))
        if dataset in sockets.rows:
            serves |= sockets.rows[dataset].reads()
        for name in parts["columns"]:
            serves |= words(columns.get(name)) - {name}
        for name in parts["intermediates"]:
            serves |= words(intermediates.get(name)) - {name}
        for kind, have, own in (("columns", columns, "a column"),
                                ("intermediates", intermediates, "an intermediate")):
            theirs = set()
            if dataset in ref.plans:
                theirs = ref.columns(dataset) if kind == "columns" else ref.intermediates(dataset)
            for name in parts[kind]:
                if name not in have:
                    found.append(f"bring {dataset}.{name}: not {own} of the house parent")
                elif name in theirs:
                    found.append(f"bring {dataset}.{name}: the reference has it already")
                if name in written.get(dataset, set()):
                    found.append(f"bring {dataset}.{name}: a fragment of the vector writes it")
                if name not in serves:
                    found.append(f"bring {dataset}.{name}: nothing reads it")
    for (dataset, name), give in sorted(sockets.gives.items()):
        where = f"give {dataset}.{name}"
        if dataset not in ref.plans:
            found.append(f"{where}: the reference does not build {dataset}")
            continue
        if name in ref.columns(dataset) | ref.intermediates(dataset):
            found.append(f"{where}: the reference has it already")
        if name in written.get(dataset, set()):
            found.append(f"{where}: a fragment of the vector writes it")
        if name not in read.get(dataset, set()):
            found.append(f"{where}: no fragment of the vector or of an other value reads it")
        if give.record not in custom:
            found.append(f"{where}: {give.record} is not a custom record of the kit")
        elif not any(bind.startswith(f"adam:{dataset}.") for bind in custom[give.record]):
            found.append(f"{where}: {give.record} binds no variable of {dataset}")
    # Reached over the checked records only: a record taken outside ADaM is never built, so
    # nothing it reads or writes may carry another record's reach (review of std-2a, F3).
    reach = reached(checked, sockets, ref)
    for decision in checked:
        if not reach[decision.key]:
            found.append(f"{decision.label}: its fragment writes into ADaM, and no variable "
                         "of the reference takes it (a socket, a variable of the same name, "
                         "a fragment that reads it, or `outside`)")
    known = {decision.key[0] for decision in decisions}
    found += [f"outside {entry}: not a record of the vector with an ADaM fragment"
              for entry in sorted(sockets.outside) if entry not in known]
    for decision in away:
        where = f"outside {decision.key[0]}"
        for dataset, names in sorted(decision.written().items()):
            if dataset not in ref.plans:
                continue
            taken_here = sorted(names & ref.outputs(dataset))
            if taken_here:
                found.append(f"{where}: its fragment writes {dataset} {taken_here}, variables "
                             "of the reference")
            used = sorted(names & (read.get(dataset, set()) | socket_reads.get(dataset, set())))
            if used:
                found.append(f"{where}: a checked fragment or a socket reads {dataset} {used}")
            feeds = sorted(n for n in decision.read().get(dataset, set())
                           & written.get(dataset, set()) if n.startswith("_"))
            if feeds:
                found.append(f"{where}: it reads {dataset} {feeds}, which a checked fragment "
                             "writes")
    return found


def rows_problems(sockets: Sockets, decisions: list[Decision], ref: Reference,
                  house: houses.House) -> list[str]:
    """What a socket of rows may not do (ADR-025, amendment under ADR-051, step 2): stand on
    a dataset the reference does not build; name a row template the reference's
    specification lacks (`row`), or one the house parent spec lacks or holds without a
    filter (`house`); stand for a row template no fragment of the vector writes; read in the
    house's filter a name no fragment of the vector writes and no socket brings; or give no
    reason. And a fragment of the vector may not write a row template no socket of rows
    takes: its derivations would be read by nothing. Two sockets of rows on one dataset are
    refused by the file's reader (`read_sockets`)."""
    found = []
    sockets = with_house(sockets, house, ref.sdtm_columns)
    checked = [d for d in decisions if d.key[0] not in sockets.aside()]
    for dataset, rows in sorted(sockets.rows.items()):
        where = f"rows {dataset}"
        if not rows.why.strip():
            found.append(f"{where}: a socket of rows gives its reason (`why`)")
        if dataset not in ref.plans:
            found.append(f"{where}: the reference does not build {dataset}")
            continue
        if rows.row not in ref.rows(dataset):
            found.append(f"{where}: the reference's specification of {dataset} has no row "
                         f"template '{rows.row}'")
        if rows.house not in house_rows(house, dataset):
            found.append(f"{where}: the house parent spec of {dataset} has no row template "
                         f"'{rows.house}'")
        elif not rows.filter:
            found.append(f"{where}: the house's row template '{rows.house}' of {dataset} has "
                         "no filter")
        if not any(rows.house in templates(d, dataset) for d in checked):
            found.append(f"{where}: no fragment of the vector writes the house's row "
                         f"template '{rows.house}'")
            continue
        written = set().union(*(d.written().get(dataset, set()) for d in checked))
        parts = sockets.bring.get(dataset) or {}
        brought = set(parts.get("columns") or ()) | set(parts.get("intermediates") or ())
        for name in sorted(filter_names(rows.filter) - written - brought):
            found.append(f"{where}: the house's filter reads {name}, which no fragment of the "
                         "vector writes and no socket brings")
    for decision in checked:
        for dataset in sorted(decision.adam):
            socket = sockets.rows.get(dataset)
            for template in templates(decision, dataset):
                if socket is None or template != socket.house:
                    found.append(f"{decision.label}: its fragment writes the row template "
                                 f"'{template}' of {dataset}, and no socket of rows takes it")
    return found


def outside_problems(sockets: Sockets, decisions: list[Decision], records: list[dict],
                     ars: list[dict]) -> list[str]:
    """Each record listed `outside` against the kit's ARS files: every element it names is a
    data subset or an analysis grouping there; the element's conditions read a variable the
    record's fragment reads; and a list in the record's value is the set of values of those
    conditions (review of std-2a, F3)."""
    found = []
    elements = {}
    for document in ars:
        for item in document.get("dataSubsets") or []:
            elements[item["id"]] = item
        for item in document.get("analysisGroupings") or []:
            elements[item["id"]] = item
    by_id = {decision.key[0]: decision for decision in decisions}
    values_of = {record["id"]: record.get("value") or {} for record in records}
    for entry, outside in sorted(sockets.outside.items()):
        decision = by_id.get(entry)
        if decision is None:
            continue
        reads = set().union(*decision.read().values()) if decision.adam else set()
        lists = [set(v) for v in values_of.get(entry, {}).values() if isinstance(v, list)]
        for name in outside.ars:
            item = elements.get(name)
            if item is None:
                found.append(f"outside {entry}: {name} is no data subset or analysis grouping "
                             "of the kit's ARS files")
                continue
            conditions = list(_conditions(item))
            variables = {c.get("variable") for c in conditions}
            if item.get("groupingVariable"):
                variables.add(item["groupingVariable"])
            met = variables & reads
            if not met:
                found.append(f"outside {entry}: {name} reads none of the variables its "
                             f"fragment reads ({', '.join(sorted(v for v in variables if v))})")
                continue
            for wanted in lists:
                seen = {value for c in conditions if c.get("variable") in met
                        for value in c.get("value") or []}
                if seen != wanted:
                    found.append(f"outside {entry}: {name} selects {sorted(seen)} on "
                                 f"{', '.join(sorted(met))}, the record {sorted(wanted)}")
    return found


def _conditions(node: object):
    """The conditions of an ARS where clause, compound expressions and groups included."""
    if isinstance(node, dict):
        if isinstance(node.get("condition"), dict):
            yield node["condition"]
        for value in node.values():
            if isinstance(value, (dict, list)):
                yield from _conditions(value)
    elif isinstance(node, list):
        for value in node:
            yield from _conditions(value)


def taken(decision: Decision, sockets: Sockets, ref: Reference) -> list[str]:
    """The variables of the reference that take what a decision's fragment computes."""
    found = set()
    for dataset, names in decision.written().items():
        if dataset not in ref.plans:
            continue
        found |= {f"{dataset}.{name}" for name in names if name in ref.outputs(dataset)}
        for (where, variable), take in sockets.takes.items():
            if where != dataset:
                continue
            if take.reads() & names:
                found.add(f"{dataset}.{variable}")
        # A name the house's filter of a socket of rows reads counts as taken by it.
        rows = sockets.rows.get(dataset)
        if rows is not None and rows.reads() & names:
            found.add(rows.label)
    return sorted(found)


def reached(decisions: list[Decision], sockets: Sockets, ref: Reference) -> dict[Key, list[str]]:
    """Per decision, the variables of the reference its fragment reaches.

    Directly (`taken`), or through the fragment of another decision that reads what it
    writes: the start of treatment reaches TRTSDT through the imputation of the date. The
    reach goes through a dataset only: a decision that reads in ADAE what another writes
    takes the other's reach in ADAE, not in ADVS (review of std-2a, F12).
    """
    found = {d.key: set(taken(d, sockets, ref)) for d in decisions}
    written = {d.key: d.written() for d in decisions}
    read = {d.key: d.read() for d in decisions}
    changed = True
    while changed:
        changed = False
        for d in decisions:
            for e in decisions:
                if e.key == d.key:
                    continue
                for dataset, names in read[e.key].items():
                    if not names & written[d.key].get(dataset, set()):
                        continue
                    more = {v for v in found[e.key] if v.startswith(dataset + ".")}
                    if more - found[d.key]:
                        found[d.key] |= more
                        changed = True
    return {key: sorted(variables) for key, variables in found.items()}


# ---- groups ---------------------------------------------------------------------------


def groups(decisions: list[Decision], sockets: Sockets) -> list[list[Decision]]:
    """The decisions in groups that are built together, in vector order."""
    parent = list(range(len(decisions)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(i: int, j: int) -> None:
        parent[find(i)] = find(j)

    written = [d.written() for d in decisions]
    read = [d.read() for d in decisions]
    for i in range(len(decisions)):
        for j in range(len(decisions)):
            if i == j:
                continue
            for dataset, names in read[i].items():
                shared = {n for n in names & written[j].get(dataset, set()) if n.startswith("_")}
                shared |= names & {item["id"] for item in
                                   decisions[j].adam.get(dataset, {}).get("intermediates") or []}
                if shared:
                    join(i, j)
    for (dataset, _variable), take in sockets.takes.items():
        members = [i for i, w in enumerate(written) if take.reads() & w.get(dataset, set())]
        for i in members[1:]:
            join(members[0], i)
    for dataset, rows in sockets.rows.items():
        members = [i for i, w in enumerate(written) if rows.reads() & w.get(dataset, set())]
        for i in members[1:]:
            join(members[0], i)
    found: dict[int, list[Decision]] = {}
    for i, decision in enumerate(decisions):
        found.setdefault(find(i), []).append(decision)
    return [found[k] for k in sorted(found, key=lambda k: min(
        i for i in range(len(decisions)) if find(i) == k))]


# ---- the spliced build ----------------------------------------------------------------


NULL = {"case": [{"when": "1 = 0", "then": None}, {"otherwise": None}]}


def child_specs(group: list[Decision], sockets: Sockets, ref: Reference,
                house: houses.House, nulled: Key | None = None) -> dict[str, dict]:
    """The child spec of every dataset a group writes into, by dataset.

    `nulled`: a decision of the group whose fragment columns are all written as missing
    values, in the row template of a socket of rows too (the probe: its fragment must reach
    a compared cell).

    A socket of rows: the house's row template the fragments write becomes one row template
    with the reference's ID, the house's filter and the fragments' derivations; yamaa
    composes it with the reference's field by field (ADR-025, amendment under ADR-051,
    step 2)."""
    children: dict[str, dict] = {}
    sockets = with_house(sockets, house, ref.sdtm_columns)
    for dataset in ref.order:
        bodies = [(d.key, d.adam[dataset]) for d in group if d.adam.get(dataset)]
        if not bodies:
            continue
        written = set().union(*(d.written().get(dataset, set()) for d in group))
        columns_of, intermediates_of = house_parts(house, dataset, ref.sdtm_columns)
        parts = sockets.bring.get(dataset) or {"columns": (), "intermediates": ()}
        intermediates = [copy.deepcopy(intermediates_of[name]) for name in parts["intermediates"]]
        columns = [copy.deepcopy(columns_of[name]) for name in parts["columns"]]
        read = set().union(*(d.read().get(dataset, set()) for d in group))
        for (where, name), give in sorted(sockets.gives.items()):
            if where == dataset and name in read:
                column = {"name": name, "derivation": copy.deepcopy(give.derivation)}
                if give.type:
                    column["type"] = give.type
                columns.append(column)
        rows = []
        socket = sockets.rows.get(dataset)
        derivations: dict = {}
        stands = False
        takes = {variable: take for (where, variable), take in sockets.takes.items()
                 if where == dataset and take.reads() & written}
        # A socket of a type only keeps the fragment's column and gives it the reference's
        # type; one of a missing text only reads the fragment's column under another name.
        retyped = {variable: take.type for variable, take in takes.items()
                   if take.type and take.source is None and take.missing is None
                   and take.derivation is None}
        renamed = {variable for variable, take in takes.items()
                   if take.missing is not None and take.source is None and not take.house}
        for key, body in bodies:
            intermediates += copy.deepcopy(body.get("intermediates") or [])
            for row in copy.deepcopy(body.get("rows") or []):
                if socket is not None and row.get("id") == socket.house:
                    stands = True
                    for name, derivation in (row.get("derivations") or {}).items():
                        derivations[name] = copy.deepcopy(NULL) if key == nulled else derivation
                else:
                    rows.append(row)  # no socket takes it: refused before any build
            for column in copy.deepcopy(body.get("columns") or []):
                if key == nulled:
                    column["derivation"] = copy.deepcopy(NULL)
                if column["name"] in retyped:
                    column["type"] = retyped[column["name"]]
                if column["name"] in renamed:
                    column["name"] = RENAMED + column["name"]
                columns.append(column)
        for variable, take in sorted(takes.items()):
            if variable in retyped:
                continue
            if take.derivation is not None:
                derivation = copy.deepcopy(take.derivation)
            elif take.house:
                # The house's own rule under a working name, with the house's type (a new
                # column of a child spec has one); the variable takes it with the
                # reference's text for a missing value.
                working = {"name": RENAMED + variable,
                           "derivation": copy.deepcopy(take.house_derivation)}
                if take.house_type:
                    working["type"] = take.house_type
                columns.append(working)
                source = RENAMED + variable
                derivation = source if take.missing is None else {"case": [
                    {"when": f"{source} IS NULL", "then": take.missing},
                    {"otherwise": source}]}
            else:
                source = take.source or RENAMED + variable
                derivation = source if take.missing is None else {"case": [
                    {"when": f"{source} IS NULL", "then": take.missing},
                    {"otherwise": source}]}
            column = {"name": variable, "derivation": derivation}
            if take.type:
                column["type"] = take.type
            columns.append(column)
        if stands:
            template = {"id": socket.row, "filter": socket.filter}
            if derivations:
                template["derivations"] = derivations
            rows.append(template)
        child: dict = {"yamaa": "1.0", "type": "spec",
                       "parent": Path(ref.plans[dataset].entry).name}
        if intermediates:
            child["intermediates"] = intermediates
        child["columns"] = columns
        if rows:
            child["rows"] = rows
        children[dataset] = child
    return children


@dataclass
class Outcome:
    """A spliced build compared with the reference."""

    level: str  # same | changed | fails
    changed: dict[str, dict[str, int]] = field(default_factory=dict)  # dataset -> column -> cells
    failure: str = ""

    def as_dict(self) -> dict:
        found = {"level": self.level}
        if self.changed:
            found["changed"] = self.changed
        if self.failure:
            found["failure"] = self.failure
        return found

    @property
    def cells(self) -> int:
        return sum(sum(columns.values()) for columns in self.changed.values())


def spliced(children: dict[str, dict], ref: Reference, alone: str | None = None) -> Outcome:
    """Build the reference with these child specs and compare every dataset.

    `alone`: build the specification of that dataset alone (its child in place of it) and
    compare that dataset only: the probe of a record taken by a socket of rows (ADR-025,
    amendment under ADR-051, step 2)."""
    folder = ref.folder / Path(ref.project).parent
    project = yaml.safe_load((ref.folder / ref.project).read_text(encoding="utf-8"))
    if alone is not None:
        children = {alone: children[alone]} if alone in children else {}
    specs = []
    placed = set()
    for name in project["adam"]["specs"]:
        # A child names its parent by file name, beside it: a spec in another folder, or two
        # specs of one file name, cannot take a child (review of std-2a, F4).
        found = [d for d in ref.order if Path(ref.plans[d].entry).name == name]
        dataset = found[0] if len(found) == 1 and Path(name).name == name else None
        if alone is not None and dataset != alone:
            continue
        if dataset in children:
            child = CHILD.format(stem=Path(name).stem)
            (folder / child).write_text(yaml.safe_dump(children[dataset], sort_keys=False),
                                        encoding="utf-8", newline="\n")
            specs.append(child)
            placed.add(dataset)
        else:
            specs.append(name)
    lost = sorted(set(children) - placed)
    if lost:
        return Outcome(FAILS, failure=f"no child spec can be placed for {', '.join(lost)}: "
                       "the project names its specification by another path")
    # The kit's project with the child specs in place of their parents; no define file is
    # written, so none is named.
    written = copy.deepcopy(project)
    written["adam"]["specs"] = specs
    written["adam"].pop("define", None)
    (folder / PROJECT).write_text(yaml.safe_dump(written, sort_keys=False), encoding="utf-8",
                                  newline="\n")
    try:
        plans = runner.run_project(ref.folder, str(Path(ref.project).parent / PROJECT), ref.sdtm)
    except runner.RunnerError as error:
        return Outcome(FAILS, failure=_cause(ref, str(error)))
    built = {plan.name: plan.table for plan in plans}
    changed: dict[str, dict[str, int]] = {}
    for dataset in ref.order if alone is None else [alone]:
        if dataset not in built:
            return Outcome(FAILS, failure=f"the spliced project builds no {dataset}")
        result = compare.compare_tables(dataset, ref.plans[dataset].table, built[dataset])
        if result.problems:
            changed[dataset] = {"(structure)": len(result.problems)}
        columns = {name: count for name, count in sorted(result.by_column.items()) if count}
        if columns:
            changed.setdefault(dataset, {}).update(columns)
    return Outcome(CHANGED if changed else SAME, changed)


def _cause(ref: Reference, error: str) -> str:
    """The runner's error, with yamaa's own first issue when the spliced project does not
    check: a specification yamaa cannot resolve drops out of the project, and the runner then
    names only the input another one misses."""
    import yamaa

    said = error
    try:
        found = yamaa.project(str(ref.folder / Path(ref.project).parent / PROJECT)).check()
    except yamaa.Error as failure:
        found = failure
    text = str(found)
    if "failed" in text.split("\n", 1)[0]:
        first = next((line for line in text.splitlines() if line.startswith("first issue:")),
                     "")
        said = f"{first.removeprefix('first issue: ')} ({error})" if first else said
    # Paths of the work folder are not part of the result (rule R4).
    said = said.replace(str(ref.folder) + "/", "")
    return said[:500]


# ---- the check ------------------------------------------------------------------------


@dataclass
class Report:
    kit: str
    standard: tuple[str, str]
    decisions: list[Decision]
    groups: list[dict] = field(default_factory=list)
    joint: Outcome | None = None
    others: list[dict] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    counts: dict = field(default_factory=dict)
    entries: list[dict] = field(default_factory=list)
    # Decisions whose probe changes nothing, held by an other value that changes a cell.
    held_by_others: list[list[str]] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        held = {key[0] for key in self.held_by_others}
        return (not self.problems and self.joint is not None and self.joint.level == SAME
                and all(group["outcome"]["level"] == SAME for group in self.groups)
                and all(probe["level"] == CHANGED or entry in held for group in self.groups
                        for entry, probe in group.get("probes", {}).items()))

    def as_dict(self) -> dict:
        return {"kit": self.kit, "standard": list(self.standard),
                "passed": self.passed, "problems": self.problems,
                "counts": self.counts, "decisions": self.entries,
                "groups": self.groups,
                "joint": None if self.joint is None else self.joint.as_dict(),
                "others": self.others, "held_by_others": self.held_by_others}


def classify(records: list[dict], decisions: list[Decision], sockets: Sockets,
             ref: Reference, covered: dict[Key, bool]) -> tuple[list[dict], dict]:
    """Every record of the kit with its kind, and the counts."""
    by_key = {decision.key: decision for decision in decisions}
    reach = reached([d for d in decisions if d.adam and d.key[0] not in sockets.aside()],
                    sockets, ref)
    entries = []
    for record in records:
        key = (record["id"], record["unit"])
        entry = {"id": key[0], "unit": key[1], "status": record.get("status")}
        if key[0].startswith("custom:"):
            entry["kind"] = "custom"
            given = sorted(f"{dataset}.{name}" for (dataset, name), give in sockets.gives.items()
                           if give.record == key[0])
            if given:
                entry["gives"] = given
            carried = sorted(f"{dataset}.{name}" for (dataset, name), take
                             in sockets.takes.items() if take.record == key[0])
            if carried:
                entry["takes"] = carried
        elif key in by_key and by_key[key].adam:
            if key[0] in sockets.outside:
                entry["kind"] = "outside"
                entry["where"] = list(sockets.outside[key[0]].ars)
            else:
                entry["kind"] = "adam"
                entry["variables"] = reach[key]
                entry["covered"] = covered.get(key, False)
        elif key[1].startswith("mod-"):
            entry["kind"] = "no_adam"
        else:
            entry["kind"] = "table"
        entries.append(entry)
    counts: dict[str, int] = {"records": len(entries)}
    for entry in entries:
        name = entry["kind"]
        if name == "adam":
            name = "adam_covered" if entry["covered"] else "adam_not_covered"
        counts[name] = counts.get(name, 0) + 1
    read = {variable for entry in entries for variable in entry.get("variables") or []}
    counts["datasets_without_record"] = sorted(
        dataset for dataset in ref.order
        if not any(variable.startswith(dataset + ".") for variable in read)
        and not any(b.startswith(f"adam:{dataset}.") for r in records
                    for b in r.get("binds") or []))
    return entries, counts


# A build of child specs: `build(children)`, or `build(children, alone)` for the probe of a
# record taken by a socket of rows (`spliced`).
Build = Callable[..., Outcome]


def rows_dataset(decision: Decision, sockets: Sockets) -> str | None:
    """The dataset of the socket of rows that takes a row template of a decision's fragment,
    if one does: the probe of the decision builds that dataset alone."""
    return next((dataset for dataset, rows in sorted(sockets.rows.items())
                 if rows.house in templates(decision, dataset)), None)


def judge(report: Report, checked: list[Decision], sockets: Sockets, ref: Reference,
          house: houses.House, build: Build, out: Out = print) -> dict[Key, bool]:
    """Build every group, probe every decision of it, build all at once; per decision,
    whether it is covered.

    A decision is covered when its group's build and the joint build leave every cell
    unchanged, and its probe (its fragment columns written as missing values) changes at
    least one: a fragment that reaches no compared cell would hold for any value, so it is
    `inert`, not covered (review of std-2a, F2). The probe of a decision taken by a socket of
    rows builds the socket's dataset alone (`rows_dataset`; ADR-025, amendment under ADR-051,
    step 2)."""
    covered: dict[Key, bool] = {}
    sockets = with_house(sockets, house, ref.sdtm_columns)
    for number, group in enumerate(groups(checked, sockets), start=1):
        outcome = build(child_specs(group, sockets, ref, house))
        out(f"by result: group {number} ({', '.join(d.label for d in group)}): "
            f"{_said(outcome)}")
        probes = {}
        for decision in group:
            children = child_specs(group, sockets, ref, house, nulled=decision.key)
            alone = rows_dataset(decision, sockets)
            probe = build(children) if alone is None else build(children, alone)
            probes[decision.key[0]] = {"level": probe.level, "cells": probe.cells}
            if alone is not None:
                probes[decision.key[0]]["alone"] = alone
            said = (f"{probe.cells} cells change" if probe.level == CHANGED
                    else "no cell changes: inert, not held" if probe.level == SAME
                    else f"fails: {probe.failure}")
            where = "" if alone is None else f"; {alone} built alone"
            out(f"by result: probe {decision.key[0]} (its columns missing{where}): {said}")
            covered[decision.key] = outcome.level == SAME and probe.level == CHANGED
        report.groups.append({"group": number, "decisions": [list(d.key) for d in group],
                              "outcome": outcome.as_dict(), "probes": probes})
    report.joint = build(child_specs(checked, sockets, ref, house))
    out(f"by result: all {len(checked)} decisions at once: {_said(report.joint)}")
    if report.joint.level != SAME:
        covered = dict.fromkeys(covered, False)
    return covered


def check(root: Path, kit_id: str, others: bool = False, out: Out = print,
          work: Path | None = None, records: list[dict] | None = None) -> Report:
    """The check by result of the catalog records of a kit (`records`: in place of the
    kit's own, for a planted defect)."""
    kit = kits.load_kit(root, kit_id)
    if kit.standard is None:
        raise ByResultError(f"the kit {kit_id} names no standard")
    catalog, house = houses.load_pair(root, *kit.standard)
    sockets = load_sockets(root, kit)
    if records is None:
        records = [r for name in kit.decisions
                   for r in records_of.load(root / "kits" / kit_id / name)]
    owned = work is None
    work = work or Path(tempfile.mkdtemp(prefix="specfirst-byresult-"))
    try:
        ref = reference(root, kit, work / "kit")
        sockets = with_house(sockets, house, ref.sdtm_columns)
        decisions = [decision_of(catalog, record) for record in module_records(records)]
        with_adam = [d for d in decisions if d.adam]
        report = Report(kit_id, kit.standard, with_adam)
        report.problems = vector_problems(catalog, records, with_adam, sockets, ref, house,
                                          ars_files(kit, ref))
        for problem in report.problems:
            out(f"by result: problem: {problem}")
        checked = [d for d in with_adam if d.key[0] not in sockets.aside()]
        covered: dict[Key, bool] = {}
        if not report.problems:
            covered = judge(report, checked, sockets, ref, house,
                            lambda children, alone=None: spliced(children, ref, alone), out)
            if others:
                report.others = other_values(catalog, records, checked, sockets, ref, house,
                                             out)
                covered = held_by_others(report, covered, out)
        report.entries, report.counts = classify(records, decisions, sockets, ref, covered)
        return report
    finally:
        if owned:
            shutil.rmtree(work, ignore_errors=True)


def held_by_others(report: Report, covered: dict[Key, bool], out: Out = print
                   ) -> dict[Key, bool]:
    """A decision whose group's build and the joint build leave every cell unchanged and
    whose probe changes nothing is covered when an other value of it changes a cell: its
    value means what a missing value means, so the probe cannot show the reach, and the
    other value does (std-2c2: `ae.teae.no_start` = `not_emergent`, a flag's N)."""
    if report.joint is None or report.joint.level != SAME:
        return covered
    found = dict(covered)
    for group in report.groups:
        if group["outcome"]["level"] != SAME:
            continue
        for key in group["decisions"]:
            key = tuple(key)
            if found.get(key) or group["probes"].get(key[0], {}).get("level") != SAME:
                continue
            moved = [item for item in report.others
                     if (item["id"], item["unit"]) == key and item["level"] == CHANGED]
            if moved:
                found[key] = True
                out(f"by result: {key[0]}: the probe changes nothing; held by an other value "
                    f"that changes {moved[0]['cells']} cells")
                report.held_by_others.append(list(key))
    return found


def ars_files(kit: kits.Kit, ref: Reference) -> list[dict]:
    """The ARS files of the kit's result sets, as assembled."""
    return [json.loads((ref.folder / result.ars).read_text(encoding="utf-8"))
            for result in kit.results]


def vector_problems(catalog: catalogs.Catalog, records: list[dict], decisions: list[Decision],
                    sockets: Sockets, ref: Reference, house: houses.House,
                    ars: list[dict] | None = None) -> list[str]:
    """`problems` of the decisions of a kit's records whose fragments write into ADaM, with
    the kit's custom records and the other values of the decisions; with the kit's ARS
    files, the records taken outside ADaM held against them."""
    custom = {r["id"]: frozenset(r.get("binds") or ()) for r in records
              if r["id"].startswith("custom:")}
    sockets = with_house(sockets, house, ref.sdtm_columns)
    by_key = {(r["id"], r["unit"]): r for r in records}
    checked = {d.key for d in decisions if d.key[0] not in sockets.aside()}
    alternatives = [decision_of(catalog, by_key[d.key], value) for d in decisions
                    if d.key in by_key and d.key in checked
                    for value in compiler.other_values(catalog, d.key[0], d.value)]
    found = problems(decisions, sockets, ref, house, custom, alternatives)
    found += rows_problems(sockets, decisions, ref, house)
    if ars is not None:
        found += outside_problems(sockets, decisions, records, ars)
    return found


def _said(outcome: Outcome) -> str:
    if outcome.level == SAME:
        return "every cell of every dataset unchanged"
    if outcome.level == FAILS:
        return f"fails: {outcome.failure}"
    parts = [f"{dataset} " + ", ".join(f"{column} {cells}" for column, cells in columns.items())
             for dataset, columns in outcome.changed.items()]
    return f"{outcome.cells} cells changed: " + "; ".join(parts)


def other_values(catalog: catalogs.Catalog, records: list[dict], checked: list[Decision],
                 sockets: Sockets, ref: Reference, house: houses.House,
                 out: Out) -> list[dict]:
    """Every other value of every checked decision, swapped in with its group."""
    found = []
    sockets = with_house(sockets, house, ref.sdtm_columns)
    by_key = {(r["id"], r["unit"]): r for r in records}
    for group in groups(checked, sockets):
        for decision in group:
            for value in compiler.other_values(catalog, decision.key[0], decision.value):
                other = decision_of(catalog, by_key[decision.key], value)
                members = [other if d.key == decision.key else d for d in group]
                outcome = spliced(child_specs(members, sockets, ref, house), ref)
                item = {"id": decision.key[0], "unit": decision.key[1], "value": value,
                        **outcome.as_dict(), "cells": outcome.cells}
                found.append(item)
                out(f"by result: other value {decision.key[0]} = "
                    f"{json.dumps(value, sort_keys=True)}: {_said(outcome)}")
    return found


def lines(report: Report) -> list[str]:
    """The summary of a report."""
    counts = report.counts
    said = [f"by result on {report.kit} ({report.standard[0]}, {report.standard[1]}): "
            f"{counts.get('records', 0)} records"]
    for name in ("adam_covered", "adam_not_covered", "outside", "no_adam", "table", "custom"):
        said.append(f"  {name:18s} {counts.get(name, 0)}")
    said.append("  datasets no record reaches: "
                + (", ".join(counts.get("datasets_without_record") or []) or "none"))
    probes = [probe for group in report.groups for probe in group.get("probes", {}).values()]
    if probes:
        # changed: the record's fragment reaches a compared cell; same: it reaches none
        # (inert, not held); fails: the build cannot take its columns missing.
        said.append(f"  probes             {len(probes)}: " + ", ".join(
            f"{sum(1 for p in probes if p['level'] == level)} {level}"
            for level in (CHANGED, SAME, FAILS)))
    if report.held_by_others:
        # A probe that changes nothing, held by an other value that changes a cell.
        said.append(f"  held by an other value {len(report.held_by_others)}: "
                    + ", ".join(key[0] for key in report.held_by_others))
    if report.others:
        # changed: the data separate the value at ADaM; same: they do not; fails: the
        # reference cannot take the value (a column or a value it lacks).
        levels = {level: sum(1 for item in report.others if item["level"] == level)
                  for level in (CHANGED, SAME, FAILS)}
        said.append(f"  other values       {len(report.others)}: "
                    + ", ".join(f"{count} {level}" for level, count in levels.items()))
    return said


def write(report: Report, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report.as_dict(), indent=1, sort_keys=True) + "\n",
                    encoding="ascii", newline="\n")


def default_path(root: Path, kit_id: str) -> Path:
    return build_dir(root) / "byresult" / f"{kit_id}.json"


def run(root: Path, kit_id: str, others: bool = False, out_file: Path | None = None,
        out: Out = print) -> int:
    """`specfirst check <kit> --by-result [--others]`."""
    try:
        report = check(root, kit_id, others, out)
    except (ByResultError, kits.KitError) as error:
        out(f"by result: FAIL ({error})")
        return 1
    path = out_file or default_path(root, kit_id)
    write(report, path)
    for line in lines(report):
        out(line)
    out(f"by result: {'PASS' if report.passed else 'FAIL'} (report: {path})")
    return 0 if report.passed else 1
