"""Visible-column ranks in panels with overlapping groups and a nested total."""

from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run_panel

ROOT = Path(__file__).resolve().parents[1]


def sample():
    def yes(field):
        return {"column": field, "op": "eq", "value": 1}

    sl = pd.DataFrame(dict(STUDYID="X", USUBJID=list("abcde"), SAFE=1,
                           A=[1, 1, 0, 0, 0], B=[0, 1, 1, 0, 0], C=[0, 0, 0, 1, 1]))
    ae = pd.DataFrame(dict(STUDYID="X", USUBJID=list("cdebbbeadbce"), AESEQ=range(12),
                           AESOC=["Zeta"] * 7 + ["beta"] * 2 + ["Dose"] * 2 + ["Other"],
                           AEDECOD=["zed"] * 3 + ["alpha", "Beta", "Beta", "omitted"]
                           + ["same"] * 4 + ["outside"]))
    spec = {"population": yes("SAFE"), "groups": [
        *({"id": x, "label": x, "where": yes(x)} for x in "ABC"),
        {"id": "inner", "label": "Union", "members": ["A", "B"]},
        {"id": "all", "label": "Overall", "members": ["inner", "C"]}],
        "columns": ["A", "B", "all", "inner", "C"],
        "soc_pt": {"levels_from": "inner", "show_any": False,
                   "rank_by": {"soc": "Overall", "pt": "Overall"}}}
    return sl, {"ADAE": ae}, spec


@pytest.mark.parametrize("version", [4, 5])
def test_scope_then_rank_by_distinct_subjects_in_nested_total(version):
    sl, data, spec = sample()
    spec["format"] = {"header": "plain", "percent_sign": True}
    panel = run_panel(ROOT, sl, data, spec, version=version)
    rows = panel.grid["rows"]
    # Summing the overlapping columns would incorrectly put Dose before beta.
    assert [r["label"] for r in rows] == [
        "", "Zeta", "zed", "alpha", "Beta", "beta", "same", "Dose", "same"]
    assert [r["label"] for r in panel.grid["excluded"]] == ["Other", "outside", "omitted"]
    assert [c["text"] for c in rows[0]["cells"]] == ["N=2", "N=2", "N=5", "N=3", "N=2"]
    assert [c["text"] for c in rows[1]["cells"]] == [
        "1 (50.0%)", "2 (100.0%)", "4 (80.0%)", "2 (66.7%)", "2 (100.0%)"]
    assert [r["cells"][2]["n"] for r in rows[1:]] == [4, 3, 1, 1, 2, 2, 2, 2]
    for i, row in enumerate(rows[1:], 1):
        cell = row["cells"][2]
        assert cell["id"] == f"cell:panel/r{i}/c2"
        assert set(rows[0]["cells"][2]["ard"]) <= set(cell["ard"])
        counts = [k for k in cell["ard"] if panel.ard[k]["method_id"] == "count.subjects"]
        assert [panel.ard[k]["raw_value"] for k in counts] == [cell["n"], 5]
        assert row["rank_source"] == {"column": "all", "n": cell["n"], "ard": counts[:1]}
    for report in panel.reports.values():
        assert report.grids["soc_pt"]["rows"][2]["label"] == "beta"


@pytest.mark.parametrize(("rank", "labels"), [
    ({"soc": "Overall"}, ["Zeta", "alpha", "Beta", "zed", "Dose", "same", "beta", "same"]),
    ({"pt": "Overall"}, ["beta", "same", "Dose", "same", "Zeta", "zed", "Beta", "alpha"]),
    ({"soc": "B", "pt": "Overall"},
     ["Dose", "same", "Zeta", "zed", "Beta", "alpha", "beta", "same"]),
])
def test_rank_levels_independently_with_overall_row(rank, labels):
    sl, data, spec = sample()
    spec["soc_pt"].update(rank_by=rank, show_any=True, tie_break="raw", any_label="Any")
    rows = run_panel(ROOT, sl, data, spec).grid["rows"]
    assert [r["label"] for r in rows] == ["", "Any", *labels]


def test_hierarchy_aliases_read_original_fields_and_preserve_window():
    sl, data, spec = sample()
    ae = data["ADAE"].rename(columns={"AEDECOD": "TERM"}).assign(CLASS="Observed")
    saved = ae.copy()
    spec["columns"] = ["A", "C"]
    spec["soc_pt"] = {"rank_by": {"pt": "C"}}
    spec["sources"] = {"ADAE": {"aliases": {"AESOC": "CLASS", "AEDECOD": "TERM"},
                                "window": {"column": "AESOC", "op": "eq", "value": "Zeta"}}}
    panel = run_panel(ROOT, sl, {"ADAE": ae}, spec)
    rows = panel.grid["rows"]
    assert [r["label"] for r in rows] == [
        "", "Any event", "Observed", "zed", "omitted", "alpha", "Beta"]
    assert [c["text"] for c in rows[0]["cells"]] == ["(N=2)", "(N=2)"]
    assert [c["text"] for c in rows[2]["cells"]] == ["1 (50.0)", "2 (100.0)"]
    pd.testing.assert_frame_equal(ae, saved)


@pytest.mark.parametrize("aliases", [
    [], None, {"AESEQ": "AESOC"}, {"AESOC": " "}, {"AEDECOD": 1}, {"AESOC": "UNKNOWN"}])
def test_invalid_hierarchy_aliases(aliases):
    sl, data, spec = sample()
    spec["soc_pt"] = {}
    spec["sources"] = {"ADAE": {"aliases": aliases}}
    with pytest.raises(ViewError):
        run_panel(ROOT, sl, data, spec)


def test_no_summary_aliases():
    sl, data, spec = sample()
    del spec["soc_pt"]
    spec["summary"] = [{"id": "x"}]
    spec["sources"] = {"ADAE": {"aliases": {"AESOC": "AEDECOD"}}}
    with pytest.raises(ViewError):
        run_panel(ROOT, sl, data, spec)


@pytest.mark.parametrize("options", [
    {"rank_by": {"soc": "all"}}, {"rank_by": {"pt": "Union"}}, {"rank_by": {}},
    {"rank_by": {"soc": "A"}, "tie_break": "other"}, {"tie_break": "raw"}])
def test_only_visible_labels_can_rank(options):
    sl, data, spec = sample()
    spec["columns"] = ["A", "C", "all"]
    spec["soc_pt"] = options
    with pytest.raises(ViewError):
        run_panel(ROOT, sl, data, spec)
