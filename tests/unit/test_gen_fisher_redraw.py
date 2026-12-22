"""A kit of m1 whose demographics table Fisher's exact test cannot sum draws its design
again (`kits.m1_design`; ADR-048, decision 5 and its amendment of gen-2c)."""
from __future__ import annotations

import functools
import itertools

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import (
    decisions,
    exact,
    gold,
    kits,
    probes,
    reaches,
    reference,
    reference_demog,
    scopes,
    sdtm,
    study,
)
from specfirst.machine import methods as machine_methods
from specfirst.paths import repo_root

ROOT = repo_root()
CATALOG = catalogs.load(catalogs.default_dir(ROOT))
HOUSE = houses.load(houses.default_dir(ROOT))
LABEL = study.catalog_label(CATALOG)
# A small table of counts for the bounds: 2 rows, 3 columns.
TABLE = [[3, 1, 2], [1, 4, 2]]


def _kit(seed: str, number: int) -> tuple[str, str, dict]:
    return (kits.kit_seed(seed, number), kits.split_of(number),
            decisions.m1_scenario(kits.scenario_of(seed, number)))


def _first(seed: str, split: str, scenario: dict) -> tuple[dict, int, scopes.Vector]:
    design, drawn = kits.sample_design(seed, LABEL, split, scenario, scopes.M1)
    return design, drawn, kits.draw_vector(CATALOG, HOUSE, design, seed, split,
                                           scenario["values"])


@functools.cache
def _kit_2() -> tuple[dict, int, scopes.Vector, list[tuple[int, str, str]]]:
    """`kits.m1_design` of kit 2 of gen-2c, once for the tests that read it."""
    seed, split, scenario = _kit("gen-2c", 2)
    return kits.m1_design(CATALOG, HOUSE, seed, LABEL, split, scenario)


def _walks(design: dict, seed: str, vector: scopes.Vector) -> list[int]:
    """The walk sizes of the tables the demographics table compares, on both datasets."""
    view = scopes.view(vector, "tfl-demographics")
    arms = [reference.Arm(arm["code"], arm["dose"], tuple(arm["names"]))
            for arm in gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT))]
    sizes = []
    for which in study.PLACES:
        people, _ = study.simulate(design, CATALOG, seed, which, study.VISIBLE_SHARE,
                                   scopes.view(vector, scopes.SLICE_OUTPUT), vector)
        sizes += [exact.walk_size(counts) for _, counts in
                  reference_demog.fisher_tables(sdtm.build(design, people), view, arms,
                                                probes.catalog_number(design))]
    return sizes


def _tables_with_margins(table: list[list[int]]) -> int:
    """By brute force: the tables of whole numbers with the row and column totals of
    `table`, which the engines count against their bound."""
    rows = [sum(row) for row in table]
    found = 0

    def fill(i: int, left: list[int]) -> None:
        nonlocal found
        if i == len(rows) - 1:
            found += 1  # the last row is what the columns have left
            return
        for row in itertools.product(*[range(total + 1) for total in left]):
            if sum(row) == rows[i]:
                fill(i + 1, [total - count for total, count in zip(left, row, strict=True)])

    fill(0, [sum(column) for column in zip(*table, strict=True)])
    return found


def test_a_design_over_the_bound_is_drawn_again() -> None:
    """Kit 2 of the seed gen-2c (the gate gen-2c's): its first design's race table needs
    a walk of 5.2 million partial tables, above `exact.MAX_TABLES`."""
    seed, split, scenario = _kit("gen-2c", 2)
    first, drawn, vector = _first(seed, split, scenario)
    assert scopes.view(vector, "tfl-demographics")["tfl.tests.include"]["rule"] == \
        "anova_fisher"
    why = kits.fisher_walk(CATALOG, first, seed, vector)
    assert why is not None and "Race" in why and "the hand calculation's walk" in why
    design, later, kept, redrawn = _kit_2()
    assert later > drawn
    assert redrawn[0] == (drawn, kits.FISHER_WALK, why)
    memo: dict = {}
    assert kits.fisher_walk(CATALOG, design, seed, kept, memo) is None
    assert kits.fisher_variants(CATALOG, design, seed, kept, memo) is None


