"""The reader harness of read-2a (specfirst.harness; docs/decisions/ADR-010.md).

One kit is written once for the module, without the R engine: kit 4 of a set
of a seed of its own (train, the ask demo). The tests hold what must be true
of every kit, and each check against a planted defect (rule R5). No test
calls a model: arm R runs the stub reader.
"""

from __future__ import annotations

import copy
import json
import shutil
import sys
from pathlib import Path

import pytest
import yaml

from specfirst.compile import catalog as catalogs
from specfirst.compile import records as recordsmod
from specfirst.gen import documents as gendocs
from specfirst.gen import kits as genkits
from specfirst.gen import natural
from specfirst.gen import person as genperson
from specfirst.harness import (
    adapter,
    binding,
    canary,
    command,
    gate,
    knowledge,
    leak,
    oracle,
    outputs,
    record,
    runs,
    trace,
    units,
)
from specfirst.harness import task as tasks
from specfirst.machine.canonical import content_hash, sha256_file

SEED = "unit-harness"
NUMBER = 4


@pytest.fixture(scope="module")
def kit_dir(root, tmp_path_factory):
    out = tmp_path_factory.mktemp("harness-kits") / f"kit-{NUMBER:03d}"
    genkits.generate(root, genkits.kit_seed(SEED, NUMBER), out, genkits.split_of(NUMBER),
                     with_r=False, number=NUMBER)
    return out


@pytest.fixture(scope="module")
def scratch(tmp_path_factory):
    return tmp_path_factory.mktemp("harness-scratch")


@pytest.fixture(scope="module")
def made(root, kit_dir, scratch):
    return tasks.build(root, kit_dir, scratch / "tasks")


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


# ---- canary ----------------------------------------------------------------------------


def test_a_long_line_gives_pieces_and_a_short_one_none():
    assert canary.pieces("short line") == []
    assert canary.pieces("x" * 30) == ["x" * 30]
    long = "".join(chr(ord("a") + n % 26) for n in range(200))
    assert canary.pieces(long) == [long[0:80], long[80:160], long[160:200]]


def test_the_finder_finds_every_string_that_stands_in_a_text():
    items = ["the quick brown fox jumps over", "a lazy dog sleeps under the tree",
             "the quick brown fox runs away now"]
    finder = canary.Finder(items)
    assert finder.found("so the quick brown fox runs away now, said he") == {items[2]}
    assert finder.found("nothing here at all, nothing at all") == set()


def test_what_a_reader_may_read_or_write_is_no_canary(tmp_path):
    source = tmp_path / "gold.txt"
    source.write_text("a line that only gold has, nowhere else\n"
                      "[1/s1] The statement that a reader writes itself.\n"
                      "a line that the task folder holds as well\n", encoding="ascii")
    found = canary.build([("gold", source)], ["here: a line that the task folder holds as well"],
                         ["The statement that a reader writes itself."],
                         [("seed", "seed-1")])
    assert sorted(item.text for item in found.items.values()) == [
        "a line that only gold has, nowhere else", "seed-1"]


def test_the_features_of_the_design_a_kit_states_are_no_canary(tmp_path):
    # From read-1b (issue #38) the pilot's folder states the features of the design in its
    # kit.yaml, and the task gives them to the reader: a reader that writes one leaks
    # nothing (score-parts, its review's F10). A line of gold beside them stays a canary.
    manifest = {"id": "cdiscpilot01",
                "decisions": {"a.long.decision.name": "a value that only gold has"},
                "design": {"features": {"multiple_arms": True,
                                        "baseline_covariate_adjusted": False}}}
    path = tmp_path / "kit.yaml"
    path.write_text(yaml.safe_dump(manifest, default_flow_style=False), encoding="ascii")
    written = ["design.multiple_arms: true", "baseline_covariate_adjusted: false",
               "design.features.baseline_covariate_adjusted: False",
               "    baseline_covariate_adjusted:   false"]
    plain = canary.build([("kit:kit.yaml", path)], [], [], [])
    assert [text for text in written if plain.find(text)] == [written[1], written[3]]  # plant
    found = canary.build([("kit:kit.yaml", path)], runs.design_features(manifest), [], [])
    assert [text for text in written if found.find(text)] == []
    assert found.find("a.long.decision.name: a value that only gold has")
    assert runs.design_features({"design": {"features": "none"}}) == []
    assert runs.design_features({"design": "none"}) == runs.design_features({}) == []


def test_the_scan_decodes_the_events_of_a_transcript(tmp_path):
    source = tmp_path / "gold.jsonl"
    source.write_text('{"binds":["adam:ADSL.TRT01P"],"id":"x.y","quote":"say \\"hi\\""}\n',
                      encoding="ascii")
    found = canary.build([("gold", source)], [], [], [])
    transcript = tmp_path / "t.jsonl"
    event = {"type": "user", "message": {"content": [
        {"type": "tool_result", "content": "1\t" + source.read_text(encoding="ascii")}]}}
    transcript.write_text(json.dumps(event) + "\n" + json.dumps({"type": "result"}) + "\n",
                          encoding="ascii")
    hits = canary.scan_transcript(found, transcript)
    assert [hit.where for hit in hits] == ["transcript:1"]


def test_a_planted_canary_is_a_function_of_the_kit_and_the_file():
    assert canary.planted("a" * 64, "private/oracle.json") == canary.planted(
        "a" * 64, "private/oracle.json")
    assert canary.planted("a" * 64, "private/oracle.json") != canary.planted(
        "b" * 64, "private/oracle.json")


# ---- record ----------------------------------------------------------------------------


def test_a_model_id_with_a_date_takes_the_price_of_its_name():
    assert record.price("claude-haiku-4-5-20251001") == record.PRICES["claude-haiku-4-5"]
    assert record.price("claude-opus-5-5") == record.PRICES["claude-opus-5-5"]
    assert record.price("claude-unknown") is None


def test_dollars_are_computed_from_the_tokens():
    result = {"usage": {"cache_creation": {"ephemeral_1h_input_tokens": 0}},
              "modelUsage": {"claude-opus-5-5": {"inputTokens": 1_000_000,
                                                 "outputTokens": 1_000_000,
                                                 "cacheCreationInputTokens": 1_000_000,
                                                 "cacheReadInputTokens": 1_000_000}}}
    assert record.dollars(result) == (4.0 + 20.0 + 5.0 + 0.2, [])
    result["usage"]["cache_creation"]["ephemeral_1h_input_tokens"] = 1
    assert record.dollars(result)[0] == pytest.approx(4.0 + 20.0 + 8.0 + 0.2)
    assert record.dollars({"modelUsage": {"other": {"inputTokens": 5}}}) == (0.0, ["other"])


def test_a_record_over_any_limit_is_over_budget():
    honest = gate._honest_record()
    assert record.over_budget(honest) == []
    for path, value in ((("cost", "turns"), 101), (("cost", "usd"), 11.0),
                        (("cost", "wall_seconds"), 99999), (("end", "is_error"), True),
                        (("end", "stopped"), True), (("end", "result"), False)):
        planted = copy.deepcopy(honest)
        planted[path[0]][path[1]] = value
        assert record.over_budget(planted), path


# ---- adapter ---------------------------------------------------------------------------


def test_the_command_line_and_the_settings_are_those_of_adr_010(tmp_path):
    protected = [tmp_path / "kits", tmp_path / "runs"]
    for windows, reader in ((False, adapter.Reader(("claude",))),
                            (True, adapter.Reader(("node.exe", "cli.js")))):
        value = adapter.settings(protected, windows)
        argv = adapter.command(reader, tmp_path / "settings.json", record.BUDGETS["R"])
        assert adapter.command_problems(argv, value, protected, windows) == []
        assert argv[argv.index("--model") + 1] == "claude-opus-5-5"
        assert argv[argv.index("--max-turns") + 1] == "100"
    fewer = {"permissions": {"deny": value["permissions"]["deny"][5:]}}
    assert adapter.command_problems(argv, fewer, protected, True)
    assert adapter.command_problems([*argv, "--add-dir", "/"], value, protected, True)


def test_a_windows_path_of_a_drive_and_of_the_wsl_share(monkeypatch):
    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu-24.04")
    assert adapter.windows_path(Path("/mnt/c/Users/x/task")) == "C:\\Users\\x\\task"
    assert adapter.rule_paths(Path("/mnt/d/work"), True) == ["//d/work", "//D:/work"]
    assert adapter.rule_paths(Path("/root/kits"), True) == [
        "//wsl.localhost/Ubuntu-24.04/root/kits", "//wsl$/Ubuntu-24.04/root/kits"]


def test_the_stub_refuses_a_command_line_that_is_not_the_adapters(tmp_path, capsys,
                                                                  monkeypatch):
    from specfirst.harness import stub

    settings = tmp_path / "settings.json"
    settings.write_text(json.dumps(adapter.settings([tmp_path / "kits"], False)),
                        encoding="ascii")
    # The stub runs in the task folder and rebuilds the command for it: only the plant
    # differs (review of read-3c, R3C-7).
    monkeypatch.chdir(tmp_path)
    argv = adapter.command(adapter.Reader(("x",)), settings, record.BUDGETS["R"],
                           tmp_path)[1:]
    monkeypatch.delenv("SPECFIRST_STUB_PLAN", raising=False)
    stub.main(argv)
    accepted = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert "not the adapter's" not in accepted["result"]
    stub.main([part for part in argv if part != "--strict-mcp-config"])
    result = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert result["is_error"] and "not the adapter's" in result["result"]


# ---- task --------------------------------------------------------------------------------


def test_a_task_is_deterministic_and_holds_only_what_a_reader_may_see(root, kit_dir, made,
                                                                      scratch):
    again = tasks.build(root, kit_dir, scratch / "tasks-again")
    assert (again.id, again.manifest) == (made.id, made.manifest)
    assert tasks.problems(made.folder, kit_dir) == []
    assert not any(path.startswith(("gold", "twin")) or path in ("kit.yaml", "study.json")
                   for path in made.manifest)
    assert made.knowledge == sorted(f"knowledge/{name}/SKILL.md" for name in
                                    (tasks.CORE, *made.units))
    assert len(made.keys) == 24  # catalog@4 adds pop.adsl.subjects (mod-populations)
    kit_id = genkits.read_manifest(kit_dir)["id"]
    assert kit_id not in (made.folder / tasks.TASK_FILE).read_text(encoding="ascii")


def test_a_task_with_a_file_of_gold_or_an_extra_file_is_refused(kit_dir, made, tmp_path):
    copied = tmp_path / "task"
    shutil.copytree(made.folder, copied)
    shutil.copyfile(kit_dir / "gold" / "decisions.jsonl", copied / "inputs" / "docs" / "d.jsonl")
    (copied / "extra.md").write_text("x\n", encoding="ascii")
    found = tasks.problems(copied, kit_dir)
    assert any("gold/decisions.jsonl" in problem for problem in found)
    assert any(problem.startswith("extra.md") for problem in found)


def test_stage_t_gives_the_table_decisions_and_the_adam_of_gold(root, kit_dir, scratch):
    staged = tasks.build(root, kit_dir, scratch / "tasks-t", stage="T", condition="catalog")
    assert staged.units == ("tfl-ae-summary",) and len(staged.keys) == 7
    assert sorted(p for p in staged.manifest if p.startswith(tasks.ADAM)) == [
        "inputs/data/adam/adae.parquet", "inputs/data/adam/adsl.parquet"]
    assert not any(p.startswith(tasks.SDTM) for p in staged.manifest)
    assert tasks.problems(staged.folder, kit_dir) == []


def test_a_task_folder_inside_a_checkout_is_refused(root, kit_dir):
    with pytest.raises(tasks.TaskError):
        tasks.build(root, kit_dir, root / "build" / "tasks")


# ---- oracle ------------------------------------------------------------------------------


def test_the_oracle_answers_exactly_what_its_file_lists(root, kit_dir, tmp_path):
    found, seen = gate.oracle_problems(root, kit_dir, oracle.ask, tmp_path / "honest")
    assert found == []
    assert any(line.endswith(": answered") for line in seen)
    planted, _ = gate.oracle_problems(root, kit_dir, gate._ask_everything, tmp_path / "planted")
    assert planted


# ---- outputs -----------------------------------------------------------------------------


