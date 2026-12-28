"""Invented subjects, event windows and grade orderings for the AE analysis view."""

import pandas as pd
import pytest

from specfirst.ae import view
from specfirst.ae.view import ViewError, mask, prepare, required


def _inputs():
    sl = pd.DataFrame(
        {"STUDYID": "S", "USUBJID": list("ABC"), "GROUP": [4, 6, 8], "USE": ["Y", "Y", "N"]}
    )
    # A has two tied highs, plus a higher event in the wrong period and one in
    # the wrong arm. B has no events and must still contribute to its denominator.
    ae = pd.DataFrame(
        {
            "STUDYID": "S",
            "USUBJID": list("AAAAAAC"),
            "AESEQ": [1, 2, 3, 4, 5, 6, 1],
            "TRT": [4, 4, 4, 4, 6, 4, 8],
            "GRADE": ["a", "b", "b", "c", "c", "c", "a"],
            "START": [1, 2, 3, 4, 2, 9, 1],
            "STOP": [3, 3, 3, 3, 3, 9, 3],
            "END": [None, 3, None, None, None, 9, None],
        }
    )
    spec = {
        "population": {"column": "USE", "op": "eq", "value": "Y"},
        "window": {
            "all": [
                {"column": "START", "op": "le", "other": "STOP"},
                {
                    "any": [
                        {"column": "END", "op": "missing"},
                        {"column": "START", "op": "lt", "other": "END"},
                    ]
                },
            ]
        },
        "treatment": "GROUP",
        "match_treatment": "TRT",
        "arms": [{"value": 6, "label": "Low"}, {"value": 4, "label": "High"}],
        "aliases": {"AESEV": "GRADE"},
        "worst": {"column": "AESEV", "levels": ["a", "b", "c"], "flag": "WORST"},
    }
    return sl, ae, spec


def test_window_precedes_worst_and_counts_all_ties():
    sl, ae, spec = _inputs()
    before = sl.copy(), ae.copy()
    pop, events = prepare(sl, ae, spec)
    assert pop["TRT01A"].tolist() == ["High", "Low"]
    assert pop["SAFFL"].tolist() == ["Y", "Y"]
    assert events["AESEQ"].tolist() == [1, 2, 3]
    assert events["TRTEMFL"].tolist() == ["Y", "Y", "Y"]
    assert events["WORST"].tolist() == ["N", "Y", "Y"]
    pd.testing.assert_frame_equal(sl, before[0])
    pd.testing.assert_frame_equal(ae, before[1])


def test_categorical_grade_and_duplicate_input_index():
    sl, ae, spec = _inputs()
    ae.index = [3, 2, 0, 2, 0, 2, 2]
    ae["GRADE"] = ae["GRADE"].astype("category")
    _, events = prepare(sl, ae, spec)
    assert events["WORST"].tolist() == ["N", "Y", "Y"]


def test_empty_event_window_keeps_denominator():
    sl, ae, spec = _inputs()
    ae["USUBJID"] = ae["USUBJID"].astype("category")
    pop, events = prepare(sl, ae.head(0), spec)
    assert len(pop) == 2 and events.empty


def test_type_mismatch_does_not_expose_values():
    frame = pd.DataFrame({"BEGIN": ["private", 1], "END": [1, 2]})
    with pytest.raises(ViewError, match="Incompatible comparison on BEGIN") as err:
        mask(frame, {"column": "BEGIN", "op": "le", "other": "END"})
    assert "private" not in str(err.value)


def test_unlinked_event_blocks_even_outside_the_window():
    sl, ae, spec = _inputs()
    ae.loc[3, "USUBJID"] = "unlinked"
    with pytest.raises(ViewError, match="ADSL") as err:
        prepare(sl, ae, spec)
    assert "unlinked" not in str(err.value)


@pytest.mark.parametrize(
    "operand",
    [
        {"op": "eq", "value": "1"},
        {"op": "ne", "other": "B"},
        {"op": "in", "value": ["1"]},
        {"op": "in", "value": [1, "2"]},
    ],
)
def test_numeric_text_confusion_is_not_a_zero_count(operand):
    frame = pd.DataFrame({"A": [1, 2], "B": ["1", "2"]})
    with pytest.raises(ViewError):
        mask(frame, {"column": "A", **operand})


def test_matching_treatment_types():
    sl, ae, spec = _inputs()
    ae["TRT"] = ae["TRT"].astype(float)
    _, events = prepare(sl, ae, spec)
    assert events["AESEQ"].tolist() == [1, 2, 3]
    ae["TRT"] = ae["TRT"].astype(str)
    with pytest.raises(ViewError, match="TRT"):
        prepare(sl, ae, spec)


