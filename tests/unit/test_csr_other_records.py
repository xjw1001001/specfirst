"""real-5 (ADR-053, decisions 2 and 3): the proof `other_records` of a cell of a grid.

The CSR's program read other records than gold does. A pair in code
(`decisions.RECORD_PAIRS`) names both sides for one record and one output; the whole table
is built again with every analysis of gold's side replaced by its twin, and every cell of
that table equals the CSR or has an entry of another decision whose proof holds.

On the toy event of tests/toy_results.py with two subjects more who have an event that is
not treatment-emergent, S3 in arm A and S7 in arm B (worked out by hand):

    arm                        A          B
    subjects of the set        4          3
    treatment-emergent         S1, S2     S5, S6       gold
    any event                  S1 to S3   S5 to S7     the other alternative
"""

from __future__ import annotations

import copy

import pytest
import toy_displays as displays
import toy_results as toy
import yaml

from specfirst.machine import ars, build, csr, decisions, grid, layout

RECORD = "custom:which-events"
OUTPUT = displays.OUTPUT
PAIR = decisions.RecordPair(dataset=("ADAE", "ADAE"), subsets=(("TEAE", "ANY"),),
                            variables=("USUBJID",),
                            where=(("TEAE", 'ADAE.TRTEMFL EQ ["Y"]'),
                                   ("ANY", 'ADAE.TRTEMFL IN ["Y", "N"]')),
                            value={"rule": "treatment_emergent"})
ADAE = {key: [*values, *more] for (key, values), more in zip(toy.ADAE.items(), (
    ["S3", "S7"], ["N", "N"], ["GI", "GI"], ["NAUSEA", "NAUSEA"]), strict=True)}
