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


def add_exposure(study, treatment, dose):
    """One more record of EX for every subject: a later period."""
    for name, _, _, values in study["ex"]:
        values += {"EXTRT": [treatment] * 6, "EXDOSE": [dose] * 6,
                   "EXSEQ": [2.0] * 6}.get(name, values[:6])


def test_a_second_treatment_leaves_the_dose_open(drafted):
    """The highest dose of all would be that of the other treatment (review, F4)."""
    def change(s):
        s["ex"] = [(n, k, f, v[2:4] + v) for n, k, f, v in s["ex"]]
        set_values(s, "ex", "EXTRT", ["OTHER"] * 2 + made.column(s, "ex", "EXTRT")[2:])
        set_values(s, "ex", "EXDOSE", [500.0] * 2 + made.column(s, "ex", "EXDOSE")[2:])
    found = drafted(change, without=("ts",))
    assert "several_treatments" in open_kinds(found)
    assert [a[:1] + a[2:3] for a in arms(found)] == [("PBO", 0.0), ("HIGH", 10.0), ("LOW", None)]


def test_an_extension_on_one_dose_leaves_the_arms_it_levels_open(drafted):
    """Every subject goes on with 10 mg: placebo is no arm of 10 mg."""
    found = drafted(lambda s: add_exposure(s, f"DRUG {made.SECRET}", 10.0), without=("ts",))
    doses = {a[0]: a[2] for a in arms(found)}
    assert doses == {"HIGH": 10.0, "LOW": None, "PBO": None}
    assert {"dose_levels", "same_dose"} <= set(open_kinds(found))


def test_several_levels_of_one_treatment_are_open_with_the_highest(drafted):
    def change(s):
        set_values(s, "ex", "EXTRT", ["PLACEBO"] * 2 + ["DRUG"] * 4)
        s["ex"] = [(n, k, f, v + v[4:]) for n, k, f, v in s["ex"]]
        set_values(s, "ex", "EXDOSE", [0.0, 0.0, 5.0, 5.0, 10.0, 10.0, 7.0, 7.0])
    found = drafted(change)
    assert ("HIGH", made.ARMS[2][1], 10.0, "mg") in arms(found)
    assert open_kinds(found) == ["dose_levels", "order"]


def third_subject(s, like):
    """One more subject in DM and EX, treated as the one of the row `like`."""
    s["dm"] = [(n, k, f, v + v[like:like + 1]) for n, k, f, v in s["dm"]]
    s["ex"] = [(n, k, f, v + v[like:like + 1]) for n, k, f, v in s["ex"]]
    for domain in ("dm", "ex"):
        made.column(s, domain, "USUBJID")[-1] = "THIRD"


@pytest.mark.parametrize("first", (None, 0.0))
def test_placebo_before_an_active_dose_is_open(drafted, first):
    """The placebo arm goes on with 7.5 mg: its dose before was left blank, or is 0 for half of
    its subjects (review pass 3, F33). No dose stands without an open point, and none is
    taken from the arm that has 7.5 mg too."""
    def change(s, high=10.0):
        s["ex"] = [(n, k, f, v + v[:2]) for n, k, f, v in s["ex"]]
        set_values(s, "ex", "EXDOSE", [first, 7.5 if first == 0 else first, 5.0, 5.0, high, high,
                                       7.5, 7.5])
        set_values(s, "ex", "EXTRT", ["DRUG"] * 8)
    found = drafted(change, without=("ts",))
    kinds = open_kinds(found)
    assert "dose_levels" in kinds and ("dose_in_part" in kinds) == (first is None)
    assert "placebo_dose" in kinds
    found = drafted(lambda s: change(s, 7.5), without=("ts",))
    assert {a[0]: a[2] for a in arms(found)} == {"PBO": None, "LOW": 5.0, "HIGH": 7.5}


def renamed(s, name, *domains):
    """The placebo arm under another name."""
    for domain in domains or ("ta", "dm"):
        values = made.column(s, domain, "ARM")
        values[:] = [name if value == made.ARMS[0][1] else value for value in values]


def placebo_extension_only(s):
    """EX has the placebo arm only from the extension on."""
    set_values(s, "ex", "EXDOSE", [7.5, 7.5, 5.0, 5.0, 10.0, 10.0])
    set_values(s, "ex", "EXTRT", ["DRUG"] * 6)


