"""The hand calculation of the demographics table (P2): its exact statistics against numpy
and scipy, its readings of the entries of mod-demographics, and P2 failing on a changed
cell and on two rows swapped (rule R5). The machine's grid of a built kit is held to it
by the gate gen-2c."""

from __future__ import annotations

import datetime
import random
from decimal import Decimal, localcontext
from fractions import Fraction

import numpy as np
import pytest
from scipy import stats

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, gold, kits, reference, scopes, sdtm, study, verify
from specfirst.gen import reference_demog as demog

FAMILY = "tfl-demographics"


# ---- numbers ---------------------------------------------------------------------------


def test_the_quantiles_are_those_of_r_types_2_and_7():
    draw = random.Random(7)
    for n in range(1, 30):
        found = [Fraction(draw.randint(0, 400), 4) for _ in range(n)]
        ordered = sorted(found)
        for p in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            assert float(demog.quantile(ordered, p, "sas5")) == pytest.approx(
                np.quantile([float(x) for x in found], float(p), method="averaged_inverted_cdf"))
            assert float(demog.quantile(ordered, p, "r7")) == pytest.approx(
                np.quantile([float(x) for x in found], float(p), method="linear"))
    ordered = [Fraction(x) for x in (1, 2, 3, 4)]
    assert [demog.quantile(ordered, Fraction(k, 4), "sas5") for k in (1, 2, 3)] == [
        Fraction(3, 2), Fraction(5, 2), Fraction(7, 2)]
    assert [demog.quantile(ordered, Fraction(k, 4), "r7") for k in (1, 2, 3)] == [
        Fraction(7, 4), Fraction(5, 2), Fraction(13, 4)]


def test_a_standard_deviation_is_rounded_by_its_square():
    assert demog.sqrt_shown(Fraction(2), 3, "half_away_from_zero") == " 1.414"  # "XX.XXX"
    assert demog.sqrt_shown(Fraction(196), 2, "half_away_from_zero") == "14.00"
    # sqrt(1/16) = 0.25 exactly: a tie at one decimal, padded to the mask "XX.X".
    assert demog.sqrt_shown(Fraction(1, 16), 1, "half_away_from_zero") == " 0.3"
    assert demog.sqrt_shown(Fraction(1, 16), 1, "half_even") == " 0.2"
    assert demog.sqrt_shown(Fraction(225, 4), 0, "half_even") == "8"    # 7.5 -> 8
    assert demog.sqrt_shown(None, 2, "half_even") == ""
    draw = random.Random(11)
    for _ in range(300):
        square = Fraction(draw.randint(0, 10 ** 8), draw.randint(1, 10 ** 4))
        decimals = draw.randint(0, 6)
        with localcontext() as context:
            context.prec = 60
            root = (Decimal(square.numerator) / Decimal(square.denominator)).sqrt()
            wanted = format(root.quantize(Decimal(1).scaleb(-decimals)), "f")
        assert demog.sqrt_shown(square, decimals, "half_even").strip() == wanted


def test_a_number_is_shown_by_its_mask():
    rule = "half_away_from_zero"
    assert demog.shown(Fraction("9.52"), 1, rule) == " 9.5"
    assert demog.shown(Fraction("-3.3"), 1, rule) == "- 3.3"     # display.pattern
    assert demog.shown(Fraction("-0.04"), 1, rule) == " 0.0"     # no sign on a zero
    assert demog.shown(Fraction(8), 0, rule) == "8"              # "XX" is not padded
    assert demog.shown(Fraction("0.125"), 2, "half_even") == " 0.12"
    assert demog.shown(None, 1, rule) == ""


def test_the_decimals_of_the_data():
    assert demog.data_decimals(demog.number(70.0)) == 0
    assert demog.data_decimals(demog.number(70.25)) == 2
    assert demog.data_decimals(Fraction(1, 3)) == demog.DATA_DECIMALS
    assert demog.data_decimals(Fraction(1, 8 * 10 ** 8)) == 9           # rounds to 1e-9
    assert demog.data_decimals(Fraction(1, 8 * 10 ** 9)) == 0           # rounds to 0
    assert demog.data_decimals(1 + Fraction(1, 10 ** 11)) == 0


# ---- tests -----------------------------------------------------------------------------


