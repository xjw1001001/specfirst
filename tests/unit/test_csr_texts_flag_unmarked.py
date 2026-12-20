"""real-4, S7 (asked by real-4b for 14-5.02; approved by the base session on 2026-12-15;
ADR-032, amendment of 2026-12-15 (real-4): a footnote whose flag marks nothing on its page):
the CSR's footnote is ours and the sentence of a flag that no p-value of the page is
marked by.

The texts proof `display_flag` holds such a footnote, with no cell entry of the output that
gives the flag (S6's way), when: (1) the entry's decision binds the output; (2) a cell entry
of another output of the kit, of the same decision, gives a flag of display.pvalue in an
other_build proof; (3) every p-value of the output that the decision binds, under a part the
flag is given to, is at or above the flag's number, compared as display.pvalue compares it
(statement 6 by statement 4: the number itself, not a rounded one: (3')); (5) every such
cell equals ours with no cell entry, and no cell the CSR prints carries the flag's text; and
the sentence as S6 reads it. A cell entry of the output with a flag of the decision that
fires in no cell of its own bars S7's way as well as S6's (the final review of real-4, C2-1).
The footnotes and numbers are invented (rule 4). Every check is planted (R5).
"""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
import toy_displays as displays
import toy_results as toy
from test_csr_rows_order import printed
from test_csr_texts_flag import ENTRY, FLAG, OURS

from specfirst.machine import accepted, ars, build, csr, grid, layout

DECISION = ENTRY["decision"]
OUTPUT = "Out2"
OTHER = "Out1"
# The p-values of this output (Out2), each a part "p" of a Fisher analysis, and a count.
P1, P2, N1 = f"cell:{OUTPUT}/r2/c4", f"cell:{OUTPUT}/r3/c4", f"cell:{OUTPUT}/r2/c1"
PLANNED = {
    P1: ("{p}", (grid.Shown("p", "ard:A_P/1", "X.XXX", "A_P"),)),
    P2: ("{p}", (grid.Shown("p", "ard:A_P/2", "X.XXX", "A_P"),)),
    N1: ("{n}", (grid.Shown("n", "ard:A_N/1", "XX", "A_N"),)),
}
ANALYSES = {"A_P": {"id": "A_P", "methodId": "Mth_Fisher"},
            "A_N": {"id": "A_N", "methodId": "Mth_Count"}}
VALUES = {"ard:A_P/1": 0.3102, "ard:A_P/2": 0.52, "ard:A_N/1": 12}
SEEN = {P1: ("0.310", "0.310"), P2: ("0.520", "0.520"), N1: ("12", "12")}
RECORD = {"id": DECISION, "binds": ["ars:Mth_Fisher", f"ars:{OTHER}", f"ars:{OUTPUT}"]}
# The cell entry of the other output that gives the flag.
FLAGGED = {"cell": f"cell:{OTHER}/r3/c3", "csr": "0.123*", "class": "rule_choice",
           "decision": DECISION, "proof": {"kind": "other_build", "pvalue": {
               "p": {"flag": {"below": 0.15, "text": "*"}}}}}
KIT = {OTHER: [FLAGGED]}


def judged(theirs=OURS + FLAG, record=RECORD, values=VALUES, seen=None, kit=KIT,
           cells=(), differing=(), planned=PLANNED, given=True) -> csr.Comparison:
    """`judge_texts` on footnote 4 of Out2, whose cells are `seen` (all equal to ours by
    default), after `judge` held them."""
    seen = dict(SEEN if seen is None else seen)
    found = csr.Comparison(OUTPUT, "9-1.02", seen=seen,
                           differing={cell: seen[cell] for cell in differing})
    found.texts.append(csr.Text("footnote 4", "footnote", OURS, theirs, accepted.verdict(
        accepted.load(), "footnote", theirs, OURS)))
    entry = dict(ENTRY, csr_sha256=csr.text_sha256(theirs), ours_sha256=csr.text_sha256(OURS))
    if given:
        csr.judge_texts(found, [entry], planned, list(cells), {DECISION: record}, ANALYSES,
                        values=values, kit_cells=kit)
    else:
        csr.judge_texts(found, [entry], planned, list(cells), {DECISION: record}, ANALYSES)
    return found


