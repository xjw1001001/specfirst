"""The draft design of an imported study (ADR-052, decision 4)."""

from __future__ import annotations

import import_files as made
import pytest
from test_xpt import write_xpt

from specfirst.compile import catalog as catalogs
from specfirst.gen import design as designs
from specfirst.gen import pgfix, sdtm, study
from specfirst.importing import draft, tables


@pytest.fixture(scope="module")
def features(root):
    return sorted(catalogs.load(catalogs.default_dir(root)).design_features)


@pytest.fixture
def drafted(tmp_path, features):
    def make(change=lambda study: None, without=()):
        given = made.small_study()
        change(given)
        found = {}
        for domain, columns in given.items():
            if domain not in without:
                write_xpt(tmp_path / f"{domain}.xpt", domain.upper(), columns)
                found[domain] = tables.read(tmp_path / f"{domain}.xpt").data
        return draft.of(found, features)
    return make


def item(found: dict, name: str) -> dict:
    return next(i for i in found["items"] if i["id"] == name)


def arms(found: dict) -> list[tuple]:
    return [(a["code"], a["name"], a["dose"], a["unit"])
            for a in item(found, "design.arms")["value"] or []]


def open_kinds(found: dict, name: str = "design.arms") -> list[str]:
    return [o["kind"] for o in item(found, name)["open"]]


def set_values(study: dict, domain: str, name: str, values: list) -> None:
    made.column(study, domain, name)[:] = values


def test_the_arms_of_a_plain_study(drafted):
    found = drafted()
    assert arms(found) == [(code, name, dose, "mg") for code, name, dose in made.ARMS]
    assert open_kinds(found) == ["order"]   # the SDTM never states the protocol's order
    assert item(found, "design.model")["value"] == "parallel"
    assert all(i["state"] == "proposed" and i["source"] and i["basis"] for i in found["items"])


def test_what_the_data_cannot_state_is_open_and_never_guessed(drafted):
    found = drafted()
    for name in ("design.has_efficacy_set", "design.has_bds_parameters",
                 "design.ascending_dose_cohorts"):
        assert item(found, name)["value"] is None and item(found, name)["open"], name
    exposure = item(found, "design.has_exposure")
    assert exposure["value"] is True and exposure["basis"] == "records"
    assert "found in the records only" in exposure["note"]
    # The records may suggest that something was done, never that it was not planned.
    assert item(found, "design.unscheduled_visits")["value"] is None


def test_an_arm_in_dm_but_not_in_ta(drafted):
    found = drafted(lambda s: set_values(s, "dm", "ARMCD", [
        "PBO", "PBO", "LOW", "LOW", "HIGH", "EXTRA", "SCRNFAIL"]))
    assert [a[0] for a in arms(found)] == ["PBO", "LOW", "HIGH"]
    assert "arm_not_in_ta" in open_kinds(found)
    assert any("EXTRA" in o["text"] for o in item(found, "design.arms")["open"])


def test_an_arm_of_ta_that_nobody_entered(drafted):
    found = drafted(lambda s: set_values(s, "dm", "ARMCD", [
        "PBO", "PBO", "LOW", "LOW", "LOW", "LOW", "SCRNFAIL"]))
    assert {"arm_without_subjects", "no_dose"} <= set(open_kinds(found))
    assert ("HIGH", made.ARMS[2][1], None, None) in arms(found)


def test_dose_units_that_differ_within_an_arm_are_not_converted(drafted):
    found = drafted(lambda s: set_values(s, "ex", "EXDOSU", ["mg", "mg", "mg", "ug", "mg", "mg"]))
    assert "several_units" in open_kinds(found)
    assert ("LOW", made.ARMS[1][1], None, None) in arms(found)


def test_dose_units_that_differ_between_the_arms(drafted):
    found = drafted(lambda s: set_values(s, "ex", "EXDOSU", ["mg", "mg", "ug", "ug", "mg", "mg"]))
    assert "units_between_arms" in open_kinds(found)
    assert ("LOW", made.ARMS[1][1], 5.0, "ug") in arms(found)


def test_a_dose_is_the_most_common_highest_dose_and_a_tie_is_open(drafted):
    found = drafted(lambda s: set_values(s, "ex", "EXDOSE", [0.0, 0.0, 5.0, 10.0, 10.0, 10.0]))
    assert "dose_tie" in open_kinds(found)
    assert ("LOW", made.ARMS[1][1], None, "mg") in arms(found)


def test_a_subject_treated_as_another_arm_does_not_set_the_dose(drafted):
    def change(s):
        set_values(s, "dm", "ACTARMCD", ["PBO", "PBO", "LOW", "HIGH", "HIGH", "HIGH", "SCRNFAIL"])
        set_values(s, "ex", "EXDOSE", [0.0, 0.0, 5.0, 10.0, 10.0, 10.0])
    assert ("LOW", made.ARMS[1][1], 5.0, "mg") in arms(drafted(change))


