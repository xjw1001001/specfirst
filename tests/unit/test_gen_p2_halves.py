"""P2 at an exact half (ADR-048, amendment of gen-2c): a statistic whose exact value lies on
a half at its shown decimals may be a double just across it, so the engines print the other
neighbour than the hand calculation does. The registry's rounding stays as it is (SME-26,
the owner's answer A): P2 accepts the neighbour the engines printed when, and only when, it
is the other neighbour of an exact half, decided on the hand calculation's fractions. Each
cell so accepted is named with the proof `half_in_floating_error`, as `grid.half_problem`
names the pilot's four, and counted. The plants (rule R5): kit 5's mean and kit 8's first
quartile are accepted; a cell whose exact value is not a half, printed as the farther
neighbour, is refused; a value a whole unit off at a half is refused.
"""

from __future__ import annotations

from fractions import Fraction

import pytest

from specfirst.gen import reference, verify
from specfirst.gen import reference_demog as demog
from specfirst.machine import methods

AWAY = "half_away_from_zero"


def test_on_a_half_is_decided_on_the_fraction():
    assert demog.on_half(Fraction(-31, 80), 3)          # -0.3875
    assert demog.on_half(Fraction(431, 20), 1)          # 21.55
    assert not demog.on_half(Fraction(-3881, 10000), 3)  # -0.3881
    assert not demog.on_half(Fraction(-31, 80), 4)
    # The doubles behind the two halves are not on them: only the fraction decides.
    assert not demog.on_half(Fraction(repr(-0.38749999999999957)), 3)
    assert not demog.on_half(Fraction(repr(21.549999999999997)), 1)


def test_the_other_side_of_a_half_is_its_other_neighbour_and_nothing_else_changes():
    assert demog.shown(Fraction(-31, 80), 3, AWAY) == "- 0.388"
    assert demog.shown(Fraction(431, 20), 1, AWAY) == "21.6"
    with demog.other_side_of_halves():
        assert demog.shown(Fraction(-31, 80), 3, AWAY) == "- 0.387"
        assert demog.shown(Fraction(431, 20), 1, AWAY) == "21.5"
        assert demog.shown(Fraction(-1, 20), 1, AWAY) == " 0.0"   # a zero has no sign
        assert demog.shown(Fraction(5, 8), 2, "half_even") == " 0.63"
        assert demog.shown(Fraction(-3881, 10000), 3, AWAY) == "- 0.388"
        assert demog.shown(Fraction(309, 10), 1, AWAY) == "30.9"
        assert demog.sqrt_shown(Fraction(1, 4) ** 2 * Fraction(1, 100), 2, AWAY) == " 0.02"
    assert demog.shown(Fraction(-1, 20), 1, AWAY) == "- 0.1"
    assert demog.sqrt_shown(Fraction(1, 4) ** 2 * Fraction(1, 100), 2, AWAY) == " 0.03"


def test_the_engines_print_the_other_neighbour_of_the_two_halves_of_gen_2c():
    """What made kits 5 and 8 fail P2: the house's rounding of the engines' doubles."""
    assert methods.round_half_away(-0.38749999999999957, 3) == "-0.387"
    assert methods.round_half_away(21.549999999999997, 1) == "21.5"


def _view(rows):
    return {"columns": ["Placebo"], "rows": [[label, [text]] for label, text in rows]}


def _accepted(grid, ours, other):
    halves: list[str] = []
    found = verify.half_differences(_view(grid), _view(ours), _view(other), halves)
    return found, halves


