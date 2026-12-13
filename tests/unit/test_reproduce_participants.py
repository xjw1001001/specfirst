"""A reproduction kit of real participants (ADR-047, decisions 6 and 8): a record quotes a
sponsor's program by names only, and the exceptions name no participant: no condition
on an identifying column or with a date, no pin of fewer than ten values. Each check is
held to a planted defect (R5)."""

from __future__ import annotations

import json
from pathlib import Path

import pyarrow as pa
import pytest
import yaml

from specfirst import kit as kits
from specfirst import reproduce as rp

ROOT = Path(__file__).resolve().parents[2]
PROGRAM = "gold/reference/programs/adsl.txt"


# ---- the quote of a sponsor's program --------------------------------------------------


@pytest.mark.parametrize("quote", ["TRT01P", "TRT01P ARM", "TRTSDT TRTEDT ARM", "ARM"])
def test_names_that_stand_in_the_lines_are_a_quote(quote):
    lines = "    if index(arm,'Placebo') then TRT01P = arm;\n trtsdt = trtedt;"
    assert rp.sponsor_quote_problem(quote, lines) is None


@pytest.mark.parametrize("quote, says", [
    ("TRT01P = arm", "is not one to three"),            # planted: a piece of code
    ("TRT01P = ARM", "is not one to three"),
    ("trt01p", "is not one to three"),                  # a name is written upper case
    ("TRT01P ARM ACTARM SAFFL", "is not one to three"),  # four names
    ("TRT01P  ARM", "is not one to three"),             # two blanks
    ("ABCDEFGHI", "is not one to three"),               # nine characters
    ("", "is not one to three"),
    ("TRT01PN", "names TRT01PN, not in"),               # a name that does not stand there
    ("TRT01", "names TRT01, not in"),                   # part of a name is not a name
])
def test_anything_else_is_refused(quote, says):
    lines = "    if index(arm,'Placebo') then TRT01P = arm;"
    assert says in rp.sponsor_quote_problem(quote, lines)


def manifest(kind: str | None = "sponsor") -> dict:
    document = {"id": "p201-adsl", "file": PROGRAM}
    if kind is not None:
        document["kind"] = kind
    return {"kit": 0, "id": "demo-kit", "title": "Demo", "tier": "D",
            "pins": {"engines": {"yamaa": "0.7.0"}, "sources": {"demo": "a" * 40}},
            "build": {"sdtm": "inputs/data/sdtm", "reference": "gold/reference/adam",
                      "compile": {"datasets": ["ADSL"]}, "decisions": "gold/d.jsonl",
                      "mask": ["USUBJID"]},
            "standard": {"catalog": "catalog@3", "house": "open-default@3"},
            "documents": [document],
            "files": [{"path": "inputs/data/sdtm/dm.xpt", "source": "demo",
                       "from": "dm.xpt", "sha256": "b" * 64},
                      {"path": "gold/reference/adam/adsl.xpt", "source": "demo",
                       "from": "adsl.xpt", "sha256": "c" * 64},
                      {"path": PROGRAM, "source": "demo", "from": "adsl.txt",
                       "sha256": "d" * 64}]}


def test_a_document_kind_is_sponsor_or_none():
    assert kits.parse_kit(manifest()).documents[0].kind == "sponsor"
    assert kits.parse_kit(manifest(None)).documents[0].kind == ""
    with pytest.raises(kits.KitError, match="'kind' must be one of sponsor"):
        kits.parse_kit(manifest("program"))


def record(quote: str) -> dict:
    gold = ROOT / "kits" / "pharmaverse-generic" / "gold" / "decisions" / "generic.jsonl"
    found = json.loads(gold.read_text(encoding="ascii").splitlines()[0])
    assert found["id"] == "trt.planned.source"
    return {**found, "citations": [{"doc": "p201-adsl", "anchor": "L3", "quote": quote}]}


