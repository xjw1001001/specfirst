"""A kit of m1 whose demographics table the hand calculation cannot sum exactly draws its
design again (`kits.m1_design`; ADR-048, decision 5 and its amendment of gen-2c)."""
from __future__ import annotations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, kits, reference, reference_demog, scopes, study
from specfirst.paths import repo_root

ROOT = repo_root()
CATALOG = catalogs.load(catalogs.default_dir(ROOT))
HOUSE = houses.load(houses.default_dir(ROOT))
LABEL = study.catalog_label(CATALOG)


def _kit(seed: str, number: int) -> tuple[str, str, dict]:
    return (kits.kit_seed(seed, number), kits.split_of(number),
            decisions.m1_scenario(kits.scenario_of(seed, number)))


def _first(seed: str, split: str, scenario: dict) -> tuple[dict, int, scopes.Vector]:
    design, drawn = kits.sample_design(seed, LABEL, split, scenario, scopes.M1)
    return design, drawn, kits.draw_vector(CATALOG, HOUSE, design, seed, split,
                                           scenario["values"])


def test_a_design_over_the_fisher_bound_is_drawn_again() -> None:
    """Kit 2 of the seed gen-2c (the gate gen-2c's): its first design's race table needs
    an exact Fisher walk of 5.2 million partial tables, above `exact.MAX_TABLES`."""
    seed, split, scenario = _kit("gen-2c", 2)
    first, drawn, vector = _first(seed, split, scenario)
    assert scopes.view(vector, "tfl-demographics")["tfl.tests.include"]["rule"] == \
        "anova_fisher"
    why = kits.too_large(CATALOG, first, seed, vector)
    assert why is not None and "Fisher's exact test" in why and "Race" in why
    design, later, kept, passed = kits.m1_design(CATALOG, HOUSE, seed, LABEL, split,
                                                 scenario)
    assert later > drawn
    assert passed[0] == f"design {drawn}: {why}"
    assert kits.too_large(CATALOG, design, seed, kept) is None


def test_a_design_within_the_bound_is_kept() -> None:
    seed, split, scenario = _kit("gen-2c", 1)
    first, drawn, vector = _first(seed, split, scenario)
    design, later, kept, passed = kits.m1_design(CATALOG, HOUSE, seed, LABEL, split,
                                                 scenario)
    assert (design, later, kept, passed) == (first, drawn, vector, [])


def test_another_refusal_is_left_to_p2(monkeypatch: pytest.MonkeyPatch) -> None:
    """Only a table too large is a reason to draw again; any other refusal of the hand
    calculation stays a defect of the kit, which P2 reports."""
    seed, split, scenario = _kit("gen-2c", 2)
    first, _, vector = _first(seed, split, scenario)

    def refuse(*args: object, **options: object) -> None:
        raise reference.CannotCalculate("demo.age.groups: planted")

    monkeypatch.setattr(reference_demog, "table", refuse)
    assert kits.too_large(CATALOG, first, seed, vector) is None
