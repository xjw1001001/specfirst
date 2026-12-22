"""The parts of decision 4 of ADR-048: the probes planted once per table serve the
demographics and vital signs tables too, each for its own analysis set, grouping, rounding
rule and decimals. Planted in the twin of studies of the gate gen-1b, found again in the
SDTM, missed when broken (rule R5); the check of the probes counts a pair of a decision
that several tables read per table; the log of a study of the scope m1 names the rows of
REACHES_M1."""

from __future__ import annotations

import copy
import datetime
from fractions import Fraction

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import (
    decisions,
    gate,
    kits,
    plant_demog,
    plant_vitals,
    present,
    probes,
    reaches,
    reference_vitals,
    scopes,
    sdtm,
    study,
)

Date = datetime.date

# Studies of the gate gen-1b: two to four arms, the randomized and efficacy sets, both
# layouts of the vital signs table, one study that does not plan it (gen-1b-7).
SEEDS = ("gen-1b-2", "gen-1b-4", "gen-1b-6", "gen-1b-7")
PARTS = ("data_decimals_differ_from_stated@tfl-demographics",
         "category_with_zero_count@tfl-demographics",
         "statistic_at_rounding_half@tfl-demographics",
         "statistic_at_rounding_half@tfl-vitals-by-visit")


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def studies(root, catalog):
    label = study.catalog_label(catalog)
    found = {}
    for seed in SEEDS:
        design = gate.design_of(seed, label)
        vector = gate.decided(root, catalog, design, seed)["vector"]
        people, log = study.simulate(design, catalog, seed, "twin", vector=vector)
        found[seed] = (design, vector, log, sdtm.build(design, people))
    return found


def _line(log, name):
    return next(r for r in log if r["data"] == "twin" and present.part_name(r) == name)


def _units(catalog):
    return scopes.units_of(catalog, scopes.M1)


# ---- what is planted --------------------------------------------------------------------


def test_the_parts_are_merged_and_the_late_ones_are_planted_last():
    recipes, finders = probes.all_recipes(), present.finders()
    assert set(PARTS) <= set(recipes) and set(PARTS) <= set(finders)
    order = list(recipes)
    late = [*plant_demog.LATE, *plant_vitals.LATE]
    assert order[-len(late):] == late
    assert sorted(plant_demog.FINDERS) == sorted({**plant_demog.RECIPES, **plant_demog.LATE})
    assert sorted(plant_vitals.FINDERS) == sorted({**plant_vitals.RECIPES, **plant_vitals.LATE})
    assert {name.split("@")[0] for name in PARTS} <= set(probes.PER_TABLE)


def test_every_part_is_planted_in_the_twin_and_found(studies):
    for seed, (design, _, log, tables) in studies.items():
        for name in PARTS:
            record = _line(log, name)
            assert present.find(record, tables, design) == [], (seed, name)
            assert record["detail"]["family"] == name.split("@")[1]


def test_the_mean_age_of_a_column_lies_at_a_half_and_prints_apart(studies):
    for seed, (design, _, log, tables) in studies.items():
        detail = _line(log, "statistic_at_rounding_half@tfl-demographics")["detail"]
        view = detail["decisions"]
        found = plant_demog.table(tables, view, design)
        ages = [r["AGE"] for r in found.column(detail["column"]) if r["AGE"] is not None]
        assert len(ages) == detail["n"] and len(ages) % 2 ** (detail["decimals"] + 1) == 0
        assert probes.at_half(Fraction(sum(ages), len(ages)), detail["decimals"]), seed
        texts = {rule: plant_demog.texts(found, {**view, "tfl.rounding.rule": {"rule": rule}})
                 for rule in ("half_even", "half_away_from_zero")}
        key = ("AGE", "Mean (SD)", detail["column"])
        assert texts["half_even"][key] != texts["half_away_from_zero"][key], seed


