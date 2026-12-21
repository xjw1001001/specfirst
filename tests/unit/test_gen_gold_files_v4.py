"""The files of a generated kit's gold over catalog@4 (catalog-4d, part 4d2): the stamp of
its grids and the labels of its ADaM.

The stamp (BACKLOG i35.generator-stamp; ADR-030, decision 1 and point B, option A). Over
catalog@4 a record carries a review, and one without counts as proposed: the gold of a
generated kit holds decisions nobody confirmed, so its compile lists them as unconfirmed
and the scorer's build of that gold ends every grid one of them reaches with the footnote
"Unconfirmed decisions (N): ...". `gen.gold.show` builds the kit's grids outside the
scorer's chain and wrote none: `score.kit.gold_problems` then found every grid of a kit of
version 4 apart from the scorer's build of its gold ("a footnote"). `gen.gold.build` now
stamps its grids with the same reach (`edit.rebuild.unconfirmed_reach`, `stamp_grids`); the
mock shell keeps the layout's footnotes. `gen.layoutcheck.compare`, which holds a kit's grid
to one rebuilt without a stamp, leaves the stamp out.

The labels (the base session's answer P4 for part 4d2; review S2 and T5 of catalog-4c). At
stage T the reader matches an analysis set to its flag "by the flag's label first, where
the data has one (the column's label in the Parquet file's field metadata)"; the pilot's
ADaM has labels, and `canonical.write_parquet` wrote a generated kit's gold ADaM with no
field metadata. From catalog@4 every column keeps its spec's label as the field's metadata
`label` (the form of `specfirst.xpt`), and the values stay those of the scorer's build.

Over catalog@3 neither: a kit of version 3 keeps its bytes. The study is SEP01
(`specfirst.gen.sep01`), small enough to build in a test.
"""

from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst.compile import unconfirmed
from specfirst.gen import gold, layoutcheck, sep01
from specfirst.machine import graph
from specfirst.score import build as scorebuild
from specfirst.score.candidate import Machine

OUTPUT = "Out_AESUM"
V3 = ("catalog@3", "open-default@3")
V4 = ("catalog@4", "open-default@4")


@dataclass
class Written:
    """What gen.gold.build wrote of SEP01's visible dataset."""

    kit: Path
    grid: dict
    shell: dict
    page: str

    def adam(self, stem: str) -> pa.Table:
        return pq.read_table(self.kit / gold.PLACES["visible"][1] / gold.ADAM / f"{stem}.parquet")


def _gold_build(root, machine: Machine, folder: Path) -> Written:
    """gen.gold.build on SEP01's visible dataset, the graph built as the scorer's build
    builds it, without the define.xml SEP01 lacks."""
    catalog, house = machine.catalog, machine.house
    records = sep01.records(catalog, house)
    kit = folder / "kit"
    sdtm = kit / gold.PLACES["visible"][0]
    sdtm.mkdir(parents=True)
    for stem, table in sorted(sep01.data().sdtm.items()):
        pq.write_table(table, sdtm / f"{stem}.parquet")
    gold.copy_house(house, kit)
    compiled = gold.compile_records(catalog, house, records, bind=True)
    gold.write_spec(kit / gold.SPEC, compiled)
    real = graph.build_graph
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(graph, "build_graph", lambda view, place, plans: real(
            dataclasses.replace(view, documents=()), place, plans))
        patch.setattr(graph, "add_displays", lambda trace, place, displays: None)
        patch.setattr(graph, "write_graph", lambda into, trace: [])
        patch.setattr(gold, "reach", lambda *args: {})
        patch.setattr(gold, "add_decisions", lambda *args: None)
        shown, _, _ = gold.build(root, catalog, kit, "visible", compiled, records, sep01.ARMS,
                                 with_r=False)
    place = kit / gold.PLACES["visible"][1]
    made = json.loads((place / gold.GRID / f"{OUTPUT}.json").read_text(encoding="ascii"))
    assert shown.grids[OUTPUT] == made
    return Written(kit, made,
                   json.loads((place / gold.GRID / f"{OUTPUT}.shell.json").read_text(
                       encoding="ascii")),
                   (place / gold.PAGES / f"{OUTPUT}.html").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def v4(root):
    return Machine(root, datasets=gold.SLICE_DATASETS, pair=V4)


@pytest.fixture(scope="module")
def scored(v4):
    built = v4.build(sep01.records(v4.catalog, v4.house), sep01.data(), sep01.ARMS)
    assert built.ok, built.failure
    return built


@pytest.fixture(scope="module")
def written4(root, v4, tmp_path_factory) -> Written:
    return _gold_build(root, v4, tmp_path_factory.mktemp("gold-v4"))


@pytest.fixture(scope="module")
def written3(root, tmp_path_factory) -> Written:
    return _gold_build(root, Machine(root, datasets=gold.SLICE_DATASETS, pair=V3),
                       tmp_path_factory.mktemp("gold-v3"))


def test_the_gold_grid_ends_with_the_stamp_of_the_scorers_build(scored, written4):
    wanted = scored.grids[OUTPUT]["footnotes"]
    assert unconfirmed.is_stamp(wanted[-1])  # the premise: SEP01's records carry no review
    assert written4.grid["footnotes"] == wanted
    assert written4.grid == scored.grids[OUTPUT]
    assert wanted[-1] in written4.page
    shell = list(written4.shell.get("footnotes") or [])
    assert unconfirmed.without_stamp(written4.grid["footnotes"]) == shell
    assert not any(unconfirmed.is_stamp(text) for text in shell)


def test_layoutcheck_leaves_the_stamp_out():
    stamp = unconfirmed.stamp(["tfl.population", "tfl.rounding.rule"])
    ours = {"footnotes": ["Percentages are of the subjects in the set."]}
    assert layoutcheck.compare({"footnotes": [*ours["footnotes"], stamp]}, ours) == []
    assert layoutcheck.compare(ours, {"footnotes": [*ours["footnotes"], stamp]}) == []
    # Another footnote still counts, and so do the same words that are not the last one.
    assert layoutcheck.compare({"footnotes": ["Another."]}, ours) != []
    assert layoutcheck.compare({"footnotes": [stamp, *ours["footnotes"]]}, ours) != []


def _labels(table) -> dict[str, str | None]:
    return {field.name: (field.metadata or {}).get(b"label", b"").decode("ascii") or None
            for field in table.schema}


def test_every_column_of_the_gold_adam_keeps_its_label(scored, written4):
    for name in sorted(scored.adam):
        table = written4.adam(name.lower())
        labels = _labels(table)
        assert all(labels.values()), [column for column, label in labels.items() if not label]
        # The labels change no value: the values are the scorer's build's.
        assert scorebuild.adam_differences({name: table}, {name: scored.adam[name]}) == {}
    adsl = _labels(written4.adam("adsl"))
    assert adsl["USUBJID"] == "Unique Subject Identifier"  # the house spec's label
    assert adsl["SAFFL"] and "Safety" in adsl["SAFFL"]


def test_a_kit_of_version_3_has_no_stamp_and_no_label(written3):
    assert not any(unconfirmed.is_stamp(text) for text in written3.grid.get("footnotes") or [])
    assert not any(_labels(written3.adam("adsl")).values())