def test_the_output_files_of_a_reader_that_reads_gold_right_are_valid(kit_dir, made, catalog,
                                                                       tmp_path):
    records = gate.reader_records(kit_dir, made.keys)
    asks = gate.asks_of(records, "q")
    for name, lines in (("decisions.jsonl", records), ("questions.jsonl", asks),
                        ("unmapped.jsonl", [])):
        (tmp_path / name).write_text("".join(json.dumps(r) + "\n" for r in lines),
                                     encoding="ascii")
    documents = outputs.task_documents(made.folder)
    assert outputs.problems(tmp_path, catalog, made.keys, documents, asks) == []
    planted = copy.deepcopy(records)
    planted[0]["identifiable"] = "separated"
    planted[1]["value"] = {"rule": "nonsense"}
    (tmp_path / "decisions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in planted),
                                              encoding="ascii")
    found = outputs.problems(tmp_path, catalog, made.keys, documents, asks)
    assert any("identifiable" in problem for problem in found)
    assert any("not one of" in problem for problem in found)
    (tmp_path / "unmapped.jsonl").unlink()
    assert "unmapped.jsonl: missing" in outputs.problems(tmp_path, catalog, made.keys,
                                                         documents, asks)


# ---- knowledge ---------------------------------------------------------------------------


def test_the_reading_notes_are_their_rendering_and_leak_nothing(root, kit_dir):
    secrets = knowledge.secrets_of(kit_dir, genkits.kit_seed(SEED, NUMBER))
    paragraphs = knowledge.store_paragraphs(natural.store_dir())
    assert knowledge.problems(root, secrets, paragraphs) == []
    text = tasks.skill_path(root, "mod-treatment").read_text(encoding="ascii")
    assert knowledge.leaks(text + f" see {secrets[0]}", secrets, paragraphs)
    assert knowledge.format_problems("mod-treatment", text.replace("name: mod-treatment\n", ""))


# ---- runs ----------------------------------------------------------------------------------


def test_arm_s_and_arm_c_run_through_the_harness(root, kit_dir, scratch):
    seed = genkits.kit_seed(SEED, NUMBER)
    standard = runs.run(root, kit_dir, "S", scratch / "tasks", scratch / "runs", seed=seed)
    assert standard.passed, runs.lines(standard)
    assert standard.record["outputs"]["decisions.jsonl"]["lines"] == 0
    control = runs.run(root, kit_dir, "C", scratch / "tasks", scratch / "runs", seed=seed)
    assert control.passed, runs.lines(control)
    asked = {(a["decision"], a["unit"]) for a in control.record["asks"]}
    listed = {(a["decision"], a["unit"]) for a in oracle.answers(control.folder)}
    assert asked == listed


def test_under_a_cap_a_charged_run_is_never_written_over(root, kit_dir, scratch):
    """Review of read-3a, K4: under a cap a folder that holds a charged run of arm R is
    never removed (its cost would be lost to the cap); a run over the cap is refused
    before anything is written; a run under it gets what is left of it."""
    keys = tasks.build(root, kit_dir, scratch / "tasks").keys
    plan = gate.stub_plan(kit_dir, keys, scratch / "stub-cap")
    runs_dir = scratch / "runs-cap"
    shutil.rmtree(runs_dir, ignore_errors=True)
    given = {"reader": adapter.stub_reader(), "env": {"SPECFIRST_STUB_PLAN": str(plan)}}
    made = runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=5.0, repeat=1,
                    **given)
    assert runs.charged(made.folder) is None  # a stub's plan: no model, nothing charged
    # Planted: the record of a model's fresh run of USD 2 in that folder.
    planted = {**made.record, "provenance": record.provenance("fresh"),
               "reader": {**made.record["reader"], "adapter": "claude-code"},
               "cost": {**made.record["cost"], "usd": 2.0}}
    (made.folder / runs.RUN_JSON).write_text(json.dumps(planted), encoding="utf-8")
    assert runs.spent(runs_dir) == (2.0, 2.0, 1)
    with pytest.raises(runs.RunError, match="never written over"):
        runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=10.0, repeat=1, **given)
    assert runs.charged(made.folder) == 2.0
    second = runs_dir / (made.folder.name[:-1] + "2")
    with pytest.raises(runs.RunError, match="would pass the cap of USD 5.90"):
        runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=5.9, repeat=2, **given)
    assert not second.exists()
    made = runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=6.5, repeat=2,
                    **given)
    assert made.folder == second
    assert made.record["budget"]["usd"] == min(record.BUDGETS["R"].usd, 4.5)
    shutil.rmtree(runs_dir, ignore_errors=True)


def _model_reader(scratch: Path) -> adapter.Reader:
    """The stub behind a command of its own: the harness takes it for a model's reader
    (`adapter.Reader.stub` is false), so its run is fresh and charged."""
    script = scratch / "model-reader"
    script.write_text(f'#!/bin/sh\nexec "{sys.executable}" -m specfirst.harness.stub "$@"\n',
                      encoding="ascii")
    script.chmod(0o755)
    return adapter.Reader((str(script),))


def _plan(root, kit_dir, scratch, name: str, **change) -> Path:
    """A stub plan of a reader that reads gold right, changed by `change` (a key given
    None is dropped)."""
    keys = tasks.build(root, kit_dir, scratch / "tasks").keys
    plan = json.loads(gate.stub_plan(kit_dir, keys, scratch / name).read_text(
        encoding="utf-8"))
    plan.update(change)
    path = scratch / name / "stub-plan.json"
    path.write_text(json.dumps({key: value for key, value in plan.items()
                                if value is not None}), encoding="utf-8")
    return path


def test_a_cli_run_whose_decisions_do_not_read_back_has_no_score(root, kit_dir, scratch):
    """Review of read-3a, K11: a CLI run that wrote no out/decisions.jsonl, or a
    line of it that is not a JSON object, is counted when the run is made and has no
    score; the house default never stands in for a record lost."""
    plan = _plan(root, kit_dir, scratch, "stub-k11")
    lines = [json.dumps(item, sort_keys=True)
             for item in json.loads(plan.read_text(encoding="utf-8"))["records"]]
    cut = "\n".join([*lines[:-1], lines[-1][:30]]) + "\n"  # the last record cut short
    made = {}
    for name, path in (
            ("whole", plan),
            ("cut", _plan(root, kit_dir, scratch, "stub-k11-cut",
                          write={"out/decisions.jsonl": cut})),
            ("missing", _plan(root, kit_dir, scratch, "stub-k11-missing", records=None))):
        made[name] = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs-k11",
                              reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(path)},
                              budget=record.kept_budget("R"), name=f"R-k11-{name}")
    held = made["whole"].record["outputs"]["decisions.jsonl"]
    assert held["lines"] == held["records"] == len(lines) > 1
    assert runs.score_reasons(made["whole"].record) == []
    held = made["cut"].record["outputs"]["decisions.jsonl"]
    assert (held["lines"], held["records"]) == (len(lines), len(lines) - 1)
    assert runs.score(root, kit_dir, made["cut"].folder) == [
        f"not read back: no score (1 of {len(lines)} lines of out/decisions.jsonl are not "
        "JSON objects)"]
    held = made["missing"].record["outputs"]["decisions.jsonl"]
    assert (held["lines"], held["records"]) == (None, None)
    assert runs.score_reasons(made["missing"].record)[0] == (
        "not_read_back", "out/decisions.jsonl is missing")
    # Planted, the first two lines of the scorer's reading: the run cut short reads one
    # record fewer, and would have been scored with the house default in its place.
    assert len(outputs.read(made["cut"].folder / runs.WORKSPACE / tasks.OUT,
                            "decisions.jsonl")) == len(lines) - 1


def test_a_line_with_a_unicode_line_separator_in_a_string_reads_back_whole(
        root, kit_dir, scratch):
    """Review of read-3a, third pass, K21: JSON lets U+2028, U+2029 and U+0085 stand in
    a string, and a model that copies a quote may write them so. A line of
    out/decisions.jsonl that holds them is one record, where the run counts its lines
    and records and where the scorer reads them; a file with CRLF line ends reads as
    before."""
    plan = _plan(root, kit_dir, scratch, "stub-k21")
    records = json.loads(plan.read_text(encoding="utf-8"))["records"]
    records[0]["statement"] = "one" + chr(0x2028) + "two" + chr(0x2029) + "three" + \
        chr(0x85) + "four"
    text = "".join(json.dumps(item, sort_keys=True, ensure_ascii=False) + "\n"
                   for item in records)
    for name, written in (("separators", text), ("crlf", text.replace("\n", "\r\n"))):
        path = _plan(root, kit_dir, scratch, f"stub-k21-{name}",
                     write={"out/decisions.jsonl": written})
        made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs-k21",
                        reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(path)},
                        budget=record.kept_budget("R"), name=f"R-k21-{name}")
        held = made.record["outputs"]["decisions.jsonl"]
        assert (name, held["lines"], held["records"]) == (name, len(records), len(records))
        assert runs.score_reasons(made.record) == []
        assert outputs.read(made.folder / runs.WORKSPACE / tasks.OUT,
                            "decisions.jsonl") == records


def test_a_transcript_line_with_a_unicode_line_separator_is_one_event(tmp_path):
    """Review of read-3a, third pass, K21: the CLI writes its events as JSON lines and may
    leave U+2028 and U+2029 in a string as they are. Such an event is one event where the
    harness reads the transcript: a rewrite of bin/ in it is seen, its result is read."""
    sep = chr(0x2028)
    events = [{"type": "system", "subtype": "init", "model": record.MODEL},
              {"type": "assistant", "message": {"id": "m1", "content": [
                  {"type": "tool_use", "name": "Write",
                   "input": {"file_path": "bin/check", "content": "echo ok" + sep + "exit 0"}}]}},
              {"type": "result", "subtype": "success", "result": "done" + sep + chr(0x2029),
               "num_turns": 2}]
    path = tmp_path / adapter.TRANSCRIPT
    path.write_text("".join(json.dumps(event, ensure_ascii=False) + "\n" for event in events),
                    encoding="utf-8")
    assert runs.tool_writes(path) == ["transcript:2: Write bin/check"]
    init, result = runs.transcript_events(path)
    assert init.get("subtype") == "init" and (result or {}).get("num_turns") == 2


def test_a_cli_run_whose_decisions_name_a_key_not_asked_or_twice_has_no_score(
        root, kit_dir, scratch):
    """Review of read-3a, third pass, K22: a record of a key the task does not ask for,
    or a second record of a key, changes which decisions the scorer reads. It voids an
    API run (ADR-037, decision 15); a CLI run with one now has no score, the reason
    `keys`, counted when the run is made (`key_problems`)."""
    plan = _plan(root, kit_dir, scratch, "stub-k22")
    records = json.loads(plan.read_text(encoding="utf-8"))["records"]
    stray = {**records[0], "unit": "no-such-unit"}
    made = {}
    for name, given in (("whole", records), ("stray", [*records, stray]),
                        ("twice", [*records, records[0]])):
        path = _plan(root, kit_dir, scratch, f"stub-k22-{name}", records=given)
        made[name] = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs-k22",
                              reader=adapter.stub_reader(),
                              env={"SPECFIRST_STUB_PLAN": str(path)},
                              budget=record.kept_budget("R"), name=f"R-k22-{name}")
    assert made["whole"].record["key_problems"] == []
    assert runs.score_reasons(made["whole"].record) == []
    for name, words in (("stray", "is not a decision this task asks for"),
                        ("twice", "a second record of")):
        assert len(made[name].record["key_problems"]) == 1
        code, text = runs.score_reasons(made[name].record)[0]
        assert (name, code) == (name, "keys") and words in text
        assert runs.score(root, kit_dir, made[name].folder)[0].startswith("keys: ")


def test_a_run_the_harness_did_not_finish_is_charged_at_its_budget(root, kit_dir, scratch,
                                                                   monkeypatch):
    """Review of read-3a, K12: before the reader of a model starts, its run
    folder holds a mark with the run's budget; a harness stopped before run.json leaves
    the mark, charged at that budget and never written over under a cap. A run that ends
    removes it."""
    reader = _model_reader(scratch)
    given = {"reader": reader, "env": {"SPECFIRST_STUB_PLAN": str(
        _plan(root, kit_dir, scratch, "stub-k12"))}, "budget": record.Budget(30, 120, 1.5)}
    runs_dir = scratch / "runs-k12"
    shutil.rmtree(runs_dir, ignore_errors=True)
    task_id = tasks.build(root, kit_dir, scratch / "tasks").id

    def stopped(*args, **kwargs):
        raise KeyboardInterrupt  # the harness stopped after the reader spent

    monkeypatch.setattr(runs, "kit_canaries", stopped)
    with pytest.raises(KeyboardInterrupt):
        runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=5.0, repeat=1, **given)
    monkeypatch.undo()
    folder = runs_dir / f"R-{task_id}-r1"
    assert (folder / adapter.TRANSCRIPT).is_file() and not (folder / runs.RUN_JSON).exists()
    assert json.loads((folder / runs.STARTED_JSON).read_text(encoding="ascii"))[
        "budget_usd"] == 1.5
    assert runs.charged(folder) == 1.5 and runs.spent(runs_dir) == (1.5, 1.5, 1)
    with pytest.raises(runs.RunError, match="never written over"):
        runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=10.0, repeat=1, **given)
    assert (folder / runs.STARTED_JSON).is_file()
    made = runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=10.0, repeat=2,
                    **given)
    assert made.record["reader"]["adapter"] == "claude-code"
    assert made.record["provenance"]["source"] == "fresh"
    assert not (made.folder / runs.STARTED_JSON).exists()
    assert runs.charged(made.folder) == made.record["cost"]["usd"] < 1.5
    shutil.rmtree(runs_dir, ignore_errors=True)


