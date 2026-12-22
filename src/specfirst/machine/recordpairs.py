"""The twins of the proof `other_records` (ADR-053, decisions 2 and 3).

A pair of records (`decisions.RECORD_PAIRS`) names, for one decision record and one output,
the dataset and the data subsets gold reads and those of the record's other alternative.
Every analysis the output shows that reads gold's side must be bound by the record and have
exactly one twin in the event: an analysis equal to it but for its ID, its naming, its
dataset and its data subset, which are the other side of the pair. A reference of the
analysis to itself or to another analysis of gold's side (the numerator and denominator of
a percent) is, in the twin, the reference to that analysis's own twin. Where the other side
is another dataset, a grouping on gold's dataset is, in the twin, a grouping on the other
one that equals it but for its naming: the same variable and the same groups in the same
order, by the same conditions.

`problems` is what a pair holds on every comparison of its output, with an entry or without
(`build.csr_against`): the conditions of its data subsets are those it states, so gold's side
is what the record says and not what its cells need; the output shows an analysis of gold's
side and none of the other's, which is any analysis on the other dataset where the two sides
are two datasets; and an analysis the output shows on gold's dataset, by a variable of the
pair but another data subset or none, fails: a subset forgotten in the pair would leave a
table made of both alternatives.

`swapped` gives the ARD with the results of the twins in the place of gold's, from which the
build makes the whole table again (`build.other_records`).
"""

from __future__ import annotations

from urllib.parse import quote

from specfirst.machine import ars
from specfirst.machine.decisions import RecordPair

# What an analysis and its twin may differ in besides the two sides of the pair.
NAMING = ("id", "name", "description", "reason", "purpose")


def _by_the_pair(pair: RecordPair, analysis: dict) -> bool:
    """Whether an analysis reads gold's dataset by a variable of the pair, in any records."""
    return (analysis.get("dataset") == pair.dataset[0]
            and analysis.get("variable") in pair.variables)


def of_golds_side(pair: RecordPair, analysis: dict) -> bool:
    return _by_the_pair(pair, analysis) and analysis.get("dataSubsetId") in dict(pair.subsets)


def conditions(clause: dict) -> str:
    """The conditions of a data subset as a pair states them: `DATASET.VARIABLE COMPARATOR
    value, value`, joined by the operator of their compound, a compound inside one in
    brackets."""
    if "condition" in clause:
        held = clause["condition"]
        return (f"{held['dataset']}.{held['variable']} {held['comparator']} "
                + ", ".join(str(value) for value in held.get("value") or []))
    compound = clause["compoundExpression"]
    operator = compound["logicalOperator"]
    parts = [conditions(item) if "condition" in item else f"({conditions(item)})"
             for item in compound["whereClauses"]]
    return f"NOT {' AND '.join(parts)}" if operator == "NOT" else f" {operator} ".join(parts)


def problems(pair: RecordPair, event: ars.Event, shown: set[str]) -> list[str]:
    """Why the output that shows the analyses `shown` is not made of gold's side of the pair
    as the pair states it ([] when it is)."""
    stated, found = dict(pair.where), []
    for subset in dict.fromkeys(name for sides in pair.subsets for name in sides):
        held = event.subsets.get(subset)
        if subset not in stated:
            found.append(f"the pair does not state the conditions of {subset}")
        elif held is None or conditions(held) != stated[subset]:
            found.append(f"the conditions of {subset} are not those the pair states")
    if not any(name in event.analyses and of_golds_side(pair, event.analyses[name])
               for name in shown):
        found.append("no analysis the output shows reads gold's side of the pair")
    golds, other_one = pair.dataset
    others = {other for _, other in pair.subsets}
    for name in sorted(shown & set(event.analyses)):
        analysis = event.analyses[name]
        if analysis.get("dataset") == other_one and (
                other_one != golds or analysis.get("dataSubsetId") in others):
            found.append(f"{name} reads the other side of the pair")
        elif _by_the_pair(pair, analysis) and not of_golds_side(pair, analysis):
            found.append(f"{name} reads {golds} by {analysis['variable']} with a "
                         "data subset the pair does not name: "
                         f"{analysis.get('dataSubsetId') or 'none'}")
    return found


def _on(clause: object, dataset: str) -> object:
    """A where clause, each condition on `dataset` without its name."""
    if isinstance(clause, dict):
        return {key: "" if key == "dataset" and value == dataset else _on(value, dataset)
                for key, value in clause.items()}
    return [_on(item, dataset) for item in clause] if isinstance(clause, list) else clause


def _grouping(event: ars.Event, name: str, dataset: str) -> object:
    """A grouping as the two sides must agree on it: its ID; a grouping on the analysis's own
    dataset by its variable and its groups in order, without names."""
    grouping = event.groupings.get(name) or {}
    if grouping.get("groupingDataset") != dataset:
        return name
    groups = [{key: value for key, value in _on(group, dataset).items()
               if key not in (*NAMING, "label")} for group in grouping.get("groups") or []]
    return {**{key: value for key, value in grouping.items()
               if key not in (*NAMING, "label", "groupingDataset")}, "groups": groups}