def placebo_with_one_zero(s):
    """A dose of 0 is recorded for one of its three subjects."""
    third_subject(s, 0)
    s["ex"] = [(n, k, f, v + v[:1]) for n, k, f, v in s["ex"]]
    set_values(s, "ex", "EXDOSE", [0.0, 7.5, 5.0, 5.0, 10.0, 10.0, 7.5, 7.5])
    set_values(s, "ex", "EXTRT", ["PLACEBO"] + ["DRUG"] * 7)


def placebo_of_another_name(s):
    """The treatment alone says it: the placebo is recorded with the dose it stands for."""
    placebo_extension_only(s)
    renamed(s, "Control")
    set_values(s, "ex", "EXTRT", ["Placebo tablet"] * 2 + ["DRUG"] * 4)


def placebo_by_the_name_in_dm(s):
    placebo_extension_only(s)
    renamed(s, "Control", "ta")
    renamed(s, "PLACEBO arm", "dm")


def placebo_by_the_name_in_ta(s):
    placebo_extension_only(s)
    renamed(s, "Control", "dm")


def placebo_in_a_study_without_ta(s):
    placebo_extension_only(s)
    s["ta"] = [(n, k, f, []) for n, k, f, _ in s["ta"]]


def placebo_before_a_treatment(s):
    placebo_extension_only(s)
    renamed(s, "placebo - Drug X")


def placebo_after_a_treatment(s):
    placebo_extension_only(s)
    renamed(s, "Drug X - Placebo")


def placebo_in_the_first_of_two_names(s, two=("Any placebo", "Control")):
    """TA has two names of the arm, and DM one that does not say it."""
    placebo_extension_only(s)
    renamed(s, "Control", "dm")
    s["ta"] = [(n, k, f, v[:1] + v) for n, k, f, v in s["ta"]]
    names = made.column(s, "ta", "ARM")
    assert names[0] == names[1] == made.ARMS[0][1] != names[2]
    names[:2] = two


def placebo_in_the_last_of_two_names(s):
    placebo_in_the_first_of_two_names(s, ("Control", "Some placebo"))


@pytest.mark.parametrize("plant", (
    placebo_extension_only, placebo_with_one_zero, placebo_of_another_name,
    placebo_by_the_name_in_dm, placebo_by_the_name_in_ta, placebo_in_a_study_without_ta,
    placebo_before_a_treatment, placebo_after_a_treatment, placebo_in_the_first_of_two_names,
    placebo_in_the_last_of_two_names), ids=lambda f: f.__name__)
def test_a_placebo_arm_with_a_dose_is_open(drafted, plant):
    """The dose of an extension is no dose of placebo, and nothing else in the records tells
    the two apart (review pass 4, F41; the base session, 2026-12-22)."""
    found = drafted(plant, without=("ts",))
    assert {a[0]: a[2] for a in arms(found)} == {"PBO": 7.5, "LOW": 5.0, "HIGH": 10.0}
    [point] = [o for o in item(found, "design.arms")["open"] if o["kind"] == "placebo_dose"]
    assert "PBO" in point["text"] and "7.5" in point["text"] and "protocol" in point["text"]


def test_a_placebo_arm_without_a_dose_is_quiet(drafted):
    """Also where some of its subjects went on with a dose, and the arm stays at 0; and an arm
    whose name and treatment do not say placebo, which is the limit of the rule."""
    assert open_kinds(drafted()) == ["order"]

    def some_go_on(s):
        third_subject(s, 0)
        s["ex"] = [(n, k, f, v + v[:1]) for n, k, f, v in s["ex"]]
        set_values(s, "ex", "EXDOSE", [0.0, 0.0, 5.0, 5.0, 10.0, 10.0, 0.0, 7.5])
        set_values(s, "ex", "EXTRT", ["PLACEBO"] * 2 + ["DRUG"] * 4 + ["PLACEBO", "DRUG"])
    found = drafted(some_go_on, without=("ts",))
    assert arms(found)[0][2] == 0.0 and "placebo_dose" not in open_kinds(found)

    def tie(s):
        placebo_extension_only(s)
        made.column(s, "ex", "EXDOSE")[0] = 2.5
    found = drafted(tie, without=("ts",))
    assert {a[0]: a[2] for a in arms(found)}["PBO"] is None
    assert "placebo_dose" not in open_kinds(found)

    def unsaid(s):
        placebo_extension_only(s)
        renamed(s, "Control")
    assert open_kinds(drafted(unsaid, without=("ts",))) == ["order"]