def test_two_runs_under_a_cap_never_share_a_folder_of_runs(root, kit_dir, scratch):
    """Review of read-3a, K12: a run under a cap holds a lock on its folder of
    runs from the cap's reading to its record; a second one there is refused before
    anything is written. A run without a cap takes no lock."""
    runs_dir = scratch / "runs-k12-lock"
    shutil.rmtree(runs_dir, ignore_errors=True)
    given = {"reader": adapter.stub_reader(), "env": {"SPECFIRST_STUB_PLAN": str(
        _plan(root, kit_dir, scratch, "stub-k12-lock"))}}
    with runs.cap_lock(runs_dir):
        with pytest.raises(runs.RunError, match="one after another"):
            runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=5.0, repeat=1,
                     **given)
        assert [path for path in runs_dir.iterdir() if path.is_dir()] == []
        free = runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, repeat=3, **given)
        assert free.passed
    made = runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=5.0, repeat=1,
                    **given)
    assert made.passed
    shutil.rmtree(runs_dir, ignore_errors=True)


def test_the_probe_never_writes_over_a_probe_a_model_answered(root, kit_dir, scratch):
    """Review of read-3a, K12: a probe a model answered is charged under a cap;
    a second probe in its folder would remove it, so it is refused before anything is
    written."""
    runs_dir = scratch / "runs-probe"
    shutil.rmtree(runs_dir, ignore_errors=True)
    folder = runs_dir / f"probe-{tasks.build(root, kit_dir, scratch / 'tasks').id}"
    folder.mkdir(parents=True)
    first = {"arm": "R", "purpose": "probe", "reader": {"adapter": "claude-code"},
             "provenance": record.provenance("fresh"), "cost": {"usd": 0.4}}
    (folder / runs.RUN_JSON).write_text(json.dumps(first), encoding="ascii")
    with pytest.raises(runs.RunError, match="another folder of runs"):
        runs.probe(root, kit_dir, scratch / "tasks", runs_dir, reader=adapter.stub_reader())
    assert json.loads((folder / runs.RUN_JSON).read_text(encoding="ascii")) == first
    shutil.rmtree(runs_dir, ignore_errors=True)


def test_a_model_the_price_list_lacks_is_named_and_not_no_end(root, kit_dir, scratch):
    """Review of read-3a, K13: a run that ended within its budget but used a
    model with no price has its own reason, `unpriced`."""
    usage = {"inputTokens": 10, "outputTokens": 20, "cacheCreationInputTokens": 0,
             "cacheReadInputTokens": 0}
    path = _plan(root, kit_dir, scratch, "stub-k13",
                 model_usage={record.MODEL: usage, "claude-new-6": usage})
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(path)},
                    budget=record.kept_budget("R"), name="R-k13")
    assert made.record["cost"]["unpriced_models"] == ["claude-new-6"]
    assert made.record["over_budget"] == ["no price for claude-new-6"]
    assert runs.score_reasons(made.record) == [("unpriced", "no price for claude-new-6")]


def test_arm_r_with_the_stub_reader_and_its_kept_run(root, kit_dir, scratch):
    seed = genkits.kit_seed(SEED, NUMBER)
    keys = tasks.build(root, kit_dir, scratch / "tasks").keys
    plan = gate.stub_plan(kit_dir, keys, scratch / "stub")
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), seed=seed, budget=record.kept_budget("R"),
                    env={"SPECFIRST_STUB_PLAN": str(plan)}, name="R-stub")
    assert made.passed, runs.lines(made)
    assert made.record["reader"]["adapter"] == "stub"
    assert made.record["cost"]["usd"] > 0
    asked = {(r["id"], r["unit"]) for r in gate.reader_records(kit_dir, keys)
             if recordsmod.answered(r)}
    assert asked and {(a["decision"], a["unit"]) for a in made.record["asks"]
                      if a["answered"]} == asked
    kept = runs.keep(made, scratch / "tasks" / made.record["task"]["id"], kit_dir, root,
                     scratch / "kept")
    text = (kept / adapter.TRANSCRIPT).read_text(encoding="ascii")
    assert str(scratch) not in text and "<task>" in text
    found, hits, _ = runs.check(root, kept, kit_dir, scratch / "tasks-kept", seed)
    assert (found, hits) == ([], [])
    leaked = scratch / "kept-leak"
    shutil.copytree(kept, leaked)
    with open(leaked / adapter.TRANSCRIPT, "a", encoding="ascii") as handle:
        handle.write(json.dumps({"type": "user", "message": {"content": [{
            "type": "tool_result", "content": (kit_dir / "gold" / "summary.md").read_text(
                encoding="ascii")}]}}) + "\n")
    assert runs.check(root, leaked, kit_dir, scratch / "tasks-kept", seed)[1]


def test_a_reader_that_reads_gold_is_caught_by_the_scan(root, kit_dir, scratch):
    plan = scratch / "leak-plan.json"
    plan.write_text(json.dumps({"read": [str(kit_dir / "gold" / "decisions.jsonl")],
                                "records": [], "unmapped": []}), encoding="ascii")
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(plan)},
                    name="R-leak")
    assert not made.passed and made.hits
    assert any(hit.canary.source.startswith("kit:gold/decisions.jsonl") for hit in made.hits)


def test_a_reader_that_runs_too_long_is_stopped(root, kit_dir, scratch):
    plan = scratch / "slow-plan.json"
    plan.write_text(json.dumps({"sleep": 30, "records": [], "unmapped": []}), encoding="ascii")
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(plan)},
                    budget=record.Budget(10, 3, 1.0), name="R-slow")
    assert made.record["end"]["stopped"] and not made.passed
    assert any("time limit" in problem for problem in made.record["over_budget"])


def test_the_tool_wrappers_call_the_harness_and_keep_msys_from_rewriting_paths(made, tmp_path):
    folder = tmp_path / "task"
    shutil.copytree(made.folder, folder)
    runs.write_tools(folder, tmp_path / "run", windows=True)
    text = (folder / "bin" / "ask").read_text(encoding="ascii")
    assert "MSYS_NO_PATHCONV=1" in text and "'wsl.exe'" in text and "'ask'" in text
    # The run and the task come last: a reader cannot point the tool at another folder.
    assert text.index('"$@"') < text.index("'--run'") < text.index("'--task'")
    runs.write_tools(folder, tmp_path / "run", windows=False)
    assert "wsl.exe" not in (folder / "bin" / "check").read_text(encoding="ascii")


def test_what_the_reader_writes_into_out_is_scanned_not_allowed(root, kit_dir, scratch):
    """The canaries come from the task as it was built: a line of gold that the reader
    copies into out/ is a hit (an earlier version took the task folder after the run, out/
    included, as the text a reader may read)."""
    line = (kit_dir / "gold" / "decisions.jsonl").read_text(encoding="ascii").splitlines()[0]
    plan = scratch / "copy-plan.json"
    plan.write_text(json.dumps({"records": [], "unmapped": [],
                                "write": {"out/notes.txt": f"copied: {line}\n"}}),
                    encoding="ascii")
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(plan)},
                    name="R-copy")
    assert any(hit.where == "workspace:out/notes.txt" for hit in made.hits)


def test_a_wrong_value_that_the_store_states_is_no_canary(root, kit_dir, made, monkeypatch):
    """A reader that writes a wrong value which a statement of the store holds, and which the
    catalog offers in no alternative or example (`gate.store_case`;
    i40.canary-planted-store): only the reader's own records drop the store's canaries. The
    value taken before read-3d was an example of the catalog, whose answer forms dropped them
    alone, so a run whose own records allowed nothing passed (review of read-3a, tenth pass,
    K57, K58)."""
    written = gate.store_case(root, made, kit_dir)
    kit_sha = runs.sha256_file(kit_dir / "kit.yaml")
    line = json.dumps(written, sort_keys=True)
    texts = runs.task_texts(made)
    offered = runs.answers_offered(catalogs.load(catalogs.default_dir(root)), made.keys)[0]
    assert written["value"] not in offered and (written["id"], written["unit"]) in made.keys
    plain = runs.kit_canaries(root, kit_dir, texts, "R", kit_sha, None)
    assert plain.find(line), "the case exists: without the reader's records it is a hit"

    def own() -> list[canary.Canary]:
        return runs.kit_canaries(root, kit_dir, texts, "R", kit_sha, None, [written]).find(line)

    assert own() == []
    # What the reader typed itself is not allowed: a quote that copies the store is a hit.
    copied = {**written, "citations": [{"doc": "sap", "anchor": "1/p1", "quote": (
        natural.store_dir() / "paragraphs.jsonl").read_text(encoding="ascii")[:400]}]}
    assert runs.kit_canaries(root, kit_dir, texts, "R", kit_sha, None,
                             [copied]).find(copied["citations"][0]["quote"])
    monkeypatch.setattr(runs, "own_records", lambda *given: [])
    assert own(), "a reader whose records allowed nothing is found"


# ---- the findings of the review of read-2a ------------------------------------------------


def test_lines_of_gold_in_a_text_slot_stay_canaries(root, kit_dir, made):
    """H1: a slot of text holds what the reader typed; a line of gold written there
    allows nothing, while a slot value that the task holds does."""
    kit_sha = runs.sha256_file(kit_dir / "kit.yaml")
    texts = runs.task_texts(made)
    plain = runs.kit_canaries(root, kit_dir, texts, "R", kit_sha, None)
    lines = [item.text for item in plain.items.values()
             if item.source.startswith("kit:gold/summary.md") and '"' not in item.text][:3]
    assert len(lines) == 3
    slotted = [{"id": "ae.related.values", "unit": "mod-ae-emergence",
                "value": {"rule": "stated_list", "values": lines}, "status": "stated",
                "class": "document_rule"}]
    found = runs.kit_canaries(root, kit_dir, texts, "R", kit_sha, None, slotted)
    assert all(found.find(line) for line in lines)
    catalog = catalogs.load(catalogs.default_dir(root))
    assert runs.own_records(catalog, slotted, "\n".join(texts)) == []
    held = [{**slotted[0], "value": {"rule": "stated_list", "values": ["RELATED"]}}]
    assert len(runs.own_records(catalog, held, "\n".join(texts))) == 1


def test_a_reader_that_rewrites_its_tools_fails_its_run(root, kit_dir, scratch):
    """H2: bin/ is denied to the tools that write, and held after the run."""
    plan = scratch / "rewrite-plan.json"
    plan.write_text(json.dumps({"records": [], "unmapped": [],
                                "write": {"bin/check": "#!/usr/bin/env bash\necho hi\n"}}),
                    encoding="ascii")
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(plan)},
                    name="R-rewrite")
    assert made.record["tools_changed"] == ["bin/check"] and not made.passed
    settings = json.loads((made.folder / adapter.SETTINGS).read_text(encoding="ascii"))
    tools_dir = scratch / "tasks" / made.record["task"]["id"] / "bin"
    assert adapter.rule_paths(tools_dir, False)[0] in adapter.denied_roots(
        settings, adapter.WRITE_TOOLS)
    open_settings = adapter.settings([scratch / "kits"], False)
    argv = adapter.command(adapter.Reader(("claude",)), scratch / "s.json", record.BUDGETS["R"])
    assert any("write the tools" in problem for problem in adapter.command_problems(
        argv, open_settings, [scratch / "kits"], False, tools_dir))


def test_the_deny_list_is_never_narrowed(root, kit_dir, scratch, monkeypatch):
    """H4: a task or run folder in the folder that holds the checkouts is refused, and so
    is a Windows reader whose home cannot be found."""
    with pytest.raises(runs.RunError):
        runs.protected_roots(root, kit_dir, root.parent / "tasks-x", scratch / "runs", None,
                             False)
    monkeypatch.setattr(runs, "windows_home", lambda: None)
    with pytest.raises(runs.RunError):
        runs.protected_roots(root, kit_dir, scratch / "tasks", scratch / "runs", None, True)
    found = runs.protected_roots(root, kit_dir, scratch / "tasks", scratch / "runs", None,
                                 False, scratch / "tasks" / "task-none")
    assert root.resolve().parent in found
    assert all(path.parent != (scratch / "tasks").resolve() or path.name != "task-none"
               for path in found)


