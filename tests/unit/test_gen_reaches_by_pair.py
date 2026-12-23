"""The condition of a row of REACHES by pair of alternatives, keyed by the kit's catalog
(catalog-5a; ADR-051, decision 3b; the base session's answer of 2026-12-21, option A).

catalog@5's probe randomized_without_disposition_or_dose plants a randomized subject never
dosed and without a disposition event: ADSL holds it under all_dm, exclude_screen_failures
and randomized_or_dosed, and not under disposition_or_dosed, and only a table on the
randomized set under all_randomized counts it. So the row of pop.adsl.subjects of a kit of
catalog@5 holds by pair: those three pairs on such a table, and the other three never
(SME-131). A row of one condition keeps its form, and every row of a kit of catalog@4 stays
as it is, byte for byte: the rows are keyed by the catalog the kit names
(`probes.catalog_number`), never by the default pair (`versions.DEFAULT_CATALOG`). The pin
`probes.READ_NEVER_SEPARATED` stays whole for catalog@4 and is keyed by pair for catalog@5;
the coverage of gen-2a and gen-2b (`gate2.coverage`) and of gen-2c (`gate2c.coverage`)
holds each pair claimed to a kit that separates it.

Planted (rule R5): a row of catalog@5 keyed at version 4; a pair claimed and separated in
no kit; a pair pinned as never separated that a kit separates; the subject with a
disposition event.
"""

from __future__ import annotations

import hashlib
import json
from itertools import combinations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import versions
from specfirst.gen import (
    decisions,
    gate2,
    gate2c,
    gold,
    kits,
    pgfix,
    present,
    probes,
    reaches,
    reference,
    scopes,
    sdtm,
    study,
    verify,
)
from specfirst.machine.canonical import write_json

FIFTH = ("catalog@5", "open-default@5")
SUBJECTS = "pop.adsl.subjects"
PROBE = "randomized_without_disposition_or_dose"
RULES = ("all_dm", "exclude_screen_failures", "disposition_or_dosed", "randomized_or_dosed")
TOLD_APART = {frozenset(pair) for pair in (
    ("all_dm", "disposition_or_dosed"), ("exclude_screen_failures", "disposition_or_dosed"),
    ("disposition_or_dosed", "randomized_or_dosed"))}
NEVER_PAIRS = {frozenset(pair) for pair in combinations(RULES, 2)} - TOLD_APART
NEVER = {"never": True}
ALL_RANDOMIZED = {"rule": "all_randomized"}
WITH_POSTBASELINE = {"rule": "randomized_with_postbaseline", "test": "SYSBP"}

# The rows of a kit of catalog@4 before catalog-5a: the sha256 of the canonical JSON (sorted
# keys, no spaces) of `probes.REACHES` and of `reaches.REACHES_M1` on 16c008d0.
REACHES_V4 = "b7976f151ababf774fbfc433fa34f1ffd11f9824e5ddd0806ab82f291208b08e"
REACHES_M1_V4 = "b6d416ffd38057c1f9caf4989865783b5b38973a7e92e979e135be7e2e89d515"


