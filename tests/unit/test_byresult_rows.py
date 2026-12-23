"""A socket of rows (BACKLOG i36.byresult-rows; ADR-025, amendment under ADR-051, step 2).

The section `rows` of the sockets file maps a dataset to the reference's row template (`row`)
that the house parent's row template (`house`), which the fragments write, stands in for. The
child spec of the dataset holds one row template with the reference's ID, the house's filter
and the derivations the fragments write into the house's row template; the working columns the
house's filter or the fragments read come from the layer the compile takes for the kit's SDTM.
A name the filter reads counts as taken by the socket, so the record is checked as any record.

Each refusal of `rows_problems` (and the one of the file's reader: two sockets of rows on one
dataset) holds on the control and fails on a planted defect (rule R5). The pilot's own case is
tests/byresult, B10-rows.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass

import pytest

from specfirst.machine import byresult
from specfirst.machine.byresult import Decision

FILTER = "_ADSLHELD = 'Y'"
KEY = ("pop.adsl.subjects", "mod-populations")
HELD = {"flag": {"condition": "_SCRNFAILDM <> 'Y' AND RANDFL = 'Y'", "false_value": "N",
                 "missing": "N"}}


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
    """A house whose parent spec of ADSL keeps the subjects in its row template `subjects`
    and knows a screen failure by DM.ARMNRS, with a layer for an SDTM without it."""

    adam = {"ADSL": {"parent": "adam/adsl.yaml", "inputs": {"DM": "dm"},
                     "without": {"DM.ARMNRS": "adam/adsl-without-armnrs.yaml"}}}

    def __init__(self, filter_: str = FILTER):
        self.filter = filter_

    def read(self, relative: str) -> dict:
        if relative == "adam/adsl-without-armnrs.yaml":
            return {"columns": [{"name": "_SCRNFAILDM", "type": "str", "derivation": {
                "flag": {"condition": "DM.ARMCD IN ('SCRNFAIL', 'Scrnfail')"}}}]}
        assert relative == "adam/adsl.yaml"
        return {"columns": [{"name": "RANDFL", "type": "str", "derivation": "'Y'"},
                            {"name": "_SCRNFAILDM", "type": "str", "derivation": {
                                "flag": {"condition": "DM.ARMNRS = 'SCREEN FAILURE'"}}}],
                "rows": [{"id": "subjects", "dataset": "DM", "filter": self.filter},
                         {"id": "unfiltered", "dataset": "DM"}]}


def reference(dm: set[str] | None = frozenset({"USUBJID", "ARMCD", "ACTARM"})
              ) -> byresult.Reference:
    """Pilot 7's form: ADSL keeps the subjects in its own row template treated-subjects; the
    SDTM's DM has no ARMNRS unless `dm` says so."""
    spec = {"output": {"columns": ["USUBJID", "SAFFL"]},
            "columns": [{"name": "USUBJID"}, {"name": "SAFFL"}],
            "rows": [{"id": "treated-subjects", "dataset": "DM",
                      "filter": "DM.ACTARM <> 'Screen Failure'", "derivations": {}}]}
    return byresult.Reference(folder=None, project="p.yaml", sdtm="sdtm",
                              plans={"ADSL": Plan("ADSL", "spec/adsl.yaml", spec)},
                              order=["ADSL"],
                              sdtm_columns=None if dm is None else {"dm": set(dm)})


def subjects(column: str = "_ADSLHELD", template: str = "subjects") -> Decision:
    """pop.adsl.subjects as its fragment writes it: a working value in the house's row
    template."""
    return Decision(KEY, {"rule": "exclude_screen_failures"}, {"ADSL": {
        "columns": [{"name": column, "type": "str"}],
        "rows": [{"id": template, "derivations": {column: copy.deepcopy(HELD)}}]}})


def safety() -> Decision:
    return Decision(("pop.safety.rule", "mod-populations"), {"rule": "treated"}, {"ADSL": {
        "columns": [{"name": "SAFFL", "type": "str", "derivation": "'Y'"}]}})


SOCKETS = {
    "sockets": 0,
    "datasets": {"ADSL": {"bring": {"columns": ["RANDFL", "_SCRNFAILDM"]}}},
    "rows": {"ADSL": {"row": "treated-subjects", "house": "subjects",
                      "why": "the house keeps the subjects of ADSL in its row template"}},
}


def sockets_of(data: dict) -> byresult.Sockets:
    sockets, problems = byresult.parse_sockets(data, "sockets.yaml")
    assert problems == []
    return sockets


def changed(change) -> dict:
    data = copy.deepcopy(SOCKETS)
    change(data)
    return data


def found(decisions=None, data=None, house=None, ref=None) -> list[str]:
    decisions = [subjects(), safety()] if decisions is None else decisions
    sockets = sockets_of(SOCKETS if data is None else data)
    house = house or House()
    ref = ref or reference()
    return (byresult.problems(decisions, sockets, ref, house)
            + byresult.rows_problems(byresult.with_house(sockets, house, ref.sdtm_columns),
                                     decisions, ref, house))


