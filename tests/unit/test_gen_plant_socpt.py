"""The probes of the table of adverse events by organ class and term: planted in the twin of
a study of the scope m1, found again in the SDTM, and missed when broken (rule R5)."""

from __future__ import annotations

import copy
from fractions import Fraction

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, kits, plant_socpt, present, probes, sdtm, study

# Kits of the set gen-1b whose scenario decides the sort, the threshold, the counts or the
# analysis set of the table (decisions.m1_scenario), and one at the house defaults.
NUMBERS = (1, 2, 3, 6, 7)


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def studies(root, catalog):
    house = houses.load(houses.default_dir(root))
    found = {}
    for number in NUMBERS:
        seed = kits.kit_seed("gen-1b", number)
        scenario = decisions.m1_scenario(number - 1)
        design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", scenario,
                                       "m1")
        vector = kits.draw_vector(catalog, house, design, seed, "train", scenario["values"])
        people, log = study.simulate(design, catalog, seed, "twin", vector=vector)
        found[number] = design, vector, log, sdtm.build(design, people)
    return found


def _name(record):
    family = record["detail"].get("family")
    return f"{record['probe']}@{family}" if family else record["probe"]


def _records(log):
    return [record for record in log if _name(record) in plant_socpt.RECIPES]


def test_the_twin_carries_every_probe_of_the_table_and_each_is_found(studies):
    for number, (design, _, log, tables) in studies.items():
        records = _records(log)
        assert sorted(_name(record) for record in records) == sorted(plant_socpt.RECIPES), \
            number
        for record in records:
            assert present.find(record, tables, design) == [], (number, record["probe"])


def test_the_threshold_probe_is_at_the_threshold_of_the_kit(studies):
    for _number, (_design, _vector, log, _tables) in studies.items():
        record = next(r for r in log if r["probe"] == "term_at_display_threshold")
        detail = record["detail"]
        own = plant_socpt.threshold_of(detail["decisions"])
        assert detail["percent"] == (own if own is not None else decisions.SOCPT_PERCENT[0])
        assert Fraction(detail["count_at"], detail["subjects"]) == \
            Fraction(str(detail["percent"])) / 100
        assert detail["count_below"] == detail["count_at"] - 1


def _order(counts, organ_class, terms, rule, column=None):
    """The terms of one organ class in the order of a sort (specfirst.machine.grid)."""
    pairs = [(organ_class, name) for name in terms]
    if rule == "alphabetical":
        key = lambda term: term[1].lower()   # noqa: E731
    elif rule == "descending_frequency_total":
        key = lambda term: (-counts.summed(term), term[1].lower())   # noqa: E731
    else:
        members = counts.members_of(column)
        key = lambda term: (-counts.n(members, term), term[1].lower())   # noqa: E731
    return [term[1] for term in sorted(pairs, key=key)]


def test_the_sorts_put_the_planted_terms_in_different_orders(studies):
    for number, (design, _, log, tables) in studies.items():
        record = next(r for r in log if r["probe"] == "term_frequency_order_not_alphabetical")
        detail = record["detail"]
        counts = plant_socpt.counts_of(tables, detail["decisions"], design)
        orders = {rule: _order(counts, detail["organ_class"], detail["terms"], rule,
                               detail["sort_column"])
                  for rule in ("alphabetical", "descending_frequency_total", "in_column")}
        assert orders["alphabetical"] != orders["descending_frequency_total"], number
        assert orders["alphabetical"] != orders["in_column"], number
        record = next(r for r in log if r["probe"] == "term_order_differs_between_columns")
        detail = record["detail"]
        if detail["separable"]:
            names = [detail["more_over_columns"], detail["more_in_column"]]
            counts = plant_socpt.counts_of(tables, detail["decisions"], design)
            assert _order(counts, detail["organ_class"], names, "descending_frequency_total") \
                != _order(counts, detail["organ_class"], names, "in_column",
                          detail["sort_column"]), number


