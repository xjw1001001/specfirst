"""The scorer on HAND01, the hand-made study (PLAN.md section 13.6, read-1).

The numbers asserted here were worked out by hand from the lists of
subjects and events in `specfirst.score.hand`: the gold table, and for each
planted defect the cells of each dataset that it must change. The scorer
is held against them: detection, the layer, the decision, and that the
decision's gold value gives the gold text again.

The tests build the study with yamaa and the Python result engine: 7 and 9
subjects, a few seconds in all, no fetch cache and no R.
"""

from __future__ import annotations

import dataclasses

import pytest

from specfirst import gates
from specfirst.compile import records
from specfirst.score import attribute, build, command, defects, gate, hand, scorer
from specfirst.score.candidate import Machine, vector
from specfirst.score.reading import same_value

# Two decisions of HAND01's plan (catalog@2): the related values, the total column.
RELATED_VALUES = ("ae.related.values", "mod-ae-emergence")
TOTAL = ("tfl.columns.total", "tfl-ae-summary")


@pytest.fixture(scope="module")
def machine(root):
    return Machine(root)


@pytest.fixture(scope="module")
def case(machine):
    return hand.case(machine.catalog, machine.house)


@pytest.fixture(scope="module")
def control(machine, case):
    return scorer.control_records(machine, case)


@pytest.mark.parametrize("which", ["visible", "twin"])
def test_the_gold_decisions_build_the_table_worked_out_by_hand(machine, case, which):
    _, gold = scorer.staged(machine, case, which)
    table = build.table_of(gold.grids[hand.OUTPUT])
    assert [column[0] for column in table.columns] == ["Placebo", "Low Dose", "High Dose", "Total"]
    ours = {(row[1], column[0]): cell["text"] for (row, column), cell in table.cells.items()}
    assert ours == hand.expected_cells(which)
    assert len(ours) == 28


def test_the_study_states_two_decisions_of_the_slice_and_takes_21_defaults(case):
    scoped = [r for r in case.gold if r["unit"] in case.units]
    assert len(scoped) == 23  # 22 before catalog@4, which adds pop.adsl.subjects
    assert sorted(r["id"] for r in scoped if r["status"] == "stated") == [
        "ae.related.values", "tfl.columns.total"]
    assert {records.class_of(r) for r in scoped} == {"document_rule", "house_default"}
    assert tuple(r["id"] for r in scoped if r["identifiable"] == "unseparated") == (
        hand.UNSEPARATED)
    assert len(hand.UNSEPARATED) == 12
    assert "[1/s1] " in case.documents.texts["sap"]


@pytest.mark.parametrize("stage, decisions", [("C", 23), ("T", 7)])
def test_the_parser_control_scores_100_percent(machine, stage, decisions):
    result = scorer.control(machine, hand.case(machine.catalog, machine.house, stage))
    assert result.perfect
    assert len(result.reading.decisions) == decisions
    for name in ("value", "status", "quote", "span"):
        assert result.reading.total(name) == (decisions, decisions)
    for score in result.builds.values():
        assert (score.produced, score.correct, score.strict, score.lenient) == (1, 28, 1, 1)
        assert score.denominators() == {"shared_rows": 28, "produced": 28, "all": 28}
    assert result.silent == [] and result.behind == {}


def test_the_standard_alone_builds_the_chain_but_the_related_rows(machine, case):
    """ae.related.values has no house default: the build leaves out what it binds and
    its cells wait for it (ADR-014, which changed ADR-005, decision 3; before, nothing
    was built). The house has no total column (open-default@2) and the study states one.
    The arm is held in detail in tests/unit/test_pending.py."""
    result = scorer.standard_alone(machine, case)
    assert [item.key[0] for item in result.reading.wrong()] == ["ae.related.values",
                                                                "tfl.columns.total"]
    # The rows of related and of serious related events wait in the three treatment
    # columns; their cells of the total column are wrong with the column.
    assert result.pending == {RELATED_VALUES: {"visible": 6, "twin": 6}}
    for score in result.builds.values():
        assert score.valid and (score.produced, score.in_gold) == (1, 1)
        assert score.correct == 15
    for dataset in ("visible", "twin"):
        owners = result.owners[dataset]
        assert len(owners) == 7 and {o.column[0] for o in owners} == {"Total"}
        assert {o.row[1] for o in owners if len(o.decisions) == 2} == {
            "Related adverse event", "Serious related adverse event"}
        assert all(TOTAL in o.decisions and o.confirmed and o.note != attribute.HIDDEN
                   for o in owners)
        assert [(a.axis, a.decisions) for a in result.axes[dataset]] == [
            ("rows", (RELATED_VALUES,)), ("columns", (TOTAL,))]
    assert result.behind == {} and result.silent == []


