"""The probes of the demographics table: planted in the twin of a study of the scope m1,
found again in the SDTM, missed when broken (rule R5), and the pairs they claim told apart
by the table calculated by hand."""

from __future__ import annotations

import copy

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.gen import decisions, gate, plant_demog, present, probes, scopes, sdtm, study, verify
from specfirst.gen import design as designs

# Studies of the gate gen-1b and one kit of its set: between them both rules of the race
# pooling, of the baseline record and of the quantiles, all three body mass index rules,
# both tests, stated decimals and decimals relative to the data, two to four arms, the
# randomized, safety and efficacy sets, with and without ETHNIC in the table.
SEEDS = ("gen-1b-1", "gen-1b-2", "gen-1b-4", "gen-1b-5", "gen-1b/kit-8")
# A study given by hand the decisions under which derived_bmi_with_more_decimals needs the
# subjects that spread its column: the body mass index rounded to one decimal and shown
# with one decimal at most (seed, scenario, entry -> value).
HARD = ("gen-1b-3", 2, {"demo.bmi.rule": {"rule": "derived_rounded", "decimals": 1},
                        "tfl.decimals.rule": {"rule": "stated_decimals", "mean": 1, "sd": 2,
                                              "median": 1, "range": 1}})


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


def _make(root, catalog, seed, scenario, changes=None):
    from specfirst.compile import house as houses
    from specfirst.gen import kits

    plan = decisions.m1_scenario(scenario)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", plan, "m1")
    house = houses.load(houses.default_dir(root))
    vector = kits.draw_vector(catalog, house, design, seed, "train", plan["values"])
    for entry_id, value in (changes or {}).items():
        key = next(key for key in vector if key[0] == entry_id)
        vector[key] = value
    people, log = study.simulate(design, catalog, seed, "twin", vector=vector)
    return design, vector, log, sdtm.build(design, people)


@pytest.fixture(scope="module")
def studies(root, catalog):
    found = {}
    for seed in SEEDS:
        number = int(seed.rsplit("-", 1)[1])
        found[seed] = _make(root, catalog, seed, number - 1)
    seed, scenario, changes = HARD
    found["hard"] = _make(root, catalog, seed, scenario, changes)
    return found


# The table's own probes; its parts of probes planted once per table (decision 4 of
# ADR-048) are held in tests/unit/test_gen_parts.py.
OWN = [probe for probe in plant_demog.RECIPES if "@" not in probe]


def _records(log):
    return [record for record in log
            if record["data"] == "twin" and present.part_name(record) in OWN]


def _view(vector):
    return scopes.view(vector, plant_demog.FAMILY)


def test_the_seeds_are_those_of_the_gate():
    assert set(SEEDS[:-1]) <= set(gate.M1_SEEDS)


def test_the_twin_carries_every_probe_of_the_table_and_each_is_found(studies):
    for name, (design, _, log, tables) in studies.items():
        records = _records(log)
        assert sorted(record["probe"] for record in records) == sorted(OWN), name
        for record in records:
            assert present.find(record, tables, design) == [], (name, record["probe"])


def test_recipes_and_checks_agree_and_are_merged():
    own = {**plant_demog.RECIPES, **plant_demog.LATE}
    assert sorted(own) == sorted(plant_demog.FINDERS)
    assert set(plant_demog.LAST) <= set(plant_demog.RECIPES)
    recipes, finders = probes.all_recipes(), present.finders()
    for probe in own:
        assert recipes[probe] is own[probe]
        assert finders[probe] is plant_demog.FINDERS[probe]


