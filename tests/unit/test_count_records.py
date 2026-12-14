"""count.records (ADR-048, amendment of gen-2c, 2026-12-12): the method the frozen house
open-default@3 binds for the alternative `subjects_and_events` of tfl.ae.socpt.counts
(Mth_EventCount, "Method registry: count.records"). Both engines count every record of a
cell whose analysis variable is not missing (rule R11), bound by rule B2, and the
recomputation script counts the same. Where a count of subjects would give another
number, the tests say so: a count of distinct values, planted for count.records, fails
them (rule R5; the plants are in the report of gen-2c).
"""

from __future__ import annotations

import json

import pytest
import test_recompute as rc
import toy_results as toy

from specfirst.machine import ard, ars, registry, rengine
from specfirst.recompute.reading import Event

# Safety set S1 to S7; treatment-emergent records of AEDECOD by arm: A has S1 AF twice and
# S2 RASH (3 records, 2 subjects), B has S5 MI and S6 RASH (2), C none (0).
EXPECTED = {"Arm_A": 3, "Arm_B": 2, "Arm_C": 0}


def _event_data() -> dict:
    data = toy.event_data()
    data["methods"].append({
        "id": "M_EV", "name": "Count of records by group",
        "description": "Method registry: count.records",
        "operations": [toy.operation("M_EV_n", "Count of records", 1)]})
    data["analyses"].append(toy.analysis("A_EV", "M_EV", "ADAE", "AEDECOD", [("ARM", True)],
                                         analysisSetId="SAF", dataSubsetId="TEAE"))
    return data


def test_the_registry_binds_count_of_records_by_its_description(root):
    known = registry.load(root)
    assert known.method("count.records").implementations == ("python", "r")
    assert known.by_ars_name("Count of records") == [("count.records", "n")]
    event = ars.index(_event_data())
    binding = ars.bind(event, known)
    assert binding.operations["M_EV_n"] == ("count.records", "n")


def test_the_python_engine_counts_every_record_of_a_cell(root):
    rows = toy.run(root, _event_data())
    found = {arm: rows[f"ard:A_EV/M_EV_n/{arm}"] for arm in EXPECTED}
    assert {arm: row["raw_value"] for arm, row in found.items()} == EXPECTED
    assert {row["method_id"] for row in found.values()} == {"count.records"}


def test_the_r_engine_gives_the_same_rows(root, tmp_path):
    if not rengine.available():
        pytest.skip("Rscript is not installed")
    known = registry.load(root)
    event = ars.index(_event_data())
    binding = ars.bind(event, known)
    path = tmp_path / "event.json"
    path.write_text(json.dumps(event.data), encoding="ascii")
    tables = toy.tables()
    rows, meta, _ = rengine.run(root, tmp_path / "work", path, registry.json_path(root),
                                binding, tables, "USUBJID")
    assert rengine.data_problems(meta, tables) == []
    theirs = {row["id"]: row["raw_value"] for row in rows if row["id"].startswith("ard:A_EV/")}
    assert theirs == {f"ard:A_EV/M_EV_n/{arm}": n for arm, n in EXPECTED.items()}
    ours = ard.run(event, known, binding, tables)
    assert [row["id"] for row in rows] == [row["id"] for row in ours]


def test_the_recomputation_script_counts_records(tmp_path):
    """rc.ADSL: the safety set S1 to S7; RACE in arm A W, empty, B (2 records with a value,
    2 values), in arm B W, W, missing, B (3 records, 2 values)."""
    data = rc.toy_event()
    data["methods"].append({"id": "M_Rec", "description": "Method registry: count.records",
                            "operations": [{"id": "M_Rec_1", "name": "Count of records",
                                            "order": 1}]})
    data["analyses"].append({
        "id": "An_Rec", "name": "Records with a race", "dataset": "ADSL", "variable": "RACE",
        "analysisSetId": "Set", "methodId": "M_Rec",
        "orderedGroupings": [{"order": 1, "groupingId": "G_Arm", "resultsByGroup": True}]})
    event = Event(data, "toy", rc.REGISTRY, {})
    assert [(op.method, op.operation) for op in event.analysis("An_Rec").operations] == [
        ("count.records", "n")]
    text = rc.write(event, "An_Rec")
    assert "count.records" in text
    rows = rc.run_python(tmp_path, text)
    assert rows == {("M_Rec_1", "Arm_A"): "2.0", ("M_Rec_1", "Arm_B"): "3.0"}