def test_the_standard_alone_gives_the_table_at_stage_t(machine):
    """Every table decision of the study is the house default but the total column: the
    table is gold's without it, and its seven cells are the decision's."""
    result = scorer.standard_alone(machine, hand.case(machine.catalog, machine.house, "T"))
    assert len(result.reading.decisions) == 7
    assert [item.key for item in result.reading.wrong()] == [TOTAL]
    for dataset, score in result.builds.items():
        assert score.correct == 21 and len(result.owners[dataset]) == 7
        assert all(o.decisions == (TOTAL,) for o in result.owners[dataset])


def test_stage_t_reads_table_decisions_only(machine, case):
    staged = dataclasses.replace(case, stage="T")
    with pytest.raises(scorer.ScoreError, match="table decisions only"):
        scorer.run(machine, staged, [])


def test_outside_the_scope_the_gold_value_stands(machine, case):
    candidate = [{"id": "tfl.output.include", "unit": "tfl-demographics",
                  "value": {"rule": "included"}},
                 {"id": "tfl.population", "unit": "tfl-ae-summary",
                  "value": {"rule": "randomized"}}]
    made = {(r["id"], r["unit"]): r["value"] for r in vector(
        machine.catalog, machine.house, case.gold, candidate, case.units, case.features)}
    assert made[("tfl.output.include", "tfl-demographics")] == {"rule": "not_included"}
    assert made[("tfl.population", "tfl-ae-summary")] == {"rule": "randomized"}
    # No default: left open, and pending in the build (ADR-014).
    assert ("ae.related.values", "mod-ae-emergence") not in made
    assert made[("ae.teae.end", "mod-ae-emergence")] == {"rule": "last_dose_plus_days",
                                                        "days": 30}


# Planted defect -> (layer, the cells it must change on the visible data and on the
# twin, whether an axis must differ), each worked out by hand.
EXPECTED = {
    "S1-arms": ("L6", 2, 2, False),
    "S2-set": ("L5", 12, 11, False),
    "S2-set-rule": ("L4", 0, 9, False),
    "S3-window": ("L4", 0, 2, False),
    "S4-denominator": ("L5", 2, 1, False),
    "S5-column": ("L7", 7, 7, True),
    # Every percent that is no whole number: the six of the total column of the visible
    # table; on the twin 33.3 of the placebo arm and 57.1, 28.6, 14.3, 14.3 and 14.3 of
    # the total column.
    "S7-rounded": ("L6", 6, 6, False),
    "S9-sort": ("L7", 0, 0, True),
    "S9-sort-build": ("L7", 0, 0, True),
    "S10-frozen": ("L4", 0, 2, False),
}
BY_ID = {defect.id: defect for defect in defects.DEFECTS}


@pytest.mark.parametrize("name", list(EXPECTED))
def test_a_planted_defect_is_detected_and_attributed(machine, case, control, name):
    layer, visible, twin, axis = EXPECTED[name]
    outcome = defects.run_one(machine, case, BY_ID[name], *control)
    assert outcome.problems == []
    assert outcome.passed and outcome.defect.layer == layer
    result = outcome.result
    assert len(result.builds["visible"].wrong()) == visible
    assert len(result.builds["twin"].wrong()) == twin
    for dataset, cells in (("visible", visible), ("twin", twin)):
        owners = result.owners[dataset]
        assert len(owners) == cells and {o.layer for o in owners} <= {layer}
        assert bool(result.axes[dataset]) == axis
        assert result.builds[dataset].perfect == (cells == 0 and not axis)
        wanted = (outcome.planted.decision,) if outcome.planted.decision else ()
        for owner in [*owners, *result.axes[dataset]]:
            assert owner.decisions == wanted
            assert owner.confirmed is (True if wanted else None)
    if outcome.planted.decision:
        assert [item.key for item in result.reading.wrong()] == [outcome.planted.decision]
        assert result.silent == [] and result.behind == {}


# A quote that is not in the document cannot stand inside the gold span either.
@pytest.mark.parametrize("name, failing", [("S11-quote", {"quote", "span"}),
                                           ("S12-span", {"span"})])
def test_a_planted_citation_fails_its_dimension_and_nothing_else(machine, case, control, name,
                                                                 failing):
    outcome = defects.run_one(machine, case, BY_ID[name], *control)
    assert outcome.passed and outcome.problems == []
    assert outcome.defect.dimension in failing
    reading = outcome.result.reading
    for other in ("value", "status", "quote", "span"):
        right, of = reading.total(other)
        assert (of - right) == (1 if other in failing else 0), other
    assert all(score.perfect for score in outcome.result.builds.values())