def test_a_footnote_whose_flag_marks_nothing_on_its_page():
    found = judged()
    assert found.problems == [] and found.texts_classified == {"footnote 4": "rule_choice"}
    # a missing p-value (both arms without a subject) is no number the flag marks
    found = judged(values=dict(VALUES, **{"ard:A_P/2": None}),
                   seen=dict(SEEN, **{P2: ("", "")}))
    assert found.problems == [] and found.texts_classified == {"footnote 4": "rule_choice"}


def test_the_way_of_s6_is_unchanged_when_the_output_gives_the_flag():
    """A cell entry of the output that gives the flag holds the footnote as S6 does: S7 is
    not asked, so its points do not apply (here the decision binds no output at all)."""
    own = dict(FLAGGED, cell=P1, csr="0.123*")
    seen = dict(SEEN, **{P1: ("0.123", "0.123*")})
    found = csr.Comparison(OUTPUT, "9-1.02", seen=seen, differing={P1: seen[P1]},
                           classified={P1: "rule_choice"})
    theirs = OURS + FLAG
    found.texts.append(csr.Text("footnote 4", "footnote", OURS, theirs, accepted.verdict(
        accepted.load(), "footnote", theirs, OURS)))
    entry = dict(ENTRY, csr_sha256=csr.text_sha256(theirs), ours_sha256=csr.text_sha256(OURS))
    csr.judge_texts(found, [entry], PLANNED, [own], {DECISION: dict(RECORD, binds=[
        "ars:Mth_Fisher"])}, ANALYSES, values=dict(VALUES, **{"ard:A_P/1": 0.123}), kit_cells={})
    assert found.problems == [] and found.texts_classified == {"footnote 4": "rule_choice"}


S6 = "no cell entry of the output cites custom:pvalue-display with a flag of display.pvalue"


@pytest.mark.parametrize(("arguments", "message"), [
    # (1) the decision does not bind the output
    ({"record": dict(RECORD, binds=["ars:Mth_Fisher", f"ars:{OTHER}"])},
     "custom:pvalue-display does not bind the output Out2"),
    # (2) no cell entry of another output gives the flag
    ({"kit": {}}, "no cell entry of another output of the kit cites custom:pvalue-display "
                  "with a flag of display.pvalue"),
    ({"kit": {OTHER: [dict(FLAGGED, decision="custom:other")]}},
     "no cell entry of another output of the kit cites"),
    ({"kit": {OTHER: [dict(FLAGGED, proof={"kind": "other_build", "pvalue": {
        "p": {"below": "<0.001"}}})]}}, "no cell entry of another output of the kit cites"),
    # an entry of this output in the kit's list is not another output's
    ({"kit": {OUTPUT: [dict(FLAGGED, cell=P1)]}},
     "no cell entry of another output of the kit cites"),
    # a flag in a proof of another kind (the loader refuses it there)
    ({"kit": {OTHER: [dict(FLAGGED, proof=dict(FLAGGED["proof"], kind="other_pattern"))]}},
     "no cell entry of another output of the kit cites"),
    # (3) a p-value of the page below the flag's number, printed without the flag
    ({"values": dict(VALUES, **{"ard:A_P/2": 0.12}), "seen": dict(SEEN, **{
        P2: ("0.120", "0.120")})},
     f"{P2}: its p-value is below the flag's number 0.15, so the flag marks it"),
    # (3') the number itself is below, the shown one is not: 0.1496 is shown "0.150"
    ({"values": dict(VALUES, **{"ard:A_P/2": 0.1496}), "seen": dict(SEEN, **{
        P2: ("0.150", "0.150")})},
     f"{P2}: its p-value is below the flag's number 0.15, so the flag marks it"),
    # no p-value of the output the flag would test: none bound, or bound under another part
    ({"planned": {N1: PLANNED[N1]}},
     "no p-value of the output that custom:pvalue-display binds is shown by a part the flag "
     "is given to (p)"),
    ({"planned": {P1: ("{q}", (grid.Shown("q", "ard:A_P/1", "X.XXX", "A_P"),))}},
     "no p-value of the output that custom:pvalue-display binds is shown by a part the flag "
     "is given to (p)"),
    ({"values": dict(VALUES, **{"ard:A_P/1": None, "ard:A_P/2": None})},
     "no p-value of the output that custom:pvalue-display binds has a number"),
    # (5) a p-value cell that differs, or a cell entry over one for another reason
    ({"differing": (P2,), "seen": dict(SEEN, **{P2: ("0.520", "0.52")})},
     f"{P2}: a p-value the decision binds differs from the CSR"),
    ({"cells": (dict(FLAGGED, cell=P2, csr="0.52", proof={
        "kind": "other_build", "pvalue": {"p": {"trailing_zeros": "dropped"}}}),),
      "differing": (P2,), "seen": dict(SEEN, **{P2: ("0.520", "0.52")})},
     f"{P2}: a cell entry stands over a p-value the decision binds"),
    # (5) a cell the CSR prints with the flag's text
    ({"differing": (N1,), "seen": dict(SEEN, **{N1: ("12", "12*")})},
     f"{N1}: the CSR prints the flag's text in a cell"),
    # the sentence as S6 reads it, against the flag of the other output
    ({"theirs": OURS + FLAG.replace("0.15", "0.10")}, "no flag of a cell entry"),
    ({"theirs": OURS + FLAG.replace("An asterisk", "A dagger")}, "names no flag's text"),
    # the check gives the judge no results or no cell entries of the kit
    ({"given": False}, "the results and the cell entries of the kit, which the check was "
                       "not given"),
    # a negation in the flag's sentence, by S7's way too (the final review, C2)
    ({"theirs": OURS + " An asterisk is never put beside a p-value below 0.15."},
     "the CSR's last sentence holds a negation"),
])
def test_a_flag_that_marks_nothing_does_not_hold_otherwise(arguments, message):
    found = judged(**arguments)
    problems = [problem for problem in found.problems if problem.startswith("footnote 4")]
    assert len(problems) == 1 and message in problems[0], found.problems
    assert found.texts_classified == {}
    if "theirs" not in arguments:
        assert S6 in problems[0] and "(S7)" in problems[0]


