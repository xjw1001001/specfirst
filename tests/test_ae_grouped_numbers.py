"""Display options for aggregate counts. All records are invented."""

from fractions import Fraction
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run
from specfirst.ae.formatting import format_cell, format_header, format_number, validate_format


def test_separators_and_rounding():
    fmt = {"thousands": True, "percent_sign": True}
    assert format_number(Fraction(19999, 20), 1, fmt) == "1,000.0"
    assert format_number(Fraction(5, 2), 0, {}) == "3"
    assert format_cell(1000, 2000, fmt, 45000) == "1,000 (50.0%) 45,000"
    assert format_header(12345, fmt) == "(N=12,345)"
    assert format_header(1000000, {"thousands": True, "header": "plain"}) == "N=1,000,000"
    assert format_cell(1000, 2000, {}, 2000) == "1000 (50.0) 2000"
    with pytest.raises(ViewError):
        validate_format({"thousands": 1})


def test_group_events_in_display_only():
    root = Path(__file__).resolve().parents[1]
    sl = pd.DataFrame(dict(STUDYID="F", USUBJID=["a", "b"], ARM=["a", "b"], OK=1))
    ae = pd.DataFrame(dict(STUDYID="F", USUBJID="b", AESEQ=range(1034), YES=1))
    spec = {"view": {"population": {"column": "OK", "op": "eq", "value": 1},
                     "arms": [{"label": x, "value": x} for x in ("a", "b")],
                     "treatment": "ARM", "window": {"column": "YES", "op": "present"}},
            "format": {"thousands": True}, "summary": [{"id": "e", "measure": "events"}]}
    out = run(root, sl, ae, spec)
    grid = out.grids["summary"]
    cell = grid["rows"][1]["cells"][1]
    assert cell["text"] == "1,034"
    assert out.build.ard[cell["ard"][0]]["raw_value"] == 1034
    assert out.build.grids[grid["output_id"]]["rows"][1]["cells"][1]["text"] == "1034"
