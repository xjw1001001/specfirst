"""The scope of a generated kit and its decision vector by (entry, unit) (ADR-048)."""

from __future__ import annotations

import hashlib
import inspect
import json

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile.standard_form import StandardForm
from specfirst.gen import decisions, kits, pgfix, probes, reaches, scopes, study, verify
from specfirst.gen import design as designs
from specfirst.gen.rng import Stream

# The slice vectors of the kits 1 to 10 of the seed gen-2a, which the gates of the slice and
# of the read track generate, as the code before ADR-048 drew them: the sha256 of their
# canonical JSON (a list of ten entry -> value maps, sorted keys, no spaces).
SLICE_VECTORS_GEN_2A = "057751f570f6b17db854fcfbe861a378c8fe8c41a5318c3f8495e6690c268d4e"

# The study of kit 4 of the seed gen-2a as main generated it before ADR-048: the sha256 of
# its 27 files of JSON, XML and YAML and of its two truth files (not study.json, the log of
# probes or Parquet), each as its path, a zero byte, its bytes and a zero byte, in path
# order. ADR-048 decision 8: gen-1b changes no SDTM, design or truth of a slice study.
SLICE_STUDY_GEN_2A_4 = "40c956dc7fe92760933167b640f362c99e93532680915b08e71d546a36379431"

# study.json and the log of probes of that study as main 40d4b1d wrote them in kit 4 of
# the seed gen-2a (sha256 of each file; the compare of the slice kits, 2026-12-11).
# Base, 2026-12-11: a kit of the slice keeps its files byte for byte; no scope in its
# manifests, and the texts of gen-2a in its log and identifiability.
SLICE_STUDY_JSON_GEN_2A_4 = "b1d0cdd8837c09cc0284d3fe2da2d22aac2f11b55ca0907d74b42601ada1955d"
SLICE_PROBES_GEN_2A_4 = "5cb4d8648644452d27db01ef364d0c1fe967fa2e75569229494642786b816804"

# The version of the generator those files name: main 40d4b1d's GENERATOR. Each file of a
# study names the version (in Parquet's metadata too, so study.json's hashes follow it),
# and the bump of a version alone is no change of a slice study's SDTM, design or truth:
# the test writes the study under this version (gen-3b's bump to gen-1b.1 on main 2327578
# changed the stamp and nothing else; the clean-clone gates on 0715a89).
SLICE_STUDY_GENERATOR = "read-2b.1"

# The pins above are of the pair catalog@3, open-default@3, the default pair until
# catalog-4d; they hold with that pair made the default again. Over catalog@4, the default
# pair from catalog-4d (part 4d2), the vectors decide pop.adsl.subjects too, and the study
# plants its two probes (screen_failure_never_dosed, subject_without_disposition_or_dose):
# the same pins, taken on 2026-12-16 (re-pin approved by the base session, P6).
PAIR_3 = ("catalog@3", "open-default@3")
PAIR_4 = ("catalog@4", "open-default@4")
SLICE_VECTORS_GEN_2A_V4 = "c2873ae87c5a2d5e488e2f3049375392a5571a8023f44110e1cc433ad2c8a5c8"
SLICE_STUDY_GEN_2A_4_V4 = "69caf5414385fa4ad9b20080c3fcea375c8f654503063e3a06cb0b67eb38478c"
SLICE_STUDY_JSON_GEN_2A_4_V4 = "e7299ae5f261bb9a0ebc80118bb1009c1a0d4c124e23e8bc79cc9c4106c7667c"
SLICE_PROBES_GEN_2A_4_V4 = "3a2a93b6762cfb6bb05d3056bc9fb15c7aea7318738b973ea773a9eb84aeadfe"

