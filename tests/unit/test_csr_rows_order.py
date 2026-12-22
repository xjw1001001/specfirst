"""real-4, S2 (asked by real-4b for 14-5.01, 14-5.02 and 14-7.04; ADR-032, amendment of
2026-12-14): rows the CSR prints in the order of another sort of the layout's terms blocks.
An entry of the `rows` section with the proof other_order gives the sort's keys; the grid is
planned again with them, and the build's own rows, their cell IDs unchanged, are compared
with the CSR in that order. Rows of the same rank may stand in the CSR's order.

On the toy event of tests/toy_results.py (worked out by hand):

    organ class  term   Arm_A  Arm_B  Arm_C
    CARD         AF     1      0      0
    CARD         MI     0      1      0
    SKIN         RASH   1      1      0

The build sorts A to Z: CARD, AF, MI, SKIN, RASH. Descending in Arm_B puts MI over AF;
descending (the sum over the arms) ranks CARD and SKIN equal, and AF and MI equal.
"""

from __future__ import annotations

import copy

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ars, build, csr, grid, kitexceptions, layout

CELL = {"cell": "{n} {pct}", "parts": {"n": {"operation": "M_CAT_n", "pattern": "XX"},
                                       "pct": {"operation": "M_CAT_pct"}}}
DECISION = "custom:ae-sort"


def event_data() -> dict:
    data = displays.event_data()
    data["analyses"].append(toy.analysis(
        "A_SOC1", "M_CAT", "ADAE", "USUBJID", [("ARM", True), ("SOC", True)],
        analysisSetId="SAF", dataSubsetId="TEAE", **toy.percent_of("A_SOC1", "A_N")))
    return data


