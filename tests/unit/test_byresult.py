"""The check by result (std-2a, ADR-025, specfirst.machine.byresult): the rules that keep a
sockets file from making the check hold for any value. Each fails on a planted defect first
(rule R5). The check itself runs on the pilot in the gate std-2a; these tests use a reference
made by hand, with no build.
"""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from specfirst.machine import byresult
from specfirst.machine.byresult import Decision


@dataclass
class Plan:
    name: str
    entry: str
    specification: dict
    table: object = None

    @property
    def columns(self) -> list[str]:
        return list(self.specification["output"]["columns"])


class House:
    """A house whose parent spec of ADSL holds a fixed rule and its working column."""

    adam = {"ADSL": {"parent": "adam/adsl.yaml"}}

    def read(self, relative: str) -> dict:
        assert relative == "adam/adsl.yaml"
        return {"columns": [{"name": "RANDFL", "derivation": "_RAND"},
                            {"name": "_RAND", "derivation": "DS_RAND.DSSEQ"}],
                "intermediates": [{"id": "DS_RAND", "dataset": "DS"}]}


def reference() -> byresult.Reference:
    spec = {"output": {"columns": ["USUBJID", "TRTSDT", "TRTEDT", "ASTDTF", "SAFFL"]},
            "columns": [{"name": n} for n in ("USUBJID", "TRTSDT", "TRTEDT", "ASTDTF",
                                               "SAFFL", "_P7")],
            "intermediates": [{"id": "LAST_EX"}]}
    return byresult.Reference(folder=None, project="p.yaml", sdtm="sdtm",
                              plans={"ADSL": Plan("ADSL", "spec/adsl.yaml", spec)},
                              order=["ADSL"])


def start() -> Decision:
    return Decision(("trt.start.source", "mod-treatment"), {"rule": "a"}, {"ADSL": {
        "columns": [{"name": "_TRTSDTC", "derivation": {"aggregate": {"expr": "MIN(EX.X)"}}}]}})


def imputation() -> Decision:
    return Decision(("trt.date.imputation", "mod-treatment"), {"rule": "b"}, {"ADSL": {
        "columns": [{"name": "TRTSDT", "type": "date", "derivation": {"impute": {
            "source": "_TRTSDTC"}}},
            {"name": "TRTEDT", "type": "date", "derivation": {"impute": {"source": "_TRTEDTC"}}}]}})


def flag() -> Decision:
    return Decision(("ae.start.imputation", "mod-ae-emergence"), {"rule": "c"}, {"ADSL": {
        "columns": [{"name": "ASTDTF", "type": "str", "derivation": "'D'"}]}})


SOCKETS = {
    "sockets": 0,
    "datasets": {"ADSL": {
        "give": {"_TRTEDTC": {"type": "str", "derivation": "LAST_EX.EXENDTC",
                              "record": "custom:trt-end", "why": "Pilot 7's own rule."}},
        "take": {"ASTDTF": {"missing": "''", "why": "an empty text, not null"}}}},
}
CUSTOM = frozenset({"custom:trt-end"})


def sockets_of(data: dict) -> byresult.Sockets:
    sockets, problems = byresult.parse_sockets(data, "sockets.yaml")
    assert problems == []
    return sockets


