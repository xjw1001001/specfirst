"""Display a subject percentage and an optional event count from integer inputs."""

import pytest

from specfirst.ae import ViewError
from specfirst.ae.formatting import format_cell, validate_format


def test_round_original_fraction_once():
    assert format_cell(1, 8, {"digits": 0}, 3) == "1 (13) 3"
    assert format_cell(1, 16, {}) == "1 (6.3)"
    assert format_cell(1, 32, {"digits": 2}) == "1 (3.13)"
    assert format_cell(3, 3, {"digits": 3}, 3) == "3 (100.000) 3"
    # Rounding to a tenth first would turn this into a half tie.
    assert format_cell(32, 257, {"digits": 0}) == "32 (12)"


def test_zero_display_follows_count_and_population():
    assert format_cell(0, 9, {}) == "0"
    assert format_cell(0, 9, {"zero": "count"}, 0) == "0 0"
    assert format_cell(0, 9, {"zero": "percent"}) == "0 (0.0)"
    assert format_cell(0, 9, {"zero": "percent", "digits": 0}, 0) == "0 (0) 0"
    assert format_cell(0, 0, {"zero": "percent"}, 0) == "0 0"
    assert format_cell(1, 401, {"digits": 0}) == "1 (0)"


@pytest.mark.parametrize("fmt", [
    None, [], {"decimals": 1}, {"digits": -1}, {"digits": 4}, {"digits": True},
    {"digits": 1.0}, {"zero": "omit"}, {"zero": []},
])
def test_invalid_format(fmt):
    with pytest.raises(ViewError):
        validate_format(fmt)
    with pytest.raises(ViewError):
        format_cell(0, 0, fmt)


@pytest.mark.parametrize("n,total,events", [
    (-1, 2, None), (1, -1, None), (2, 1, 3), (1, 0, None), (True, 2, None),
    (0, False, None), (1, 2, True), (1.0, 2, None), (1, 2, 1.5), (2, 2, 1),
    (0, 2, -1), (0, 2, 1),
])
def test_invalid_counts(n, total, events):
    with pytest.raises(ViewError):
        format_cell(n, total, {}, events)