def test_ts_that_disagrees_and_ts_without_a_model(drafted):
    found = drafted(lambda s: set_values(s, "ts", "TSVAL", ["N", "5", "20", "g", "FACTORIAL"]))
    assert {"ts_dose", "ts_unit"} <= set(open_kinds(found))
    assert item(found, "design.randomized")["value"] is False
    assert item(found, "design.model")["value"] is None
    assert item(found, "design.crossover")["value"] is None


@pytest.mark.parametrize(("without", "name", "kind"), [
    ("ta", "design.arms", "no_ta"), ("ex", "design.arms", "no_dose"),
    ("ts", "design.model", "no_ts"), ("ts", "design.randomized", "no_ts"),
    ("ae", "design.collects_adverse_events", "no_ae")])
def test_a_missing_dataset_leaves_its_items_open(drafted, without, name, kind):
    assert kind in open_kinds(drafted(without=(without,)), name)


def test_the_findings_of_the_design_check_are_in_the_draft_and_name_subjects(drafted):
    assert drafted()["findings"] == []

    def change(s):   # one subject of LOW was treated as HIGH
        set_values(s, "dm", "ACTARMCD", ["PBO", "PBO", "LOW", "HIGH", "HIGH", "HIGH", "SCRNFAIL"])
        set_values(s, "ex", "EXDOSE", [0.0, 0.0, 5.0, 10.0, 10.0, 10.0])
    [finding] = drafted(change)["findings"]
    assert finding["kind"] == "dose" and finding["subjects"] == [
        f"{made.SECRET}-LOW-1", f"{made.SECRET}-LOW-2"]


def test_the_kinds_of_the_open_points_hold_no_value(drafted):
    found = drafted(lambda s: set_values(s, "dm", "ARMCD", [
        "PBO", "PBO", "LOW", "LOW", "HIGH", made.SECRET, "SCRNFAIL"]))
    assert made.SECRET in str(item(found, "design.arms"))
    assert ("design.arms", ("arm_not_in_ta", "order")) in draft.kinds(found)
    assert made.SECRET not in str(draft.kinds(found))


def test_one_code_with_two_names(drafted):
    found = drafted(lambda s: set_values(s, "ta", "ARMCD", ["PBO", "LOW", "LOW"]))
    assert "two_names" in open_kinds(found)
    assert [a[1] for a in arms(found) if a[0] == "LOW"] == [None]


# ---- the generator's own design ------------------------------------------------------------

# What the table of ADR-052 can give for a generated study, and what it leaves open: both
# lists are named, so that an item cannot move from one to the other without a word.
GIVEN = {"design.model", "design.arms", "design.always", "design.randomized",
         "design.multiple_arms", "design.has_exposure", "design.collects_adverse_events",
         "design.collects_vital_signs", "design.fixed_visits", "design.crossover"}
OPEN = {"design.has_efficacy_set", "design.has_bds_parameters",
        "design.ascending_dose_cohorts"}
EITHER = {"design.unscheduled_visits"}  # true when a record shows one, else open


@pytest.mark.parametrize("seed", ("import-1/train/a", "import-1/train/b", "import-1/train/c"))
def test_the_draft_of_a_generated_study_is_its_design(root, features, tmp_path, seed):
    catalog = catalogs.load(catalogs.default_dir(root))
    label = study.catalog_label(catalog)
    design = pgfix.sample(seed, label)
    people, _ = study.simulate(design, catalog, seed, "visible")
    study.write_dataset(tmp_path, design, sdtm.build(design, people), label,
                        study.data_stamp(people))
    found = draft.of({path.stem: tables.read(path).data
                      for path in sorted(tmp_path.glob("*.json"))}, features)
    given = {i["id"]: i["value"] for i in found["items"] if i["value"] is not None}
    assert set(given) - EITHER == GIVEN
    assert {i["id"] for i in found["items"]} - set(given) - EITHER == OPEN
    stated = {"design.crossover": False, **designs.features(design)}
    assert {k: v for k, v in given.items() if k not in ("design.model", "design.arms")} == {
        k: stated[k] for k in given if k not in ("design.model", "design.arms")}
    assert given["design.model"] == str(design["studyDesign"]["model"]).lower().replace(" ", "_")
    by_dose = sorted(((a["name"], a["description"], float(a["dose"]),
                       designs.intervention(design, a["studyInterventionId"])["unit"])
                      for a in designs.arms(design)), key=lambda a: (a[2], a[0]))
    assert arms(found) == by_dose