def test_partial_view_never_falls_back_to_the_shadowed_source():
    sl, ae, spec = _inputs()
    ae["AESEV"] = "b"
    spec["aliases"]["AESEV"] = "UNAVAILABLE"
    pop, events, missing = view.prepare_partial(sl, ae, spec)
    assert len(pop) == 2 and len(events) == 3
    assert "WORST" not in events and "AESEV" not in events
    assert missing == {"AESEV": "UNAVAILABLE", "WORST": "UNAVAILABLE"}
    assert spec["aliases"]["AESEV"] == "UNAVAILABLE"
    with pytest.raises(ViewError, match="ADAE.UNAVAILABLE"):
        prepare(sl, ae, spec)


def test_partial_view_still_requires_window_fields():
    sl, ae, spec = _inputs()
    spec["aliases"]["AESEV"] = "END"
    with pytest.raises(ViewError, match="ADAE.END"):
        view.prepare_partial(sl, ae.drop(columns="END"), spec)


@pytest.mark.parametrize("invalid", ["key", "levels", "flag"])
def test_missing_source_does_not_bypass_spec_validation(invalid):
    sl, ae, spec = _inputs()
    spec["aliases"]["AESEV"] = "UNAVAILABLE"
    if invalid == "key":
        spec["aliases"]["USUBJID"] = "UNAVAILABLE"
    elif invalid == "levels":
        spec["worst"]["levels"] = []
    else:
        spec["worst"]["flag"] = "TRTEMFL"
    with pytest.raises(ViewError):
        view.prepare_partial(sl, ae, spec)


def test_preflight_collects_all_missing_bindings_before_filtering():
    sl, ae, spec = _inputs()
    with pytest.raises(ViewError) as error:
        prepare(sl.drop(columns="USE"), ae.drop(columns=["TRT", "GRADE", "STOP"]), spec)
    for column in ["ADSL.USE", "ADAE.TRT", "ADAE.GRADE", "ADAE.STOP"]:
        assert column in str(error.value)


def test_missing_is_explicit_including_on_the_right():
    frame = pd.DataFrame({"A": [None, "", " ", "x", "x", "x"], "B": ["y"] * 3 + [None, "", "y"]})
    expr = {"column": "A", "op": "ne", "other": "B"}
    assert required(expr) == {"A", "B"}
    assert mask(frame, expr).tolist() == [False] * 5 + [True]
    assert mask(frame, {"column": "A", "op": "present"}).tolist() == [False] * 3 + [True] * 3
    assert mask(frame, {"column": "A", "op": "in", "value": ["x"]}).sum() == 3


@pytest.mark.parametrize(
    "expr",
    [
        {},
        {"all": []},
        {"any": []},
        {"column": "A", "op": "unknown"},
        {"column": "A", "op": "eq", "value": "x", "other": "B"},
        {"column": "A", "op": "ne", "value": ""},
        {"column": "A", "op": "in", "value": "x"},
        {"column": "A", "op": "present", "value": True},
    ],
)
def test_malformed_predicates_refused(expr):
    with pytest.raises(ViewError):
        required(expr)


@pytest.mark.parametrize(
    "problem",
    [
        "duplicate subject",
        "duplicate event",
        "missing key",
        "study mismatch",
        "unexpected arm",
        "duplicate label",
        "duplicate code",
        "unknown grade",
        "key alias",
        "flag collision",
        "typo",
        "no window",
        "no population",
    ],
)
def test_invalid_input_refused(problem):
    sl, ae, spec = _inputs()
    match problem:
        case "duplicate subject":
            sl = pd.concat([sl, sl.head(1)])
        case "duplicate event":
            ae = pd.concat([ae, ae.head(1)])
        case "missing key":
            ae.loc[0, "USUBJID"] = " "
        case "study mismatch":
            ae["STUDYID"] = "T"
        case "unexpected arm":
            sl.loc[0, "GROUP"] = 7
        case "duplicate label":
            spec["arms"][0]["label"] = "High"
        case "duplicate code":
            spec["arms"][0]["value"] = 4
        case "unknown grade":
            ae.loc[0, "GRADE"] = "d"
        case "key alias":
            spec["aliases"]["USUBJID"] = "GRADE"
        case "flag collision":
            spec["worst"]["flag"] = "GRADE"
        case "typo":
            spec["match_treatmen"] = "TRT"
        case "no window":
            spec.pop("window")
        case "no population":
            spec.pop("population")
    with pytest.raises(ViewError):
        prepare(sl, ae, spec)