def test_the_ages_move_inside_their_group_by_two_years_at_most(studies):
    for seed, (design, _, log, _) in studies.items():
        record = _line(log, "statistic_at_rounding_half@tfl-demographics")
        groups = record["detail"]["decisions"]["demo.age.groups"]
        limits = design["studyDesign"]["population"]["plannedAge"]
        for own in record["by_subject"].values():
            assert 0 < abs(own["age"] - own["drawn"]) <= plant_demog._AGE_STEP, seed
            assert plant_demog.age_group(own["age"], groups) == \
                plant_demog.age_group(own["drawn"], groups)
            assert limits["minValue"] <= own["age"] <= limits["maxValue"]


def test_the_mean_of_a_vital_sign_lies_at_a_half_and_prints_apart(studies):
    for seed, (design, vector, log, tables) in studies.items():
        record = _line(log, "statistic_at_rounding_half@tfl-vitals-by-visit")
        detail, version = record["detail"], probes.catalog_number(design)
        assert detail["test"] not in plant_vitals.DEMOGRAPHIC_TESTS
        values = [v for _, v, _ in plant_vitals.cells(
            tables, detail["decisions"], version=version)[
                (detail["test"], detail["visit"], detail["column"])]]
        assert len(values) == detail["n"]
        assert probes.at_half(sum(values) / len(values), detail["decimals"]), seed
        assert detail["shown"] == scopes.included(vector, plant_vitals.FAMILY), seed
        texts = plant_vitals.mean_texts(tables, detail["decisions"], detail["test"],
                                        detail["visit"], detail["column"], version=version)
        assert texts is not None and texts[0] != texts[1], (seed, texts)
        for own in record["by_subject"].values():
            assert 0 < abs(own["value"] - own["drawn"]) <= plant_vitals.VALUE_STEP


def _wider_row(tables, detail, design):
    """A value of another column of the part's row gets one decimal more than the data of
    the row (2**-(d+1) more, d its decimals), so that under relative_to_data the row's mean
    takes a decimal more and the part's cell, a half at its own decimals, prints alike
    under both rules (finding J14 of the second review); None when no such value is
    there."""
    view = detail["decisions"]
    found = plant_vitals.cells(tables, view, version=probes.catalog_number(design))
    data = reference_vitals._data([[number for (test, visit, _), items in found.items()
                                    if (test, visit) == (detail["test"], detail["visit"])
                                    for _, value, change in items
                                    for number in (value, change) if number is not None]])
    for (test, visit, column), items in sorted(found.items()):
        if (test, visit) != (detail["test"], detail["visit"]) or \
                column in (detail["column"], "Total") or not items:
            continue
        changed = copy.deepcopy(tables)
        for usubjid, value, _ in items:
            row = next((r for r in changed["VS"] if r["USUBJID"] == usubjid
                        and r["VSTESTCD"] == test and r["VISIT"] == visit
                        and r["VSSTRESN"] == float(value)), None)
            if row is not None:
                row["VSSTRESN"] += float(Fraction(1, 2 ** (data + 1)))
                return changed
    return None


def test_a_cell_that_prints_alike_is_missed(studies):
    planted = 0
    for seed, (design, _, log, tables) in studies.items():
        record = _line(log, "statistic_at_rounding_half@tfl-vitals-by-visit")
        detail = record["detail"]
        if detail["decisions"]["tfl.decimals.rule"]["rule"] != "relative_to_data" or \
                detail["column"] == "Total":
            continue
        changed = _wider_row(tables, detail, design)
        if changed is None:
            continue
        planted += 1
        problems = present.find(record, changed, design)
        assert any("under both rules" in problem for problem in problems), (seed, problems)
    assert planted


def test_the_zero_count_is_in_one_treatment_column_only(studies):
    for seed, (design, _, log, tables) in studies.items():
        detail = _line(log, "category_with_zero_count@tfl-demographics")["detail"]
        view = detail["decisions"]
        found = plant_demog.table(tables, view, design)
        counts = {label: sum(1 for r in records
                             if plant_demog.value(r, detail["row"], view) == "UNKNOWN")
                  for label, records in found.groups()}
        assert counts[detail["column"]] >= 1 and 0 in counts.values(), (seed, counts)
        rows = plant_demog.shown_rows(view)
        assert detail["row"] == ("ETHNIC" if "ETHNIC" in rows or "RACEGR1" not in rows or
                                 view["demo.race.pooling"]["rule"] != "not_pooled"
                                 else "RACEGR1")


