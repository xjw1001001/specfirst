"""Panel projections over invented, partly overlapping analysis sets."""

from copy import deepcopy
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run_panel

ROOT = Path(__file__).resolve().parents[1]


def yes(column):
    return {"column": column, "op": "eq", "value": 1}


def sample():
    sl = pd.DataFrame({"STUDYID": "X", "USUBJID": list("abcdef"), "KEEP": [1]*5+[0],
                       "L": [1, 1, 0, 0, 0, 0], "R": [0, 1, 1, 0, 0, 0],
                       "Z": [0, 0, 0, 1, 1, 1], "NONE": 0, "COND": [0, 1, 1, 0, 0, 0]})
    ae = pd.DataFrame({"STUDYID": "X", "USUBJID": list("abbcdef"), "AESEQ": range(7),
                       "AESOC": list("PPPQSPP"), "AEDECOD": list("jkkjvkj"),
                       "IN": [1, 1, 1, 0, 1, 1, 1], "TRTEMFL": [0, 1, 1, 1, 1, 1, 1]})
    other = pd.DataFrame({"STUDYID": "X", "USUBJID": list("aaaef"),
                          "SEQ": range(5), "HIGH": [0, 1, 1, 1, 0]})
    spec = {"population": yes("KEEP"), "groups": [
        {"id": "all", "label": "Overall", "members": ["pool", "Z"]},
        {"id": "pool", "label": "Subset", "members": ["L", "R"]},
        *({"id": x, "label": x, "where": yes(x)} for x in ["L", "R", "Z", "NONE"])],
        "columns": ["R", "NONE", "L", "pool", "all"],
        "format": {"digits": 0, "zero": "percent"},
        "sources": {"ADAE": {"window": yes("IN")}, "OTHER": {"sequence": "SEQ"}},
        "summary": [
            {"id": "x", "label": "Marked", "source": "OTHER", "where": yes("HIGH")},
            {"id": "y", "measure": "subjects_events", "section_label": "Episode",
             "subject_where": yes("COND"), "where": yes("TRTEMFL")},
            {"id": "z", "measure": "subjects_events"}]}
    return sl, {"ADAE": ae, "OTHER": other}, spec


@pytest.mark.parametrize("version", [4, 5])
def test_distinct_pools_and_nested_totals(version):
    sl, sources, spec = sample()
    before = deepcopy((sl, sources, spec))
    panel = run_panel(ROOT, sl, sources, spec, version=version)
    grid = panel.grid
    assert [c["id"] for c in grid["columns"]] == spec["columns"]
    rows = grid["rows"]
    assert [[c["text"] for c in r["cells"]] for r in rows] == [
        ["(N=2)", "(N=0)", "(N=2)", "(N=3)", "(N=5)"],
        ["0 (0)", "0", "1 (50)", "1 (33)", "2 (40)"],
        ["1 (50) 2", "0 0", "1 (50) 2", "1 (33) 2", "1 (20) 2"],
        ["1 (50) 2", "0 0", "2 (100) 3", "2 (67) 3", "4 (80) 5"]]
    assert rows[2]["section_label"] == "Episode"
    assert [r["id"] for r in rows[1:]] == ["x", "y", "z"]
    assert len(panel.reports) == 8
    for r in rows:
        for c in r["cells"]:
            records = [panel.ard[key] for key in c["ard"]]
            for rec in records:
                report = panel.reports[rec["build_id"]]
                raw = report.build.ard[rec["source_id"]]
                assert raw["raw_value"] == rec["raw_value"]
                assert "build_id" not in raw
            if r is rows[2]:
                assert {t["method_id"] for t in records} >= {"count.subjects", "count.records"}
                assert sum(t["method_id"] == "count.subjects" for t in records) == 2
    pd.testing.assert_frame_equal(before[0], sl)
    for name in sources:
        pd.testing.assert_frame_equal(before[1][name], sources[name])
    assert spec == before[2]


def hierarchy():
    sl, sources, spec = sample()
    del spec["summary"], spec["sources"]["OTHER"]
    spec["soc_pt"] = {"levels_from": "pool", "show_any": False}
    return sl, sources, spec


def test_scope_controls_membership_of_rows_only():
    sl, sources, spec = hierarchy()
    panel = run_panel(ROOT, sl, sources, spec)
    rows = panel.grid["rows"]
    assert [r["label"] for r in rows] == ["", "P", "j", "k"]
    assert [r.get("indent", 0) for r in rows] == [0, 0, 1, 1]
    assert [c["text"] for c in rows[-1]["cells"]] == [
        "1 (50)", "0", "1 (50)", "1 (33)", "2 (40)"]
    assert [r["label"] for r in panel.grid["excluded"]] == ["S", "v"]
    spec["soc_pt"] = {}
    rows = run_panel(ROOT, sl, sources, spec).grid["rows"]
    assert [r["label"] for r in rows[2:]] == ["P", "j", "k", "S", "v"]
    assert rows[1]["cells"][-1]["text"] == "4 (80)"
    assert rows[1]["label"] == "Any event"


def test_unrestricted_window_keeps_neutral_title_unless_overridden():
    sl, sources, spec = hierarchy()
    spec["soc_pt"] = {"any_label": "All reported episodes"}
    del spec["sources"]
    result = run_panel(ROOT, sl, sources, spec)
    row = result.grid["rows"][1]
    assert row["label"] == "All reported episodes"
    assert row["cells"][-1]["text"] == "5 (100)"
    assert all(report.grids["soc_pt"]["rows"][1]["label"] != row["label"]
               for report in result.reports.values())


@pytest.mark.parametrize("mutate", [
    lambda s: s.update(extra=True), lambda s: s.update(summary=[]),
    lambda s: s.update(soc_pt={}), lambda s: s["summary"][0].update(measure="unknown"),
    lambda s: s["summary"][0].update(id="y"), lambda s: s["summary"][0].update(native="X"),
    lambda s: s["summary"][0].update(where=yes("NO_FIELD")),
    lambda s: s["summary"][0].update(subject_where=yes("BAD")),
    lambda s: s["sources"].update(OTHER={}), lambda s: s["sources"].update(UNUSED={}),
    lambda s: s["sources"]["ADAE"].update(unknown=True),
])
def test_incomplete_or_ambiguous_panel_fails_closed(mutate):
    sl, sources, spec = sample()
    mutate(spec)
    with pytest.raises(ViewError):
        run_panel(ROOT, sl, sources, spec)


def test_reject_bad_event_identity_before_selection():
    sl, sources, spec = sample()
    frame = sources["OTHER"]
    sources["OTHER"] = pd.concat([frame, frame.tail(1)])
    with pytest.raises(ViewError, match=r"OTHER\.SEQ.*duplicate"):
        run_panel(ROOT, sl, sources, spec)


@pytest.mark.parametrize("options", [
    {"show_any": 1}, {"levels_from": "Z"}, {"pt_by": "R"}, {"levels_from": None},
    {"any_label": " "}, {"any_label": "Any", "show_any": False}])
def test_unknown_scope_or_unsupported_options(options):
    sl, sources, spec = hierarchy()
    spec["soc_pt"] = options
    with pytest.raises(ViewError):
        run_panel(ROOT, sl, sources, spec)
