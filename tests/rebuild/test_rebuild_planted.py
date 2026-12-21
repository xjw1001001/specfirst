"""std-2b on SEP01 (ADR-026): `rebuild --diff` fails on planted defects (rule R5).

Each scripted edit of SEP01 (`specfirst.edit.rebuild.SEP01_EDITS`) is rebuilt from the
full build of the gold vector and held to the full build of the edited vector. Without a
plant every edit passes: the rebuild is the full build, byte for byte, and every change is
predicted. Each plant changes one set the graph predicts, and the diff must name it:

- R1-skip: the window of 34 days, ADAE not run again (the old ADAE kept): the rebuild is
  not the full build (ADAE, the results, the grid).
- R2-edge: L4 counted in its planned arm, every derives_from edge whose source is an ADSL
  column dropped (an edge runs from the derived column to its source): what reads the arm
  from ADSL is neither predicted nor run again.
- R3-stale: the window of 34 days, the analyses of "any adverse event" not run again:
  their old results stay; the rebuild is not the full build, and the results and the cell
  that change were not predicted.
- R4-cell: the window of 34 days, no cell predicted: the changed cell is named.
- R5-element: the window of 34 days, the changed spec elements dropped: nothing is
  predicted or run again, and what changes is named.
- R6-output: the window of 34 days, no output built again: the old grid stays; the rebuild
  is not the full build, and the changed cell was not predicted.

The controls: every edit without a plant (among them a value that the data do not tell
apart, the window of 36 days, and two that take analyses out, one of them every output),
the vector's own value (nothing predicted, nothing run again), and a generated kit's
folder with three decisions changed at once (C3-kit).

SEP01 is data in memory (`specfirst.gen.sep01`); a build takes seconds. The kit is written
to a temporary folder (about a minute). Over catalog@4 a generated kit's records carry no
review and count as proposed (ADR-030, decision 7): C3-kit passes --allow-proposed, and
first, without it, the rebuild is refused, naming exactly every record of the kit
(catalog-4d2; base, 2026-12-20). These tests carry the marker `evidence` and are run by
the gate std-2b.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

import pytest

from specfirst.edit import rebuild
from specfirst.gen import kits as genkits
from specfirst.machine import ars
from specfirst.paths import repo_root
from specfirst.score.candidate import Build

pytestmark = pytest.mark.evidence


@dataclass
class Sep01:
    study: rebuild.Study
    old: Build

    def run(self, name: str, plants: rebuild.Plants | None = None, value=None) -> dict:
        edit = self.study.edit(name)
        made = rebuild.run_edit(self.study, self.old, edit.name,
                                {edit.key: edit.value if value is None else value},
                                full=True, plants=plants)
        for line in rebuild.lines(made):
            print(line)
        return made


@pytest.fixture(scope="module")
def sep01() -> Sep01:
    study = rebuild.study(repo_root(), "sep01")
    return Sep01(study, rebuild.old_build(study))


@pytest.fixture(scope="module")
def kit_folder(tmp_path_factory):
    out = tmp_path_factory.mktemp("rebuild-kits") / "kit-007"
    genkits.generate(repo_root(), genkits.kit_seed("unit-score", 7), out, genkits.split_of(7),
                     with_r=False, number=7)
    return out


def _changed(made: dict) -> dict:
    return {kind: made["changed"][kind] for kind in ("columns", "results", "cells", "outputs")}


def c1_edits(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    for edit in sep01.study.edits:
        made = sep01.run(edit.name)
        assert rebuild.problems(made) == [], edit.name
        assert made["full"] == []
    shorter = sep01.run("window-34")
    assert shorter["predicted"]["datasets"] == ["ADAE"]
    assert shorter["changed"]["cells"] and shorter["changed"]["results"]
    longer = sep01.run("window-36")
    assert longer["predicted"]["datasets"] == ["ADAE"] and longer["predicted"]["cells"]
    assert _changed(longer) == {"columns": {}, "results": [], "cells": [], "outputs": {}}
    total = sep01.run("total-column")
    assert total["predicted"]["datasets"] == [] and total["predicted"]["whole"] == ["Out_AESUM"]
    rows = sep01.run("rows-any")
    assert rows["predicted"]["removed"] and rows["predicted"]["analyses"] == []
    assert {item["analysis"] for item in rows["changed"]["results"]} == set(
        rows["predicted"]["removed"])
    out = sep01.run("summary-out")
    assert out["predicted"]["removed"] == sorted(ars.index(sep01.old.ars).analyses)
    assert out["predicted"]["whole"] == ["Out_AESUM"]
    assert out["changed"]["cells"] and all(c["after"] is None for c in out["changed"]["cells"])


def c2_own_value(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    edit = sep01.study.edit("window-34")
    own = next(r["value"] for r in sep01.study.records if (r["id"], r["unit"]) == edit.key)
    made = sep01.run("window-34", value=own)
    assert made["decisions"] == []
    predicted = made["predicted"]
    assert (predicted["elements"], predicted["datasets"], predicted["analyses"],
            predicted["removed"], predicted["outputs"], predicted["cells"]) == (
        [], [], [], [], [], [])
    assert rebuild.problems(made) == []


def c3_kit(request) -> None:
    folder = request.getfixturevalue("kit_folder")
    said: list[str] = []
    out = folder.parent / "diffs"
    sets = [["ae.teae.end", "mod-ae-emergence", json.dumps({"rule": "no_end"})],
            ["tfl.columns.total", "tfl-ae-summary", json.dumps({"rule": "none"})],
            ["demo.age.groups", "mod-demographics", json.dumps({"rule": "lt65_65to80_gt80"})]]
    refused: list[str] = []
    code = rebuild.main(repo_root(), str(folder), None, sets, None, True, True, out,
                        out=refused.append)
    records = rebuild.study(repo_root(), str(folder)).records
    every = {(r["id"], r["unit"]) for r in records if r.get("value") is not None}
    assert code == 1 and refused[-1].startswith("rebuild: FAIL (") and every
    assert not any(r.get("review") for r in records)
    assert set(re.findall(r"([\w.:-]+) \(([\w-]+)\): unconfirmed, ", refused[-1])) == every
    code = rebuild.main(repo_root(), str(folder), None, sets, None, True, True, out,
                        out=said.append, allow_proposed=True)
    for line in said:
        print(line)
    assert code == 0 and said[-1] == "rebuild: PASS"
    made = json.loads((out / "edit.json").read_text(encoding="ascii"))
    assert len(made["decisions"]) == 3 and made["full"] == []
    assert rebuild.problems(made) == []


def r1_skip(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    made = sep01.run("window-34", rebuild.Plants(
        "R1-skip", datasets=lambda datasets: datasets - {"ADAE"}))
    assert made["predicted"]["kept"] == ["ADSL", "ADAE", "ADVS"]
    found = rebuild.problems(made)
    assert any(line.startswith("the rebuild and the full build: ADaM ADAE: the tables differ")
               for line in found)
    assert any(line.startswith("the rebuild and the full build: grids") for line in found)


def r2_edge(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    made = sep01.run("actual-arm", rebuild.Plants(
        "R2-edge", edges=lambda edge: not edge["to"].startswith("adam:ADSL.")))
    found = rebuild.problems(made)
    assert any(line.startswith("not predicted: columns adam:AD") and "ADSL" not in line
               for line in found)
    assert any(line.startswith("the rebuild and the full build: ADaM") for line in found)


def r3_stale(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    made = sep01.run("window-34", rebuild.Plants(
        "R3-stale", analyses=lambda analyses: {a for a in analyses if "ANY" not in a.upper()}))
    found = rebuild.problems(made)
    assert any(line.startswith("not predicted: results") for line in found)
    assert any(line.startswith("not predicted: cells") for line in found)
    assert any(line.startswith("the rebuild and the full build: ard") for line in found)


def r4_cell(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    made = sep01.run("window-34", rebuild.Plants("R4-cell", cells=lambda cells: set()))
    assert [line for line in rebuild.problems(made)] == [
        f"not predicted: cells {item['cell']}" for item in made["changed"]["cells"]]
    assert made["changed"]["cells"]


def r5_element(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    made = sep01.run("window-34", rebuild.Plants("R5-element", elements=lambda found: set()))
    predicted = made["predicted"]
    assert (predicted["elements"], predicted["datasets"], predicted["analyses"]) == ([], [], [])
    found = rebuild.problems(made)
    assert "not predicted: columns adam:ADAE.TRTEMFL" in found
    assert any(line.startswith("not predicted: results") for line in found)
    assert any(line.startswith("not predicted: cells") for line in found)
    assert any(line.startswith("the rebuild and the full build: ADaM ADAE") for line in found)


def r6_output(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    made = sep01.run("window-34", rebuild.Plants("R6-output", outputs=lambda found: set()))
    assert made["predicted"]["outputs"] == [] and made["predicted"]["analyses"]
    found = rebuild.problems(made)
    assert any(line.startswith("not predicted: cells") for line in found)
    assert any(line.startswith("the rebuild and the full build: grids") for line in found)


CASES = {"C1-edits": c1_edits, "C2-own-value": c2_own_value, "C3-kit": c3_kit,
         "R1-skip": r1_skip, "R2-edge": r2_edge, "R3-stale": r3_stale, "R4-cell": r4_cell,
         "R5-element": r5_element, "R6-output": r6_output}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_rebuild_defects(case, request):
    print(f"\n--- {case}")
    CASES[case](request)