def test_a_decision_whose_every_other_value_is_refused_draws_again() -> None:
    """Kit 2 of gen-2c's shape (base, 2026-12-12): its second design passes the kit's own
    vector, but demo.race.pooling, which the demographics table claims, has two values and
    the other (not_pooled) gives a race table over a bound: no variant P4 computes can
    separate it, so the design is passed over for a reason of its own."""
    seed, split, scenario = _kit("gen-2c", 2)
    _, _, _, redrawn = _kit_2()
    assert [reason for _, reason, _ in redrawn][:2] == [kits.FISHER_WALK,
                                                       kits.FISHER_WALK_VARIANT]
    second, _, why = redrawn[1]
    assert second > redrawn[0][0] and "demo.race.pooling" in why and "not_pooled" in why
    design, drawn = kits.sample_design(seed, LABEL, split, scenario, scopes.M1, second)
    assert drawn == second
    vector = kits.draw_vector(CATALOG, HOUSE, design, seed, split, scenario["values"])
    memo: dict = {}
    assert kits.fisher_walk(CATALOG, design, seed, vector, memo) is None
    assert kits.fisher_variants(CATALOG, design, seed, vector, memo) == why


def test_a_value_refused_on_the_visible_data_alone_counts(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """A value is held as the kit's own vector is: refused on the visible data or the
    twin (base, 2026-12-12). The datasets of kit 2's second design are stand-ins in the
    memo; only the visible data's table is refused."""
    seed, split, scenario = _kit("gen-2c", 2)
    _, first, _ = _first(seed, split, scenario)
    design, _ = kits.sample_design(seed, LABEL, split, scenario, scopes.M1, first + 1)
    vector = kits.draw_vector(CATALOG, HOUSE, design, seed, split, scenario["values"])

    def tables(found: object, values: dict, arms: object, version: int) -> list:
        refused = found == "visible data" and \
            values["demo.race.pooling"]["rule"] == "not_pooled"
        return [("Race", TABLE)] if refused else []

    monkeypatch.setattr(reference_demog, "fisher_tables", tables)
    monkeypatch.setattr(kits, "fisher_refusal", lambda counts: "planted")
    why = kits.fisher_variants(CATALOG, design, seed, vector,
                               {"visible": "visible data", "twin": "twin data"})
    assert why is not None and "demo.race.pooling" in why and "visible: Race: planted" in why


def test_a_decision_no_output_claims_is_no_reason_to_draw_again(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """Only a decision the demographics table claims (`reaches.claimed`, the condition of
    its row of REACHES_M1) is held to its values: one the condition does not claim may
    have every other value refused, and the design is kept (C5 of the first review of
    gen-2c). The same stand-ins with the decision claimed draw again."""
    seed, split, scenario = _kit("gen-2c", 2)
    _, first, _ = _first(seed, split, scenario)
    design, _ = kits.sample_design(seed, LABEL, split, scenario, scopes.M1, first + 1)
    vector = kits.draw_vector(CATALOG, HOUSE, design, seed, split, scenario["values"])

    def tables(found: object, values: dict, arms: object, version: int) -> list:
        refused = values["demo.race.pooling"]["rule"] == "not_pooled"
        return [("Race", TABLE)] if refused else []

    monkeypatch.setattr(reference_demog, "fisher_tables", tables)
    monkeypatch.setattr(kits, "fisher_refusal", lambda counts: "planted")
    memo = {"visible": "visible data", "twin": "twin data"}
    claimed = reaches.claimed

    def not_race(family: str, entry_id: str, view: dict, parameters: object,
                 version: int) -> bool:
        return entry_id != "demo.race.pooling" and claimed(family, entry_id, view,
                                                           parameters, version)

    monkeypatch.setattr(reaches, "claimed", not_race)
    assert kits.fisher_variants(CATALOG, design, seed, vector, dict(memo)) is None
    monkeypatch.setattr(reaches, "claimed", lambda *args: True)
    why = kits.fisher_variants(CATALOG, design, seed, vector, dict(memo))
    assert why is not None and "demo.race.pooling" in why


def test_a_decision_with_one_refused_value_and_one_computed_is_kept() -> None:
    """Kit 7 of gen-2c: tfl.tests.include has three values; under its own (none) the table
    has no test, anova_fisher gives a table over a bound and anova_chisq is computed, so
    rule (2) of P4 handles it and the design is kept (written in the third writing)."""
    seed, split, scenario = _kit("gen-2c", 7)
    first, drawn, vector = _first(seed, split, scenario)
    view = scopes.view(vector, "tfl-demographics")
    assert view["tfl.tests.include"]["rule"] == "none"
    arms = [reference.Arm(arm["code"], arm["dose"], tuple(arm["names"]))
            for arm in gold.arms_of(first, scopes.view(vector, scopes.SLICE_OUTPUT))]
    people, _ = study.simulate(first, CATALOG, seed, "twin", study.VISIBLE_SHARE,
                               scopes.view(vector, scopes.SLICE_OUTPUT), vector)
    fisher = {**view, "tfl.tests.include": {"rule": "anova_fisher"}}
    refusals = [kits.fisher_refusal(counts) for _, counts in reference_demog.fisher_tables(
        sdtm.build(first, people), fisher, arms, probes.catalog_number(first))]
    assert any(refusals)
    assert kits.fisher_variants(CATALOG, first, seed, vector) is None
    assert kits.m1_design(CATALOG, HOUSE, seed, LABEL, split, scenario) == (
        first, drawn, vector, [])


def test_a_design_within_the_bounds_is_kept() -> None:
    seed, split, scenario = _kit("gen-2c", 1)
    first, drawn, vector = _first(seed, split, scenario)
    design, later, kept, redrawn = kits.m1_design(CATALOG, HOUSE, seed, LABEL, split,
                                                  scenario)
    assert (design, later, kept, redrawn) == (first, drawn, vector, [])


def test_a_design_at_the_bound_is_kept(monkeypatch: pytest.MonkeyPatch) -> None:
    """The first design of kit 2 of gen-2c with the bound of the hand calculation set to
    the largest walk of its tables: kept; one below: passed over. (The engines' bound is
    held apart on a small table below; here their walk is not run.)"""
    seed, split, scenario = _kit("gen-2c", 2)
    first, _, vector = _first(seed, split, scenario)
    largest = max(_walks(first, seed, vector))
    monkeypatch.setattr(machine_methods, "fisher_exact_p", lambda counts: None)
    monkeypatch.setattr(exact, "MAX_TABLES", largest)
    assert kits.fisher_walk(CATALOG, first, seed, vector) is None
    monkeypatch.setattr(exact, "MAX_TABLES", largest - 1)
    assert kits.fisher_walk(CATALOG, first, seed, vector) is not None


def test_a_table_at_a_bound_is_kept_and_one_above_is_refused(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """Each bound with the count of the step that refuses: the hand calculation's walk
    (`exact.walk_size` against `exact.MAX_TABLES`) and the engines' tables with the
    margins (against `FISHER_MAX_TABLES`)."""
    size, count = exact.walk_size(TABLE), _tables_with_margins(TABLE)
    assert size >= 1 and count >= 2
    monkeypatch.setattr(exact, "MAX_TABLES", size)
    assert kits.fisher_refusal(TABLE) is None
    monkeypatch.setattr(exact, "MAX_TABLES", size - 1)
    assert "the hand calculation's walk" in kits.fisher_refusal(TABLE)
    monkeypatch.setattr(exact, "MAX_TABLES", size)
    monkeypatch.setattr(machine_methods, "FISHER_MAX_TABLES", count)
    assert kits.fisher_refusal(TABLE) is None
    monkeypatch.setattr(machine_methods, "FISHER_MAX_TABLES", count - 1)
    assert "the engines" in kits.fisher_refusal(TABLE)


def test_the_draws_run_out_with_a_refusal_and_no_kit(monkeypatch: pytest.MonkeyPatch,
                                                     tmp_path) -> None:
    """When every design is passed over, the writer refuses, names the reason, and writes
    nothing."""
    monkeypatch.setattr(kits, "fisher_walk", lambda *args: "twin: Race: planted")
    seed, split, scenario = _kit("gen-2c", 2)
    with pytest.raises(kits.KitError, match=r"passed over for their data \(fisher_walk: "):
        kits.m1_design(CATALOG, HOUSE, seed, LABEL, split, scenario)
    monkeypatch.setattr(kits, "fisher_walk", lambda *args: None)
    monkeypatch.setattr(kits, "fisher_variants", lambda *args: "twin: x@y: planted")
    with pytest.raises(kits.KitError, match=r"\(fisher_walk_variant: "):
        kits.m1_design(CATALOG, HOUSE, seed, LABEL, split, scenario)
    monkeypatch.setattr(kits, "fisher_walk", lambda *args: "twin: Race: planted")
    out = tmp_path / "kit"
    with pytest.raises(kits.KitError, match="fisher_walk"):
        kits.generate(ROOT, seed, out, split, with_r=False, number=2, scope=scopes.M1)
    assert not out.exists()


def test_another_refusal_is_left_to_p2(monkeypatch: pytest.MonkeyPatch) -> None:
    """Only a table the bounds refuse is a reason to draw again; any other refusal of the
    hand calculation stays a defect of the kit, which P2 reports."""
    seed, split, scenario = _kit("gen-2c", 2)
    first, _, vector = _first(seed, split, scenario)

    def refuse(*args: object, **options: object) -> None:
        raise reference.CannotCalculate("demo.age.groups: planted")

    monkeypatch.setattr(reference_demog, "fisher_tables", refuse)
    assert kits.fisher_walk(CATALOG, first, seed, vector) is None