def test_two_defects_of_the_plan_do_not_apply_and_say_why():
    absent = [defect for defect in defects.DEFECTS if defect.layer is None]
    assert [defect.id for defect in absent] == ["S6-quantile", "S8-baseline"]
    assert all(defect.plant is None and "does not apply" in defect.note for defect in absent)
    # The twelve of section 9.5: ten are planted, two of them in two ways.
    assert len(defects.DEFECTS) == 14
    assert len({defect.plan for defect in defects.DEFECTS}) == 12
    nearest = [defect.id for defect in defects.DEFECTS if "nearest thing" in defect.note
               or "the slice has no" in defect.note or "the slice orders one thing" in defect.note]
    assert nearest == ["S7-rounded", "S9-sort", "S10-frozen"]


def test_the_suite_passes_and_prints_every_defect(machine, case):
    lines: list[str] = []
    passed, outcomes = defects.suite(machine, case, lines.append)
    assert passed and len(outcomes) == 14
    text = "\n".join(lines)
    assert "control: the gold decisions, through the parser, score 100%" in text
    assert "12 of 12 planted here; 12 of 12 detected and attributed" in text
    assert "S8-baseline: a baseline taken from the wrong record (E26)" in text


def test_the_suite_stops_when_the_control_does_not_hold(machine, case):
    broken = [dict(r) for r in case.gold]
    for record in broken:
        if record["id"] == "tfl.columns.total":
            record["status"] = "default"  # gold calls a stated decision a default
    lines: list[str] = []
    passed, outcomes = defects.suite(
        machine, dataclasses.replace(case, id="broken", gold=broken), lines.append)
    assert not passed and outcomes == []
    assert "no planted defect counts" in lines[-1]


def misread(control, changes):
    records = control[0]
    return [{**r, "value": changes[r["id"]]} if r["id"] in changes else r for r in records]


@pytest.mark.parametrize("entry, value", [
    ("tfl.rounding.rule", {"rule": "half_even"}),
    ("date.studyday.origin", {"rule": "dm_rfstdtc"}),
])
def test_a_wrong_value_that_these_data_cannot_show(machine, case, control, entry, value):
    """No percent of the study lies on a half, and no table of the slice shows a study
    day: the reading score has the error, no cell has it, and the report says so."""
    result = scorer.run(machine, case, misread(control, {entry: value}), documents=control[1])
    assert [item.key[0] for item in result.reading.wrong()] == [entry]
    assert all(score.perfect for score in result.builds.values())
    assert [key[0] for key in result.silent] == [entry] and result.behind == {}
    assert not result.perfect


def owners_of(result, dataset):
    """(row label, column header) -> (layer, the IDs of the owning decisions, confirmed)."""
    return {(o.row[1], o.column[0]): (o.layer, tuple(key[0] for key in o.decisions), o.confirmed)
            for o in result.owners[dataset]}


def test_two_wrong_decisions_and_each_cell_has_the_owner_that_changes_it(machine, case, control):
    """Section 9.4, with every claim run. The emergence without an end changes two
    cells of the twin (the event on the 31st day); a count of zero without its percent
    changes eight cells of the visible table and twelve of the twin. With both wrong, no
    cell of the display belongs to the module: the results of those cells are the
    gold results, whatever differs in ADAE (review of read-1a, finding R2)."""
    result = scorer.run(machine, case, misread(control, {
        "ae.teae.end": {"rule": "no_end"},
        "tfl.percent.format": {"rule": "one_decimal_zero_blank", "decimals": 1}}),
        documents=control[1])
    display = ("L7", ("tfl.percent.format",), True)
    assert set(owners_of(result, "visible").values()) == {display}
    assert len(result.owners["visible"]) == 8
    twin = owners_of(result, "twin")
    assert len(twin) == 14
    module = {cell for cell, owner in twin.items() if owner == ("L4", ("ae.teae.end",), True)}
    assert module == {("Any adverse event", "Placebo"), ("Any adverse event", "Total")}
    assert all(owner == display for cell, owner in twin.items() if cell not in module)
    assert result.silent == [] and result.behind == {}