def test_the_anova_is_scipy_s_f_test():
    draw = random.Random(3)
    for _ in range(40):
        groups = [[Fraction(draw.randint(150, 200), 10) for _ in range(draw.randint(2, 9))]
                  for _ in range(draw.randint(2, 4))]
        wanted = stats.f_oneway(*[[float(x) for x in group] for group in groups]).pvalue
        assert demog.anova_p(groups) == pytest.approx(wanted, rel=1e-9)
    # No group holds two different values: 0 when the groups differ, missing when not.
    assert demog.anova_p([[Fraction(1)] * 2, [Fraction(2)] * 3]) == 0.0
    assert demog.anova_p([[Fraction(1)] * 2, [Fraction(1)] * 3]) is None
    assert demog.anova_p([[Fraction(1), Fraction(2)], []]) is None   # one group left


def test_the_chi_square_test_has_no_correction_and_leaves_out_empty_rows():
    table = [[3, 5, 2], [0, 0, 0], [7, 1, 4]]
    wanted = stats.chi2_contingency([[3, 5, 2], [7, 1, 4]], correction=False).pvalue
    assert demog.chisq_p(table) == pytest.approx(wanted, rel=1e-12)
    assert demog.chisq_p([[3, 5], [0, 0]]) is None


def test_a_p_value_is_shown_by_its_format():
    three = {"tfl.pvalue.format": {"rule": "three_decimals"},
             "tfl.rounding.rule": {"rule": "half_away_from_zero"}}
    four = {**three, "tfl.pvalue.format": {"rule": "four_decimals"}}
    even = {**three, "tfl.rounding.rule": {"rule": "half_even"}}
    assert demog.pvalue_text(0.0004, three) == "<0.001"
    assert demog.pvalue_text(0.001, three) == "0.001"
    assert demog.pvalue_text(0.0125, three) == "0.013"
    assert demog.pvalue_text(0.0125, even) == "0.012"
    assert demog.pvalue_text(0.00005, four) == "<0.0001"
    assert demog.pvalue_text(1.0, four) == "1.0000"
    assert demog.pvalue_text(0.0, three) == "<0.001"
    assert demog.pvalue_text(None, three) == ""


# ---- the subject-level values ----------------------------------------------------------


def test_the_age_groups_put_a_cut_in_the_group_it_starts():
    three = {"demo.age.groups": {"rule": "lt65_65to80_gt80"}}
    assert [demog._age_group(Fraction(age), three) for age in (64, 65, 80, 81)] == [
        "<65", "65-80", "65-80", ">80"]
    two = {"demo.age.groups": {"rule": "lt65_ge65"}}
    assert [demog._age_group(Fraction(age), two) for age in (64, 65)] == ["<65", ">=65"]
    cuts = {"demo.age.groups": {"rule": "stated_cuts", "cuts": [18, 65]}}
    assert [demog._age_group(Fraction(age), cuts) for age in (17, 18, 64, 65)] == [
        "<18", "18-<65", "18-<65", ">=65"]
    assert demog._age_group(None, cuts) is None


def test_the_race_map_sends_an_unnamed_race_to_the_first_group():
    rule = {"demo.race.pooling": {"rule": "fixed_groups", "other": "Non-white",
                                  "map": [{"race": "WHITE", "group": "White"}]}}
    assert demog._race_group("WHITE", rule) == "White"
    assert demog._race_group("ASIAN", rule) == "Non-white"
    assert demog._race_group(None, rule) is None
    assert demog._race_group("ASIAN", {"demo.race.pooling": {"rule": "not_pooled"}}) == "ASIAN"


def _vs(seq, test, value, when, visit="SCREENING"):
    return {"USUBJID": "S1", "VSSEQ": seq, "VSTESTCD": test, "VSSTRESN": value,
            "VSDTC": when, "VISIT": visit}


