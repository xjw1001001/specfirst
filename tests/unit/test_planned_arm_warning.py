"""A planned arm with subjects in ADSL and none in an analysis set: a warning of the build,
a problem under --strict (the base session's answer of 2026-12-14, for the owner, with the
fix of the zero-dose control; catalog-4d). The tests failed on main `eb99e42` (R5)."""

from __future__ import annotations

from types import SimpleNamespace

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst import kitdesign
from specfirst.machine import ars, build

ARMS = (kitdesign.Arm("Pbo", "Placebo", 0.0, "mg"), kitdesign.Arm("Lo", "Low Dose", 54.0, "mg"),
        kitdesign.Arm("Hi", "High Dose", 81.0, "mg"))
SAFETY = {"id": "Saf", "condition": {"dataset": "ADSL", "variable": "SAFFL",
                                     "comparator": "EQ", "value": ["Y"]}}


def kit(arms=ARMS):
    return SimpleNamespace(id="K", design=kitdesign.Design(model="parallel", arms=arms))


def folder_with(tmp_path, armcd, saffl, by="ARMCD"):
    adam = tmp_path / build.ADAM
    adam.mkdir(parents=True)
    pq.write_table(pa.table({"USUBJID": [f"S{n}" for n in range(len(armcd))], by: armcd,
                             "SAFFL": saffl}), adam / "adsl.parquet")
    return tmp_path


@pytest.fixture
def event(monkeypatch):
    monkeypatch.setattr(ars, "columns", lambda event, key: {"ADSL": ["SAFFL"]})
    return SimpleNamespace(problems=[], sets={"Saf": SAFETY})


def test_an_arm_with_subjects_and_none_in_the_set_is_listed(tmp_path, event):
    folder = folder_with(tmp_path, ["Pbo", "Lo", "Hi", "Hi"], ["Y", "Y", "N", "N"])
    assert build.planned_arm_warnings(kit(), folder, event, "USUBJID") == [
        "the planned arm Hi has 2 subjects in ADSL and none in the analysis set Saf"]


def test_an_arm_nobody_entered_and_arms_in_the_set_are_not(tmp_path, event):
    folder = folder_with(tmp_path, ["Pbo", "Lo"], ["Y", "Y"])
    assert build.planned_arm_warnings(kit(), folder, event, "USUBJID") == []


def test_without_armcd_the_arm_is_read_by_its_name(tmp_path, event):
    folder = folder_with(tmp_path, ["Placebo", "Low Dose", "High Dose"], ["Y", "N", "Y"],
                         by="ARM")
    assert build.planned_arm_warnings(kit(), folder, event, "USUBJID") == [
        "the planned arm Lo has 1 subjects in ADSL and none in the analysis set Saf"]


def test_a_kit_without_planned_arms_gives_no_warning(tmp_path, event):
    folder = folder_with(tmp_path, ["Pbo"], ["N"])
    assert build.planned_arm_warnings(SimpleNamespace(design=None), folder, event,
                                      "USUBJID") == []
    assert build.planned_arm_warnings(kit(()), folder, event, "USUBJID") == []


def test_the_build_command_takes_strict():
    from specfirst import cli

    parsed = cli.build_parser().parse_args(["build", "cdiscpilot01", "--strict"])
    assert parsed.strict is True