def test_two_wrong_decisions_behind_one_cell_own_it_together(machine, case, control):
    """The rule of the safety set and the set the table names, both wrong. On the
    visible data every dosed subject is randomized: only the table's set differs,
    and its twelve cells are its own. On the twin the candidate's table is on the
    randomized set, with L3 and without X1. Five cells are wrong under the table
    decision alone and right under the other alone (the low dose column): the table
    decision owns them. Six are wrong under each alone (the total column: back on the
    safety set, its rule of at least one dose brings X1 in; on the randomized set, L3
    is in): no one decision gives the gold text, both together do, and the owner is the
    far end with both."""
    result = scorer.run(machine, case, misread(control, {
        "pop.safety.rule": {"rule": "at_least_one_dose"},
        "tfl.population": {"rule": "randomized"}}), documents=control[1])
    table = ("L5", ("tfl.population",), True)
    assert set(owners_of(result, "visible").values()) == {table}
    assert len(result.owners["visible"]) == 12
    twin = owners_of(result, "twin")
    both = ("L4", ("pop.safety.rule", "tfl.population"), True)
    assert {cell for cell, owner in twin.items() if owner == both} == {
        ("", "Total"), ("Any adverse event", "Total"), ("Related adverse event", "Total"),
        ("Serious adverse event", "Total"), ("Serious related adverse event", "Total"),
        ("Adverse event leading to discontinuation of study treatment", "Total")}
    assert {cell for cell, owner in twin.items() if owner == table} == {
        ("", "Low Dose"), ("Any adverse event", "Low Dose"),
        ("Related adverse event", "Low Dose"), ("Serious adverse event", "Low Dose"),
        ("Serious related adverse event", "Low Dose")}
    assert len(twin) == 11
    joint = [o for o in result.owners["twin"] if len(o.decisions) == 2]
    assert all(o.note == attribute.JOINT and o.element == "adam:ADSL.SAFFL" for o in joint)
    assert result.silent == [] and result.behind == {}


def test_a_defect_of_the_build_beside_a_wrong_decision(machine, case, control):
    """Every percent rounded twice, and the table on the wrong set. A cell that the
    rounding alone makes wrong is not the decision's: the claim of the decision is
    run, fails, and the cell is owned by the results (L6), with no decision."""
    planted = BY_ID["S7-rounded"].plant(machine, case, control[0])
    result = scorer.run(machine, case, misread(control, {"tfl.population": {"rule": "randomized"}}),
                        hooks=planted.hooks, documents=control[1])
    twin = owners_of(result, "twin")
    # Placebo has the same three subjects in both sets: 1 of 3 is 33.3, shown as 33.0.
    assert twin[("Any adverse event", "Placebo")] == ("L6", (), None)
    # The low dose column has another subject (L3): the decision's, whatever the rounding.
    assert twin[("", "Low Dose")] == ("L5", ("tfl.population",), True)
    assert {owner for owner in twin.values()} == {("L6", (), None),
                                                  ("L5", ("tfl.population",), True)}
    assert not any(o.confirmed is False for name in result.owners for o in result.owners[name])


def test_a_claim_that_fails_is_no_owner(machine, case, control, monkeypatch):
    """Rule R5 for the run of a claim: a machine whose `decides` edges all point at
    the first differing decision. The claim of that decision is run for every cell
    and holds only for its own; the other cells go to the decision that holds."""
    key = ("ae.teae.end", "mod-ae-emergence")
    class Everything(set):
        """A set of elements that holds every element."""

        def __and__(self, other):
            return other

        def __or__(self, other):
            return self

        __ror__ = __or__

    everything = Everything()
    real = machine.changes
    monkeypatch.setattr(machine, "changes", lambda records, k, value: (
        everything if k == key else real(records, k, value)))
    result = scorer.run(machine, case, misread(control, {
        "ae.teae.end": {"rule": "no_end"},
        "tfl.percent.format": {"rule": "one_decimal_zero_blank", "decimals": 1}}),
        documents=control[1])
    twin = owners_of(result, "twin")
    assert sum(1 for owner in twin.values() if owner[1] == ("ae.teae.end",)) == 2
    assert sum(1 for owner in twin.values() if owner == ("L7", ("tfl.percent.format",), True)) == 12


def test_without_a_run_the_owner_is_the_first_claim(machine, case, control):
    result = scorer.run(machine, case, misread(control, {
        "ae.teae.end": {"rule": "no_end"},
        "tfl.percent.format": {"rule": "one_decimal_zero_blank", "decimals": 1}}),
        documents=control[1], prove=False)
    twin = owners_of(result, "twin")
    assert {owner[2] for owner in twin.values()} == {None}
    # The display cells are the display's without any run: their results are gold's.
    assert sum(1 for owner in twin.values() if owner[0] == "L7") == 12


def test_every_wrong_cell_must_have_an_owner(machine, case, control, monkeypatch):
    """Rule R5 for the suite: a scorer that leaves every second wrong cell without
    an owner (review of read-1a, finding R3)."""
    real = attribute.attribute

    def half(*args, **kwargs):
        owners, axes = real(*args, **kwargs)
        return owners[::2], axes

    monkeypatch.setattr(attribute, "attribute", half)
    outcome = defects.run_one(machine, case, BY_ID["S2-set"], *control)
    assert not outcome.passed and outcome.state == "failed"
    assert any("wrong cells have" in problem for problem in outcome.problems)