def test_the_baseline_weight_has_one_decimal_more_than_its_test(studies):
    for seed, (design, _, log, tables) in studies.items():
        record = _line(log, "data_decimals_differ_from_stated@tfl-demographics")
        detail = record["detail"]
        collected = plant_demog._decimals(design)[detail["test"]]
        assert detail["decimals"] == collected + 1, seed
        view = detail["decisions"]
        found = plant_demog.table(tables, view, design)
        assert plant_demog.data_decimals(found, detail["row"], view) == detail["decimals"]


# ---- planted defects (rule R5) -----------------------------------------------------------


def _set(tables, domain, subjects, **changes):
    changed = copy.deepcopy(tables)
    for row in changed[domain]:
        if row["USUBJID"] in subjects:
            row.update(changes)
    return changed


def _other_ages(tables, record, design):
    changed = copy.deepcopy(tables)
    for row in changed["DM"]:
        own = record["by_subject"].get(row["USUBJID"])
        if own:
            row["AGE"] = own["drawn"]
    return changed


def _other_values(tables, record, design):
    changed = copy.deepcopy(tables)
    for row in changed["VS"]:
        own = record["by_subject"].get(row["USUBJID"])
        if own and (row["VSTESTCD"], row["VISIT"]) == (own["test"], own["visit"]):
            row["VSSTRESN"] = own["drawn"]
    return changed


def _fewer_decimals(tables, record, design):
    """The planted values written with the decimals of their test."""
    test = record["detail"]["test"]
    places = plant_demog._decimals(design)[test]
    changed = copy.deepcopy(tables)
    for row in changed["VS"]:
        if row["USUBJID"] in record["subjects"] and row["VSTESTCD"] == test:
            row["VSSTRESC"] = f"{row['VSSTRESN']:.{places}f}"
    return changed


BREAK = {
    "data_decimals_differ_from_stated@tfl-demographics": _fewer_decimals,
    "category_with_zero_count@tfl-demographics": lambda t, r, d: _set(
        t, "DM", r["subjects"], **{r["detail"]["variable"]: plant_demog._SPARSE_OTHER[
            r["detail"]["variable"]]}),
    "statistic_at_rounding_half@tfl-demographics": _other_ages,
    "statistic_at_rounding_half@tfl-vitals-by-visit": _other_values,
}


def _someone_else_older(tables, record, design):
    """A subject of the column whom the line does not name, a year older (younger at the
    oldest planned age): the mean moves by 1/n off the half."""
    view = record["detail"]["decisions"]
    found = plant_demog.table(tables, view, design)
    other = next(r for r in found.column(record["detail"]["column"])
                 if r["USUBJID"] not in record["subjects"] and r["AGE"] is not None)
    oldest = design["studyDesign"]["population"]["plannedAge"]["maxValue"]
    return _set(tables, "DM", {other["USUBJID"]},
                AGE=other["AGE"] + (1 if other["AGE"] < oldest else -1))


def _someone_else_higher(tables, record, design):
    detail = record["detail"]
    found = plant_vitals.cells(tables, detail["decisions"],
                               version=probes.catalog_number(design))[
        (detail["test"], detail["visit"], detail["column"])]
    other = next(subject for subject, _, _ in found if subject not in record["subjects"])
    changed = copy.deepcopy(tables)
    for row in changed["VS"]:
        if (row["USUBJID"], row["VSTESTCD"], row["VISIT"]) == \
                (other, detail["test"], detail["visit"]):
            row["VSSTRESN"] += 1
    return changed


def _everyone_unknown(tables, record, design):
    others = {row["USUBJID"] for row in tables["DM"]} - set(record["subjects"])
    return _set(tables, "DM", others, **{record["detail"]["variable"]: "UNKNOWN"})


