"""The generator's reference from version 5 (open-default@5, part catalog-5a; ADR-051,
decisions 3c and 3d), held against version 4 on the same data (rule R5).

c. A column without subjects (ADR-003, amendment under ADR-051; SME-132): the four layouts
   of open-default@5 name the subjects of a column, and where they are 0 a cell shows only
   its parts that have a value: a count with its percent the count alone ("0", and "0 0"
   with the count of events), a statistic the layout's missing text "". Every other column
   keeps its cells, a percentage over no subject with data too (tfl.denominator
   subjects_with_data): the rule is keyed on the subjects of the column, never on the
   denominator of a percentage. tests/unit/test_gen_subjects_v5.py holds this reference
   equal to the grids of specfirst.machine.grid.
d. An unscheduled visit not written in capitals (SME-134): a visit is unscheduled when its
   name holds UNSCHED, Unsched or unsched, as both matches of the house's ADVS read it: the
   flag _SCHED of the layer for an SDTM without VISITDY, and the match behind
   `_VISITDY IS NOT NULL` in the parent spec, which also needs a planned study day.

The reference takes the catalog's version (None: the default pair's, version 4 until part
catalog-5d), so no kit of version 4 changes.
"""

from __future__ import annotations

from fractions import Fraction

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, gold, kits, reference, scopes, sdtm, study, verify
from specfirst.gen import reference_demog as demog
from specfirst.gen import reference_socpt as socpt
from specfirst.gen import reference_vitals as vitals
from specfirst.gen.reference import Person

MAKERS = {scopes.SLICE_OUTPUT: reference.table, "tfl-ae-soc-pt": socpt.table,
          "tfl-demographics": demog.table, "tfl-vitals-by-visit": vitals.table}
ALWAYS = {"rule": "one_decimal_always", "decimals": 1}
ZERO_BLANK = {"rule": "one_decimal_zero_blank", "decimals": 1}
# The cases of each family: the view's changes.
CASES = {
    scopes.SLICE_OUTPUT: [{"tfl.percent.format": ALWAYS}, {"tfl.percent.format": ZERO_BLANK}],
    "tfl-ae-soc-pt": [{"tfl.percent.format": ALWAYS,
                       "tfl.ae.socpt.counts": {"rule": "subjects_and_events"}},
                      {"tfl.percent.format": ZERO_BLANK,
                       "tfl.ae.socpt.counts": {"rule": "subjects"}}],
    "tfl-demographics": [{"tfl.percent.format": ALWAYS,
                          "tfl.demog.stats": {"rule": "with_quartiles"},
                          "tfl.tests.include": {"rule": "none"}},
                         {"tfl.percent.format": ZERO_BLANK,
                          "tfl.demog.stats": {"rule": "n_mean_sd_median_min_max"},
                          "tfl.tests.include": {"rule": "anova_chisq"}}],
    "tfl-vitals-by-visit": [{"tfl.vs.layout": {"rule": "stacked"}},
                            {"tfl.vs.layout": {"rule": "side_by_side"}}],
}


@pytest.fixture(scope="module")
def made(root):
    """A kit of the scope m1 with every subject of its last planned arm taken out of the
    data, so that arm is a column of 0 under either grouping: the design, the view of each
    family, the tables, the arms and the label of the empty column."""
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    seed = kits.kit_seed("gen-1b", 1)
    scenario = decisions.m1_scenario(0)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), kits.split_of(1),
                                   scenario, scopes.M1)
    vector = kits.draw_vector(catalog, house, design, seed, kits.split_of(1),
                              scenario["values"])
    people, _ = study.simulate(design, catalog, seed, "twin", vector=vector)
    arms = reference.arms_from(gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT)))
    tables = sdtm.build(design, people)
    gone = arms[-1]
    left = {row["USUBJID"] for row in tables["DM"]
            if row.get("ARM") in gone.names or row.get("ACTARM") in gone.names}
    assert left, "the last arm has subjects to take out"
    tables = {name: [row for row in rows if row.get("USUBJID") not in left]
              for name, rows in tables.items()}
    views = {family: {**scopes.view(vector, family), "tfl.output.include": {"rule": "included"}}
             for family in MAKERS}
    return design, views, tables, arms


def _empty(found: reference.Table) -> list[int]:
    """The places of the shown columns of a column without subjects (side by side, both
    columns of its group)."""
    places = [n for n, text in enumerate(found.header) if text == "(N=0)"]
    if len(found.columns) == 2 * len(found.counts["N"]):    # side by side
        places = [m for n in places for m in (n, n + 1)]
    return places


@pytest.mark.parametrize("family", list(MAKERS))
def test_a_column_without_subjects_shows_only_the_parts_that_have_a_value(made, family):
    design, views, tables, arms = made
    seen_old = set()
    for changes in CASES[family]:
        view = {**views[family], **changes}
        old = MAKERS[family](tables, view, arms, 4)
        new = MAKERS[family](tables, view, arms, 5)
        assert MAKERS[family](tables, view, arms) == old     # the default pair's version
        assert (new.columns, new.header, new.counts) == (old.columns, old.header, old.counts)
        assert [label for label, _ in new.rows] == [label for label, _ in old.rows]
        empty = _empty(new)
        assert empty, "the table has a column without subjects"
        for (label, before), (_, after) in zip(old.rows, new.rows, strict=True):
            for place, (one, two) in enumerate(zip(before, after, strict=True)):
                if place not in empty:
                    assert two == one, (label, place)
                    continue
                assert two in ("", "0", "0 0"), (label, two)
                seen_old.add(one)
    # Version 4 shows the parts that have no value ("0 ", " ()", ", ") in some case.
    assert seen_old - {"", "0", "0 0"}, seen_old


