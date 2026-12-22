"""The round record (issue #47; docs/decisions/ADR-039.md): a counts-only record of what one
round of runs scored for one unit, written once, held by a content check first.

One kit is written for the module, without the R engine, and the arms S and C and the stub
reader (sets docs and person) run on it. Every kind the content check refuses is planted
first (rule R5): in the record, and where the writer takes a label from its input.
"""

from __future__ import annotations

import ast
import copy
import inspect
import json
import shutil
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

from specfirst import outputid
from specfirst.gen import kits as genkits
from specfirst.harness import adapter, canary, gate, record, runs
from specfirst.harness import task as tasks
from specfirst.harness import units as unit_hashes
from specfirst.machine.canonical import sha256_file
from specfirst.score import roundcheck, rounds

SEED = "unit-rounds"
NUMBER = 4  # a train kit of the set (genkits.SPLIT_PLAN): a round may score it alone
UNIT = "tfl-ae-summary"
MODULE = "mod-ae-emergence"


@pytest.fixture(scope="module")
def kits_dir(root, tmp_path_factory) -> Path:
    folder = tmp_path_factory.mktemp("rounds-kits")
    genkits.generate(root, genkits.kit_seed(SEED, NUMBER), folder / f"kit-{NUMBER:03d}",
                     genkits.split_of(NUMBER), with_r=False, number=NUMBER)
    return folder


@pytest.fixture(scope="module")
def kit_dir(kits_dir) -> Path:
    return kits_dir / f"kit-{NUMBER:03d}"


@pytest.fixture(scope="module")
def runs_dir(root, kit_dir, tmp_path_factory) -> Path:
    scratch = tmp_path_factory.mktemp("rounds-scratch")
    folder = scratch / "runs"
    seed = genkits.kit_seed(SEED, NUMBER)
    for arm in ("S", "C"):
        made = runs.run(root, kit_dir, arm, scratch / "tasks", folder, seed=seed)
        assert made.passed, runs.lines(made)
    keys = tasks.build(root, kit_dir, scratch / "tasks").keys
    plan = gate.stub_plan(kit_dir, keys, scratch / "stub")
    for inputs in ("docs", "person"):
        made = runs.run(root, kit_dir, "R", scratch / "tasks", folder,
                        reader=adapter.stub_reader(), seed=seed,
                        budget=record.kept_budget("R"), inputs=inputs,
                        env={"SPECFIRST_STUB_PLAN": str(plan)}, name=f"R-stub-{inputs}")
        assert made.passed, runs.lines(made)
    return folder


@pytest.fixture(scope="module")
def made(root, runs_dir, kits_dir) -> rounds.Made:
    return rounds.make(root, UNIT, 1, [runs_dir], kits_dir)


def _line(record: dict, arm: str, selection: str = "docs") -> dict:
    return next(line for line in record["lines"]
                if line["arm"] == arm and line["selection"] == selection)


def test_the_record_of_the_four_runs(root, made):
    record = made.record
    assert roundcheck.problems(root, record, roundcheck.secrets_of(root, made.kit_folders)) == []
    assert record["schema"] == "specfirst/round@0" and record["unit"] == UNIT
    assert record["kind"] == "table_family" and record["round"] == 1
    assert record["conditions"]["split"] == "train" and record["conditions"]["freeze"] is None
    assert record["kits"] == {"count": 1, "by_split": {"train": 1},
                              "by_archetype": {"PG-FIX": 1}}
    assert sorted((line["selection"], line["arm"], line["adapter"])
                  for line in record["lines"]) == [
        ("docs", "C", "none"), ("docs", "R", "stub"), ("docs", "S", "none"),
        ("person/outputs,start", "R", "stub")]
    control, reader, alone = (_line(record, arm) for arm in ("C", "R", "S"))
    for line in (control, reader):  # arm C and a reader that reads gold right
        values = [row["value"] for row in line["reading"]["by_class"].values()]
        assert sum(item["right"] for item in values) == sum(item["of"] for item in values) > 0
        cells = line["build"]["twin"]["cells"]
        assert cells["right"] == cells["of"] > 0
        assert line["reading"]["to_change"] == 0
    assert alone["reading"]["to_change"] > 0  # the house standard alone
    assert control["gap"] is None and reader["gap"] == {"values_pts": 0, "cells_twin_pts": 0}
    assert record["ceiling"]["C"]["kits"] == 1
    assert record["left_out"] == {"kit_missing": 0, "kit_differs": 0, "set_unknown": 0,
                                  "not_current": 0, "failed": {}, "kits_without_run": 0}
    assert all(line["spread"] is None for line in record["lines"])  # one kit, under five
    # No scored run of arm R is fresh: the stub writes no model text. From read-3a every
    # record says where its answers came from, and no model read arms S and C or the
    # stub's plan: `none` (ADR-038, decision 4; a record made before it is unknown).
    assert record["replay_only"] is True
    assert record["cost"]["runs"] == 4 and record["cost"]["provenance"]["none"] == 4
    assert record["cost"]["calls"] == {"live": 0, "stored": 0, "retries": 0}
    # The checkout's seen list marks no kit of the gate seed (issue #37).
    assert all(line["seen"] == {"seen": 0, "of": line["kits"]} for line in record["lines"])
    assert rounds.content_problems(record) == []


def test_a_kit_on_the_seen_list_counts_as_seen_for_its_unit_only(root, runs_dir, kits_dir,
                                                                 kit_dir, monkeypatch):
    """Issue #37 on the round record: `seen` counts, per line, the kits the seen list marks
    for the record's unit (by seed_sha256); a kit seen for another unit is not seen here."""
    kit_sha = str(genkits.read_manifest(kit_dir)["seed_sha256"])
    row = {"kit": kit_sha, "split": "dev", "unit": UNIT, "by": "person", "read": "records",
           "date": "2026-12-09"}
    monkeypatch.setattr(rounds.seenlist, "load", lambda _root: [row])
    record = rounds.make(root, UNIT, 1, [runs_dir], kits_dir).record
    scored = [line for line in record["lines"] if line["kits"]]
    assert scored and all(line["seen"] == {"seen": 1, "of": 1} for line in scored)
    other = rounds.make(root, MODULE, 1, [runs_dir], kits_dir).record
    assert all(line["seen"] == {"seen": 0, "of": line["kits"]} for line in other["lines"])
    assert kit_sha not in json.dumps(record) and rounds.content_problems(record) == []


def test_the_set_person_counts_what_it_gives_apart(made):
    """ADR-031, point D, Q3: outputs.yaml gives tfl.output.include; it is counted apart and
    not in the reading of its line."""
    docs, person = _line(made.record, "R"), _line(made.record, "R", "person/outputs,start")
    assert docs["given"] is None
    assert person["given"] == {"decisions": 1, "value": {"right": 1, "of": 1}}
    assert person["reading"]["decisions"] == docs["reading"]["decisions"] - 1


def test_a_record_is_written_once_and_made_again_byte_for_byte(root, made, runs_dir,
                                                               kits_dir, tmp_path):
    written = rounds.write(root, made, tmp_path)
    assert written == tmp_path / UNIT / "round-001.json"
    with pytest.raises(rounds.RoundError, match="written once"):
        rounds.write(root, made, tmp_path)
    again = rounds.make(root, UNIT, 1, [runs_dir], kits_dir)
    assert rounds.text_of(again.record) == written.read_text(encoding="ascii")
    assert roundcheck.name_problems(f"docs/rounds/{UNIT}/round-001.json", made.record) == []
    assert roundcheck.name_problems(f"docs/rounds/{UNIT}/round-002.json", made.record)
    assert roundcheck.name_problems(f"docs/rounds/{MODULE}/round-001.json", made.record)


def test_a_module_has_the_outputs_it_reaches_and_the_cells_its_decisions_own(root, runs_dir,
                                                                             kits_dir):
    record = rounds.make(root, MODULE, 1, [runs_dir], kits_dir).record
    assert record["kind"] == "module"
    alone = _line(record, "S")
    twin = alone["module"]["twin"]
    assert twin["outputs"] == 1 and twin["cells"] == alone["build"]["twin"]["cells"]["of"]
    assert 0 <= twin["owned"] <= twin["cells"] - alone["build"]["twin"]["cells"]["right"]
    assert _line(record, "C")["module"]["twin"]["owned"] == 0


# ---- one end-to-end row per line (ADR-046, decisions 1 to 6; ADR-033's parts and plan) ------


