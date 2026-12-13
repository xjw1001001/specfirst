"""Issue #43 (ADR-032, decisions 2 and 3): the texts of a grid against its CSR table.

Titles, column labels, the population line and footnotes get a verdict under
the catalogue of accepted differences; a text that differs needs one entry of
the `texts` section with a class and a proof that holds. The page is invented
(rule 4). Every check is planted (R5).
"""

from __future__ import annotations

import copy

import pytest
import yaml

from specfirst.machine import accepted, csr, grid

CENTRES = (40, 60, 80)


def line(label: str, cells=(), indent: int = 4) -> str:
    text = " " * indent + label
    for centre, cell in zip(CENTRES, cells, strict=False):
        if cell is not None:
            text = text.ljust(centre - len(cell) // 2) + cell
    return text


FOOTNOTE = "[1] Overall comparison by the CMH test (Pearson Chi-Square), by site."
PAGE = "\n".join([
    "Protocol: DEMO" + " " * 60 + "Page 1 of 1",
    "Population: Efficacy",
    " " * 35 + "Table 9-1.01",
    " " * 20 + "Score - Change from Baseline to Week 4",
    "",
    line("", (None, "Drug", "Drug"), 0),
    line("", ("Placebo", "Low", "High"), 0),
    line("", ("(N=10)", "(N=11)", "(N=12)"), 0),
    line("n", ("10", "11", "12"), 6),
    line("p-value [1]", (None, None, "0.123"), 6),
    "",
    FOOTNOTE,
    "Source: nowhere",
])
TABLE = csr.parse(PAGE, "9-1.01")
OURS = "[1] CMH test (Pearson chi-square) for an overall comparison, by site."
P_CELL = "cell:Out1/r3/c3"


def made(**changes) -> dict:
    def cells(number: int, texts) -> list[dict]:
        return [{"id": f"cell:Out1/r{number}/c{k}", "column": f"c{k}", "text": text,
                 "ard": [f"ard:x/{number}/{k}"] if text else []}
                for k, text in enumerate(texts, start=1)]
    rows = [{"id": "r1", "label": "", "section": "@header",
             "cells": cells(1, ("(N=10)", "(N=11)", "(N=12)"))},
            {"id": "r2", "label": "n", "cells": cells(2, ("10", "11", "12"))},
            {"id": "r3", "label": "p-value [1]", "cells": cells(3, ("", "", "0.123"))}]
    found = {"schema": grid.SCHEMA, "output_id": "Out1",
             "titles": ["Table 9-1.01", "Score - Change from Baseline to Week 4"],
             "columns": [{"id": "c1", "label": "Placebo"}, {"id": "c2", "label": "Drug Low"},
                         {"id": "c3", "label": "Drug  High"}],
             "rows": rows, "footnotes": [OURS]}
    found.update(changes)
    return found


def status(compared: csr.Comparison) -> dict[str, str]:
    return {text.part: text.verdict.status + "".join(
        f" {name}" for name in (*text.verdict.entries, text.verdict.reason) if name)
        for text in compared.texts}


def test_every_text_of_the_output_gets_a_verdict_and_accepted_ones_name_their_entry():
    compared = csr.compare(made(), TABLE, population="Efficacy population")
    assert compared.problems == []
    assert status(compared) == {
        "title 1": "identical", "title 2": "identical", "footnote 1": "accepted footnote_reworded",
        "column 1": "identical", "column 2": "identical", "column 3": "identical",
        "population": "accepted same_analysis_set"}
    assert compared.by_status() == {"identical": 5, "accepted": 2, "differs": 0}
    assert compared.by_entry() == {"footnote_reworded": 1, "same_analysis_set": 1}
    csr.judge_texts(compared, [], {}, [], set())
    assert compared.problems == []
    said = "\n".join(compared.lines())
    assert "7 texts" in said and "footnote 1: accepted, footnote_reworded" in said
    # The report names the part and the entry, never the CSR's text of a footnote (rule 4).
    assert "Pearson" not in said and "Overall comparison" not in said


@pytest.mark.parametrize(("changes", "population", "part", "reason"), [
    ({"footnotes": [OURS.replace("Pearson chi-square", "row mean scores")]}, "Efficacy",
     "footnote 1", "method"),
    ({"footnotes": [OURS + " Safety population."]}, "Efficacy", "footnote 1", "analysis_set"),
    ({"footnotes": [OURS + " Week 8."]}, "Efficacy", "footnote 1", "number"),
    ({}, "Safety population", "population", "analysis_set"),
    ({}, "Efficacy population; Safety population", "population", "analysis_set"),
    ({"titles": ["Table 9-1.01", "Score - Change from Baseline to Week 8"]}, "Efficacy",
     "title 2", "number"),
    ({"columns": [{"id": "c1", "label": "Placebo"}, {"id": "c2", "label": "Drug Low"},
                  {"id": "c3", "label": "Drug Hi"}]}, "Efficacy", "column 3", "text"),
    ({"columns": [{"id": "c1", "label": "Placebo"}, {"id": "c2", "label": "Drug Low"},
                  {"id": "c3", "label": "Drug High 5 mg"}]}, "Efficacy", "column 3", "dose"),
])
def test_a_text_that_differs_is_a_difference_with_no_class(changes, population, part, reason):
    compared = csr.compare(made(**changes), TABLE, population=population)
    assert status(compared)[part] == f"differs {reason}"
    csr.judge_texts(compared, [], {}, [], set())
    assert compared.problems == [f"{part}: differs from the CSR ({reason}): a difference with "
                                 "no class"]


def test_an_accepted_title_and_what_is_never_compared_as_a_text():
    shouted = made(titles=["TABLE 9-1.01", "Score: change from baseline to week 4"])
    compared = csr.compare(shouted, TABLE, population="Efficacy")
    assert status(compared)["title 1"] == "accepted case_and_punctuation"
    assert status(compared)["title 2"] == "accepted case_and_punctuation"
    assert compared.by_entry() == {"case_and_punctuation": 2, "footnote_reworded": 1}
    # Without a population the line is not compared; the caller says so by passing none.
    assert "population" not in status(csr.compare(made(), TABLE))


@pytest.mark.parametrize(("changes", "message"), [
    ({"footnotes": []}, "the grid has 0 footnotes, the CSR 1"),
    ({"footnotes": [OURS, "[2] One more."]}, "the grid has 2 footnotes, the CSR 1"),
    ({"titles": ["Table 9-1.01"]}, "the grid has 1 titles, the CSR 2"),
    ({"columns": [{"id": "c1", "label": "Placebo"}, {"id": "c2", "label": "Drug Low"}]},
     "the grid has 2 columns, the CSR 3"),
])
def test_a_text_that_is_missing_is_a_problem(changes, message):
    compared = csr.compare(made(**changes), TABLE, population="Efficacy")
    assert any(message in problem for problem in compared.problems)


def test_the_header_of_the_row_labels_is_compared():
    page = PAGE.replace(" " * 37 + "(N=10)", "Assessment".ljust(37) + "(N=10)", 1)
    assert page != PAGE
    table = csr.parse(page, "9-1.01")
    assert table["stub"] == "Assessment"
    compared = csr.compare(made(), table, population="Efficacy")
    assert any("the header of the row labels" in problem for problem in compared.problems)
    named = made()
    named["rows"][0]["label"] = "Assessment"
    assert csr.compare(named, table, population="Efficacy").problems == []


# ---- the proof cells_reproduced ---------------------------------------------------------

THEIRS = FOOTNOTE
ROW_MEAN = OURS.replace("Pearson chi-square", "row mean scores")
SHOWN = (grid.Shown("p", "ard:A/p", "X.XXX", "A"),)
PLANNED = {P_CELL: ("{p}", SHOWN), "cell:Out1/r2/c1": ("{n}", (
    grid.Shown("n", "ard:B/n", "XX", "B"),))}
RECORDS = {"custom:cmh": {"binds": ["ars:A"]}, "custom:other": {"binds": ["ars:Z"]}}
ANALYSES = {"A": {"methodId": "M_Cmh"}, "B": {"methodId": "M_Count"}}
ENTRY = {"part": "footnote 1", "csr_sha256": csr.text_sha256(THEIRS),
         "ours_sha256": csr.text_sha256(ROW_MEAN), "class": "reference_error",
         "decision": "custom:cmh", "proof": {"kind": "cells_reproduced"}}
CELL_ENTRY = {"cell": P_CELL, "csr": "0.1234", "class": "rule_choice", "decision": "custom:d",
              "proof": {"kind": "other_pattern", "patterns": {"p": "X.XXXX"}}}


def judged(entry=ENTRY, differing=None, classified=None, cell_entries=(), reason="method",
           records=RECORDS, analyses=ANALYSES, kind="footnote", facts=None
           ) -> csr.Comparison:
    found = csr.Comparison("Out1", "9-1.01", differing=dict(differing or {}),
                           classified=dict(classified or {}))
    found.texts.append(csr.Text(entry["part"] if kind == "footnote" else "title 1", kind,
                                ROW_MEAN, THEIRS,
                                accepted.Verdict(accepted.DIFFERS, reason=reason,
                                                 facts=facts or (reason,))))
    csr.judge_texts(found, [entry], PLANNED, list(cell_entries), records, analyses)
    return found


def test_a_footnote_that_names_another_method_than_reproduces_its_cells():
    found = judged()
    assert found.problems == [] and found.texts_classified == {"footnote 1": "reference_error"}
    # The cell differs by its display only, with a proof that holds: the numbers are the CSR's.
    shown = judged(differing={P_CELL: ("0.123", "0.1234")}, classified={P_CELL: "rule_choice"},
                   cell_entries=[CELL_ENTRY])
    assert shown.problems == [] and shown.texts_classified == {"footnote 1": "reference_error"}
    assert "footnote 1: differs (method) (reference_error)" in "\n".join(shown.lines())


@pytest.mark.parametrize(("arguments", "message"), [
    # the cells of the footnote's method are not the CSR's
    ({"differing": {P_CELL: ("0.123", "0.456")}}, "differs from the CSR by more than its display"),
    ({"differing": {P_CELL: ("0.123", "0.456")}, "classified": {P_CELL: "rule_choice"},
      "cell_entries": [dict(CELL_ENTRY, proof={"kind": "other_build",
                                               "analyses": {"A": "A_Other"}})]},
     "differs from the CSR by more than its display"),
    ({"entry": dict(ENTRY, csr_sha256="0" * 64)}, "another text of the CSR"),
    # our footnote changed after the entry was made: the entry holds no more (review of
    # issue #43, F1)
    ({"entry": dict(ENTRY, ours_sha256=csr.text_sha256(OURS))},
     "the entry is for another text of ours (ours_sha256)"),
    ({"entry": dict(ENTRY, **{"class": "rule_choice"})}, "proves a reference_error"),
    ({"reason": "number"}, "a footnote that names another method"),
    # the footnotes differ in a number too: the proof is about a method only (review of
    # issue #43, pass 2, F15)
    ({"facts": ("method", "number")}, "differ in more than their method (number)"),
    ({"facts": ("method", "arm", "negation")}, "differ in more than their method (arm, "
                                                "negation)"),
    ({"entry": dict(ENTRY, decision="custom:other")}, "binds no analysis of a cell"),
    ({"entry": dict(ENTRY, decision="custom:none")}, "no decision record custom:none"),
    ({"records": {"custom:cmh"}}, "which the check was not given"),
])
def test_a_proof_that_does_not_hold_is_a_problem(arguments, message):
    found = judged(**arguments)
    assert len(found.problems) == 1 and message in found.problems[0]
    assert found.texts_classified == {}


def test_an_entry_for_a_text_that_does_not_differ_is_a_problem():
    compared = csr.compare(made(), TABLE, population="Efficacy")
    csr.judge_texts(compared, [ENTRY], PLANNED, [], RECORDS, ANALYSES)
    assert len(compared.problems) == 1
    assert "an exception for a text that does not differ" in compared.problems[0]


def test_the_texts_section_of_an_exceptions_file(tmp_path):
    path = tmp_path / "exceptions.yaml"
    path.write_text(yaml.safe_dump({"texts": {"Out1": [ENTRY]}}), encoding="ascii")
    assert csr.load_text_exceptions(path) == {"Out1": [ENTRY]}
    path.write_text(yaml.safe_dump({"cells": {}}), encoding="ascii")
    assert csr.load_text_exceptions(path) == {}
    for entries, message in (
        ([dict(ENTRY, note="x")], "exactly part, csr_sha256, ours_sha256, class, decision "
                                   "and proof"),
        ([{key: value for key, value in ENTRY.items() if key != "ours_sha256"}],
         "exactly part, csr_sha256, ours_sha256"),
        ([dict(ENTRY, ours_sha256="our text")], "'ours_sha256' is a SHA-256"),
        ([dict(ENTRY, part="row 2")], "'part' is population"),
        ([ENTRY, copy.deepcopy(ENTRY)], "footnote 1 is listed twice"),
        ([dict(ENTRY, csr_sha256="the text itself")], "'csr_sha256' is a SHA-256"),
        ([dict(ENTRY, **{"class": "accepted"})], "'class' must be one of"),
        ([dict(ENTRY, proof={"kind": "trust_me"})], "'proof' is a 'kind' out of"),
        ([dict(ENTRY, proof={"kind": "cells_reproduced", "text": "x"})], "'proof' is a 'kind'"),
    ):
        path.write_text(yaml.safe_dump({"texts": {"Out1": entries}}), encoding="ascii")
        with pytest.raises(csr.CsrError, match=message):
            csr.load_text_exceptions(path)