def test_the_rule_is_keyed_on_the_subjects_of_a_column_not_on_a_denominator():
    """tfl.denominator subjects_with_data: column A has a subject without the
    characteristic, so its percentage has no subject with data and keeps its form "0 ";
    column C has no subject and shows the count alone from version 5."""
    a1, b1 = Person("A1"), Person("B1")
    of = {"A1": None, "B1": "F"}
    members = [(a1, "A"), (b1, "B")]
    groups = [("A", {"A"}), ("B", {"B"}), ("C", {"C"})]
    values = {"tfl.denominator": {"rule": "subjects_with_data"}, "tfl.percent.format": ALWAYS,
              "tfl.rounding.rule": {"rule": "half_away_from_zero"}}
    rows = {version: demog._categorical("SEX", of, members, groups, [1, 1, 0], values, None,
                                        version) for version in (4, 5)}
    assert rows[4] == [("F", ["0 ", "1 (100.0)", "0 "])]
    assert rows[5] == [("F", ["0 ", "1 (100.0)", "0"])]
    found = {version: demog._continuous(
        "AGE", {"A1": None, "B1": Fraction(40)}, members, groups,
        {**values, "tfl.demog.stats": {"rule": "n_mean_sd_median_min_max"},
         "tfl.decimals.rule": {"rule": "relative_to_data"},
         "tfl.quantile.definition": {"rule": "r7"}}, False, [1, 1, 0], version)
        for version in (4, 5)}
    # A, with a subject and no value, keeps " ()"; B, one value and no standard deviation,
    # keeps "40.0 ()"; C, without a subject, shows "".
    for place in (0, 1):
        assert [texts[place] for _, texts in found[5]] == [texts[place]
                                                          for _, texts in found[4]]
    assert [texts[0] for _, texts in found[5]] == ["0", " ()", "", ", "]
    assert [texts[2] for _, texts in found[5]] == ["0", "", "", ""]
    assert [texts[2] for _, texts in found[4]][1:] == [" ()", "", ", "]


@pytest.mark.parametrize("name, five, four", [
    ("UNSCHEDULED 2.1", False, False),
    ("Unscheduled 2.1", False, True),
    ("unscheduled", False, True),
    ("UnScheduled 2.1", True, True),     # a fourth spelling: the known gap of SME-134
    ("WEEK 2", True, True),
])
def test_a_visit_named_unsched_in_three_spellings_is_unscheduled(name, five, four):
    row = {"VISIT": name}
    # Without VISITDY: the flag _SCHED of the layer.
    assert vitals.scheduled(row, 5) is five
    assert vitals.scheduled(row, 4) is four
    assert vitals.scheduled(row) is four                 # the default pair's version
    # With VISITDY: the parent spec of ADVS needs a planned study day, then reads the name
    # as the layer does (ADR-051, decision 3d: both matches).
    assert vitals.scheduled({**row, "VISITDY": None}, 5) is False
    assert vitals.scheduled({**row, "VISITDY": None}, 4) is False
    assert vitals.scheduled({**row, "VISITDY": 15}, 5) is five
    assert vitals.scheduled({**row, "VISITDY": 15}, 4) is four


@pytest.mark.parametrize("name, five, four", [("UNSCHEDULED", True, True),
                                              ("Unscheduled", True, False),
                                              ("unscheduled", True, False)])
def test_the_table_of_vital_signs_reads_the_three_spellings(made, name, five, four):
    """The version reaches the name of a visit through the table (review of catalog-5a, F2):
    an SDTM without VISITDY, whose unscheduled visits are left out by their names, gives the
    same table in each spelling under version 5, and in capitals alone under version 4."""
    design, views, tables, arms = made
    windows = {slot: given[0] for slot, given in decisions.slot_values(
        "bds.window.table", "midpoint_windows", design, {}).items()}
    view = {**views["tfl-vitals-by-visit"], "bds.unscheduled.use": {"rule": "excluded"},
            "bds.window.table": {"rule": "midpoint_windows", **windows},
            "bds.window.tiebreak": {"rule": "last_record"}}

    def table(spelled: str, version: int) -> dict:
        rows = [{key: value.replace("UNSCHEDULED", spelled) if key == "VISIT" else value
                 for key, value in row.items() if key != "VISITDY"} for row in tables["VS"]]
        assert any(spelled in row["VISIT"] for row in rows)
        return verify.reference_view(vitals.table({**tables, "VS": rows}, view, arms, version))

    assert (table(name, 5) == table("UNSCHEDULED", 5)) is five
    assert (table(name, 4) == table("UNSCHEDULED", 4)) is four
