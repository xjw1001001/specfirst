"""The stamp of a build and the two scores (ADR-030, decisions 1 and 2; #35, items 3 and 4).

A build of record version 2 lists the decisions nobody confirmed and the provisional rules
of the house it compiled; the grids they reach by the graph carry a last footnote that
names them, which no comparison reads. The build score of gold of version 2 counts the
cells correct apart for the cells only confirmed decisions reach and the others.
"""

from __future__ import annotations

import copy

import pytest

from specfirst.compile import unconfirmed
from specfirst.paths import repo_root
from specfirst.score import build as buildscore
from specfirst.score import hand
from specfirst.score.candidate import Data, Machine, unconfirmed_cells

PAIR = ("catalog@4", "open-default@4")
PROPOSED = ("pop.safety.rule", "tfl.ae.summary.rows")
CONFIRMED = {"state": "confirmed", "by": "study-statistician"}


def reviewed(records: list[dict], proposed: tuple[str, ...] = ()) -> list[dict]:
    return [{**r, "review": {"state": "proposed", "by": "study-statistician"}
             if r["id"] in proposed else CONFIRMED} for r in records]


@pytest.fixture(scope="module")
def chain():
    machine = Machine(repo_root(), datasets=("ADSL", "ADAE"), pair=PAIR)
    gold = hand.gold_values(machine.catalog, machine.house)
    data = Data("hand/visible", sdtm=hand.tables("visible"))
    return machine, gold, data


@pytest.fixture(scope="module")
def builds(chain):
    machine, gold, data = chain
    return {name: machine.build(reviewed(gold, proposed), data, hand.ARMS)
            for name, proposed in (("proposed", PROPOSED), ("confirmed", ()))}


def cells_of(grid: dict) -> set[str]:
    return {cell["id"] for row in grid["rows"] for cell in row["cells"]}


def test_a_grid_an_unconfirmed_decision_reaches_carries_the_stamp(builds):
    made = builds["proposed"]
    assert made.ok, made.failure
    assert made.reviewed
    assert [item["id"] for item in made.unconfirmed] == [*PROPOSED, "adae.population-flags"]
    for output, grid in made.grids.items():
        assert grid["footnotes"][-1] == unconfirmed.stamp(list(PROPOSED)), output
        assert cells_of(grid) <= made.reached[("decision", "tfl.ae.summary.rows",
                                               "tfl-ae-summary")]


def test_a_rule_that_reaches_no_cell_stamps_nothing(builds):
    made = builds["confirmed"]
    assert made.ok, made.failure
    assert [item["id"] for item in made.unconfirmed] == ["adae.population-flags"]
    assert made.reached == {("rule", "adae.population-flags", ""): set()}
    for grid in made.grids.values():
        assert not any(unconfirmed.is_stamp(note) for note in grid["footnotes"])
    # Without the stamp the two builds print the same grids.
    stamped = builds["proposed"].grids
    for output, grid in made.grids.items():
        assert {**stamped[output], "footnotes": grid["footnotes"]} == grid


def test_the_score_line_counts_confirmed_and_unconfirmed_cells_apart(builds):
    gold, made = builds["proposed"], builds["confirmed"]
    reach = unconfirmed_cells(gold)
    assert reach and all(names == PROPOSED for names in reach.values())
    scored = buildscore.score("visible", gold.grids, made.grids, made.ok, made.failure,
                              made.not_produced, None, reach)
    total = sum(len(cells_of(grid)) for grid in gold.grids.values())
    assert scored.two_scores() == {"cells": [total, total], "confirmed_only": [0, 0],
                                   "unconfirmed": [total, total], "names": list(PROPOSED),
                                   "custom": [0, 0], "custom_names": []}
    assert scored.lines()[-1] == (f"visible: cells {total} of {total}; confirmed only 0 of 0; "
                                  f"unconfirmed {total} of {total}: pop.safety.rule, "
                                  "tfl.ae.summary.rows")


