"""P4 over every output of a kit of the scope m1 (`verify.mutate_outputs`, ADR-048 decision 7),
without a build: a stand-in for `gold.Workbench` gives each output a grid that follows one
decision of the vector, so that the matrix logic meets each case. Each defect P4 must report
is planted (rule R5): a pair the claiming output does not separate, an output that does not
read the decision and changes, an output whose condition says it cannot differ and that
differs, and a build that fails for a reason that is not a refusal. A refusal by a
verification of `verify.REFUSALS` separates. The coverage of a matrix (`verify.p4_coverage`)
fails on a P4 over the empty set of decisions, on one that leaves out a decision an output
reads, and on a summary that counts other decisions."""

from __future__ import annotations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, gold, kits, scopes, study, verify

DECISION = ("tfl.ae.socpt.counts", "tfl-ae-soc-pt")
OUTPUTS = {"tfl-ae-soc-pt": "Out_AESOCPT", "tfl-demographics": "Out_DM"}


@pytest.fixture(scope="module")
def kit(root):
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    seed = kits.kit_seed("gen-1b", 1)
    scenario = decisions.m1_scenario(0)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", scenario, "m1")
    vector = kits.draw_vector(catalog, house, design, seed, "train", scenario["values"])
    return catalog, house, design, scopes.records_of(vector, catalog)


def _grid(text: str) -> dict:
    return {"columns": [{"label": "A"}],
            "rows": [{"label": "Any", "cells": [{"text": text}]}]}


class Bench:
    """A stand-in for gold.Workbench: the grids follow the value of `DECISION`."""

    shows = None   # (value of the decision) -> {output ID: grid} or an exception

    def __init__(self, *args, **options):
        self.runs = 0

    def show(self, records, arms):
        value = next(r["value"] for r in records if (r["id"], r["unit"]) == DECISION)
        made = type(self).shows(value["rule"])
        if isinstance(made, Exception):
            raise made
        return type("Shown", (), {"grids": made})()


def _run(root, kit, monkeypatch, shows, by_output=None, reach_tables=None):
    catalog, house, design, records = kit
    Bench.shows = staticmethod(shows)
    monkeypatch.setattr(gold, "Workbench", Bench)
    name = gold.decision_id({"id": DECISION[0], "unit": DECISION[1]}, catalog)
    if by_output is None:
        by_output = {name: {"Out_AESOCPT": ["adam:ADAE.AEDECOD"]}}
    log = [{"data": "twin", "parameters": {}}]
    return verify.mutate_outputs(root, catalog, house, root, "twin", design, records,
                                 by_output, OUTPUTS, log, root, reach_tables=reach_tables,
                                 only={DECISION})


def _honest(rule):
    return {"Out_AESOCPT": _grid("3 (10.0)" + (" 5" if rule == "subjects_and_events" else "")),
            "Out_DM": _grid("48")}


def test_a_decision_its_output_separates_is_separated(root, kit, monkeypatch):
    matrix, defects, unfit = _run(root, kit, monkeypatch, _honest)
    item = matrix["decisions"][0]
    assert (defects, unfit) == ([], [])
    assert item["identifiable"] == "separated" and item["outputs"] == ["tfl-ae-soc-pt"]
    pair = item["pairs"][0]
    assert pair["claimed"] and pair["separated"] and pair["refused"] == []
    assert pair["outputs"]["tfl-ae-soc-pt"]["cells"] == 1
    assert not pair["outputs"]["tfl-demographics"]["read"]


def test_a_claimed_pair_the_output_does_not_separate_is_unfit(root, kit, monkeypatch):
    _, defects, unfit = _run(root, kit, monkeypatch, lambda rule: _honest("subjects"))
    assert defects == [] and len(unfit) == 1 and "tfl-ae-soc-pt" in unfit[0]


def test_an_output_that_does_not_read_the_decision_and_changes_is_a_defect(
        root, kit, monkeypatch):
    def shows(rule):
        made = _honest(rule)
        made["Out_DM"] = _grid("48" if rule == "subjects" else "47")
        return made

    _, defects, _ = _run(root, kit, monkeypatch, shows)
    assert any("tfl-demographics does not read" in line for line in defects)