def test_one_record_without_a_dose_is_open_beside_the_dose(drafted):
    def change(s):
        third_subject(s, 4)
        made.column(s, "ex", "EXDOSE")[-1] = None
    found = drafted(change)
    assert ("HIGH", made.ARMS[2][1], 10.0, "mg") in arms(found)
    assert open_kinds(found) == ["dose_in_part", "order"]


def test_a_missed_day_is_no_level_and_a_treatment_has_one_case(drafted):
    """One record of 0 mg, and one in another case, leave the dose as it was (review pass 2,
    F25): once and twice a day 10 mg are two arms of one dose."""
    def change(s):
        third_subject(s, 2)
        s["ex"] = [(n, k, f, v + v[2:3]) for n, k, f, v in s["ex"]]
        set_values(s, "ex", "EXDOSE", [0.0, 0.0] + [10.0] * 5 + [0.0])
        set_values(s, "ex", "EXTRT", ["PLACEBO"] * 2 + ["Drug", "DRUG", "Drug ", "Drug", "Drug",
                                                        "Drug"])
    found = drafted(change, without=("ts",))
    assert [a[2] for a in arms(found)] == [0.0, 10.0, 10.0]
    assert open_kinds(found) == ["same_dose", "order"]


def test_two_arms_of_one_dose_are_open(drafted):
    found = drafted(lambda s: set_values(s, "ex", "EXDOSE", [0.0, 0.0] + [10.0] * 4),
                    without=("ts",))
    assert [a[2] for a in arms(found)] == [0.0, 10.0, 10.0]
    assert open_kinds(found) == ["same_dose", "order"]


def test_what_no_design_can_hold_is_open(drafted):
    found = drafted(lambda s: set_values(s, "ta", "ARM", ["One name"] * 3))
    assert "same_name" in open_kinds(found) and [a[1] for a in arms(found)] == [None] * 3
    found = drafted(lambda s: set_values(s, "ex", "EXDOSE", [0.0, 0.0, -10.0, -10.0, 10.0, 10.0]))
    assert "negative_dose" in open_kinds(found) and {a[0]: a[2] for a in arms(found)}["LOW"] is None
    found = drafted(lambda s: set_values(s, "ex", "EXDOSU", ["mg", "", "mg", "mg", "mg", "mg"]))
    assert "unit_in_part" in open_kinds(found)


def test_an_item_of_the_trial_design_needs_the_trial_design(drafted):
    def without_codes(s):
        s["ta"] = [c for c in s["ta"] if c[0] != "ARMCD"]
    many = item(drafted(without_codes), "design.multiple_arms")
    assert many["value"] is None and many["open"]

    def visits(*columns):
        def change(s):
            s["tv"] = [("DOMAIN", "char", "", ["TV", "TV"]), *columns]
        return item(drafted(change), "design.fixed_visits")
    assert visits(("VISIT", "char", "", ["A", "B"]))["value"] is None
    assert visits(("VISITNUM", "num", "", [None, None]))["value"] is None
    assert visits(("VISITNUM", "num", "", [1.0, 2.0]))["value"] is True


def test_ts_that_plans_another_number_of_arms(drafted):
    def change(s):
        set_values(s, "ts", "TSPARMCD", ["RANDOM", "NARMS", "DOSE", "DOSU", "INTMODEL"])
        set_values(s, "ts", "TSVAL", ["Y", "4", "10", "mg", "PARALLEL"])
    assert "ts_arms" in open_kinds(drafted(change))


@pytest.mark.parametrize(("domain", "name", "kind"), [
    ("dm", "ARMCD", "num"), ("ta", "ARMCD", "num"), ("ex", "EXDOSE", "char"),
    ("sv", "VISITNUM", "char")])
def test_a_variable_of_another_type_is_named(tmp_path, domain, name, kind):
    """SDTMIG v3.4 gives each variable a type; ARMCD 0 is a code, and no missing one."""
    column = (name, kind, "", [0.0] if kind == "num" else ["0"])
    write_xpt(tmp_path / f"{domain}.xpt", domain.upper(), [column])
    found = draft.wrong_types({domain: tables.read(tmp_path / f"{domain}.xpt").data})
    assert [(where, name in said) for where, said in found] == [(domain, True)]
    assert draft.wrong_types({}) == []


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
