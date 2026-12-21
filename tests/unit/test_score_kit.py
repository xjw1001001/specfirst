"""The scorer on a generated kit (specfirst.score.kit; PLAN.md section 13.6, read-1).

One kit is written once for the module, without the R engine, as the tests
of the generator write theirs (tests/unit/test_gen_kits.py). It is kit 7 of
a set: its scenario states an emergence window of days, so the planted
window applies. What a kit of another seed decides is not asserted here:
the tests hold what must be true of every kit, and the checks of the module
against planted defects (rule R5).
"""

from __future__ import annotations

import copy
import dataclasses
import json
import shutil

import pytest

from specfirst.compile import house as houses
from specfirst.gen import decisions
from specfirst.gen import kits as genkits
from specfirst.score import attribute, command, defects, layers, report, scorer
from specfirst.score import kit as kits

SEED = "unit-score"
NUMBER = 7
# catalog-4d2: a kit whose gold of pop.adsl.subjects is not the house default (kit 7's is
# all_dm): kit 4 of gen-2a's seed, on which arm S at stage C raised IndexError in the
# attribution before the far end of a cycle (ADR-008, amendment of catalog-4d, part 4d2).
ADSL_SEED = "gen-2a"
ADSL_NUMBER = 4
ADSL_KEY = ("pop.adsl.subjects", "mod-populations")


@pytest.fixture(scope="module")
def folder(root, tmp_path_factory):
    out = tmp_path_factory.mktemp("score-kits") / f"kit-{NUMBER:03d}"
    genkits.generate(root, genkits.kit_seed(SEED, NUMBER), out, genkits.split_of(NUMBER),
                     with_r=False, number=NUMBER)
    return out


@pytest.fixture(scope="module")
def kit(folder):
    return kits.load(folder)


@pytest.fixture(scope="module")
def machine(root, kit):
    return kits.machine_of(root, kit)


@pytest.fixture(scope="module")
def adsl(root, tmp_path_factory):
    """Kit 4 of gen-2a's seed, read: its kit, its machine and its case of stage C."""
    out = tmp_path_factory.mktemp("score-kits") / f"kit-{ADSL_NUMBER:03d}"
    genkits.generate(root, genkits.kit_seed(ADSL_SEED, ADSL_NUMBER), out,
                     genkits.split_of(ADSL_NUMBER), with_r=False, number=ADSL_NUMBER)
    kit = kits.load(out)
    machine = kits.machine_of(root, kit)
    gold = next(r["value"] for r in kit.records if (r["id"], r["unit"]) == ADSL_KEY)
    default = houses.default_value(machine.catalog, machine.house, *ADSL_KEY)
    assert gold != default == {"rule": "all_dm"}, \
        f"kit {ADSL_NUMBER} of {ADSL_SEED}: gold {gold} is the house default; take another kit"
    return kit, machine, kits.case(kit, machine.catalog), default


@pytest.fixture(scope="module")
def scored(machine, kit):
    lines: list[str] = []
    return kits.score_kit(machine, kit, lines.append, "kit-007"), lines


