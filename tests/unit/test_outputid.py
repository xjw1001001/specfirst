"""Output identity and the planning score (issue #38, ADR-033).

Each test plants what the issue says breaks quietly: outputs paired by family,
a cut that takes the first component, a plan that repeats a table at a data
cut the documents do not name.
"""

from __future__ import annotations

import pytest

from specfirst import outputid
from specfirst.outputid import IdentityError, Variant, variant

OVERVIEW = variant("tfl-ae-summary")
ALL = variant("tfl-ae-soc-pt")
SERIOUS = variant("tfl-ae-soc-pt", {"subset": "serious"})


def final(one: Variant) -> Variant:
    return variant(one.family, {**dict(one.key), "cut": "final"})


def test_a_variant_id_is_the_family_and_the_key_in_the_order_of_the_axes():
    one = variant("tfl-ae-soc-pt", {"cut": "final", "subset": "serious"})
    assert one.id == "tfl-ae-soc-pt[subset=serious][cut=final]"
    assert variant("tfl-ae-summary").id == "tfl-ae-summary"
    assert variant("custom:adas-cog-ancova", {"period": "week-24"}).id == (
        "custom:adas-cog-ancova[period=week-24]")
    # The order in which a kit writes the axes does not make another output.
    assert one == variant("tfl-ae-soc-pt", {"subset": "serious", "cut": "final"})


def test_a_variant_id_is_read_back_as_the_output_it_names():
    # The input sets of a kit list the planned outputs by variant ID (issue #51).
    for one in (OVERVIEW, SERIOUS, final(SERIOUS),
                variant("custom:efficacy-ancova", {"period": "week-24"}),
                variant("tfl-vitals-by-visit", {"component": "horizontal"}),
                variant("tfl-x", dict.fromkeys(outputid.AXES, "a1"))):
        assert outputid.parse(one.id) == one
    assert outputid.parse("tfl-ae-soc-pt[subset=serious][cut=final]") == final(SERIOUS)


@pytest.mark.parametrize("text, said", [
    # One output has one ID: the axes in another order, or one axis twice, are refused.
    ("tfl-ae-soc-pt[cut=final][subset=serious]", "each axis stands once, in the order"),
    ("tfl-ae-soc-pt[cut=final][cut=final]", "each axis stands once, in the order"),
    ("tfl-ae-soc-pt[layout=wide]", "unknown axis 'layout'"),
    ("tfl-ae-soc-pt[subset=Serious]", "axis subset"),
    ("Out14-3-1-1", "family 'Out14-3-1-1'"),
    ("tfl-ae-soc-pt[subset=serious", "is no variant ID"),
    ("tfl-ae-soc-pt[subset]", "is no variant ID"),
    ("tfl-ae-soc-pt [subset=serious]", "family 'tfl-ae-soc-pt '"),
    ("tfl-ae-soc-pt[subset=serious] ", "is no variant ID"),
    ("[subset=serious]", "is no variant ID"),
    ("", "is no variant ID"),
    (None, "is no variant ID"),
    (["tfl-ae-summary"], "is no variant ID"),
])
def test_a_text_that_is_no_variant_id_is_refused(text, said):
    with pytest.raises(IdentityError, match=said):
        outputid.parse(text)


@pytest.mark.parametrize("family, key, said", [
    ("tfl-ae-summary", {"layout": "wide"}, "unknown axis 'layout'"),
    ("tfl-ae-summary", {"subset": "Serious events"}, "axis subset"),
    ("tfl-ae-summary", {"cut": 2}, "axis cut"),
    ("Out14-3-1-1", None, "family 'Out14-3-1-1'"),
    ("tfl-ae-summary\n", None, "family 'tfl-ae-summary"),
    ("tfl-ae-summary", {"cut": "final\n"}, "axis cut"),
    (None, None, "family None"),
    ("tfl-ae-summary", ["serious"], "must map an axis"),
])
def test_a_key_outside_the_axes_or_a_name_that_is_no_family_is_refused(family, key, said):
    with pytest.raises(IdentityError, match=said):
        variant(family, key)


def test_the_plan_of_the_issue_is_scored_both_ways():
    # The SAP plans three outputs at the primary analysis; the final analysis repeats the
    # overview only: 4 outputs. The reader plans all three at both cuts: 6.
    gold = [OVERVIEW, ALL, SERIOUS, final(OVERVIEW)]
    planned = [OVERVIEW, ALL, SERIOUS, final(OVERVIEW), final(ALL), final(SERIOUS)]
    found = outputid.plan(gold, planned)
    assert (len(found.matched), len(found.gold), len(found.planned)) == (4, 4, 6)
    assert found.missing == ()
    assert found.extra_by_axis() == {"cut": ["tfl-ae-soc-pt[cut=final]",
                                             "tfl-ae-soc-pt[subset=serious][cut=final]"]}
    assert found.lines() == [
        "planned outputs: recall 4 of 4 outputs in gold; precision 4 of 6 outputs planned",
        "planned outputs, extra: on the axis cut: tfl-ae-soc-pt[cut=final], "
        "tfl-ae-soc-pt[subset=serious][cut=final]"]
    assert not found.perfect and outputid.plan(gold, gold).perfect


