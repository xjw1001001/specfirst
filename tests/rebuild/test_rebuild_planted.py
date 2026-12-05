"""std-2b on SEP01 (ADR-026): `rebuild --diff` fails on planted defects (rule R5).

Each scripted edit of SEP01 (`specfirst.edit.rebuild.SEP01_EDITS`) is rebuilt from the
full build of the gold vector and held to the full build of the edited vector. Without a
plant every edit passes: the rebuild is the full build, byte for byte, and every change is
predicted. Each plant changes one set the graph predicts, and the diff must name it:

- R1-skip: the window of 34 days, ADAE not run again (the old ADAE kept): the rebuild is
  not the full build (ADAE, the results, the grid).
- R2-edge: L4 counted in its planned arm, every derives_from edge out of an ADSL column
  dropped: what reads the arm from ADSL is neither predicted nor run again.
- R3-stale: the window of 34 days, the analyses of "any adverse event" not run again:
  their old results stay; the rebuild is not the full build, and the results and the cell
  that change were not predicted.
- R4-cell: the window of 34 days, no cell predicted: the changed cell is named.

The controls: every edit without a plant, a value that the data do not tell apart (the
window of 36 days: predicted, nothing changes), and the vector's own value (nothing
predicted, nothing run again).

SEP01 is data in memory (`specfirst.gen.sep01`); a build takes seconds. These tests carry
the marker `evidence` and are run by the gate std-2b.
"""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from specfirst.edit import rebuild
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


def c1_edits(sep01: Sep01) -> None:
    for edit in sep01.study.edits:
        made = sep01.run(edit.name)
        assert rebuild.problems(made) == [], edit.name
        assert made["full"] == []
    shorter = sep01.run("window-34")
    assert shorter["predicted"]["datasets"] == ["ADAE"]
    assert shorter["changed"]["cells"] and shorter["changed"]["results"]
    longer = sep01.run("window-36")
    assert longer["predicted"]["datasets"] == ["ADAE"] and longer["predicted"]["cells"] > 0
    assert longer["changed"] == {"columns": {}, "results": [], "cells": [], "outputs": {}}
    total = sep01.run("total-column")
    assert total["predicted"]["datasets"] == [] and total["predicted"]["whole"] == ["Out_AESUM"]


def c2_own_value(sep01: Sep01) -> None:
    edit = sep01.study.edit("window-34")
    own = next(r["value"] for r in sep01.study.records if (r["id"], r["unit"]) == edit.key)
    made = sep01.run("window-34", value=own)
    assert made["decisions"] == []
    predicted = made["predicted"]
    assert (predicted["elements"], predicted["datasets"], predicted["analyses"],
            predicted["outputs"], predicted["cells"]) == ([], [], [], [], 0)
    assert rebuild.problems(made) == []


def r1_skip(sep01: Sep01) -> None:
    made = sep01.run("window-34", rebuild.Plants(
        "R1-skip", datasets=lambda datasets: datasets - {"ADAE"}))
    assert made["predicted"]["kept"] == ["ADSL", "ADAE", "ADVS"]
    found = rebuild.problems(made)
    assert any(line.startswith("the rebuild and the full build: ADaM ADAE: the tables differ")
               for line in found)
    assert any(line.startswith("the rebuild and the full build: grids") for line in found)


def r2_edge(sep01: Sep01) -> None:
    made = sep01.run("actual-arm", rebuild.Plants(
        "R2-edge", edges=lambda edge: not edge["to"].startswith("adam:ADSL.")))
    found = rebuild.problems(made)
    assert any(line.startswith("not predicted: columns adam:AD") and "ADSL" not in line
               for line in found)
    assert any(line.startswith("the rebuild and the full build: ADaM") for line in found)


def r3_stale(sep01: Sep01) -> None:
    made = sep01.run("window-34", rebuild.Plants(
        "R3-stale", analyses=lambda analyses: {a for a in analyses if "ANY" not in a.upper()}))
    found = rebuild.problems(made)
    assert any(line.startswith("not predicted: results") for line in found)
    assert any(line.startswith("not predicted: cells") for line in found)
    assert any(line.startswith("the rebuild and the full build: ard") for line in found)


def r4_cell(sep01: Sep01) -> None:
    made = sep01.run("window-34", rebuild.Plants("R4-cell", cells=lambda cells: set()))
    assert [line for line in rebuild.problems(made)] == [
        f"not predicted: cells {item['cell']}" for item in made["changed"]["cells"]]
    assert made["changed"]["cells"]


CASES = {"C1-edits": c1_edits, "C2-own-value": c2_own_value, "R1-skip": r1_skip,
         "R2-edge": r2_edge, "R3-stale": r3_stale, "R4-cell": r4_cell}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_rebuild_defects(case, sep01):
    print(f"\n--- {case}")
    CASES[case](sep01)