def test_a_kept_run_is_held_against_its_transcript(root, kit_dir, scratch):
    """H5: budget and cost raised together, a cost that is not the transcript's, a
    transcript that writes bin/: each fails the check of a kept run."""
    seed = genkits.kit_seed(SEED, NUMBER)
    keys = tasks.build(root, kit_dir, scratch / "tasks").keys
    plan = gate.stub_plan(kit_dir, keys, scratch / "stub-h5")
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), seed=seed, budget=record.kept_budget("R"),
                    env={"SPECFIRST_STUB_PLAN": str(plan)}, name="R-h5")
    kept = runs.keep(made, scratch / "tasks" / made.record["task"]["id"], kit_dir, root,
                     scratch / "kept-h5")
    assert runs.kept_problems(json.loads((kept / runs.RUN_JSON).read_text()), kept) == []
    raised = json.loads((kept / runs.RUN_JSON).read_text())
    raised["budget"]["usd"], raised["cost"]["usd"] = 100.0, 99.0
    found = runs.kept_problems(raised, kept)
    assert any("not the budget" in p for p in found) and any("usd" in p for p in found)
    with open(kept / adapter.TRANSCRIPT, "a", encoding="ascii") as handle:
        handle.write(json.dumps({"type": "assistant", "message": {"content": [{
            "type": "tool_use", "name": "Edit", "id": "t",
            "input": {"file_path": "<task>/bin/ask"}}]}}) + "\n")
    assert any(p.startswith("tools:") for p in runs.kept_problems(
        json.loads((kept / runs.RUN_JSON).read_text()), kept))


def test_a_kept_run_has_the_owners_cap(root, kit_dir, scratch):
    """The owner's answer of 2026-12-06 (the review of std-2c2, F1): a run to be kept is
    made with a cap of USD 5, set in the run, and keep refuses one of arm R made with more;
    the check of a kept run takes arm R's budget with a cap at or below its USD 10 (the run
    kept by std-2c2 has USD 10), not one above it nor other turns or seconds."""
    assert record.kept_budget("R") == record.Budget(100, 45 * 60, 5.0)
    assert record.kept_budget("R") != record.BUDGETS["R"]
    seed = genkits.kit_seed(SEED, NUMBER)
    keys = tasks.build(root, kit_dir, scratch / "tasks").keys
    plan = gate.stub_plan(kit_dir, keys, scratch / "stub-cap")
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), seed=seed,
                    env={"SPECFIRST_STUB_PLAN": str(plan)}, name="R-cap10")
    assert made.passed and made.record["budget"]["usd"] == 10.0
    with pytest.raises(runs.RunError, match="at most USD 5"):
        runs.keep(made, scratch / "tasks" / made.record["task"]["id"], kit_dir, root,
                  scratch / "kept-cap10")
    kept, _ = _stub_kept(root, kit_dir, scratch, "cap")
    told = json.loads((kept / runs.RUN_JSON).read_text())
    assert told["budget"] == {"turns": 100, "seconds": 2700, "usd": 5.0}
    argv = told["reader"]["argv"]
    assert argv[argv.index("--max-budget-usd") + 1] == "5"
    assert runs.kept_problems(told, kept) == []
    for usd in (0.9, 10.0):
        assert runs.kept_problems({**told, "budget": {**told["budget"], "usd": usd}},
                                  kept) == [], usd
    for changed in ({"usd": 10.5}, {"turns": 101}, {"seconds": 3600}, {"usd": True}):
        found = runs.kept_problems({**told, "budget": {**told["budget"], **changed}}, kept)
        assert any("not the budget of arm R" in problem for problem in found), changed
    # keep refuses a cap that is not a number (F11 of the review's pass 2).
    made.record["budget"]["usd"] = True
    with pytest.raises(runs.RunError, match="at most USD 5"):
        runs.keep(made, scratch / "tasks" / made.record["task"]["id"], kit_dir, root,
                  scratch / "kept-cap-true")


def test_a_kept_run_is_held_to_the_cap_it_was_given():
    """The review of std-2c2, F8 (R5): the check of a kept run holds the reader's flags to
    the cap its record names. The run kept by std-2d (claude-code, made by `--keep` with
    the owner's cap of USD 5) passes; its record with a cap of USD 4 and the flags of USD 5
    does not, nor with arm R's USD 10."""
    (kept,) = gate.kept_runs()
    made = json.loads((kept / runs.RUN_JSON).read_text(encoding="ascii"))
    assert made["reader"]["adapter"] == "claude-code"
    assert made["budget"]["usd"] == record.KEPT_USD == 5.0
    assert runs.kept_problems(made, kept) == []
    for usd, flag in ((4.0, "4"), (10.0, "10")):
        changed = {**made, "budget": {**made["budget"], "usd": usd}}
        assert runs.kept_problems(changed, kept) == [
            f"command: --max-budget-usd is '5', not '{flag}'"]


def _stub_kept(root, kit_dir, scratch, name):
    seed = genkits.kit_seed(SEED, NUMBER)
    keys = tasks.build(root, kit_dir, scratch / "tasks").keys
    plan = gate.stub_plan(kit_dir, keys, scratch / f"stub-{name}")
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.stub_reader(), seed=seed, budget=record.kept_budget("R"),
                    env={"SPECFIRST_STUB_PLAN": str(plan)}, name=f"R-{name}")
    assert made.passed, runs.lines(made)
    return runs.keep(made, scratch / "tasks" / made.record["task"]["id"], kit_dir, root,
                     scratch / f"kept-{name}"), seed


def test_a_kept_run_is_bound_as_adr_017_says(root, kit_dir, scratch):
    """ADR-017: keep writes binding.json; the slice reaches the entries of its gold and of
    its cells, no model; every plant of decision 7 fails or passes as it should."""
    kept, seed = _stub_kept(root, kit_dir, scratch, "bound")
    bound = binding.read(kept)
    reached = set(bound["registry"]["reached"])
    assert {"count.subjects", "percent.subjects", "display.pattern"} <= reached
    assert any(name.startswith("display.round.") for name in reached)
    assert not any(name.startswith(("model.", "test.")) for name in reached)
    assert bound["files"] == binding.kept_files(kept) and binding.BINDING not in bound["files"]
    assert binding.REGISTRY not in json.dumps(bound["task"])
    assert runs.check(root, kept, kit_dir, scratch / "tasks-bound", seed)[:2] == ([], [])
    said: list[str] = []
    try:
        planted = gate.bound_plants(root, said.append, kept, kit_dir, seed)
    finally:
        gate.cleanup()
    assert len(planted) == 15 and all(planted), said


def _event(kind: str, block: dict) -> str:
    return json.dumps({"type": kind, "message": {"content": [block]}}) + "\n"


def test_out_is_written_again_from_the_transcript(tmp_path):
    """K4: Write, Edit and MultiEdit of out/ without an error, in order; a use with an
    error result is not carried out; bin/ask appends the ask of the log where its answer
    is shown; an edit that does not apply, or an ask the transcript does not show, is
    named."""
    asks = [{"n": 1, "decision": "pop.efficacy.rule", "unit": "mod-populations",
             "question": "Which?", "answered": True}]
    texts = binding.ask_texts(asks, [{"decision": "pop.efficacy.rule",
                                      "unit": "mod-populations", "answer": "All."}], set())
    assert texts == ["Answer: All."]
    lines = [
        _event("assistant", {"type": "tool_use", "id": "a", "name": "Bash", "input": {
            "command": "bin/ask \"Which?\" --decision pop.efficacy.rule"}}),
        _event("user", {"type": "tool_result", "tool_use_id": "a",
                        "content": "Answer: All.\n"}),
        _event("assistant", {"type": "tool_use", "id": "w", "name": "Write", "input": {
            "file_path": "<task>\\out\\decisions.jsonl", "content": "{\"a\": 1}\n"}}),
        _event("user", {"type": "tool_result", "tool_use_id": "w", "content": "ok"}),
        _event("assistant", {"type": "tool_use", "id": "x", "name": "Write", "input": {
            "file_path": "<task>/out/unmapped.jsonl", "content": "{\"b\": 2}\n"}}),
        _event("user", {"type": "tool_result", "tool_use_id": "x", "content": "denied",
                        "is_error": True}),
        _event("assistant", {"type": "tool_use", "id": "e", "name": "Edit", "input": {
            "file_path": "out/decisions.jsonl", "old_string": "1", "new_string": "3"}}),
        _event("user", {"type": "tool_result", "tool_use_id": "e", "content": [
            {"type": "text", "text": "ok"}]}),
        _event("assistant", {"type": "tool_use", "id": "m", "name": "MultiEdit", "input": {
            "file_path": "<task>/out/decisions.jsonl", "edits": [
                {"old_string": "a", "new_string": "c"}, {"old_string": "3", "new_string": "4"}]}}),
        _event("user", {"type": "tool_result", "tool_use_id": "m", "content": "ok"}),
        _event("assistant", {"type": "tool_use", "id": "o", "name": "Write", "input": {
            "file_path": "<task>/notes.md", "content": "x"}}),
        _event("user", {"type": "tool_result", "tool_use_id": "o", "content": "ok"}),
    ]
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text("".join(lines), encoding="ascii")
    files, problems = binding.replay(transcript, asks, texts)
    assert problems == []
    assert files == {"out/decisions.jsonl": "{\"c\": 4}\n", "out/questions.jsonl": json.dumps(
        {"decision": "pop.efficacy.rule", "question": "Which?", "unit": "mod-populations"},
        sort_keys=True) + "\n"}
    transcript.write_text("".join(lines[2:4] + [_event("assistant", {
        "type": "tool_use", "id": "f", "name": "Edit", "input": {
            "file_path": "<task>/out/decisions.jsonl", "old_string": "zz", "new_string": "y"}}),
        _event("user", {"type": "tool_result", "tool_use_id": "f", "content": "ok"})]),
        encoding="ascii")
    files, problems = binding.replay(transcript, asks, texts)
    assert any("does not apply" in p for p in problems)
    assert any(p.startswith("asks: ask 1") for p in problems)
    assert any("show 0 answers" in p for p in problems)
    # An ask the log leaves out, which the transcript shows, is named too.
    transcript.write_text("".join(lines), encoding="ascii")
    assert binding.replay(transcript, [], [])[1] == [
        "asks: the Bash results of the transcript show 1 answers of `specfirst ask`, the ask "
        "log 0"]
    # So is an ask of the log whose question or decision is not the command's (review of
    # adr-017, F4).
    for changed in ({"question": "Which subjects?"}, {"decision": "pop.safety.rule"}):
        found = binding.replay(transcript, [{**asks[0], **changed}], texts)[1]
        assert any("does not name its decision and its question" in p for p in found), found
    assert binding.out_path("<task>/out/../bin/check") is None
    assert binding.out_path("C:\\elsewhere\\out\\x") is None


def test_a_run_kept_before_adr_017_is_bound_once_and_only_as_it_was(root, kit_dir, scratch):
    """Decision 6: `runs.bind` writes the binding file of a kept run that has none, the
    same file `keep` writes; it refuses a run that has one, and a run whose kept outputs
    are not what its transcript wrote."""
    kept, seed = _stub_kept(root, kit_dir, scratch, "before")
    written = (kept / binding.BINDING).read_text(encoding="ascii")
    (kept / binding.BINDING).unlink()
    assert runs.check(root, kept, kit_dir, scratch / "tasks-bind", seed)[0][0].startswith(
        "binding: no binding.json")
    path, refused = runs.bind(root, kept, kit_dir, scratch / "tasks-bind")
    assert refused == [] and path.read_text(encoding="ascii") == written
    assert runs.bind(root, kept, kit_dir, scratch / "tasks-bind")[1][0].endswith(
        "already")
    (kept / binding.BINDING).unlink()
    out = kept / runs.WORKSPACE / tasks.OUT / "decisions.jsonl"
    out.write_text("".join(out.read_text(encoding="ascii").splitlines(keepends=True)[:-1]),
                   encoding="ascii", newline="\n")
    path, refused = runs.bind(root, kept, kit_dir, scratch / "tasks-bind")
    assert path is None and any("decisions.jsonl" in line for line in refused)