# Defects of the columns, the planted subjects as they are: what the checks of the whole
# table report.
BREAK_TABLE = {
    "category_with_zero_count@tfl-demographics": _everyone_unknown,
    "statistic_at_rounding_half@tfl-demographics": _someone_else_older,
    "statistic_at_rounding_half@tfl-vitals-by-visit": _someone_else_higher,
}


@pytest.mark.parametrize("name", sorted(BREAK))
def test_a_part_broken_in_its_subjects_is_missed(studies, name):
    for seed, (design, _, log, tables) in studies.items():
        record = _line(log, name)
        problems = present.find(record, BREAK[name](tables, record, design), design)
        assert problems, (seed, name)
        assert any(problem.startswith(tuple(record["subjects"])) for problem in problems)
        assert not any("cannot be read" in problem for problem in problems), problems


@pytest.mark.parametrize("name", sorted(BREAK_TABLE))
def test_a_table_that_loses_the_part_is_missed(studies, name):
    for seed, (design, _, log, tables) in studies.items():
        record = _line(log, name)
        problems = present.find(record, BREAK_TABLE[name](tables, record, design), design)
        assert problems, (seed, name)
        assert not any(problem.startswith(tuple(record["subjects"])) or
                       "cannot be read" in problem for problem in problems), problems


def test_a_row_whose_stated_decimals_are_those_of_its_data_is_missed(studies):
    """The check of the table: stated decimals that are those relative_to_data gives the
    planted row print it the same, which the check reports."""
    for seed, (design, _, log, tables) in studies.items():
        record = copy.deepcopy(_line(log, "data_decimals_differ_from_stated@tfl-demographics"))
        detail = record["detail"]
        if not detail["shown"]:
            continue
        data = detail["decimals"]
        detail["decisions"]["tfl.decimals.rule"] = {"rule": "relative_to_data"}
        detail["stated"] = {"mean": data + 1, "sd": data + 2, "median": data + 1, "range": data}
        problems = present.find(record, tables, design)
        assert any("shows the same under both rules" in p for p in problems), (seed, problems)


def test_a_rounding_half_is_exact_in_binary_and_rounds_apart():
    assert probes.at_half(Fraction(9, 4), 1)            # 2.25: 2.2 or 2.3
    assert not probes.at_half(Fraction(11, 4), 1)       # 2.75: 2.8 by both
    assert probes.at_half(Fraction(-9, 4), 1)           # -2.25: -2.2 or -2.3
    assert not probes.at_half(Fraction(21, 20), 1)      # 1.05: not exact in binary
    assert probes.at_half(Fraction(1, 8), 2) and probes.at_half(Fraction(5, 8), 2)
    assert not probes.at_half(Fraction(3, 8), 2) and not probes.at_half(Fraction(1, 4), 2)
    assert all(probes.at_half(Fraction(100 * count, total), 1) ==
               probes.is_rounding_half(count, total, 1)
               for total in (16, 32, 48) for count in range(total + 1))


def test_ages_that_cannot_take_the_shift_are_left_as_they_were():
    class Person:
        def __init__(self, key, age):
            self.key, self.age = key, age

    groups = {"rule": "lt65_ge65"}
    people = [Person("a", 64), Person("b", 64)]
    assert plant_demog._move_ages(people, 3, groups, 18, 80) is None
    assert [person.age for person in people] == [64, 64]
    people = [Person("a", 60), Person("b", 79)]
    moved = plant_demog._move_ages(people, 3, groups, 18, 80)
    assert [person.age for person in people] == [62, 80]
    assert [(person.key, age) for person, age in moved] == [("a", 60), ("b", 79)]


# ---- the check of the probes per table ----------------------------------------------------