def test_an_axis_of_columns_is_owned_by_the_data_behind_it(machine, case, control):
    """A decision that writes the treatment label in another way changes the headers
    of the treatment columns. The columns are the values of the grouping variable:
    the axis rests on data, and its owner is found at L4 like that of a cell
    (lesson 52: the walk of an axis began at the analyses, and the axis had no owner)."""
    key = ("trt.actual.source", "mod-treatment")
    result = scorer.run(machine, case, misread(control, {key[0]: {"rule": "first_ex_treatment"}}),
                        documents=control[1])
    for dataset in ("visible", "twin"):
        table = build.table_of(scorer.staged(machine, case, dataset)[1].grids[hand.OUTPUT])
        score = result.builds[dataset].outputs[0]
        assert not score.columns_equal and score.rows_equal
        # The three treatment columns have other headers; the total column stands.
        assert len(result.owners[dataset]) == 21 == len(table.cells) - len(table.rows)
        assert {cell.reason for cell in score.wrong} == {"no_column"}
        [axis] = result.axes[dataset]
        assert (axis.axis, axis.layer, axis.element) == ("columns", "L4", "adam:ADSL.TRT01A")
        for owner in [axis, *result.owners[dataset]]:
            assert owner.layer == "L4" and owner.decisions == (key,) and owner.confirmed is True
    assert result.silent == [] and result.behind == {}


def test_the_candidate_and_gold_differ_only_where_the_decisions_do(machine, case, control):
    """A candidate that is right is built from the very vector of gold."""
    made = vector(machine.catalog, machine.house, case.gold, control[0], case.units)
    assert all(same_value(one["value"], two["value"]) and one["id"] == two["id"]
               for one, two in zip(made, case.gold_vector(), strict=True))


def test_the_unseparated_decisions_are_those_no_other_value_shows(machine, case):
    """`identifiable` is filled by the machine, never by the author (section 4.3): the
    first version of the study marked two decisions; mutation finds twelve under
    open-default@4 (catalog@4 adds pop.adsl.subjects, and every rule holds every subject
    of the study), eleven under open-default@3, ten under open-default@2 (catalog@3 adds
    ae.teae.no_start, and the study has no event without a start date), nine under
    open-default@1 (the grouping of the safety set is the tenth, as every subject of the
    set is dosed as planned)."""
    found = scorer.separation(machine, case, first_only=True)
    assert len(found) == 23
    silent = tuple(key[0] for key, values in found.items()
                   if not any(any(changed.values()) for _, changed in values))
    assert silent == hand.UNSEPARATED
    # A separated decision is shown by at least one value; a value need not show.
    window = found[("ae.teae.end", "mod-ae-emergence")]
    assert window[0][0] == {"rule": "no_end"} and window[0][1] == {"visible": 0, "twin": 2}
    # The twin of a hand-made study is no superset of its visible data: the source of
    # the treatment end date is shown by the visible data only.
    end = found[("trt.end.source", "mod-treatment")]
    assert end[0][0] == {"rule": "last_ex_start_date"} and end[0][1] == {"visible": 4, "twin": 0}


def test_the_command_scores_an_arm(root, capsys):
    assert command.main(root, ["hand", "--arm", "C", "--stage", "T"]) == 0
    text = capsys.readouterr().out
    assert "case hand01, arm C, stage T" in text and "every score is 100%" in text
    assert "twin: cells correct: 28 of 28 gold cells of the outputs produced" in text


def test_the_gate_of_the_part_has_the_checks_of_the_plan():
    """ADR-005, part read-1a: the planted defects and the parser control, on the
    hand-made study and on the kits of gen-2a; the pilot is a report. Drift first."""
    from specfirst.gen import gate2

    names = [check.name for check in gates.GATES["read-1a"]]
    assert names[0] == "environment" and names[-1] == "ASCII"
    assert {"unit tests", "hand-made study", "separation", "parser control", "standard alone",
            "planted defects", "pilot", "pilot tests", "kits of gen-2a",
            "cache untouched"} <= set(names)
    # The kits are those of the gate of gen-2a: its seed, its count, its limit of workers.
    assert (gate2.SEED, gate2.COUNT) == ("gen-2a", 10) and gate2.MAX_WORKERS <= 4
    assert gate.write_kits.__defaults__ == (gate2.SEED, gate2.COUNT)


def test_the_checks_of_the_gate_hold_on_the_hand_made_study(root):
    lines: list[str] = []
    assert gate.hand_table(root, lines.append)
    assert gate.control(root, lines.append)
    assert gate.arms(root, lines.append)
    assert gate.planted_defects(root, lines.append)
    text = "\n".join(lines)
    assert "HAND01, twin: 28 of 28 cells are the cells worked out by hand" in text
    assert "the control fails on the changed document: yes" in text
    assert ("arm S, stage T: tfl.columns.total is the one wrong decision and owns the 7 cells "
            "of the total column alone: yes") in text
    assert "every defect that applies is planted on HAND01, detected and attributed: yes" in text