def test_a_kit_is_read_as_a_case(machine, kit):
    assert kit.units == decisions.SLICE_UNITS and set(kit.data) == {"visible", "twin"}
    case = kits.case(kit, machine.catalog)
    assert case.units == kit.units
    assert case.standard_form == ("protocol-standard", "sap-standard")
    assert set(case.documents.texts) == {"protocol", "sap", "protocol-standard", "sap-standard",
                                         "house"}
    # Kit 7 of a set is a kit of the ask demo: the oracle answers what the documents leave
    # out, and the parser control asks for it (docs/decisions/ADR-009.md, decision 4).
    assert kit.manifest["documents"]["tier"] == "ask" and case.oracle
    assert set(case.oracle) == {(r["id"], r["unit"]) for r in kit.records
                                if r["status"] == "asked"}
    assert kits.case(kit, machine.catalog, "T").units == ("tfl-ae-summary",)
    arms = case.arms(case.gold_vector())
    assert len(arms) == kit.manifest["study"]["arms"]
    # catalog-4d1: an arm also carries `label`, the protocol's name that heads its
    # column when no subject entered it (gen.gold.planned_values).
    assert all(set(arm) == {"code", "dose", "names", "label"} for arm in arms)
    assert all(arm["label"] in arm["names"] for arm in arms)
    # The other values of a decision are those the matrix of the kit was built with.
    key = ("tfl.population", "tfl-ae-summary")
    gold = next(r["value"] for r in kit.records if (r["id"], r["unit"]) == key)
    others = case.variants(key)
    assert others and gold not in others
    assert {pair["second"] for item in kit.matrix["decisions"] if item["id"] == key[0]
            for pair in item["pairs"] if pair["gold"]} == {value["rule"] for value in others}
    assert case.variants(("no.such.entry", "tfl-ae-summary")) == []


def test_a_folder_that_is_no_kit_is_refused(tmp_path):
    with pytest.raises(kits.KitError, match="not a kit"):
        kits.load(tmp_path)


def test_a_kit_whose_files_are_not_those_of_its_manifest_is_refused(folder, tmp_path):
    """Rule R3 (review of read-1a, finding R6). A decision marked unseparated, or
    given another class, would be scored in another way, and the gold check does
    not see it: the hashes of the manifest do."""
    drifted = tmp_path / "kit"
    shutil.copytree(folder, drifted)
    path = drifted / "gold" / "decisions.jsonl"
    lines = path.read_text(encoding="ascii").splitlines()
    record = json.loads(lines[0])
    record["identifiable"] = "unseparated" if record.get("identifiable") != "unseparated" \
        else "separated"
    lines[0] = json.dumps(record, sort_keys=True, separators=(",", ":"))
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    with pytest.raises(kits.KitError, match="not the files of kit.yaml.*gold/decisions.jsonl"):
        kits.load(drifted)
    assert command.main(drifted.parent.parent, ["kit", str(drifted), "--arm", "C"]) == 1


def test_the_gold_of_the_kit_is_built_again(machine, kit):
    """The scorer builds gold from the gold decisions; it must be the gold of the files."""
    assert kits.gold_problems(machine, kit) == []


def test_the_gold_check_fails_on_another_gold(machine, kit):
    """Rule R5: a grid text, a result, a value of an ADaM column, a gold decision."""
    grids = copy.deepcopy(kit.grids)
    cell = next(iter(grids["visible"].values()))["rows"][1]["cells"][0]
    cell["text"] = "999"
    found = kits.gold_problems(machine, dataclasses.replace(kit, grids=grids))
    assert len(found) == 1 and "visible" in found[0] and "'999'" in found[0]

    grids = copy.deepcopy(kit.grids)
    cell = next(iter(grids["twin"].values()))["rows"][1]["cells"][0]
    cell["ard"] = cell["ard"][:1]  # the same texts, another trace
    found = kits.gold_problems(machine, dataclasses.replace(kit, grids=grids))
    assert len(found) == 1 and "the same texts" in found[0]

    ard = copy.deepcopy(kit.ard)
    key = next(iter(ard["twin"]))
    ard["twin"][key]["raw_value"] += 1
    found = kits.gold_problems(machine, dataclasses.replace(kit, ard=ard))
    assert found == [f"twin: result {key}: differs in the scorer's build"]

    adam = {which: dict(tables) for which, tables in kit.adam.items()}
    adam["visible"]["ADSL"] = adam["visible"]["ADSL"].drop_columns(["SAFFL"])
    found = kits.gold_problems(machine, dataclasses.replace(kit, adam=adam))
    assert any("visible: adam:ADSL.SAFFL" in problem for problem in found)

    other = next(value for value in kits.options(kit, machine.catalog, (
        "tfl.population", "tfl-ae-summary"))[1:])
    records = [{**r, "value": other} if r["id"] == "tfl.population" else r for r in kit.records]
    found = kits.gold_problems(machine, dataclasses.replace(kit, records=records))
    assert found and all("visible" in problem or "twin" in problem for problem in found)