def test_the_twin_carries_a_probe_for_every_pair_of_every_table(studies, catalog):
    units = _units(catalog)
    for seed, (design, _, log, tables) in studies.items():
        pairs, _, problems = present.coverage(catalog, design, log, tables, units=units)
        keys = present.keys(catalog, design, units)
        assert problems == [], (seed, problems[:3])
        assert len(keys) > len(probes.slice_entries(catalog, design, units))
        assert ("tfl.rounding.rule", "tfl-vitals-by-visit") in {
            (entry.id, family) for entry, family in keys}


@pytest.mark.parametrize("left_out, decision", [
    ("statistic_at_rounding_half@tfl-demographics", "tfl.rounding.rule (tfl-demographics)"),
    ("statistic_at_rounding_half@tfl-vitals-by-visit",
     "tfl.rounding.rule (tfl-vitals-by-visit)"),
    ("category_with_zero_count@tfl-demographics", "tfl.percent.format (tfl-demographics)"),
    ("data_decimals_differ_from_stated@tfl-demographics",
     "tfl.decimals.rule (tfl-demographics)"),
    ("statistic_at_rounding_half@tfl-ae-soc-pt", "tfl.rounding.rule (tfl-ae-soc-pt)"),
])
def test_a_pair_of_a_table_is_met_only_by_a_line_for_that_table(studies, catalog, left_out,
                                                                 decision):
    """A line of the probe for another table does not stand in for the part left out."""
    design, _, log, tables = studies["gen-1b-2"]
    shorter = [r for r in log if present.part_name(r) != left_out]
    _, _, problems = present.coverage(catalog, design, shorter, tables, units=_units(catalog))
    assert problems and all(problem.startswith(decision) for problem in problems), problems


def test_a_study_of_the_slice_keys_every_decision_once(catalog):
    from specfirst.gen import pgfix

    design = pgfix.sample("parts-slice", study.catalog_label(catalog))
    keys = present.keys(catalog, design)
    assert [entry.id for entry, _ in keys] == \
        [entry.id for entry in probes.slice_entries(catalog, design)]
    assert {family for _, family in keys} == {None}


# ---- the sizes a mean at a half needs ------------------------------------------------------

# Kits of the sets of tests/unit/test_gen_plant_vitals.py where no column or cell has a
# number of values a mean at a half needs until the part gives it one (`plant_demog._resize`,
# `plant_vitals._drop_values`). In kit 2 of gen-1b a cell of the vital signs table that the
# table does not show could carry the half as it is; a cell it shows is given a size first
# (finding J17 of the third review).
RESIZED = (("gen-1b", 2), ("gen-1b", 9), ("gen-1b-v3", 3), ("gen-1b-v3", 10))
HALVES = ("statistic_at_rounding_half@tfl-demographics",
          "statistic_at_rounding_half@tfl-vitals-by-visit")


# The lever each of them takes.
LEVERS = {("gen-1b", 2): "dropped", ("gen-1b", 9): "withdrawn", ("gen-1b-v3", 3): "dropped",
          ("gen-1b-v3", 10): "not_evaluable"}


def _kit_twin(root, catalog, seed, number):
    """The design, the log and the twin's SDTM of kit `number` of the set `seed`."""
    house = houses.load(houses.default_dir(root))
    kit_seed = kits.kit_seed(seed, number)
    scenario = decisions.m1_scenario(number - 1)
    design, _ = kits.sample_design(kit_seed, study.catalog_label(catalog),
                                   kits.split_of(number), scenario, scopes.M1)
    vector = kits.draw_vector(catalog, house, design, kit_seed, kits.split_of(number),
                              scenario["values"])
    people, log = study.simulate(design, catalog, kit_seed, "twin", vector=vector)
    return design, log, sdtm.build(design, people)


@pytest.fixture(scope="module")
def resized(root, catalog):
    return {kit: _kit_twin(root, catalog, *kit) for kit in RESIZED}


def _resized_lines(resized):
    return [(kit, design, record, tables) for kit, (design, log, tables) in resized.items()
            for record in log if record["data"] == "twin"
            and present.part_name(record) in HALVES and "resized" in record["detail"]]


