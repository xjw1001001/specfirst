"""A planned arm with subjects in ADSL and none in an analysis set: a warning of the build,
a problem under --strict (the base session's answer of 2026-12-14, for the owner, with the
fix of the zero-dose control; catalog-4d). The tests failed on main `eb99e42` (R5); the
event of tests/toy_results.py with a set no analysis uses failed on `c3e4406`, whose
warning read every set of the event and so stopped the pilot's build (review F1)."""

from __future__ import annotations

from types import SimpleNamespace

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import toy_results as toy

from specfirst import kitdesign
from specfirst.machine import ars, build

# The toy ADSL has ARM and no ARMCD: the arms are read by their names A and B; C is
# planned and nobody entered it.
ARMS = (kitdesign.Arm("ArmA", "A", 0.0, "mg"), kitdesign.Arm("ArmB", "B", 54.0, "mg"),
        kitdesign.Arm("ArmC", "C", 81.0, "mg"))
ITT = {"id": "ITT", "name": "Intent-to-treat set", **toy.condition("ADSL", "ITTFL", "EQ", "Y")}


def kit(arms=ARMS):
    return SimpleNamespace(id="K", design=kitdesign.Design(model="parallel", arms=arms))


def event(unused_set=True):
    """The toy event, with a set that no analysis uses and whose column ADSL lacks."""
    data = toy.event_data()
    if unused_set:
        data["analysisSets"].append(ITT)
    found = ars.index(data)
    assert not found.problems
    return found


def folder_with(tmp_path, **changes):
    adsl = {**toy.ADSL, **changes}
    adam = tmp_path / build.ADAM
    adam.mkdir(parents=True)
    pq.write_table(pa.table(adsl), adam / "adsl.parquet")
    pq.write_table(pa.table(toy.ADAE), adam / "adae.parquet")
    return tmp_path


def test_a_set_no_analysis_uses_is_not_read(tmp_path):
    """The pilot's safety event defines an ITT set no analysis uses, on a column the build
    does not load: the warning reads the sets of the analyses only (review F1)."""
    assert build.planned_arm_warnings(kit(), folder_with(tmp_path), event(), "USUBJID") == []


def test_an_arm_with_subjects_and_none_in_the_set_is_listed(tmp_path):
    folder = folder_with(tmp_path, SAFFL=["Y"] * 4 + ["N"] * 4)
    assert build.planned_arm_warnings(kit(), folder, event(), "USUBJID") == [
        "the planned arm ArmB has 4 subjects in ADSL and none in the analysis set SAF"]


def test_by_armcd_where_adsl_has_it(tmp_path):
    folder = folder_with(tmp_path, ARMCD=["ArmA"] * 4 + ["ArmB"] * 4,
                         SAFFL=["N"] * 4 + ["Y"] * 4)
    assert build.planned_arm_warnings(kit(), folder, event(), "USUBJID") == [
        "the planned arm ArmA has 4 subjects in ADSL and none in the analysis set SAF"]


def test_an_arm_nobody_entered_and_a_kit_without_planned_arms_give_none(tmp_path):
    folder = folder_with(tmp_path, SAFFL=["N"] * 8)
    assert build.planned_arm_warnings(SimpleNamespace(design=None), folder, event(),
                                      "USUBJID") == []
    assert build.planned_arm_warnings(kit(()), folder, event(), "USUBJID") == []
    assert len(build.planned_arm_warnings(kit(), folder, event(), "USUBJID")) == 2


def test_the_build_command_takes_strict():
    from specfirst import cli

    parsed = cli.build_parser().parse_args(["build", "cdiscpilot01", "--strict"])
    assert parsed.strict is True


@pytest.mark.parametrize("warnings, strict, failed", [
    ([], True, False), (["SAF: the planned arm ArmB ..."], False, False),
    (["SAF: the planned arm ArmB ..."], True, True)])
def test_strict_fails_the_build_on_a_warning_of_the_manifest(warnings, strict, failed):
    record = {"warnings": warnings} if warnings else {}
    assert build.strict_failure(record, strict) is failed


def test_the_results_record_each_warning_in_the_manifest(tmp_path, monkeypatch):
    """build_results writes each warning of planned_arm_warnings into the manifest's
    record and prints it (review F3); the engines are not run here."""
    spec = SimpleNamespace(id="RS", subject_key="USUBJID")
    monkeypatch.setattr(build, "result_inputs", lambda root, into, spec: SimpleNamespace(
        event="EVENT", registry=None, binding=None, tables=None))
    monkeypatch.setattr(build, "planned_arm_warnings", lambda kit, into, found, key: [
        f"the planned arm ArmB ... ({found}, {key})"])

    class Stop(Exception):
        pass

    def stop(*args, **kwargs):
        raise Stop

    monkeypatch.setattr(build.ard, "run", stop)
    record: dict = {}
    printed: list[str] = []
    monkeypatch.setattr(build, "sha256_file", lambda path: "0" * 64)
    monkeypatch.setattr(build.registries, "json_path", lambda root: tmp_path)
    with pytest.raises(Stop):
        build.build_results(tmp_path, SimpleNamespace(id="K", results=[spec]), tmp_path,
                            record, printed.append)
    assert record["warnings"] == ["RS: the planned arm ArmB ... (EVENT, USUBJID)"]
    assert printed == ["build K: warning: RS: the planned arm ArmB ... (EVENT, USUBJID)"]