def test_the_parser_control_scores_100_percent_on_the_kit(scored, kit):
    found, lines = scored
    assert found.gold == [] and found.control_holds
    scoped = sum(1 for r in kit.records if r["unit"] in kit.units)
    # A decision the oracle answers (the ask demo of kit 7) is scored as asked, not on
    # quote and span (section 4.5: study_input).
    asked = sum(1 for r in kit.records if r["unit"] in kit.units and r["status"] == "asked")
    assert asked == 2
    for stage, decisions_scored in (("C", scoped), ("T", 7)):
        result = found.control[stage]
        assert result.perfect and result.silent == [] and result.behind == {}
        cited = decisions_scored - (asked if stage == "C" else 0)
        for name, wanted in (("value", decisions_scored), ("status", decisions_scored),
                             ("quote", cited), ("span", cited)):
            assert result.reading.total(name) == (wanted, wanted)
        if stage == "C":
            assert result.reading.asks.exact and result.reading.asks.gold == asked
    assert any(line.startswith("  arm C, stage T:") and line.endswith(": 100%") for line in lines)


def test_each_arm_prints_adam_by_layer_after_its_build_scores(scored):
    """ADR-046, Consequences: `specfirst score kit` prints the shares per layer after the
    four build scores; arm C has every layer and every result right."""
    found, lines = scored
    for arm, results in (("C", found.control), ("S", found.standard)):
        for stage in ("C", "T"):
            head = next(n for n, line in enumerate(lines)
                        if line.startswith(f"  arm {arm}, stage {stage}:"))
            assert lines[head + 1] == "    by layer (ADR-046): " + layers.text(
                results[stage].layers)
            for shares in results[stage].layers.values():
                assert shares["adam"]["core"] is None
                if arm == "C":
                    assert all(shares["adam"][layer]["right"] == shares["adam"][layer]["of"]
                               for layer in layers.LAYERS)
                    assert shares["ard"]["right"] == shares["ard"]["of"] > 0
    # One kit's ADaM in the same layers at both stages (F1 of read-1e's review).
    for name, shares in found.control["C"].layers.items():
        assert {layer: shares["adam"][layer]["of"] for layer in layers.LAYERS} == {
            layer: found.control["T"].layers[name]["adam"][layer]["of"]
            for layer in layers.LAYERS}, name


def test_the_gold_of_both_stages_has_one_layer_per_column_and_one_path(machine, kit, folder):
    """F1 of read-1e's review: at stage T the gold is built again on the stage-C gold's
    ADaM, a build that runs no ADaM and so holds no `derives_from` edges and no working
    columns of its own; `scorer.staged` gives it those of the stage-C gold. On the kit,
    every column is in the same layer and the same decisions are on the path at both
    stages (ADR-046, decisions 1 and 5)."""
    from specfirst.gen import gold as kitgold

    spec = json.loads((folder / kitgold.SPEC / "compile.json").read_text(encoding="ascii"))
    binds = {(item["id"], item["unit"]): item.get("binds") or [] for item in spec["decisions"]}
    layout = {(item["id"], item["unit"]): item.get("layout") or []
              for item in spec["decisions"]}
    adam_binds = scorer.gold_binds(machine, kits.case(kit, machine.catalog))
    for name in ("visible", "twin"):
        gold = {stage: scorer.staged(machine, kits.case(kit, machine.catalog, stage), name)[1]
                for stage in ("C", "T")}
        assert gold["T"].data != gold["C"].data and gold["C"].edges
        assert gold["T"].edges == gold["C"].edges and gold["T"].through == gold["C"].through
        marked = layers.mark(gold["C"], adam_binds)
        assert layers.mark(gold["T"], adam_binds) == marked, name
        assert {"printed", "used"} <= set(marked.values()), name
        assert layers.on_path(gold["T"], binds, layout) == layers.on_path(
            gold["C"], binds, layout), name


