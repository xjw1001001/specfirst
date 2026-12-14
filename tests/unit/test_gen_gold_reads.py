"""`gold.reads`: whether an output reads what a decision sets in one build, which P4 asks
of a variant's build where the gold build does not read the decision (ADR-048, decision 3
as amended of gen-2c). Without a build: a stand-in for `gold.Shown` with the binds of the
decision, and for `gold._read_elements`, what the cells of each output read. Planted
(rule R5): an output that reads nothing, and the layout binds left out."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from specfirst.gen import gold

KEY = ("bds.eot.record", "mod-bds-visits")
READ = {
    # output -> (ARS elements read, ADaM columns read, units whose layout is built)
    "Out_VS": ({"ars:An_VS"}, {"adam:ADVS._EOTRN"}, {"tfl-vitals-by-visit"}),
    "Out_LAYOUT": (set(), set(), {"tfl-vitals-by-visit"}),
    "Out_DM": ({"ars:An_DM"}, {"adam:ADSL.AGE"}, {"tfl-demographics"}),
}


def _shown(binds: list[str], layout_binds: list[str]) -> SimpleNamespace:
    compiled = SimpleNamespace(binds={KEY: binds}, layout_binds={KEY: layout_binds})
    return SimpleNamespace(compiled=compiled, grids={output: {} for output in READ})


@pytest.fixture
def asked(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    seen: list[str] = []

    def read_elements(kit_dir, shown, grids):
        (output,) = grids
        seen.append(output)
        return READ[output]

    monkeypatch.setattr(gold, "_read_elements", read_elements)
    return seen


def test_an_output_that_reads_a_column_the_decision_sets_reads_it(asked) -> None:
    shown = _shown(["adam:ADVS._EOTRN", "adam:ADVS._ROWKIND"], [])
    assert gold.reads(Path("."), shown, KEY, "Out_VS")
    assert not gold.reads(Path("."), shown, KEY, "Out_DM")
    assert asked == ["Out_VS", "Out_DM"]


def test_an_output_whose_layout_the_decision_sets_reads_it(asked) -> None:
    shown = _shown([], ["layout:tfl-vitals-by-visit/rows"])
    assert gold.reads(Path("."), shown, KEY, "Out_LAYOUT")
    assert not gold.reads(Path("."), shown, KEY, "Out_DM")


def test_a_decision_that_sets_nothing_is_read_by_no_output(asked) -> None:
    shown = _shown([], [])
    assert not any(gold.reads(Path("."), shown, KEY, output) for output in READ)


def test_an_output_the_build_does_not_show_reads_nothing(asked) -> None:
    shown = _shown(["adam:ADVS._EOTRN"], [])
    assert not gold.reads(Path("."), shown, KEY, "Out_AESOCPT")
    assert asked == []