def test_the_record_check_holds_a_sponsor_program_to_names(tmp_path):
    program = tmp_path / PROGRAM
    program.parent.mkdir(parents=True)
    program.write_text("* header;\n\n    if index(arm,'Placebo') then TRT01P = arm;\n",
                       encoding="ascii")
    name = "trt.planned.source (mod-treatment)"
    sponsor = kits.parse_kit(manifest())
    assert rp.record_problems(ROOT, sponsor, [record("TRT01P ARM")], tmp_path) == []
    # Planted: a few words of the program, which a document of another kind may quote.
    assert rp.record_problems(ROOT, sponsor, [record("TRT01P = arm")], tmp_path) == [
        f"{name}: the quote 'TRT01P = arm' is not one to three dataset or variable names, "
        "the only quote of a sponsor's program (ADR-047, decision 6): p201-adsl L3"]
    assert rp.record_problems(ROOT, kits.parse_kit(manifest(None)), [record("TRT01P = arm")],
                              tmp_path) == []
    assert rp.record_problems(ROOT, sponsor, [record("TRT01A")], tmp_path) == [
        f"{name}: the quote 'TRT01A' names TRT01A, not in p201-adsl L3"]


# ---- the exceptions of a kit of real participants --------------------------------------


def participants(tmp_path: Path, rows: int, adam: dict) -> list[str]:
    """`rows` subjects only our build has, held by the exceptions `adam`."""
    reference = pa.table({"USUBJID": ["P-001"], "AGE": [30.0]})
    built = pa.table({"USUBJID": ["P-001"] + [f"P-{n:03d}" for n in range(2, rows + 2)],
                      "AGE": [30.0] + [40.0] * rows})
    path = tmp_path / "exceptions.yaml"
    path.write_text(yaml.safe_dump({"exceptions": 0, "adam": adam}), encoding="ascii")
    entries = rp.load_exceptions(path)
    diffs = {"ADSL": rp.compare("ADSL", reference, built)}
    entries = rp.pinned(diffs, entries)
    explanation = rp.explain(diffs, entries)
    assert explanation.ok, explanation.problems
    return rp.participant_problems(entries, explanation, ("USUBJID",))


ROWS = {"ADSL": [{"rows": "built", "class": "template_rule",
                  "proof": {"kind": "rows", "where": [{"column": "AGE", "equals": 40.0}]}}]}


def test_a_pin_of_fewer_than_ten_values_is_refused(tmp_path):
    assert participants(tmp_path, 10, ROWS) == []
    # Planted: nine rows only ours has, pinned by one digest.
    assert participants(tmp_path, 9, ROWS) == [
        "adam.ADSL[0]: its pin stands for 9 value(s), fewer than 10: it could stand for a "
        "value of one participant (ADR-047, decision 8)"]


def test_a_small_share_pins_its_column(tmp_path):
    column = {"ADSL": [{**ROWS["ADSL"][0], "pin": "column"}]}
    assert participants(tmp_path, 9, column) == []  # all ten of our rows
    cells = {"ADSL": [{"variable": "ARM", "class": "catalog_gap", "backlog": "ph.demo",
                       "proof": {"kind": "cells", "where": [{"column": "AGE", "equals": 70.0}]}}]}
    reference = pa.table({"USUBJID": [f"P-{n:03d}" for n in range(12)],
                          "AGE": [70.0, 70.0] + [30.0] * 10, "ARM": [""] * 2 + ["A"] * 10})
    built = reference.set_column(2, "ARM", pa.array(["A", "B"] + ["A"] * 10))
    diffs = {"ADSL": rp.compare("ADSL", reference, built)}

    def problems(adam: dict, table: pa.Table = built) -> list[str]:
        entries = rp.pinned(diffs, rp.load_exceptions(write(tmp_path, adam)))
        made = {"ADSL": rp.compare("ADSL", reference, table)}
        explanation = rp.explain(made, entries)
        return explanation.problems + rp.participant_problems(entries, explanation,
                                                              ("USUBJID",))
    # Planted: two cells of two subjects pinned by one digest.
    assert problems(cells) == [
        "adam.ADSL[0]: its pin stands for 2 value(s), fewer than 10: it could stand for a "
        "value of one participant (ADR-047, decision 8)"]
    column = {"ADSL": [{**cells["ADSL"][0], "pin": "column"}]}
    assert problems(column) == []
    # The pin of the column fails on a change of ours in the share; out of it a change
    # makes a cell differ that the entry does not select.
    changed = reference.set_column(2, "ARM", pa.array(["A", "C"] + ["A"] * 10))
    found = problems(column, changed)
    assert len(found) == 1 and "our values in its 12 cells are not those pinned" in found[0], \
        found
    changed = reference.set_column(2, "ARM", pa.array(["A", "B"] + ["A"] * 9 + ["C"]))
    assert problems(column, changed) == [
        "adam.ADSL[0]: 1 differing cells not selected: ('P-011',)"]