BARRED = "a flag of the output's own that fires nowhere bars S7's way too"


def test_a_flag_that_fires_in_no_cell_of_its_own_bars_both_ways():
    """The final review of real-4, C6 and C2-1: a cell entry of the output whose flag does
    not fire in its own cell (its number 0.3102 is not below 0.15; the CSR prints it with its
    zeros dropped, no flag) does not hold the footnote by S6's way, while another p-value of
    the page, 0.01, is below the flag's number and printed without it. Nor is S7 asked: the
    output's own flag bars its way too."""
    own = dict(FLAGGED, cell=P1, csr="0.31", proof={"kind": "other_build", "pvalue": {
        "p": {"flag": {"below": 0.15, "text": "*"}, "trailing_zeros": "dropped"}}})
    seen = dict(SEEN, **{P1: ("0.310", "0.31"), P2: ("0.010", "0.010")})
    found = csr.Comparison(OUTPUT, "9-1.02", seen=seen, differing={P1: seen[P1]},
                           classified={P1: "rule_choice"})
    theirs = OURS + FLAG
    found.texts.append(csr.Text("footnote 4", "footnote", OURS, theirs, accepted.verdict(
        accepted.load(), "footnote", theirs, OURS)))
    entry = dict(ENTRY, csr_sha256=csr.text_sha256(theirs), ours_sha256=csr.text_sha256(OURS))
    csr.judge_texts(found, [entry], PLANNED, [own], {DECISION: RECORD}, ANALYSES,
                    values=dict(VALUES, **{"ard:A_P/2": 0.01}), kit_cells=KIT)
    problems = [problem for problem in found.problems if problem.startswith("footnote 4")]
    assert len(problems) == 1 and BARRED in problems[0], found.problems
    assert S6 in problems[0] and "that fires in its own cell" in problems[0]
    assert P1 in problems[0] and "(S7) does not hold" not in problems[0]
    assert found.texts_classified == {}