def test_the_standard_alone_builds_the_chain_of_a_kit_but_what_waits(scored):
    """ae.related.values has no house default: every kit states it, and arm S has no
    value for it. The build leaves out what it binds and builds the rest; what waits
    for it is counted apart (ADR-014; before, the chain was not built)."""
    chain = scored[0].standard["C"]
    related = ("ae.related.values", "mod-ae-emergence")
    assert "ae.related.values" in [item.key[0] for item in chain.reading.wrong()]
    assert list(chain.pending) == [related]
    for score in chain.builds.values():
        assert score.valid and score.produced + score.waiting == 1
        assert set(score.pending_by_decision()) <= {related}
    table = scored[0].standard["T"]
    assert all(score.valid and score.produced == 1 for score in table.builds.values())


def test_no_planted_defect_fails_on_the_kit_and_the_matrix_agrees(scored):
    found, _ = scored
    states = {outcome.defect.id: outcome.state for outcome in found.outcomes}
    assert len(states) == 12 and found.failed == [] and found.matrix == []
    assert set(states.values()) <= {"passed", "silent", "not planted"}
    # What is planted in the results, in the ARS file or in a citation shows on every kit.
    for name in ("S1-arms", "S4-denominator", "S7-rounded", "S11-quote", "S12-span"):
        assert states[name] == "passed", name
    # The order of the columns: the decision and the step of the build show together.
    assert (states["S9-sort"] == "passed") == (states["S9-sort-build"] == "passed")
    # The scenario of the kit states a window of days.
    assert states["S3-window"] != "not planted"
    for outcome in found.outcomes:
        if outcome.state == "silent":
            assert all(score.perfect for score in outcome.result.builds.values())
            assert outcome.planted.decision in outcome.result.silent
    assert found.passed


def test_the_checks_of_a_kit_fail_on_their_planted_defects(machine, kit, scored):
    lines: list[str] = []
    assert kits.planted(machine, kit, scored[0], lines.append)
    assert len(lines) == 3 and all(line.endswith("fails: yes") for line in lines)
    assert _without(kit, "no-such-anchor") == kit.documents.texts["sap-standard"]


def _without(kit, anchor, doc="sap-standard"):
    return kits._without_statement(kit.documents.texts[doc], anchor)


def test_a_statement_is_taken_out_of_a_document(kit):
    stated = next(r for r in kit.records if r["status"] == "stated")
    doc, anchor = stated["citations"][0]["doc"], stated["citations"][0]["anchor"]
    text = _without(kit, anchor, doc)
    assert f"[{anchor}] " in kit.documents.texts[doc] and f"[{anchor}] " not in text
    assert stated["statement"] not in " ".join(text.split())


def test_the_sweep_of_the_matrix_has_no_problem(scored, kit):
    """Every pair of the matrix, as the one wrong decision of a candidate; then pairs
    of two wrong decisions."""
    swept = scored[0].sweep
    pairs = [pair for item in kit.matrix["decisions"] for pair in item["pairs"] if pair["gold"]]
    assert swept.problems == []
    assert swept.values == len(pairs) > 15
    assert swept.decisions == len(kit.matrix["decisions"])
    assert swept.shown == sum(1 for pair in pairs if pair["separated"])
    assert swept.silent + swept.visible_only == sum(1 for pair in pairs if not pair["separated"])
    assert swept.cells > 0 and 0 < swept.counted <= swept.values
    assert all(where == {kits.OWNING_LAYER[name]} for name, where in swept.layers.items())
    assert 0 < swept.pairs <= kits.PAIR_MODULES * kits.PAIR_TABLES
    assert swept.pair_cells == swept.one_cause + swept.both_causes + swept.together > 0