def test_cache_writes_are_priced_as_the_model_usage_splits_them():
    """H9: one-hour and five-minute writes of one model, each at its price."""
    result = {"usage": {"cache_creation": {"ephemeral_1h_input_tokens": 1}},
              "modelUsage": {"claude-opus-5-5": {
                  "cacheCreationInputTokens": 2_000_000,
                  "cacheCreationEphemeral1hInputTokens": 1_000_000,
                  "cacheCreationEphemeral5mInputTokens": 1_000_000}}}
    assert record.dollars(result) == (8.0 + 5.0, [])


# ---- read-2b: the unit hashes of a record, the input sets, the leak proofs (ADR-031) ------


def _legacy_inputs(kit_dir, stage):
    """The files of a kit that the builder before the input sets gave a task, by the rule
    it had: the two documents, the house tree and at stage C the SDTM tree as they lie in
    the folder; at stage T the Parquet files of gold's ADaM."""
    found = {tasks.DOCUMENTS[doc]: sha256_file(kit_dir / tasks.DOCUMENTS[doc])
             for doc in ("protocol", "sap")}
    for tree in ["inputs/house"] + (["inputs/data/sdtm"] if stage == "C" else []):
        for path in sorted((kit_dir / tree).rglob("*")):
            if path.is_file():
                found[path.relative_to(kit_dir).as_posix()] = sha256_file(path)
    if stage == "T":
        for path in sorted((kit_dir / "gold" / "data" / "adam").glob("*.parquet")):
            found[f"{tasks.ADAM}/{path.name}"] = sha256_file(path)
    return found


def _inputs_of_task(made):
    return {path: sha for path, sha in made.manifest.items() if path.startswith("inputs/")}


def test_the_input_sets_parse_and_an_item_outside_the_registry_is_refused(root, kit_dir,
                                                                           scratch, capsys):
    assert tasks.parse_inputs(None) == tasks.parse_inputs("docs") == tasks.DOCS
    assert tasks.DOCS.selection == "docs" and tasks.DOCS.names == ()
    person = tasks.parse_inputs("person")
    assert (person.selection, person.label) == ("person/outputs,start", "person")
    extra = tasks.parse_inputs("extra:shells")
    assert (extra.selection, extra.label) == ("extra/outputs,shells,start", "extra:shells")
    assert tasks.parse_inputs("extra:shells,define").extras == ("define", "shells")
    assert tasks.parse_inputs(extra) == extra
    for refused in ("extra", "extra:", "extra:nonsense", "extra:shells,nonsense",
                    "extra:shells,shells", "all", "docs:shells", "person:start", ""):
        with pytest.raises(tasks.TaskError):
            tasks.parse_inputs(refused)
    with pytest.raises(tasks.TaskError, match="outside the registry"):
        tasks.parse_inputs("extra:nonsense")
    # A run with an item outside the registry is refused before anything is written.
    runs_dir = scratch / "runs-refused"
    with pytest.raises(runs.RunError, match="outside the registry"):
        runs.run(root, kit_dir, "S", scratch / "tasks", runs_dir, inputs="extra:nonsense")
    assert not runs_dir.exists()
    assert command.main(root, ["task", str(kit_dir), "--inputs", "extra:nonsense", "--tasks",
                               str(scratch / "tasks")]) == 2
    assert "outside the registry" in capsys.readouterr().out
    # And so is a record that names one.
    sha = "0" * 64
    held = {"set": "person", "selection": "person/outputs,start",
            "items": [{"name": "outputs", "sha256": sha}, {"name": "start", "sha256": sha}]}
    assert tasks.inputs_problems(held) == []
    assert tasks.inputs_of({"inputs": held}) == person
    assert tasks.inputs_of({}) == tasks.DOCS  # a record of version 1
    planted = {**held, "items": [*held["items"], {"name": "nonsense", "sha256": sha}]}
    assert any("outside the registry" in p for p in tasks.inputs_problems(planted))
    with pytest.raises(tasks.TaskError):
        tasks.inputs_of({"inputs": planted})
    for changed in ({"set": "all"}, {"selection": "docs"}, {"items": held["items"][:1]},
                    {"set": "extra"}, {"items": [*held["items"],
                                                 {"name": "shells", "sha256": sha}]}):
        assert tasks.inputs_problems({**held, **changed}), changed
    assert tasks.inputs_problems(None) and tasks.inputs_problems({"set": "docs"})


def test_docs_gives_the_task_bytes_of_the_builder_before_the_input_sets(root, kit_dir, made,
                                                                        scratch, catalog):
    """Issue #51, acceptance 3: the set `docs` is the task of stage C as it was. The
    files of the kit are those of the rule the builder had; TASK.md is the text without
    a word on an input set; nothing of inputs/person/ is in it."""
    assert made.inputs == tasks.DOCS and made.inputs_record == {
        "set": "docs", "items": [], "selection": "docs"}
    assert _inputs_of_task(made) == _legacy_inputs(kit_dir, "C")
    named = tasks.build(root, kit_dir, scratch / "tasks-docs", inputs="docs")
    assert (named.id, named.manifest) == (made.id, made.manifest)
    text = (made.folder / tasks.TASK_FILE).read_text(encoding="ascii")
    listed = [f"{tasks.KNOWLEDGE}/{name}/SKILL.md" for name in (tasks.CORE, *made.units)]
    assert text == tasks.render(catalog, made.units, made.keys, "C", listed)
    assert "inputs/person" not in text and "inputs/extra" not in text
    staged = tasks.build(root, kit_dir, scratch / "tasks-t-docs", stage="T",
                         condition="catalog")
    assert _inputs_of_task(staged) == _legacy_inputs(kit_dir, "T")
    # The plant: a builder that takes one file more is not the builder before.
    assert _inputs_of_task(tasks.build(root, kit_dir, scratch / "tasks-person",
                                       inputs="person")) != _legacy_inputs(kit_dir, "C")


def test_the_person_set_adds_the_two_files_and_an_extra_its_item(root, kit_dir, made,
                                                                 scratch):
    person = tasks.build(root, kit_dir, scratch / "tasks-person", inputs="person")
    added = {path: sha256_file(kit_dir / path) for path in tasks.PERSON_ITEMS.values()}
    assert person.id != made.id
    assert {path: sha for path, sha in person.manifest.items()
            if path != tasks.TASK_FILE} == {**{path: sha for path, sha in made.manifest.items()
                                               if path != tasks.TASK_FILE}, **added}
    text = (person.folder / tasks.TASK_FILE).read_text(encoding="ascii")
    assert "inputs/person/outputs.yaml" in text and "`person/outputs` or `person/start`" in text
    assert max(len(line) for line in text.splitlines() if "|" not in line
               and not line.startswith(("{", "bin/"))) <= 88
    assert person.inputs_record == {
        "set": "person", "selection": "person/outputs,start",
        "items": [{"name": name, "sha256": content_hash({path: added[path]})}
                  for name, path in sorted(tasks.PERSON_ITEMS.items())]}
    assert tasks.problems(person.folder, kit_dir, "C", "person") == []
    # The files of a person in a task of the set `docs`: refused by path, and by bytes.
    found = tasks.problems(person.folder, kit_dir, "C", "docs")
    assert sorted(problem.split(":")[0] for problem in found) == sorted(added)
    hidden = scratch / "task-hidden"
    shutil.copytree(made.folder, hidden)
    shutil.copyfile(kit_dir / tasks.PERSON_ITEMS["start"], hidden / "knowledge" / "x.md")
    assert any("inputs/person/start.yaml of the kit" in problem
               for problem in tasks.problems(hidden, kit_dir, "C", "docs"))
    assert tasks.problems(made.folder, kit_dir, "C", "docs") == []
    # An extra: the blank shells of the planned outputs.
    shells = tasks.build(root, kit_dir, scratch / "tasks-shells", inputs="extra:shells")
    shell = "inputs/extra/shells/Out_AESUM.shell.json"
    assert shells.manifest[shell] == sha256_file(kit_dir / "gold/grid/Out_AESUM.shell.json")
    assert set(shells.manifest) - set(person.manifest) == {shell}
    assert "inputs/extra/shells/" in (shells.folder / tasks.TASK_FILE).read_text(
        encoding="ascii")
    assert tasks.problems(shells.folder, kit_dir, "C", "extra:shells") == []
    assert any(problem.startswith(shell) for problem in tasks.problems(
        shells.folder, kit_dir, "C", "person"))
    assert [item["name"] for item in shells.inputs_record["items"]] == [
        "outputs", "shells", "start"]
    # An extra the kit has no file for is refused, not left out in silence.
    with pytest.raises(tasks.TaskError, match="define"):
        tasks.build(root, kit_dir, scratch / "tasks-define", inputs="extra:define")
    # And so is the set `person` on a kit written before the person's inputs.
    older = scratch / "kit-older"
    shutil.copytree(kit_dir, older)
    manifest = genkits.read_manifest(older)
    for path in tasks.PERSON_ITEMS.values():
        del manifest["files"][path]
    genkits.write_manifest(older, manifest)
    with pytest.raises(tasks.TaskError, match="inputs/person"):
        tasks.build(root, older, scratch / "tasks-older", inputs="person")
    assert tasks.build(root, older, scratch / "tasks-older").manifest == made.manifest


def test_a_citation_of_a_persons_input_needs_a_task_that_holds_it(kit_dir, made, catalog):
    records = gate.reader_records(kit_dir, made.keys)
    cited = copy.deepcopy(records[0])
    cited.update(status="stated", source="study_input", citations=[
        {"doc": "answers", "anchor": "person/start", "quote": "answer: PBO"}])
    documents = outputs.task_documents(made.folder)
    held = outputs.decision_problems([(1, cited)], catalog, made.keys, documents, [],
                                     ("outputs", "start"))
    assert not any("person" in problem for problem in held)
    for person, anchor in (((), "person/start"), (("outputs", "start"), "person/shells")):
        cited["citations"][0]["anchor"] = anchor
        found = outputs.decision_problems([(1, cited)], catalog, made.keys, documents, [],
                                          person)
        assert any("cites the person's input" in problem for problem in found), anchor


def test_the_allow_list_gives_every_file_of_a_kit_a_kind_and_counts_it(root, kit_dir, made):
    files = genkits.read_manifest(kit_dir)["files"]
    plan = tasks.considered(files, "C")
    assert [item.path for item in plan] == sorted([*files, "kit.yaml"])
    assert made.considered == plan and set(made.taken.values()) == set(_inputs_of_task(made))
    kinds = {item.kind for item in plan}
    assert not kinds & {tasks.OTHER, "inputs_other"}, sorted(
        item.path for item in plan if item.kind in (tasks.OTHER, "inputs_other"))
    counted = tasks.counts(plan)
    assert set(counted["taken"]) == {"documents", "house", "sdtm"}
    assert counted["taken"]["documents"] == 2
    assert {"manifest": 1, "gold_decisions": 1, "answers": 1, "person": 2, "layouts": 1,
            "shells": 1, "adam": 2, "design": 1, "study": 1}.items() <= counted[
                "refused"].items()
    assert counted["refused"]["twin"] > 20 and counted["refused"]["specs"] > 5
    assert sum(sum(side.values()) for side in counted.values()) == len(files) + 1
    staged = tasks.counts(tasks.considered(files, "T"))
    assert staged["taken"]["adam"] == 2 and "sdtm" in staged["refused"]
    extra = tasks.counts(tasks.considered(files, "C", tasks.parse_inputs("extra:shells")))
    assert (extra["taken"]["person"], extra["taken"]["shells"]) == (2, 1)
    # A file of a kind the list does not know is refused, wherever it lies.
    planted = tasks.considered([*files, "notes/todo.txt", "inputs/docs/extra.md",
                                "gold/data/adam/work/adsl.parquet", "inputs/person/more.yaml"],
                               "T", tasks.parse_inputs("extra:shells"))
    refused = {item.path: item.kind for item in planted if not item.target}
    assert refused["notes/todo.txt"] == tasks.OTHER
    assert refused["inputs/docs/extra.md"] == refused["inputs/person/more.yaml"] == (
        "inputs_other")
    assert refused["gold/data/adam/work/adsl.parquet"] == "gold_other"
    # A path not in normal form is of no kind, whatever it starts with (review of read-2b,
    # N9; its plant in pass 2, P2-N6): each of these would be taken by its first part.
    odd = ["inputs/house/../../gold/decisions.jsonl", "inputs\\docs\\protocol.md",
           "/inputs/docs/protocol.md", "inputs/./docs/protocol.md", "inputs//docs/sap.md"]
    assert [tasks.kind_of(path) for path in odd] == [tasks.OTHER] * len(odd)
    assert tasks.kind_of("inputs/docs/protocol.md") != tasks.OTHER
    assert not any(item.target for item in tasks.considered(odd, "C"))
    with pytest.raises(tasks.TaskError):
        tasks.considered(files, "X")