def test_a_flag_of_the_output_over_a_p_value_the_decision_does_not_bind_bars_s7():
    """The final review of real-4, C2-1 (the second pass's run 7): a cell entry of the output
    whose flag (below 0.05) fires nowhere, over a p-value of an analysis the decision does not
    bind, so S7's point 5 does not see it; another output of the kit gives the flag of the
    sentence (below 0.15), and no p-value of the page the decision binds is below it. S6
    refused such a footnote before C6 (the sentence's number is no cell entry's flag); S7
    must not hold it now."""
    planned = dict(PLANNED, **{P1: ("{p}", (grid.Shown("p", "ard:A_Q/1", "X.XXX", "A_Q"),))})
    analyses = dict(ANALYSES, A_Q={"id": "A_Q", "methodId": "Mth_Other"})
    record = {"id": DECISION, "binds": ["ars:A_P", f"ars:{OTHER}", f"ars:{OUTPUT}"]}
    values = {"ard:A_Q/1": 0.3102, "ard:A_P/2": 0.52, "ard:A_N/1": 12}
    own = dict(FLAGGED, cell=P1, csr="0.31", proof={"kind": "other_build", "pvalue": {
        "p": {"flag": {"below": 0.05, "text": "*"}, "trailing_zeros": "dropped"}}})
    seen = dict(SEEN, **{P1: ("0.310", "0.31")})
    found = csr.Comparison(OUTPUT, "9-1.02", seen=seen, differing={P1: seen[P1]},
                           classified={P1: "rule_choice"})
    theirs = OURS + FLAG
    found.texts.append(csr.Text("footnote 4", "footnote", OURS, theirs, accepted.verdict(
        accepted.load(), "footnote", theirs, OURS)))
    entry = dict(ENTRY, csr_sha256=csr.text_sha256(theirs), ours_sha256=csr.text_sha256(OURS))
    csr.judge_texts(found, [entry], planned, [own], {DECISION: record}, analyses,
                    values=values, kit_cells=KIT)
    problems = [problem for problem in found.problems if problem.startswith("footnote 4")]
    assert len(problems) == 1 and BARRED in problems[0], found.problems
    assert P1 in problems[0]
    assert found.texts_classified == {}
    # control: without the output's own entry, S7 holds the same footnote
    found = csr.Comparison(OUTPUT, "9-1.02", seen=dict(SEEN))
    found.texts.append(csr.Text("footnote 4", "footnote", OURS, theirs, accepted.verdict(
        accepted.load(), "footnote", theirs, OURS)))
    csr.judge_texts(found, [entry], planned, [], {DECISION: record}, analyses,
                    values=values, kit_cells=KIT)
    assert found.problems == [] and found.texts_classified == {"footnote 4": "rule_choice"}


@pytest.fixture(scope="module")
def toy_grid(root):
    data = displays.event_data()
    event = ars.index(data)
    spec = layout.parse(displays.layout_data())
    rows = toy.run(root, data)
    made = grid.build(event, spec, rows)
    table = printed(made, event, spec, rows, [row["label"] for row in made["rows"][1:]])
    return made, table, event, spec, rows


def spied(monkeypatch) -> dict:
    """What the build hands `judge_texts`: its keywords."""
    given: dict = {}
    real = csr.judge_texts

    def judge_texts(*args, **keywords):
        given.update(keywords)
        return real(*args, **keywords)

    monkeypatch.setattr(build.csr, "judge_texts", judge_texts)
    return given


def test_the_build_gives_the_judge_the_results_and_the_kits_cell_entries(toy_grid,
                                                                         monkeypatch):
    made, table, event, spec, rows = toy_grid
    given = spied(monkeypatch)
    compared = build.csr_against(made, table, event, spec, rows, [], {DECISION}, kit_cells=KIT)
    assert compared.problems == []
    assert given["kit_cells"] == KIT
    assert given["values"] == {key: row["raw_value"] for key, row in rows.items()}


def test_the_check_hands_the_kits_cell_entries_on(toy_grid, tmp_path, monkeypatch):
    """`csr_comparison` hands `csr_against` the cell entries of the kit it is given (the
    check gives every output's); the CSR's parse and its records are stood in for."""
    made, table, event, spec, rows = toy_grid
    monkeypatch.setattr(build.references, "read", lambda pdf, reference: table)
    monkeypatch.setattr(build.references, "cell_signoffs", lambda root, kit: set())
    monkeypatch.setattr(build.references, "problems", lambda kit, display, table: [])
    (tmp_path / "decisions.jsonl").write_text(json.dumps({"id": DECISION}) + "\n",
                                              encoding="ascii")
    kit = SimpleNamespace(id="toy", documents=(), decisions=("decisions.jsonl",))
    display = SimpleNamespace(reference=SimpleNamespace(file="csr.pdf", table="9-9.99"))
    given = spied(monkeypatch)
    compared = build.csr_comparison(tmp_path, kit, tmp_path, display, event, spec, made, rows,
                                    [], kit_cells=KIT)
    assert compared.problems == [] and given["kit_cells"] == KIT
