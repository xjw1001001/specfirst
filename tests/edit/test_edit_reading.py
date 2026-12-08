"""std-3 (issue #45, ADR-028): the reading of "equal", held on planted defects (rule R5).

The gate of std-3 reads "the changed cells predicted from the graph equal the observed
diff" as soundness with a referee: every observed change is predicted (a miss fails), the
full build of the edited vector is the observed diff, and the predicted cells that do not
change (the surplus) are reported by output, not failed (ADR-028, decision 1).

- E1-pilot: the pilot's three scripted edits (`teae-window`, `age-groups`, `total-column`),
  each rebuilt and held to its full build: sound, the surplus counted by output and
  equal to predicted minus changed; the window changes no cell of the pilot (std-2d:
  `ae.teae.end` is unseparated there), so its surplus is every cell it predicts. The
  cells the Decisions view gives each decision before the edit cover the standing cells
  the edit changed.
- E2-wide: the age groups with one derives_from edge that is too wide (ADAE.TRTEMFL said
  to derive from ADSL.AGEGR1): the rebuild runs ADAE again, the surplus rises by the
  cells of the adverse event tables, the report names them, and nothing fails: the
  surplus is no failure, and the planted edge shows in it.
- E3-missing: SEP01, L4 counted in its planned arm, with the one edge dropped that carries
  the arm from ADSL.TRT01A into ADVS.TRTA: ADVS is not run again, its TRTA is stale, and
  the check names the column not predicted and the rebuild unlike the full build. On the
  pilot's three scripted edits no observed change crosses a derives_from edge (the window
  changes nothing; the age groups name the column itself), so a missing edge must be
  planted where an edge carries a change.
- E4-strict: the strict reading fails the pilot's Total column on its surplus, by output.
- E5-random: a seeded sample of random edits of SEP01 (one to three decisions at once),
  each held to its full build: sound, the same bytes; the sample is the same twice.

These tests carry the marker `evidence` and are run by the gate std-3.
"""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from specfirst.edit import loop, rebuild
from specfirst.paths import repo_root
from specfirst.score.candidate import Build

pytestmark = pytest.mark.evidence

THREE = ("teae-window", "age-groups", "total-column")
WIDE_EDGE = {"from": "adam:ADAE.TRTEMFL", "to": "adam:ADSL.AGEGR1", "type": "derives_from"}


@dataclass
class Studied:
    study: rebuild.Study
    old: Build

    def run(self, name: str, plants: rebuild.Plants | None = None) -> dict:
        edit = self.study.edit(name)
        made = rebuild.run_edit(self.study, self.old, edit.name, {edit.key: edit.value},
                                full=True, plants=plants)
        for line in rebuild.lines(made):
            print(line)
        return made


def _studied(name: str) -> Studied:
    study = rebuild.study(repo_root(), name)
    return Studied(study, rebuild.old_build(study))


@pytest.fixture(scope="module")
def pilot() -> Studied:
    return _studied(rebuild.PILOT)


@pytest.fixture(scope="module")
def sep01() -> Studied:
    return _studied("sep01")


def e1_pilot(request) -> None:
    pilot = request.getfixturevalue("pilot")
    for name in THREE:
        made = pilot.run(name)
        assert made["referee"] == "full" and made["full"] == []
        assert rebuild.sound(made) and rebuild.problems(made) == [], name
        cells = made["surplus"]["cells"]
        assert cells["caught"] == cells["changed"] == len(made["changed"]["cells"])
        assert cells["predicted"] == len(made["predicted"]["cells"])
        assert cells["surplus"] == cells["predicted"] - cells["changed"]
        assert sum(item["surplus"] for item in made["surplus"]["by_output"].values()) == (
            cells["surplus"])
        if name == "teae-window":
            assert cells["changed"] == 0 and cells["surplus"] == cells["predicted"] > 0
        else:
            assert cells["changed"] > 0
        # The Decisions view is written before an edit, from the graph alone
        # (`rebuild.static_cells`). The cells it gives the decision cover every cell of
        # the tables as they stand that this edit changed (the age groups move the rows
        # of the demographics table: every cell of it).
        tried, reach = loop.reach_of(pilot.study, pilot.old, pilot.study.edit(name).key)
        standing = {cell["id"] for made_grid in pilot.old.grids.values()
                    for row in made_grid["rows"] for cell in row["cells"]}
        changed = {item["cell"] for item in made["changed"]["cells"]} & standing
        print(f"  the Decisions view before the edit: {len(reach)} cells reached by "
              f"{tried} other values; {len(changed)} standing cells changed, "
              f"{len(changed - reach)} of them not reached")
        assert tried and changed <= reach, (name, sorted(changed - reach)[:5])