def test_a_run_record_names_its_units_its_inputs_and_what_was_opened(root, kit_dir, scratch,
                                                                     made):
    """Record version 2 (ADR-031): unit hashes, the input set with its items, the counts
    of the allow list, the trace of the steps before the run."""
    seed = genkits.kit_seed(SEED, NUMBER)
    docs = runs.run(root, kit_dir, "S", scratch / "tasks", scratch / "runs", seed=seed,
                    name="S-docs")
    rec = docs.record
    assert docs.passed, runs.lines(docs)
    assert rec["record"] == record.RECORD == 2
    assert rec["units"] == {unit: units.unit_hash(root, unit) for unit in made.units}
    assert (rec["core"], rec["machine"]) == (units.shared_hash(root, "core"),
                                             units.shared_hash(root, "machine"))
    assert set(units.currency(root, rec).values()) == {units.CURRENT}
    given = rec["inputs"]
    assert (given["set"], given["items"], given["selection"]) == ("docs", [], "docs")
    assert given["considered"] == tasks.counts(made.considered)
    taken = sum(given["considered"]["taken"].values())
    assert given["trace"] == {"kit": taken + 2, "gold": ["gold/oracle.yaml"], "sealed": [],
                              "problems": []}
    told = json.loads((docs.folder / runs.TASK_JSON).read_text(encoding="ascii"))
    assert told["inputs"] == {"set": "docs", "items": [], "selection": "docs"}
    assert any(line.startswith("  inputs: selection docs") for line in runs.lines(docs))
    person = runs.run(root, kit_dir, "S", scratch / "tasks", scratch / "runs", seed=seed,
                      name="S-person", inputs="person")
    assert person.passed, runs.lines(person)
    given = person.record["inputs"]
    assert given["selection"] == "person/outputs,start"
    assert [item["name"] for item in given["items"]] == ["outputs", "start"]
    assert given["considered"]["taken"]["person"] == 2
    assert given["trace"]["kit"] == taken + 4 and not given["trace"]["problems"]
    assert tasks.inputs_problems(given) == []
    # The pairing rule (issue #46, item 4): the same units, another selection.
    unit = made.units[0]
    assert units.pairing(rec, dict(rec), unit) == []
    assert units.pairing(rec, person.record, unit) == [
        "input selection: docs against person/outputs,start"]
    # A person's input that the run does not hold is a canary of it; one it holds is not.
    start = (kit_dir / tasks.PERSON_ITEMS["start"]).read_text(encoding="ascii")
    line = max(start.splitlines(), key=len)
    held = {tasks.DOCS: True, tasks.parse_inputs("person"): False}
    for inputs, expected in held.items():
        task = tasks.build(root, kit_dir, scratch / "tasks-canary", inputs=inputs)
        canaries = runs.kit_canaries(root, kit_dir, runs.task_texts(task), "S",
                                     rec["kit"]["kit_yaml_sha256"], seed, inputs=inputs)
        assert bool(canaries.find(f"it says: {line}")) is expected, inputs


def test_the_trace_finds_a_step_that_opens_what_is_sealed(root, kit_dir, scratch, tmp_path,
                                                          monkeypatch):
    files = genkits.read_manifest(kit_dir)["files"]
    with trace.recording() as events:
        built = tasks.build(root, kit_dir, scratch / "tasks-trace")
    clean = trace.examine(events, kit_dir, set(), apart=(scratch,))
    assert clean == {"kit": len(built.taken) + 1, "gold": [], "sealed": [], "problems": []}
    with trace.recording() as events:
        staged = tasks.build(root, kit_dir, scratch / "tasks-trace", stage="T")
    adam = {path for path in staged.taken if path.startswith("gold/")}
    assert sorted(adam) == ["gold/data/adam/adae.parquet", "gold/data/adam/adsl.parquet"]
    assert trace.examine(events, kit_dir, adam)["gold"] == sorted(adam)
    # The same events held against the list of stage C: gold was opened, and it says so.
    assert len(trace.examine(events, kit_dir, set())["problems"]) == 2
    twin = next(path for path in sorted(files) if path.startswith("twin/"))
    beside = kit_dir.parent / "kit-sealed"
    beside.mkdir(exist_ok=True)
    (beside / "kit.yaml").write_text("kit: 1\n", encoding="ascii")
    seed_dir = tmp_path / "seed"
    seed_dir.mkdir()
    (seed_dir / "seed.txt").write_text("a seed\n", encoding="ascii")
    plants = {
        "twin:": lambda: (kit_dir / twin).read_bytes(),
        "gold: opened gold/decisions.jsonl": lambda: (kit_dir / "gold/decisions.jsonl").read_text(
            encoding="ascii"),
        "gold: listed gold": lambda: sorted((kit_dir / "gold").iterdir()),
        "twin: listed twin": lambda: sorted((kit_dir / "twin").rglob("*.json")),
        "beside the kit: opened kit-sealed/kit.yaml": lambda: (beside / "kit.yaml").read_text(
            encoding="ascii"),
        "seed: opened seed.txt": lambda: (seed_dir / "seed.txt").read_text(encoding="ascii"),
    }
    try:
        for words, step in plants.items():
            with trace.recording() as events:
                tasks.build(root, kit_dir, scratch / "tasks-trace")
                step()
            found = trace.examine(events, kit_dir, set(), {"seed": seed_dir}, apart=(scratch,))
            assert any(problem.startswith(words) for problem in found["problems"]), (
                words, found["problems"])
    finally:
        shutil.rmtree(beside, ignore_errors=True)  # no other test may meet it as a kit
    assert trace.examine([("open", str(scratch / "runs" / "x"))], scratch / "kit", set(),
                         apart=(scratch / "runs",))["problems"] == []
    with trace.recording(), pytest.raises(RuntimeError), trace.recording():
        pass
    # A run whose builder opens the twin fails, and its record says why.
    build = tasks.build

    def leaky(*args, **kwargs):
        (kit_dir / twin).read_bytes()
        return build(*args, **kwargs)

    monkeypatch.setattr(tasks, "build", leaky)
    made = runs.run(root, kit_dir, "S", scratch / "tasks", scratch / "runs", name="S-leaky")
    assert not made.passed
    assert made.record["inputs"]["trace"]["sealed"] == [f"twin: opened {twin}"]
    assert any("problems" in line for line in runs.lines(made))
    # Known before the reader starts: no reader started (review of read-2b, N5).
    assert made.record["end"]["message"].startswith("refused before the reader started")
    # The same with a model as the reader: none started, so no answer is fresh, and the
    # run has no score (review of read-3a, K3).
    made = runs.run(root, kit_dir, "R", scratch / "tasks", scratch / "runs",
                    reader=adapter.Reader(("no-such-reader",), "claude-test"), name="R-leaky")
    assert made.record["provenance"] == record.provenance("none")
    assert runs.no_score(made.record).startswith("sealed: ")


def test_gold_has_no_influence_on_a_task(root, kit_dir, scratch, tmp_path):
    """Issue #44, item 2: the task of a kit and the task of its scrambled copy are the
    same bytes; a builder that copies one value of gold into TASK.md is found (R5)."""
    cases = (("C", "notes", "docs"), ("C", "notes", "person"), ("C", "catalog", "extra:shells"),
             ("T", "catalog", "docs"))
    for number, (stage, condition, inputs) in enumerate(cases):
        copy_of = leak.scramble(kit_dir, tmp_path / f"kits-{number}" / "scrambled", stage,
                                inputs)
        assert leak.scramble_problems(kit_dir, copy_of, stage, inputs) == []
        changed, same = leak.changed_count(kit_dir, copy_of)
        taken = len(tasks.considered(genkits.read_manifest(kit_dir)["files"], stage,
                                     tasks.parse_inputs(inputs))) - changed - 1
        assert changed > 60 and same == taken, (stage, inputs, changed, same)
        where = scratch / f"same-{number}"
        assert leak.same_task(root, kit_dir, copy_of, where, stage, condition, inputs) == []
        found = leak.same_task(root, kit_dir, copy_of, where / "leaky", stage, condition,
                               inputs, build=leak.leaky_build)
        assert found == [f"{tasks.TASK_FILE}: the task of the kit and the task of its "
                         "scrambled copy differ"], (stage, inputs)
    first = genkits.read_decisions(kit_dir)
    second = genkits.read_decisions(tmp_path / "kits-0" / "scrambled")
    assert [(r["id"], r["unit"]) for r in first] == [(r["id"], r["unit"]) for r in second]
    assert all(one["statement"] != two["statement"]
               for one, two in zip(first, second, strict=True))

    def kept(before: list[dict], after: list[dict], keys: tuple[str, ...]) -> list[str]:
        """The fields of the answer side that a copy left as they were."""
        return [f"{one.get(keys[0])}.{field}" for one, two in zip(before, after, strict=True)
                for field in sorted(set(one) | set(two))
                if field not in keys and one.get(field) == two.get(field)]

    # Review of read-2b, pass 2, P2-N1: every field but the key changed, in gold's
    # decisions and in the oracle's answers.
    assert kept(first, second, leak.KEY_FIELDS) == []
    answers = gendocs.read_oracle(kit_dir).get("answers") or []
    scrambled_answers = gendocs.read_oracle(tmp_path / "kits-0" / "scrambled").get(
        "answers") or []
    assert answers and kept(answers, scrambled_answers, leak.ORACLE_KEYS) == []
    # The plant: the rotation of the first version keeps what two records share, and an
    # oracle left alone keeps every answer.
    rotated = [{**{key: one[key] for key in leak.KEY_FIELDS},
                **{key: value for key, value in two.items() if key not in leak.KEY_FIELDS}}
               for one, two in zip(first, first[1:] + first[:1], strict=True)]
    assert kept(first, rotated, leak.KEY_FIELDS) != []
    assert len(kept(answers, answers, leak.ORACLE_KEYS)) >= len(answers)
    # A copy that scrambles nothing proves nothing: it is refused as a scrambled copy.
    plain = tmp_path / "kits-plain" / "scrambled"
    shutil.copytree(kit_dir, plain)
    assert len(leak.scramble_problems(kit_dir, plain)) > 60
    # A copy scrambled for the set `docs` is not one for `person`: it changed the files
    # of the person, which that set takes.
    assert any("inputs/person" in problem for problem in leak.scramble_problems(
        kit_dir, tmp_path / "kits-0" / "scrambled", "C", "person"))
    with pytest.raises(leak.LeakError):
        leak.scramble(kit_dir, plain)


def test_a_reader_that_acts_the_same_writes_the_same_files_on_the_scrambled_copy(
        root, kit_dir, scratch, tmp_path):
    """Issue #44, item 2: the run replayed on the scrambled copy gives the same output
    files. The stub reader acts by its plan, whatever the kit says."""
    copy_of = leak.scramble(kit_dir, tmp_path / "kits" / "scrambled")
    keys = tasks.build(root, kit_dir, scratch / "tasks").keys
    plan = gate.stub_plan(kit_dir, keys, scratch / "stub-scrambled")
    made = {}
    for name, folder in (("kit", kit_dir), ("scrambled", copy_of)):
        made[name] = runs.run(root, folder, "R", scratch / f"tasks-{name}", scratch / "runs",
                              reader=adapter.stub_reader(), budget=record.kept_budget("R"),
                              env={"SPECFIRST_STUB_PLAN": str(plan)}, name=f"R-on-{name}")
    assert made["kit"].passed, runs.lines(made["kit"])
    assert made["kit"].record["task"] == made["scrambled"].record["task"]
    assert not made["scrambled"].record["inputs"]["trace"]["problems"]
    out = {name: run.folder / runs.WORKSPACE / tasks.OUT for name, run in made.items()}
    assert sorted(leak.out_files(out["kit"])) == sorted(tasks.OUTPUTS)
    assert leak.same_outputs(out["kit"], out["scrambled"]) == []
    # The answers of the oracle reach a run by design, and only there do the runs differ.
    answers = {name: oracle.answers(run.folder) for name, run in made.items()}
    assert answers["kit"] and all(
        one["answer"] != two["answer"]
        for one, two in zip(answers["kit"], answers["scrambled"], strict=True))
    changed = tmp_path / "out-changed"
    shutil.copytree(out["scrambled"], changed)
    with open(changed / "decisions.jsonl", "a", encoding="ascii") as handle:
        handle.write("{}\n")
    assert leak.same_outputs(out["kit"], changed) == [
        "out/decisions.jsonl: the run on the kit and the run on its scrambled copy differ"]
    assert leak.same_outputs(tmp_path / "none", changed)