# ---- the file ----------------------------------------------------------------------------


def test_a_socket_of_rows_maps_a_dataset_to_two_row_templates():
    sockets = sockets_of(SOCKETS)
    assert sorted(sockets.rows) == ["ADSL"]
    rows = sockets.rows["ADSL"]
    assert (rows.dataset, rows.row, rows.house) == ("ADSL", "treated-subjects", "subjects")
    # A socket of rows is built: nothing is set aside but what is taken outside ADaM.
    assert sockets.aside() == set()


@pytest.mark.parametrize("rows", [
    # The closed section of catalog-4d, part 4d2: an entry ID to a row template.
    {"pop.adsl.subjects": {"dataset": "ADSL", "row": "treated-subjects", "why": "w"}},
    {"ADSL": {"row": "treated-subjects", "why": "w"}},
    {"ADSL": {"row": "treated-subjects", "house": "", "why": "w"}},
    {"ADSL": "treated-subjects"},
])
def test_a_socket_of_rows_out_of_form_is_refused(rows):
    _, problems = byresult.parse_sockets({**SOCKETS, "rows": rows}, "sockets.yaml")
    assert len(problems) == 1
    assert problems[0].endswith("names the reference's row template (`row`), the house "
                                "parent's it stands in for (`house`) and why, nothing else")


TEXT = """sockets: 0
datasets:
  ADSL:
    bring:
      columns: [RANDFL, _SCRNFAILDM]
rows:
  ADSL:
    row: treated-subjects
    house: subjects
    why: the house keeps the subjects of ADSL in its row template
"""


def test_the_file_is_read_as_written():
    sockets, problems = byresult.read_sockets(TEXT, "sockets.yaml")
    assert problems == [] and sockets == sockets_of(SOCKETS)


def test_planted_two_sockets_of_rows_on_one_dataset():
    # yaml.safe_load keeps the last of two keys and says nothing.
    text = TEXT + "  ADSL:\n    row: treated-subjects\n    house: subjects\n    why: again\n"
    _, problems = byresult.read_sockets(text, "sockets.yaml")
    assert problems == ["sockets.yaml: rows.ADSL: two sockets of rows on one dataset"]


def test_planted_a_key_given_twice_elsewhere():
    text = TEXT.replace("      columns: [RANDFL, _SCRNFAILDM]\n",
                        "      columns: [RANDFL, _SCRNFAILDM]\n      columns: [RANDFL]\n")
    _, problems = byresult.read_sockets(text, "sockets.yaml")
    assert problems == ["sockets.yaml: datasets.ADSL.bring.columns: given twice"]


# ---- the house ---------------------------------------------------------------------------


def test_the_house_parts_are_those_of_the_layer_the_compile_takes():
    def scrnfail(sdtm) -> str:
        return str(byresult.house_parts(House(), "ADSL", sdtm)[0]["_SCRNFAILDM"])

    assert "ARMCD" in scrnfail({"dm": {"USUBJID", "ARMCD"}})
    assert "ARMNRS" in scrnfail({"dm": {"USUBJID", "ARMCD", "ARMNRS"}})
    # Without the columns of the SDTM the compile takes no layer.
    assert "ARMNRS" in scrnfail(None)


def test_the_socket_of_rows_takes_the_houses_filter():
    sockets = byresult.with_house(sockets_of(SOCKETS), House(), {"dm": set()})
    assert sockets.rows["ADSL"].filter == FILTER


# ---- what a socket of rows may not do ----------------------------------------------------


def test_a_socket_of_rows_that_holds_has_no_problem():
    assert found() == []


def test_the_record_is_taken_by_the_socket_of_rows():
    sockets = byresult.with_house(sockets_of(SOCKETS), House(), {"dm": set()})
    assert byresult.taken(subjects(), sockets, reference()) == ["ADSL.rows:treated-subjects"]


@pytest.mark.parametrize("data, message", [
    (changed(lambda d: d["rows"].update(ADVS=d["rows"].pop("ADSL"))),
     "rows ADVS: the reference does not build ADVS"),
    (changed(lambda d: d["rows"]["ADSL"].update(row="all-subjects")),
     "rows ADSL: the reference's specification of ADSL has no row template 'all-subjects'"),
    (changed(lambda d: d["rows"]["ADSL"].update(house="everyone")),
     "rows ADSL: the house parent spec of ADSL has no row template 'everyone'"),
    (changed(lambda d: d["rows"]["ADSL"].update(house="unfiltered")),
     "rows ADSL: the house's row template 'unfiltered' of ADSL has no filter"),
    (changed(lambda d: d.pop("rows")),
     "pop.adsl.subjects (mod-populations): its fragment writes the row template 'subjects' "
     "of ADSL, and no socket of rows takes it"),
])
def test_planted_a_socket_of_rows_that_cannot_hold(data, message):
    assert message in found(data=data)