def _form(event: ars.Event, analysis: dict) -> dict:
    """An analysis without its naming, its references, its dataset and its data subset."""
    dataset = analysis["dataset"]
    kept = {key: value for key, value in analysis.items()
            if key not in (*NAMING, "dataset", "dataSubsetId", "referencedAnalysisOperations")}
    return {**kept, "orderedGroupings": [
        {**entry, "groupingId": _grouping(event, entry["groupingId"], dataset)}
        for entry in analysis.get("orderedGroupings") or []]}


def _references(analysis: dict) -> list[tuple[str, str]]:
    return [(item["referencedOperationRelationshipId"], item["analysisId"])
            for item in analysis.get("referencedAnalysisOperations") or []]


def twins(pair: RecordPair, event: ars.Event, shown: set[str], bound: set[str]
          ) -> tuple[dict[str, str], list[str]]:
    """Each analysis of `shown` that reads gold's side -> its one twin, which is no other's,
    and why the pair does not hold ([] when it does). `bound`: the elements the record binds."""
    reasons = problems(pair, event, shown)
    if reasons:
        return {}, reasons
    subsets = dict(pair.subsets)
    alike: dict[str, list[str]] = {}  # an analysis of gold's side -> those of its form
    for name, analysis in event.analyses.items():
        if of_golds_side(pair, analysis):
            side = (pair.dataset[1], subsets[analysis["dataSubsetId"]])
            alike[name] = [other for other, item in event.analyses.items() if other != name
                           and (item.get("dataset"), item.get("dataSubsetId")) == side
                           and _form(event, item) == _form(event, analysis)]

    def refers(name: str, other: str, on: frozenset) -> bool:
        """Whether the references of `other` are those of `name`, each to an analysis of
        gold's side going to a twin of it. `on`: the pairs being asked, so that an analysis
        may refer to itself."""
        mine, theirs = (_references(event.analyses[item]) for item in (name, other))
        return len(mine) == len(theirs) and all(
            own == its and (is_twin(to, its_to, on) if to in alike else to == its_to)
            for (own, to), (its, its_to) in zip(mine, theirs, strict=True))

    def is_twin(name: str, other: str, on: frozenset) -> bool:
        return (name, other) in on or (other in alike[name]
                                       and refers(name, other, on | {(name, other)}))

    found = {}
    for name in sorted(name for name in shown if name in alike):
        if f"ars:{name}" not in bound:
            reasons.append(f"{name} reads gold's side of the pair, and the record does not "
                           "bind it")
            continue
        own = [other for other in alike[name] if is_twin(name, other, frozenset())]
        if len(own) != 1:
            reasons.append(f"{name} has {len(own) or 'no'} twin{'s' if len(own) > 1 else ''} "
                           "on the other side of the pair")
        else:
            found[name] = own[0]
    golds: dict[str, list[str]] = {}
    for name, other in found.items():
        golds.setdefault(other, []).append(name)
    reasons += [f"{' and '.join(names)} have the same twin, {other}"
                for other, names in golds.items() if len(names) > 1]
    return found, reasons


def _golds_names(event: ars.Event, name: str, twin: str) -> list[dict[str, str]]:
    """For each grouping of the twin, in order: its ID and those of its groups -> gold's."""
    names = []
    for own, other in zip(event.groupings_of(event.analyses[name]),
                          event.groupings_of(event.analyses[twin]), strict=True):
        mine, theirs = (event.groupings[entry["groupingId"]] for entry in (own, other))
        names.append({theirs["id"]: mine["id"], **{
            its["id"]: group["id"] for group, its in zip(
                mine.get("groups") or [], theirs.get("groups") or [], strict=True)}})
    return names


def swapped(rows: dict[str, dict], found: dict[str, str], event: ars.Event
            ) -> tuple[dict[str, dict], list[str]]:
    """The ARD with every result of an analysis of gold's side replaced by its twin's, under
    the IDs of gold's, its groupings and groups too; and the twins without a result."""
    golds = {twin: name for name, twin in found.items()}
    made = {key: row for key, row in rows.items() if row["analysis_id"] not in found}
    seen = set()
    for key, row in rows.items():
        name = golds.get(row["analysis_id"])
        if name is None:
            continue
        seen.add(row["analysis_id"])
        parts = key[len("ard:"):].split("/")
        own = {**row, "analysis_id": name}
        for number, names in enumerate(_golds_names(event, name, row["analysis_id"]), start=1):
            for field in (f"group{number}_groupingId", f"group{number}_groupId"):
                if row.get(field) is not None:
                    own[field] = names[row[field]]
            if own.get(f"group{number}_groupId") is not None:
                parts[number + 1] = quote(own[f"group{number}_groupId"], safe="")
        own["id"] = "ard:" + "/".join([quote(name, safe=""), *parts[1:]])
        made[own["id"]] = own
    return made, [f"the twin {twin} has no result" for twin in sorted(set(golds) - seen)]
