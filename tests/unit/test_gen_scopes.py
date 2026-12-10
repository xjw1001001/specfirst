"""The scope of a generated kit and its decision vector by (entry, unit) (ADR-048)."""

from __future__ import annotations

import hashlib
import json

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile.standard_form import StandardForm
from specfirst.gen import decisions, kits, probes, scopes, study
from specfirst.gen import design as designs
from specfirst.gen.rng import Stream

# The slice vectors of the kits 1 to 10 of the seed gen-2a, which the gates of the slice and
# of the read track generate, as the code before ADR-048 drew them: the sha256 of their
# canonical JSON (a list of ten entry -> value maps, sorted keys, no spaces).
SLICE_VECTORS_GEN_2A = "057751f570f6b17db854fcfbe861a378c8fe8c41a5318c3f8495e6690c268d4e"


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def house(root):
    return houses.load(houses.default_dir(root))


def _m1(catalog, house, number: int, seed: str = "gen-1b"):
    """Design and vector of kit `number` (1 to 10) of a set of the scope m1."""
    kit_seed = kits.kit_seed(seed, number)
    scenario = decisions.m1_scenario(number - 1)
    design, _ = kits.sample_design(kit_seed, study.catalog_label(catalog),
                                   kits.split_of(number), scenario)
    vector = decisions.sample_vector(
        catalog, house, design, probes.Parameters.of(design).as_record(),
        Stream(kit_seed, "decisions", designs.study_id(design), 0), kits.split_of(number),
        given=scenario["values"])
    return design, scenario, vector


def test_the_slice_vectors_of_the_seed_gen_2a_stay_as_they_were(catalog, house):
    found = []
    for number in range(1, 11):
        seed = kits.kit_seed("gen-2a", number)
        scenario = decisions.SCENARIOS[kits.scenario_of(seed, number)]
        design, _ = kits.sample_design(seed, study.catalog_label(catalog),
                                       kits.split_of(number), scenario)
        found.append(kits.draw_values(catalog, house, design, seed, kits.split_of(number),
                                      scenario["values"]))
    text = json.dumps(found, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(text.encode("ascii")).hexdigest() == SLICE_VECTORS_GEN_2A


def test_a_scope_names_its_units(catalog):
    assert scopes.units_of(catalog, scopes.SLICE) == decisions.SLICE_UNITS
    assert scopes.units_of(catalog, scopes.M1) == tuple(catalog.units)
    assert scopes.families(tuple(catalog.units)) == (
        "tfl-demographics", "tfl-ae-summary", "tfl-ae-soc-pt", "tfl-vitals-by-visit")
    with pytest.raises(scopes.ScopeError):
        scopes.check("everything")


def test_an_m1_vector_decides_every_unit_with_values_the_form_accepts(catalog, house):
    form = StandardForm(catalog)
    for number in (1, 4, 7):
        design, scenario, vector = _m1(catalog, house, number)
        assert list(vector) == scopes.keys(catalog, design, tuple(catalog.units))
        assert len(vector) in (62, 63)
        for (entry_id, unit), value in vector.items():
            form.check_value(entry_id, unit, value)   # raises on a stray or missing slot
        for key, rule in scenario["values"].items():
            assert vector[key]["rule"] == rule, key
        # Kit 7 leaves the vital signs table out; the others plan all four outputs.
        wanted = tuple(f for f in scopes.families(tuple(catalog.units))
                       if number != 7 or f != "tfl-vitals-by-visit")
        assert scopes.outputs(vector, tuple(catalog.units)) == wanted
        # The view of the adverse event summary has the form of a slice vector.
        seen = scopes.view(vector, decisions.OUTPUT_UNIT)
        slice_ids = {entry.id for entry in decisions.entries(catalog, design)}
        assert slice_ids <= set(seen)
        assert decisions.placebo_label(design, seen)
        # Every table family entry of the view is the family's own value.
        for entry_id, value in seen.items():
            if (entry_id, decisions.OUTPUT_UNIT) in vector:
                assert value is vector[(entry_id, decisions.OUTPUT_UNIT)]


def test_an_m1_vector_is_a_function_of_its_stream(catalog, house):
    design, scenario, vector = _m1(catalog, house, 2)
    parameters = probes.Parameters.of(design).as_record()
    again = decisions.sample_vector(catalog, house, design, parameters,
                                    Stream(kits.kit_seed("gen-1b", 2), "decisions",
                                           designs.study_id(design), 0),
                                    kits.split_of(2), given=scenario["values"])
    other = decisions.sample_vector(catalog, house, design, parameters,
                                    Stream("another", "decisions"), kits.split_of(2),
                                    given=scenario["values"])
    assert again == vector and other != vector
    with pytest.raises(decisions.DecisionError):
        decisions.sample_vector(catalog, house, design, parameters, Stream("x"),
                                given={("tfl.population", "tfl-nothing"): "safety"})


def test_slots_that_follow_other_decisions(catalog, house):
    design, _, vector = _m1(catalog, house, 1)
    first = decisions.post_baseline_encounters(design)[0]
    changed = dict(vector)
    changed[("tfl.columns.total", "tfl-ae-soc-pt")] = {"rule": "active_arms", "control": "?"}
    changed[("tfl.ae.socpt.sort", "tfl-ae-soc-pt")] = {
        "rule": "soc_alpha_pt_descending_in_column", "column": designs.dose_order(design)[-1]}
    changed[("bds.eot.record", "mod-bds-visits")] = {"rule": "last_analysis_visit",
                                                    "after": int(first["visitNumber"])}
    changed[("bds.window.table", "mod-bds-visits")] = {"rule": "midpoint_windows",
                                                      "visits": []}
    decisions.fit_slots(design, changed)
    seen = scopes.view(changed, "tfl-ae-soc-pt")
    placebo, highest = designs.dose_order(design)[0], designs.dose_order(design)[-1]
    assert changed[("tfl.columns.total", "tfl-ae-soc-pt")]["control"] == \
        decisions.column_label(design, seen, placebo)
    assert changed[("tfl.ae.socpt.sort", "tfl-ae-soc-pt")]["column"] == \
        decisions.column_label(design, seen, highest)
    # Under windows the end-of-treatment record follows a target day, not a visit number.
    assert changed[("bds.eot.record", "mod-bds-visits")]["after"] == first["plannedDay"]


def test_records_of_a_vector_read_back(catalog, house):
    design, _, vector = _m1(catalog, house, 3)
    records = scopes.records_of(vector, catalog)
    assert [(r["id"], r["unit"]) for r in records] == list(vector)
    assert scopes.as_vector(records) == vector
    assert scopes.as_list({("tfl.population", "tfl-ae-soc-pt"): "safety"}) == [
        {"id": "tfl.population", "unit": "tfl-ae-soc-pt", "rule": "safety"}]
    assert not scopes.included({}, "tfl-demographics")


def test_the_m1_scenarios_carry_the_slice_scenarios(catalog):
    for number, base in enumerate(decisions.SCENARIOS):
        scenario = decisions.m1_scenario(number)
        for entry_id, rule in base["values"].items():
            unit = decisions.OUTPUT_UNIT if entry_id.startswith("tfl.") else next(
                u for u in catalog.entry(entry_id).units)
            assert scenario["values"][(entry_id, unit)] == rule
        for key in ("arms", "feature"):
            if key in base:
                assert scenario[key] == base[key]
        for entry_id, unit in scenario["values"]:
            assert (entry_id, unit) in set(catalog.keys()), (entry_id, unit)
