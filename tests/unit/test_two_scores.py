"""The stamp of a build and the two scores (ADR-030, decisions 1 and 2; #35, items 3 and 4).

A build of record version 2 lists the decisions nobody confirmed and the provisional rules
of the house it compiled; the grids they reach by the graph carry a last footnote that
names them, which no comparison reads. The build score of gold of version 2 counts the
cells correct apart for the cells only confirmed decisions reach and the others.
"""

from __future__ import annotations

import copy
from dataclasses import replace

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
                              made.not_produced, None, unconfirmed=reach)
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
    # A cell that waits for a decision without a value (ADR-014) is in no group.
    waiting = buildscore.score("visible", gold, candidate,
                               pending={"cell:T/r3/c1": (("tfl.population", "t"),)},
                               unconfirmed={**reach, "cell:T/r3/c1": ("tfl.ae.summary.rows",)})
    assert waiting.two_scores() == {"cells": [2, 3], "confirmed_only": [1, 1],
                                    "unconfirmed": [1, 2], "names": ["pop.safety.rule"],
                                    "custom": [0, 0], "custom_names": []}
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
    pair of version 4, whose records carry no review, is unconfirmed in every cell it builds."""
    from specfirst.score import report, scorer

    machine = chain[0]
    case = hand.case(machine.catalog, machine.house)
    result = scorer.run(machine, case, case.gold_vector(), prove=False)
    said = [line for line in report.lines(result) if "confirmed only" in line]
    assert sorted(line.split(":")[0].strip() for line in said) == ["twin", "visible"], said
    for line in said:
        cells = line.split("cells ")[1].split(";")[0]
        assert f"; confirmed only 0 of 0; unconfirmed {cells}: " in line, line


ALONE = "ae.related.values"


@pytest.fixture(scope="module")
def reviewed_case(chain):
    """HAND01 on version 4 with gold's records reviewed: every one confirmed but
    `ae.related.values`, which reaches some cells of the table and not all."""
    machine = chain[0]
    case = hand.case(machine.catalog, machine.house)
    return replace(case, gold=reviewed(case.gold, (ALONE,)))


def test_the_scorer_builds_gold_with_its_reviews(chain, reviewed_case):
    """Review G1: gold's reviews reach the scorer's gold build, so the cells that only
    confirmed decisions reach are "confirmed only" and the line names the proposed
    decision alone."""
    from specfirst.score import report, scorer

    machine = chain[0]
    assert all("review" in r for r in reviewed_case.gold_vector())
    result = scorer.run(machine, reviewed_case, reviewed_case.gold_vector(), prove=False)
    for name, scored in result.builds.items():
        two = scored.two_scores()
        assert two["names"] == [ALONE], name
        assert two["confirmed_only"][1] > 0 and two["unconfirmed"][1] > 0, two
        assert two["confirmed_only"][1] + two["unconfirmed"][1] == two["cells"][1]
    said = [line for line in report.lines(result) if "confirmed only" in line]
    assert len(said) == 2 and all(line.endswith(f": {ALONE}") for line in said), said


def test_at_stage_t_gold_takes_the_reach_of_the_build_its_adam_came_from(chain):
    """Review G3: a build on delivered ADaM has no graph, so a decision that reaches the
    cells through the derivations of ADaM (the start of treatment) reaches none there;
    gold's reach at stage T is that of its stage C build, and so is its stamp."""
    from specfirst.score import scorer

    machine, through = chain[0], "trt.start.source"
    case = hand.case(machine.catalog, machine.house)
    case = replace(case, gold=reviewed(case.gold, (through,)))
    _, at_c = scorer.staged(machine, case, "visible")
    _, at_t = scorer.staged(machine, replace(case, stage="T"), "visible")
    key = next(key for key in at_c.reached if key[1] == through)
    assert at_c.reached[key] and at_t.reached == at_c.reached
    assert unconfirmed_cells(at_t) == unconfirmed_cells(at_c)
    stamped = [output for output, grid in at_t.grids.items()
               if unconfirmed.stamp([through]) in grid["footnotes"]]
    assert stamped == sorted(at_t.grids)
    # The cached build on delivered ADaM, whose graph is empty, is not changed.
    plain = machine.build(at_t.records, Data(at_t.data, adam=at_t.adam), hand.ARMS)
    assert plain is not at_t and plain.reached[key] == set()
    assert not any(unconfirmed.is_stamp(note) for grid in plain.grids.values()
                   for note in grid["footnotes"])