def test_a_vector_and_its_sockets_that_hold_have_no_problem():
    found = byresult.problems([start(), imputation(), flag()], sockets_of(SOCKETS), reference(),
                              House(), CUSTOM)
    assert found == []


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d.update(sockets=1), "expected `sockets: 0`"),
    (lambda d: d.update(more={}), "unknown key more"),
    (lambda d: d["datasets"]["ADSL"]["take"]["ASTDTF"].pop("why"), "gives its reason"),
    (lambda d: d["datasets"]["ADSL"]["take"]["ASTDTF"].update(derivation="X"),
     "a derivation stands alone"),
    (lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={"why": "nothing"}),
     "a socket takes `from` a column"),
    (lambda d: d["datasets"]["ADSL"]["give"]["_TRTEDTC"].pop("record"), "needs record"),
    (lambda d: d["datasets"]["ADSL"]["give"]["_TRTEDTC"].update(record="trt.end.source"),
     "stands for a custom record"),
    (lambda d: d["datasets"]["ADSL"]["give"].update(TRTEDTC={
        "derivation": "X", "record": "custom:trt-end", "why": "w"}), "a working column"),
])
def test_a_sockets_file_out_of_form_is_refused(change, message):
    import copy

    data = copy.deepcopy(SOCKETS)
    change(data)
    _, problems = byresult.parse_sockets(data, "sockets.yaml")
    assert any(message in problem for problem in problems), problems


@pytest.mark.parametrize(("decisions", "change", "message"), [
    # A record whose fragment writes into ADaM and that nothing of the reference takes: its
    # columns would be added and read by nothing, and the check would hold for any value.
    ([start()], None, "no variable of the reference takes it"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["take"].update(AGEGR1={"from": "_X", "why": "w"}),
     "socket ADSL.AGEGR1: not a variable of the reference"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={"from": "_NOTHING", "why": "w"}),
     "reads nothing a fragment of the vector writes"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"].update(bring={"columns": ["SAFFL"]}),
     "bring ADSL.SAFFL: not a column of the house parent"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"].update(bring={"intermediates": ["DS_NONE"]}),
     "not an intermediate of the house parent"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["give"]["_TRTEDTC"].update(record="custom:other"),
     "custom:other is not a custom record of the kit"),
    # A given column that no fragment reads, or that a fragment writes.
    ([start(), flag()], None, "give ADSL._TRTEDTC: no fragment of the vector or of an "),
    ([start(), imputation(), flag(), Decision(("trt.end.source", "mod-treatment"), {}, {
        "ADSL": {"columns": [{"name": "_TRTEDTC", "derivation": "X"}]}})], None,
     "give ADSL._TRTEDTC: a fragment of the vector writes it"),
    ([start(), imputation(), flag()],
     lambda d: d.update(outside={"demo.race.pooling": "the ARS file"}),
     "outside demo.race.pooling: not a record of the vector"),
    ([start(), imputation(), flag(), Decision(("x.y", "mod-treatment"), {}, {
        "ADSL": {"columns": [{"name": "_P7", "derivation": "X"}, {"name": "SAFFL"}]}})], None,
     "the reference already has ['_P7']"),
])
def test_a_vector_or_sockets_that_would_make_the_check_meaningless_is_refused(
        decisions, change, message):
    import copy

    data = copy.deepcopy(SOCKETS)
    if change:
        change(data)
    found = byresult.problems(decisions, sockets_of(data), reference(), House(), CUSTOM)
    assert any(message in problem for problem in found), found


def test_a_given_column_may_serve_the_fragment_of_an_other_value_only():
    sockets = sockets_of(SOCKETS)
    assert any("no fragment of the vector or of an other value reads it" in problem
               for problem in byresult.problems([flag()], sockets, reference(), House(),
                                                CUSTOM))
    assert byresult.problems([flag()], sockets, reference(), House(), CUSTOM,
                             others=[imputation()]) == []


def test_a_record_is_taken_through_the_fragment_that_reads_it():
    sockets = sockets_of(SOCKETS)
    ref = reference()
    decisions = [start(), imputation(), flag()]
    assert byresult.taken(decisions[0], sockets, ref) == []
    reached = byresult.reached(decisions, sockets, ref)
    assert reached[("trt.start.source", "mod-treatment")] == ["ADSL.TRTEDT", "ADSL.TRTSDT"]
    assert reached[("ae.start.imputation", "mod-ae-emergence")] == ["ADSL.ASTDTF"]


