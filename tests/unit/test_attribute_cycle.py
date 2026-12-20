"""The far end of the data on a cell's path when the differing columns lie upstream of each
other (catalog-4d2; base, 2026-12-20).

catalog@4's row template `subjects` makes ADSL's keys depend on the columns it selects by
(ARMCD, RANDFL), which depend on the keys: a candidate whose ADSL holds other subjects
differs in every column of ADSL, and no differing column is free of a differing column
upstream. `attribute._other_data` took the first such free column and raised IndexError
(arm S at stage C of read-2a's kit). Where there is none, the far end is the first, sorted,
of the columns that lie upstream of each other with no differing column upstream outside
them; where there is one, nothing changes.
"""

from __future__ import annotations

from specfirst.score import attribute

KEY = ("pop.adsl.subjects", "mod-populations")
OTHER = ("tfl.population", "tfl-ae-summary")


def _walk(reach: dict[str, set[str]], changes: dict[tuple, set[str]]) -> attribute._Walk:
    differing = sorted(reach) + sorted(set().union(*reach.values()))
    return attribute._Walk(gold=None, candidate=None, differing=list(changes),
                           changes=changes, adam={column: 1 for column in differing},
                           ard={}, reach=reach, gold_event=None, candidate_event=None)


def test_a_cycle_of_differing_columns_has_its_first_column_as_the_far_end():
    keys, arm, flag, used = ("adam:ADSL.USUBJID", "adam:ADSL.ARMCD", "adam:ADSL.RANDFL",
                             "adam:ADSL.EFFFL")
    reach = {keys: {arm, flag}, arm: {keys, flag}, flag: {keys, arm},
             used: {keys, arm, flag}}
    walk = _walk(reach, {KEY: {arm}, OTHER: {used}})
    found = attribute._other_data(walk, {used})
    assert found == (arm, (KEY,), (used, flag, keys))


def test_a_column_free_of_differing_columns_upstream_is_the_far_end_as_before():
    source, derived = "adam:ADSL.TRTSDT", "adam:ADSL.SAFFL"
    walk = _walk({derived: {source}, source: set()}, {KEY: {source}, OTHER: {derived}})
    assert attribute._other_data(walk, {derived}) == (source, (KEY,), (derived,))