def test_the_kit_decides_what_the_recipes_plant_for(studies):
    for name, (design, vector, log, _) in studies.items():
        view = _view(vector)
        limits = design["studyDesign"]["population"]["plannedAge"]
        ages = next(r for r in log if r["probe"] == "age_at_cut_points")["detail"]
        assert ages["groups"] == view["demo.age.groups"], name
        for cut in plant_demog.cut_points(view["demo.age.groups"]):
            assert cut - 1 in ages["ages"] or cut - 1 > limits["maxValue"], name
            assert cut in ages["ages"] or cut > limits["maxValue"], name
        races = next(r for r in log if r["probe"] == "race_value_the_map_regroups")["detail"]
        assert races["named"] and races["not_named"], name
        bmi = next(r for r in log if r["probe"] == "derived_bmi_with_more_decimals")["detail"]
        own = view["demo.bmi.rule"]
        assert bmi["decimals"] == (own["decimals"] if own["rule"] == "derived_rounded" else 1)


def test_the_hard_case_of_the_body_mass_index_adds_the_subjects_that_spread_it(studies):
    _, _, log, _ = studies["hard"]
    detail = next(r for r in log if r["probe"] == "derived_bmi_with_more_decimals")["detail"]
    assert detail["shown_decimals_of_largest"] == 1
    assert detail["decimals"] == 1
    assert detail["spread_subjects"] >= 1
    assert detail["gap"] >= 1.5


def test_the_weight_probe_is_the_heaviest_subject_under_both_records(studies):
    for name, (_, _, log, tables) in studies.items():
        record = next(r for r in log if r["probe"] == "weight_at_screening_and_day_1")
        heaviest = max(row["VSSTRESN"] for row in tables["VS"]
                       if row["VSTESTCD"] == "WEIGHT" and row["USUBJID"] not in
                       record["subjects"] and row["VSSTRESN"] is not None)
        assert record["detail"]["weight"]["screening"] > heaviest, name


# ---- the pairs the probes claim, told apart by hand ----------------------------------------

# The rows of the table each probe stands behind (sparse_categorical_row: the row it logs).
ROWS = {
    "age_at_cut_points": ("AGEGR1",),
    "race_value_the_map_regroups": ("RACEGR1",),
    "missing_characteristic_value": ("RACEGR1",),
    "weight_at_screening_and_day_1": ("WEIGHTBL",),
    "derived_bmi_with_more_decimals": ("BMIBL",),
    "collected_bmi_differs_from_derived": ("BMIBL",),
    "group_size_separating_quantiles": ("AGE",),
}


def _value_of(rule, gold, choices):
    if gold["rule"] == rule:
        return gold
    return next(choice for choice in choices if choice["rule"] == rule)


def test_every_pair_a_probe_claims_shows_different_cells_by_hand(studies, catalog):
    """Every pair the log claims, at the values P4 changes the decision between: the gold
    value and one value per other alternative (`verify.options`). The table shows every row
    and the quartiles here: the probes are planted whatever the kit's table shows."""
    checked = 0
    for name, (design, vector, log, tables) in studies.items():
        view = _view(vector)
        found = plant_demog.table(tables, view, design)
        parameters = next(line["parameters"] for line in log if line["data"] == "twin")
        entries = {entry.id: entry for entry in decisions.entries(
            catalog, design, scopes.units_of(catalog, scopes.M1))}
        forced = {**view, "tfl.demog.stats": {"rule": "with_quartiles"},
                  "tfl.demog.rows": {"rows": [*plant_demog.CONTINUOUS,
                                              *plant_demog.CATEGORICAL]}}
        for record in _records(log):
            rows = ROWS.get(record["probe"]) or (record["detail"].get("row"),)
            for entry_id, pairs in record["separates"].items():
                choices = verify.options(entries[entry_id], design, parameters, view)
                for one, two in pairs:
                    first = _value_of(one, view[entry_id], choices)
                    second = _value_of(two, view[entry_id], choices)
                    cells = plant_demog.differences(found, {**forced, entry_id: first},
                                                    entry_id, second)
                    assert [key for key in cells if key[0] in rows], \
                        (name, record["probe"], entry_id, one, two)
                    checked += 1
    assert checked >= 8 * len(studies)


