"""The twins of the proof `other_records` (ADR-053, decisions 2 and 3).

A pair of records (`decisions.RECORD_PAIRS`) names, for one decision record and one output,
the dataset and the data subsets gold reads and those of the record's other alternative.
Every analysis the output shows that reads gold's side must be bound by the record and have
exactly one twin in the event: an analysis equal to it but for its ID, its naming, its
dataset and its data subset, which are the other side of the pair. A reference of the
analysis to itself or to another analysis of gold's side (the numerator and denominator of
a percent) is, in the twin, the reference to that analysis's own twin.

`swapped` gives the ARD with the results of the twins in the place of gold's, from which the
build makes the whole table again (`build.other_records`).
"""

from __future__ import annotations

from urllib.parse import quote

from specfirst.machine import ars
from specfirst.machine.decisions import RecordPair

# What an analysis and its twin may differ in besides the two sides of the pair.
NAMING = ("id", "name", "description", "reason", "purpose")


def of_golds_side(pair: RecordPair, analysis: dict) -> bool:
    return (analysis.get("dataset") == pair.dataset[0]
            and analysis.get("variable") == pair.variable
            and analysis.get("dataSubsetId") in dict(pair.subsets))


def _form(analysis: dict, dataset: str, subset: str | None) -> dict:
    """An analysis without its naming and its references, on a dataset and a data subset."""
    kept = {key: value for key, value in analysis.items()
            if key not in (*NAMING, "referencedAnalysisOperations")}
    return {**kept, "dataset": dataset, "dataSubsetId": subset}


def _references(analysis: dict) -> list[tuple[str, str]]:
    return [(item["referencedOperationRelationshipId"], item["analysisId"])
            for item in analysis.get("referencedAnalysisOperations") or []]


def twins(pair: RecordPair, event: ars.Event, shown: set[str], bound: set[str]
          ) -> tuple[dict[str, str], list[str]]:
    """Each analysis of `shown` that reads gold's side -> its one twin, and why the pair does
    not hold ([] when it does). `bound`: the elements the record binds."""
    subsets = dict(pair.subsets)
    alike: dict[str, list[str]] = {}  # an analysis of gold's side -> those of its form
    for name, analysis in event.analyses.items():
        if of_golds_side(pair, analysis):
            wanted = _form(analysis, pair.dataset[1], subsets[analysis["dataSubsetId"]])
            alike[name] = [other for other, item in event.analyses.items() if other != name
                           and _form(item, item.get("dataset"), item.get("dataSubsetId"))
                           == wanted]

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

    found, reasons = {}, []
    golds = sorted(name for name in shown if name in alike)
    if not golds:
        reasons.append("no analysis the output shows reads gold's side of the pair")
    for name in golds:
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
    return found, reasons


def swapped(rows: dict[str, dict], found: dict[str, str]) -> tuple[dict[str, dict], list[str]]:
    """The ARD with every result of an analysis of gold's side replaced by its twin's, under
    the IDs of gold's; and the twins without a result."""
    golds = {twin: name for name, twin in found.items()}
    made = {key: row for key, row in rows.items() if row["analysis_id"] not in found}
    seen = set()
    for key, row in rows.items():
        name = golds.get(row["analysis_id"])
        if name is None:
            continue
        seen.add(row["analysis_id"])
        rest = key[len("ard:" + quote(row["analysis_id"], safe="")):]
        own = "ard:" + quote(name, safe="") + rest
        made[own] = {**row, "id": own, "analysis_id": name}
    return made, [f"the twin {twin} has no result" for twin in sorted(set(golds) - seen)]
