"""The hand calculation of the table of adverse events by organ class and term (P2): its
sorts, threshold and counts on the probes planted for them, and P2 failing on a changed
cell (rule R5). The machine's grid of a built kit is held to it by the gate gen-2c."""

from __future__ import annotations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, gold, kits, reference_socpt, scopes, sdtm, study, verify

FAMILY = "tfl-ae-soc-pt"


@pytest.fixture(scope="module")
def made(root):
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    seed = kits.kit_seed("gen-1b", 3)
    scenario = decisions.m1_scenario(2)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", scenario, "m1")
    vector = kits.draw_vector(catalog, house, design, seed, "train", scenario["values"])
    people, log = study.simulate(design, catalog, seed, "twin", vector=vector)
    arms = gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT))
    return design, scopes.view(vector, FAMILY), log, sdtm.build(design, people), arms


def _table(made, **changes):
    design, view, _, tables, arms = made
    return verify.reference_of(FAMILY, tables, {**view, **changes}, arms, design)


def _labels(found):
    return [label for label, _ in found.rows]


def _detail(made, probe):
    return next(r for r in made[2] if r["probe"] == probe)["detail"]


def test_the_threshold_hides_the_term_below_it_and_shows_the_one_at_it(made):
    detail = _detail(made, "term_at_display_threshold")
    with_threshold = _table(made, **{"tfl.ae.socpt.threshold": {
        "rule": "min_percent_any_arm", "percent": detail["percent"]}})
    without = _table(made, **{"tfl.ae.socpt.threshold": {"rule": "none"}})
    assert detail["at"][1] in _labels(with_threshold)
    assert detail["below"][1] not in _labels(with_threshold)
    assert {detail["at"][1], detail["below"][1]} <= set(_labels(without))


def test_the_sorts_order_the_planted_terms(made):
    detail = _detail(made, "term_frequency_order_not_alphabetical")
    first, second = detail["terms"]
    orders = {}
    for rule in ("alphabetical", "descending_frequency_total",
                 "soc_alpha_pt_descending_in_column"):
        value = {"rule": rule, **({"column": detail["sort_column"]}
                                  if rule.endswith("in_column") else {})}
        labels = _labels(_table(made, **{"tfl.ae.socpt.sort": value}))
        orders[rule] = labels.index(first) < labels.index(second)
    assert orders == {"alphabetical": True, "descending_frequency_total": False,
                      "soc_alpha_pt_descending_in_column": False}


def test_the_organ_classes_follow_the_sort(made):
    detail = _detail(made, "soc_frequency_order_not_alphabetical")
    first, second = detail["organ_classes"]
    for rule, expected in (("alphabetical", True), ("descending_frequency_total", False)):
        labels = _labels(_table(made, **{"tfl.ae.socpt.sort": {"rule": rule}}))
        assert (labels.index(first) < labels.index(second)) is expected


def test_the_counts_of_events_follow_the_subjects(made):
    subjects = _table(made, **{"tfl.ae.socpt.counts": {"rule": "subjects"}})
    both = _table(made, **{"tfl.ae.socpt.counts": {"rule": "subjects_and_events"}})
    assert _labels(subjects) == _labels(both)
    for (_, plain), (_, more) in zip(subjects.rows, both.rows, strict=True):
        for one, two in zip(plain, more, strict=True):
            subjects_shown, events = two.rsplit(" ", 1)
            assert subjects_shown == one and int(events) >= int(one.split(" ")[0])


def test_a_sort_by_a_column_the_table_has_not_cannot_be_calculated(made):
    from specfirst.gen.reference import CannotCalculate

    with pytest.raises(CannotCalculate):
        _table(made, **{"tfl.ae.socpt.sort": {"rule": "soc_alpha_pt_descending_in_column",
                                              "column": "No such arm"}})


def test_p2_fails_on_a_changed_cell(made):
    design, view, _, tables, arms = made
    found = reference_socpt.table(tables, view, [verify.reference.Arm(
        arm["code"], arm["dose"], tuple(arm["names"])) for arm in arms])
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