def test_the_pvalues_sit_where_the_probe_puts_them(studies):
    for name, (design, _, log, tables) in studies.items():
        detail = next(r for r in log if r["probe"] == "pvalue_below_display_limit")["detail"]
        view = detail["decisions"]
        found = plant_demog.table(tables, view, design)
        three = {**view, "tfl.pvalue.format": {"rule": "three_decimals"}}
        four = {**view, "tfl.pvalue.format": {"rule": "four_decimals"}}
        age = plant_demog.pvalue(found, "AGE", view)
        assert plant_demog.pvalue_text(age, three) == "<0.001", name
        assert plant_demog.pvalue_text(age, four) == "<0.0001", name
        for test in plant_demog._used_tests(view):
            sex = plant_demog.pvalue(found, "SEX", view, test)
            assert plant_demog.pvalue_text(sex, three) == "<0.001", (name, test)
            assert plant_demog.pvalue_text(sex, four) in {f"0.000{n}" for n in range(1, 10)}, \
                (name, test, sex)


def test_the_hand_calculation_follows_the_rules_of_the_house():
    assert plant_demog.shown(2.25, 1, "half_away_from_zero") == "2.3"
    assert plant_demog.shown(2.25, 1, "half_even") == "2.2"
    assert plant_demog.shown(-0.04, 1, "half_even") == "0.0"
    assert plant_demog.age_group(64, {"rule": "lt65_ge65"}) == "<65"
    assert plant_demog.age_group(80, {"rule": "lt65_65to80_gt80"}) == "65-80"
    assert plant_demog.age_group(81, {"rule": "lt65_65to80_gt80"}) == ">80"
    assert plant_demog.cut_points({"rule": "stated_cuts", "cuts": [40, 65]}) == [40, 65]
    assert plant_demog.cut_points({"rule": "lt65_65to80_gt80"}) == [65, 81]
    pooling = {"rule": "fixed_groups", "other": "Other", "map": decisions.RACE_MAPS[0]}
    assert plant_demog.race_group("WHITE", pooling) == "White"
    assert plant_demog.race_group("ASIAN", pooling) == "Other"
    assert plant_demog.race_group(None, pooling) is None
    assert plant_demog.rounded_away(24.45, 1) == 24.5
    view = {"tfl.pvalue.format": {"rule": "three_decimals"},
            "tfl.rounding.rule": {"rule": "half_away_from_zero"}}
    assert plant_demog.pvalue_text(0.0004, view) == "<0.001"
    assert plant_demog.pvalue_text(0.0125, view) == "0.013"
    assert plant_demog.decimals_of({"tfl.decimals.rule": {"rule": "relative_to_data"}},
                                   "sd", 1) == 3


# ---- planted defects (rule R5) -------------------------------------------------------------


def _set(tables, domain, subjects, **changes):
    changed = copy.deepcopy(tables)
    for row in changed[domain]:
        if row["USUBJID"] in subjects:
            row.update(changes)
    return changed


def _vitals(tables, subject, test, value, visit=None):
    changed = copy.deepcopy(tables)
    for row in changed["VS"]:
        if row["USUBJID"] == subject and row["VSTESTCD"] == test and \
                (visit is None or row["VISIT"] == visit):
            row["VSSTRESN"] = value
            row["VSORRES"] = str(value)
    return changed


def _other_ages(tables, record, design):
    """Every planted subject a year off the age the log gives it."""
    changed = copy.deepcopy(tables)
    for row in changed["DM"]:
        wanted = record["by_subject"].get(row["USUBJID"], {}).get("age")
        if wanted is not None:
            row["AGE"] = wanted + 1 if wanted < 80 else wanted - 1
    return changed


def _same_weight(tables, record, design):
    return _vitals(tables, record["subjects"][0], "WEIGHT",
                   record["detail"]["weight"]["screening"])


def _collected_as_derived(tables, record, design):
    visit = designs.encounters(design)[0]["label"]
    return _vitals(tables, record["subjects"][0], "BMI", round(record["detail"]["derived"], 1),
                   visit)