def test_a_kept_run_holds_the_hashes_of_its_units_in_its_binding(root, kit_dir, scratch):
    """Issue #46, acceptance 4: binding format 2. The hashes are those of the record; a
    unit that changed since is reported as not current and fails no check."""
    kept, seed = _stub_kept(root, kit_dir, scratch, "units")
    bound = binding.read(kept)
    told = json.loads((kept / runs.RUN_JSON).read_text(encoding="ascii"))
    assert bound["binding"] == binding.FORMAT == 2
    assert {name: bound[name] for name in binding.HASHES} == {
        name: told[name] for name in binding.HASHES}
    assert set(bound["units"]) == set(told["task"]["units"])
    assert runs.check(root, kept, kit_dir, scratch / "tasks-units", seed)[:2] == ([], [])
    assert all(units.CURRENT in line and units.NOT_CURRENT not in line
               for line in units.currency_lines(root, told))
    for name in binding.HASHES:  # a binding file edited alone, and one without the hashes
        for change in ("0" * 64 if name != "units" else {**bound["units"], "x": "0" * 64},
                       None):
            planted = scratch / "kept-units-planted"
            shutil.rmtree(planted, ignore_errors=True)
            shutil.copytree(kept, planted)
            binding.save(planted, {**bound, name: change})
            found = runs.check(root, planted, kit_dir, scratch / "tasks-units", seed)[0]
            assert any(problem.startswith(f"binding: `{name}`") for problem in found), name
    # A record with a stale unit hash, and its binding with it: not current, no failure.
    stale = scratch / "kept-units-stale"
    shutil.copytree(kept, stale)
    unit = told["task"]["units"][0]
    changed = {**told, "units": {**told["units"], unit: "0" * 64}}
    (stale / runs.RUN_JSON).write_text(binding.kept_form("run.json", json.dumps(changed)),
                                       encoding="ascii", newline="\n")
    binding.save(stale, {**bound, "units": changed["units"],
                         "files": binding.kept_files(stale)})
    assert runs.check(root, stale, kit_dir, scratch / "tasks-units", seed)[:2] == ([], [])
    assert f"run {told['run']}: {unit}: not current (older code)" in units.currency_lines(
        root, changed)
    # A record of version 1, or one without a part of version 2, is not a kept run; nor
    # one that holds the hash of only some of its task's units (review of read-2b, N8; its
    # plant in pass 2, P2-N6).
    assert len(told["task"]["units"]) > 1
    some = {unit: told["units"][unit]}
    for change, words in (({"record": 1}, "record: version 1"), ({"units": {}}, "units:"),
                          ({"units": some}, "units: the record holds hashes of"),
                          ({"core": None}, "units:"),
                          ({"inputs": {**told["inputs"], "selection": "person/outputs,start"}},
                           "inputs:"),
                          ({"inputs": {**told["inputs"], "trace": {
                              **told["inputs"]["trace"], "sealed": ["twin: opened x"]}}},
                           "trace:")):
        found = runs.kept_problems({**told, **change}, kept)
        assert any(problem.startswith(words) for problem in found), (change, found)


def test_a_planted_start_file_with_a_derived_value_is_refused_by_the_generator_check(
        root, kit_dir, tmp_path):
    """Issue #51, acceptance 2. The hash of the planted file is written into kit.yaml, so
    that the check of the person's inputs is the one that finds it (lesson 9)."""
    def check(name, change):
        copy_of = tmp_path / name
        shutil.copytree(kit_dir, copy_of)
        change(copy_of)
        manifest = genkits.read_manifest(copy_of)
        manifest["files"] = genkits.all_files(copy_of)
        genkits.write_manifest(copy_of, manifest)
        return [problem for problem in genkits.check(root, copy_of, mutation=False,
                                                     engines=False)
                if problem.startswith("person inputs:")]

    def start(change):
        def edit(copy_of):
            data = genperson.read(copy_of, "start")
            change(data)
            (copy_of / genperson.START).write_text(genperson.text_of("start", data),
                                                encoding="ascii", newline="\n")
        return edit

    def answer(question, value):
        def change(data):
            next(item for item in data["answers"] if item["question"] == question)[
                "answer"] = value
        return change

    assert check("clean", lambda copy_of: None) == []
    # A date such as the last visit in the data: read from the records, not stated.
    found = check("cut", start(answer("data_cut", "2024-05-17")))
    assert len(found) == 1 and "is a derived value: the design states 'none'" in found[0]
    assert any("is a derived value" in p for p in check("sets", start(answer(
        "analysis_sets", ["SAFETY"]))))
    assert any("not a list of names of analysis sets" in p for p in check("count", start(
        answer("analysis_sets", 254))))
    assert any("not the code of an arm" in p for p in check("arm", start(answer(
        "comparator", "the arm with the fewest events"))))
    assert any("not exactly" in p for p in check("key", start(
        lambda data: data.update(subjects=254))))
    assert any("not the fixed list" in p for p in check("question", start(
        lambda data: data["answers"].append({"question": "n", "text": "How many?",
                                             "answer": "254"}))))

    def more(copy_of):
        (copy_of / genperson.FOLDER / "notes.yaml").write_text("n: 254\n", encoding="ascii")

    assert any("not a person input" in p for p in check("file", more))

    def other_output(copy_of):
        data = genperson.read(copy_of, "outputs")
        data["outputs"].append({"id": "tfl-ae-soc-pt", "unit": "tfl-ae-soc-pt"})
        (copy_of / genperson.OUTPUTS).write_text(genperson.text_of("outputs", data),
                                              encoding="ascii", newline="\n")

    assert any("gold plans" in p for p in check("outputs", other_output))

    def kit_name(copy_of):
        data = genperson.read(copy_of, "outputs")
        data["outputs"][0]["id"] = "Out_AESUM"
        (copy_of / genperson.OUTPUTS).write_text(genperson.text_of("outputs", data),
                                              encoding="ascii", newline="\n")

    assert any("is not an output ID" in p for p in check("outputid", kit_name))
    for good in ("tfl-ae-summary", "tfl-ae-soc-pt[subset=serious][cut=final]",
                 "custom:efficacy-ancova[period=week-24]"):
        assert genperson.output_id_problems(good) == [], good
    for bad in ("Out_AESUM", "tfl-ae-soc-pt[cut=final][subset=serious]", "tfl-x[cut=a][cut=b]",
                "tfl-x[color=red]", "tfl-x[cut=Final]", "tfl x", "tfl-x[cut=a]junk", "tfl-x[", 3):
        assert genperson.output_id_problems(bad), bad

    def gone(copy_of):
        (copy_of / genperson.START).unlink()

    assert any("missing" in p for p in check("gone", gone))


# ---- issue #59: builds into one tasks folder; the task folder before the reader -------


def _whole(task: tasks.Task, alone: tasks.Task) -> None:
    """The task a build gave is the task a build alone gives: its ID and every file."""
    assert task.id == alone.id
    assert tasks.manifest(task.folder) == alone.manifest


def test_a_build_that_meets_another_in_its_tasks_folder_gives_the_task_whole(
        root, kit_dir, scratch, monkeypatch):
    """Issue #59: a second build into the same tasks folder while the first copies the
    kit's files (here: after its fourth copy) leaves both with the task a build alone
    gives, and the tasks folder with that one task. Before the fix the two shared one
    staging folder: the second removed the first one's copies, and the first put the
    rest under another task ID."""
    alone = tasks.build(root, kit_dir, scratch / "tasks-alone-59")
    work = scratch / "tasks-meet-59"
    shutil.rmtree(work, ignore_errors=True)
    real, copies, inner = tasks._copy, [], []

    def copy(source, target):
        copies.append(target)
        if len(copies) == 5:
            inner.append(tasks.build(root, kit_dir, work))  # the second build, meanwhile
        real(source, target)

    monkeypatch.setattr(tasks, "_copy", copy)
    outer = tasks.build(root, kit_dir, work)
    monkeypatch.undo()
    _whole(inner[0], alone)
    _whole(outer, alone)
    assert sorted(path.name for path in work.iterdir() if path.is_dir()) == [alone.id]


def _build_in(queue, barrier, root, kit_dir, work) -> None:
    barrier.wait()
    try:
        task = tasks.build(root, kit_dir, work)
        queue.put((task.id, ""))
    except Exception as error:  # the child reports how it ended
        queue.put(("", f"{type(error).__name__}: {error}"))


def test_builds_in_processes_at_once_into_one_tasks_folder_give_one_whole_task(
        root, kit_dir, scratch):
    """Issue #59, as it was found: processes that build one kit into one tasks folder at
    once (here four, three times) all end with the task a build alone gives. Before the
    fix one of two crashed, or one ended with a folder under a wrong ID."""
    import multiprocessing

    # Not fork: pytest's process may hold threads, and a forked child can then hang.
    context = multiprocessing.get_context("spawn")
    alone = tasks.build(root, kit_dir, scratch / "tasks-alone-59")
    work = scratch / "tasks-processes-59"
    for _ in range(3):
        shutil.rmtree(work, ignore_errors=True)
        barrier, queue = context.Barrier(4), context.Queue()
        started = [context.Process(target=_build_in, args=(queue, barrier, root, kit_dir, work))
                   for _ in range(4)]
        for process in started:
            process.start()
        ended = [queue.get(timeout=600) for _ in started]
        for process in started:
            process.join(timeout=60)
        assert ended == [(alone.id, "")] * 4
        assert tasks.manifest(work / alone.id) == alone.manifest
        assert sorted(path.name for path in work.iterdir() if path.is_dir()) == [alone.id]


def test_a_copy_that_fails_is_a_file_the_kit_lacks_only_when_the_kit_lacks_it(
        root, kit_dir, scratch, monkeypatch):
    """Issue #59: a build said "the kit lists X and does not hold it" of any copy that
    did not find a file, its own staging folder removed by another build included. That
    is said only when the kit lacks the file."""
    real = shutil.copyfile

    def lost(source, target, *args, **kwargs):
        if str(target).endswith(tasks.DOCUMENTS["sap"]):
            raise FileNotFoundError(2, "No such file or directory", str(target))
        return real(source, target, *args, **kwargs)

    monkeypatch.setattr(shutil, "copyfile", lost)
    with pytest.raises(tasks.TaskError) as raised:
        tasks.build(root, kit_dir, scratch / "tasks-lost-59")
    monkeypatch.undo()
    assert "does not hold it" not in str(raised.value)
    assert tasks.DOCUMENTS["sap"] in str(raised.value)
    copy_of = scratch / "kits-59" / "lacking"
    shutil.rmtree(copy_of, ignore_errors=True)
    shutil.copytree(kit_dir, copy_of)
    listed = next(item.path for item in tasks.considered(
        genkits.read_manifest(copy_of)["files"], "C", tasks.DOCS)
        if item.target == tasks.DOCUMENTS["sap"])
    (copy_of / listed).unlink()
    with pytest.raises(tasks.TaskError, match=f"lists {listed} and does not hold it"):
        tasks.build(root, copy_of, scratch / "tasks-lacking-59")


def test_a_task_folder_that_is_not_its_task_before_the_reader_starts_no_reader(
        root, kit_dir, scratch, monkeypatch):
    """Issue #59: right before the reader starts, the task folder is held to its
    manifest (every file and its bytes), to the tools the run wrote into bin/ and to the
    out/ it set: a folder another build or run changed starts no reader, writes no
    started.json, spends nothing and has no score. Before the fix nothing looked."""
    reader = _model_reader(scratch)
    given = {"reader": reader, "budget": record.Budget(30, 120, 1.5), "env": {
        "SPECFIRST_STUB_PLAN": str(_plan(root, kit_dir, scratch, "stub-59"))}}
    real_documents, real_run, called = outputs.task_documents, adapter.run, []

    def started(*args, **kwargs):
        called.append(args)
        return real_run(*args, **kwargs)

    def lost_and_changed(folder):
        (folder / tasks.DOCUMENTS["sap"]).unlink()
        house = sorted((folder / "inputs" / "house").rglob("*.yaml"))[0]
        house.write_bytes(house.read_bytes() + b"# changed\n")

    def replaced(folder):  # a build of the same task put a new folder in its place
        shutil.rmtree(folder / tasks.BIN)
        (folder / tasks.OUT / "questions.jsonl").unlink()

    for name, change, named in (("lost", lost_and_changed, tasks.DOCUMENTS["sap"]),
                                ("replaced", replaced, "bin/check")):
        runs_dir = scratch / f"runs-59-{name}"
        shutil.rmtree(runs_dir, ignore_errors=True)
        called.clear()

        def meanwhile(folder, change=change):
            found = real_documents(folder)
            change(folder)
            return found

        monkeypatch.setattr(outputs, "task_documents", meanwhile)
        monkeypatch.setattr(adapter, "run", started)
        made = runs.run(root, kit_dir, "R", scratch / "tasks", runs_dir, cap=5.0, **given)
        monkeypatch.undo()
        assert called == [], name
        assert made.record["provenance"]["source"] == "none", name
        assert made.record["end"]["message"].startswith("refused before the reader started")
        assert any(problem.startswith(named) for problem in made.record["task_problems"]), (
            name, made.record["task_problems"])
        assert not made.passed and runs.no_score(made.record).startswith("task_folder")
        assert not (made.folder / runs.STARTED_JSON).exists()
        assert runs.charged(made.folder) is None and runs.spent(runs_dir)[2] == 0