# The field paths of the ten slice designs of the seed gen-2a as main drew them before
# ADR-048 (an item of a list is "[]"), and their vital sign tests. ADR-048 decision 4:
# a slice design draws no new field; what m1 needs is added to an m1 design only.
SLICE_DESIGN_PATHS = frozenset("""
archetype catalog collection.adverseEvents.causality[]
collection.adverseEvents.dictionary collection.disposition.subcategories.study
collection.disposition.subcategories.treatment collection.exposure.firstDoseTime
collection.visits.unscheduled design generator process.adverseEvents.doseEffect
process.adverseEvents.eventsPerSubject process.adverseEvents.pretreatmentRate
process.discontinuation.active process.discontinuation.placebo process.enrolmentPerWeek
process.screenFailureRate sites[].country sites[].name sites[].weight study.label
study.name study.startDate study.studyPhase studyDesign.activities[].name
studyDesign.activities[].tests[].decimals
studyDesign.activities[].tests[].encounterIds[] studyDesign.activities[].tests[].test
studyDesign.activities[].tests[].testCode studyDesign.activities[].tests[].unit
studyDesign.analysisPopulations[].name studyDesign.analysisPopulations[].text
studyDesign.arms[].description studyDesign.arms[].dose studyDesign.arms[].label
studyDesign.arms[].name studyDesign.arms[].plannedNumber
studyDesign.arms[].studyInterventionId studyDesign.arms[].type
studyDesign.blindingSchema studyDesign.elements[].armId studyDesign.elements[].epochId
studyDesign.elements[].label studyDesign.elements[].name
studyDesign.encounters[].epochId studyDesign.encounters[].label
studyDesign.encounters[].name studyDesign.encounters[].plannedDay
studyDesign.encounters[].visitNumber studyDesign.encounters[].windowLower
studyDesign.encounters[].windowUpper studyDesign.epochs[].name studyDesign.epochs[].type
studyDesign.model studyDesign.population.plannedAge.maxValue
studyDesign.population.plannedAge.minValue
studyDesign.population.plannedEnrollmentNumber
studyDesign.randomization.allocationRatio[] studyDesign.randomization.blockSize
studyDesign.studyInterventions[].doseForm studyDesign.studyInterventions[].frequency
studyDesign.studyInterventions[].label studyDesign.studyInterventions[].name
studyDesign.studyInterventions[].role studyDesign.studyInterventions[].route
studyDesign.studyInterventions[].type studyDesign.studyInterventions[].unit
""".split())
SLICE_DESIGN_TESTS = frozenset({"DIABP", "HEIGHT", "PULSE", "SYSBP", "TEMP", "WEIGHT"})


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
                                   kits.split_of(number), scenario, scopes.M1)
    vector = decisions.sample_vector(
        catalog, house, design, probes.Parameters.of(design).as_record(),
        Stream(kit_seed, "decisions", designs.study_id(design), 0), kits.split_of(number),
        given=scenario["values"])
    return design, scenario, vector


def _default_pair(root, monkeypatch, pair: tuple[str, str]):
    """The pair `pair` made the default (the generator samples over the default catalog)."""
    from specfirst.compile import versions

    monkeypatch.setattr(versions, "DEFAULT_CATALOG", pair[0])
    monkeypatch.setattr(versions, "DEFAULT_HOUSE", pair[1])
    return houses.load_pair(root, *pair)


@pytest.mark.parametrize("pair, wanted", [(PAIR_3, SLICE_VECTORS_GEN_2A),
                                          (PAIR_4, SLICE_VECTORS_GEN_2A_V4)])