def test_the_baseline_record_is_the_last_on_or_before_the_first_dose():
    person = reference.Person("S1", start=datetime.date(2024, 3, 10))
    last = {"demo.baseline.record": {"rule": "last_on_or_before_first_dose"}}
    records = [_vs(1, "WEIGHT", 70.0, "2024-03-01"),
               _vs(2, "WEIGHT", 71.0, "2024-03-10T09:00"),   # on the start date, timed
               _vs(3, "WEIGHT", 72.0, "2024-03-10"),         # same day, no time: earlier
               _vs(4, "WEIGHT", 73.0, "2024-03-11"),         # after the start date
               _vs(5, "WEIGHT", None, "2024-03-10T10:00")]   # missing
    assert demog._baseline(person, records, "WEIGHT", last) == 71
    visit = {"demo.baseline.record": {"rule": "at_visit", "visit": "SCREENING"}}
    assert demog._baseline(person, records, "WEIGHT", visit) == 73     # the highest VSSEQ
    assert demog._baseline(reference.Person("S1"), records, "WEIGHT", last) is None


def test_the_body_mass_index_follows_its_rule():
    weight, height, collected = Fraction(80), Fraction(180), Fraction("24.5")
    derived = demog._bmi(weight, height, collected, {"demo.bmi.rule": {"rule": "derived"}})
    assert derived == Fraction(80) / Fraction(324, 100)
    rounded = demog._bmi(weight, height, collected,
                         {"demo.bmi.rule": {"rule": "derived_rounded", "decimals": 1}})
    assert rounded == Fraction("24.7")
    assert demog._bmi(weight, height, collected,
                      {"demo.bmi.rule": {"rule": "as_collected"}}) == collected
    assert demog._bmi(weight, None, collected, {"demo.bmi.rule": {"rule": "derived"}}) is None


# ---- a generated study -----------------------------------------------------------------


@pytest.fixture(scope="module")
def made(root):
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    seed = kits.kit_seed("gen-1b", 3)
    scenario = decisions.m1_scenario(2)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", scenario, "m1")
    vector = kits.draw_vector(catalog, house, design, seed, "train", scenario["values"])
    people, _ = study.simulate(design, catalog, seed, "twin", vector=vector)
    arms = gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT))
    view = {**scopes.view(vector, FAMILY), "tfl.output.include": {"rule": "included"}}
    return design, view, sdtm.build(design, people), arms


def _table(made, **changes):
    design, view, tables, arms = made
    return verify.reference_of(FAMILY, tables, {**view, **changes}, arms, design)


def test_the_table_has_a_row_block_per_characteristic_and_its_tests(made):
    rows = {"rule": "stated_list", "rows": ["SEX", "AGE"]}
    plain = _table(made, **{"tfl.demog.rows": rows, "tfl.tests.include": {"rule": "none"},
                            "tfl.demog.stats": {"rule": "n_mean_sd_median_min_max"}})
    labels = [label for label, _ in plain.rows]
    assert labels[-4:] == ["n", "Mean (SD)", "Median", "Min, Max"]
    assert set(labels[:-4]) <= {"F", "M", "U", "UNDIFFERENTIATED"}
    assert "p-value" not in plain.columns
    tested = _table(made, **{"tfl.demog.rows": rows,
                             "tfl.tests.include": {"rule": "anova_fisher"},
                             "tfl.demog.stats": {"rule": "with_quartiles"}})
    assert tested.columns[-1] == "p-value" and tested.header[-1] == ""
    firsts = {0, len(labels) - 4}
    for place, (_, texts) in enumerate(tested.rows):
        assert (texts[-1] != "") is (place in firsts) or texts[-1] == ""
    assert "Q1, Q3" in [label for label, _ in tested.rows]


def test_p2_fails_on_a_changed_cell_and_on_two_rows_swapped(made):
    design, view, tables, arms = made
    found = _table(made)
    grid = {"columns": [{"label": label} for label in found.columns],
            "rows": [{"label": "", "cells": [{"text": text} for text in found.header]}]
            + [{"label": label, "cells": [{"text": text} for text in texts]}
               for label, texts in found.rows]}
    assert verify.p2_output(FAMILY, tables, view, arms, grid, design) == []
    grid["rows"][2]["cells"][0]["text"] += "0"
    assert verify.p2_output(FAMILY, tables, view, arms, grid, design)
    grid["rows"][2]["cells"][0]["text"] = grid["rows"][2]["cells"][0]["text"][:-1]
    grid["rows"][2], grid["rows"][3] = grid["rows"][3], grid["rows"][2]
    assert verify.p2_output(FAMILY, tables, view, arms, grid, design)
