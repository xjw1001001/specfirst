"""Incidence ranks use distinct subjects, exact denominators and visible labels."""

from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run, run_panel

ROOT = Path(__file__).resolve().parents[1]
ARMS = {"L": "Left", "R": "Right", "C": "Control", "E": "Empty", "V": "Vacant"}
MAX = {"max_percent": ["Right", "Left", "Empty"]}


def example():
    sl = pd.DataFrame(dict(STUDYID="S", USUBJID=list("abcdefghi"), SAFE=1, ARM=list("LLRRRRRRC")))
    rows = [(s, soc, pt) for soc, pt, subjects in [
        ("A", "four", "cdef"), ("Z", "alpha", "ccde"), ("Z", "Beta", "acde"),
        ("Z", "zed", "ab"), ("Z", "only control", "i"), ("Minor", "low", "c"),
    ] for s in subjects]
    ae = pd.DataFrame(rows, columns=["USUBJID", "AESOC", "AEDECOD"])
    return sl, ae.assign(STUDYID="S", AESEQ=range(len(ae)), KEEP=1)


def compute(adapter, version, sl, ae, opts):
    def eq(column, value):
        return {"column": column, "op": "eq", "value": value}

    spec = {"soc_pt": opts, "format": {"digits": 0}}
    if adapter == "panel":
        groups = [{"id": k, "label": v, "where": eq("ARM", k)} for k, v in ARMS.items()]
        spec.update(population=eq("SAFE", 1), groups=groups, columns=list(ARMS))
        panel = run_panel(ROOT, sl, {"ADAE": ae}, spec, version=version)
        return panel.grid, panel.ard
    spec["view"] = {"population": eq("SAFE", 1), "window": eq("KEEP", 1), "treatment": "ARM",
                    "arms": [{"value": k, "label": v} for k, v in ARMS.items()]}
    report = run(ROOT, sl, ae, spec, version=version)
    return report.grids["soc_pt"], report.build.ard


@pytest.mark.parametrize("adapter", ["study", "panel"])
@pytest.mark.parametrize("version", [4, 5])
def test_max_incidence_ranks_parents_and_terms_with_count_provenance(adapter, version):
    grid, ard = compute(adapter, version, *example(), {"rank_by": {"soc": MAX, "pt": MAX}})
    header, any_event, *rows = grid["rows"]
    assert "rank_source" not in any_event
    assert [row["label"] for row in rows] == [
        "Z", "zed", "alpha", "Beta", "only control", "A", "four", "Minor", "low"]
    left, right, _, empty, _ = [col["id"] for col in grid["columns"]]
    for row in rows:
        rank = row["rank_source"]
        assert rank["max_percent"] == MAX["max_percent"]
        assert rank["zero_denominator_columns"] == [empty]
        for comparison, i in zip(rank["comparisons"], [1, 0, 3], strict=True):
            num, den = comparison["ard"]
            assert comparison["column"] == grid["columns"][i]["id"]
            assert num in row["cells"][i]["ard"] and den in header["cells"][i]["ard"]
            assert ard[num]["raw_value"] == comparison["n"]
            assert ard[den]["raw_value"] == comparison["N"] == [2, 6, 1, 0][i]
    assert rows[0]["rank_source"]["winning_columns"] == [left]
    assert rows[2]["rank_source"]["winning_columns"] == [right]
    assert rows[3]["rank_source"]["winning_columns"] == [right, left]
    assert rows[4]["rank_source"]["winning_columns"] == [right, left]


@pytest.mark.parametrize("adapter", ["study", "panel"])
def test_unrounded_rates_break_display_ties(adapter):
    sl = pd.DataFrame(dict(STUDYID="S", USUBJID=list(map(str, range(41))), SAFE=1,
                           ARM=["L"] * 20 + ["R"] * 21))
    ae = pd.DataFrame(dict(STUDYID="S", USUBJID=["0", "20"], AESEQ=[1, 2], KEEP=1,
                           AESOC="A", AEDECOD=["Z", "B"]))
    grid, _ = compute(adapter, 5, sl, ae, {"rank_by": {"pt": MAX}, "show_any": False})
    _, parent, first, second = grid["rows"]
    assert "rank_source" not in parent
    assert first["cells"][0]["text"] == second["cells"][1]["text"] == "1 (5)"
    assert [first["label"], second["label"]] == ["Z", "B"]


@pytest.mark.parametrize("adapter", ["study", "panel"])
def test_only_empty_comparators_fall_back_to_configured_collation(adapter):
    opts = {"rank_by": {"pt": {"max_percent": ["Empty", "Vacant"]}}, "tie_break": "raw"}
    grid, _ = compute(adapter, 4, *example(), opts)
    terms = [row for row in grid["rows"] if row.get("indent")]
    assert [r["label"] for r in terms][-4:] == ["Beta", "alpha", "only control", "zed"]
    assert all(r["rank_source"]["winning_columns"] == [] for r in terms)


def test_select_before_ranking_and_keep_parent_counts():
    sl, ae = example()
    rare = ae.iloc[[-1]].assign(AESOC="Z", AEDECOD="rare", USUBJID="f", AESEQ=len(ae))
    opts = {"rank_by": {"soc": MAX, "pt": MAX}, "selection": {"min_percent": 50},
            "risk_ratio": {"numerator": "Left", "reference": "Right"}}
    grid, _ = compute("study", 4, sl, pd.concat([ae, rare], ignore_index=True), opts)
    assert [row["label"] for row in grid["rows"][2:]] == [
        "Z", "zed", "alpha", "Beta", "only control", "A", "four"]
    assert [d["pt"] for d in grid["decisions"] if not d["included"]] == ["low", "rare"]
    assert grid["rows"][2]["rank_source"]["comparisons"][0]["n"] == 4
    assert grid["columns"][-1]["role"] == "risk_ratio"


@pytest.mark.parametrize("adapter", ["study", "panel"])
def test_incidence_and_legacy_count_order_can_mix(adapter):
    opts = {"rank_by": {"soc": "Right", "pt": {"max_percent": ["Left", "Right"]}}}
    grid, _ = compute(adapter, 5, *example(), opts)
    rows = grid["rows"][2:]
    assert [r["label"] for r in rows[:7]] == [
        "A", "four", "Z", "zed", "alpha", "Beta", "only control"]
    assert set(rows[0]["rank_source"]) == {"column", "n", "ard"}
    assert rows[0]["rank_source"]["n"] == 4
    assert rows[3]["rank_source"]["winning_columns"] == [grid["columns"][0]["id"]]


@pytest.mark.parametrize("adapter", ["study", "panel"])
@pytest.mark.parametrize("bad", [
    {"max_percent": value} for value in
    (None, "Left", [], ["Left"], ["Left", "Left"], ["L", "R"], ["Left", {}], ["Left", " "])
] + [{"max_percent": ["Left", "Right"], "unknown": 1}])
def test_invalid_ranks_fail_even_if_hierarchy_is_blocked(adapter, bad):
    sl, ae = example()
    with pytest.raises(ViewError, match="visible"):
        compute(adapter, 4, sl, ae.drop(columns="AESOC"), {"rank_by": {"pt": bad}})