def test_the_control_check_fails_on_an_arm_c_that_reads_no_document(root, monkeypatch):
    """Rule R5 for check 7 (review of read-1a, finding R3): the changed document goes
    through `scorer.control`, so a control that takes the gold records and reads
    nothing does not see the change, and the check says so."""
    def blind(machine, case):
        return [dict(r) for r in case.gold if r["unit"] in case.units], case.documents

    monkeypatch.setattr(scorer, "control_records", blind)
    lines: list[str] = []
    assert gate.control(root, lines.append) is False
    assert lines[-1] == "the control fails on the changed document: NO"


def test_the_defects_check_fails_when_a_defect_cannot_be_planted(root, monkeypatch):
    """Rule R5 for check 9: on HAND01 every defect that applies must be planted."""
    index = next(n for n, defect in enumerate(defects.DEFECTS) if defect.id == "S5-column")
    unplanted = dataclasses.replace(defects.DEFECTS[index],
                                    plant=lambda machine, case, records: "nothing to plant in")
    monkeypatch.setattr(defects, "DEFECTS", (*defects.DEFECTS[:index], unplanted,
                                             *defects.DEFECTS[index + 1:]))
    lines: list[str] = []
    assert gate.planted_defects(root, lines.append) is False
    assert lines[-1].endswith("detected and attributed: NO")


def test_the_hand_table_check_fails_on_another_table(root, monkeypatch):
    """Rule R5 for the check itself: one cell of the table by hand is changed."""
    twin = {**hand.EXPECTED["twin"], "": ("(N=3)", "(N=2)", "(N=2)", "(N=9)")}
    monkeypatch.setattr(hand, "EXPECTED", {**hand.EXPECTED, "twin": twin})
    lines: list[str] = []
    assert gate.hand_table(root, lines.append) is False
    assert any("problem: " in line and "'(N=9)'" in line for line in lines)
    assert "HAND01, twin: 27 of 28 cells are the cells worked out by hand" in lines


# ---- the plan and the parts of an output (issues #38 and #50, ADR-033) --------------------


def test_the_control_plans_the_one_output_of_gold(machine, case, control):
    result = scorer.run(machine, case, control[0], arm="C", documents=control[1])
    for dataset, score in result.builds.items():
        plan = score.planning
        assert [one.id for one in plan.gold] == [one.id for one in plan.planned] == [
            "tfl-ae-summary"]
        assert plan.perfect and score.perfect
        assert (f"{dataset}: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 "
                "outputs planned") in score.lines()
        # Every part of the output is identical: 2 titles, 4 column headers, 7 row labels
        # (the counts under the headers are a row), 28 cells, no footnote.
        [output] = score.outputs
        assert output.verdict == "identical" and output.differing == []
        assert {name: (part.gold, part.identical) for name, part in output.parts.items()} == {
            "titles": (2, 2), "column_headers": (4, 4), "row_labels": (7, 7),
            "cells": (28, 28), "footnotes": (0, 0)}


def test_an_output_that_is_not_planned_is_missing_and_not_only_not_produced(machine, case,
                                                                           control):
    """A reading that leaves the table out (tfl.output.include): the output is missing
    from the plan, by its family, which is another finding than an output that was
    planned and did not build."""
    records = defects.with_value(control[0], ("tfl.output.include", "tfl-ae-summary"),
                                 {"rule": "not_included"})
    result = scorer.run(machine, case, records, documents=control[1])
    for score in result.builds.values():
        plan = score.planning
        assert (len(plan.matched), len(plan.gold), len(plan.planned)) == (0, 1, 0)
        assert plan.missing_by_axis() == {"family": ["tfl-ae-summary"]} and not plan.extra
        assert (score.produced, score.in_gold) == (0, 1)
        assert score.verdicts() == {"differs": 1}
        lines = score.lines()
        assert lines[1].endswith("planned outputs: recall 0 of 1 outputs in gold; precision "
                                 "none to judge (no output planned)")
        assert lines[2].endswith("planned outputs, missing: on the axis family: tfl-ae-summary")