def test_a_line_reads_as_one_path_on_both_datasets(root, made):
    """Arm C and a reader that reads gold right: every layer of ADaM, the results, the
    outputs by verdict and the plan are all right on both datasets; arm S is counted on
    the same keys; the units on the path are named with their hashes now."""
    record = made.record
    control, reader, alone = (_line(record, arm) for arm in ("C", "R", "S"))
    for line in (control, reader):
        for name in rounds.DATASETS:
            build = line["build"][name]
            adam, ard = build["adam"], build["ard"]
            for layer in ("printed", "used", "conformance"):
                assert adam[layer]["right"] == adam[layer]["of"], (name, layer)
            assert adam["printed"]["of"] > 0 and adam["waiting"] == 0 and adam["core"] is None
            assert ard["right"] == ard["of"] > 0 and ard["extra"] == 0
            assert build["verdicts"] == {"identical": build["outputs"]["gold"], "accepted": 0,
                                         "differs": 0}
            cells = build["parts"]["cells"]
            assert cells["identical"] == cells["gold"] > 0 and cells["differs"] == 0
            assert build["planning"] == {"gold": 1, "planned": 1, "matched": 1,
                                         "missing_by_axis": {}, "extra_by_axis": {}}
    for name in rounds.DATASETS:
        build = alone["build"][name]
        assert all(0 <= build["adam"][layer]["right"] <= build["adam"][layer]["of"]
                   for layer in ("printed", "used", "conformance"))
        assert sum(build["verdicts"].values()) == build["outputs"]["gold"]
    path = record["conditions"]["path"]
    assert UNIT in path and any(name.startswith("mod-") for name in path)
    assert path == {name: unit_hashes.unit_hash(root, name) for name in path}
    shown = rounds.rows(record)
    assert shown[0].startswith(f"round 001 of {UNIT} (table_family), train")
    assert sum("ADaM printed" in line for line in shown) == 2 * len(record["lines"])
    assert shown[-1].startswith("  units on the path: ") and UNIT in shown[-1]


def test_a_run_holding_another_hash_of_a_unit_on_the_path_is_not_current(root, runs_dir,
                                                                         kits_dir, tmp_path):
    """ADR-046, decision 5: a run is left out when its record holds a hash of a unit on the
    path that is not the checkout's; a run that holds no hash of that unit (the unit was not
    in its task's scope) and one with another hash of a unit off the path are scored."""
    path = rounds.make(root, UNIT, 1, [runs_dir], kits_dir).record["conditions"]["path"]
    module = next(name for name in sorted(path) if name != UNIT)
    held = json.loads((runs_dir / "R-stub-docs" / runs.RUN_JSON).read_text(encoding="utf-8"))
    off_path = sorted(set(held["units"]) - set(path))

    def other_hash(made: dict) -> None:
        made["units"][module] = "0" * 64

    def no_hash(made: dict) -> None:
        made["units"].pop(module, None)

    def other_off_path(made: dict) -> None:
        made["units"][off_path[0] if off_path else module] = "0" * 64

    for change, left in ((other_hash, 1), (no_hash, 0)) + (
            ((other_off_path, 0),) if off_path else ()):
        folder = tmp_path / change.__name__
        _copy_run(runs_dir, "R-stub-docs", folder, change)
        record = rounds.make(root, UNIT, 1, [folder], kits_dir).record
        assert record["left_out"]["not_current"] == left, change.__name__
        assert sum(line["runs"] for line in record["lines"]) == 1 - left, change.__name__


def test_the_content_check_holds_the_units_on_the_path(root, made):
    record = made.record
    planted = copy.deepcopy(record)
    name = next(iter(planted["conditions"]["path"]))
    planted["conditions"]["path"][name] = "a" * 64
    found = roundcheck.problems(root, planted, roundcheck.secrets_of(root, made.kit_folders))
    assert f"conditions/path/{name}: not that of the checkout now" in found
    assert rounds.content_problems(planted) == []  # a committed record: its hash by its form
    planted = copy.deepcopy(record)
    planted["conditions"]["path"]["no-such-unit"] = "a" * 64
    found = rounds.content_problems(planted)
    assert "conditions/path: a key is no unit of a catalog" in found
    assert not any("no-such-unit" in problem for problem in found)
    planted["conditions"]["path"] = {name: "A" * 64}
    assert any(problem.startswith("schema: conditions/path/")
               for problem in rounds.content_problems(planted))


def test_the_plan_of_a_table_family_counts_its_own_family():
    gold = (outputid.variant("tfl-ae-summary"), outputid.variant("tfl-demographics"))
    planned = (outputid.variant("tfl-ae-summary", {"population": "itt"}),
               outputid.variant("tfl-demographics"))
    planning = outputid.plan(gold, planned)
    assert rounds.planning_counts(planning, "tfl-ae-summary") == {
        "gold": 1, "planned": 1, "matched": 0, "missing_by_axis": {"population": 1},
        "extra_by_axis": {"population": 1}}
    assert rounds.planning_counts(planning, None)["matched"] == 1  # a module: every output
    assert rounds.planning_counts(None, "tfl-ae-summary") is None


def test_a_count_that_is_none_adds_nothing_and_takes_the_first_count():
    line: dict = {}
    rounds._add(line, {"planning": None, "verdicts": {"identical": 1}})
    rounds._add(line, {"planning": {"gold": 1, "missing_by_axis": {}}, "verdicts": None})
    rounds._add(line, {"planning": {"gold": 2, "missing_by_axis": {"cut": 1}},
                       "verdicts": {"identical": 2}})
    assert line == {"planning": {"gold": 3, "missing_by_axis": {"cut": 1}},
                    "verdicts": {"identical": 3}}


def test_round_show_prints_the_rows_and_never_a_refused_record(root, made, kit_dir, tmp_path):
    written = rounds.write(root, made, tmp_path)
    said: list[str] = []
    assert rounds.main(root, ["show", str(written)], said.append) == 0
    assert said == rounds.rows(made.record)
    planted = copy.deepcopy(made.record)
    planted["unit_note"] = _decision_id(kit_dir)
    refused = tmp_path / "refused.json"
    refused.write_text(json.dumps(planted), encoding="ascii")
    said = []
    assert rounds.main(root, ["show", str(refused)], said.append) == 1
    assert len(said) == 1 and "the content check refuses it" in said[0]
    assert _decision_id(kit_dir) not in said[0]


# ---- the content check: every refused kind, planted (rule R5) ------------------------------


def _secrets(root, made):
    return roundcheck.secrets_of(root, made.kit_folders)


def _canary(root, kit_dir) -> str:
    """A canary drawn from a gold file of the kit."""
    canaries = runs.kit_canaries(root, kit_dir, [], "R", sha256_file(kit_dir / "kit.yaml"),
                                 None)
    return next(text for text, item in sorted(canaries.items.items())
                if item.source.startswith("kit:gold/") and len(text) >= 40)


def _decision_id(kit_dir) -> str:
    return str(genkits.read_decisions(kit_dir)[0]["id"])


def _gold_value(kit_dir) -> str:
    return next(text for item in genkits.read_decisions(kit_dir)
                for text in roundcheck._texts(item.get("value"))
                if len(text) > 3 and text not in ("included",))


def test_every_kind_the_check_refuses_is_planted_in_the_record(root, made, kit_dir):
    secrets = _secrets(root, made)
    manifest = genkits.read_manifest(kit_dir)
    honest = made.record
    assert roundcheck.problems(root, honest, secrets) == []
    cases = {
        "a kit ID": lambda r: r["kits"]["by_archetype"].update({manifest["id"]: 1}),
        "the SHA-256 of a kit.yaml": lambda r: r["conditions"].update(
            {"unit": sha256_file(kit_dir / "kit.yaml")}),
        "a seed": lambda r: r["kits"]["by_split"].update({SEED: 1}),
        "a decision ID": lambda r: r["lines"][0]["reading"]["by_class"].update(
            {_decision_id(kit_dir): r["lines"][0]["reading"]["by_class"]["house_default"]}),
        "a string of a gold decision value": lambda r: r["lines"][0].update(
            {"model": _gold_value(kit_dir)}),
        "a string of a run's canary list": lambda r: r["lines"][0].update(
            {"model": _canary(root, kit_dir)}),
        "a SHA-256 that is no hash of this checkout": lambda r: r["conditions"].update(
            {"machine": "0" * 64}),
    }
    for reason, plant in cases.items():
        planted = copy.deepcopy(honest)
        plant(planted)
        found = roundcheck.problems(root, planted, secrets)
        assert any(reason in problem for problem in found), (reason, found)
    # The counts of one kit outside train (ADR-016, decision 4): every line and the
    # ceiling.
    for split in ("dev", "test", "sealed"):
        planted = copy.deepcopy(honest)
        planted["conditions"].update({"split": split, "freeze": "freeze-1"
                                      if split == "sealed" else None})
        planted["kits"]["by_split"] = {split: 1}
        found = roundcheck.problems(root, planted, secrets)
        assert len([p for p in found if "fewer than 5 kits" in p]) == len(
            honest["lines"]) + 1, (split, found)
    # One split per round; a freeze tag only for a sealed round, and no secret in it.
    planted = copy.deepcopy(honest)
    planted["kits"]["by_split"] = {"train": 1, "dev": 0}
    assert any("another split" in p for p in roundcheck.problems(root, planted, secrets))
    planted = copy.deepcopy(honest)
    planted["conditions"]["freeze"] = "freeze-1"
    assert any("freeze tag" in p for p in roundcheck.problems(root, planted, secrets))
    planted["conditions"]["split"], planted["kits"]["by_split"] = "sealed", {"sealed": 1}
    found = roundcheck.problems(root, planted, secrets)
    assert not any("freeze" in p for p in found) and any("fewer than 5" in p for p in found)
    planted["conditions"]["freeze"] = manifest["id"].lower()
    assert any("conditions/freeze (value): refused, a kit ID" in p
               for p in roundcheck.problems(root, planted, secrets))
    planted["conditions"]["freeze"] = None
    assert any("freeze tag" in p for p in roundcheck.problems(root, planted, secrets))
    # A number that is not an integer, outside the dollars.
    planted = copy.deepcopy(honest)
    planted["lines"][0]["runs"] = 1.5
    assert any("not an integer" in p for p in roundcheck.problems(root, planted, secrets))
    # A kit ID by_kit, as a writer that kept the lines of one kit would write it.
    planted = copy.deepcopy(honest)
    planted["by_kit"] = {manifest["id"]: {"cells": 21}}
    found = roundcheck.problems(root, planted, secrets)
    assert any("a kit ID" in p for p in found) and any("additionalProperties" in p for p in found)


