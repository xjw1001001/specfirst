"""A table study with different columns, dates, treatments and counting units."""
import json
from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run

ROOT = Path(__file__).resolve().parents[1]


def inputs():
    sl = pd.DataFrame({"STUDYID": "X", "USUBJID": list("abcde"), "KEEP": [1, 1, 1, 1, 0],
                       "ARM": [17, 17, 6, 6, 6]})
    ae = pd.DataFrame({"STUDYID": "X", "USUBJID": list("aaabce"), "AESEQ": range(6),
                       "DAY": [1, 2, 3, 8, 1, 1], "LIMIT": [2, 2, 2, 7, 4, 9],
                       "G": [1, 2, 3, 2, 3, 3], "FLAG": ["Y", "N", "N", "N", "Y", "N"],
                       "CLASS": ["A", "A", "A", "A", "B", "A"],
                       "TERM": ["One", "One", "Two", "Two", "Two", "One"]})
    view = {"population": {"column": "KEEP", "op": "eq", "value": 1},
            "window": {"column": "DAY", "op": "le", "other": "LIMIT"},
            "treatment": "ARM", "arms": [{"value": 17, "label": "Active"},
                                        {"value": 6, "label": "Reference"}],
            "aliases": {"AESER": "FLAG", "AESOC": "CLASS", "AEDECOD": "TERM"},
            "worst": {"column": "G", "levels": [1, 2, 3], "flag": "PEAK"}}
    return sl, ae, {"view": view, "summary": [
        {"id": "any", "native": "ANY"}, {"id": "cases", "native": "SERIOUS"},
        {"id": "records", "measure": "events"},
        {"id": "peak", "where": {"all": [{"column": "PEAK", "op": "eq", "value": "Y"},
                                         {"column": "G", "op": "eq", "value": 2}]}}],
        "soc_pt": {"confidence": .95, "pooled_pt": True}}


@pytest.mark.parametrize("version", [4, 5])
def test_bound_views(version):
    sl, ae, spec = inputs()
    result = run(ROOT, sl, ae, spec, version=version)
    assert not result.blocked
    assert result.rows == ["any", "cases", "records", "peak"]
    built = result.build
    rows = result.grids["summary"]["rows"]
    assert [[built.ard[c["ard"][0]]["raw_value"] for c in r["cells"]] for r in rows] == [
        [2, 2], [1, 1], [1, 1], [2, 1], [1, 0]]
    assert result.grids["soc_pt"]["rows"][1]["cells"][0]["interval"]["ard"]
    assert json.loads(built.files["ars/reporting-event.json"]) == built.ars
    assert not any(k.startswith("adam/") for k in built.files)
    assert "TRTEMFL" not in ae and "SAFFL" not in sl
    assert not built.pending and not built.not_produced


def test_one_missing_field_does_not_remove_other_rows():
    sl, ae, spec = inputs()
    result = run(ROOT, sl, ae.drop(columns=["G", "FLAG"]), spec)
    assert result.rows == ["any", "records"]
    assert set(result.blocked) == {"peak", "cases"}
    assert "FLAG" in result.blocked["cases"]
    assert "soc_pt" in result.grids
    with pytest.raises(ViewError, match="LIMIT"):
        run(ROOT, sl, ae.drop(columns="LIMIT"), spec)


def test_event_only_with_active_pool():
    sl, ae, spec = inputs()
    del spec["soc_pt"]
    spec["summary"] = [{"id": "events", "measure": "events"}]
    spec["total"] = {"rule": "active_arms", "control": "Reference"}
    result = run(ROOT, sl, ae, spec)
    assert [c["text"] for c in result.grids["summary"]["rows"][1]["cells"]] == ["2", "1", "2"]
    assert "An_AESUM_ANY" not in {a["id"] for a in result.build.ars["analyses"]}


def test_row_predicates_do_not_read_internal_flags_or_replace_study_fields():
    sl, ae, spec = inputs()
    spec["summary"] = [
        {"id": "first", "where": {"column": "FLAG", "op": "eq", "value": "Y"}},
        {"id": "second", "where": {"column": "SFROW1", "op": "eq", "value": "Y"}},
    ]
    result = run(ROOT, sl, ae, spec)
    assert result.rows == ["first"]
    assert "SFROW1" in result.blocked["second"]
    with pytest.raises(ViewError, match="overwrite"):
        run(ROOT, sl, ae.assign(SFROW1="N"), spec)


def test_empty_window_is_observed_zero_but_absent_field_is_not():
    sl, ae, spec = inputs()
    spec["view"]["window"] = {"column": "DAY", "op": "gt", "value": 10}
    result = run(ROOT, sl, ae, spec)
    assert not result.blocked
    assert [c["text"] for c in result.grids["summary"]["rows"][1]["cells"]] == ["0", "0"]
    spec.pop("soc_pt")
    spec["summary"] = [{"id": "fatal", "native": "FATAL"}]
    result = run(ROOT, sl, ae, spec)
    assert not result.grids and not result.rows and "AESDTH" in result.blocked["fatal"]


def test_alias_original_flag_before_normalizing_the_view():
    sl, ae, spec = inputs()
    ae["TRTEMFL"] = "N"
    spec["view"]["aliases"]["ORIGINAL"] = "TRTEMFL"
    spec["summary"] = [{"id": "all", "native": "ANY"},
                       {"id": "te", "where": {"column": "ORIGINAL", "op": "eq", "value": "Y"}}]
    result = run(ROOT, sl, ae, spec)
    rows = result.grids["summary"]["rows"]
    assert [c["text"] for c in rows[2]["cells"]] == ["0", "0"]
    assert all(c["text"] != "0" for c in rows[1]["cells"])


def test_all_or_nothing_is_scoped_to_the_affected_output():
    sl, ae, spec = inputs()
    result = run(ROOT, sl, ae.drop(columns="CLASS"), spec)
    assert set(result.grids) == {"summary"}
    assert "CLASS" in result.blocked["soc_pt"]
    spec["total"] = {"rule": "all_arms"}
    with pytest.raises(ViewError, match="Pooled"):
        run(ROOT, sl, ae, spec)


def test_tables_only_requires_adam_and_does_not_disable_default_compilation():
    from specfirst.score.candidate import Data, Machine

    m = Machine(ROOT, tables_only=True)
    assert not m.build([], Data("missing"), []).ok
    assert not m.build([], Data("other", sdtm={}), []).ok
    sl, ae, spec = inputs()
    result = run(ROOT, sl, ae, spec)
    assert not any(r["unit"].startswith("adam") for r in result.build.records)
    full = Machine(ROOT).compile(result.build.records)
    assert isinstance(full, str) and "ADAE is not compiled" in full
    assert isinstance(m.compile(result.build.records, {}), str)
    data = Data("same-name", adam=result.build.adam)
    assert m.build(result.build.records, data, []).ok
    assert not m.build(result.build.records, Data("same-name", sdtm={}), []).ok