def test_the_layer_of_a_decision_is_what_the_compile_says_it_sets(kit):
    """`OWNING_LAYER` against gold/spec/compile.json of the kit: a decision that
    binds an ADaM column acts at L4, one that binds an element of the ARS file and
    no column at L5, and a decision of the display binds neither."""
    with open(kit.folder / "gold" / "spec" / "compile.json", encoding="ascii") as handle:
        compiled = json.load(handle)
    seen = set()
    for item in compiled["decisions"]:
        if item["id"] not in kits.OWNING_LAYER:
            continue  # a decision of mod-demographics: not of the slice
        kinds = {bind.split(":")[0] for bind in item["binds"]}
        layer = kits.OWNING_LAYER[item["id"]]
        if "adam" in kinds:
            assert layer == "L4", item["id"]
        elif "ars" in kinds:
            assert layer == "L5", item["id"]
        if layer == "L7":
            assert not kinds and item["layout"], item["id"]
        seen.add(item["id"])
    assert {record["id"] for record in kit.records if record["unit"] in kit.units} <= seen
    assert set(kits.OWNING_LAYER.values()) == {"L4", "L5", "L7"}


def test_the_sweep_fails_on_a_matrix_that_says_the_opposite(machine, kit):
    """Rule R5 for the sweep: one pair of the matrix is turned around; another has
    another number of changed cells."""
    matrix = copy.deepcopy(kit.matrix)
    item = next(item for item in matrix["decisions"] if item["id"] == "tfl.population")
    pair = next(pair for pair in item["pairs"] if pair["gold"])
    pair["separated"] = not pair["separated"]
    swept = kits.sweep(machine, dataclasses.replace(kit, matrix=matrix))
    assert len(swept.problems) == 1
    assert swept.problems[0].startswith(f"tfl.population = {pair['second']}: the matrix says")

    # A decision that changes cells and no axis: the end of treatment emergence, which
    # the scenario of this kit states and its twin separates.
    matrix = copy.deepcopy(kit.matrix)
    item = next(item for item in matrix["decisions"] if item["id"] == "ae.teae.end")
    pair = next(pair for pair in item["pairs"] if pair["gold"] and pair["separated"])
    pair["cells"] += 1
    swept = kits.sweep(machine, dataclasses.replace(kit, matrix=matrix))
    assert swept.problems == [
        f"ae.teae.end = {pair['second']}: the matrix counts {pair['cells']} changed "
        f"cells on the twin, the scorer {pair['cells'] - 1}"]


def test_the_sweep_fails_when_a_cell_is_owned_by_no_decision(machine, kit, monkeypatch):
    """Rule R5 for the ownership: a machine that proves no `decides` edge."""
    monkeypatch.setattr(machine, "changes", lambda records, key, value: set())
    swept = kits.sweep(machine, kit)
    # The decision is still found, by running; that no element names it is the problem.
    assert swept.problems and any("the decision owns it by running alone" in problem
                                  for problem in swept.problems)


def test_the_sweep_fails_on_a_scorer_that_is_wrong(machine, kit, monkeypatch):
    """Rule R5, the mutants of the review of read-1a (finding R3): every second
    wrong cell without an owner; two layers that exchange their names; an owner that
    is the first differing decision whatever it decides, called confirmed."""
    real = attribute.attribute

    def half(*args, **kwargs):
        owners, axes = real(*args, **kwargs)
        return owners[::2], axes

    monkeypatch.setattr(attribute, "attribute", half)
    swept = kits.sweep(machine, kit)
    assert any("wrong cells and axes have" in problem for problem in swept.problems)

    def exchanged(*args, **kwargs):
        owners, axes = real(*args, **kwargs)
        for owner in [*owners, *axes]:
            owner.layer = {"L5": "L7", "L7": "L5"}.get(owner.layer, owner.layer)
        return owners, axes

    monkeypatch.setattr(attribute, "attribute", exchanged)
    swept = kits.sweep(machine, kit)
    assert any("owned at layer L7; the decision acts at L5" in problem
               for problem in swept.problems)

    monkeypatch.setattr(attribute, "attribute", real)
    monkeypatch.setattr(attribute, "_settle", lambda claims, differing, holds: (
        claims[0], (differing[0],), True, ""))
    swept = kits.sweep(machine, kit)
    assert any(" with " in problem and "alone, it is wrong under" in problem
               for problem in swept.problems)