def test_no_problem_repeats_what_it_refuses(root, made, kit_dir):
    """The reasons are printed and may be pasted into a report: they name what a string
    is, never the string; a refused key in a path is shown as `?`."""
    texts = [genkits.read_manifest(kit_dir)["id"], _gold_value(kit_dir),
             _canary(root, kit_dir), _decision_id(kit_dir)]
    planted = copy.deepcopy(made.record)
    planted["kits"]["by_archetype"] = {text: 1 for text in texts}
    planted["lines"][0]["model"] = texts[1]
    planted["lines"][0]["failed"] = {texts[3]: 1}
    planted["by_kit"] = {texts[0]: {texts[2]: texts[3]}}
    found = "\n".join(roundcheck.problems(root, planted, _secrets(root, made)))
    for reason in ("a kit ID", "a decision ID", "a string of a gold decision value",
                   "canary list", "schema: ", "no archetype", "no failure kind"):
        assert reason in found, reason
    assert not any(text in found for text in texts)


def test_a_canary_piece_with_a_blank_at_its_edge_is_found():
    """A long line's canary pieces are cut every 80 characters and may end in a blank; a
    record string that is the piece alone has none (found by the gate's first run)."""
    piece = "the window of treatment-emergent events ends thirty days after "
    listed = canary.Canaries([canary.Canary(piece, "kit:gold/docs/sap.md:12")])
    assert listed.find(piece.strip()) == []  # the harness's matcher misses it
    found = roundcheck.CanaryList.of([listed])
    assert found.find(piece.strip()) == [piece.strip()]
    assert found.find(f"a line that holds {piece.strip()}, and more") == [piece.strip()]
    assert found.items[piece.strip()] == "kit:gold/docs/sap.md"
    assert roundcheck.why(piece.strip(), roundcheck.Secrets(canaries=found)) == (
        "a string of a run's canary list (from kit:gold/docs/sap.md)")


def _copy_run(runs_dir: Path, name: str, into: Path, change) -> Path:
    target = into / name
    shutil.copytree(runs_dir / name, target)
    made = json.loads((target / runs.RUN_JSON).read_text(encoding="utf-8"))
    change(made)
    (target / runs.RUN_JSON).write_text(json.dumps(made, indent=1, sort_keys=True) + "\n",
                                        encoding="utf-8")
    return target


def test_a_freeze_tag_of_the_form_of_a_kit_id_is_refused_without_its_kit(root):
    """A committed record is checked with no kit given (`content_problems`): a freeze tag
    of the form of a generated kit ID is refused by its form (lesson 117, site-1)."""
    path = root / "standard" / "schemas" / "examples" / "round.examples.json"
    valid = [e["instance"] for e in json.loads(path.read_text(encoding="ascii"))["valid"]]
    assert [rounds.content_problems(record) for record in valid] == [[]] * len(valid)
    sealed = next(r for r in valid if r["conditions"]["split"] == "sealed")
    for tag in ("sf4k7mzq", "read-3.sf4k7mzq", "sf4k7mzq-1"):
        planted = copy.deepcopy(sealed)
        planted["conditions"]["freeze"] = tag
        found = rounds.content_problems(planted)
        assert found == ["conditions/freeze (value): refused, a string of the form of a "
                         "kit ID"], (tag, found)
    # The generator draws no 0, 1, I or O: these are no kit ID, and pass.
    for tag in ("freeze-1", "sf4k7mzo", "xsf4k7mzq"):
        planted = copy.deepcopy(sealed)
        planted["conditions"]["freeze"] = tag
        assert rounds.content_problems(planted) == [], tag


KIT_FORM = "sf4k7mzq"  # of the form of a kit ID (site-1's plant), no kit's


def _valid_examples(root: Path) -> list[dict]:
    path = root / "standard" / "schemas" / "examples" / "round.examples.json"
    return [e["instance"] for e in json.loads(path.read_text(encoding="ascii"))["valid"]]


def test_no_problem_of_a_committed_record_repeats_what_it_refuses(root):
    """The kind and a ceiling key of a record are shown as fixed words or `?`, never as
    they stand (ADR-039, decision 7; review of read-1d, F1)."""
    planted = copy.deepcopy(_valid_examples(root)[0])  # a dev round
    planted["kind"] = KIT_FORM
    planted["ceiling"][KIT_FORM] = {**planted["ceiling"]["C"], "kits": 1}
    found = rounds.content_problems(planted)
    assert any(p.startswith("kind: ") for p in found), found
    assert any(p.startswith("ceiling/?/kits: 1") for p in found), found
    assert not any(KIT_FORM in p for p in found), found


def test_a_record_of_another_shape_gives_problems_not_an_error(root):
    """One plain line per problem, whatever the shape (review of read-1d, N1)."""
    dev = _valid_examples(root)[0]
    shapes = [lambda r: r.update({"unit": [UNIT]}),
              lambda r: r["lines"][0].update({"selection": {"docs": 1}}),
              lambda r: r.update({"lines": {"0": r["lines"][0]}}),
              lambda r: r.update({"lines": ["docs"]}),
              lambda r: r.update({"ceiling": [1]}),
              lambda r: r.update({"conditions": "dev"}),
              lambda r: r.update({"kits": {"by_split": ["dev"]}})]
    for number, change in enumerate(shapes):
        planted = copy.deepcopy(dev)
        change(planted)
        found = rounds.content_problems(planted)
        assert found and all(isinstance(p, str) for p in found), number
    assert rounds.content_problems([dev]) == ["the record is not a JSON object"]


def test_a_decision_a_shell_gives_is_given_for_its_unit_only():
    """Given decisions are pairs (decision, unit); a pair with no unit is given for every
    unit (tfl.output.include). Review of read-1d, N8."""
    def item(ident: str, unit: str):
        return SimpleNamespace(key=(ident, unit), gold_class="house_default",
                               gold_status=None, value=True, marks=lambda: {})

    result = SimpleNamespace(reading=SimpleNamespace(
        decisions=[item("d.x", UNIT), item("d.x", MODULE)],
        unmapped=SimpleNamespace(given=0, gold=0, hits=0)))
    for given, held in (({("d.x", MODULE)}, 0), ({("d.x", UNIT)}, 1), ({("d.x", None)}, 1),
                        (set(), 0)):
        reading, counts = rounds.reading_counts(result, UNIT, set(), given)
        assert (reading["decisions"], counts["decisions"]) == (1 - held, held), given


def test_a_planted_label_of_the_input_is_refused_before_the_write(root, runs_dir, kits_dir,
                                                                  kit_dir, tmp_path):
    """Issue #47, acceptance 2: a kit ID or a decision value in the input. The writer takes
    the selection, the model and the archetype of a kit from its input as they are; the
    content check is what keeps them out."""
    manifest = genkits.read_manifest(kit_dir)
    name = "R-stub-docs"
    plants = {
        "a kit ID": ("model", manifest["id"]),
        "a seed": ("selection", genkits.kit_seed(SEED, NUMBER)),
        "a string of a gold decision value": ("model", _gold_value(kit_dir)),
        "a decision ID": ("model", _decision_id(kit_dir)),
    }
    for number, (reason, (where, text)) in enumerate(plants.items()):
        def plant(made, where=where, text=text):
            (made["reader"] if where == "model" else made["inputs"])[where] = text
        folder = _copy_run(runs_dir, name, tmp_path / f"in-{number}", plant)
        made = rounds.make(root, UNIT, 2, [folder], kits_dir)
        assert json.dumps(text) in rounds.text_of(made.record)  # the writer copied it
        with pytest.raises(rounds.RoundError, match=reason):
            rounds.write(root, made, tmp_path / f"out-{number}")
        assert not (tmp_path / f"out-{number}").exists()
    # The archetype of a kit, planted in a copy of its kit.yaml: a canary string (every
    # planted canary begins with canary.PREFIX).
    kit_copy = tmp_path / "kits" / kit_dir.name
    shutil.copytree(kit_dir, kit_copy)
    text = (kit_copy / "kit.yaml").read_text(encoding="ascii")
    planted = text.replace("archetype: PG-FIX", f"archetype: {canary.PREFIX}0")
    assert planted != text
    (kit_copy / "kit.yaml").write_text(planted, encoding="ascii")
    folder = _copy_run(runs_dir, name, tmp_path / "in-kit", lambda m: m["kit"].update(
        {"kit_yaml_sha256": sha256_file(kit_copy / "kit.yaml")}))
    made = rounds.make(root, UNIT, 2, [folder], kit_copy.parent)
    with pytest.raises(rounds.RoundError, match="canary list"):
        rounds.write(root, made, tmp_path / "out-kit")


