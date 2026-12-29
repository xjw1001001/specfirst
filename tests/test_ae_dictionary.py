"""Many-to-many term classification on invented records."""

import pandas as pd
import pytest

from specfirst.ae.dictionary import map_categories
from specfirst.ae.view import ViewError

BIND = {"dataset": "LEX", "column": "TERM", "key": "NAME", "category": "CLASS"}
HIGH = {"column": "COMMENT", "contains": "High.only", "uppercase": ["GRADE"],
        "where": {"column": "GRADE", "op": "in", "value": ["HIGH", "CRITICAL"]}}
LOW = {"column": "COMMENT", "contains": "Low",
       "where": {"column": "GRADE", "op": "eq", "value": "low"}}
CFG = dict(BIND, normalize="strip_upper", rules=[HIGH, LOW])
EVENTS = pd.DataFrame({
    "TERM": [" pie ", "PIE", "PIE", "Pie", "Jam", "roll", "bun", "Cake", None, " ", "else"],
    "GRADE": ["low", "High", None, "critical", "low", "low", "low", "low", None, None, None],
})
LEX = pd.DataFrame({
    "NAME": ["Pie", " PIE ", "pie", "jam", "ROLL", "bun", "Cake", "Tart"],
    "CLASS": ["Wide", "Narrow", "Narrow", "Narrow", "Wide", "Wide", "Other", "Unused"],
    "COMMENT": [None, "Low or High.only", "High.only", "High.only", "high.only", "HighXonly",
                "Low", None],
})


def test_multiple_memberships_first_literal_rule_and_duplicate_terms():
    # Every pie belongs to Wide. Two pass the first rule for Narrow. Jam fails
    # its only category. Roll and bun match neither literal. Low sees raw case.
    events, lex = EVENTS.copy(), LEX.copy()
    memberships, audit = map_categories(events, lex, CFG)
    assert list(memberships) == ["Narrow", "Other", "Unused", "Wide"]
    assert memberships == {
        "Narrow": {1, 3}, "Other": {7}, "Unused": set(), "Wide": {0, 1, 2, 3, 5, 6},
    }
    assert audit == {
        "terms": 6, "categories": 4, "matched": 7, "unmatched": 3, "excluded": 1,
        "memberships": 9, "excluded_memberships": 3,
    }
    assert map_categories(events, lex.iloc[::-1], CFG) == (memberships, audit)
    pd.testing.assert_frame_equal(events, EVENTS)
    pd.testing.assert_frame_equal(lex, LEX)


def test_exact_keys_raw_labels_and_no_rules():
    lex = pd.DataFrame({"NAME": ["Pie", "PIE"], "CLASS": [" One ", "one"]})
    assert map_categories(EVENTS, lex, BIND)[0] == {" One ": {3}, "one": {1, 2}}
    assert map_categories(EVENTS.iloc[:0], lex, BIND)[0] == {" One ": set(), "one": set()}


def test_rule_uses_existing_view_predicates_including_other_operand():
    rule = dict(LOW, uppercase=["MINIMUM"], where={"all": [
        {"column": "GRADE", "op": "present"},
        {"column": "MINIMUM", "op": "eq", "other": "WANTED"},
    ]})
    events = EVENTS.assign(MINIMUM="high", WANTED="HIGH")
    assert map_categories(events, LEX, dict(BIND, rules=[rule]))[0]["Other"] == {7}


def test_conflicting_pair_rejected_before_matching_any_events():
    # A conflicting spelling normalizes to the same key, but drops its threshold.
    lex = LEX.copy()
    lex.loc[2, "COMMENT"] = None
    with pytest.raises(ViewError, match="onflict") as error:
        map_categories(EVENTS.iloc[:0], lex, CFG)
    assert "Pie" not in str(error.value) and "Narrow" not in str(error.value)


@pytest.mark.parametrize("field", ["NAME", "CLASS"])
@pytest.mark.parametrize("bad", [None, pd.NA, "", " ", 2])
def test_invalid_dictionary_values_even_for_unused_terms(field, bad):
    lex = LEX.astype(object)
    lex.loc[7, field] = bad
    with pytest.raises(ViewError):
        map_categories(EVENTS, lex, CFG)


@pytest.mark.parametrize("extra", [
    None, {}, dict(CFG, dataset=" "), dict(CFG, key="OTHER"), dict(CFG, category="OTHER"),
    dict(CFG, column="OTHER"), dict(CFG, unknown=True), dict(CFG, normalize="lower"),
    dict(CFG, rules=None), dict(CFG, rules=[{}]),
])
def test_invalid_bindings(extra):
    with pytest.raises(ViewError):
        map_categories(EVENTS, LEX, extra)


@pytest.mark.parametrize("change", [
    {"column": "OTHER"}, {"contains": ""}, {"contains": 1}, {"extra": "option"},
    {"where": {"column": "GRADE", "op": "typo"}},
    {"where": {"column": "ABSENT", "op": "missing"}},
    {"where": {"column": "GRADE", "op": "eq", "value": 3}},
    {"uppercase": "GRADE"}, {"uppercase": []}, {"uppercase": [" "]},
    {"uppercase": ["GRADE", "GRADE"]}, {"uppercase": ["TERM"]}, {"uppercase": ["ABSENT"]},
])
def test_validate_even_rules_never_selected(change):
    rule = dict(LOW, contains="Never") | change
    with pytest.raises(ViewError):
        map_categories(EVENTS, LEX, dict(CFG, rules=[HIGH, rule]))


def test_text_options_do_not_silently_coerce_numbers_to_strings_or_missing():
    with pytest.raises(ViewError):
        map_categories(EVENTS.assign(GRADE=1), LEX, CFG)
    with pytest.raises(ViewError):
        map_categories(EVENTS, LEX.assign(COMMENT=1), CFG)
    with pytest.raises(ViewError):
        map_categories(EVENTS.assign(TERM=1), LEX, CFG)


def test_missing_grade_is_neither_a_literal_nor_a_match_for_ne():
    ne = dict(HIGH, where={"column": "GRADE", "op": "ne", "value": "LOW"})
    events = EVENTS.assign(GRADE=pd.NA)
    assert map_categories(events, LEX, dict(CFG, rules=[ne]))[0]["Narrow"] == set()


def test_ambiguous_or_empty_inputs_fail_closed():
    with pytest.raises(ViewError):
        map_categories(EVENTS, LEX.iloc[:0], CFG)
    with pytest.raises(ViewError):
        map_categories(EVENTS, LEX[["NAME", "NAME", "COMMENT", "CLASS"]], CFG)
    with pytest.raises(ViewError):
        map_categories(EVENTS[["TERM", "TERM", "GRADE"]], LEX, CFG)
    with pytest.raises(ViewError):
        map_categories(EVENTS, LEX, dict(CFG, normalize=pd.NA))