def test_a_score_line_of_a_unit_says_whether_its_kit_is_seen(machine, kit, tmp_path):
    """Issue #37, item 5: kit 7 is a dev kit; with the seen list holding it for one unit,
    that unit's line says 1 of 1 seen and the others 0 of 1 (ADR-041)."""
    assert kit.manifest["split"] == "dev"
    (tmp_path / "kits").mkdir()
    (tmp_path / "kits/seen.yaml").write_text(
        "format: 1\nseen:\n"
        f"- kit: {kit.manifest['seed_sha256']}\n  split: dev\n  unit: tfl-ae-summary\n"
        "  by: person\n  read: transcript\n  date: '2026-12-08'\n", encoding="ascii")
    blind = kits.case(kit, machine.catalog)
    case = kits.case(kit, machine.catalog, seen_root=tmp_path)
    assert (blind.split, blind.seen) == ("dev", ())
    assert (case.split, case.seen) == ("dev", ("tfl-ae-summary",))
    lines = report.lines(scorer.control(machine, case))
    units = lines[lines.index(next(line for line in lines if "by unit:" in line)) + 1:]
    rows = {line.split()[0]: line.split()[-3:] for line in units[:len(kit.units)]}
    assert rows["tfl-ae-summary"] == ["1", "of", "1"]
    assert all(rows[unit] == ["0", "of", "1"] for unit in kit.units if unit != "tfl-ae-summary")
    assert report.seen_cell("mod-treatment", "train", ()) == "train"
    assert report.seen_cell("mod-treatment", None, ()) == "-"


def test_a_wrong_value_of_an_unseparated_decision_is_compared_by_value(machine, kit):
    """ADR-007, the owner's answer on decision 6: where the matrix of a kit says
    `unseparated`, the scorer compares decision values and reports the decision apart."""
    item = next(item for item in kit.matrix["decisions"] if item["identifiable"] == "unseparated")
    key = (item["id"], item["unit"])
    case = kits.case(kit, machine.catalog)
    records, documents = scorer.control_records(machine, case)
    other = case.variants(key)[0]
    candidate = [{**r, "value": other} if (r["id"], r["unit"]) == key else r for r in records]
    result = scorer.run(machine, case, candidate, documents=documents)
    assert [score.key for score in result.reading.wrong()] == [key]
    assert result.builds["twin"].perfect and not result.perfect
    text = "\n".join(report.lines(result))
    assert "unseparated in gold, compared by value only" in text
    assert f"{key[0]} (wrong)" in text


def test_a_set_passes_only_when_every_kit_and_every_defect_does(root, folder, scored, kit,
                                                                monkeypatch):
    found, _ = scored
    monkeypatch.setattr(kits, "score_kit", lambda machine, kit, out, name="": found)
    lines: list[str] = []
    everywhere = all(outcome.state == "passed" for outcome in found.outcomes)
    assert kits.score_set(root, folder.parent, lines.append) is everywhere
    assert "gold built again is the gold of the kit: 1 of 1 kits" in lines
    assert "parser control 100% in both stages: 1 of 1 kits" in lines
    assert "planted defects that failed: 0" in lines
    assert lines[-1] == f"kits: {'PASS' if everywhere else 'FAIL'}"

    # A planted defect that is not attributed fails the set, whatever else holds.
    broken = copy.copy(found)
    first = found.outcomes[0]
    broken.outcomes = [dataclasses.replace(first, attributed=False), *found.outcomes[1:]]
    monkeypatch.setattr(kits, "score_kit", lambda machine, kit, out, name="": broken)
    lines = []
    assert kits.score_set(root, folder.parent, lines.append) is False
    assert f"planted defects that failed: 1: {first.defect.id} on {kit.id}" in lines
    assert lines[-1] == "kits: FAIL"

    lines = []
    assert kits.score_set(root, folder, lines.append) is False  # a kit folder holds no kit
    assert lines == [f"{folder}: no kit"]