def test_runs_left_out_are_counted_by_reason(root, runs_dir, kits_dir, tmp_path):
    name = "R-stub-docs"
    _copy_run(runs_dir, name, tmp_path / "in", lambda m: m.pop("inputs"))
    (tmp_path / "in" / name).rename(tmp_path / "in" / "v1")
    _copy_run(runs_dir, name, tmp_path / "in", lambda m: m["units"].update({UNIT: "0" * 64}))
    (tmp_path / "in" / name).rename(tmp_path / "in" / "old")
    _copy_run(runs_dir, name, tmp_path / "in", lambda m: m["kit"].update(
        {"kit_yaml_sha256": "1" * 64}))
    (tmp_path / "in" / name).rename(tmp_path / "in" / "other-kit")
    _copy_run(runs_dir, name, tmp_path / "in", lambda m: m.update(
        {"passed": False, "canary": {**m["canary"], "hits": ["planted"]}}))
    (tmp_path / "in" / name).rename(tmp_path / "in" / "leaked")
    _copy_run(runs_dir, name, tmp_path / "in", lambda m: m["task"].update({"units": []}))
    record = rounds.make(root, UNIT, 3, [tmp_path / "in"], kits_dir).record
    assert record["left_out"] == {"kit_missing": 0, "kit_differs": 1, "set_unknown": 1,
                                  "not_current": 1, "failed": {"canary": 1},
                                  "kits_without_run": 1}
    assert [line["runs"] for line in record["lines"]] == [0]
    assert record["lines"][0]["failed"] == {"canary": 1}
    assert record["cost"]["runs"] == 4  # the run of another unit is not this unit's
    named = rounds.make(root, UNIT, 3, [tmp_path / "in" / "old"]).record
    assert named["left_out"]["not_current"] == 1  # its private/kit.json names the kit
    assert named["left_out"]["kits_without_run"] is None
    (tmp_path / "in" / "old" / runs.KIT_JSON).unlink()
    with pytest.raises(rounds.RoundError, match="no run of tfl-ae-summary has its kit"):
        rounds.make(root, UNIT, 3, [tmp_path / "in" / "old"])


def test_a_round_leaves_out_the_runs_no_score_leaves_out(root, runs_dir, kits_dir, tmp_path):
    """read-3a (ADR-038): a round leaves out exactly the runs `runs.no_score` leaves out,
    by the kind of its first reason, so the ledger, `run repeats` and the round count the
    same runs. Planted on copies of the stub's run of arm R that still say `passed`, which
    the count before read-1e scored: the isolation probe, a sealed build, a run with no
    end, a command line without its deny rules. A run whose output files have a problem
    is scored, as no_score scores it (the count before read-1e left it out). A kept run
    whose record says fresh is replayed (K16 of read-3a's review): no round of it is fresh."""
    name = "R-stub-docs"
    plants = {
        "probe": lambda m: m.update({"purpose": "probe"}),
        "sealed": lambda m: m["inputs"].setdefault("trace", {}).update(
            {"problems": ["planted"]}),
        "no_end": lambda m: m["end"].update({"result": False}),
        "command": lambda m: m["reader"].update({"command_problems": ["planted"]}),
        "output": lambda m: m.update({"passed": False, "valid": False,
                                      "problems": ["planted"]}),
        "kept": lambda m: m.update({"provenance": {"source": "fresh", "id": None}}),
    }
    for label, change in plants.items():
        _copy_run(runs_dir, name, tmp_path / "in", change)
        assert json.loads((tmp_path / "in" / name / runs.RUN_JSON).read_text(
            encoding="utf-8")).get("passed") is (label != "output"), label
        (tmp_path / "in" / name).rename(tmp_path / "in" / label)
    (tmp_path / "in" / "kept" / "binding.json").write_text("{}\n", encoding="utf-8")
    record = rounds.make(root, UNIT, 4, [tmp_path / "in"], kits_dir).record
    left = {"command": 1, "no_end": 1, "probe": 1, "sealed": 1}
    assert record["left_out"]["failed"] == left
    assert [(line["runs"], line["failed"]) for line in record["lines"]] == [(2, left)]
    assert record["cost"]["provenance"]["replayed"] == 1
    assert record["replay_only"] is True
    assert rounds.content_problems(record) == []


def test_a_round_holds_the_runs_of_one_split(root, runs_dir, kits_dir, kit_dir, tmp_path):
    """A copy of the kit that says it is a dev kit, with another ID: a run on it and the
    runs on the train kit are refused together; a sealed round needs its freeze tag."""
    manifest = genkits.read_manifest(kit_dir)
    other = tmp_path / "kits" / "kit-dev"
    shutil.copytree(kit_dir, other)
    text = (other / "kit.yaml").read_text(encoding="ascii")
    changed = text.replace("split: train", "split: dev").replace(
        f"id: {manifest['id']}", f"id: {manifest['id']}x")
    assert changed.count("split: dev") == 1 and changed != text
    (other / "kit.yaml").write_text(changed, encoding="ascii")
    shutil.copytree(kit_dir, tmp_path / "kits" / kit_dir.name)
    _copy_run(runs_dir, "S-" + _task_id(runs_dir, "S"), tmp_path / "dev", lambda m: m[
        "kit"].update({"id": f"{manifest['id']}x",
                       "kit_yaml_sha256": sha256_file(other / "kit.yaml")}))
    with pytest.raises(rounds.RoundError, match="splits dev, train: a round holds"):
        rounds.make(root, UNIT, 4, [runs_dir, tmp_path / "dev"], tmp_path / "kits")
    with pytest.raises(rounds.RoundError, match="freeze"):
        rounds.make(root, UNIT, 4, [runs_dir], kits_dir, freeze="freeze-1")


def _on_split(runs_dir: Path, kit_dir: Path, into: Path, split: str) -> tuple[Path, Path]:
    """A copy of the kit that says it is of `split`, with another ID, and a copy of the run
    of arm S on it: a kits folder and a runs folder."""
    manifest = genkits.read_manifest(kit_dir)
    other = into / "kits" / f"kit-{split}"
    shutil.copytree(kit_dir, other)
    text = (other / "kit.yaml").read_text(encoding="ascii")
    changed = text.replace("split: train", f"split: {split}").replace(
        f"id: {manifest['id']}", f"id: {manifest['id']}{split[0]}")
    assert changed.count(f"split: {split}") == 1 and changed != text
    (other / "kit.yaml").write_text(changed, encoding="ascii")
    _copy_run(runs_dir, "S-" + _task_id(runs_dir, "S"), into / "runs", lambda m: m[
        "kit"].update({"id": f"{manifest['id']}{split[0]}",
                       "kit_yaml_sha256": sha256_file(other / "kit.yaml")}))
    return into / "kits", into / "runs"


def test_make_records_how_the_kit_sets_of_a_round_are_held(root, runs_dir, kits_dir, kit_dir,
                                                           tmp_path):
    """ADR-046, decision 8: `kit_sets` is "ledger" (`round record --ledger`) or "seeds" (the
    exam job). A train round holds none, a sealed round is written by the exam job, a dev
    or test round names one; nothing else is taken."""
    with pytest.raises(rounds.RoundError, match="kit_sets is 'ledger' or 'seeds'"):
        rounds.make(root, UNIT, 5, [runs_dir], kits_dir, kit_sets="file")
    train = rounds.make(root, UNIT, 5, [runs_dir], kits_dir, kit_sets="seeds")
    assert train.record["conditions"]["kit_sets"] is None
    dev_kits, dev_runs = _on_split(runs_dir, kit_dir, tmp_path / "dev", "dev")
    with pytest.raises(rounds.RoundError, match="a dev or test round names how its kit sets"):
        rounds.make(root, UNIT, 5, [dev_runs], dev_kits)
    for held in rounds.KIT_SETS:
        made = rounds.make(root, UNIT, 5, [dev_runs], dev_kits, kit_sets=held)
        assert made.record["conditions"]["kit_sets"] == held
        assert sorted(made.kit_sets, key=repr) == sorted(
            (tuple(line[name] for name in rounds.KEY_FIELDS) for line in made.record["lines"]),
            key=repr)
    sealed_kits, sealed_runs = _on_split(runs_dir, kit_dir, tmp_path / "sealed", "sealed")
    for held in (None, "ledger"):
        with pytest.raises(rounds.RoundError, match="a sealed round is written by the exam"):
            rounds.make(root, UNIT, 5, [sealed_runs], sealed_kits, "freeze-1", kit_sets=held)
    sealed = rounds.make(root, UNIT, 5, [sealed_runs], sealed_kits, "freeze-1",
                         kit_sets="seeds")
    assert sealed.record["conditions"]["kit_sets"] == "seeds"