def layout_data(nested: bool = True) -> dict:
    terms = {"kind": "terms", "analysis": "A_SOC1", "grouping": "SOC", "sort": "alphabetical",
             **copy.deepcopy(CELL)}
    if nested:
        terms["nested"] = {"analysis": "A_SOC", "grouping": "PT", "indent": 1}
    return {"layout": 0, "output": displays.OUTPUT, "columns": {"grouping": "ARM"}, "rows": [
        {"kind": "header", "cell": "{N}",
         "parts": {"N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "(N=XX)"}}},
        terms]}


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    return toy.run(root, event_data())


@pytest.fixture(scope="module")
def spec(event):
    parsed = layout.parse(layout_data())
    assert layout.problems(parsed, event) == []
    return parsed


@pytest.fixture(scope="module")
def made(event, spec, rows):
    return grid.build(event, spec, rows)


def printed(made: dict, event, spec, rows, order: list[str],
            changed: dict[tuple[str, int], str] | None = None) -> dict:
    """The CSR's print of the toy grid (format 1) with its rows in `order`, by label; a
    cell in `changed` (label, column) printed otherwise."""
    changed = changed or {}
    header = made["rows"][0]
    by_label = {row["label"]: row for row in made["rows"][1:]}
    shown = {item.analysis for row in grid.plan(event, spec, rows).rows for cell in row.cells
             for item in cell.shown}
    return {"table": "9-9.99", "titles": list(made["titles"]),
            "population": csr.population_of(event.sets, event.analyses, shown),
            "stub": header["label"],
            "columns": [{"label": column["label"], "count": cell["text"]}
                        for column, cell in zip(made["columns"], header["cells"], strict=True)],
            "lines": [{"label": label, "cells": [changed.get((label, number), cell["text"])
                                                 for number, cell in enumerate(
                                                     by_label[label]["cells"])]}
                      for label in order],
            "footnotes": list(made["footnotes"])}


def entry(**keys) -> dict:
    return {"class": "rule_choice", "decision": DECISION,
            "proof": {"kind": "other_order", **keys}}


IN_B = {"sort": "descending_in_column", "by": "n", "column": "Arm_B"}


def against(made, table, event, spec, rows, order=None, cells=None, decisions=None):
    return build.csr_against(made, table, event, spec, rows, cells or [],
                             {DECISION} if decisions is None else decisions, order=order)


def test_the_rows_of_a_terms_block_carry_the_rank_of_their_sort(event, spec, rows):
    planned = grid.plan(event, spec, rows).rows
    assert [(row.label, row.rank) for row in planned] == [
        ("Subjects, n (%)", None), ("CARD", grid.a_to_z("CARD")), ("AF", grid.a_to_z("AF")),
        ("MI", grid.a_to_z("MI")), ("SKIN", grid.a_to_z("SKIN")), ("RASH", grid.a_to_z("RASH"))]
    other, problems = layout.resorted(spec, IN_B)
    assert problems == []
    planned = grid.plan(event, other, rows).rows
    assert [(row.label, row.rank) for row in planned][1:] == [
        ("CARD", grid.a_to_z("CARD")), ("MI", (-1.0,)), ("AF", (-0.0,)),
        ("SKIN", grid.a_to_z("SKIN")), ("RASH", (-1.0,))]


def test_rows_in_another_order_are_compared_in_it(made, event, spec, rows):
    table = printed(made, event, spec, rows, ["CARD", "MI", "AF", "SKIN", "RASH"])
    unproved = against(made, table, event, spec, rows)
    assert any("the grid has the row 'AF', the CSR 'MI'" in p for p in unproved.problems)
    kept = copy.deepcopy(made)
    found = against(made, table, event, spec, rows, entry(**IN_B))
    assert found.problems == [] and made == kept
    assert (found.cells, found.equal, found.reordered, found.ties) == (18, 18, 2, 0)
    assert ("  rows in another order: 2, by other_order; ties in the CSR's order: 0"
            in found.lines())


def test_rows_of_equal_rank_stand_in_the_csrs_order(made, event, spec, rows):
    table = printed(made, event, spec, rows, ["SKIN", "RASH", "CARD", "MI", "AF"])
    found = against(made, table, event, spec, rows, entry(sort="descending", by="n"))
    assert found.problems == [] and (found.reordered, found.ties) == (5, 2)
    # In Arm_C every term counts 0: MI and AF are of one rank, in either order.
    table = printed(made, event, spec, rows, ["CARD", "MI", "AF", "SKIN", "RASH"])
    in_c = dict(IN_B, column="Arm_C")
    found = against(made, table, event, spec, rows, entry(**in_c))
    assert found.problems == [] and (found.reordered, found.ties) == (2, 1)


def test_a_cell_keeps_the_id_it_has_in_the_build(made, event, spec, rows):
    table = printed(made, event, spec, rows, ["CARD", "MI", "AF", "SKIN", "RASH"],
                    {("MI", 1): "1 ( 33.4)"})
    found = against(made, table, event, spec, rows, entry(**IN_B))
    assert made["rows"][3]["label"] == "MI"
    assert found.differing == {"cell:" + displays.OUTPUT + "/r4/c2": ("1 ( 33.3)", "1 ( 33.4)")}
    assert any("r4/c2" in p and "a difference with no class" in p for p in found.problems)


@pytest.mark.parametrize(("order", "keys", "decisions", "message"), [
    (["CARD", "AF", "MI", "SKIN", "RASH"], {"sort": "alphabetical"}, None,
     "the other order is the build's own: it changes nothing"),
    (["CARD", "AF", "MI", "SKIN", "RASH"], dict(IN_B, column="Arm_A"), None,
     "the other order is the build's own: it changes nothing"),
    (["CARD", "MI", "AF", "SKIN", "RASH"], IN_B, set(), "no decision record custom:ae-sort"),
    (["CARD", "MI", "AF", "SKIN", "RASH"], dict(IN_B, sort="by_count"), None,
     "the other order: 'sort' must be one of alphabetical, descending, descending_in_column"),
    (["CARD", "MI", "AF", "SKIN", "RASH"], {"sort": "descending"}, None,
     "the sort descending names the part it reads in 'by'"),
    (["CARD", "MI", "AF", "SKIN", "RASH"], {"sort": "alphabetical", "column": "Arm_B"}, None,
     "'by' is for a sort by frequency, 'column' for descending_in_column"),
    (["CARD", "MI", "AF", "SKIN", "RASH"], dict(IN_B, column="Arm_X"), None,
     "the other order: the sort descending_in_column names the column 'Arm_X', which the "
     "grid has 0 times"),
])
def test_an_other_order_that_proves_nothing(made, event, spec, rows, order, keys, decisions,
                                            message):
    table = printed(made, event, spec, rows, order)
    found = against(made, table, event, spec, rows, entry(**keys), decisions=decisions)
    said = [p for p in found.problems if p.startswith(f"rows of {displays.OUTPUT}: ")]
    assert any(message in p for p in said), found.problems
    assert found.reordered == 0


@pytest.mark.parametrize("order", [
    ["CARD", "AF", "MI", "SKIN", "RASH"],  # the build's own order: MI is over AF in Arm_B
    ["SKIN", "RASH", "CARD", "MI", "AF"],  # the organ classes stay A to Z in Arm_B's sort
])
def test_a_csr_order_that_is_not_the_other_order_is_named(made, event, spec, rows, order):
    table = printed(made, event, spec, rows, order)
    found = against(made, table, event, spec, rows, entry(**IN_B))
    assert any(p.startswith("line ") and "the grid has the row" in p for p in found.problems)


def test_the_layout_takes_an_other_order_only_where_it_fits(event):
    flat = layout.parse(layout_data(nested=False))
    _, problems = layout.resorted(flat, IN_B)
    assert problems == ["the other order, rows[1]: descending_in_column orders the nested "
                        "rows; the block has no 'nested'"]
    header = layout.parse({**layout_data(), "rows": layout_data()["rows"][:1]})
    _, problems = layout.resorted(header, {"sort": "alphabetical"})
    assert problems == [f"{displays.OUTPUT}: the layout has no terms block"]


def write(path, text: str):
    path.write_text(text, encoding="ascii")
    return path


def test_the_rows_section_has_one_entry_an_output(tmp_path):
    good = ("rows:\n  Out1:\n    class: rule_choice\n    decision: custom:ae-sort\n"
            "    proof: {kind: other_order, sort: descending_in_column, by: n, "
            "column: Arm_B}\n")
    write(tmp_path / "a.yaml", good)
    assert csr.load_row_exceptions(tmp_path / "a.yaml") == {"Out1": {
        "class": "rule_choice", "decision": "custom:ae-sort", "proof": {
            "kind": "other_order", "sort": "descending_in_column", "by": "n",
            "column": "Arm_B"}}}
    write(tmp_path / "b.yaml", good)
    with pytest.raises(csr.CsrError, match="b.yaml: Out1: its rows is also in a.yaml"):
        kitexceptions.rows(tmp_path, ["a.yaml", "b.yaml"])
    assert kitexceptions.rows(tmp_path, ["a.yaml"])["Out1"]["proof"]["column"] == "Arm_B"


@pytest.mark.parametrize(("text", "message"), [
    ("rows: [1]\n", "'rows' must map an output to its entry"),
    ("rows:\n  Out1: {class: rule_choice, decision: d}\n",
     "rows of Out1: an entry has exactly class, decision and proof"),
    ("rows:\n  Out1: {class: rule_choice, decision: [], proof: {kind: other_order, "
     "sort: alphabetical}}\n", "rows of Out1: 'decision' is a record's ID or a list of them"),
    ("rows:\n  Out1: {class: data_difference, decision: d, proof: {kind: other_order, "
     "sort: alphabetical}}\n", "rows of Out1: other_order proves a rule_choice"),
    ("rows:\n  Out1: {class: rule_choice, decision: d, proof: {kind: other_build, "
     "sort: alphabetical}}\n", "rows of Out1: 'proof' is of the kind other_order"),
    ("rows:\n  Out1: {class: rule_choice, decision: d, proof: {kind: other_order}}\n",
     "rows of Out1: 'proof' is of the kind other_order"),
    ("rows:\n  Out1: {class: rule_choice, decision: d, proof: {kind: other_order, "
     "sort: alphabetical, levels: 2}}\n", "rows of Out1: 'proof' is of the kind other_order"),
])
def test_a_rows_entry_of_another_shape_is_refused(tmp_path, text, message):
    write(tmp_path / "a.yaml", text)
    with pytest.raises(csr.CsrError, match=message.replace("(", r"\(").replace(")", r"\)")):
        csr.load_row_exceptions(tmp_path / "a.yaml")


def test_the_layouts_own_sort_fails_when_the_csr_breaks_ties_otherwise(event, rows):
    """The final review of real-4, C5 (ADR-032, amendment of 2026-12-20): an entry whose
    keys are those of every terms block of the layout is the grid's own order, whatever
    order the CSR gives its ties. The layout sorted descending by n (the build's order CARD,
    AF, MI, SKIN, RASH, ties A to Z); the CSR's runs of equal rank stand otherwise (SKIN,
    RASH; MI, AF), which an entry of the same keys would otherwise take."""
    own = layout_data()
    own["rows"][1]["sort"], own["rows"][1]["by"] = "descending", "n"
    sorted_spec = layout.parse(own)
    assert layout.problems(sorted_spec, event) == []
    built = grid.build(event, sorted_spec, rows)
    assert [row["label"] for row in built["rows"][1:]] == ["CARD", "AF", "MI", "SKIN", "RASH"]
    table = printed(built, event, sorted_spec, rows, ["SKIN", "RASH", "CARD", "MI", "AF"])
    found = against(built, table, event, sorted_spec, rows, entry(sort="descending", by="n"))
    said = [p for p in found.problems if p.startswith(f"rows of {displays.OUTPUT}: ")]
    assert any("the other order is the build's own: it changes nothing" in p for p in said), \
        found.problems
    assert found.reordered == 0