def test_a_wrong_cell_counts_in_its_group():
    def grid(texts):
        return {"output_id": "T", "titles": [], "footnotes": [],
                "columns": [{"id": "c1", "label": "A"}],
                "rows": [{"id": f"r{n}", "label": f"Row {n}", "section": "",
                          "cells": [{"id": f"cell:T/r{n}/c1", "column": "c1", "text": text}]}
                         for n, text in enumerate(texts)]}

    gold = {"T": grid(["1", "2", "3", "4"])}
    candidate = {"T": grid(["1", "x", "3", "y"])}
    reach = {"cell:T/r1/c1": ("pop.safety.rule",), "cell:T/r2/c1": ("pop.safety.rule",)}
    scored = buildscore.score("visible", gold, candidate, unconfirmed=reach)
    assert scored.two_scores() == {"cells": [2, 4], "confirmed_only": [1, 2],
                                   "unconfirmed": [1, 2], "names": ["pop.safety.rule"],
                                   "custom": [0, 0], "custom_names": []}
    assert scored.lines()[-1] == ("visible: cells 2 of 4; confirmed only 1 of 2; unconfirmed "
                                  "1 of 2: pop.safety.rule")
    # An unconfirmed custom record is counted apart, with every cell it reaches.
    apart = {**reach, "cell:T/r3/c1": ("custom:eff-visit-record",),
             "cell:T/r2/c1": ("pop.safety.rule", "custom:eff-visit-record")}
    scored = buildscore.score("visible", gold, candidate, unconfirmed=apart)
    assert scored.two_scores() == {"cells": [2, 4], "confirmed_only": [1, 1],
                                   "unconfirmed": [0, 1], "names": ["pop.safety.rule"],
                                   "custom": [1, 2], "custom_names": ["custom:eff-visit-record"]}
    assert scored.lines()[-1] == ("visible: cells 2 of 4; confirmed only 1 of 1; unconfirmed "
                                  "0 of 1: pop.safety.rule; unconfirmed custom 1 of 2: "
                                  "custom:eff-visit-record")
    # Gold of a version without review: no such line.
    plain = buildscore.score("visible", gold, candidate)
    assert plain.two_scores() is None
    assert not any("confirmed only" in line for line in plain.lines())


def test_the_comparison_of_a_stamped_grid_with_its_gold_is_that_of_the_grid(builds):
    gold = builds["confirmed"]
    stamped = copy.deepcopy(builds["proposed"].grids)
    plain = buildscore.score("visible", gold.grids, gold.grids)
    with_stamp = buildscore.score("visible", gold.grids, stamped)
    assert with_stamp.correct == plain.correct and with_stamp.strict == plain.strict


def test_the_score_report_carries_the_line_of_the_two_scores(chain):
    """The scorer passes gold's reach to the build score: gold of the hand study on the
    draft pair, whose records carry no review, is unconfirmed in every cell it builds."""
    from specfirst.score import report, scorer

    machine = chain[0]
    case = hand.case(machine.catalog, machine.house)
    result = scorer.run(machine, case, case.gold_vector(), prove=False)
    said = [line for line in report.lines(result) if "confirmed only" in line]
    assert sorted(line.split(":")[0].strip() for line in said) == ["twin", "visible"], said
    for line in said:
        cells = line.split("cells ")[1].split(";")[0]
        assert f"; confirmed only 0 of 0; unconfirmed {cells}: " in line, line


@pytest.mark.parametrize(("before", "after"), [("proposed", "confirmed"),
                                               ("confirmed", "proposed")])
def test_a_rebuild_stamps_as_the_full_build_and_leaves_the_old_grids_alone(chain, builds,
                                                                           before, after):
    """A review changed and no value: the rebuild takes every grid from the old build, and
    the stamp is that of the full build of the new vector (`rebuild.same`), while the old
    build keeps its own (std-2b, ADR-026; ADR-030, decision 1)."""
    from specfirst.edit import rebuild

    machine, gold, data = chain
    old = builds[before]
    kept = copy.deepcopy(old.grids)
    records = reviewed(gold, PROPOSED if after == "proposed" else ())
    rebuilt, _ = rebuild.Rebuilder(machine, data, old, hand.ARMS).rebuild(records, hand.ARMS)
    assert rebuild.same(rebuilt, builds[after]) == []
    assert old.grids == kept
    stamps = [note for made in rebuilt.grids.values() for note in made["footnotes"]
              if unconfirmed.is_stamp(note)]
    assert stamps == ([unconfirmed.stamp(list(PROPOSED))] * len(rebuilt.grids)
                      if after == "proposed" else [])