def test_an_under_planned_family_is_missing_on_its_axis_not_present_by_its_family():
    # Planted: pairing by family. The reader plans the serious events only; by family
    # the table "is there", by variant ID the table of all events is missing.
    found = outputid.plan([OVERVIEW, ALL, SERIOUS], [OVERVIEW, SERIOUS])
    assert [one.id for one in found.matched] == ["tfl-ae-soc-pt[subset=serious]",
                                                 "tfl-ae-summary"]
    assert found.missing_by_axis() == {"subset": ["tfl-ae-soc-pt"]}
    assert found.extra == ()
    by_family = {one.family for one in found.planned} >= {one.family for one in found.gold}
    assert by_family and not found.perfect  # what pairing by family would have called complete


def test_a_family_the_other_side_lacks_is_listed_on_the_axis_family():
    found = outputid.plan([OVERVIEW], [variant("tfl-demographics")])
    assert found.missing_by_axis() == {"family": ["tfl-ae-summary"]}
    assert found.extra_by_axis() == {"family": ["tfl-demographics"]}
    assert found.lines()[0] == ("planned outputs: recall 0 of 1 outputs in gold; precision "
                                "0 of 1 outputs planned")
    nothing = outputid.plan([OVERVIEW], [])
    assert nothing.lines()[0].endswith("precision none to judge (no output planned)")


def test_an_output_made_by_crossing_two_axes_is_listed_on_both():
    # Gold has the serious events at the primary cut and all events at the final cut; the
    # reader also crosses them. The crossing is as near to the one as to the other.
    gold = [ALL, SERIOUS, final(ALL)]
    found = outputid.plan(gold, [*gold, final(SERIOUS)])
    assert found.extra_by_axis() == {"subset": ["tfl-ae-soc-pt[subset=serious][cut=final]"],
                                     "cut": ["tfl-ae-soc-pt[subset=serious][cut=final]"]}


VITALS = {"Out14-3-3-1a": variant("tfl-vitals-by-visit", {"component": "horizontal"}),
          "Out14-3-3-1b": variant("tfl-vitals-by-visit", {"component": "vertical"}),
          "Out14-3-1-1": OVERVIEW}


def test_a_cut_takes_every_component_of_a_table_or_none():
    assert outputid.cut_problems(VITALS, ["Out14-3-1-1"]) == []
    assert outputid.cut_problems(VITALS, ["Out14-3-3-1a", "Out14-3-3-1b"]) == []
    assert outputid.cut_problems(VITALS, list(VITALS)) == []
    # Planted: the cut that takes the first component.
    assert outputid.cut_problems(VITALS, ["Out14-3-1-1", "Out14-3-3-1a"]) == [
        "tfl-vitals-by-visit is one table in 2 components: the cut takes Out14-3-3-1a and "
        "leaves Out14-3-3-1b; take every component or none"]
    assert outputid.cut_problems(VITALS, ["Out14-3-3-1b"]) != []


def test_a_cut_names_outputs_of_the_kit_each_once():
    assert outputid.cut_problems(VITALS, ["Out14-9-9"]) == ["the kit has no output Out14-9-9"]
    assert outputid.cut_problems(VITALS, ["Out14-3-1-1", "Out14-3-1-1"]) == [
        "the output Out14-3-1-1 is taken twice"]


def test_two_variants_of_a_family_are_two_tables_and_a_cut_may_take_one():
    weeks = {f"Out14-3-0{n}": variant("custom:adas-cog-ancova", {"period": f"week-{week}"})
             for n, week in ((1, 24), (3, 8), (5, 16))}
    assert outputid.cut_problems(weeks, ["Out14-3-01"]) == []
    assert len(outputid.tables(weeks)) == 3


def test_the_outputs_of_a_kit_are_told_apart_by_their_variant_ids():
    assert outputid.identity_problems(VITALS) == []
    twice = {**VITALS, "Out14-3-1-2": OVERVIEW}
    assert outputid.identity_problems(twice) == [
        "the outputs Out14-3-1-1, Out14-3-1-2 have one variant ID, tfl-ae-summary"]
    # A table is whole or printed in components, not both.
    mixed = {"a": variant("tfl-vitals-by-visit"), "b": VITALS["Out14-3-3-1b"]}
    assert outputid.identity_problems(mixed) == [
        "tfl-vitals-by-visit: a is the whole table, and b a component of it"]
