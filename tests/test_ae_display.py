"""Invented AE displays for per-arm intervals and pooled term order (#71, #72)."""

from copy import deepcopy

import pytest

from specfirst.ae.display import decorate


@pytest.fixture
def example():
    """A and B are in arm 1, C and D in arm 2. A has Z twice, B has Alpha.

    C and D each have Z. B has another term in a rarer SOC that sorts first.
    The ARD carries distinct subjects. No sort or interval parses the printed text.
    """
    columns = [{"id": "c1", "label": "First"}, {"id": "c2", "label": "Second"}]
    rows, ard = [], {}

    def add(label, counts, soc=None, pt=None):
        number = len(rows) + 1
        row = {"id": f"r{number}", "label": label, "cells": []}
        if number == 1:
            row["section"] = "@header"
        if pt:
            row["indent"] = 1
        for column, count in zip(columns, counts, strict=True):
            arm = column["id"]
            ref = f"ard:{number}/{arm}"
            ard[ref] = {"id": ref, "method_id": "count.subjects", "raw_value": count,
                        "group1_groupingId": "treatment", "group1_groupId": arm}
            if soc:
                ard[ref]["group2_groupValue"] = soc
            if pt:
                ard[ref]["group3_groupValue"] = pt
            row["cells"].append({"id": f"cell:{number}/{arm}", "column": arm,
                                 "text": str(count), "ard": [ref]})
        rows.append(row)

    add("", (2, 2))
    add("Any", (2, 2))
    add("S", (2, 2), "S")
    add("Alpha", (1, 0), "S", "Alpha")
    add("Z", (1, 2), "S", "Z")
    add("A", (1, 0), "A")
    add("Other", (1, 0), "A", "Other")
    return {"schema": "specfirst/grid@0", "columns": columns, "rows": rows}, ard


def test_exact_per_arm_limits_and_source_refs(example):
    grid, ard = example
    before = deepcopy(example)
    view = decorate(grid, ard, confidence=0.95)
    assert example == before
    assert view["schema"] == "specfirst/ae-view@0"
    assert "interval" not in view["rows"][0]["cells"][0]
    one, zero = [c["interval"] for c in view["rows"][3]["cells"]]
    both = view["rows"][4]["cells"][1]["interval"]
    assert one["text"] == "(1.3, 98.7)"
    assert one["lower"] == pytest.approx(1 - 0.975**0.5)
    assert one["upper"] == pytest.approx(0.975**0.5)
    assert zero["text"] == "(0.0, 84.2)" and zero["lower"] == 0
    assert both["text"] == "(15.8, 100.0)" and both["upper"] == 1
    assert zero["ard"] == ["ard:4/c2", "ard:1/c2"]
    assert both["confidence"] == 0.95


def test_empty_arm_is_not_zero_incidence(example):
    grid, ard = example
    for row in ard.values():
        if row["group1_groupId"] == "c2":
            row["raw_value"] = 0
    view = decorate(grid, ard, confidence=0.90)
    assert all(row["cells"][1]["interval"] is None for row in view["rows"][1:])
    assert view["rows"][1]["cells"][0]["interval"]["text"] == "(22.4, 100.0)"


def test_hidden_total_and_alphabetical_socs(example):
    grid, ard = example
    before = deepcopy(example)
    view = decorate(grid, ard, confidence=0.95, pooled_pt=True)
    assert example == before
    assert view["columns"] == grid["columns"]
    assert [r["label"] for r in view["rows"]] == ["", "Any", "A", "Other", "S", "Z", "Alpha"]
    z = view["rows"][5]
    assert z["id"] == "r5"
    assert z["pooled"] == {"n": 3, "ard": ["ard:5/c1", "ard:5/c2"]}
    assert z["cells"][1]["interval"]["ard"] == ["ard:5/c2", "ard:1/c2"]


def test_term_collation_applies_only_after_frequency(example):
    grid, ard = example
    grid["rows"][3]["label"] = "alpha"
    for arm in ("c1", "c2"):
        ard[f"ard:4/{arm}"]["group3_groupValue"] = "alpha"
    ard["ard:5/c2"]["raw_value"] = 0
    folded = decorate(grid, ard, pooled_pt=True)
    raw = decorate(grid, ard, pooled_pt=True, tie_break="raw")
    assert folded["rows"][-1]["label"] == "Z"
    assert raw["rows"][-1]["label"] == "alpha"


@pytest.mark.parametrize("kw", [{"confidence": bad} for bad in (0, 1, "95", float("nan"))] +
                         [{"tie_break": "unspecified"}, {"pooled_pt": "no"}])
def test_invalid_options(example, kw):
    with pytest.raises(ValueError):
        decorate(*example, **kw)


@pytest.mark.parametrize("bad", [-1, 3, None, True, 0.5])
def test_reject_invalid_numerator(example, bad):
    grid, ard = example
    ard["ard:4/c1"]["raw_value"] = bad
    with pytest.raises(ValueError):
        decorate(grid, ard, confidence=0.95)


def test_reject_record_count_in_place_of_people(example):
    grid, ard = example
    ard["ard:4/c1"]["method_id"] = "count.records"
    with pytest.raises(ValueError):
        decorate(grid, ard, pooled_pt=True)


def test_reject_mismatched_arms_and_missing_cells(example):
    grid, ard = example
    ard["ard:4/c1"]["group1_groupId"] = "c2"
    with pytest.raises(ValueError):
        decorate(grid, ard, confidence=0.95)
    grid["rows"][3]["cells"].pop()
    with pytest.raises(ValueError):
        decorate(grid, ard, pooled_pt=True)


def test_reject_a_total_among_the_pooled_arms(example):
    grid, ard = example
    for item in ard.values():
        if item["group1_groupId"] == "c2":
            item["group1_groupingId"] = "pool"
    with pytest.raises(ValueError, match="total"):
        decorate(grid, ard, pooled_pt=True)


def test_reject_crossed_term_or_parent_references(example):
    grid, ard = example
    ard["ard:5/c2"]["group2_groupValue"] = "A"
    with pytest.raises(ValueError, match="SOC"):
        decorate(grid, ard, pooled_pt=True)


def test_reject_pooled_sort_on_summary_rows(example):
    grid, ard = example
    for item in ard.values():
        item.pop("group2_groupValue", None)
        item.pop("group3_groupValue", None)
    with pytest.raises(ValueError, match="SOC"):
        decorate(grid, ard, pooled_pt=True)


def test_no_options_leave_a_detached_grid(example):
    grid, ard = example
    copy = decorate(grid, ard)
    assert copy == grid
    assert copy["rows"][1]["cells"] is not grid["rows"][1]["cells"]