def _undo_size(tables, record, design):
    """Each subject the part added, changed or left values out of gets back what it lost: a
    value of the vital signs after the first dose, the visit, the value at the visit."""
    changed = copy.deepcopy(tables)
    for subject, own in record["by_subject"].items():
        rows = [r for r in changed["VS"] if r["USUBJID"] == subject]
        dates = [Date.fromisoformat(r["VSDTC"][:10]) for r in rows
                 if r["VSDTC"] and len(r["VSDTC"]) >= 10]
        later = (max(dates) + datetime.timedelta(days=30)).isoformat() if dates else None
        if own.get("added") == "withdrawn":
            changed["VS"].append({**rows[0], "VSDTC": later})
        elif own.get("left") == "efficacy" and "test" in own:
            changed["VS"].append({**rows[0], "VSTESTCD": own["test"], "VSDTC": later})
        elif own.get("left") == "efficacy":
            sv = next(r for r in changed["SV"] if r["USUBJID"] == subject)
            changed["SV"].append({**sv, "VISIT": own["visit"]})
        elif "dropped" in own:
            changed["VS"].append({**rows[0], "VSTESTCD": own["dropped"]["test"],
                                  "VISIT": own["dropped"]["visit"]})
    return changed


def test_a_column_or_cell_gets_the_size_a_half_needs(resized):
    """Where no column or cell has a fitting number of values, the part gives one and names
    the subjects; every line of the study is still found (`probes.lines_hold` kept it)."""
    lines = _resized_lines(resized)
    assert {present.part_name(record) for _, _, record, _ in lines} == set(HALVES)
    for kit, design, record, tables in lines:
        assert present.find(record, tables, design) == [], kit
        changed = [own for own in record["by_subject"].values()
                   if {"added", "left", "dropped"} & set(own)]
        assert len(changed) == (record["detail"]["resized"].get("subjects")
                                or record["detail"]["resized"].get("dropped")), kit
    problems = [(kit, present.part_name(record), problem)
                for kit, (design, log, tables) in resized.items() for record in log
                if record["data"] == "twin" for problem in present.find(record, tables, design)]
    assert problems == []


def test_each_lever_is_taken_where_it_is_needed(resized):
    taken = {kit: record["detail"]["resized"].get("lever", "dropped")
             for kit, _, record, _ in _resized_lines(resized)}
    assert taken == LEVERS


def test_a_cell_given_a_size_that_takes_no_half_gets_its_values_back(root, catalog,
                                                                     monkeypatch):
    """The first cell given a size (`plant_vitals._drop_values`) is refused: its values
    come back and a later cell carries the half (finding J11 of the second review)."""
    real_drop, real_half = plant_vitals._drop_values, plant_vitals._half_in_cells
    tried = []

    def drop(p, cell, count):
        done = real_drop(p, cell, count)
        if done is not None:
            tried.append((cell, [(subject, record) for subject, record, _ in done]))
        return done

    def half(p, why, before, only=None, hidden=None):
        if only is not None and len(tried) == 1:
            return None
        return real_half(p, why, before, only=only, hidden=hidden)

    monkeypatch.setattr(plant_vitals, "_drop_values", drop)
    monkeypatch.setattr(plant_vitals, "_half_in_cells", half)
    design, log, tables = _kit_twin(root, catalog, "gen-1b-v3", 3)
    record = _line(log, "statistic_at_rounding_half@tfl-vitals-by-visit")
    detail = record["detail"]
    assert len(tried) >= 2 and "resized" in detail
    assert (detail["test"], detail["visit"], detail["column"]) == tried[-1][0] != tried[0][0]
    again = {(own["dropped"]["test"], own["dropped"]["visit"], subject)
             for subject, own in record["by_subject"].items() if "dropped" in own}
    for subject, gone in tried[0][1]:
        if (gone.code, gone.visit_name, subject.usubjid) not in again:
            assert any(r["USUBJID"] == subject.usubjid and r["VSTESTCD"] == gone.code
                       and r["VISIT"] == gone.visit_name for r in tables["VS"]), subject.usubjid
    assert present.find(record, tables, design) == []