def _round_body(tables, record, design):
    """The largest subject 100 kg and 200 cm at every record: a body mass index of 25."""
    largest = next(s for s, v in record["by_subject"].items() if v["role"] == "largest")
    return _vitals(_vitals(tables, largest, "WEIGHT", 100.0), largest, "HEIGHT", 200.0)


def _usual_value(tables, record, design):
    variable = "ETHNIC" if record["detail"]["row"] == "ETHNIC" else "RACE"
    other = plant_demog._SPARSE_OTHER[variable]
    assert other != record["detail"]["value"]
    return _set(tables, "DM", record["subjects"], **{variable: other})


def _restore(tables, record, design):
    """The changed subjects as they were, the added ones of another age and sex."""
    changed = copy.deepcopy(tables)
    for row in changed["DM"]:
        wanted = record["by_subject"].get(row["USUBJID"])
        if wanted:
            row["AGE"] = wanted.get("age_was", 50)
            row["SEX"] = wanted.get("sex_was", "M" if wanted.get("sex") == "F" else "F")
    return changed


# A defect per probe in the written rows of its subjects that its check reports.
BREAK = {
    "age_at_cut_points": _other_ages,
    "race_value_the_map_regroups": lambda t, r, d: _set(t, "DM", r["subjects"], RACE="WHITE"),
    "missing_characteristic_value": lambda t, r, d: _set(t, "DM", r["subjects"], RACE="WHITE"),
    "weight_at_screening_and_day_1": _same_weight,
    "derived_bmi_with_more_decimals": _round_body,
    "collected_bmi_differs_from_derived": _collected_as_derived,
    "sparse_categorical_row": _usual_value,
    "pvalue_below_display_limit": _restore,
    "group_size_separating_quantiles": _other_ages,
}


def _everyone_else(tables, record, **changes):
    others = {row["USUBJID"] for row in tables["DM"]} - set(record["subjects"])
    return _set(tables, "DM", others, **changes)


# Defects of the columns, the planted subjects left as they are: what the checks of the
# whole table report.
BREAK_TABLE = {
    "missing_characteristic_value": lambda t, r: _everyone_else(t, r, RACE=None),
    "sparse_categorical_row": lambda t, r: _everyone_else(
        t, r, **{"ETHNIC" if r["detail"]["row"] == "ETHNIC" else "RACE": r["detail"]["value"]}),
    "pvalue_below_display_limit": lambda t, r: _everyone_else(
        t, r, AGE=r["detail"]["age"]["towards"], SEX=r["detail"]["sex"]["to"]),
    "group_size_separating_quantiles": lambda t, r: _everyone_else(t, r, AGE=50),
}


def test_there_is_a_planted_defect_for_every_probe():
    assert sorted(BREAK) == sorted(OWN)


@pytest.mark.parametrize("probe", sorted(BREAK))
def test_a_probe_that_is_broken_in_the_data_is_missed(studies, probe):
    for name, (design, _, log, tables) in studies.items():
        record = next(r for r in _records(log) if r["probe"] == probe)
        problems = present.find(record, BREAK[probe](tables, record, design), design)
        assert problems, (name, probe)
        assert not any("cannot be read" in problem for problem in problems), problems


@pytest.mark.parametrize("probe", sorted(BREAK_TABLE))
def test_a_table_that_loses_the_property_is_missed(studies, probe):
    for name, (design, _, log, tables) in studies.items():
        record = next(r for r in _records(log) if r["probe"] == probe)
        problems = present.find(record, BREAK_TABLE[probe](tables, record), design)
        assert problems, (name, probe)
        assert not any(problem.startswith(tuple(record["subjects"])) or
                       "cannot be read" in problem for problem in problems), problems


def test_a_study_of_the_slice_plants_none_of_them(catalog):
    from specfirst.gen import pgfix

    design = pgfix.sample("plant-demog-slice", study.catalog_label(catalog))
    assert not set(probes.needed(catalog, design)) & set(plant_demog.RECIPES)


