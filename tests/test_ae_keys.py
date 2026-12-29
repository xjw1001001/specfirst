"""Invented key defects must block AE output before selection, without exposing values."""

from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run, run_panel

ROOT = Path(__file__).resolve().parents[1]
KEEP = {"column": "KEEP", "op": "eq", "value": 1}


def inputs():
    sl = pd.DataFrame({"STUDYID": "private", "USUBJID": ["first", "second"],
                       "KEEP": [1, 0], "ARM": 1})
    ae = pd.DataFrame({"STUDYID": "private", "USUBJID": ["first", "second", "second"],
                       "AESEQ": [1, 1, 2], "KEEP": [1, 0, 0]})
    return sl, ae


def study(sl, ae):
    view = {"population": KEEP, "window": KEEP, "treatment": "ARM",
            "arms": [{"value": 1, "label": "Overall"}]}
    run(ROOT, sl, ae, {"view": view, "summary": [{"id": "any"}]})


def panel(sl, ae):
    spec = {"population": KEEP, "columns": ["all"],
            "groups": [{"id": "all", "where": KEEP, "label": "Overall"}],
            "sources": {"OBS": {"sequence": "SEQ", "window": KEEP}},
            "summary": [{"id": "any", "source": "OBS"}]}
    run_panel(ROOT, sl, {"OBS": ae.rename(columns={"AESEQ": "SEQ"})}, spec)


@pytest.mark.parametrize("build,source", [(study, "ADAE"), (panel, "OBS")])
def test_absent_key_column(build, source):
    sl, ae = inputs()
    with pytest.raises(ViewError) as exc:
        build(sl, ae.drop(columns="STUDYID"))
    assert str(exc.value) == f"Missing key columns: {source}.STUDYID"


@pytest.mark.parametrize("build,source", [(study, "ADAE"), (panel, "OBS")])
def test_all_study_keys_blank_without_repair(build, source):
    sl, ae = inputs()
    ae["STUDYID"] = pd.Series([None, "", "  "], dtype="string")
    before = ae.copy()
    with pytest.raises(ViewError) as exc:
        build(sl, ae)
    assert str(exc.value) == f"Blank key cells: {source}.STUDYID=3"
    pd.testing.assert_frame_equal(ae, before)


def test_all_missing_bindings_are_reported_together():
    sl, ae = inputs()
    with pytest.raises(ViewError) as exc:
        study(sl.drop(columns=["STUDYID", "KEEP"]), ae.drop(columns=["USUBJID", "AESEQ"]))
    assert str(exc.value).split("; ") == [
        "Missing key columns: ADSL.STUDYID",
        "Missing key columns: ADAE.USUBJID, ADAE.AESEQ",
        "Missing source columns: ADSL.KEEP",
    ]


@pytest.mark.parametrize("build,source,seq", [(study, "ADAE", "AESEQ"), (panel, "OBS", "SEQ")])
def test_count_all_rows_of_duplicate_complete_keys_only(build, source, seq):
    sl, ae = inputs()
    # All defects lie outside the window. Repeated incomplete records are not a third group.
    missing = ae.tail(1).assign(USUBJID="\t", AESEQ=pd.NA)
    ae = pd.concat([ae, ae.tail(2), ae.tail(1), missing, missing])
    with pytest.raises(ViewError) as exc:
        build(sl, ae)
    assert str(exc.value).split("; ") == [
        f"Blank key cells: {source}.USUBJID=2, {source}.{seq}=2",
        f"{source}.STUDYID, {source}.USUBJID, {source}.{seq}: duplicate keys (rows=5, groups=2)",
    ]


def test_duplicate_subjects_outside_population_and_blank_event_key():
    sl, ae = inputs()
    with pytest.raises(ViewError) as exc:
        study(pd.concat([sl, sl.tail(1)]), ae.assign(STUDYID=" "))
    assert str(exc.value).split("; ") == [
        "ADSL.STUDYID, ADSL.USUBJID: duplicate keys (rows=2, groups=1)",
        "Blank key cells: ADAE.STUDYID=3",
    ]


@pytest.mark.parametrize("build,source", [(study, "ADAE"), (panel, "OBS")])
def test_orphan_counts_use_unfiltered_subjects_and_reveal_no_identifiers(build, source):
    sl, ae = inputs()
    ae.loc[1:, "USUBJID"] = "unknown"
    ae = pd.concat([ae, inputs()[1].tail(1)])
    with pytest.raises(ViewError) as exc:
        build(sl, ae)
    assert str(exc.value) == f"{source} subject absent from unfiltered ADSL (rows=2, subjects=1)"


@pytest.mark.parametrize("build,source", [(study, "ADAE"), (panel, "OBS")])
def test_study_mismatch_is_separate_from_orphan_subjects(build, source):
    sl, ae = inputs()
    ae.loc[1:, "STUDYID"] = "another"
    with pytest.raises(ViewError) as exc:
        build(sl, ae)
    assert str(exc.value) == (
        f"Expected a single common study (ADSL studies=1, unmatched {source} rows=2)"
    )


def test_category_source_keys_precede_category_selection():
    sl, ae = inputs()
    spec = {"population": KEEP, "columns": ["all"],
            "groups": [{"id": "all", "where": KEEP, "label": "Overall"}],
            "sources": {"ADSL": {"sequence": "LINE"}},
            "categories": {"source": "ADSL", "column": "TERM", "require_one": True}}
    data = {"ADSL": ae.rename(columns={"AESEQ": "LINE"}).assign(USUBJID=" ", TERM="a")}
    with pytest.raises(ViewError) as exc:
        run_panel(ROOT, sl, data, spec)
    assert str(exc.value) == "Blank key cells: ADSL.USUBJID=3"