def test_a_move_that_loses_a_line_planted_before_is_passed_over(root, catalog, monkeypatch):
    """When every move of the ages makes a line planted before lose what it planted
    (`probes.lines_hold`), none is kept and the part says why (finding J15 of the second
    review)."""
    real = probes.lines_hold
    calls = []

    def losing(p):
        calls.append(1)
        found = real(p)
        return found if len(calls) == 1 else [*found, "a line planted before: lost"]

    monkeypatch.setattr(probes, "lines_hold", losing)
    design = gate.design_of("gen-1b-2", study.catalog_label(catalog))
    vector = gate.decided(root, catalog, design, "gen-1b-2")["vector"]
    with pytest.raises(RuntimeError, match="a line planted before is lost"):
        study.simulate(design, catalog, "gen-1b-2", "twin", vector=vector)


def test_a_size_that_is_undone_is_missed(resized):
    for kit, design, record, tables in _resized_lines(resized):
        problems = present.find(record, _undo_size(tables, record, design), design)
        changed = {subject for subject, own in record["by_subject"].items()
                   if {"added", "left", "dropped"} & set(own)}
        assert {problem.split(":")[0] for problem in problems} >= changed, (kit, problems)


def test_a_shown_cell_is_given_a_size_before_a_hidden_cell_is_taken(resized):
    """Kit 2 of gen-1b plans the vital signs table; its part sits in a cell the table shows,
    given a size, not in a cell the table does not show (finding J17 of the third
    review)."""
    design, log, tables = resized[("gen-1b", 2)]
    detail = _line(log, "statistic_at_rounding_half@tfl-vitals-by-visit")["detail"]
    assert detail["decisions"]["tfl.output.include"]["rule"] == "included"
    assert detail["shown"] and detail["resized"] == {"dropped": 1}


def test_a_hidden_cell_of_a_table_that_prints_alike_is_missed(root, catalog, monkeypatch):
    """A part planted, as before finding J17, in a cell the planned table does not show,
    while that table prints alike under both rules: the finder reports it."""
    with monkeypatch.context() as patch:
        patch.setattr(plant_vitals, "_resizable", lambda p, hidden=None: [])
        patch.setattr(plant_vitals, "table_apart", lambda tables, view, version: True)
        design, log, tables = _kit_twin(root, catalog, "gen-1b", 2)
    record = _line(log, "statistic_at_rounding_half@tfl-vitals-by-visit")
    assert not record["detail"]["shown"]
    assert not plant_vitals.table_apart(tables, record["detail"]["decisions"],
                                        version=probes.catalog_number(design))
    problems = present.find(record, tables, design)
    assert any("the table prints alike under both rules" in problem for problem in problems)


def test_the_gate_sees_a_log_without_the_parts(studies, catalog):
    design, _, log, tables = studies["gen-1b-2"]
    said = []
    assert gate.planted_probe_defects(said.append, catalog, design, log, tables,
                                      _units(catalog)), said
    assert any("the parts of the probes for one table are left out" in line for line in said)


# ---- the rows of REACHES_M1 in the log ------------------------------------------------------


def test_an_m1_log_names_the_rows_of_its_tables(studies):
    """Every line that names pop.safety.rule carries the note of m1 for every table, never
    the slice's (finding H8); every row is the row of its family's table."""
    slice_note = probes.REACHES["pop.safety.rule"]["note"]
    for seed, (_, _, log, _) in studies.items():
        named = [r for r in log if "pop.safety.rule" in r["reaches"]]
        assert named, seed
        for record in named:
            rows = record["reaches"]["pop.safety.rule"]
            assert set(rows) == set(reaches.REACHES_M1), seed
            assert all(row["note"] != slice_note for row in rows.values())
        for record in log:
            for entry_id, rows in record["reaches"].items():
                for family, row in rows.items():
                    assert row == reaches.REACHES_M1[family][entry_id], (seed, entry_id)
