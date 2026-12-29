"""Single-header safety displays on fictional input, across both houses."""

from copy import deepcopy
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run

ROOT = Path(__file__).resolve().parents[1]


def case():
    sl = pd.DataFrame(dict(STUDYID="F", USUBJID=list("abcd"), ARM=list("XXYY"), OK=1))
    ae = pd.DataFrame(dict(STUDYID="F", USUBJID=list("baaccd"), AESEQ=range(6),
                           KEEP=[1]*5+[0], MARK=[1, 0, 0, 0, 1, 1],
                           AESOC=["Gamma", "Alpha", "Alpha", "Gamma", "Alpha", "Other"],
                           AEDECOD=["Plum", "Pear", "Pear", "Plum", "Fig", "Banana"]))
    obs = {"column": "KEEP", "op": "eq", "value": 1}
    spec = {
        "view": {"population": {**obs, "column": "OK"}, "window": obs,
                 "treatment": "ARM", "arms": [{"value": x, "label": x} for x in "XY"]},
        "summary": [{"id": "all", "label": "Any", "native": "ANY"},
                    {"id": "mark", "label": "Marked", "where": {**obs, "column": "MARK"}}],
        "soc_pt": {"show_any": False},
        "format": {"digits": 0, "percent_sign": True},
        "table": {"id": "X-7", "label_limits": {"soc": 3, "pt": 3},
                  "captions": {"titles": ["Samples"], "population": "Eligible {N}",
                               "stub": "Class", "footnotes": ["Once per row."]}},
    }
    return sl, ae, spec


@pytest.mark.parametrize("version", [4, 5])
def test_one_grid_retains_all_source_evidence(version):
    sl, ae, spec = case()
    saved = deepcopy(spec)
    report = run(ROOT, sl, ae, spec, version=version)
    grid = report.table
    assert grid["output_id"] == "X-7" and grid["population"] == "Eligible 4"
    assert spec == saved
    rows = grid["rows"]
    assert [r["label"] for r in rows] == ["", "Any", "Marked", "Alp", "Fig", "Pea", "Gam", "Plu"]
    assert [r["role"] for r in rows] == [
        "header", "summary", "summary", "soc", "pt", "pt", "soc", "pt"]
    assert rows[4]["parent"] == rows[3]["id"]
    assert rows[-1]["parent"] == rows[-2]["id"]
    assert rows[3]["source_label"] == "Alpha" and rows[5]["source_label"] == "Pear"
    assert rows[1]["request"] == "all"
    refs = set()
    for j, h in enumerate(rows[0]["cells"]):
        assert h["text"] == "(N=2)"
        assert len(h["ard"]) == 2
        assert h["ard"] == [src["rows"][0]["cells"][j]["ard"][0] for src in report.grids.values()]
        assert [report.build.ard[k]["raw_value"] for k in h["ard"]] == [2, 2]
    for row in rows:
        for c in row["cells"]:
            assert c["id"].startswith("cell:X-7/") and c["id"] not in refs
            refs.add(c["id"])
            assert c["ard"] and all(k in report.build.ard for k in c["ard"])
            if row["role"] == "header":
                continue
            source = report.grids[row["family"]]
            original = next(v for r in source["rows"] for v in r["cells"]
                            if v["id"] == c["source_id"])
            assert c["text"] == original["text"] and c["ard"] == original["ard"]
    assert set(grid["notices"]) == {"summary", "soc_pt"}
    assert rows[1]["cells"][1]["text"] == "1 (50%)"
    assert rows[3]["cells"][0]["text"] == "1 (50%)"
    assert report.grids["soc_pt"]["rows"][1]["label"] == "Alpha"
    assert run(ROOT, sl, ae.iloc[::-1], spec, version=version).table == grid
    raw = run(ROOT, sl, ae, {k: v for k, v in spec.items() if k != "table"}, version=version)
    assert raw.table is None and raw.grids == report.grids
    assert raw.build.grids == report.build.grids and raw.build.ard == report.build.ard
    rows[1]["cells"][0]["ard"].clear()
    assert raw.grids == report.grids


@pytest.mark.parametrize("total,n", [({"rule": "all_arms"}, 4),
                                     ({"rule": "active_arms", "control": "Y"}, 2)])