def test_the_command_scores_a_kit(root, folder, capsys):
    assert command.main(root, ["kit", str(folder), "--arm", "C", "--stage", "T"]) == 0
    text = capsys.readouterr().out
    assert "arm C, stage T" in text and "every score is 100%" in text
    assert command.main(root, ["kit", str(folder / "gold")]) == 1
    assert "cannot score" in capsys.readouterr().out


def test_a_silent_plant_is_neither_passed_nor_failed():
    by_id = {defect.id: defect for defect in defects.DEFECTS}
    planted = defects.Planted("a decision", [], decision=("x", "u"), value={"rule": "y"})
    outcome = defects.Outcome(by_id["S9-sort"], planted, silent=True)
    assert outcome.state == "silent" and not outcome.passed
    assert defects.Outcome(by_id["S9-sort"]).state == "not planted"
    assert defects.Outcome(by_id["S6-quantile"]).state == "does not apply"
    assert defects.Outcome(by_id["S9-sort"], planted).state == "failed"


def test_arm_s_at_stage_c_scores_with_pop_adsl_subjects_silent(adsl):
    """catalog-4d2 (base, 2026-12-20). Arm S takes the house default all_dm, so its ADSL
    holds other subjects and every column of ADSL differs; catalog@4's row template
    `subjects` makes those columns lie upstream of each other, and the attribution raised
    IndexError. Now arm S scores, every wrong cell has a confirmed owner, and
    pop.adsl.subjects, which put back to gold changes no cell, owns none and is silent."""
    kit, machine, case, _ = adsl
    result = scorer.standard_alone(machine, case)
    assert ADSL_KEY in [score.key for score in result.reading.wrong()]
    assert ADSL_KEY in result.silent
    for name, built in result.builds.items():
        owners = result.owners[name]
        assert owners and len(owners) == len(built.wrong()), name
        assert all(owner.confirmed is True for owner in [*owners, *result.axes[name]]), name
        assert not any(ADSL_KEY in owner.decisions
                       for owner in [*owners, *result.axes[name]]), name


def test_gold_with_the_house_rule_of_adsl_differs_in_adsl_alone(adsl):
    """catalog-4d2, the evidence of the pin of pop.adsl.subjects (probes.READ_NEVER_SEPARATED;
    ADR-030, amendment of catalog-4d, part 4d2): gold with that decision alone at the house
    default gives every cell and every result, the decision is silent, and the ADaM layer
    (ADR-046) counts as wrong exactly the values of ADSL, which holds other records, and
    nothing else."""
    kit, machine, case, default = adsl
    records, documents = scorer.control_records(machine, case)
    candidate = [{**r, "value": default} if (r["id"], r["unit"]) == ADSL_KEY else r
                 for r in records]
    result = scorer.run(machine, case, candidate, documents=documents, layers=True)
    assert [score.key for score in result.reading.wrong()] == [ADSL_KEY]
    assert result.silent == [ADSL_KEY]
    binds = scorer.gold_binds(machine, case)
    for name, built in result.builds.items():
        assert built.perfect, name
        gold = scorer.staged(machine, case, name)[1]
        marked = layers.mark(gold, binds)
        of_adsl = {layer: gold.adam["ADSL"].num_rows * sum(
            1 for column, where in marked.items()
            if where == layer and column.startswith("adam:ADSL.")) for layer in layers.LAYERS}
        shares = result.layers[name]
        assert {layer: shares["adam"][layer]["of"] - shares["adam"][layer]["right"]
                for layer in layers.LAYERS} == of_adsl, name
        assert of_adsl["printed"] and of_adsl["used"] and shares["adam"]["waiting"] == 0, name
        assert shares["ard"]["right"] == shares["ard"]["of"] and shares["ard"]["extra"] == 0
