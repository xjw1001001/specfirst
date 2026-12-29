"""Signed calendar windows on invented subjects and dates."""

from copy import deepcopy
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run_panel
from specfirst.ae.view import mask, required

ROOT = Path(__file__).resolve().parents[1]


def _days(op, value):
    return {"column": "END", "days_since": "START", "op": op, "value": value}


@pytest.mark.parametrize(
    "op, expected",
    [
        ("eq", [False, True, False]),
        ("ne", [True, False, True]),
        ("lt", [True, False, False]),
        ("le", [True, True, False]),
        ("gt", [False, False, True]),
        ("ge", [False, True, True]),
    ],
)
def test_comparison_uses_signed_days_and_requires_both_dates(op, expected):
    # Differences are -2, -1, +1 and four incomplete pairs.
    frame = pd.DataFrame(
        {
            "END": [
                date(2024, 2, 28),
                "2024-02-29",
                datetime(2024, 3, 2),
                None,
                "  ",
                "2024-03-02",
                "2024-03-02",
            ],
            "START": [pd.Timestamp("2024-03-01")] * 5 + [pd.NaT, pd.NA],
        },
        index=[2, 2, 0, 3, 4, 1, 1],
    )
    expr = _days(op, -1)
    assert required(expr) == {"END", "START"}
    result = mask(frame, expr)
    pd.testing.assert_series_equal(result, pd.Series(expected + [False] * 4, index=frame.index))


def test_missing_dependency_reported_even_for_empty_input():
    frame = pd.DataFrame({"END": []})
    with pytest.raises(ViewError, match="Missing columns: START"):
        mask(frame, _days("le", 30))
    assert mask(frame.assign(START=[]), _days("le", 30)).empty


@pytest.mark.parametrize(
    "bad",
    [
        "2024",
        "2024-02",
        "2024-02-30",
        "02/03/2024",
        "20240203",
        "2024-W01-1",
        "2024-02-03T00:00:00",
        datetime(2024, 2, 3, 0, 1),
        datetime(2024, 2, 3, tzinfo=UTC),
        pd.Timestamp("2024-02-03 00:00:00.000000001"),
        12345,
        True,
    ],
)
@pytest.mark.parametrize("column", ["START", "END"])
def test_invalid_dates_fail_even_without_a_pair_and_never_leak_values(column, bad):
    frame = pd.DataFrame({"START": ["2024-02-01", None], "END": ["2024-02-02", None]})
    frame[column] = pd.Series(["2024-02-01", bad], dtype=object)
    with pytest.raises(ViewError, match=column) as error:
        mask(frame, _days("ne", 0))
    assert str(bad) not in str(error.value)


@pytest.mark.parametrize(
    "changes",
    [
        {"value": "7"},
        {"value": 7.0},
        {"value": True},
        {"value": None},
        {"days_since": " "},
        {"other": "START"},
        {"op": "in"},
        {"op": "missing"},
    ],
)
def test_days_since_requires_one_date_column_and_integer_threshold(changes):
    with pytest.raises(ViewError):
        required({**_days("eq", 7), **changes})


@pytest.mark.parametrize("version", [4, 5])
def test_panel_uses_explicit_bounds_without_changing_the_population(version):
    sl = pd.DataFrame(
        {
            "STUDYID": "X",
            "USUBJID": list("abcdefg"),
            "SEQ": 1,
            "SAFE": [1] * 6 + [0],
            "START": pd.to_datetime(["2024-02-29"] * 7),
            "END": [
                "2024-02-28",
                "2024-02-29",
                "2024-03-01",
                "2024-03-30",
                "2024-03-31",
                None,
                "2024-03-15",
            ],
        }
    )
    eligible = {"column": "SAFE", "op": "eq", "value": 1}
    spec = {
        "population": eligible,
        "groups": [{"id": "all", "label": "Overall", "where": eligible}],
        "columns": ["all"],
        "sources": {"ADSL": {"sequence": "SEQ"}},
        "summary": [
            {"id": "before", "source": "ADSL", "where": _days("lt", 0)},
            {"id": "within", "source": "ADSL", "where": {"all": [_days("ge", 0), _days("le", 30)]}},
            {"id": "after", "source": "ADSL", "where": _days("gt", 30)},
        ],
    }
    before = deepcopy((sl, spec))
    panel = run_panel(ROOT, sl, {"ADSL": sl}, spec, version=version)
    rows = panel.grid["rows"][1:]
    assert [(r["id"], r["cells"][0]["n"], r["cells"][0]["N"]) for r in rows] == [
        ("before", 1, 6),
        ("within", 3, 6),
        ("after", 1, 6),
    ]
    pd.testing.assert_frame_equal(sl, before[0])
    assert panel.spec == spec == before[1]