LAYOUT = {"layout": 0, "output": OUTPUT, "columns": {"grouping": "ARM"}, "rows": [
    {"kind": "header", "cell": "{N}",
     "parts": {"N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "(N=XX)"}}},
    {"kind": "analyses", "cell": "{n} {pct}",
     "parts": {"n": {"operation": "M_CAT_n", "pattern": "XX"}, "pct": {"operation": "M_CAT_pct"}},
     "analyses": ["A_TEAE", "A_AE"]}]}
# The cells of the row of A_TEAE in arms A and B: the pair changes them, and no other.
CELLS = (f"cell:{OUTPUT}/r2/c1", f"cell:{OUTPUT}/r2/c2")


def twin(analysis_id: str = "A_TEAE_ANY", **changed) -> dict:
    return {**toy.analysis(analysis_id, "M_CAT", "ADAE", "USUBJID", [("ARM", True)],
                           analysisSetId="SAF", dataSubsetId="ANY",
                           **toy.percent_of(analysis_id, "A_N")), **changed}


def event_data(twins: list[dict] | None = None) -> dict:
    data = displays.event_data()
    # The row A_AE reads another variable of the same records, as the mean of Table 14-3.12
    # does beside its baseline: it is no analysis of the pair.
    next(item for item in data["analyses"] if item["id"] == "A_AE").update(
        variable="AEDECOD", dataSubsetId="TEAE")
    data["dataSubsets"].append({"id": "ANY", "name": "Any event",
                                **toy.condition("ADAE", "TRTEMFL", "IN", "Y", "N")})
    data["analyses"] += [twin()] if twins is None else twins
    return data


class Case:
    """A toy event run by the engine, its grid, and the CSR's print of a layout's table."""

    def __init__(self, root, twins: list[dict] | None = None):
        data = event_data(twins)
        self.event = ars.index(data)
        assert self.event.problems == []
        self.rows = toy.run(root, data, given=toy.tables(adae=ADAE))
        self.layout = layout.parse(copy.deepcopy(LAYOUT))
        self.made = grid.build(self.event, self.layout, self.rows)

    def printed(self, changed: dict[str, str] | None = None) -> dict:
        """The CSR's table: the twin's texts in the row of A_TEAE, a cell of `changed` (its
        ID) printed otherwise."""
        texts = {CELLS[0]: "3 ( 75.0)", CELLS[1]: "3 (100.0)", **(changed or {})}
        header, *lines = self.made["rows"]
        return {"table": "9-9.99", "titles": list(self.made["titles"]),
                "population": "Safety set", "stub": header["label"],
                "columns": [{"label": column["label"], "count": cell["text"]} for column, cell
                            in zip(self.made["columns"], header["cells"], strict=True)],
                "lines": [{"label": row["label"], "cells": [
                    texts.get(f"cell:{OUTPUT}/r{number}/c{at}", cell["text"])
                    for at, cell in enumerate(row["cells"], start=1)]}
                    for number, row in enumerate(lines, start=2)],
                "footnotes": list(self.made["footnotes"])}

    def against(self, entries: list[dict], table: dict | None = None,
                records: dict | None = None) -> csr.Comparison:
        return build.csr_against(self.made, table or self.printed(), self.event, self.layout,
                                 self.rows, entries, records or RECORDS)


RECORDS = {RECORD: {"id": RECORD, "value": {"rule": "treatment_emergent"},
                    "binds": ["ars:A_TEAE", "ars:A_TEAE_ANY"]},
           "custom:other": {"id": "custom:other", "binds": ["ars:A_AE"]}}
# Gold's texts of the two cells, which their entries name by hash.
OURS = {CELLS[0]: "2 ( 50.0)", CELLS[1]: "2 ( 66.7)"}


def entry(cell: str, theirs: str, **changed) -> dict:
    return {"cell": cell, "csr": theirs, "class": "rule_choice", "decision": RECORD,
            "proof": {"kind": "other_records",
                      "ours_sha256": csr.text_sha256(OURS.get(cell, "x"))}, **changed}


ENTRIES = [entry(CELLS[0], "3 ( 75.0)"), entry(CELLS[1], "3 (100.0)")]


@pytest.fixture(autouse=True)
def pairs(monkeypatch):
    monkeypatch.setattr(decisions, "RECORD_PAIRS", {(RECORD, OUTPUT): PAIR})


@pytest.fixture(scope="module")
def case(root):
    return Case(root)


def test_the_cells_of_the_other_records_are_classified(case):
    kept = copy.deepcopy(case.made)
    found = case.against(ENTRIES)
    assert found.problems == [] and case.made == kept
    assert found.classified == dict.fromkeys(CELLS, "rule_choice")
    assert set(found.proofs.values()) == {"other_records"}
    assert any("by other_records: 2" in line for line in found.lines())


def test_without_an_entry_the_cells_have_no_class(case):
    found = case.against([])
    assert len(found.problems) == 2 and found.classified == {}
    assert not any("other_records" in line for line in found.lines())


def test_a_cell_that_still_differs_fails_every_entry_of_the_pair(case):
    """The CSR follows gold in arm B: the pair would mend one cell and break another."""
    ours = case.made["rows"][1]["cells"][1]["text"]
    found = case.against(ENTRIES[:1], case.printed({CELLS[1]: ours}))
    assert found.classified == {}
    assert any("the table of the other records" in p and CELLS[1] in p for p in found.problems)


def test_a_cell_of_another_decision_may_differ_in_that_table_too(case):
    """An entry of another decision holds in the table of the other records as in ours."""
    other = f"cell:{OUTPUT}/r3/c1"
    text = case.made["rows"][2]["cells"][0]["text"]  # the row A_AE, "n ( xx.x)"
    printed = text.replace(".0)", ")")
    assert printed != text
    table = case.printed({other: printed})
    more = entry(other, printed, decision="custom:other",
                 proof={"kind": "other_pattern", "patterns": {"pct": "( XX)"}})
    assert case.against([*ENTRIES, more], table).problems == []
    assert case.against(ENTRIES, table).classified == {}


def test_an_entry_for_a_cell_that_equals_the_csr_is_a_problem(case):
    equal = f"cell:{OUTPUT}/r3/c1"
    found = case.against([*ENTRIES, entry(equal, "x")])
    assert any(equal in p and "does not differ" in p for p in found.problems)


def test_an_entry_names_the_text_the_csr_prints(case):
    found = case.against([entry(CELLS[0], "2 ( 50.0)"), ENTRIES[1]])
    assert set(found.classified) == {CELLS[1]}


# Plant -> (the twins of the event, the binds of the record, what the reason says).
BOUND = ["ars:A_TEAE", "ars:A_TEAE_ANY"]
PLANTS = {
    "no twin": ([], BOUND[:1], "no twin"),
    "two twins": ([twin(), twin("A_TEAE_ANY2")], BOUND, "2 twins"),
    "a twin of another set": ([twin(analysisSetId=None)], BOUND, "no twin"),
    "a twin of another method": ([twin(methodId="M_N", referencedAnalysisOperations=[])], BOUND,
                                 "no twin"),
    "a twin of another variable": ([twin(variable="AEDECOD")], BOUND, "no twin"),
    "a twin with another grouping": ([twin(orderedGroupings=[
        {"order": 1, "groupingId": "SEX", "resultsByGroup": True}])], BOUND, "no twin"),
    "a twin with a parameter": ([twin(programmingCode={
        "context": "x", "parameters": [{"name": "p", "value": ["1"]}]})], BOUND, "no twin"),
    "a twin whose percent refers to the analysis it is for": (
        [twin(**toy.percent_of("A_TEAE", "A_N"))], BOUND, "no twin"),
}


@pytest.mark.parametrize("plant", list(PLANTS))
def test_a_twin_differs_in_its_records_alone(root, plant):
    twins, bound, said = PLANTS[plant]
    data = event_data(twins)
    if plant == "a twin of another set":
        for item in data["analyses"]:
            if item["id"] == "A_TEAE_ANY":
                del item["analysisSetId"]
    found = recordpairs_reasons(data, bound)
    assert len(found) == 1 and said in found[0] and "A_TEAE" in found[0]


def recordpairs_reasons(data: dict, bound: list[str], shown=("A_N", "A_TEAE", "A_AE")
                        ) -> list[str]:
    from specfirst.machine import recordpairs

    _, reasons = recordpairs.twins(PAIR, data_index(data), set(shown), set(bound))
    return reasons


def data_index(data: dict) -> ars.Event:
    event = ars.index(data)
    assert event.problems == []
    return event


def test_an_analysis_of_golds_side_the_record_does_not_bind_fails(root):
    """The base session's second change: a record cannot leave out the analysis that does
    not fit."""
    second = dict(toy.analysis("A_TEAE2", "M_CAT", "ADAE", "USUBJID", [("ARM", True)],
                               analysisSetId="SAF", dataSubsetId="TEAE",
                               **toy.percent_of("A_TEAE2", "A_N")))
    data = event_data([twin(), second])
    assert recordpairs_reasons(data, BOUND) == []
    found = recordpairs_reasons(data, BOUND, ("A_N", "A_TEAE", "A_TEAE2"))
    assert len(found) == 1 and "A_TEAE2" in found[0] and "does not bind" in found[0]


def test_two_analyses_of_golds_side_do_not_share_a_twin(root):
    """An analysis that takes the subset of another one by mistake is then equal to it but for
    its name; the one twin of both could give its results to one of them only."""
    second = dict(toy.analysis("A_TEAE2", "M_CAT", "ADAE", "USUBJID", [("ARM", True)],
                               analysisSetId="SAF", dataSubsetId="TEAE",
                               **toy.percent_of("A_TEAE2", "A_N")))
    found = recordpairs_reasons(event_data([twin(), second]), [*BOUND, "ars:A_TEAE2"],
                                ("A_N", "A_TEAE", "A_TEAE2"))
    assert found == ["A_TEAE and A_TEAE2 have the same twin, A_TEAE_ANY"]


@pytest.mark.parametrize(("subset", "variable", "holds"), [
    ("SERIOUS", "USUBJID", False),  # a subset forgotten in the table of pairs
    (None, "USUBJID", False),  # every record of the dataset
    ("SERIOUS", "AEDECOD", False),  # by a variable the pair does not name (review, G3)
    ("TEAE", "AEDECOD", True),  # no analysis of the pair, on gold's side
])
def test_an_analysis_on_golds_dataset_with_another_subset_fails(root, subset, variable, holds):
    """The base session's tightening (2026-12-21): a data subset forgotten in the table of
    pairs would leave a table made of both alternatives, and nothing would say so."""
    changed = {} if subset is None else {"dataSubsetId": subset}
    more = toy.analysis("A_MORE", "M_CAT", "ADAE", variable, [("ARM", True)],
                        analysisSetId="SAF", label="More", **changed,
                        **toy.percent_of("A_MORE", "A_N"))
    data = event_data([twin(), more])
    data["dataSubsets"].append({"id": "SERIOUS", "name": "Serious events",
                                **toy.condition("ADAE", "AESOC", "EQ", "CARD")})
    # Bound or not: the record cannot make it one of the pair.
    for bound in (BOUND, [*BOUND, "ars:A_MORE"]):
        assert recordpairs_reasons(data, bound) == []  # the output does not show it
        found = recordpairs_reasons(data, bound, ("A_N", "A_TEAE", "A_AE", "A_MORE"))
        if holds:
            assert found == []
        else:
            assert len(found) == 1, found
            assert "A_MORE" in found[0] and "a data subset the pair does not name" in found[0]


# ---- what a pair holds on every comparison of its output (the review of real-5, F1, F2) ----

@pytest.mark.parametrize(("subset", "change", "said"), [
    ("TEAE", {"condition": {"dataset": "ADAE", "variable": "AESOC", "comparator": "EQ",
                            "value": ["CARD"]}}, "TEAE"),
    ("ANY", {"condition": {"dataset": "ADAE", "variable": "TRTEMFL", "comparator": "NE",
                           "value": ["X"]}}, "ANY"),
    ("TEAE", {"compoundExpression": {"logicalOperator": "AND", "whereClauses": [
        {"level": 2, "order": 1, "condition": {"dataset": "ADAE", "variable": "TRTEMFL",
                                               "comparator": "EQ", "value": ["Y"]}},
        {"level": 2, "order": 2, "condition": {"dataset": "ADAE", "variable": "AESOC",
                                               "comparator": "EQ", "value": ["CARD"]}}]}},
     "TEAE"),
])
def test_other_conditions_of_a_side_fail(root, subset, change, said):
    """F1: the subsets were held by their IDs alone, so gold cut to fewer records was
    explained by the record, once its cells had entries."""
    data = event_data()
    held = next(item for item in data["dataSubsets"] if item["id"] == subset)
    held.pop("condition")
    held.update(change)
    found = recordpairs_reasons(data, BOUND)
    assert len(found) == 1 and f"the conditions of {said}" in found[0], found


def test_a_pair_states_the_conditions_of_each_of_its_subsets():
    from specfirst.machine import recordpairs

    event = data_index(event_data())
    for left_out in ("TEAE", "ANY"):
        short = decisions.RecordPair(PAIR.dataset, PAIR.subsets, PAIR.variables, tuple(
            item for item in PAIR.where if item[0] != left_out), PAIR.value)
        found = recordpairs.problems(short, event, {"A_N", "A_TEAE", "A_AE"})
        assert len(found) == 1 and left_out in found[0]


def test_a_table_that_shows_the_other_side_fails_without_an_entry(case):
    """F2: with the twin in the layout every cell equals the CSR and no entry is left, so
    gold would have the CSR's rule against its own record, and nothing would say so."""
    other = copy.deepcopy(LAYOUT)
    label = case.made["rows"][1]["label"]
    other["rows"][1]["analyses"] = [{"id": "A_TEAE_ANY", "label": label}, "A_AE"]
    shown = layout.parse(other)
    made = grid.build(case.event, shown, case.rows)

    def compared(records: dict) -> csr.Comparison:
        return build.csr_against(made, case.printed(), case.event, shown, case.rows, [],
                                 records)

    found = compared(RECORDS)
    assert found.differing == {}
    assert any("A_TEAE_ANY reads the other side" in problem for problem in found.problems)
    assert any("no analysis the output shows reads gold's side" in p for p in found.problems)
    assert all(RECORD in problem for problem in found.problems)
    # A kit without the record has no reason for either side (review, G3).
    found = compared({"custom:other": RECORDS["custom:other"]})
    assert any(f"the kit has no record {RECORD}" in problem for problem in found.problems)


def test_the_record_says_what_the_pair_stands_for(case):
    """Review, G5: a record with the other alternative as its value would explain the cells
    of gold that does not follow it."""
    changed = {**RECORDS, RECORD: {**RECORDS[RECORD], "value": {"rule": "any"}}}
    found = case.against(ENTRIES, records=changed)
    assert len(found.problems) == 1 and "the value of the record" in found.problems[0]


# ---- what else decides which records gold reads (the review of real-5, G1) -------------------

def _and(first: dict, *more: tuple) -> dict:
    """A condition with others beside it."""
    return {"compoundExpression": {"logicalOperator": "AND", "whereClauses": [
        {"level": 2, "order": order, "condition": held} for order, held in enumerate(
            (first, *(toy.condition(*item)["condition"] for item in more)), start=1)]}}


@pytest.mark.parametrize("dataset", ["ADAE", "ADAEW"])
def test_an_analysis_set_that_reads_a_side_fails(dataset):
    """Its condition holds by record on the analysis's own dataset and by subject on another
    one, so the two sides would lose other records by the same set."""
    from specfirst.machine import recordpairs

    data = two_datasets()
    held = next(item for item in data["analysisSets"] if item["id"] == "SAF")
    held.update(_and(held.pop("condition"), (dataset, "AESOC", "NE", "GI")))
    found = recordpairs.problems(OF_ADAEW, data_index(data), {"A_E"})
    assert len(found) == 1 and "SAF" in found[0] and dataset in found[0], found


@pytest.mark.parametrize(("dataset", "variable"), [("ADAE", "AEDECOD"), ("ADAEW", "AESOC")])
def test_a_group_that_asks_for_more_than_its_variable_fails(dataset, variable):
    """AESOC is the grouping's own variable, and on the other dataset it is not."""
    from specfirst.machine import recordpairs

    data = two_datasets()
    group = next(item for item in data["analysisGroupings"] if item["id"] == "SOC_E")["groups"][0]
    group.update(_and(group.pop("condition"), (dataset, variable, "NE", "NAUSEA")))
    found = recordpairs.problems(OF_ADAEW, data_index(data), {"A_N", "A_E"})
    assert len(found) == 1 and "E_CARD of SOC_E" in found[0], found
    assert f"{dataset}.{variable}" in found[0], found


def test_a_denominator_with_a_set_of_its_own_fails():
    """No cell shows the denominator; its set cuts gold all the same."""
    from specfirst.machine import recordpairs

    of_gold = {"analysisSetId": "SAF", "dataSubsetId": "TEAE"}
    data = event_data([
        twin(), toy.analysis("A_CARD", "M_CAT", "ADAE", "USUBJID", [("ARM", True)], **of_gold,
                             **toy.percent_of("A_CARD", "A_DEN")),
        toy.analysis("A_DEN", "M_CAT", "ADAE", "USUBJID", [("ARM", True)],
                     **{**of_gold, "analysisSetId": "SAF_E"}, **toy.percent_of("A_DEN", "A_N"))])
    held = copy.deepcopy(next(item for item in data["analysisSets"] if item["id"] == "SAF"))
    data["analysisSets"].append({**held, "id": "SAF_E", **_and(
        held.pop("condition"), ("ADAE", "AESOC", "NE", "GI"))})
    data["analysisSets"][-1].pop("condition", None)
    found = recordpairs.problems(PAIR, data_index(data), {"A_N", "A_CARD"})
    assert found == ["the analysis set SAF_E asks for ADAE.AESOC"]


def test_a_percent_of_golds_side_by_the_other_sides_denominator_fails(root):
    """No cell shows the denominator, so it is no analysis of the layout; gold and the twin
    would refer to the same one."""
    mixed = toy.analysis("A_CARD", "M_CAT", "ADAE", "USUBJID", [("ARM", True)],
                         analysisSetId="SAF", dataSubsetId="TEAE", label="x",
                         **toy.percent_of("A_CARD", "A_TEAE_ANY"))
    other = dict(twin("A_CARD_ANY"), label="x", **toy.percent_of("A_CARD_ANY", "A_TEAE_ANY"))
    found = recordpairs_reasons(event_data([twin(), mixed, other]),
                                [*BOUND, "ars:A_CARD", "ars:A_CARD_ANY"],
                                ("A_N", "A_TEAE", "A_CARD"))
    assert found == ["A_TEAE_ANY reads the other side of the pair"]


def test_an_entry_names_golds_text(case):
    """The table of the other records says nothing about gold's own cell: another value there
    would differ from the CSR too."""
    kept = entry(CELLS[0], "3 ( 75.0)")
    kept["proof"]["ours_sha256"] = csr.text_sha256("1 ( 25.0)")
    found = case.against([kept, ENTRIES[1]])
    assert set(found.classified) == {CELLS[1]}
    assert len(found.problems) == 1 and "another text of ours" in found.problems[0]


@pytest.mark.parametrize(("clause", "text"), [
    (toy.condition("A", "X", "IN", "L", "N, H"), 'A.X IN ["L", "N, H"]'),
    (toy.condition("A", "X", "IN", "L", "N", "H"), 'A.X IN ["L", "N", "H"]'),
    (toy.condition("A", "X", "EQ", "1 AND A.Y EQ 2"), 'A.X EQ ["1 AND A.Y EQ 2"]'),
    ({"compoundExpression": {"logicalOperator": "OR", "whereClauses": [
        {"level": 2, "order": 1, **toy.condition("A", "X", "EQ", "1")},
        {"level": 2, "order": 2, "compoundExpression": {
            "logicalOperator": "AND", "whereClauses": [
                {"level": 3, "order": 1, **toy.condition("A", "Y", "EQ", "2")},
                {"level": 3, "order": 2, **toy.condition("A", "Z", "EQ", "3")}]}}]}},
     'A.X EQ ["1"] OR (A.Y EQ ["2"] AND A.Z EQ ["3"])'),
    ({"compoundExpression": {"logicalOperator": "NOT", "whereClauses": [
        {"level": 2, "order": 1, **toy.condition("A", "X", "EQ", "1")}]}},
     'NOT (A.X EQ ["1"])'),
])
def test_two_clauses_never_have_the_same_words(clause, text):
    """Review, G2: values joined by a comma read alike for two values and for one."""
    from specfirst.machine import recordpairs

    assert recordpairs.conditions(clause) == text


def test_golds_side_cut_fails_without_an_entry_too(root):
    data = event_data()
    held = next(item for item in data["dataSubsets"] if item["id"] == "TEAE")
    held["condition"]["value"] = ["Y", "N"]
    held["condition"]["comparator"] = "IN"
    event = data_index(data)
    rows = toy.run(root, data, given=toy.tables(adae=ADAE))
    shown = layout.parse(copy.deepcopy(LAYOUT))
    made = grid.build(event, shown, rows)
    # Both rows read the subset, so both have the numbers of every event.
    table = Case(root).printed({f"cell:{OUTPUT}/r3/c1": "3 ( 75.0)",
                                f"cell:{OUTPUT}/r3/c2": "3 (100.0)"})
    found = build.csr_against(made, table, event, shown, rows, [], RECORDS)
    assert found.differing == {}
    assert len(found.problems) == 1 and "the conditions of TEAE" in found.problems[0]


# ---- four conditions no test needed (the review of real-5, F10) ----------------------------

def test_a_twin_without_a_result_fails(case):
    rows = {key: row for key, row in case.rows.items() if row["analysis_id"] != "A_TEAE_ANY"}
    found = build.csr_against(case.made, case.printed(), case.event, case.layout, rows, ENTRIES,
                              RECORDS)
    assert found.classified == {}
    assert all("A_TEAE_ANY has no result" in problem for problem in found.problems)


def test_other_records_that_give_other_rows_fail(root):
    """The rows of a table by the terms of its data: the other records have one term more."""
    data = event_data([])
    data["analysisGroupings"].append({
        "id": "TERM", "name": "Term", "groupingDataset": "ADAE", "groupingVariable": "AEDECOD",
        "dataDriven": True})
    data["analyses"] += [
        toy.analysis(name, "M_N", "ADAE", "USUBJID", [("ARM", True), ("TERM", True)],
                     analysisSetId="SAF", dataSubsetId=subset)
        for name, subset in (("A_T", "TEAE"), ("A_T_ANY", "ANY"))]
    event = data_index(data)
    rows = toy.run(root, data, given=toy.tables(adae=ADAE))
    shown = layout.parse({"layout": 0, "output": OUTPUT, "columns": {"grouping": "ARM"},
                          "rows": [LAYOUT["rows"][0], {
                              "kind": "groups", "analysis": "A_T", "grouping": "TERM",
                              "cell": "{n}", "parts": {"n": {"operation": "M_N_n",
                                                             "pattern": "XX"}}}]})
    made = grid.build(event, shown, rows)
    reasons, _ = build.other_records(
        RECORD, made, {}, event, shown, rows, [], {RECORD: {"binds": ["ars:A_T"]}}, None, None,
        None, ())
    assert reasons == ["the other records give the table other rows than the build's"]


def test_an_entry_of_the_same_decision_does_not_hold_in_the_other_table(case):
    """The cells of one record fall together: one of them cannot have a proof of its own."""
    other = f"cell:{OUTPUT}/r3/c1"
    text = case.made["rows"][2]["cells"][0]["text"]
    printed = text.replace(".0)", ")")
    more = entry(other, printed, proof={"kind": "other_pattern", "patterns": {"pct": "( XX)"}})
    records = {RECORD: {"id": RECORD, "binds": [*RECORDS[RECORD]["binds"], "ars:A_AE"]}}
    found = case.against([*ENTRIES, more], case.printed({other: printed}), records)
    assert set(found.classified) == {other}
    assert any("in the table of the other records" in p and other in p for p in found.problems)


def test_a_table_in_another_order_takes_no_other_records(case):
    """No table needs both proofs: a `rows` entry sets another order, and this proof does not
    read one."""
    reasons, _ = build.other_records(
        RECORD, case.made, case.printed(), case.event, case.layout, case.rows, ENTRIES, RECORDS,
        None, None, {"proof": {}}, ())
    assert len(reasons) == 1 and "another order" in reasons[0]


def test_a_reference_between_two_analyses_of_the_pair_goes_to_the_twin(root):
    """A percent whose denominator is itself an analysis of gold's side."""
    of_teae = toy.analysis("A_CARD", "M_CAT", "ADAE", "USUBJID", [("ARM", True)],
                           analysisSetId="SAF", dataSubsetId="TEAE",
                           label="x", **toy.percent_of("A_CARD", "A_TEAE"))
    right = dict(twin("A_CARD_ANY"), label="x", **toy.percent_of("A_CARD_ANY", "A_TEAE_ANY"))
    wrong = dict(twin("A_CARD_ANY"), label="x", **toy.percent_of("A_CARD_ANY", "A_TEAE"))
    bound = [*BOUND, "ars:A_CARD", "ars:A_CARD_ANY"]
    shown = ("A_N", "A_TEAE", "A_CARD")
    data = event_data([twin(), of_teae, right])
    assert recordpairs_reasons(data, bound, shown) == []
    found = recordpairs_reasons(event_data([twin(), of_teae, wrong]), bound, shown)
    assert len(found) == 1 and "A_CARD" in found[0]


def test_a_record_that_binds_nothing_on_golds_side_fails(case):
    records = {RECORD: {"id": RECORD, "binds": ["ars:A_AE"]}}
    found = case.against(ENTRIES, records=records)
    assert found.classified == {}


@pytest.mark.parametrize("key", [("custom:other", OUTPUT), (RECORD, "Out_Other")])
def test_a_record_without_a_pair_for_the_output_fails(case, monkeypatch, key):
    monkeypatch.setattr(decisions, "RECORD_PAIRS", {key: PAIR})
    found = case.against(ENTRIES)
    said = [problem for problem in found.problems if problem.startswith("cell:")]
    assert found.classified == {} and len(said) == 2
    assert all("no pair of records" in problem for problem in said)


def test_other_build_still_refuses_the_twin(case):
    """K1 (the owner's answer of 2026-11-20) stands: an entry cannot name other records."""
    entries = [dict(item, proof={"kind": "other_build", "analyses": {"A_TEAE": "A_TEAE_ANY"}})
               for item in ENTRIES]
    found = case.against(entries)
    assert found.classified == {} and len(found.problems) == 2


def test_the_comparison_alone_cannot_hold_the_proof():
    """`judge` without the table built again."""
    found = csr.Comparison("Out", "T")
    found.differing = {"cell:Out/r1/c1": ("1", "2")}
    proof = {"kind": "other_records", "ours_sha256": csr.text_sha256("1")}
    csr.judge(found, [entry("cell:Out/r1/c1", "2", proof=proof)], {}, {}, {RECORD})
    assert found.classified == {} and "was not given" in found.problems[0]


@pytest.mark.parametrize(("changed", "said"), [
    ({"class": "reference_error"}, "proves a rule_choice"),
    ({"proof": {"kind": "other_records"}}, "gold's text by its hash, ours_sha256"),
    ({"proof": {"kind": "other_records", "ours_sha256": "x"}}, "by its hash, ours_sha256"),
    ({"proof": {"kind": "other_records", "ours_sha256": "0" * 64, "analyses": {"A": "B"}}},
     "and no other key"),
    ({"decision": [RECORD, "custom:other"]}, "one record"),
])
def test_the_loader_refuses_another_form(tmp_path, changed, said):
    path = tmp_path / "exceptions.yaml"
    path.write_text(yaml.safe_dump({"cells": {OUTPUT: [entry(CELLS[0], "3", **changed)]}}),
                    encoding="ascii")
    with pytest.raises(csr.CsrError, match=said):
        csr.load_exceptions(path)


# ---- the other alternative in another dataset, with groupings of its own (14-6.05) ---------

# ADAEW, one record per subject and organ class; S3 has one the events of ADAE do not flag.
ADAEW = {"USUBJID": ["S1", "S2", "S3", "S5", "S6"], "WORSTFL": ["Y"] * 5,
         "AESOC": ["CARD", "SKIN", "CARD", "CARD", "SKIN"]}
OF_ADAEW = decisions.RecordPair(dataset=("ADAE", "ADAEW"), subsets=(("TEAE", "WORST"),),
                                variables=("USUBJID",),
                                where=(("TEAE", 'ADAE.TRTEMFL EQ ["Y"]'),
                                       ("WORST", 'ADAEW.WORSTFL EQ ["Y"]')), value={})


def grouping(name: str, dataset: str, prefix: str, values=("CARD", "SKIN"), **changed) -> dict:
    return {"id": name, "name": f"Organ class of {dataset}", "groupingDataset": dataset,
            "groupingVariable": "AESOC", "dataDriven": False,
            "groups": [toy.group(f"{prefix}{value}", dataset, "AESOC", value)
                       for value in values], **changed}


def two_datasets(other: dict | None = None) -> dict:
    """The toy event with the subjects by arm and organ class: A_E of the flagged events of
    ADAE, A_W of the records of ADAEW, by the grouping `other`."""
    data = displays.event_data()
    data["dataSubsets"].append({"id": "WORST", "name": "The records of ADAEW",
                                **toy.condition("ADAEW", "WORSTFL", "EQ", "Y")})
    data["analysisGroupings"] += [grouping("SOC_E", "ADAE", "E_"),
                                  other or grouping("SOC_W", "ADAEW", "W_")]
    data["analyses"] += [
        toy.analysis("A_E", "M_N", "ADAE", "USUBJID", [("ARM", True), ("SOC_E", True)],
                     analysisSetId="SAF", dataSubsetId="TEAE"),
        toy.analysis("A_W", "M_N", "ADAEW", "USUBJID", [("ARM", True), ("SOC_W", True)],
                     analysisSetId="SAF", dataSubsetId="WORST")]
    return data


def test_a_grouping_on_the_other_dataset_is_the_twin_of_golds(root):
    import pyarrow as pa

    from specfirst.machine import ard, recordpairs

    data = two_datasets()
    event = data_index(data)
    found, reasons = recordpairs.twins(OF_ADAEW, event, {"A_N", "A_E"}, {"ars:A_E"})
    assert (found, reasons) == ({"A_E": "A_W"}, [])
    given = {**toy.tables(), "ADAEW": ard.table_from_arrow("ADAEW", pa.table(ADAEW))}
    rows = toy.run(root, data, given=given)
    shown = layout.parse({"layout": 0, "output": OUTPUT, "columns": {"grouping": "ARM"},
                          "rows": [LAYOUT["rows"][0], {
                              "kind": "groups", "analysis": "A_E", "grouping": "SOC_E",
                              "cell": "{n}", "parts": {"n": {"operation": "M_N_n",
                                                             "pattern": "XX"}}}]})

    def texts(of: dict) -> list[list[str]]:
        return [[cell["text"] for cell in row["cells"]][:2]
                for row in grid.build(event, shown, of)["rows"][1:]]

    assert texts(rows) == [["1", "1"], ["1", "1"]]  # S1; S5 and S2; S6
    other, reasons = recordpairs.swapped(rows, found, event)
    assert reasons == []
    assert texts(other) == [["2", "1"], ["1", "1"]]  # S1, S3; S5 and S2; S6
    assert set(other) == set(rows)
    for key, row in other.items():  # each under the names of gold's analysis
        if row["analysis_id"] == "A_W":  # the twin's own rows stay
            continue
        assert row["id"] == key and "W_" not in key
        assert "SOC_W" not in row.values() and not any(
            str(value).startswith("W_") for value in row.values())


@pytest.mark.parametrize(("subset", "variable"), [
    ("SKIN_W", "USUBJID"),  # a data subset the pair does not name
    (None, "USUBJID"),  # every record of the other dataset
    ("SKIN_W", "AESOC"),  # by a variable the pair does not name either
])
def test_an_analysis_on_the_other_dataset_fails_whatever_it_reads(subset, variable):
    """The base session's second tightening (2026-12-21): where the two sides are two
    datasets, gold's table reads nothing of the other one."""
    from specfirst.machine import recordpairs

    data = two_datasets()
    data["dataSubsets"].append({"id": "SKIN_W", "name": "The skin records of ADAEW",
                                **toy.condition("ADAEW", "AESOC", "EQ", "SKIN")})
    data["analyses"].append(toy.analysis(
        "A_MORE", "M_N", "ADAEW", variable, [("ARM", True)], analysisSetId="SAF",
        **({} if subset is None else {"dataSubsetId": subset})))
    event = data_index(data)
    assert recordpairs.problems(OF_ADAEW, event, {"A_N", "A_E"}) == []
    found = recordpairs.problems(OF_ADAEW, event, {"A_N", "A_E", "A_MORE"})
    assert len(found) == 1 and "A_MORE reads the other side of the pair" in found[0], found


@pytest.mark.parametrize("other", [
    grouping("SOC_W", "ADAEW", "W_", groupingVariable="AEDECOD"),
    grouping("SOC_W", "ADAEW", "W_", values=("CARD",)),
    grouping("SOC_W", "ADAEW", "W_", values=("CARD", "SKIN", "GI")),
    grouping("SOC_W", "ADAEW", "W_", values=("SKIN", "CARD")),
    grouping("SOC_W", "ADAEW", "W_", values=("CARD", "GI")),
    grouping("SOC_W", "ADAE", "W_"),
    grouping("SOC_W", "ADAEW", "W_", dataDriven=True, groups=[]),
])
def test_a_grouping_that_differs_in_more_than_its_dataset_is_no_twin(other):
    from specfirst.machine import recordpairs

    _, reasons = recordpairs.twins(OF_ADAEW, data_index(two_datasets(other)), {"A_N", "A_E"},
                                   {"ars:A_E"})
    assert len(reasons) == 1 and "A_E has no twin" in reasons[0]