def test_the_planned_outputs_are_read_from_the_compiled_layouts():
    """One output per compiled layout, named by a kit where it says which output an ID
    is; an output that waits for a decision without a value is planned (ADR-014);
    decisions that do not compile plan nothing that can be read."""
    from types import SimpleNamespace

    from specfirst import outputid

    made = SimpleNamespace(failure=None, files={}, pending={}, layouts={
        "tfl-ae-summary": {"layout": 0, "output": "Out_AESUM"},
        "tfl-ae-soc-pt": {"output": {"id": "Out_AESOC"}}})
    assert {name: one.id for name, one in scorer.planned(made).items()} == {
        "Out_AESOC": "tfl-ae-soc-pt", "Out_AESUM": "tfl-ae-summary"}
    known = {"Out_AESOC": outputid.variant("tfl-ae-soc-pt", {"subset": "serious"}),
             "Out_VS": outputid.variant("tfl-vitals-by-visit")}
    assert scorer.planned(made, known)["Out_AESOC"].id == "tfl-ae-soc-pt[subset=serious]"
    waits = SimpleNamespace(failure=None, files={}, layouts={}, pending={
        "output:Out_VS": (("vs.baseline", "mod-vitals"),),
        "adam:ADVS.BASE": (("vs.baseline", "mod-vitals"),)})
    assert {name: one.id for name, one in scorer.planned(waits, known).items()} == {
        "Out_VS": "tfl-vitals-by-visit"}
    # The limit of ADR-033, decision 4: an output that waits and that gold does not name
    # is not counted, neither planned nor more (review of read-1b, F1).
    assert scorer.planned(waits, {}) == {}
    broken = SimpleNamespace(failure="the decisions do not compile", files={}, layouts={},
                             pending={})
    assert scorer.planned(broken) is None
    # The plan of a candidate with a table more than gold has: precision falls, the output
    # is listed by its family, and a build with such a plan is not perfect.
    plan = outputid.plan([outputid.variant("tfl-ae-summary")], scorer.planned(made).values())
    assert plan.extra_by_axis() == {"family": ["tfl-ae-soc-pt"]}
    assert not build.score("visible", {}, {}, planning=plan).perfect
    assert build.score("visible", {}, {}).perfect


PARTS = {  # defect -> (part, wrong cells, axes that are not the gold axes, strict)
    "W1-footnote": ("footnotes", 0, 0, 1),
    "W2-label": ("row_labels", 0, 1, 0),
    "W3-numbers": ("cells", 2, 0, 0),
}


@pytest.mark.parametrize("name", list(PARTS))
def test_a_defect_of_the_parts_shows_in_its_part_and_in_no_other(machine, case, control, name):
    part, wrong, axes, strict = PARTS[name]
    defect = next(one for one in defects.PART_DEFECTS if one.id == name)
    outcome = defects.run_one(machine, case, defect, *control)
    assert outcome.problems == [] and outcome.passed and defect.part == part
    for dataset, score in outcome.result.builds.items():
        [output] = score.outputs
        assert (output.verdict, output.differing) == ("differs", [part])
        assert (len(score.wrong()), score.strict) == (wrong, strict)
        assert len(outcome.result.axes[dataset]) == axes
        assert len(outcome.result.owners[dataset]) == wrong
    visible = outcome.result.builds["visible"].outputs[0]
    if name == "W1-footnote":
        # The four scores do not see a footnote: the build is perfect, the verdict is not.
        assert all(score.perfect for score in outcome.result.builds.values())
        found = visible.parts["footnotes"]
        assert (found.gold, found.identical, found.differs, found.extra) == (0, 0, 0, 1)
    if name == "W2-label":
        # One label of seven differs; its four cells are those of a row both tables have.
        found = visible.parts["row_labels"]
        assert (found.gold, found.identical, found.differs, found.extra) == (7, 6, 1, 0)
        [(ours, theirs)] = visible.relabelled_rows
        assert theirs[1] == ours[1] + defects.REWORDED
        assert (visible.correct, visible.shared_row_cells, visible.gold_cells) == (28, 28, 28)
        assert visible.lenient and not visible.rows_equal and visible.extra_rows == []
        [axis] = outcome.result.axes["visible"]
        assert (axis.axis, axis.layer, axis.decisions) == ("rows", "L7", ())
        # Planted (rule R5): the scorer before the second pass reads the same candidate as
        # a row that is missing, a row more and four wrong cells, on each dataset.
        assert defects.first_pass_alone(machine, case, outcome.planted) == {
            "visible": (4, 1, 1), "twin": (4, 1, 1)}
    if name == "W3-numbers":
        found = visible.parts["cells"]
        assert (found.gold, found.identical, found.differs) == (28, 26, 2)
        assert visible.parts["row_labels"].verdict == "identical"
        assert visible.relabelled_rows == []


