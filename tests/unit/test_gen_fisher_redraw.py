"""A kit of m1 whose demographics table Fisher's exact test cannot sum draws its design
again (`kits.m1_design`; ADR-048, decision 5 and its amendment of gen-2c)."""
from __future__ import annotations

import itertools

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import (
    decisions,
    exact,
    gold,
    kits,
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
                  reference_demog.fisher_tables(sdtm.build(design, people), view, arms)]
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
    design, later, kept, redrawn = kits.m1_design(CATALOG, HOUSE, seed, LABEL, split,
                                                  scenario)
    assert later > drawn
    assert redrawn[0] == (drawn, why)
    assert kits.fisher_walk(CATALOG, design, seed, kept) is None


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
    with pytest.raises(kits.KitError, match=r"passed over for their data \(fisher_walk\)"):
        kits.m1_design(CATALOG, HOUSE, seed, LABEL, split, scenario)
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