def test_kit_5s_mean_and_kit_8s_first_quartile_are_accepted():
    mean = f"{demog.shown(Fraction(-31, 80), 3, AWAY)} ( 1.0396)"
    quartiles = (f"{demog.shown(Fraction(431, 20), 1, AWAY)}, "
                 f"{demog.shown(Fraction(309, 10), 1, AWAY)}")
    with demog.other_side_of_halves():
        mean_other = f"{demog.shown(Fraction(-31, 80), 3, AWAY)} ( 1.0396)"
        quartiles_other = (f"{demog.shown(Fraction(431, 20), 1, AWAY)}, "
                           f"{demog.shown(Fraction(309, 10), 1, AWAY)}")
    found, halves = _accepted([("Mean (SD)", "- 0.387 ( 1.0396)"), ("Q1, Q3", "21.5, 30.9")],
                              [("Mean (SD)", mean), ("Q1, Q3", quartiles)],
                              [("Mean (SD)", mean_other), ("Q1, Q3", quartiles_other)])
    assert found == []
    assert len(halves) == 2 and all(verify.HALF_PROOF in line for line in halves)
    assert "- 0.387" in halves[0] and "- 0.388" in halves[0]


def test_the_farther_neighbour_of_a_value_that_is_not_a_half_is_refused():
    exact = Fraction(-3881, 10000)
    ours = demog.shown(exact, 3, AWAY)
    with demog.other_side_of_halves():
        other = demog.shown(exact, 3, AWAY)
    found, halves = _accepted([("Mean", "- 0.389")], [("Mean", ours)], [("Mean", other)])
    assert len(found) == 1 and halves == []


@pytest.mark.parametrize("printed", ["- 0.386", "- 0.389", "- 0.3875", "0.387"])
def test_a_value_a_whole_unit_off_at_a_half_or_otherwise_changed_is_refused(printed):
    exact = Fraction(-31, 80)
    ours = demog.shown(exact, 3, AWAY)
    with demog.other_side_of_halves():
        other = demog.shown(exact, 3, AWAY)
    found, halves = _accepted([("Mean", printed)], [("Mean", ours)], [("Mean", other)])
    assert len(found) == 1 and halves == []


def test_a_half_across_and_another_number_wrong_in_one_cell_is_refused():
    ours = (f"{demog.shown(Fraction(431, 20), 1, AWAY)}, "
            f"{demog.shown(Fraction(309, 10), 1, AWAY)}")
    with demog.other_side_of_halves():
        other = (f"{demog.shown(Fraction(431, 20), 1, AWAY)}, "
                 f"{demog.shown(Fraction(309, 10), 1, AWAY)}")
    found, halves = _accepted([("Q1, Q3", "21.5, 31.0")], [("Q1, Q3", ours)],
                              [("Q1, Q3", other)])
    assert len(found) == 1 and halves == []


def test_p2_of_an_output_renders_the_other_side_and_counts_the_cell(monkeypatch):
    """verify.p2_output: the hand calculation again on the other side of its halves, and
    the accepted cell in the list it is given."""
    def reference_of(family, tables, values, arms, design):
        return reference.Table(["Placebo"], ["(N=24)"], [
            ("Mean (SD)", [f"{demog.shown(Fraction(-31, 80), 3, AWAY)} ( 1.0396)"]),
            ("Median", [demog.shown(Fraction(-3881, 10000), 3, AWAY)])])

    monkeypatch.setattr(verify, "reference_of", reference_of)
    grid = {"columns": [{"label": "Placebo"}],
            "rows": [{"label": "", "cells": [{"text": "(N=24)"}]},
                     {"label": "Mean (SD)", "cells": [{"text": "- 0.387 ( 1.0396)"}]},
                     {"label": "Median", "cells": [{"text": "- 0.388"}]}]}
    halves: list[str] = []
    assert verify.p2_output("tfl-vitals-by-visit", {}, {}, [], grid, {}, halves=halves) == []
    assert len(halves) == 1 and "Mean (SD)" in halves[0]
    assert verify.p2_output("tfl-vitals-by-visit", {}, {}, [], grid, {}) == []
    grid["rows"][2]["cells"][0]["text"] = "- 0.389"
    halves = []
    found = verify.p2_output("tfl-vitals-by-visit", {}, {}, [], grid, {}, halves=halves)
    assert len(found) == 1 and "Median" in found[0] and len(halves) == 1