def test_at_stage_t_gold_keeps_the_edges_and_the_reach_of_its_stage_c_build(chain):
    """`scorer.staged` after the merge of read-1e (ADR-046) and catalog-4b (ADR-030): at
    stage T gold of record version 2 is built again on the ADaM of its stage-C build, a
    build with no graph, no `derives_from` edges and no working columns. The build it
    returns holds the stage-C gold's edges and working columns, which the layers and the
    path read (read-1e's line), and its reach and stamp, which the two scores read
    (catalog-4b's line); either line alone leaves the other out."""
    from specfirst.score import scorer

    machine, through = chain[0], "trt.start.source"
    case = hand.case(machine.catalog, machine.house)
    case = replace(case, gold=reviewed(case.gold, (through,)))
    _, at_c = scorer.staged(machine, case, "visible")
    _, at_t = scorer.staged(machine, replace(case, stage="T"), "visible")
    assert at_c.reviewed and at_t.reviewed and "/visible/T/" in at_t.data
    assert at_c.edges and at_c.through
    assert at_t.edges == at_c.edges and at_t.through == at_c.through
    key = next(key for key in at_c.reached if key[1] == through)
    assert at_c.reached[key] and at_t.reached == at_c.reached
    assert all(unconfirmed.stamp([through]) in grid["footnotes"]
               for grid in at_t.grids.values())


def test_a_rule_reaches_the_cells_of_what_reads_its_columns(chain, builds):
    """Review G5: a provisional rule that governs a column an analysis reads reaches its
    cells; a rule that names no column reaches every cell."""
    from specfirst.edit import rebuild

    machine, made = chain[0], builds["confirmed"]
    every = {cell for grid in made.grids.values() for cell in cells_of(grid)}
    rules = [{"kind": "rule", "id": "r.saffl", "binds": ["adam:ADSL.SAFFL"]},
             {"kind": "rule", "id": "r.none", "binds": []},
             {"kind": "rule", "id": "r.ittfl", "binds": ["adam:ADAE.ITTFL"]}]
    reach = rebuild.unconfirmed_reach(made, machine.catalog, rules, {})
    assert reach == {("rule", "r.saffl", ""): every, ("rule", "r.none", ""): every,
                     ("rule", "r.ittfl", ""): set()}


def test_a_value_that_writes_nothing_reaches_what_another_value_writes(chain):
    """Review G4: `bds.eot.record: none` writes nothing; another value writes rows of
    ADVS, so its elements are the columns of ADVS the build has, and none without ADVS."""
    import pyarrow as pa

    from specfirst.edit import rebuild
    from specfirst.score.candidate import Build

    machine = chain[0]
    unit = machine.catalog.entry("bds.eot.record").units[0]
    with_advs = Build("x", [], adam={"ADVS": pa.table({"USUBJID": ["a"], "AVAL": [1.0]}),
                                     "ADSL": pa.table({"USUBJID": ["a"]})})
    assert rebuild.decision_elements(with_advs, machine.catalog, "bds.eot.record", unit,
                                     []) == {"adam:ADVS.USUBJID", "adam:ADVS.AVAL"}
    assert rebuild.decision_elements(with_advs, machine.catalog, "bds.eot.record", unit,
                                     ["adam:ADVS._EOTRN"]) == {"adam:ADVS._EOTRN"}
    without = Build("x", [], adam={"ADSL": pa.table({"USUBJID": ["a"]})})
    assert rebuild.decision_elements(without, machine.catalog, "bds.eot.record", unit,
                                     []) == set()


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