# ---- the column of an arm whose subjects stand in two (base's follow-up of gen-f8, item 2) --
# The seed of base's finding F8: its demographics table is on the safety set by actual
# treatment from the first exposure record, and in its visible dataset the subject of
# first_exposure_other_treatment, planned for and dosed with the arm of the highest dose,
# stands in the placebo column. `plant_demog.table` gives a split arm the column
# `decisions.column_label` names, where the arm stands in it, and refuses otherwise.

F8 = ("verify-f8-seed", 1)


@pytest.fixture(scope="module")
def f8_visible(root, catalog):
    from specfirst.compile import house as houses
    from specfirst.gen import kits

    house = houses.load(houses.default_dir(root))
    seed, number = F8
    scenario = decisions.m1_scenario(kits.scenario_of(seed, number))
    design, _, vector, _ = kits.m1_design(catalog, house, seed, study.catalog_label(catalog),
                                          kits.split_of(number), scenario)
    people, _ = study.simulate(design, catalog, seed, "visible", vector=vector)
    return design, _view(vector), sdtm.build(design, people), people


def _own_columns(tables, view, arm):
    """The columns the arm's own subjects (DM.ARMCD = DM.ACTARMCD = the arm) stand in, with
    how many, and the first of them in the order of the table's members."""
    from collections import Counter

    from specfirst.gen import reference

    members, _, _ = reference.columns(tables, view, [])
    dm = {row["USUBJID"]: row for row in tables["DM"]}
    own = [(person, group) for person, group in members
           if dm[person.usubjid]["ARMCD"] == arm and dm[person.usubjid]["ACTARMCD"] == arm]
    return Counter(group for _, group in own), own[0]


def test_f8_the_demographics_table_is_by_first_exposure(f8_visible):
    _, view, _, _ = f8_visible
    assert (view["tfl.population"]["rule"], view["pop.safety.grouping"]["rule"],
            view["trt.actual.source"]["rule"]) == ("safety", "actual", "first_ex_treatment")


def test_a_split_arm_takes_the_column_the_table_names_it_by(f8_visible):
    """The arm's first subject in the order of the table moved to the placebo column by its
    first exposure record: the arm's column is still the one `column_label` names, not the
    column of its first subject."""
    design, view, tables, people = f8_visible
    high = designs.dose_order(design)[-1]
    moved = next(p for p in people if "first_exposure_other_treatment" in p.probes)
    _, (first, _) = _own_columns(tables, view, high)
    assert first.usubjid != moved.usubjid
    placebo = min((r for r in tables["EX"] if r["USUBJID"] == moved.usubjid),
                  key=lambda r: (r["EXSTDTC"] or "", r["EXSEQ"]))["EXTRT"]
    changed = copy.deepcopy(tables)
    record = min((r for r in changed["EX"] if r["USUBJID"] == first.usubjid),
                 key=lambda r: (r["EXSTDTC"] or "", r["EXSEQ"]))
    record["EXTRT"] = placebo
    columns, (now_first, now_group) = _own_columns(changed, view, high)
    named = decisions.column_label(design, view, high)
    assert now_first.usubjid == first.usubjid and now_group != named
    assert len(columns) == 2 and named in columns
    assert plant_demog.table(changed, view, design).arms[high] == named


def test_a_split_arm_not_in_the_named_column_is_refused(f8_visible, monkeypatch):
    from specfirst.gen import errors

    design, view, tables, _ = f8_visible
    high = designs.dose_order(design)[-1]
    columns, _ = _own_columns(tables, view, high)
    assert len(columns) == 2
    monkeypatch.setattr(decisions, "column_label", lambda *_: "NO SUCH COLUMN")
    with pytest.raises(errors.PlantLimit) as caught:
        plant_demog.table(tables, view, design)
    text = str(caught.value)
    assert high in text and "NO SUCH COLUMN" in text
    assert all(f"{label} ({count})" in text for label, count in columns.items()), text