def _exam_round(root, runs_dir, kit_dir, into: Path, split: str, tag: str | None,
                monkeypatch, real_make=None) -> tuple[int, list[str], list[dict]]:
    """The record step of the exam job (`job.record_round`, exam-2) on a copy of the kit of
    `split` and the run of arm S on it, through the real `find_runs` and `make` (or
    `real_make`): its exit, what it printed, the records it would write. The record is
    one kit's, so the five-kit rule of the content check (held by its own tests) and the
    freeze of a sealed round (held by exam's) are taken out here."""
    from specfirst.exam import freeze as freezes
    from specfirst.exam import job

    written: list[dict] = []

    def write(root, made, out):
        written.append(made.record)
        path = rounds.path_of(out, made.record["unit"], made.record["round"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}", encoding="ascii")
        return path
    monkeypatch.setattr(rounds, "write", write)
    monkeypatch.setattr(rounds, "content_problems", lambda record: [])
    monkeypatch.setattr(freezes, "record_problems", lambda root, records, repo, tag: [])
    if real_make is not None:
        monkeypatch.setattr(rounds, "make", real_make)
    kits, found = _on_split(runs_dir, kit_dir, into, split)
    # The step makes one record per unit of the runs' tasks: the run is scoped to UNIT
    # alone, so make scores it once (a unit test, not minutes per unit).
    for path in found.glob(f"*/{runs.RUN_JSON}"):
        copied = json.loads(path.read_text(encoding="utf-8"))
        copied["task"]["units"] = [UNIT]
        path.write_text(json.dumps(copied, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    work = into / "work"
    (work / "runs").mkdir(parents=True)
    shutil.move(str(found), str(work / "runs" / job.round_name(1)))
    printed: list[str] = []
    code = job.record_round(root, "1", kits, work, into / "out", tag, printed.append)
    return code, printed, written


def test_the_exam_jobs_record_step_names_seeds_to_make_on_a_dev_and_a_sealed_round(
        root, runs_dir, kit_dir, tmp_path, monkeypatch):
    """read-1e changes make's contract (ADR-046, decision 8): the record step of the exam
    job names how the kit sets of its rounds are held, "seeds", so make writes its dev and
    its sealed rounds. Through the real make, not a stand-in (review P3-F1 of read-1e)."""
    for split, tag in (("dev", None), ("sealed", "freeze-1")):
        code, printed, written = _exam_round(root, runs_dir, kit_dir, tmp_path / split, split,
                                             tag, monkeypatch)
        assert code == 0 and printed[-1] == "exam: ok", printed
        assert [item["unit"] for item in written] == [UNIT]
        for item in written:
            assert item["conditions"]["split"] == split
            assert item["conditions"]["kit_sets"] == "seeds"
            assert item["conditions"]["freeze"] == tag


def test_the_exam_jobs_record_step_without_kit_sets_fails_through_the_real_make(
        root, runs_dir, kit_dir, tmp_path, monkeypatch):
    """The same step with `kit_sets` taken out of its call fails on a dev and on a sealed
    round: the real make refuses both (ADR-046, decision 8), and nothing is written. A
    stand-in of make can no longer hide a call without it (review P3-F1 of read-1e)."""
    real = rounds.make

    def without(*args, kit_sets=None, **named):
        return real(*args, **named)
    for split, tag in (("dev", None), ("sealed", "freeze-1")):
        code, printed, written = _exam_round(root, runs_dir, kit_dir, tmp_path / split, split,
                                             tag, monkeypatch, real_make=without)
        assert (code, printed, written) == (1, ["exam: FAILED (RoundError)"], [])


def _mark_test_only(kits: Path, marks: object) -> str:
    """The one kit of `kits` marked test-only in its manifest; the SHA-256 of kit.yaml."""
    (folder,) = [path for path in kits.iterdir() if path.is_dir()]
    manifest = genkits.read_manifest(folder)
    manifest["documents"] = {**(manifest.get("documents") or {}), "test_only": marks}
    genkits.write_manifest(folder, manifest)
    return sha256_file(folder / genkits.MANIFEST)


def test_a_sealed_round_refuses_a_kit_of_a_test_only_family(root, runs_dir, kit_dir, tmp_path):
    """i57.round-test-only (ADR-041, amendment of read-3d): `rounds.make` refuses a sealed
    round that holds a kit whose manifest names a test-only family (`documents.test_only`,
    ADR-049 decision 4), whoever calls it. The gate exam-2 passes `allow_test_only`, for its
    throwaway round. Before read-3d the exam's job alone refused such a kit."""
    kits, found = _on_split(runs_dir, kit_dir, tmp_path, "sealed")
    sha = _mark_test_only(kits, ["h0-test"])
    for path in found.glob(f"*/{runs.RUN_JSON}"):
        held = json.loads(path.read_text(encoding="utf-8"))
        held["kit"]["kit_yaml_sha256"] = sha
        path.write_text(json.dumps(held), encoding="utf-8")
    with pytest.raises(rounds.RoundError, match="a kit of the round is of the test-only "
                                                "family h0-test: no sealed round counts it"):
        rounds.make(root, UNIT, 5, [found], kits, "freeze-1", kit_sets="seeds")
    made = rounds.make(root, UNIT, 5, [found], kits, "freeze-1", kit_sets="seeds",
                       allow_test_only=True)
    assert made.record["conditions"]["split"] == "sealed"


def _old(change=None, decisions=None, drop: tuple[str, ...] = ()):
    """A change of a run folder into one recorded before ADR-038's second amendment: no
    `key_problems` (`change` changes the record more, `decisions` the lines of
    out/decisions.jsonl, `drop` removes files)."""
    def plant(folder: Path) -> Path:
        path = folder / runs.RUN_JSON
        made = json.loads(path.read_text(encoding="utf-8"))
        assert made.pop("key_problems") == []
        if change:
            change(made)
        path.write_text(json.dumps(made), encoding="utf-8")
        out = folder / runs.WORKSPACE / tasks.OUT / "decisions.jsonl"
        if decisions:
            lines = out.read_text(encoding="utf-8").splitlines()
            out.write_text("\n".join(decisions(lines)) + "\n", encoding="utf-8")
        for name in drop:
            (folder / name).unlink()
        return folder
    return plant


def test_the_keys_of_a_run_recorded_before_the_amendment_are_read_from_its_files(
        root, runs_dir, kits_dir, tmp_path):
    """i52.keys-before-amendment (ADR-039, amendment of read-3d): a CLI run of arm R whose
    record has no `key_problems` is held to the keys of its task.json by the round: a key
    twice, or one the task does not ask, leaves it out under `keys`, as a run recorded since.
    Before read-3d such a run was scored on its first record of the key."""
    def another(lines: list[str]) -> list[str]:
        return [*lines, json.dumps({**json.loads(lines[0]), "unit": "tfl-no-such-unit"})]

    folders = {}
    for name, decisions, kind in (("whole", None, None),
                                  ("twice", lambda lines: [*lines, lines[0]], "keys"),
                                  ("not-asked", another, "keys")):
        folders[name] = _old(decisions=decisions)(
            _copy_run(runs_dir, "R-stub-docs", tmp_path / name, lambda made: None))
        (run,) = rounds.find_runs([folders[name]])
        assert rounds.failure_of(run) == kind, name
    record = rounds.make(root, UNIT, 6, [folders["twice"]], kits_dir).record
    assert record["left_out"]["failed"] == {"keys": 1}
    assert [line["runs"] for line in record["lines"]] == [0]


def test_a_run_whose_keys_cannot_be_read_refuses_the_round(root, runs_dir, kits_dir, tmp_path):
    """The same rule, fail closed: a run with neither `key_problems` nor the files that give
    them refuses the round, in words that name no folder and no kit. A run that has no score
    for another reason, an arm without a reader and an API run need no such file."""
    held = f"{runs.WORKSPACE}/{tasks.OUT}/decisions.jsonl"
    for number, drop in enumerate(((runs.TASK_JSON,), (held,))):
        folder = _old(drop=drop)(_copy_run(runs_dir, "R-stub-docs", tmp_path / f"in-{number}",
                                           lambda made: None))
        with pytest.raises(rounds.RoundError, match="recorded before") as raised:
            rounds.make(root, UNIT, 6, [folder], kits_dir)
        assert folder.name not in str(raised.value) and str(tmp_path) not in str(raised.value)
    folder = _copy_run(runs_dir, "R-stub-docs", tmp_path / "broken", lambda made: None)
    _old()(folder)
    (folder / runs.TASK_JSON).write_text("{", encoding="ascii")
    with pytest.raises(rounds.RoundError, match="recorded before"):
        rounds.make(root, UNIT, 6, [folder], kits_dir)
    held_by = {
        "no_end": _old(change=lambda made: made["end"].update({"stopped": True}),
                       drop=(runs.TASK_JSON, held))(
            _copy_run(runs_dir, "R-stub-docs", tmp_path / "stopped", lambda made: None)),
        None: _copy_run(runs_dir, "S-" + _task_id(runs_dir, "S"), tmp_path / "arm-S",
                        lambda made: made.pop("key_problems", None))}
    (held_by[None] / runs.TASK_JSON).unlink()
    for kind, folder in held_by.items():
        (run,) = rounds.find_runs([folder])
        assert rounds.failure_of(run) == kind
    api = {"arm": "R", "reader": {"adapter": "api"}, "answers": {"records": ["x"]}}
    assert rounds.failure_of(rounds.Run(tmp_path, api, True)) is None


def test_round_record_refuses_a_freeze_tag_and_writes_nothing(root, runs_dir, kits_dir,
                                                              tmp_path):
    """A sealed round is written by the exam job (ADR-046, decision 8; ADR-041)."""
    out = tmp_path / "out"
    said: list[str] = []
    code = rounds.main(root, ["record", "--unit", UNIT, "--round", "1", "--runs",
                              str(runs_dir), "--kits", str(kits_dir), "--out", str(out),
                              "--freeze", "freeze-1"], said.append)
    assert code == 1 and not out.exists()
    assert said == ["round record: a sealed round is written by the exam job (specfirst exam "
                    "record, ADR-041); round record takes no --freeze"]


def test_a_round_holds_an_api_run_that_failed_sealed_or_without_its_task_folder(root):
    """K15 of read-3a's review: an API run fails as `sealed` (a sealed build) or
    `task_folder` (no task folder); a round that holds one is written, with the kind
    counted, not refused as a kind outside the closed lists."""
    for kind in ("sealed", "task_folder"):
        assert kind in rounds.API_FAILURES and kind in rounds.FAILURES
        planted = copy.deepcopy(_valid_examples(root)[0])
        planted["lines"][0]["failed"] = {kind: 1}
        planted["left_out"]["failed"] = {kind: 1}
        assert rounds.content_problems(planted) == [], kind


def test_the_kit_sets_of_a_round_pair_with_its_split(root, made):
    """The content check (ADR-046, decision 8): train with null, sealed with "seeds", dev or
    test with "ledger" or "seeds"; each wrong pairing planted."""
    secrets = _secrets(root, made)
    assert made.record["conditions"]["kit_sets"] is None

    def found(split: str, kit_sets: str | None) -> list[str]:
        planted = copy.deepcopy(made.record)
        planted["conditions"].update({"split": split, "kit_sets": kit_sets,
                                      "freeze": "freeze-1" if split == "sealed" else None})
        planted["kits"]["by_split"] = {split: planted["kits"]["count"]}
        return [p for p in roundcheck.problems(root, planted, secrets) if "kit_sets" in p]

    for split, kit_sets in (("train", None), ("dev", "ledger"), ("dev", "seeds"),
                            ("test", "ledger"), ("test", "seeds"), ("sealed", "seeds")):
        assert found(split, kit_sets) == [], (split, kit_sets)
    train = "conditions/kit_sets: a train round holds no kit sets"
    sealed = "conditions/kit_sets: a sealed round is written by the exam job"
    other = "conditions/kit_sets: a dev or test round names how its kit sets are held"
    for (split, kit_sets), words in {("train", "ledger"): train, ("train", "seeds"): train,
                                     ("sealed", "ledger"): sealed, ("sealed", None): sealed,
                                     ("dev", None): other, ("test", None): other}.items():
        problems = found(split, kit_sets)
        assert len(problems) == 1 and problems[0].startswith(words), (split, kit_sets,
                                                                     problems)
    assert any(p.startswith("schema: conditions/kit_sets") for p in found("dev", "file"))


def test_a_lines_seen_counts_no_more_kits_than_it_counted(root):
    """Issue #37 (ADR-041, the amendment of 2026-12-12; read-1e's review, P3-N2): a line's
    `seen` is at most its `of`, and `of` at most the line's `kits`. JSON Schema cannot
    compare two fields, so the content check holds the bound: each breach planted, in a
    committed record and in the writer's check."""
    dev = _valid_examples(root)[0]  # a dev round, every `seen` null
    kits = dev["lines"][1]["kits"]

    def found(seen: object, strict: bool = False) -> list[str]:
        planted = copy.deepcopy(dev)
        # `runs` apart from `kits`, so that the bound is read from `kits` (review P9-N1).
        planted["lines"][1]["runs"] = kits + 7
        planted["lines"][1]["seen"] = seen
        problems = (roundcheck.problems(root, planted) if strict
                    else rounds.content_problems(planted))
        return [p for p in problems if p.startswith("lines/1/seen: ")]

    for seen in (None, {"seen": 0, "of": 0}, {"seen": 0, "of": kits},
                 {"seen": kits, "of": kits}, {"seen": 1, "of": kits - 1}):
        assert found(seen) == [] and found(seen, strict=True) == [], seen
    above_of = "lines/1/seen: 3 seen of 2: `seen` is at most `of`"
    above_kits = f"lines/1/seen: of {kits + 1}, above the line's {kits} kits"
    for strict in (False, True):
        assert [p[:len(above_of)] for p in found({"seen": 3, "of": 2}, strict)] == [
            above_of], strict
        assert [p[:len(above_kits)] for p in found({"seen": 0, "of": kits + 1}, strict)] == [
            above_kits], strict
        assert len(found({"seen": kits + 2, "of": kits + 1}, strict)) == 2, strict
    # A value of another type is the schema's to refuse: no bound is read from it.
    assert found({"seen": "3", "of": 2}) == [] and found({"seen": True, "of": 0}) == []
    planted = copy.deepcopy(dev)
    planted["lines"][1]["seen"] = {"seen": "3", "of": 2}
    assert any(p.startswith("schema: lines/1/seen") for p in rounds.content_problems(planted))


def _task_id(runs_dir: Path, arm: str) -> str:
    return next(path.name for path in sorted(runs_dir.iterdir())
                if path.name.startswith(f"{arm}-"))[2:]


def test_where_answers_came_from_and_what_calls_were_made():
    """read-3 (ADR-038): `provenance.source`; a record before it is unknown, never fresh.
    Calls as read-3's LEDGER 2; read-2c's `replayed` calls are stored ones."""
    cli = {"reader": {"model": "claude-opus-5-5"}, "cost": {"usd": 1.25}}
    assert rounds.provenance_of(cli) == "unknown"
    assert rounds.cost_counts(cli, api=False)["calls"] == {"live": 1, "stored": 0,
                                                          "retries": 0}
    kept = {**cli, "provenance": {"source": "replayed", "id": "R-task-0"}}
    assert rounds.provenance_of(kept) == "replayed"
    assert rounds.cost_counts(kept, api=False)["calls"]["live"] == 0
    assert rounds.provenance_of({"provenance": {"source": "guessed"}}) == "unknown"
    api = {"reader": {"adapter": "api", "model": "claude-opus-5-5"},
           "provenance": {"source": "stored", "id": "0" * 64},
           "calls": {"live": 1, "replayed": 2, "retries": 3}, "usd_recorded": 0.5,
           "failure": {"kind": "refusal"}}
    counted = rounds.cost_counts(api, api=True)
    assert counted["calls"] == {"live": 1, "stored": 2, "retries": 3}
    assert counted["provenance"]["stored"] == 1 and counted["refusals"] == 1
    assert counted["usd_recorded"] == 0.5
    assert rounds.cost_counts({**api, "calls": {"live": 0, "stored": 4, "retries": 0}},
                              api=True)["calls"]["stored"] == 4


def test_an_api_run_in_run_json_is_read_as_one(tmp_path):
    """read-3a (ADR-038, decision 3): an API run writes run.json, record version 2, and
    logs its asks as the CLI reader's are logged. The reader's adapter says it is an API
    run: its failure, its calls and its asks are read as an API run's."""
    made = {"record_version": 2, "arm": "R", "stage": "C", "kit": {"id": "sfaaaaaa"},
            "reader": {"adapter": "api", "model": "claude-opus-5-5"},
            "provenance": {"source": "fresh", "id": None}, "passed": False,
            "failure": {"kind": "rate_limited"},
            "calls": {"live": 1, "stored": 0, "retries": 5}, "usd_recorded": 0.0}
    folder = tmp_path / "api-run"
    folder.mkdir()
    (folder / "run.json").write_text(json.dumps(made), encoding="utf-8")
    (folder / "asks.jsonl").write_text(json.dumps(
        {"n": 1, "decision": "pop.efficacy.rule", "unit": "mod-populations",
         "question": "?"}) + "\n", encoding="utf-8")
    (run,) = rounds.find_runs([folder])
    units_of = {"pop.efficacy.rule": ["mod-populations"]}
    read = (rounds.failure_of(run), rounds.cost_counts(run.record, run.api)["calls"],
            rounds.asks_of(run, units_of))
    assert read == ("rate_limited", {"live": 1, "stored": 0, "retries": 5},
                    {("pop.efficacy.rule", "mod-populations")})
    assert run.api
    cli = {**made, "reader": {"model": "claude-opus-5-5"}, "failure": None}
    (folder / "run.json").write_text(json.dumps(cli), encoding="utf-8")
    (run,) = rounds.find_runs([folder])
    assert not run.api
    assert rounds.asks_of(run, units_of) == {("pop.efficacy.rule", "mod-populations")}


def test_the_kind_of_a_run_without_a_score_is_the_first_reason_of_no_score():
    """read-3a (ADR-038): the kind a round counts is the run's own failure, else the first
    reason of `runs.score_reasons`; a run has one exactly when `runs.no_score` gives a
    reason. Each reason planted; every kind is one the content check takes. A CLI run reads
    back every line of out/decisions.jsonl (`outputs`, read-3a's amendment, K11); its
    decisions name a key the task does not ask, or a key twice: `keys` (`key_problems`,
    read-3's second amendment of ADR-038, K22)."""
    read = {"arm": "R", "passed": True, "end": {"result": True},
            "outputs": {"decisions.jsonl": {"lines": 1, "records": 1}}}
    assert rounds.failure_kind(read) is None
    planted = {
        "probe": {**read, "purpose": "probe"},
        "sealed": {**read, "inputs": {"trace": {"problems": ["x"]}}},
        "canary": {**read, "canary": {"hits": ["x"]}},
        "task_folder": {**read, "task_problems": ["x"]},
        "no_end": {**read, "end": {"result": True, "stopped": True}},
        "command": {**read, "reader": {"command_problems": ["x"]}},
        "tools": {**read, "tools_changed": ["x"]},
        "keys": {**read, "key_problems": ["x"]},
        "unpriced": {**read, "over_budget": [record.unpriced_line(["m"])],
                     "cost": {"unpriced_models": ["m"]}},
        "not_read_back": {"arm": "R", "reader": {"adapter": "api"},
                          "answers": {"records": []}},
        "rate_limited": {**read, "reader": {"adapter": "api"},
                         "failure": {"kind": "rate_limited"}},
    }
    for kind, made in planted.items():
        assert rounds.failure_kind(made) == kind, kind
        assert runs.no_score(made) is not None and kind in rounds.FAILURES, kind
    # `no_record` is no reason of a record: a folder with the mark of a run and no record
    # refuses the round (`find_runs`; the last test of the kinds).
    assert set(rounds.NO_SCORE) == {kind for kind in planted if kind != "rate_limited"} | {
        "no_record"}
    # The CLI's decisions not all read back (K11): lines that are no JSON object, none.
    for held in ({"lines": 2, "records": 1}, {"lines": None}, {"lines": 1, "records": None}):
        assert rounds.failure_kind({**read, "outputs": {"decisions.jsonl": held}}) == (
            "not_read_back"), held
    assert rounds.failure_kind({key: value for key, value in read.items()
                                if key != "outputs"}) == "not_read_back"
    # Over its budget a run may be cut short: no_score's words, a run with no end.
    assert rounds.failure_kind({**read, "over_budget": ["usd"]}) == "no_end"
    assert rounds.failure_kind({**read, "inputs": {"trace": {"problems": ["x"]}},
                                "canary": {"hits": ["x"]}}) == "sealed"
    # A problem of the output files is the scorer's to grade: the run has a score.
    output = {**read, "passed": False, "valid": False, "problems": ["x"]}
    assert rounds.failure_kind(output) is None and runs.no_score(output) is None
    # Arms S and C start no reader: only what reaches every arm leaves them out.
    assert rounds.failure_kind({"arm": "S", "end": {}}) is None


def _strings(node: ast.AST, module) -> set[str]:
    """The strings an expression can be: a literal, either branch of a conditional
    expression (read-3a's amendment gave `"unpriced" if ... else "no_end"`), or a name the
    module binds to a string."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return {node.value}
    if isinstance(node, ast.IfExp):
        return _strings(node.body, module) | _strings(node.orelse, module)
    if isinstance(node, ast.Name) and isinstance(getattr(module, node.id, None), str):
        return {getattr(module, node.id)}
    return set()


def _first_strings(function, call: str | None = None) -> set[str]:
    """The first items of the pairs in a function, or of the calls of `call`, with those of
    the functions of its own module it calls by name (runs.score_reasons calls
    `_read_back` and `_budget_reasons`)."""
    module = inspect.getmodule(function)
    found: set[str] = set()
    seen: set[str] = set()
    todo = [function]
    while todo:
        tree = ast.parse(inspect.getsource(todo.pop()))
        for node in ast.walk(tree):
            items = (node.args if call and isinstance(node, ast.Call)
                     and getattr(node.func, "id", None) == call
                     else node.elts if not call and isinstance(node, ast.Tuple)
                     and len(node.elts) == 2 else [])
            if items:
                found |= _strings(items[0], module)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                called = getattr(module, node.func.id, None)
                if (inspect.isfunction(called) and called.__module__ == module.__name__
                        and node.func.id not in seen):
                    seen.add(node.func.id)
                    todo.append(called)
    return found


def test_every_reason_and_failure_a_run_can_record_is_a_kind_a_round_counts():
    """A reason `runs.score_reasons` gives, and a failure the API reader writes, are kinds
    the round counts, read from their source: a reason added there fails here until
    rounds.NO_SCORE takes it, and the content check would refuse a round that holds it.
    The source is read through conditional expressions and the helpers it calls (read-3a's
    amendment gave `unpriced` in one and `not_read_back` in `_read_back`, which the first
    form of this test missed; its second amendment gives `unpriced` in `_budget_reasons`
    and `keys`). The CLI's record whose answers are not all read back is
    `not_read_back` as the API's is."""
    from specfirst.harness import api as apis

    reasons = _first_strings(runs.score_reasons)
    assert {"sealed", "not_read_back", "no_end", "unpriced", "keys", "command",
            "tools"} <= reasons
    assert reasons <= set(rounds.NO_SCORE), sorted(reasons - set(rounds.NO_SCORE))
    written = _first_strings(apis, "_failure")
    assert {"cache_miss", "sealed", "invalid_output", "canary"} <= written
    assert written <= set(rounds.FAILURES), sorted(written - set(rounds.FAILURES))
    classified = _first_strings(apis.classify)
    assert classified <= set(rounds.FAILURES), sorted(classified - set(rounds.FAILURES))
    cli = {"arm": "R", "reader": {"adapter": "cli"}, "answers": {"records": []}}
    assert rounds.failure_kind(cli) == "not_read_back" and runs.no_score(cli) is not None


def test_a_round_refuses_a_run_whose_reason_it_does_not_count(root, tmp_path, monkeypatch):
    """Fail closed (ADR-039, amendment of read-1e, point 4): a run whose reason for no score
    is no kind of rounds.FAILURES refuses the round, before anything is counted, and the
    refusal names neither the kind nor the run. read-3's `keys` (a second record of a key,
    or a key the task does not ask) is planted through score_reasons too, as read-3's
    second amendment of ADR-038 gives it: a kind the round counts and the content check
    takes. A
    folder that holds the mark of a run of a model and no record (started.json, no
    run.json; read-3's `no_record`) refuses the round, given alone or in a folder of runs:
    the run may have cost money, and no round record would hold it."""
    folder = tmp_path / "runs" / "R-planted-0"
    folder.mkdir(parents=True)
    made = {"record_version": 2, "arm": "R", "stage": "C", "task": {"units": [UNIT]},
            "kit": {"id": "sfaaaaaa"}, "passed": True}
    (folder / runs.RUN_JSON).write_text(json.dumps(made), encoding="utf-8")
    monkeypatch.setattr(runs, "score_reasons", lambda made: [("brand_new", "planted")])
    with pytest.raises(rounds.RoundError, match="no kind a round counts") as refused:
        rounds.make(root, UNIT, 5, [tmp_path / "runs"])
    assert "brand_new" not in str(refused.value) and "planted" not in str(refused.value)
    monkeypatch.setattr(runs, "score_reasons", lambda made: [("keys", "planted")])
    assert rounds.failure_kind(made) == "keys" and runs.no_score(made) is not None
    assert "keys" in rounds.FAILURES
    example = copy.deepcopy(_valid_examples(root)[0])
    example["left_out"]["failed"] = {"keys": 1}
    for line in example["lines"]:
        line["failed"] = {"keys": 1}
    assert rounds.content_problems(example) == []
    example["left_out"]["failed"] = {"brand_new": 1}
    assert rounds.content_problems(example) != []
    monkeypatch.undo()
    started = tmp_path / "runs" / "R-planted-1"
    started.mkdir()
    (started / runs.STARTED_JSON).write_text(json.dumps(
        {"arm": "R", "adapter": "claude-code", "budget_usd": 2.0, "run": started.name}),
        encoding="utf-8")
    for given in (tmp_path / "runs", started):
        with pytest.raises(rounds.RoundError, match="may still have cost money") as refused:
            rounds.find_runs([given])
        assert started.name not in str(refused.value)
        assert "sfaaaaaa" not in str(refused.value)
        assert "round's report" in str(refused.value)


def test_a_kept_run_is_replayed_whatever_its_record_says(tmp_path):
    """K16 of read-3a's review: a kept run (a folder with its binding file, ADR-017) is
    replayed, as `runs.provenance` reads it, even when its record says fresh: never fresh,
    its call never live."""
    made = {"record_version": 2, "arm": "R", "stage": "C", "kit": {"id": "sfaaaaaa"},
            "reader": {"model": "claude-opus-5-5"}, "cost": {"usd": 1.25},
            "provenance": {"source": "fresh", "id": None}, "passed": True}
    folder = tmp_path / "R-task-0"
    folder.mkdir()
    (folder / runs.RUN_JSON).write_text(json.dumps(made), encoding="utf-8")
    (run,) = rounds.find_runs([folder])
    assert run.kept is None
    assert rounds.provenance_of(run.record, run.kept) == "fresh"
    assert rounds.cost_counts(run.record, run.api, run.kept)["calls"]["live"] == 1
    (folder / "binding.json").write_text("{}\n", encoding="utf-8")
    (run,) = rounds.find_runs([folder])
    assert run.kept == "R-task-0"
    assert rounds.provenance_of(run.record, run.kept) == "replayed"
    counted = rounds.cost_counts(run.record, run.api, run.kept)
    assert counted["calls"]["live"] == 0 and counted["provenance"]["replayed"] == 1
    assert runs.provenance(folder, run.record)["source"] == "replayed"


# ---- counting ------------------------------------------------------------------------------


def test_a_spread_needs_five_kits_and_is_in_whole_percent():
    assert rounds.spread_of([Fraction(1, 2)] * 4) is None
    shares = [Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(199, 200), Fraction(1)]
    assert rounds.spread_of(shares) == {"min": 33, "median": 67, "max": 100}
    assert rounds.spread_of(shares + [Fraction(0)])["median"] == 58  # (1/2 + 2/3) / 2
    assert rounds.whole_percent(Fraction(1, 200)) == 1  # half up
    assert rounds.whole_percent(Fraction(199, 200)) == 100


def test_what_a_selection_gives_by_design():
    shells = {("tfl.ae.summary.rows", UNIT)}
    assert rounds.given_of("docs", lambda: shells) == set()
    assert rounds.given_of("person/outputs,start", lambda: shells) == {
        ("tfl.output.include", None)}
    assert rounds.given_of("extra/outputs,shells,start", lambda: shells) == {
        ("tfl.output.include", None), ("tfl.ae.summary.rows", UNIT)}
    assert roundcheck.selections() == {"docs", "person/outputs,start",
                                       "extra/define,outputs,start",
                                       "extra/outputs,shells,start",
                                       "extra/define,outputs,shells,start"}


# ---- committed records ---------------------------------------------------------------------


def _round(repo: Path, git, text: str, message: str, name: str = "round-001.json") -> None:
    path = repo / "docs" / "rounds" / UNIT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii")
    git(repo, "add", "-A")
    git(repo, "commit", "--quiet", "-m", message)


def test_the_history_holds_every_round_file_written_once(repo, git):
    assert roundcheck.history_problems(repo) == []
    _round(repo, git, "{}\n", "round 1")
    _round(repo, git, "{}\n", "round 2", "round-002.json")
    assert roundcheck.history_problems(repo) == []
    git(repo, "branch", "side")
    _round(repo, git, '{"changed": 1}\n', "change round 1")  # planted: a change
    found = roundcheck.history_problems(repo)
    assert len(found) == 1 and "round-001.json: changed in" in found[0]
    git(repo, "reset", "--quiet", "--hard", "HEAD~1")
    git(repo, "mv", f"docs/rounds/{UNIT}/round-002.json", f"docs/rounds/{UNIT}/round-003.json")
    git(repo, "commit", "--quiet", "-m", "rename")  # planted: a rename
    assert any("round-002.json: deleted" in p for p in roundcheck.history_problems(repo))
    git(repo, "reset", "--quiet", "--hard", "HEAD~1")
    git(repo, "rm", "--quiet", f"docs/rounds/{UNIT}/round-001.json")
    git(repo, "commit", "--quiet", "-m", "delete")  # planted: a deletion
    assert any("round-001.json: deleted" in p for p in roundcheck.history_problems(repo))
    git(repo, "reset", "--quiet", "--hard", "HEAD~1")
    # Planted: the same file added on two branches with two contents, a merge keeps one.
    git(repo, "checkout", "--quiet", "side")
    _round(repo, git, '{"side": 1}\n', "round 4 on a side", "round-004.json")
    git(repo, "checkout", "--quiet", "main")
    _round(repo, git, '{"main": 1}\n', "round 4 on main", "round-004.json")
    git(repo, "merge", "--quiet", "-s", "ours", "-m", "merge", "side")
    assert any("round-004.json" in p for p in roundcheck.history_problems(repo))


def test_the_history_reads_every_merge_and_every_path(repo, git):
    """A merge that alone changes a round file; a folder whose name git quotes (review of
    read-1d, N2 and N3). A folder that is no unit is shown as `?`."""
    units = frozenset({UNIT})
    _round(repo, git, "{}\n", "round 1")
    git(repo, "checkout", "--quiet", "-b", "side")
    (repo / "other.txt").write_text("other\n", encoding="ascii")
    git(repo, "add", "-A")
    git(repo, "commit", "--quiet", "-m", "other")
    git(repo, "checkout", "--quiet", "main")
    git(repo, "merge", "--quiet", "--no-ff", "--no-commit", "side")
    (repo / "docs" / "rounds" / UNIT / "round-001.json").write_text('{"merge": 1}\n',
                                                                     encoding="ascii")
    git(repo, "add", "-A")
    git(repo, "commit", "--quiet", "-m", "a merge that alone changes round 1")
    found = roundcheck.history_problems(repo, units)
    assert any(p.startswith(f"docs/rounds/{UNIT}/round-001.json: changed in") for p in found)
    quoted = repo / "docs" / "rounds" / 'a"b'
    quoted.mkdir()
    (quoted / "round-001.json").write_text("{}\n", encoding="ascii")
    git(repo, "add", "-A")
    git(repo, "commit", "--quiet", "-m", "a folder git quotes")
    git(repo, "rm", "--quiet", "-r", 'docs/rounds/a"b')
    git(repo, "commit", "--quiet", "-m", "delete it")
    found = roundcheck.history_problems(repo, units)
    assert any(p.startswith("docs/rounds/?/round-001.json: deleted in") for p in found), found


def _commit_file(repo: Path, git, relative: str, text: str) -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
    git(repo, "add", "-A")
    git(repo, "commit", "--quiet", "-m", relative)


def test_every_file_of_the_folder_of_rounds_is_checked(root, repo, git):
    """README.md beside the unit folders is the one note; every other file of docs/rounds/,
    at any depth, is held to its name, its canonical text and the content check, and a
    problem shows a folder that is no unit as `?` (review of read-1d, F1 and F3)."""
    (repo / "standard").symlink_to(root / "standard", target_is_directory=True)
    dev = _valid_examples(root)[0]
    text = rounds.text_of(dev)
    _commit_file(repo, git, "docs/rounds/README.md", "# Round records\n")
    _commit_file(repo, git, f"docs/rounds/{UNIT}/round-001.json", text)
    assert roundcheck.committed_problems(repo) == []
    sealed = copy.deepcopy(dev)
    sealed["conditions"].update({"split": "sealed", "freeze": KIT_FORM, "kit_sets": "seeds"})
    sealed["kits"]["by_split"] = {"sealed": sealed["kits"]["count"]}
    sealed["round"] = 9
    _commit_file(repo, git, "docs/rounds/round-009.json", rounds.text_of(sealed))
    _commit_file(repo, git, f"docs/rounds/{UNIT}/round-2.json", text)
    _commit_file(repo, git, f"docs/rounds/{UNIT}/deeper/round-001.json", text)
    _commit_file(repo, git, f"docs/rounds/{UNIT}/round-004.json",
                 json.dumps({**dev, "round": 4}))
    _commit_file(repo, git, f"docs/rounds/{KIT_FORM}/round-001.json", text)
    found = roundcheck.committed_problems(repo)
    shape = "a round file is docs/rounds/<unit>/round-<NNN>.json"
    for wanted in (f"docs/rounds/round-009.json: {shape}",
                   "docs/rounds/round-009.json: conditions/freeze (value): refused, a "
                   "string of the form of a kit ID",
                   f"docs/rounds/{UNIT}/?: {shape}",
                   f"docs/rounds/{UNIT}/?/round-001.json: {shape}",
                   f"docs/rounds/{UNIT}/round-004.json: not in the canonical form",
                   "docs/rounds/?/round-001.json: the record names another unit than its "
                   "folder"):
        assert any(p.startswith(wanted) for p in found), (wanted, found)
    assert not any(KIT_FORM in p or str(repo) in p for p in found), found


def test_the_checkout_holds_no_round_file_that_fails(root):
    assert roundcheck.committed_problems(root) == []
