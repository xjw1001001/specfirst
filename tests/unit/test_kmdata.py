"""specfirst.machine.kmdata: curve data compared per group and time as multisets (issue #32).

The issue's example: at day 28 one subject has an event and another is
censored. A reference that lists the censored row first is the same curve; a
curve that counts the censored record as an event is not (rule R5: the
comparison is seen to fail on the planted defect).
"""

from __future__ import annotations

import math

import pytest

from specfirst.machine import kmdata, methods

TIME = [10, 28, 28, 35, 40, 40, 52]
CENSOR = [0, 0, 1, 0, 1, 0, 1]


def curve(time=TIME, censor=CENSOR, group="A"):
    return kmdata.rows(methods.km_curve(time, censor), group)


def test_the_censored_row_of_a_tied_time_first_is_the_same_curve():
    ours = curve()
    at_28 = [i for i, row in enumerate(ours) if row["time"] == 28]
    assert [ours[i]["mark"] for i in at_28] == ["event", "censored"]
    swapped = list(ours)
    swapped[at_28[0]], swapped[at_28[1]] = swapped[at_28[1]], swapped[at_28[0]]
    assert kmdata.problems(ours, swapped) == []
    assert kmdata.problems(ours, list(reversed(ours))) == []


def test_a_censored_record_counted_as_an_event_is_seen():
    planted = curve(censor=[0, 0, 0, 0, 1, 0, 1])
    found = kmdata.problems(curve(), planted)
    assert found and found[0].startswith("group 'A', time 28")


def test_a_row_moved_to_another_time_is_seen():
    moved = [dict(row, time=27) if row["time"] == 28 and row["mark"] == "censored" else row
             for row in curve()]
    found = kmdata.problems(curve(), moved)
    assert [line.split(":")[0] for line in found] == ["group 'A', time 27",
                                                      "group 'A', time 28"]


def test_numbers_within_the_tolerance_and_missing_values():
    ours = curve()
    close = [dict(row, s=row["s"] * (1 + 1e-12)) for row in ours]
    assert kmdata.problems(ours, close) == []
    far = [dict(row, s=row["s"] * (1 + 1e-6)) if row["time"] == 35 else row for row in ours]
    assert kmdata.problems(ours, far)
    zero = curve(time=[1, 2], censor=[0, 0])
    assert zero[-1]["s"] == 0.0
    nan = [dict(row, s=math.nan) for row in zero]
    none = [dict(row, s=None) for row in zero]
    assert kmdata.problems(nan, none) == []
    assert kmdata.problems(zero, none)


def test_groups_are_compared_apart():
    both = curve(group="A") + curve(group="B")
    assert kmdata.problems(both, curve(group="B") + curve(group="A")) == []
    assert kmdata.problems(both, curve(group="A") + curve(group="C"))
    assert kmdata.problems(both, curve(group="A"))  # a group the reference does not have


def test_an_unknown_mark_is_an_error():
    with pytest.raises(ValueError, match="mark"):
        kmdata.problems([{"time": 1, "mark": "death", "count": 1, "s": 0.5, "n": 2}], [])