def test_the_slice_vectors_of_the_seed_gen_2a_stay_as_they_were(root, monkeypatch, pair,
                                                                wanted):
    catalog, house = _default_pair(root, monkeypatch, pair)
    found = []
    for number in range(1, 11):
        seed = kits.kit_seed("gen-2a", number)
        scenario = decisions.SCENARIOS[kits.scenario_of(seed, number)]
        design, _ = kits.sample_design(seed, study.catalog_label(catalog),
                                       kits.split_of(number), scenario)
        found.append(kits.draw_values(catalog, house, design, seed, kits.split_of(number),
                                      scenario["values"]))
    text = json.dumps(found, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(text.encode("ascii")).hexdigest() == wanted


def _paths(value: object, at: str = ""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _paths(item, f"{at}.{key}" if at else key)
    elif isinstance(value, list):
        for item in value:
            yield from _paths(item, at + "[]")
    else:
        yield at


def _new_fields(design: dict) -> list[str]:
    """What a design has that no slice design of main had: a field, or a vital sign test."""
    tests = {test["testCode"] for activity in design["studyDesign"]["activities"]
             for test in activity.get("tests", [])}
    return sorted(set(_paths(design)) - SLICE_DESIGN_PATHS) + sorted(tests - SLICE_DESIGN_TESTS)


def _designs(catalog, scope: str = scopes.SLICE) -> list[dict]:
    found = []
    for number in range(1, 11):
        seed = kits.kit_seed("gen-2a", number)
        scenario = decisions.SCENARIOS[kits.scenario_of(seed, number)]
        found.append(kits.sample_design(seed, study.catalog_label(catalog),
                                        kits.split_of(number), scenario, scope)[0])
    return found


def test_a_slice_design_draws_no_new_field(catalog, monkeypatch):
    assert [_new_fields(design) for design in _designs(catalog)] == [[]] * 10
    # An m1 design has its own: the check sees them.
    m1 = _new_fields(_designs(catalog, scopes.M1)[0])
    assert {"scope", "BMI"} <= set(m1)
    assert any(path.startswith("collection.vitalSigns.") for path in m1)
    # Planted (rule R5): a sampler that draws one more field for every design.
    original = pgfix._sample

    def drawing_more(seed: str, label: str) -> dict:
        design = original(seed, label)
        design["process"]["vitalSignsTwice"] = True
        return design

    monkeypatch.setattr(pgfix, "_sample", drawing_more)
    assert [_new_fields(design) for design in _designs(catalog)] == [
        ["process.vitalSignsTwice"]] * 10


def test_a_kit_is_of_the_slice_unless_its_caller_names_the_scope():
    # Base, 2026-12-09: the scope of the exam's sealed kits is for exam and base to name;
    # the default is the slice, which every caller takes today, and does not change
    # silently.
    for function in (kits.generate, kits.sample_design, pgfix.sample):
        assert inspect.signature(function).parameters["scope"].default == scopes.SLICE


@pytest.mark.parametrize("pair, wanted", [
    (PAIR_3, (SLICE_STUDY_GEN_2A_4, SLICE_STUDY_JSON_GEN_2A_4, SLICE_PROBES_GEN_2A_4)),
    (PAIR_4, (SLICE_STUDY_GEN_2A_4_V4, SLICE_STUDY_JSON_GEN_2A_4_V4,
              SLICE_PROBES_GEN_2A_4_V4))])
def test_a_slice_study_keeps_its_sdtm_design_and_truth(root, tmp_path, monkeypatch, pair,
                                                       wanted):
    import specfirst.gen

    catalog, house = _default_pair(root, monkeypatch, pair)
    for module in (specfirst.gen, study, pgfix):
        monkeypatch.setattr(module, "GENERATOR", SLICE_STUDY_GENERATOR)
    seed, split = kits.kit_seed("gen-2a", 4), kits.split_of(4)
    scenario = decisions.SCENARIOS[kits.scenario_of(seed, 4)]
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), split, scenario)
    values = kits.draw_values(catalog, house, design, seed, split, scenario["values"])
    study.generate(root, design, seed, tmp_path, values=values)
    names = sorted(path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*")
                   if path.is_file() and path.name != "study.json"
                   and (path.suffix in (".json", ".xml", ".yaml")
                        or path.name == "subjects.jsonl"))
    digest = hashlib.sha256()
    for name in names:
        digest.update(name.encode("ascii") + b"\0" + (tmp_path / name).read_bytes() + b"\0")
    assert len(names) == 27
    assert digest.hexdigest() == wanted[0]
    assert "scope" not in study.read_manifest(tmp_path)
    for name, file_hash in (("study.json", wanted[1]), ("gold/probes.jsonl", wanted[2])):
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == file_hash, name


def test_the_slice_keeps_the_texts_of_gen_2a_and_m1_has_its_own():
    """The texts a kit of the slice writes in its log of probes and its identifiability:
    those of gen-2a, word for word (base, 2026-12-11). The wording of m1 lives apart, so an
    edit of it cannot reach a kit of the slice."""
    assert verify.NO_PROBE == (
        "the output reads it, but under the other decisions of the kit its alternatives "
        "give the same output on any data of this design that follow SDTMIG v3.4 "
        "(probes.REACHES)")
    assert probes.REACHES["pop.safety.rule"]["note"] == (
        "the two rules differ in the subjects dosed without being randomized; such a "
        "subject has no planned arm (in a randomized design the arm is assigned at "
        "randomization: DM.ARMCD empty, ARMNRS NOT ASSIGNED, SDTMIG v3.4 DM; per "
        "recommendation, pending SME review), so it stands in a column only by actual "
        "treatment, and only a table on the safety set reads the rule")
    assert "keep the premise its row names" in verify.NO_PROBE_M1
    for family, table in reaches.REACHES_M1.items():
        if "pop.safety.rule" in table:
            row = table["pop.safety.rule"]
            assert row["when"] == probes.REACHES["pop.safety.rule"]["when"], family
            assert "efficacy-evaluable set" in row["note"], family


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
        # catalog@4 adds pop.adsl.subjects to the 62 or 63 keys of catalog@3.
        assert len(vector) in (63, 64)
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
    # A sort by the total column is kept where the table has a total, and falls on the
    # highest dose's column where it has none (gen-1b-vitals kit 3 drew the second).
    for total, wanted in (({"rule": "all_arms"}, "Total"),
                          ({"rule": "none"}, decisions.column_label(design, seen, highest))):
        changed[("tfl.columns.total", "tfl-ae-soc-pt")] = total
        changed[("tfl.ae.socpt.sort", "tfl-ae-soc-pt")] = {
            "rule": "soc_alpha_pt_descending_in_column", "column": "Total"}
        decisions.fit_slots(design, changed)
        assert changed[("tfl.ae.socpt.sort", "tfl-ae-soc-pt")]["column"] == wanted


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