def test_total_and_selection(total, n):
    sl, ae, spec = case()
    spec["total"] = total
    spec["soc_pt"].update(rank_by={"pt": "Total"}, selection={"min_percent": 1})
    report = run(ROOT, sl, ae, spec)
    header = report.table["rows"][0]["cells"][-1]
    assert header["text"] == f"(N={n})"
    assert [report.build.ard[k]["raw_value"] for k in header["ard"]] == [n, n]
    assert report.table["rows"][4]["rank_source"]["column"] == header["column"]


def test_missing_source_field_never_yields_a_partial_table():
    sl, ae, spec = case()
    for column, missing in [("MARK", "mark"), ("AESOC", "soc_pt")]:
        r = run(ROOT, sl, ae.drop(columns=column), spec)
        assert r.table is None and missing in r.blocked and r.grids


def test_empty_events_and_empty_arm():
    sl, ae, spec = case()
    spec["view"]["arms"].append({"value": "Z", "label": "Unused"})
    r = run(ROOT, sl, ae.iloc[:0], spec)
    assert len(r.table["rows"]) == 3
    assert r.table["rows"][0]["cells"][-1]["text"] == "(N=0)"


def test_one_family_and_exposure():
    sl, ae, spec = case()
    del spec["soc_pt"], spec["table"]["label_limits"]
    spec["summary"].append({"id": "events", "measure": "events"})
    spec["exposure"] = {"column": "TIME", "events": "events"}
    result = run(ROOT, sl.assign(TIME=10), ae, spec)
    assert result.table["rows"][-2]["request"] == "events"
    assert result.table["derived"] == result.grids["summary"]["derived"]
    assert len(result.table["rows"][0]["cells"][0]["ard"]) == 1


def test_truncate_after_ranking_and_reject_ambiguous_prefixes():
    sl, ae, spec = case()
    spec.pop("summary")
    spec["soc_pt"].update(show_any=True, any_label="Overall")
    spec["table"]["label_limits"]["pt"] = 1
    rows = run(ROOT, sl, ae, spec).table["rows"]
    assert rows[1]["role"] == "any" and rows[1]["label"] == "Overall"
    assert [r["label"] for r in rows if r["role"] == "pt"] == ["F", "P", "P"]
    ae.loc[4, "AEDECOD"] = "Peach"
    with pytest.raises(ViewError, match="collision"):
        run(ROOT, sl, ae, spec)


@pytest.mark.parametrize("table", [
    None, {}, [], {"id": ""}, {"id": "a/b"}, {"id": "x", "order": 0},
    {"id": "x", "label_limits": {"soc": True}}, {"id": "x", "label_limits": {"pt": 0}},
    {"id": "x", "label_limits": {"wrong": 1}}, {"id": "x", "label_limits": []},
    {"id": "x", "captions": {"titles": "x"}},
])
def test_invalid_table_even_if_coding_missing(table):
    sl, ae, spec = case()
    spec["table"] = table
    with pytest.raises(ViewError):
        run(ROOT, sl, ae.drop(columns="AESOC"), spec)


def test_table_id_must_not_collide_with_source_cell_ids():
    sl, ae, spec = case()
    ref = run(ROOT, sl, ae, spec)
    for g in ref.grids.values():
        spec["table"]["id"] = g["output_id"]
        with pytest.raises(ViewError, match="ID"):
            run(ROOT, sl, ae, spec)


def test_duplicate_any_and_incompatible_columns_fail_explicitly():
    sl, ae, spec = case()
    spec["soc_pt"]["show_any"] = True
    with pytest.raises(ViewError, match="Duplicate overall"):
        run(ROOT, sl, ae, spec)
    spec["soc_pt"] = {"show_any": False, "risk_ratio": {"numerator": "X", "reference": "Y"}}
    with pytest.raises(ViewError, match="subject columns"):
        run(ROOT, sl, ae, spec)


def test_alignment_checks_cover_equal_denominators():
    from specfirst.ae.table import compose

    sl, ae, spec = case()
    report = run(ROOT, sl, ae, spec)
    header = report.grids["soc_pt"]["rows"][0]["cells"]
    header[0]["ard"], header[1]["ard"] = header[1]["ard"], header[0]["ard"]
    with pytest.raises(ViewError, match="denominators"):
        compose(report.grids, report.build.ard, spec, len(sl))