def test_records_that_share_a_working_column_or_a_socket_are_built_together():
    sockets = sockets_of(SOCKETS)
    found = byresult.groups([start(), flag(), imputation()], sockets)
    assert [[d.key[0] for d in group] for group in found] == [
        ["trt.start.source", "trt.date.imputation"], ["ae.start.imputation"]]
    joined = dict(SOCKETS, datasets={"ADSL": dict(SOCKETS["datasets"]["ADSL"], take={
        "SAFFL": {"derivation": "CASE WHEN ASTDTF = 'D' AND _TRTSDTC IS NULL THEN 'Y' END",
                  "why": "w"}})})
    found = byresult.groups([start(), flag(), imputation()], sockets_of(joined))
    assert len(found) == 1


def test_the_child_spec_holds_the_fragment_the_sockets_and_the_given_columns():
    data = {"sockets": 0, "datasets": {"ADSL": {
        "bring": {"columns": ["RANDFL", "_RAND"], "intermediates": ["DS_RAND"]},
        "give": SOCKETS["datasets"]["ADSL"]["give"],
        "take": {"ASTDTF": {"missing": "''", "why": "w"},
                 "TRTSDT": {"type": "float", "why": "w"}}}}}
    sockets = sockets_of(data)
    children = byresult.child_specs([start(), imputation(), flag()], sockets, reference(),
                                    House())
    child = children["ADSL"]
    assert child["parent"] == "adsl.yaml" and child["intermediates"] == [
        {"id": "DS_RAND", "dataset": "DS"}]
    columns = {column["name"]: column for column in child["columns"]}
    names = [column["name"] for column in child["columns"]]
    # Brought, then given, then the fragments' columns, then the sockets.
    assert names == ["RANDFL", "_RAND", "_TRTEDTC", "_TRTSDTC", "TRTSDT", "TRTEDT",
                     "_SF_ASTDTF", "ASTDTF"]
    assert columns["_TRTEDTC"] == {"name": "_TRTEDTC", "derivation": "LAST_EX.EXENDTC",
                                   "type": "str"}
    # A socket of a type keeps the fragment's derivation; a missing text reads the
    # fragment's column under another name.
    assert columns["TRTSDT"]["type"] == "float" and "impute" in columns["TRTSDT"]["derivation"]
    assert columns["ASTDTF"]["derivation"] == {"case": [
        {"when": "_SF_ASTDTF IS NULL", "then": "''"}, {"otherwise": "_SF_ASTDTF"}]}
    # A group that reads no given column gets none.
    alone = byresult.child_specs([flag()], sockets, reference(), House())["ADSL"]
    assert "_TRTEDTC" not in [column["name"] for column in alone["columns"]]


def test_the_counts_name_what_stays_custom_and_what_no_record_reaches():
    sockets = sockets_of(SOCKETS)
    ref = reference()
    ref.plans["ADVS"] = Plan("ADVS", "spec/advs.yaml", {"output": {"columns": ["ABLFL"]},
                                                        "columns": []})
    ref.order.append("ADVS")
    records = [{"id": "trt.start.source", "unit": "mod-treatment", "status": "stated"},
               {"id": "trt.date.imputation", "unit": "mod-treatment", "status": "asked"},
               {"id": "custom:trt-end", "unit": "mod-treatment", "status": "conflict",
                "binds": ["adam:ADSL.TRTEDT"]},
               {"id": "tfl.population", "unit": "tfl-demographics", "status": "stated"}]
    decisions = [start(), imputation()]
    covered = {d.key: True for d in decisions}
    entries, counts = byresult.classify(records, decisions, sockets, ref, covered)
    assert counts == {"records": 4, "adam_covered": 2, "custom": 1, "table": 1,
                      "datasets_without_record": ["ADVS"]}
    assert entries[2]["gives"] == ["ADSL._TRTEDTC"]
    lines = byresult.lines(byresult.Report("k", ("catalog@2", "open-default@2"), decisions,
                                           counts=counts))
    assert "  adam_covered       2" in lines and lines[-1].endswith("ADVS")