def _sha(value: object) -> str:
    text = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def _bytes(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


@pytest.fixture(scope="module")
def catalog5(root):
    return catalogs.load(catalogs.default_dir(root, FIFTH[0]))


# ---- the rows of a kit of catalog@4 stay as they are ------------------------------------


def test_a_kit_of_catalog_4_keeps_its_rows_byte_for_byte(monkeypatch):
    assert _sha(probes.REACHES) == REACHES_V4
    assert _sha(reaches.REACHES_M1) == REACHES_M1_V4
    for number in (3, 4):
        assert _sha(probes.rows(number)) == REACHES_V4
        assert _sha(reaches.tables(number)) == REACHES_M1_V4
    # The rows a log of probes repeats are keyed by the catalog the design names, never
    # by the default pair: a kit of catalog@4 keeps them once catalog@5 is the default.
    monkeypatch.setattr(versions, "DEFAULT_CATALOG", FIFTH[0])
    monkeypatch.setattr(versions, "DEFAULT_HOUSE", FIFTH[1])
    four = {"catalog": "specfirst-m1 4"}
    assert _sha(probes._reach_rows(four)) == REACHES_V4
    m1 = probes._reach_rows({**four, "scope": scopes.M1})
    assert m1 == {entry_id: {family: table[entry_id] for family, table in
                             reaches.REACHES_M1.items() if entry_id in table}
                  for entry_id in m1}
    assert SUBJECTS in m1 and "pairs" not in m1[SUBJECTS]["tfl-ae-summary"]
    five = {"catalog": "specfirst-m1 5"}
    assert probes._reach_rows(five)[SUBJECTS] == probes.rows(5)[SUBJECTS]
    assert probes._reach_rows({**five, "scope": scopes.M1})[SUBJECTS]["tfl-demographics"] \
        == probes.rows(5)[SUBJECTS]
    # Planted: the row of catalog@5 keyed at version 4 changes the rows of catalog@4.
    monkeypatch.setitem(probes.BY_CATALOG, 4, probes.BY_CATALOG[5])
    assert _sha(probes.rows(4)) != REACHES_V4
    assert _sha(reaches.tables(4)) != REACHES_M1_V4
    assert _sha(probes._reach_rows(four)) != REACHES_V4


def test_the_catalog_of_a_design_is_the_number_of_its_label():
    assert probes.catalog_number({"catalog": "specfirst-m1 5"}) == 5
    assert probes.catalog_number({"catalog": "specfirst-m1 4"}) == 4
    for label in (None, "", "specfirst-m1"):
        with pytest.raises(ValueError):
            probes.catalog_number({"catalog": label})


def test_a_row_of_one_condition_keeps_its_form_and_its_bytes():
    five, four = probes.rows(5), probes.REACHES
    assert list(five) == list(four)
    assert [entry_id for entry_id in five if _bytes(five[entry_id]) != _bytes(four[entry_id])] \
        == [SUBJECTS]
    changed = sorted((family, entry_id) for family, table in reaches.tables(5).items()
                     for entry_id, row in table.items()
                     if _bytes(row) != _bytes(reaches.REACHES_M1[family][entry_id]))
    assert changed == [(family, SUBJECTS) for family in sorted(reaches.REACHES_M1)]
    assert all(list(reaches.tables(5)[family]) == list(table)
               for family, table in reaches.REACHES_M1.items())


# ---- the row by pair of catalog@5 -------------------------------------------------------


def test_a_pair_takes_its_own_condition_and_any_other_the_row_s():
    row = {"when": NEVER, "pairs": [{"between": ["a", "b"], "when": {"always": True}}],
           "note": "planted"}
    assert probes.pair_condition(row, "a", "b") == {"always": True}
    assert probes.pair_condition(row, "b", "a") == {"always": True}
    assert probes.pair_condition(row, "a", "c") == NEVER
    assert probes.pair_condition({"when": NEVER}, "a", "b") == NEVER
    assert probes.reaches("x", "b", "a", {}, {}, {"x": row})
    assert not probes.reaches("x", "a", "c", {}, {}, {"x": row})


def _tables_with_the_row(version: int) -> dict[str, dict]:
    found = {"slice": probes.rows(version)}
    found.update({family: table for family, table in reaches.tables(version).items()
                  if SUBJECTS in table})
    return found


def test_the_row_of_catalog_5_tells_apart_the_three_pairs_on_the_randomized_set_alone(
        catalog5):
    assert tuple(alternative.id for alternative in catalog5.entries[SUBJECTS].alternatives) \
        == RULES
    tables = _tables_with_the_row(5)
    assert set(tables) == {"slice", *reaches.REACHES_M1}
    for where, table in tables.items():
        for population in ("safety", "randomized", "efficacy"):
            for rule in (ALL_RANDOMIZED, WITH_POSTBASELINE):
                values = {"tfl.population": {"rule": population}, "pop.randomized.rule": rule}
                for first, second in combinations(RULES, 2):
                    wanted = frozenset((first, second)) in TOLD_APART and \
                        population == "randomized" and rule == ALL_RANDOMIZED
                    assert probes.reaches(SUBJECTS, first, second, values, {}, table) \
                        is wanted, (where, population, rule["rule"], first, second)
    # Catalog@4 says never for every pair, in every table.
    for where, table in _tables_with_the_row(4).items():
        assert table[SUBJECTS]["when"] == NEVER and "pairs" not in table[SUBJECTS], where


def test_every_family_whose_table_has_the_randomized_set_takes_the_same_row():
    families = [family for family, table in reaches.tables(5).items()
                if "pop.randomized.rule" in table]
    assert sorted(families) == sorted(reaches.REACHES_M1)
    for family in families:
        assert reaches.tables(5)[family][SUBJECTS] == probes.rows(5)[SUBJECTS]
        assert reaches.condition(family, SUBJECTS, 5) == probes.rows(5)[SUBJECTS]
        values = {"tfl.population": {"rule": "randomized"}, "pop.randomized.rule": ALL_RANDOMIZED}
        assert reaches.claimed(family, SUBJECTS, values, {}, 5)
        assert not reaches.claimed(family, SUBJECTS, values, {}, 4)
        assert not reaches.claimed(family, SUBJECTS, {**values, "tfl.population": {
            "rule": "safety"}}, {}, 5)


def test_the_rows_of_catalog_5_fit_its_catalog(catalog5):
    assert reaches.problems(catalog5) == []
    # Planted: a pair that names no alternative of the entry.
    row = probes.rows(5)[SUBJECTS]
    broken = {**row, "pairs": [*row["pairs"], {"between": ["all_dm", "planted_rule"],
                                               "when": NEVER}]}
    table = {**reaches.tables(5)["tfl-ae-summary"], SUBJECTS: broken}
    found = reaches.row_problems(catalog5, "tfl-ae-summary", table)
    assert found == [f"tfl-ae-summary, {SUBJECTS}: {SUBJECTS} has no alternative planted_rule"]


# ---- the pin, whole for catalog@4 and by pair for catalog@5 -----------------------------


def test_the_pin_is_whole_for_catalog_4_and_by_pair_for_catalog_5():
    assert probes.read_never_separated(4) == probes.READ_NEVER_SEPARATED == {SUBJECTS: "SME-131"}
    pinned = probes.read_never_separated(5)[SUBJECTS]
    assert pinned == {pair: "SME-131" for pair in NEVER_PAIRS}
    # Each pair pinned says never in the slice and in every table of m1 that names the
    # entry, and each pair a row by pair says never of is pinned (review pass 7, P7-3).
    for where, table in _tables_with_the_row(5).items():
        row = table[SUBJECTS]
        never = {frozenset(pair) for pair in combinations(RULES, 2)
                 if probes.pair_condition(row, *pair) == NEVER}
        assert never == set(pinned), where


# ---- the probe planted on a study of catalog@5, and the tables it tells apart ----------


@pytest.fixture(scope="module")
def twin5(root, catalog5):
    """The twin of a slice study of catalog@5 on the randomized set under all_randomized,
    with the vector of the house open-default@5 drawn around it."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(versions, "DEFAULT_CATALOG", FIFTH[0])
        patch.setattr(versions, "DEFAULT_HOUSE", FIFTH[1])
        house = houses.load(houses.default_dir(root, FIFTH[1]))
        seed = "reaches-by-pair-1"
        design = pgfix.sample(seed, study.catalog_label(catalog5))
        values = kits.draw_values(catalog5, house, design, seed, "dev", {
            "tfl.population": "randomized", "pop.randomized.rule": "all_randomized"})
        people, log = study.simulate(design, catalog5, seed, "twin", values=values)
    return design, values, log, sdtm.build(design, people)


def test_the_probe_is_planted_and_found_in_a_study_of_catalog_5(twin5):
    design, values, log, tables = twin5
    record = next(line for line in log if line["probe"] == PROBE)
    assert record["separates"] == {SUBJECTS: [
        ["all_dm", "disposition_or_dosed"], ["exclude_screen_failures", "disposition_or_dosed"],
        ["disposition_or_dosed", "randomized_or_dosed"]]}
    assert record["reaches"] == {SUBJECTS: probes.rows(5)[SUBJECTS]}
    assert len(record["subjects"]) == 1
    assert present.find(record, tables, design) == []
    # Planted: the subject of randomized_never_dosed has a disposition event.
    other = next(line for line in log if line["probe"] == "randomized_never_dosed")
    problems = present.find({**record, "subjects": other["subjects"]}, tables, design)
    assert problems == [f"{other['subjects'][0]}: a disposition event"]


def test_the_finder_refuses_a_subject_the_probe_does_not_describe(twin5):
    """Planted in the data of the probe's own subject: an exposure record, no randomization
    record, no planned arm (review of catalog-5a, F2)."""
    design, _, log, tables = twin5
    record = next(line for line in log if line["probe"] == PROBE)
    subject = record["subjects"][0]
    dosed = next(row for row in tables["EX"] if row["USUBJID"] != subject)
    planted = {
        "an exposure record": {"EX": [*tables["EX"], {**dosed, "USUBJID": subject}]},
        "no randomization record": {"DS": [row for row in tables["DS"] if not (
            row["USUBJID"] == subject and row["DSDECOD"] == "RANDOMIZED")]},
        "ARMCD is missing": {"DM": [{**row, "ARMCD": ""} if row["USUBJID"] == subject else row
                                    for row in tables["DM"]]}}
    for why, change in planted.items():
        assert present.find(record, {**tables, **change}, design) == [f"{subject}: {why}"], why


def test_the_probe_tells_apart_the_three_pairs_on_the_randomized_set_alone(twin5):
    """The reference on the twin under each rule of the entry: the adverse event summary
    differs exactly for the three pairs with disposition_or_dosed, on the randomized set
    under all_randomized, and not on another set (what the row of catalog@5 says)."""
    design, values, _, tables = twin5
    arms = reference.arms_from(gold.arms_of(design, values))

    def view(rule: str, **changes: dict) -> dict | None:
        changed = {**values, **changes, SUBJECTS: {"rule": rule}}
        return verify.reference_view(reference.table(tables, changed, arms, 5))

    for changes, told_apart in (({}, TOLD_APART),
                                ({"pop.randomized.rule": WITH_POSTBASELINE}, set()),
                                ({"tfl.population": {"rule": "safety"}}, set())):
        views = {rule: view(rule, **changes) for rule in RULES}
        found = {frozenset((first, second)) for first, second in combinations(RULES, 2)
                 if views[first] != views[second]}
        assert found == told_apart, changes


# ---- the coverage of gen-2a and gen-2b, and of gen-2c, by pair --------------------------


def _item(unit: str, separated: set[frozenset]) -> dict:
    pairs = [{"first": first, "second": second, "gold": first == RULES[0],
              "separated": frozenset((first, second)) in separated, "claimed": False,
              "refused": [], "outputs": {}} for first, second in combinations(RULES, 2)]
    whole = all(pair["separated"] for pair in pairs if pair["gold"])
    return {"id": SUBJECTS, "unit": unit, "read": True, "outputs": [], "applicable": False,
            "identifiable": "separated" if whole else "unseparated", "reason": "",
            "gold": RULES[0], "pairs": pairs}


def _write(folder, matrices) -> None:
    for number, items in enumerate(matrices, 1):
        write_json(gate2.kit_folder(folder, number) / kits.IDENTIFIABILITY,
                   {"data": "twin", "outputs": [], "summary": {}, "decisions": items})


@pytest.fixture
def kits_of_catalog_5(monkeypatch, catalog5):
    """Every kit names catalog@5 in its design and makes pop.adsl.subjects."""
    monkeypatch.setattr(gate2.designs, "load", lambda path: {"catalog": "specfirst-m1 5"})
    monkeypatch.setattr(gate2.decisions, "entries",
                        lambda catalog_, design: [catalog5.entries[SUBJECTS]])


def test_a_gate_takes_the_kits_of_one_catalog():
    """Planted: a kit of catalog@4 among those of catalog@5 (review of catalog-5a, F2)."""
    four, five = {"catalog": "specfirst-m1 4"}, {"catalog": "specfirst-m1 5"}
    assert gate2.one_catalog([five, five]) == 5 and gate2.one_catalog([four]) == 4
    with pytest.raises(ValueError, match=r"name the catalogs \[4, 5\]"):
        gate2.one_catalog([five, four, five])


# ---- P4 of m1 by pair -------------------------------------------------------------------


class Bench:
    """A stand-in for gold.Workbench: the grid of the summary follows the rule of
    pop.adsl.subjects, `disposition_or_dosed` alone apart."""

    runs = 0

    def __init__(self, *args, **options):
        pass

    def show(self, records, arms):
        rule = next(r["value"]["rule"] for r in records if r["id"] == SUBJECTS)
        text = "47" if rule == "disposition_or_dosed" else "48"
        grid = {"columns": [{"label": "A"}],
                "rows": [{"label": "Any", "cells": [{"text": text}]}]}
        return type("Shown", (), {"grids": {"Out_AE": grid}})()


@pytest.mark.parametrize("version, claimed", [(5, TOLD_APART), (4, set())])
def test_p4_of_m1_claims_the_pairs_of_the_catalog_of_the_design(
        root, catalog5, monkeypatch, version, claimed):
    """`verify.mutate_outputs` takes the rows of the catalog the design names, and of a row
    by pair the condition of the pair (review of catalog-5a, F2). On the randomized set
    under all_randomized a kit of catalog@5 claims the three pairs with
    disposition_or_dosed; planted, the same outputs under a design that names catalog@4
    claim none, and the pairs that change the summary are defects."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(versions, "DEFAULT_CATALOG", FIFTH[0])
        patch.setattr(versions, "DEFAULT_HOUSE", FIFTH[1])
        house = houses.load(houses.default_dir(root, FIFTH[1]))
        seed = kits.kit_seed("gen-1b", 1)
        scenario = decisions.m1_scenario(0)
        design, _ = kits.sample_design(seed, study.catalog_label(catalog5), "train", scenario,
                                       scopes.M1)
        vector = kits.draw_vector(catalog5, house, design, seed, "train", scenario["values"])
    family = scopes.SLICE_OUTPUT
    vector[("tfl.population", family)] = {"rule": "randomized"}
    vector[("pop.randomized.rule", UNIT)] = ALL_RANDOMIZED
    vector[(SUBJECTS, UNIT)] = {"rule": RULES[0]}
    monkeypatch.setattr(gold, "Workbench", Bench)
    name = gold.decision_id({"id": SUBJECTS, "unit": UNIT}, catalog5)
    matrix, defects, unfit = verify.mutate_outputs(
        root, catalog5, house, root, "twin", {**design, "catalog": f"specfirst-m1 {version}"},
        scopes.records_of(vector, catalog5), {name: {"Out_AE": ["adam:ADSL.USUBJID"]}},
        {family: "Out_AE"}, [{"data": "twin", "parameters": {}}], root,
        only={(SUBJECTS, UNIT)}, variant_reads=lambda shown, key, output: True)
    pairs = matrix["decisions"][0]["pairs"]
    assert {frozenset((pair["first"], pair["second"])) for pair in pairs
            if pair["claimed"]} == claimed
    assert {frozenset((pair["first"], pair["second"])) for pair in pairs
            if pair["separated"]} == TOLD_APART
    assert unfit == [] and len(defects) == (0 if version == 5 else 1)


PINNED_5 = ("read, never separated, pinned: pop.adsl.subjects (SME-131: "
            "all_dm|exclude_screen_failures, all_dm|randomized_or_dosed, "
            "exclude_screen_failures|randomized_or_dosed)")
UNIT = "mod-populations"


@pytest.mark.parametrize("module, name", [(gate2, SUBJECTS), (gate2c, f"{SUBJECTS}@{UNIT}")])
def test_a_pair_claimed_and_separated_in_some_kit_is_no_hole(
        catalog5, tmp_path, kits_of_catalog_5, module, name):
    _write(tmp_path, [[_item(UNIT, set())], [_item(UNIT, TOLD_APART)]])
    lines, holes = module.coverage(catalog5, tmp_path, 2)
    assert holes == []
    assert PINNED_5 in lines


@pytest.mark.parametrize("module, name", [(gate2, SUBJECTS), (gate2c, f"{SUBJECTS}@{UNIT}")])
def test_a_pair_claimed_and_separated_in_no_kit_is_a_hole(
        catalog5, tmp_path, kits_of_catalog_5, module, name):
    some = TOLD_APART - {frozenset(("all_dm", "disposition_or_dosed"))}
    _write(tmp_path, [[_item(UNIT, set())], [_item(UNIT, some)]])
    _, holes = module.coverage(catalog5, tmp_path, 2)
    assert holes == [f"{name}: all_dm and disposition_or_dosed are separated in no kit"]


@pytest.mark.parametrize("module, name", [(gate2, SUBJECTS), (gate2c, f"{SUBJECTS}@{UNIT}")])
def test_a_pair_pinned_as_never_separated_that_a_kit_separates_is_a_hole(
        catalog5, tmp_path, kits_of_catalog_5, module, name):
    one = frozenset(("all_dm", "exclude_screen_failures"))
    _write(tmp_path, [[_item(UNIT, TOLD_APART)], [_item(UNIT, TOLD_APART | {one})]])
    lines, holes = module.coverage(catalog5, tmp_path, 2)
    assert holes == [f"{name}: all_dm and exclude_screen_failures: pinned as never separated "
                     "(SME-131), and kits [2] separate them"]
    assert ("read, never separated, pinned: pop.adsl.subjects (SME-131: "
            "all_dm|randomized_or_dosed, exclude_screen_failures|randomized_or_dosed)") in lines


@pytest.mark.parametrize("module, name", [(gate2, SUBJECTS), (gate2c, f"{SUBJECTS}@{UNIT}")])
def test_a_pair_a_row_says_never_of_and_no_pin_names_is_a_hole(
        catalog5, tmp_path, kits_of_catalog_5, monkeypatch, module, name):
    monkeypatch.setitem(probes._PINNED_BY_PAIR, 5, {SUBJECTS: {
        pair: "SME-131" for pair in NEVER_PAIRS
        if pair != frozenset(("all_dm", "randomized_or_dosed"))}})
    _write(tmp_path, [[_item(UNIT, TOLD_APART)]] * 2)
    _, holes = module.coverage(catalog5, tmp_path, 2)
    assert holes == [f"{name}: all_dm and randomized_or_dosed: the log says the output never "
                     "tells them apart, and no pin names the pair"]
