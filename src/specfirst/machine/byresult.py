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
  fragment computes, where the two differ in form only. A socket names the
  fragment's working column the variable takes (`from`), the reference's
  text for a missing value (`missing`), or a derivation in the reference's
  own terms that reads fragment columns (`derivation`), always with its
  reason (`why`).

Then the project is built in memory and every dataset is compared with the
reference build, cell by cell (`compare.compare_tables`: 1e-10 for
numbers, text and dates exactly). A record is covered when the build of
its group leaves every cell unchanged, and so does the build of all groups
at once.

Records are grouped when one fragment reads a working column or an
intermediate that another writes (the treatment end date reads the
end-of-study record), or when one socket reads the columns of two
(treatment emergence reads the start and the end of the window).

What the sockets file may not do (`problems`): name a variable the
reference does not have; take a variable from nothing a fragment of the
vector writes; leave a record whose fragment writes into ADaM untaken (its
columns would be added and read by nothing, so the check would hold for
any value); bring a name the reference already has. A record whose
decision the reference takes outside ADaM (in its ARS data subsets, say)
is listed under `outside` with where, and counted apart.

Other values (`others`): every other value of a record (the alternatives
with their examples, `compiler.other_values`) is swapped in the same way,
and the changed cells are counted. A value that changes nothing on these
data cannot be told from the record's own (the data do not separate them
at ADaM); a value whose fragment the reference cannot build (a column it
lacks) is `fails`. Report only.
"""

from __future__ import annotations

import copy
import json
import re
import shutil
import tempfile
from collections.abc import Callable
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

    def reads(self) -> set[str]:
        """The names of fragment columns the socket reads."""
        if self.derivation is not None:
            return words(self.derivation)
        return {self.source or self.variable}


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
class Sockets:
    path: str
    takes: dict[tuple[str, str], Take]
    bring: dict[str, dict[str, tuple[str, ...]]]  # dataset -> columns, intermediates
    outside: dict[str, str]  # entry ID -> where the reference takes the decision
    gives: dict[tuple[str, str], Give] = field(default_factory=dict)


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
    unknown = sorted(set(data) - {"sockets", "datasets", "outside"})
    if unknown:
        problems.append(f"{path}: unknown key {', '.join(unknown)}")
    takes: dict[tuple[str, str], Take] = {}
    gives: dict[tuple[str, str], Give] = {}
    bring: dict[str, dict[str, tuple[str, ...]]] = {}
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
                                                          "type", "why"}:
                problems.append(f"{where}: a socket may hold from, missing, derivation, type, "
                                "why")
                continue
            why = spec.get("why")
            if not isinstance(why, str) or not why.strip():
                problems.append(f"{where}: a socket gives its reason (`why`)")
            if "derivation" in spec and ({"from", "missing"} & set(spec)):
                problems.append(f"{where}: a derivation stands alone")
            if not ({"from", "missing", "derivation", "type"} & set(spec)):
                problems.append(f"{where}: a socket takes `from` a column, gives the text for "
                                "a `missing` value, a `derivation` or the reference's `type`")
            if "type" in spec and not (isinstance(spec["type"], str) and spec["type"]):
                problems.append(f"{where}: `type` names a type")
            takes[(dataset, variable)] = Take(dataset, variable, spec.get("from"),
                                              spec.get("missing"), spec.get("derivation"),
                                              str(why or ""), spec.get("type"))
    outside = data.get("outside") or {}
    if not isinstance(outside, dict) or not all(
            isinstance(v, str) and v.strip() for v in outside.values()):
        problems.append(f"{path}: `outside` maps an entry ID to where the reference takes it")
        outside = {}
    return Sockets(path, takes, bring, dict(outside), gives), problems


def load_sockets(root: Path, kit: kits.Kit) -> Sockets:
    if not kit.sockets:
        raise ByResultError(f"the kit {kit.id} names no sockets file (build.sockets)")
    path = root / "kits" / kit.id / kit.sockets
    with open(path, encoding="ascii") as handle:
        sockets, problems = parse_sockets(yaml.safe_load(handle), kit.sockets)
    if problems:
        raise ByResultError("; ".join(problems))
    return sockets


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

    def columns(self, dataset: str) -> set[str]:
        spec = self.plans[dataset].specification
        return {column["name"] for column in spec.get("columns") or []}

    def intermediates(self, dataset: str) -> set[str]:
        spec = self.plans[dataset].specification
        return {item["id"] for item in spec.get("intermediates") or []}

    def outputs(self, dataset: str) -> set[str]:
        return set(self.plans[dataset].columns)


def reference(root: Path, kit: kits.Kit, folder: Path) -> Reference:
    problems = kits.assemble(root, kit, folder)
    if problems:
        raise ByResultError("the kit cannot be assembled: " + "; ".join(problems[:3]))
    try:
        plans = runner.run_project(folder, kit.project, kit.sdtm)
    except runner.RunnerError as error:
        raise ByResultError(f"the reference does not build: {error}") from error
    return Reference(folder, kit.project, kit.sdtm, {plan.name: plan for plan in plans},
                     [plan.name for plan in plans])


# ---- the problems of a vector and its sockets -----------------------------------------


def house_parts(house: houses.House, dataset: str) -> tuple[dict, dict]:
    """The columns and intermediates of the house parent spec of a dataset, by name."""
    meta = house.adam.get(dataset)
    if meta is None:
        return {}, {}
    parent = house.read(meta["parent"])
    return ({column["name"]: column for column in parent.get("columns") or []},
            {item["id"]: item for item in parent.get("intermediates") or []})


def problems(decisions: list[Decision], sockets: Sockets, ref: Reference,
             house: houses.House, custom: frozenset[str] = frozenset(),
             others: list[Decision] = ()) -> list[str]:
    """What makes the check of these decisions with these sockets meaningless or wrong.

    `custom`: the IDs of the kit's custom records, the only records a given column may
    stand for. `others`: the decisions with the other values of the records; a given column
    may serve their fragments only.
    """
    found = []
    read: dict[str, set[str]] = {}
    for decision in [*decisions, *others]:
        for dataset, names in decision.read().items():
            read.setdefault(dataset, set()).update(names)
    written: dict[str, set[str]] = {}
    for decision in decisions:
        for dataset, names in decision.written().items():
            written.setdefault(dataset, set()).update(names)
            if dataset not in ref.plans:
                found.append(f"{decision.label} writes into {dataset}, which the reference "
                             "does not build")
                continue
            clash = sorted(name for name in names if name.startswith("_")
                           and name in ref.columns(dataset) | ref.intermediates(dataset))
            if clash:
                found.append(f"{decision.label}: the reference already has {clash}")
    for (dataset, variable), take in sorted(sockets.takes.items()):
        if dataset not in ref.plans or variable not in ref.outputs(dataset):
            found.append(f"socket {dataset}.{variable}: not a variable of the reference")
            continue
        if not take.reads() & written.get(dataset, set()):
            found.append(f"socket {dataset}.{variable}: reads nothing a fragment of the "
                         "vector writes")
    for dataset, parts in sorted(sockets.bring.items()):
        columns, intermediates = house_parts(house, dataset)
        for name in parts["columns"]:
            if name not in columns:
                found.append(f"bring {dataset}.{name}: not a column of the house parent")
            elif dataset in ref.plans and name in ref.columns(dataset):
                found.append(f"bring {dataset}.{name}: the reference has it already")
        for name in parts["intermediates"]:
            if name not in intermediates:
                found.append(f"bring {dataset}.{name}: not an intermediate of the house parent")
            elif dataset in ref.plans and name in ref.intermediates(dataset):
                found.append(f"bring {dataset}.{name}: the reference has it already")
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
    reach = reached(decisions, sockets, ref)
    for decision in decisions:
        if decision.key[0] in sockets.outside:
            continue
        if not reach[decision.key]:
            found.append(f"{decision.label}: its fragment writes into ADaM, and no variable "
                         "of the reference takes it (a socket, a variable of the same name, "
                         "a fragment that reads it, or `outside`)")
    known = {decision.key[0] for decision in decisions}
    found += [f"outside {entry}: not a record of the vector with an ADaM fragment"
              for entry in sorted(sockets.outside) if entry not in known]
    return found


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
    return sorted(found)


def reached(decisions: list[Decision], sockets: Sockets, ref: Reference) -> dict[Key, list[str]]:
    """Per decision, the variables of the reference its fragment reaches.

    Directly (`taken`), or through the fragment of another decision that reads what it
    writes: the start of treatment reaches TRTSDT through the imputation of the date.
    """
    found = {d.key: set(taken(d, sockets, ref)) for d in decisions}
    written = {d.key: d.written() for d in decisions}
    read = {d.key: d.read() for d in decisions}
    changed = True
    while changed:
        changed = False
        for d in decisions:
            for e in decisions:
                if e.key == d.key or not found[e.key] - found[d.key]:
                    continue
                if any(names & written[d.key].get(dataset, set())
                       for dataset, names in read[e.key].items()):
                    found[d.key] |= found[e.key]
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
    found: dict[int, list[Decision]] = {}
    for i, decision in enumerate(decisions):
        found.setdefault(find(i), []).append(decision)
    return [found[k] for k in sorted(found, key=lambda k: min(
        i for i in range(len(decisions)) if find(i) == k))]


# ---- the spliced build ----------------------------------------------------------------


def child_specs(group: list[Decision], sockets: Sockets, ref: Reference,
                house: houses.House) -> dict[str, dict]:
    """The child spec of every dataset a group writes into, by dataset."""
    children: dict[str, dict] = {}
    for dataset in ref.order:
        bodies = [d.adam[dataset] for d in group if d.adam.get(dataset)]
        if not bodies:
            continue
        written = set().union(*(d.written().get(dataset, set()) for d in group))
        columns_of, intermediates_of = house_parts(house, dataset)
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
        takes = {variable: take for (where, variable), take in sockets.takes.items()
                 if where == dataset and take.reads() & written}
        # A socket of a type only keeps the fragment's column and gives it the reference's
        # type; one of a missing text only reads the fragment's column under another name.
        retyped = {variable: take.type for variable, take in takes.items()
                   if take.type and take.source is None and take.missing is None
                   and take.derivation is None}
        renamed = {variable for variable, take in takes.items()
                   if take.missing is not None and take.source is None}
        for body in bodies:
            intermediates += copy.deepcopy(body.get("intermediates") or [])
            rows += copy.deepcopy(body.get("rows") or [])
            for column in copy.deepcopy(body.get("columns") or []):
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
            else:
                source = take.source or RENAMED + variable
                derivation = source if take.missing is None else {"case": [
                    {"when": f"{source} IS NULL", "then": take.missing},
                    {"otherwise": source}]}
            column = {"name": variable, "derivation": derivation}
            if take.type:
                column["type"] = take.type
            columns.append(column)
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


def spliced(children: dict[str, dict], ref: Reference) -> Outcome:
    """Build the reference with these child specs and compare every dataset."""
    folder = ref.folder / Path(ref.project).parent
    project = yaml.safe_load((ref.folder / ref.project).read_text(encoding="utf-8"))
    specs = []
    for name in project["adam"]["specs"]:
        dataset = next((d for d in ref.order if Path(ref.plans[d].entry).name == name), None)
        if dataset in children:
            child = CHILD.format(stem=Path(name).stem)
            (folder / child).write_text(yaml.safe_dump(children[dataset], sort_keys=False),
                                        encoding="utf-8", newline="\n")
            specs.append(child)
        else:
            specs.append(name)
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
    for dataset in ref.order:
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

    @property
    def passed(self) -> bool:
        return (not self.problems and self.joint is not None and self.joint.level == SAME
                and all(group["outcome"]["level"] == SAME for group in self.groups))

    def as_dict(self) -> dict:
        return {"kit": self.kit, "standard": list(self.standard),
                "passed": self.passed, "problems": self.problems,
                "counts": self.counts, "decisions": self.entries,
                "groups": self.groups,
                "joint": None if self.joint is None else self.joint.as_dict(),
                "others": self.others}


def classify(records: list[dict], decisions: list[Decision], sockets: Sockets,
             ref: Reference, covered: dict[Key, bool]) -> tuple[list[dict], dict]:
    """Every record of the kit with its kind, and the counts."""
    by_key = {decision.key: decision for decision in decisions}
    reach = reached([d for d in decisions if d.adam], sockets, ref)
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
        elif key in by_key and by_key[key].adam:
            if key[0] in sockets.outside:
                entry["kind"] = "outside"
                entry["where"] = sockets.outside[key[0]]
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


def check(root: Path, kit_id: str, others: bool = False, out: Out = print,
          work: Path | None = None) -> Report:
    """The check by result of the catalog records of a kit."""
    kit = kits.load_kit(root, kit_id)
    if kit.standard is None:
        raise ByResultError(f"the kit {kit_id} names no standard")
    catalog, house = houses.load_pair(root, *kit.standard)
    sockets = load_sockets(root, kit)
    records = [r for name in kit.decisions
               for r in records_of.load(root / "kits" / kit_id / name)]
    owned = work is None
    work = work or Path(tempfile.mkdtemp(prefix="specfirst-byresult-"))
    try:
        ref = reference(root, kit, work / "kit")
        decisions = [decision_of(catalog, record) for record in module_records(records)]
        with_adam = [d for d in decisions if d.adam]
        report = Report(kit_id, kit.standard, with_adam)
        report.problems = vector_problems(catalog, records, with_adam, sockets, ref, house)
        for problem in report.problems:
            out(f"by result: problem: {problem}")
        checked = [d for d in with_adam if d.key[0] not in sockets.outside]
        covered: dict[Key, bool] = {}
        if not report.problems:
            for number, group in enumerate(groups(checked, sockets), start=1):
                outcome = spliced(child_specs(group, sockets, ref, house), ref)
                for decision in group:
                    covered[decision.key] = outcome.level == SAME
                report.groups.append({"group": number,
                                      "decisions": [list(d.key) for d in group],
                                      "outcome": outcome.as_dict()})
                out(f"by result: group {number} ({', '.join(d.label for d in group)}): "
                    f"{_said(outcome)}")
            report.joint = spliced(child_specs(checked, sockets, ref, house), ref)
            out(f"by result: all {len(checked)} decisions at once: {_said(report.joint)}")
            if report.joint.level != SAME:
                covered = dict.fromkeys(covered, False)
            if others:
                report.others = other_values(catalog, records, checked, sockets, ref, house,
                                             out)
        report.entries, report.counts = classify(records, decisions, sockets, ref, covered)
        return report
    finally:
        if owned:
            shutil.rmtree(work, ignore_errors=True)


def vector_problems(catalog: catalogs.Catalog, records: list[dict], decisions: list[Decision],
                    sockets: Sockets, ref: Reference, house: houses.House) -> list[str]:
    """`problems` of the decisions of a kit's records whose fragments write into ADaM, with
    the kit's custom records and the other values of the decisions."""
    custom = frozenset(r["id"] for r in records if r["id"].startswith("custom:"))
    by_key = {(r["id"], r["unit"]): r for r in records}
    alternatives = [decision_of(catalog, by_key[d.key], value) for d in decisions
                    if d.key in by_key
                    for value in compiler.other_values(catalog, d.key[0], d.value)]
    return problems(decisions, sockets, ref, house, custom, alternatives)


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