# ---- read-3d: one run holds its task (i59.task-folder-per-run), a dead build's folder
# (i59.building-left) ---------------------------------------------------------------------


def test_a_second_run_of_a_task_in_one_tasks_folder_is_refused(root, kit_dir, scratch,
                                                               monkeypatch):
    """i59.task-folder-per-run: while a run's reader works, a second run of the same task in
    the same tasks folder is refused before its run folder is written, and so is a build
    that would replace the folder. The reader's folder stays whole. Before read-3d the
    second run replaced the folder, and both readers wrote into it."""
    work, second = scratch / "tasks-held", scratch / "runs-held-second"
    for folder in (work, second, scratch / "runs-held"):
        shutil.rmtree(folder, ignore_errors=True)
    plan = _plan(root, kit_dir, scratch, "stub-held")
    real, found = adapter.run, []

    def meanwhile(*args, **kwargs):
        before = tasks._files_of(args[1])
        for attempt in (
                lambda: runs.run(root, kit_dir, "S", work, second),
                lambda: tasks.build(root, kit_dir, work)):
            with pytest.raises((runs.RunError, tasks.TaskError)) as raised:
                attempt()
            found.append(raised.value)
        assert tasks._files_of(args[1]) == before
        return real(*args, **kwargs)

    monkeypatch.setattr(adapter, "run", meanwhile)
    made = runs.run(root, kit_dir, "R", work, scratch / "runs-held",
                    reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(plan)})
    monkeypatch.undo()
    ident = made.record["task"]["id"]
    assert made.passed, made.record["problems"]
    assert str(found[0]) == (f"refused: another run holds {ident} in this tasks folder; give "
                             "this run another --tasks folder, or wait")
    assert isinstance(found[1], tasks.TaskHeld) and ident in str(found[1])
    assert not second.exists() or not any(path.is_dir() for path in second.iterdir())
    # The run is over: its task lies where it lay, and the next run takes it.
    assert (work / ident / tasks.TASK_FILE).is_file()
    assert runs.run(root, kit_dir, "S", work, second).record["task"]["id"] == ident


def test_builds_of_a_held_task_that_change_nothing_go_on(root, kit_dir, scratch, capsys):
    """A build that finds the folder it would write, file for file, replaces nothing: it is
    not refused while the folder is held (the API reader's builds), a run is."""
    work = scratch / "tasks-held-same"
    shutil.rmtree(work, ignore_errors=True)
    with tasks.Hold() as hold:
        task = tasks.build(root, kit_dir, work, hold=hold)
        assert tasks.build(root, kit_dir, work).id == task.id
        with tasks.Hold() as other, pytest.raises(tasks.TaskHeld):
            tasks.build(root, kit_dir, work, hold=other)
        # One that would replace it is refused in words, not a traceback (R3D-5).
        (task.folder / tasks.BIN).mkdir()
        (task.folder / tasks.BIN / "check").write_text("#!/bin/sh\n", encoding="ascii")
        capsys.readouterr()
        assert command.main(root, ["task", str(kit_dir), "--tasks", str(work)]) == 2
        assert capsys.readouterr().out.startswith("specfirst run: another run holds task-")
    with tasks.Hold() as other:
        assert tasks.build(root, kit_dir, work, hold=other).id == task.id


def _run_in(root, kit_dir, work, runs_dir, script, pid) -> None:
    runs.run(root, kit_dir, "R", work, runs_dir, reader=adapter.Reader((str(script),)),
             env={"SPECFIRST_TEST_PID": str(pid)})


def test_a_killed_run_leaves_its_task_held_until_its_reader_ends(root, kit_dir, scratch):
    """The base session's change to the plan (2026-12-21): the reader of a killed run lives
    on and writes into the task folder by its path, so the lock is handed to the reader
    (`pass_fds`) and ends with the last process that uses the folder. Here the run's process
    is killed while its reader sleeps; the next run is refused, and starts once that reader
    has ended."""
    import multiprocessing
    import os
    import signal
    import time

    work, runs_dir = scratch / "tasks-killed", scratch / "runs-killed"
    for folder in (work, runs_dir):
        shutil.rmtree(folder, ignore_errors=True)
    pid = scratch / "sleeper.pid"
    pid.unlink(missing_ok=True)
    script = scratch / "sleeping-reader"
    script.write_text('#!/bin/sh\necho $$ > "$SPECFIRST_TEST_PID.new"\n'
                      'mv "$SPECFIRST_TEST_PID.new" "$SPECFIRST_TEST_PID"\nexec sleep 600\n',
                      encoding="ascii")
    script.chmod(0o755)
    context = multiprocessing.get_context("spawn")
    process = context.Process(target=_run_in, args=(root, kit_dir, work, runs_dir, script, pid))
    process.start()
    reader = None
    try:
        for _ in range(1200):
            if pid.is_file() or not process.is_alive():
                break
            time.sleep(0.1)
        reader = int(pid.read_text(encoding="ascii"))
        process.kill()
        process.join(timeout=60)
        os.kill(reader, 0)  # the reader lives on
        with pytest.raises(runs.RunError, match="another run holds"):
            runs.run(root, kit_dir, "S", work, scratch / "runs-killed-next")
    finally:
        process.kill()
        if reader is not None:
            os.kill(reader, signal.SIGKILL)
    for _ in range(100):  # the reader's end is seen when its process is gone
        try:
            made = runs.run(root, kit_dir, "S", work, scratch / "runs-killed-next")
            break
        except runs.RunError:
            time.sleep(0.1)
    assert made.record["arm"] == "S" and not made.record["task_problems"]


def test_the_staging_folder_of_a_dead_build_is_cleared_and_a_live_ones_is_not(
        root, kit_dir, scratch):
    """i59.building-left: a build that was killed leaves its staging folder, and nothing
    removed it. The next build clears the staging folders whose lock is free: a build that
    still copies holds its own; a folder with no lock in it (made before read-3d) stays."""
    import fcntl

    work = scratch / "tasks-left"
    shutil.rmtree(work, ignore_errors=True)
    folders = {name: work / f"{tasks.STAGING}{name}" for name in ("dead", "alive", "older")}
    for folder in folders.values():
        (folder / "task" / "inputs").mkdir(parents=True)
    for name in ("dead", "alive"):
        (folders[name] / tasks.STAGING_LOCK).write_bytes(b"")
    with open(folders["alive"] / tasks.STAGING_LOCK, "a+b") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        task = tasks.build(root, kit_dir, work)
        assert sorted(path.name for path in work.iterdir() if path.is_dir()) == sorted(
            [folders["alive"].name, folders["older"].name, task.id])
    tasks.build(root, kit_dir, work)
    assert sorted(path.name for path in work.iterdir() if path.is_dir()) == sorted(
        [folders["older"].name, task.id])


def test_a_build_holds_its_staging_folder_while_it_copies(root, kit_dir, scratch,
                                                          monkeypatch):
    """i59.building-left, the live side of the rule on a real build: a second build that
    comes while the first copies leaves the first's staging folder, and both give the
    task."""
    work = scratch / "tasks-copying"
    shutil.rmtree(work, ignore_errors=True)
    real, copies, inner = tasks._copy, [], []

    def copy(source, target):
        copies.append(target)
        if len(copies) == 5:
            staging = next(p for p in target.parents if p.name.startswith(tasks.STAGING))
            assert (staging / tasks.STAGING_LOCK).is_file()
            inner.append(tasks.build(root, kit_dir, work))
            assert staging.is_dir()
        real(source, target)

    monkeypatch.setattr(tasks, "_copy", copy)
    outer = tasks.build(root, kit_dir, work)
    monkeypatch.undo()
    assert inner[0].id == outer.id
    assert sorted(path.name for path in work.iterdir() if path.is_dir()) == [outer.id]


# ---- issue #61: what the run reads after the reader, read before it -------------------


def _kit_without_gold_decisions(kit_dir: Path, scratch: Path, name: str,
                                listed: bool) -> Path:
    """A copy of the kit without gold/decisions.jsonl: its kit.yaml still lists the file
    (`listed`), or lists what the folder holds, as a kit written by hand would."""
    copy_of = scratch / "kits-61" / name
    shutil.rmtree(copy_of, ignore_errors=True)
    shutil.copytree(kit_dir, copy_of)
    (copy_of / "gold" / "decisions.jsonl").unlink()
    if not listed:
        manifest = genkits.read_manifest(copy_of)
        manifest["files"] = genkits.all_files(copy_of)
        genkits.write_manifest(copy_of, manifest)
    return copy_of


def test_a_kit_without_what_the_scan_reads_after_the_reader_is_refused_before_the_run(
        root, kit_dir, scratch):
    """Issue #61: the canary scan reads gold/decisions.jsonl after the reader. A kit
    without it is refused before the run starts, for arm S and for arm R under a cap:
    no run folder, no started.json, nothing charged. Before the fix arm S stopped after
    its run with FileNotFoundError and no run.json, and arm R left a started.json that
    the cap counts at the run's budget."""
    plan = _plan(root, kit_dir, scratch, "stub-61")
    for listed, words in ((True, "not the kit its kit.yaml lists"),
                          (False, "gold/decisions.jsonl")):
        kit = _kit_without_gold_decisions(kit_dir, scratch, f"listed-{listed}", listed)
        runs_dir = scratch / f"runs-61-{listed}"
        shutil.rmtree(runs_dir, ignore_errors=True)
        for arm, more in (("S", {}), ("R", {
                "reader": _model_reader(scratch), "cap": 5.0, "repeat": 1,
                "budget": record.Budget(30, 120, 1.5),
                "env": {"SPECFIRST_STUB_PLAN": str(plan)}})):
            with pytest.raises(runs.RunError, match=words):
                runs.run(root, kit, arm, scratch / "tasks", runs_dir, **more)
        held = sorted(path.name for path in runs_dir.iterdir() if path.is_dir()) \
            if runs_dir.is_dir() else []
        assert held == [] and runs.spent(runs_dir) == (0.0, 0.0, 0)


def test_a_kit_that_loses_a_file_while_the_reader_runs_is_charged_at_its_budget(
        root, kit_dir, scratch, monkeypatch):
    """What the check of issue #61 cannot see: the kit changes while the reader runs, and
    the scan after it stops. The run keeps its started.json and the cap counts it at its
    budget (review of read-3a, K12; ADR-016, ADR-038), as the plant of the gate read-3a's
    check `cap` (the scan stopped) stands for. This held before the fix and holds after."""
    kit = scratch / "kits-61" / "loses"
    shutil.rmtree(kit, ignore_errors=True)
    shutil.copytree(kit_dir, kit)
    given = {"reader": _model_reader(scratch), "budget": record.Budget(30, 120, 1.5),
             "env": {"SPECFIRST_STUB_PLAN": str(_plan(root, kit_dir, scratch, "stub-61b"))}}
    runs_dir = scratch / "runs-61-loses"
    shutil.rmtree(runs_dir, ignore_errors=True)
    real = adapter.run

    def reader_then_loss(*args, **kwargs):
        outcome = real(*args, **kwargs)
        (kit / "gold" / "decisions.jsonl").unlink()
        return outcome

    monkeypatch.setattr(adapter, "run", reader_then_loss)
    with pytest.raises(FileNotFoundError):
        runs.run(root, kit, "R", scratch / "tasks", runs_dir, cap=5.0, repeat=1, **given)
    monkeypatch.undo()
    folder = next(path for path in runs_dir.iterdir() if path.is_dir())
    assert (folder / adapter.TRANSCRIPT).is_file() and not (folder / runs.RUN_JSON).exists()
    assert json.loads((folder / runs.STARTED_JSON).read_text(encoding="ascii"))[
        "budget_usd"] == 1.5
    assert runs.charged(folder) == 1.5 and runs.spent(runs_dir) == (1.5, 1.5, 1)