def test_an_output_whose_condition_says_it_cannot_differ_and_differs_is_a_defect(
        root, kit, monkeypatch):
    never = {"tfl-ae-soc-pt": {DECISION[0]: {"when": {"never": True}, "note": "planted"}}}
    _, defects, unfit = _run(root, kit, monkeypatch, _honest, reach_tables=never)
    assert unfit == []
    assert any(verify.NOT_CLAIMED_BUT_SEPARATED in line for line in defects)


def test_a_refusal_separates_and_another_failure_is_a_defect(root, kit, monkeypatch):
    refusal = gold.GoldError("ADVS: the verification one-time-point-per-parameter-and-visit "
                             "fails on 3 records")

    def refused(rule):
        return refusal if rule == "subjects_and_events" else _honest(rule)

    matrix, defects, unfit = _run(root, kit, monkeypatch, refused)
    pair = matrix["decisions"][0]["pairs"][0]
    assert (defects, unfit) == ([], [])
    assert pair["refused"] == ["one-time-point-per-parameter-and-visit"] and pair["separated"]
    assert matrix["summary"]["pairs_refused"] == 1
    assert matrix["summary"]["refusals"] == {"one-time-point-per-parameter-and-visit": 1}
    assert matrix["summary"]["separated_by_refusal"] == [f"{DECISION[0]}@{DECISION[1]}"]

    def failed(rule):
        return gold.GoldError("yamaa: a column is missing") if rule == "subjects_and_events" \
            else _honest(rule)

    _, defects, _ = _run(root, kit, monkeypatch, failed)
    assert any("cannot be built" in line for line in defects)


def test_the_refusals_are_verifications_of_the_catalog(root):
    text = (root / "standard" / "catalog@3" / "templates" /
            "bds.timepoint.handling.yaml").read_text(encoding="utf-8")
    for name in verify.REFUSALS:
        assert name in text
    assert verify.refused_by("x one-position-per-parameter-and-visit y") == \
        "one-position-per-parameter-and-visit"
    assert verify.refused_by("a column is missing") is None


def _every(root, kit, monkeypatch, only):
    """mutate_outputs over the decisions of `only` (None: every decision of the kit)."""
    catalog, house, design, records = kit
    Bench.shows = staticmethod(_honest)
    monkeypatch.setattr(gold, "Workbench", Bench)
    name = gold.decision_id({"id": DECISION[0], "unit": DECISION[1]}, catalog)
    log = [{"data": "twin", "parameters": {}}]
    return verify.mutate_outputs(root, catalog, house, root, "twin", design, records,
                                 {name: {"Out_AESOCPT": ["adam:ADAE.AEDECOD"]}}, OUTPUTS, log,
                                 root, only=only)


def test_p4_fails_when_it_checks_no_decision_or_fewer_than_the_kit_reads(
        root, kit, monkeypatch):
    """Base, 2026-12-11: a P4 over an empty set of decisions passed with zero of everything.
    The coverage of the matrix must fail on it, and on a matrix that leaves out a decision
    an output reads; a matrix of every decision passes."""
    _, _, _, records = kit
    read = {f"{DECISION[0]}@{DECISION[1]}"}
    wanted = [r for r in records if r.get("value") is not None]
    full = {"decisions": [{"id": r["id"], "unit": r["unit"],
                           "read": f"{r['id']}@{r['unit']}" in read} for r in wanted],
            "summary": {"decisions": len(wanted)}}
    assert verify.p4_coverage(full, records, read) == []
    # Planted: the empty set, as the scratch run gave it.
    empty, defects, unfit = _every(root, kit, monkeypatch, set())
    assert (empty["summary"]["decisions"], defects, unfit) == (0, [], [])
    found = verify.p4_coverage(empty, records, read)
    assert len(found) == 1 and found[0].startswith("checked no decision")
    # Planted: one decision checked, not the one an output reads.
    other = ("tfl.ae.socpt.sort", "tfl-ae-soc-pt")
    one, _, _ = _every(root, kit, monkeypatch, {other})
    found = verify.p4_coverage(one, records, read)
    assert any(line.startswith(f"checked 1 of the kit's {len(wanted)} decisions")
               for line in found)
    assert any("an output reads" in line and f"{DECISION[0]}@{DECISION[1]}" in line
               for line in found)
    # Planted: a summary that counts another number of decisions than the matrix holds.
    counted = {**full, "summary": {"decisions": len(wanted) + 1}}
    assert any("the summary counts" in line for line in verify.p4_coverage(
        counted, records, read))