@pytest.mark.parametrize("entry, says", [
    ({"variable": "ARM", "proof": {"kind": "not_reference"}}, "'pin: column' pins our column"),
    ({"variable": "ARM", "proof": {"kind": "blank"}}, "'pin: column' pins our column"),
    ({"rows": "reference", "proof": {"kind": "rows"}}, "'pin: column' pins our column"),
    ({"variable": "ARM", "proof": {"kind": "cells"}, "pin": "rows"}, "'pin' is share or"),
])
def test_pin_column_stands_only_where_a_share_is_pinned(tmp_path, entry, says):
    item = {"class": "template_rule", "pin": "column", **entry}
    with pytest.raises(rp.ReproduceError, match=says):
        rp.load_exceptions(write(tmp_path, {"ADSL": [item]}))


@pytest.mark.parametrize("test, says", [
    ({"column": "USUBJID", "matches": "^P-0"}, "a condition with a value of USUBJID, a "
     "column that names a participant"),
    ({"column": "SUBJID", "in": ["0001"]}, "a condition with a value of SUBJID, a column"),
    ({"column": "AGE", "in": [40.0, "2020-07-01"]}, "a condition on AGE holds a date"),
    ({"column": "AGE", "equals": "2020-07"}, "a condition on AGE holds a date"),
])
def test_a_condition_that_could_name_a_participant_is_refused(tmp_path, test, says):
    entry = {**ROWS["ADSL"][0], "proof": {"kind": "rows", "where": [test]}}
    entries = rp.load_exceptions(write(tmp_path, {"ADSL": [entry]}))
    explanation = rp.Explanation()
    found = rp.participant_problems(entries, explanation, ("USUBJID",))
    assert len(found) == 1 and says in found[0], found
    # A condition on a controlled term, a flag or a year pattern names no one; nor does
    # an identifying column tested for missing.
    plain = {**entry, "proof": {"kind": "rows", "where": [
        {"column": "ARMCD", "missing": True}, {"column": "AESTDTC", "matches": "^[0-9]{4}$"},
        {"column": "SUBJID", "present": True}]}}
    entries = rp.load_exceptions(write(tmp_path, {"ADSL": [plain]}))
    assert rp.participant_problems(entries, explanation, ("USUBJID",)) == []


def test_absent_reads_identifying_columns_and_tests_its_conditions(tmp_path):
    entry = {**ROWS["ADSL"][0], "proof": {"kind": "rows", "absent": {
        "by": ["USUBJID"], "where": [{"column": "USUBJID", "equals": "P-002"}]}}}
    entries = rp.load_exceptions(write(tmp_path, {"ADSL": [entry]}))
    assert rp.participant_problems(entries, rp.Explanation(), ("USUBJID",)) == [
        "adam.ADSL[0]: a condition with a value of USUBJID, a column that names a "
        "participant (ADR-047, decision 8)"]
    by = {**entry, "proof": {"kind": "rows", "absent": {"by": ["USUBJID"]}}}
    entries = rp.load_exceptions(write(tmp_path, {"ADSL": [by]}))
    assert rp.participant_problems(entries, rp.Explanation(), ("USUBJID",)) == []


def write(tmp_path: Path, adam: dict) -> Path:
    path = tmp_path / "exceptions.yaml"
    path.write_text(yaml.safe_dump({"exceptions": 0, "adam": adam}), encoding="ascii")
    return path