def test_the_parts_of_the_count_probes_print_apart_under_the_two_rules(studies):
    from specfirst.gen import reference

    for number, (_design, _, log, _tables) in studies.items():
        record = next(r for r in log if _name(r) == "statistic_at_rounding_half@tfl-ae-soc-pt")
        detail = record["detail"]
        texts = {rule: reference.rounded(Fraction(100 * detail["count"], detail["subjects"]),
                                         detail["decimals"], rule)
                 for rule in ("half_away_from_zero", "half_even")}
        assert texts["half_away_from_zero"] != texts["half_even"], number


def test_the_count_probes_of_the_summary_still_hold(studies):
    """The events these probes add leave the column of the count probes as it was set."""
    for number, (design, _, log, tables) in studies.items():
        for record in log:
            if record["probe"] in ("statistic_at_rounding_half", "category_with_zero_count"):
                assert present.find(record, tables, design) == [], (number, record["probe"])


def _drop_term(tables, term):
    changed = copy.deepcopy(tables)
    changed["AE"] = [row for row in changed["AE"] if row["AEDECOD"] != term]
    return changed


def _drop_class(tables, organ_class):
    changed = copy.deepcopy(tables)
    changed["AE"] = [row for row in changed["AE"] if row["AESOC"] != organ_class]
    return changed


# Planted defects: the data of the probe broken in the written rows.
BREAK = {
    "term_at_display_threshold": lambda t, d: _drop_term(t, d["at"][1]),
    "term_frequency_order_not_alphabetical": lambda t, d: _drop_term(t, d["terms"][1]),
    "term_order_differs_between_columns": lambda t, d: _drop_term(t, d["more_in_column"]),
    "terms_with_equal_frequency": lambda t, d: _drop_term(t, d["terms"][0]),
    "soc_frequency_order_not_alphabetical": lambda t, d: _drop_class(t, d["organ_classes"][1]),
    "statistic_at_rounding_half@tfl-ae-soc-pt": lambda t, d: _drop_term(t, d["term"][1]),
    "category_with_zero_count@tfl-ae-soc-pt": lambda t, d: _drop_term(t, d["term"][1]),
}


def test_there_is_a_planted_defect_for_every_probe():
    assert sorted(BREAK) == sorted(plant_socpt.RECIPES) == sorted(plant_socpt.FINDERS)


@pytest.mark.parametrize("probe", sorted(BREAK))
def test_a_probe_that_is_broken_in_the_data_is_missed(studies, probe):
    for number, (design, _, log, tables) in studies.items():
        record = next(r for r in log if _name(r) == probe)
        if probe == "term_order_differs_between_columns" and not record["detail"]["separable"]:
            continue
        broken = BREAK[probe](tables, record["detail"])
        assert present.find(record, broken, design), (number, probe)


def test_a_study_of_the_slice_plants_none_of_them(catalog):
    from specfirst.gen import pgfix

    design = pgfix.sample("plant-socpt-slice", study.catalog_label(catalog))
    assert not set(probes.needed(catalog, design)) & set(plant_socpt.RECIPES)


# ---- F8: the arm of the highest dose in two columns ----------------------------------------
# Base's finding F8 (2026-12-14): the seed "verify-f8-seed", kit number 1, draws a design whose
# table of organ classes and terms groups the safety set by actual treatment, taken from the
# first exposure record; in its visible dataset the subject of first_exposure_other_treatment
# is in the arm of the highest dose. By the placebo of its first exposure that subject stands
# in the placebo column, so the subjects of the arm stand in two columns, and every recipe of
# this module, which reads the column of the highest dose, stopped with a KeyError.
F8 = ("verify-f8-seed", 1)