def test_planted_a_house_row_template_no_fragment_writes():
    assert found(decisions=[safety()]) == [
        "bring ADSL.RANDFL: nothing reads it", "bring ADSL._SCRNFAILDM: nothing reads it",
        "rows ADSL: no fragment of the vector writes the house's row template 'subjects'"]


def test_planted_a_filter_that_reads_what_nothing_writes():
    # The fragment writes its working value under another name: the house's filter reads
    # _ADSLHELD, and nothing gives it.
    problems = found(decisions=[subjects(column="_HELD"), safety()])
    assert ("rows ADSL: the house's filter reads _ADSLHELD, which no fragment of the vector "
            "writes and no socket brings") in problems


def test_a_filter_may_read_what_a_socket_brings():
    assert found(house=House("_ADSLHELD = 'Y' AND RANDFL = 'Y'")) == []


def test_planted_a_socket_of_rows_without_its_reason():
    data = changed(lambda d: d["rows"]["ADSL"].update(why=" "))
    assert found(data=data) == ["rows ADSL: a socket of rows gives its reason (`why`)"]


# ---- the build ---------------------------------------------------------------------------


def test_the_child_spec_holds_the_reference_row_template_with_the_houses_rule():
    child = byresult.child_specs([subjects()], sockets_of(SOCKETS), reference(),
                                 House())["ADSL"]
    assert child["rows"] == [{"id": "treated-subjects", "filter": FILTER,
                              "derivations": {"_ADSLHELD": HELD}}]
    columns = {column["name"]: column for column in child["columns"]}
    assert sorted(columns) == ["RANDFL", "_ADSLHELD", "_SCRNFAILDM"]
    # From the layer of the house for an SDTM without ARMNRS (ADR-029, decision 5).
    assert "ARMCD" in str(columns["_SCRNFAILDM"]["derivation"])


def test_the_probe_writes_the_derivations_of_the_row_template_as_missing_values():
    child = byresult.child_specs([subjects()], sockets_of(SOCKETS), reference(), House(),
                                 nulled=KEY)["ADSL"]
    assert child["rows"] == [{"id": "treated-subjects", "filter": FILTER,
                              "derivations": {"_ADSLHELD": byresult.NULL}}]


def test_records_whose_columns_one_filter_reads_are_built_together():
    house = House("_ADSLHELD = 'Y' AND SAFFL = 'Y'")
    sockets = byresult.with_house(sockets_of(SOCKETS), house, {"dm": set()})
    assert [[d.key[0] for d in group] for group in byresult.groups(
        [subjects(), safety()], sockets)] == [["pop.adsl.subjects", "pop.safety.rule"]]
    sockets = byresult.with_house(sockets_of(SOCKETS), House(), {"dm": set()})
    assert len(byresult.groups([subjects(), safety()], sockets)) == 2


def test_the_record_is_counted_as_any_record_of_adam():
    sockets = byresult.with_house(sockets_of(SOCKETS), House(), {"dm": set()})
    records = [{"id": KEY[0], "unit": KEY[1], "value": {"rule": "exclude_screen_failures"}}]
    entries, counts = byresult.classify(records, [subjects()], sockets, reference(),
                                        {KEY: True})
    assert entries == [{"id": KEY[0], "unit": KEY[1], "status": None, "kind": "adam",
                        "variables": ["ADSL.rows:treated-subjects"], "covered": True}]
    assert counts["adam_covered"] == 1 and "rows" not in counts
    report = byresult.Report("toy", ("catalog@4", "open-default@4"), [subjects()],
                             counts=counts, entries=entries)
    assert not any(line.strip().startswith("rows") for line in byresult.lines(report))


def test_the_probe_of_a_record_taken_by_a_socket_of_rows_builds_its_dataset_alone():
    calls = []

    def build(children: dict[str, dict], alone: str | None = None) -> byresult.Outcome:
        calls.append(alone)
        if alone is None:
            return byresult.Outcome(byresult.SAME)
        return byresult.Outcome(byresult.CHANGED, {alone: {"(structure)": 1}})

    checked = [subjects(), safety()]
    report = byresult.Report("toy", ("catalog@4", "open-default@4"), checked)
    said: list[str] = []
    covered = byresult.judge(report, checked, sockets_of(SOCKETS), reference(), House(), build,
                             said.append)
    # The group of each record, its probe, and the joint build; only the probe of
    # pop.adsl.subjects builds ADSL alone.
    assert calls == [None, "ADSL", None, None, None]
    assert covered[KEY] and not covered[("pop.safety.rule", "mod-populations")]
    assert report.groups[0]["probes"]["pop.adsl.subjects"] == {
        "level": byresult.CHANGED, "cells": 1, "alone": "ADSL"}
    assert ("by result: probe pop.adsl.subjects (its columns missing; ADSL built alone): "
            "1 cells change") in said