def e2_wide(request) -> None:
    pilot = request.getfixturevalue("pilot")
    control = pilot.run("age-groups")
    made = pilot.run("age-groups", rebuild.Plants("E2-wide", extra_edges=(WIDE_EDGE,)))
    assert "ADAE" in made["predicted"]["datasets"] and "ADAE" not in (
        control["predicted"]["datasets"])
    assert rebuild.problems(made) == [] and made["full"] == []
    before, after = control["surplus"]["by_output"], made["surplus"]["by_output"]
    risen = {output for output in after
             if after[output]["surplus"] > (before.get(output) or {}).get("surplus", 0)}
    assert {"Out_AESUM", "Out_AESOCPT"} <= risen
    assert made["surplus"]["cells"]["surplus"] > control["surplus"]["cells"]["surplus"]
    assert made["surplus"]["cells"]["changed"] == control["surplus"]["cells"]["changed"]
    said = "\n".join(rebuild.lines(made))
    assert "    Out_AESUM: predicted" in said and "    Out_AESOCPT: predicted" in said


def e3_missing(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    dropped = []

    def keep(edge: dict) -> bool:
        if (edge["from"], edge["to"]) == ("adam:ADVS.TRTA", "adam:ADSL.TRT01A"):
            dropped.append(edge)
            return False
        return True

    control = sep01.run("actual-arm")
    assert "adam:ADVS.TRTA" in control["changed"]["columns"] and rebuild.problems(control) == []
    made = sep01.run("actual-arm", rebuild.Plants("E3-missing", edges=keep))
    assert len({(edge["from"], edge["to"]) for edge in dropped}) == 1, dropped
    assert "ADVS" not in made["predicted"]["datasets"]
    found = rebuild.problems(made)
    assert "not predicted: columns adam:ADVS.TRTA" in found
    assert any(line.startswith("the rebuild and the full build: ADaM ADVS: the tables differ")
               for line in found)
    assert not rebuild.sound(made)


def e4_strict(request) -> None:
    pilot = request.getfixturevalue("pilot")
    made = pilot.run("total-column")
    item = made["surplus"]["by_output"]["Out_AESUM"]
    assert rebuild.problems(made) == [] and not rebuild.equal(made)
    assert rebuild.problems(made, strict=True) == [
        f"predicted and unchanged: {item['surplus']} of {item['predicted']} cells of Out_AESUM"]


def e5_random(request) -> None:
    sep01 = request.getfixturevalue("sep01")
    edits = rebuild.sample_edits(sep01.study, 6)
    assert edits == rebuild.sample_edits(sep01.study, 6)
    assert any(len(changes) > 1 for _, changes in edits)
    for name, changes in edits:
        made = rebuild.run_edit(sep01.study, sep01.old, name, changes, full=True)
        for line in rebuild.lines(made):
            print(line)
        assert made["full"] == [] and rebuild.problems(made) == [], name
        assert rebuild.sound(made), name  # it builds: no failure, nothing missed


CASES = {"E1-pilot": e1_pilot, "E2-wide": e2_wide, "E3-missing": e3_missing,
         "E4-strict": e4_strict, "E5-random": e5_random}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_edit_reading(case, request):
    print(f"\n--- {case}")
    CASES[case](request)