@pytest.fixture(scope="module")
def f8(root, catalog):
    house = houses.load(houses.default_dir(root))
    seed, number = F8
    scenario = decisions.m1_scenario(kits.scenario_of(seed, number))
    design, _, vector, _ = kits.m1_design(catalog, house, seed, study.catalog_label(catalog),
                                          kits.split_of(number), scenario)
    return seed, design, vector


@pytest.fixture(scope="module")
def f8_planted(f8, catalog):
    seed, design, vector = f8
    return {which: study.simulate(design, catalog, seed, which, vector=vector)
            for which in study.PLACES}


def _moved(people):
    return [person for person in people if "first_exposure_other_treatment" in person.probes]


def test_f8_is_a_table_by_first_exposure(f8):
    from specfirst.gen import scopes

    _, _, vector = f8
    view = scopes.view(vector, plant_socpt.FAMILY)
    assert view["tfl.population"]["rule"] == "safety"
    assert view["pop.safety.grouping"]["rule"] == "actual"
    assert view["trt.actual.source"]["rule"] == "first_ex_treatment"


def test_f8_both_datasets_are_planted_and_every_record_is_found(f8, f8_planted):
    from specfirst.gen import design as designs

    _, design, _ = f8
    high = designs.dose_order(design)[-1]
    assert [person.planned_arm for person in _moved(f8_planted["visible"][0])] == [high]
    for which, (people, log) in f8_planted.items():
        tables = sdtm.build(design, people)
        records = _records(log)
        assert records, which
        if which == "twin":
            assert sorted(_name(record) for record in records) == sorted(plant_socpt.RECIPES)
        for record in records:
            assert present.find(record, tables, design) == [], (which, record["probe"])


def test_f8_the_column_of_the_highest_dose_is_the_one_the_table_names_it_by(f8, f8_planted):
    from specfirst.gen import design as designs
    from specfirst.gen import scopes

    _, design, vector = f8
    view = scopes.view(vector, plant_socpt.FAMILY)
    high = designs.dose_order(design)[-1]
    version = probes.catalog_number(design)
    people, _ = f8_planted["visible"]
    tables = sdtm.build(design, people)
    with pytest.raises(RuntimeError, match="stand in 2 columns"):
        probes.spared_column(tables, view, high, version=version)
    counts = plant_socpt.counts_of(tables, view, design)
    label = decisions.column_label(design, view, high)
    assert counts.of_arm[high] == label
    moved = {person.usubjid for person in _moved(people)}
    assert moved and not moved & set(counts.columns[label])
    assert moved <= set(counts.columns[counts.of_arm[designs.dose_order(design)[0]]])
    # Found without column_label: by the first exposure the other active arms, which the
    # probe left in one column, stand in the same column as the highest dose.
    active = [arm for arm in designs.dose_order(design)[1:-1] if arm in counts.of_arm]
    assert active and {counts.of_arm[arm] for arm in active} == {counts.of_arm[high]}


def test_f8_a_named_column_is_taken_only_where_the_arm_stands_in_it(f8, f8_planted):
    from specfirst.gen import design as designs
    from specfirst.gen import scopes

    _, design, vector = f8
    view = scopes.view(vector, plant_socpt.FAMILY)
    high = designs.dose_order(design)[-1]
    version = probes.catalog_number(design)
    visible = sdtm.build(design, f8_planted["visible"][0])
    placebo = probes.spared_column(visible, view, designs.dose_order(design)[0],
                                   version=version).label
    assert probes.spared_column(visible, view, high, named=placebo,
                                version=version).label == placebo
    with pytest.raises(RuntimeError, match="stand in 2 columns"):
        probes.spared_column(visible, view, high, named="no such column", version=version)
    # Where the arm stands in one column (the twin: the probe drew another arm), `named`
    # changes nothing.
    twin = sdtm.build(design, f8_planted["twin"][0])
    alone = probes.spared_column(twin, view, high, version=version)
    for named in (placebo, "no such column"):
        assert probes.spared_column(twin, view, high, named=named, version=version) == alone
