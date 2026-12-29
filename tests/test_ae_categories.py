"""Integration of computed levels with existing panel counts and references."""

from copy import deepcopy
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run, run_panel

ROOT = Path(__file__).resolve().parents[1]


def selected(name, value):
    return {"column": name, "op": "eq", "value": value}


def panel():
    sl = pd.DataFrame(dict(STUDYID="F", USUBJID=list("abcde"), ARM=list("AABBA"),
                           OK=[1, 1, 1, 1, 0], END=[1, 0, 1, 1, 1], KEY=1))
    spec = {"population": selected("OK", 1),
            "groups": [{"id": "left", "label": "First", "where": selected("ARM", "A")},
                       {"id": "right", "label": "Next", "where": selected("ARM", "B")},
                       {"id": "both", "label": "All", "members": ["left", "right"]}],
            "columns": ["both", "left", "right"], "format": {"zero": "percent"},
            "sources": {"ADAE": {"window": selected("IN", 1)}},
            "categories": {"any_label": "Any mapped", "order": "frequency",
                           "label_case": "title",
                           "dictionary": {"dataset": "CODE", "column": "TERM", "key": "ITEM",
                                          "category": "CLASS", "normalize": "strip_upper",
                                          "rules": [{"column": "DETAIL", "contains": "plus",
                                                     "where": selected("HIGH", 1)}]}},
            "captions": {"titles": ["By group"], "subtitle": "Overview", "draft": "Review",
                         "population": "Eligible (N={N})",
                         "footnotes": ["{terms} entries and {categories} groups"]}}
    events = pd.DataFrame(dict(STUDYID="F", USUBJID=list("aaabccde"), AESEQ=range(8),
                               IN=[1]*6+[0, 1], HIGH=[0, 0, 1, 0, 1, 0, 1, 1],
                               TERM=[" k", "K", "l", "j", "K", "y", "X", "x"]))
    code = pd.DataFrame(dict(ITEM=["K", "K", "J", "L", "X"], CLASS=["Z", "W", "Z", "A", "P"],
                             DETAIL=["", "plus", "", "", ""]))
    return sl, {"ADAE": events, "CODE": code}, spec


@pytest.mark.parametrize("version", [4, 5])
def test_overlapping_levels_and_displayed_columns(version):
    sl, data, spec = panel()
    before = deepcopy(spec)
    result = run_panel(ROOT, sl, data, spec, version=version)
    assert spec == before
    rows = result.grid["rows"]
    assert [r["label"] for r in rows[1:]] == ["Any mapped", "Z", "A", "W"]
    assert [r["cells"][0]["n"] for r in rows[1:]] == [3, 3, 1, 1]
    assert [r["cells"][1]["n"] for r in rows[1:]] == [2, 2, 1, 0]
    assert rows[2]["indent"] == 1
    assert rows[2]["rank_source"]["n"] == 3
    audit = result.grid["category_audit"]
    assert audit["matched"] == 5 and audit["unmatched"] == 1
    assert audit["suppressed"] == ["P"]
    assert result.grid["population"] == "Eligible (N=4)"
    assert result.grid["footnotes"] == ["4 entries and 4 groups"]
    assert all(ref in result.ard for r in rows for c in r["cells"] for ref in c["ard"])
    assert result.grid == run_panel(ROOT, sl, {k: v.iloc[::-1] for k, v in data.items()},
                                    spec, version=version).grid


def reasons():
    sl, _, spec = panel()
    spec.pop("captions")
    spec["format"]["percent_sign"] = True
    spec["summary"] = [{"id": "end", "label": "Ended", "source": "ADSL",
                        "where": selected("END", 1)}]
    spec["sources"] = {"ADSL": {"sequence": "KEY"}, "WHY": {"sequence": "SEQ"}}
    spec["categories"] = {"source": "WHY", "column": "DESC", "require_one": True,
                          "subject_where": selected("END", 1), "heading": "By reason"}
    df = pd.DataFrame(dict(STUDYID="F", USUBJID=list("acde"), SEQ=1, DESC=["B", "A", "B", "C"]))
    return sl, {"ADSL": sl, "WHY": df}, spec


@pytest.mark.parametrize("version", [4, 5])
def test_source_categories_and_section(version):
    sl, data, spec = reasons()
    result = run_panel(ROOT, sl, data, spec, version=version)
    rows = result.grid["rows"]
    assert [r["label"] for r in rows[1:]] == ["Ended", "By reason", "A", "B"]
    assert all(c["text"] == "" and c["ard"] == [] for c in rows[2]["cells"])
    assert [r["cells"][0]["n"] for r in rows[3:]] == [1, 2]
    assert rows[4]["cells"][2]["text"] == "1 (50.0%)"
    assert rows[4]["indent"] == 1


@pytest.mark.parametrize("bad", ["missing", "many", "blank", "orphan", "duplicate", "sequence"])
def test_fail_closed_for_incomplete_or_ambiguous_classification(bad):
    sl, data, spec = reasons()
    df = data["WHY"]
    if bad == "missing":
        data["WHY"] = df.iloc[1:]
    elif bad == "many":
        df.loc[4] = ["F", "a", 2, "B"]
    elif bad == "blank":
        df.loc[0, "DESC"] = "  "
    elif bad == "orphan":
        df.loc[4] = ["F", "x", 2, "A"]
    elif bad == "duplicate":
        df.loc[4] = df.iloc[0]
    else:
        del spec["sources"]["WHY"]["sequence"]
    with pytest.raises(ViewError):
        run_panel(ROOT, sl, data, spec)


def test_no_hits_and_empty_overall():
    sl, data, spec = panel()
    data["ADAE"]["IN"] = 0
    rows = run_panel(ROOT, sl, data, spec).grid["rows"]
    assert len(rows) == 2 and rows[1]["cells"][0]["n"] == 0
    del spec["categories"]["any_label"]
    assert len(run_panel(ROOT, sl, data, spec).grid["rows"]) == 1


@pytest.mark.parametrize("bad", [
    {"order": "other"}, {"heading": ""}, {"label_case": 1}, {"require_one": 1},
    {"unexpected": True}, {"column": "second"}, {"source": "bad"}, {"any_label": None}])
def test_invalid_breakdown(bad):
    sl, data, spec = panel()
    spec["categories"].update(bad)
    with pytest.raises(ViewError):
        run_panel(ROOT, sl, data, spec)


def test_caption_fields_use_bound_population():
    sl, data, _ = panel()
    spec = {"view": {"population": selected("OK", 1), "window": selected("IN", 1),
                     "treatment": "ARM", "arms": [{"label": x, "value": x} for x in "AB"]},
            "summary": [{"id": "a", "native": "ANY"}],
            "captions": {"summary": {"subtitle": "Test arm", "population": "N={N}",
                                     "draft": "Under review"}}}
    out = run(ROOT, sl, data["ADAE"], spec)
    assert out.grids["summary"]["population"] == "N=4"
    assert out.spec["captions"]["summary"]["population"] == "N={N}"
    assert "population" not in out.build.grids[out.grids["summary"]["output_id"]]
    spec["captions"]["summary"]["population"] = "{N.__class__}"
    with pytest.raises(ViewError):
        run(ROOT, sl, data["ADAE"], spec)