def test_the_suite_of_the_parts_passes_and_stops_without_its_control(machine, case):
    lines: list[str] = []
    passed, outcomes = defects.part_suite(machine, case, lines.append)
    assert passed and [outcome.defect.id for outcome in outcomes] == list(PARTS)
    text = "\n".join(lines)
    assert "every part of every output is identical" in text
    assert "planted defects of the parts on hand01: 3 of 3 planted, detected in their " in text
    # The defects of section 9.5 are counted apart, as before.
    assert len(defects.DEFECTS) == 14 and not any(d.part for d in defects.DEFECTS)
    broken = [dict(r) for r in case.gold]
    for record in broken:
        if record["id"] == "tfl.columns.total":
            record["status"] = "default"
    lines.clear()
    passed, outcomes = defects.part_suite(
        machine, dataclasses.replace(case, id="broken", gold=broken), lines.append)
    assert not passed and outcomes == [] and "no planted defect counts" in lines[-1]


def test_a_defect_of_the_parts_that_shows_in_another_part_fails(machine, case, control,
                                                                 monkeypatch):
    """Rule R5 for the judge of the parts: the plant of the label, judged as a defect of
    the footnotes, is neither detected nor attributed."""
    label = next(one for one in defects.PART_DEFECTS if one.id == "W2-label")
    outcome = defects.run_one(machine, case, dataclasses.replace(label, part="footnotes"),
                              *control)
    assert not outcome.detected and not outcome.passed
    assert any("the footnotes do not differ" in problem for problem in outcome.problems)
    # And without the second pass of the row pairing the plant of the label fails its own
    # judge: its cells are wrong.
    from specfirst.score import build as buildmod

    first = buildmod.compare_output
    monkeypatch.setattr(buildmod, "compare_output",
                        lambda *args, **more: first(*args, **{**more, "pair_again": False}))
    outcome = defects.run_one(machine, case, label, *control)
    assert not outcome.passed
    assert any("a wording error reads as a number error" in p for p in outcome.problems)


def test_the_checks_of_read_1b_and_read_1c_hold(root):
    lines: list[str] = []
    assert gate.identity(root, lines.append)
    assert gate.planning(root, lines.append)
    assert gate.part_defects(root, lines.append)
    text = "\n".join(lines)
    assert "Out14-3-3-1a = tfl-vitals-by-visit[component=horizontal]" in text
    assert "planted, a cut that takes the first alone is refused: yes" in text
    assert ("the example of the issue: planned outputs: recall 4 of 4 outputs in gold; "
            "precision 4 of 6 outputs planned") in text
    assert "is missing on the axis subset: yes" in text
    assert ("W2-label by the first pass alone, twin: 4 gold cells wrong, 1 rows of gold not "
            "shown, 1 rows more than gold has") in text
    assert lines[-1].endswith("a row that is missing, a row more and wrong cells: yes")
    for name, checks in (("read-1b", {"output identity", "planning", "pilot"}),
                         ("read-1c", {"planted defects", "parts", "pilot", "parser control"})):
        names = [check.name for check in gates.GATES[name]]
        assert names[0] == "environment" and names[-1] == "ASCII" and checks <= set(names)


def test_the_parts_check_fails_when_a_defect_of_the_parts_cannot_be_planted(root, monkeypatch):
    unplanted = dataclasses.replace(defects.PART_DEFECTS[1],
                                    plant=lambda machine, case, records: "nothing to plant in")
    monkeypatch.setattr(defects, "PART_DEFECTS", (defects.PART_DEFECTS[0], unplanted,
                                                  defects.PART_DEFECTS[2]))
    lines: list[str] = []
    assert gate.part_defects(root, lines.append) is False
    assert "NO" in lines[-1]


def test_the_identity_check_fails_on_a_family_the_catalog_does_not_have(root, monkeypatch):
    """Review of read-1b, F5: a misspelt family passes the kit's parser and its cut; the
    gate's check holds every family against the catalog."""
    import yaml

    from specfirst import kit as realkits

    path = realkits.manifest_path(root, "cdiscpilot01")
    text = path.read_text(encoding="ascii")
    assert text.count("family: tfl-ae-summary\n") == 1
    misspelt = realkits.parse_kit(yaml.safe_load(text.replace(
        "family: tfl-ae-summary\n", "family: tfl-ae-sumary\n")))
    monkeypatch.setattr(realkits, "load_kit", lambda root, kit_id: misspelt)
    lines: list[str] = []
    assert gate.identity(root, lines.append) is False
    assert any(line.endswith("NO (unknown: tfl-ae-sumary)") for line in lines)


def test_the_planning_check_fails_on_outputs_paired_by_their_family(root, monkeypatch):
    """Review of read-1b, F5: the planted scorer of issue #38, which pairs outputs by
    family: the issue's example then reads as a plan without an output more."""
    from specfirst import outputid

    by_id = outputid.plan

    def by_family(gold, planned):
        return by_id(list({outputid.variant(one.family): 0 for one in gold}),
                     list({outputid.variant(one.family): 0 for one in planned}))

    monkeypatch.setattr(outputid, "plan", by_family)
    lines: list[str] = []
    assert gate.planning(root, lines.append) is False
