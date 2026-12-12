"""The spread of fresh runs and the provenance of a run (issue #40; ADR-038). Each check
is planted first (rule R5): a difference inside the ranges, a short group, a stored run
among fresh ones, a changing decision."""

from __future__ import annotations

import json
import shutil

import pytest

from specfirst.harness import command, pilot, record, repeats, runs
from specfirst.machine.canonical import sha256_file
from specfirst.score import pilot as scorepilot

LINE = ("R", "C", "api", "claude-test", '"docs"', "c" * 64, "m" * 64, '{"adsl":"u"}',
        "api-1 schema")
OF = 22


def planted(kit: str, condition: str, right: int, number: int, *, line: tuple = LINE,
            source: str = "fresh", left_out: str | None = None,
            given: dict | None = None, usd: float = 0.5) -> repeats.Draw:
    counted = left_out is None and source == "fresh"
    return repeats.Draw(
        run=f"{kit}-{condition}-r{number}", kit=kit, condition=condition, line=line,
        source=source, left_out=None if counted else (left_out or f"not fresh: {source}"),
        marks={("total", "", "value"): (right, OF),
               ("class", "rule_choice", "value"): (min(right, 10), 10),
               ("unit", "adsl", "value"): (right, OF)} if counted else {},
        given=given or {}, usd=usd)


def the(found: list[dict]) -> dict:
    assert len(found) == 1
    return found[0]


def shown(item: dict, key: str = "total//value") -> int:
    return next(diff["shown"] for diff in item["differences"] if "/".join(diff["key"]) == key)


def test_the_invented_example_of_the_issue_shows_no_difference() -> None:
    # Four kits, three fresh runs each: A gives 20, 21, 19 and B 21, 21, 22 on every kit.
    draws = [planted(f"kit-{k}", "A", right, n) for k in range(4)
             for n, right in enumerate((20, 21, 19))]
    draws += [planted(f"kit-{k}", "B", right, n) for k in range(4)
              for n, right in enumerate((21, 21, 22))]
    item = the(repeats.summary(draws))
    first, second = item["spread"]["A"]["total//value"], item["spread"]["B"]["total//value"]
    assert (first["low"], first["high"], first["of"]) == (76, 84, 88)
    assert (second["low"], second["high"]) == (84, 88)
    assert round(second["mean"] - first["mean"], 1) == 5.3  # 1.3 a kit, four kits
    assert shown(item) == 0
    said = repeats.lines([item])
    assert any("A against B: value: means 80.0 and 85.3: no difference shown" in line
               for line in said)
    # One replayed run would have shown 21 against 22: the spread is what the report reads.


def test_ranges_that_do_not_overlap_show_a_difference() -> None:
    draws = [planted("kit-0", "A", right, n) for n, right in enumerate((18, 19, 19))]
    draws += [planted("kit-0", "B", right, n) for n, right in enumerate((21, 21, 22))]
    item = the(repeats.summary(draws))
    assert shown(item) == -1
    assert shown(item, "class/rule_choice/value") == 0  # 10 of 10 in both: no difference
    assert any("A against B: value: means 18.7 and 21.3: B above" in line
               for line in repeats.lines([item]))
    # Planted: the same numbers touching at one point overlap, and claim nothing.
    touching = [planted("kit-0", "A", right, n) for n, right in enumerate((19, 20, 21))]
    touching += [planted("kit-0", "B", right, n) for n, right in enumerate((21, 22, 22))]
    assert shown(the(repeats.summary(touching))) == 0


def test_a_kit_with_fewer_than_three_fresh_runs_gives_no_range() -> None:
    draws = [planted("kit-0", "A", right, n) for n, right in enumerate((18, 18, 18))]
    draws += [planted("kit-0", "B", right, n) for n, right in enumerate((22, 22))]
    item = the(repeats.summary(draws))
    assert item["set"] == [] and item["differences"] == []
    assert item["short"] == [{"condition": "B", "kit": "kit-0", "counted": 2}]
    said = repeats.lines([item])
    assert any("under 3: no range, left out of the set" in line for line in said)
    assert any("no spread, no difference claimed" in line for line in said)
    # A second kit with three of each is the set; the short kit stays out of it.
    more = draws + [planted("kit-1", c, 20, n) for c in "AB" for n in range(3)]
    item = the(repeats.summary(more))
    assert item["set"] == ["kit-1"]
    assert item["spread"]["A"]["total//value"]["of"] == OF


def test_stored_and_replayed_runs_are_not_counted_as_fresh() -> None:
    draws = [planted("kit-0", "A", 20, n) for n in range(2)]
    draws += [planted("kit-0", "A", 22, 2, source="stored"),
              planted("kit-0", "A", 22, 3, source="replayed"),
              planted("kit-0", "A", 22, 4, source="unknown")]
    item = the(repeats.summary(draws))
    assert item["counted"] == 2 and item["set"] == []
    assert item["provenance"] == {"fresh": 2, "replayed": 1, "stored": 1, "unknown": 1}
    assert item["left_out"] == {"not fresh: replayed": 1, "not fresh: stored": 1,
                                "not fresh: unknown": 1}
    said = repeats.lines([item])
    assert all("provenance fresh 2, replayed 1, stored 1, unknown 1" in line for line in said)


def test_decisions_that_change_are_counted_by_unit_and_class() -> None:
    same = {("pop.saf", "adsl"): ("rule_choice", '{"value":"A"}'),
            ("tfl.n", "t_dm"): ("display", '{"value":"1"}')}
    other = {**same, ("pop.saf", "adsl"): ("rule_choice", '{"value":"B"}')}
    draws = [planted("kit-0", "A", 20, 0, given=same), planted("kit-0", "A", 20, 1, given=same),
             planted("kit-0", "A", 20, 2, given=other)]
    change = the(repeats.summary(draws))["changing"]["A"]
    assert change == {"changed": 1, "read": 2, "by_unit": {"adsl": 1},
                      "by_class": {"rule_choice": 1}}
    said = repeats.lines(repeats.summary(draws))
    line = next(line for line in said if "decisions change" in line)
    assert "1 of 2 decisions change between fresh runs; by unit: adsl 1; by class: " \
           "rule_choice 1" in line
    assert '"A"' not in line and '"B"' not in line  # the values are withheld
    unchanged = the(repeats.summary(draws[:2] + [planted("kit-0", "A", 20, 2, given=same)]))
    assert unchanged["changing"]["A"]["changed"] == 0


def test_runs_of_other_hashes_are_another_line() -> None:
    other = (*LINE[:5], "d" * 64, *LINE[6:])
    draws = [planted("kit-0", "A", 20, n) for n in range(3)]
    draws += [planted("kit-0", "B", 22, n, line=other) for n in range(3)]
    found = repeats.summary(draws)
    assert len(found) == 2
    assert all(item["differences"] == [] for item in found)  # one condition a line


def made(**more: object) -> dict:
    base = {"run": "A-1", "arm": "R", "stage": "C", "condition": "notes",
            "kit": {"id": "kit-0"}, "provenance": record.provenance("fresh"),
            "reader": {"adapter": "claude-code", "model": "m"},
            "end": {"result": True, "stopped": False}, "canary": {"hits": []},
            "inputs": {"selection": "docs", "trace": {"problems": []}}, "task_problems": [],
            "outputs": {"decisions.jsonl": {"lines": 3, "records": 3, "sha256": "d" * 64}}}
    return {**base, **more}


def decisions(lines: int | None, records: int | None) -> dict:
    return {"outputs": {"decisions.jsonl": {"lines": lines, "records": records,
                                            "sha256": None if lines is None else "d" * 64}}}


@pytest.mark.parametrize(("change", "reason"), [
    ({}, None),
    ({"provenance": record.provenance("stored", "k" * 64)}, "not fresh: stored"),
    ({"provenance": record.provenance("none")}, "not fresh: none"),
    ({"provenance": None}, "not fresh: unknown"),
    ({"failure": {"kind": "refusal"}}, "failed:refusal"),
    ({"reader": {"adapter": "api"}, "answers": {"records": 0}}, "not_read_back"),
    ({"canary": {"hits": ["x"]}}, "canary"),
    ({"inputs": {"selection": "docs", "trace": {"problems": ["opened gold"]}}}, "sealed"),
    ({"task_problems": ["a file"]}, "task_folder"),
    ({"end": {"result": False}}, "no_end"),
    ({"end": {"result": True, "stopped": True}}, "no_end"),
    # A CLI run that is no reading run, or one cut short, or not held (review of read-3a,
    # K1): the isolation probe, an error result, over its budget, the deny rules not in
    # force, a tool rewritten.
    ({"purpose": "probe"}, "probe"),
    ({"end": {"result": True, "is_error": True}}, "no_end"),
    ({"over_budget": ["usd: 6.1 is over the budget of 5.0"]}, "no_end"),
    ({"reader": {"adapter": "claude-code", "model": "m", "command_problems": ["no deny"]}},
     "command"),
    ({"tools_changed": ["bin/ask"]}, "tools"),
    # A CLI run whose decisions were not all read back (review of read-3a, K11):
    # the file missing, not UTF-8, a line that is not a JSON object, or a record that does
    # not show the file. The house default never stands in for a record lost.
    (decisions(None, None), "not_read_back"),
    (decisions(3, None), "not_read_back"),
    (decisions(3, 2), "not_read_back"),
    ({"outputs": {}}, "not_read_back"),
    # A record made before the amendment names no count of records: only a missing file shows.
    ({"outputs": {"decisions.jsonl": {"lines": 3, "sha256": "d" * 64}}}, None),
    # A model the price list lacks (K13): its own reason, not `no_end`; a run that did not
    # end gives `no_end` first.
    ({"over_budget": ["no price for claude-new-6"],
      "cost": {"unpriced_models": ["claude-new-6"]}}, "unpriced"),
    ({"over_budget": ["the harness stopped the reader at its time limit",
                      "no price for claude-new-6"], "end": {"result": True, "stopped": True},
      "cost": {"unpriced_models": ["claude-new-6"]}}, "no_end"),
    # A run over its turns or its USD that also used a model with no price (third pass,
    # K19): `no_end` first, as a run that did not end; `over_budget` writes the price first.
    ({"over_budget": ["no price for claude-new-6", "turns: 40 is over the budget of 30"],
      "cost": {"unpriced_models": ["claude-new-6"]}}, "no_end"),
    ({"over_budget": ["no price for claude-new-6", "usd: 6.1 is over the budget of 5.0"],
      "cost": {"unpriced_models": ["claude-new-6"]}}, "no_end"),
    # A key the task does not ask, or a key twice, in a CLI run's decisions (third pass,
    # K22): the reason `keys`, as an API run's `invalid_output` (ADR-037, decision 15).
    ({"key_problems": ["decisions.jsonl:4: a second record of pop.safety.rule (adsl)"]},
     "keys"),
    # A record made before the second amendment names no key problems: read as before.
    ({"key_problems": []}, None),
])
def test_why_a_run_is_left_out(change: dict, reason: str | None) -> None:
    given = made(**change)
    if change.get("provenance", 1) is None:
        given.pop("provenance")
    assert repeats.why_left_out(given) == reason


def test_the_provenance_of_a_record() -> None:
    assert record.provenance_of(made()) == {"source": "fresh", "id": None}
    assert record.provenance_of(made(), "R-kept") == {"source": "replayed", "id": "R-kept"}
    old = made()
    old.pop("provenance")
    assert record.provenance_of(old) == {"source": "unknown", "id": None}
    assert record.provenance_text(record.provenance("stored", "ab" * 32)) == "stored abababababab"
    assert record.provenance_text({"source": "unknown"}).startswith("unknown (a record made")
    with pytest.raises(ValueError):
        record.provenance("cached")


def test_a_kept_run_is_read_as_replayed(tmp_path) -> None:
    folder = tmp_path / "R-task"
    folder.mkdir()
    (folder / runs.RUN_JSON).write_text(json.dumps(made()), encoding="ascii")
    assert runs.provenance(folder)["source"] == "fresh"
    (folder / "binding.json").write_text("{}", encoding="ascii")
    assert runs.provenance(folder) == {"source": "replayed", "id": "R-task"}


def test_a_failed_run_of_either_reader_has_no_score(tmp_path) -> None:
    assert runs.no_score(made()) is None
    assert runs.no_score(made(failure={"kind": "canary"})).startswith("failed: canary")
    # A CLI run names no failure: a leak, a sealed build, a run cut short are refused by
    # what its record holds, through every entry point (review of read-3a, K3).
    for change, words in (({"canary": {"hits": ["x"]}}, "canary: "),
                          ({"inputs": {"trace": {"problems": ["opened gold"]}}}, "sealed: "),
                          ({"end": {"result": False}}, "no_end: "),
                          ({"purpose": "probe"}, "probe: not a reading run: no score")):
        folder = tmp_path / f"R-{words.split(':')[0]}"
        folder.mkdir()
        (folder / runs.RUN_JSON).write_text(json.dumps(made(**change)), encoding="ascii")
        assert runs.score(tmp_path, tmp_path / "no-kit", folder)[0].startswith(words)
    told = made(kit={"id": scorepilot.KIT, "split": pilot.SPLIT}, end={"result": False})
    (tmp_path / "pilot-run").mkdir()
    (tmp_path / "pilot-run" / runs.RUN_JSON).write_text(json.dumps(told), encoding="ascii")
    assert pilot.score(tmp_path, tmp_path / "pilot-run")[0].startswith("no_end: ")
    folder = tmp_path / "A-run"
    folder.mkdir()
    (folder / runs.RUN_JSON).write_text(json.dumps(made(failure={"kind": "no_key"})),
                                        encoding="ascii")
    # No kit is read: the refusal comes first.
    assert runs.score(tmp_path, tmp_path / "no-kit", folder)[0].startswith("failed: no_key")


def test_a_decisions_file_not_read_back_and_an_unpriced_model_are_named() -> None:
    """Review of read-3a, K11 and K13: what `no_score` gives for each."""
    said = "not read back: no score ({})"
    assert runs.no_score(made(**decisions(3, 2))) == said.format(
        "1 of 3 lines of out/decisions.jsonl are not JSON objects")
    assert runs.no_score(made(**decisions(None, None))) == said.format(
        "out/decisions.jsonl is missing")
    assert runs.no_score(made(**decisions(3, None))) == said.format(
        "out/decisions.jsonl is not UTF-8")
    assert runs.no_score(made(outputs={})) == said.format(
        "the record does not show out/decisions.jsonl read back")
    # The API reader's words stand as they were (ADR-037, decision 10).
    assert runs.no_score(made(reader={"adapter": "api"}, answers={"records": 0})) == \
        said.format("the record does not show every answer read back into output files")
    assert runs.no_score(made(over_budget=["no price for claude-new-6"],
                              cost={"unpriced_models": ["claude-new-6"]})) == \
        "unpriced: no price for claude-new-6: no score"


def charge(folder, usd: float = 0.5, unpriced: tuple = ()) -> None:
    folder.mkdir(parents=True)
    given = {"arm": "R", "reader": {"adapter": "claude-code"},
             "provenance": record.provenance("fresh"),
             "cost": {"usd": usd, "unpriced_models": list(unpriced)}}
    (folder / runs.RUN_JSON).write_text(json.dumps(given), encoding="ascii")


def test_a_run_whose_record_was_never_written_is_charged_at_its_budget(tmp_path) -> None:
    """Review of read-3a, K12: run.json is written last; the mark a run of a
    model leaves before its reader starts is charged at the run's budget until then."""
    runs_dir = tmp_path / "runs"
    charge(runs_dir / "R-a", 0.5)
    (runs_dir / "R-b").mkdir()
    (runs_dir / "R-b" / runs.STARTED_JSON).write_text(json.dumps(
        {"arm": "R", "adapter": "claude-code", "budget_usd": 1.5}), encoding="ascii")
    (runs_dir / "R-c").mkdir()  # an empty folder costs nothing
    assert runs.charged(runs_dir / "R-b") == 1.5
    assert runs.spent(runs_dir) == (2.0, 1.5, 2)
    # When run.json is there, it is what counts: a harness stopped after the record and
    # before the mark was removed leaves a run counted once, at what it cost.
    charge(runs_dir / "R-d", 0.7)
    (runs_dir / "R-d" / runs.STARTED_JSON).write_text(json.dumps(
        {"arm": "R", "adapter": "claude-code", "budget_usd": 1.5}), encoding="ascii")
    assert runs.charged(runs_dir / "R-d") == 0.7
    assert runs.spent(runs_dir) == (2.7, 1.5, 3)
    # A mark that names no budget: what the run cost is not known, and the cap is not held.
    (runs_dir / "R-c" / runs.STARTED_JSON).write_text("{}", encoding="ascii")
    with pytest.raises(runs.RunError, match="not the mark of a run"):
        runs.spent(runs_dir)


def test_under_a_cap_a_run_whose_cost_is_not_known_stops_the_series(tmp_path) -> None:
    """Review of read-3a, K13: a charged run that used a model the price list
    lacks cost more than its record says, so the cap cannot be held: no next run starts
    under a cap until the price is added or the run moved away."""
    runs_dir = tmp_path / "runs"
    charge(runs_dir / "R-a")
    charge(runs_dir / "R-b", unpriced=("claude-new-6",))
    _, refused = runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])
    assert refused is not None and "R-b used claude-new-6, which has no price" in refused
    shutil.rmtree(runs_dir / "R-b")
    assert runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])[1] is None


def record_in(folder, **more: object) -> None:
    """The record of a fresh CLI run of arm R with a budget of USD 1.5, changed by `more`."""
    folder.mkdir(parents=True)
    given = {"arm": "R", "reader": {"adapter": "claude-code"},
             "provenance": record.provenance("fresh"),
             "budget": {"turns": 30, "seconds": 5, "usd": 1.5},
             "cost": {"usd": 0.0, "unpriced_models": []}, **more}
    (folder / runs.RUN_JSON).write_text(json.dumps(given), encoding="ascii")


def assistant(ident: str, output: int, model: str = record.MODEL) -> dict:
    """An assistant event of a CLI's transcript, with the usage of its message."""
    return {"type": "assistant", "message": {"id": ident, "model": model, "usage": {
        "input_tokens": 0, "output_tokens": output, "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0}}}


def test_a_cli_run_with_no_result_event_is_charged_the_most_it_could_have_cost(
        tmp_path) -> None:
    """Review of read-3a, third pass, K17: a CLI run of a model stopped at its time limit
    has no result event, so its record says USD 0.0. It is charged its budget, or what its
    transcript's assistant messages cost when that is more (each message once, by its id),
    never less than its record's figure; the record stays as written. A run that ended,
    an API run and a record with no `end` are charged their `cost.usd`, as before."""
    runs_dir = tmp_path / "runs"
    record_in(runs_dir / "R-a", end={"result": False, "stopped": True})
    assert runs.charged(runs_dir / "R-a") == 1.5
    record_in(runs_dir / "R-b", end={"result": False, "stopped": True})
    events = [assistant("msg-1", 100_000), assistant("msg-1", 100_000),  # one message
              assistant("msg-2", 10)]
    (runs_dir / "R-b" / "transcript.jsonl").write_text(
        "".join(json.dumps(event) + "\n" for event in events), encoding="ascii")
    usd = round(100_010 * record.PRICES[record.MODEL][1] / 1_000_000, 6)
    assert usd > 1.5 and runs.charged(runs_dir / "R-b") == usd
    record_in(runs_dir / "R-c", end={"result": False}, cost={"usd": 2.0, "unpriced_models": []})
    assert runs.charged(runs_dir / "R-c") == 2.0
    record_in(runs_dir / "R-d", end={"result": True}, cost={"usd": 0.3, "unpriced_models": []})
    assert runs.charged(runs_dir / "R-d") == 0.3
    record_in(runs_dir / "R-e", reader={"adapter": "api"}, end={"result": False},
              cost={"usd": 0.2, "unpriced_models": []})
    assert runs.charged(runs_dir / "R-e") == 0.2
    record_in(runs_dir / "R-f", cost={"usd": 0.4, "unpriced_models": []})  # no `end`
    assert runs.charged(runs_dir / "R-f") == 0.4
    assert json.loads((runs_dir / "R-a" / runs.RUN_JSON).read_text(
        encoding="ascii"))["cost"]["usd"] == 0.0
    assert runs.spent(runs_dir) == (round(1.5 + usd + 2.0 + 0.3 + 0.2 + 0.4, 6), usd, 6)
    # A model of the transcript with no price: what the run cost is not known, and a
    # capped series stops, as for a record that names one (K13).
    record_in(runs_dir / "R-g", end={"result": False, "stopped": True})
    (runs_dir / "R-g" / "transcript.jsonl").write_text(
        json.dumps(assistant("msg-3", 10, "claude-new-6")) + "\n", encoding="ascii")
    _, refused = runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])
    assert refused is not None and "R-g used claude-new-6, which has no price" in refused


def test_a_cli_run_with_no_result_event_and_no_budget_stops_a_capped_series(
        tmp_path) -> None:
    """Review of read-3a, third pass, K17, failing closed (the base session's edit of the
    second amendment): a run with no result event whose record names no `budget.usd` has a
    cost that is not known, so a capped series stops, as for K13, until the run is moved
    away; the refusal names the run and the one way out."""
    for budget in ({"turns": 30, "seconds": 5}, None):
        runs_dir = tmp_path / ("runs-none" if budget is None else "runs-no-usd")
        charge(runs_dir / "R-a")
        record_in(runs_dir / "R-h", end={"result": False, "stopped": True}, budget=budget)
        assert runs.unpriced_runs(runs_dir) == ["R-h has no result event and no budget.usd"]
        _, refused = runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])
        assert refused is not None and refused.startswith(
            "R-h has no result event and no budget.usd: what it cost is not known")
        assert refused.endswith("move the run away, which takes its whole cost off the cap")
        assert "add the price" not in refused
        shutil.rmtree(runs_dir / "R-h")
        assert runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])[1] is None


def test_a_folder_with_a_mark_and_no_record_is_listed_as_left_out(tmp_path) -> None:
    """Review of read-3a, third pass, K17: a run of a model whose harness stopped before
    its record (the mark, no run.json) is charged at its budget (K12), and `run repeats`
    lists it as left out, `no_record`, where it listed nothing."""
    runs_dir = tmp_path / "runs"
    (runs_dir / "R-x").mkdir(parents=True)
    (runs_dir / "R-x" / runs.STARTED_JSON).write_text(json.dumps(
        {"arm": "R", "adapter": "claude-code", "budget_usd": 1.5}), encoding="ascii")
    (tmp_path / "kits").mkdir()
    found = repeats.collect(tmp_path, [runs_dir], tmp_path / "kits")
    assert [(item.run, item.left_out) for item in found] == [("R-x", "no_record")]
    assert any("left out: no_record 1" in line
               for line in repeats.lines(repeats.summary(found)))


def test_a_price_added_after_the_run_lifts_the_stop_and_charges_the_whole_cost(
        tmp_path, monkeypatch) -> None:
    """Review of read-3a, third pass, K18: a run that used a model with no price stops a
    capped series. Adding the price lifts the stop, and the run is charged its whole cost
    at the prices of the checkout that charges it (its record stays as written); moving the
    run away lifts it too and takes its whole cost off the cap, which the refusal says."""
    runs_dir = tmp_path / "runs"
    charge(runs_dir / "R-a")
    tokens = {"claude-new-6": {"input": 0, "output": 100_000, "cache_write": 0,
                               "cache_read": 0},
              record.MODEL: {"input": 0, "output": 10_000, "cache_write": 0, "cache_read": 0}}
    known = round(10_000 * record.PRICES[record.MODEL][1] / 1_000_000, 6)
    record_in(runs_dir / "R-b", end={"result": True},
              cost={"usd": known, "unpriced_models": ["claude-new-6"],
                    "tokens_by_model": tokens})
    _, refused = runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])
    assert refused is not None and "R-b used claude-new-6, which has no price" in refused
    assert "takes its whole cost off the cap" in refused
    monkeypatch.setitem(record.PRICES, "claude-new-6", record.PRICES[record.MODEL])
    assert runs.unpriced_runs(runs_dir) == []
    assert runs.charged(runs_dir / "R-b") == round(110_000 * record.PRICES[record.MODEL][1]
                                                   / 1_000_000, 6) > known
    assert runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])[1] is None


def test_a_run_priced_again_is_never_charged_less_than_its_recorded_cost(
        tmp_path, monkeypatch) -> None:
    """Review of read-3a, fourth pass, K25: a run priced again from its tokens by model
    (K18) is charged its record's `cost.usd` when that is more: ADR-038, second amendment,
    item 2, "never charges less than its `cost.usd`"."""
    runs_dir = tmp_path / "runs"
    tokens = {"claude-new-6": {"input": 0, "output": 1_000, "cache_write": 0,
                               "cache_read": 0}}
    record_in(runs_dir / "R-b", end={"result": True},
              cost={"usd": 3.0, "unpriced_models": ["claude-new-6"],
                    "tokens_by_model": tokens})
    monkeypatch.setitem(record.PRICES, "claude-new-6", record.PRICES[record.MODEL])
    assert record.priced(tokens) == (round(1_000 * record.PRICES[record.MODEL][1]
                                           / 1_000_000, 6), [])
    assert runs.charged(runs_dir / "R-b") == 3.0


def test_a_transcript_line_that_is_json_but_not_an_object_is_passed_over() -> None:
    """Review of read-3a, fourth pass, K24: a line of a transcript that decodes to a list,
    a number or null is not an event; the cost of a run with no result event is read past
    it."""
    lines = ["[]", "null", "3", json.dumps(assistant("m1", 2_000))]
    assert record.transcript_tokens(lines) == {
        record.MODEL: {"input": 0, "output": 2_000, "cache_write": 0, "cache_read": 0}}


def test_a_mark_cut_short_is_still_listed_as_no_record(tmp_path) -> None:
    """Review of read-3a, fourth pass, K24: a mark cut short (the harness stopped while it
    wrote started.json) leaves the folder listed as `no_record` by `run repeats`."""
    runs_dir = tmp_path / "runs"
    (runs_dir / "R-x").mkdir(parents=True)
    (runs_dir / "R-x" / runs.STARTED_JSON).write_text('{"arm": "R", "adap', encoding="ascii")
    (tmp_path / "kits").mkdir()
    found = repeats.collect(tmp_path, [runs_dir], tmp_path / "kits")
    assert [(item.run, item.left_out) for item in found] == [("R-x", "no_record")]


def test_a_kept_run_is_never_counted_as_fresh_and_a_run_is_read_on_its_own_kit(
        tmp_path, monkeypatch) -> None:
    """Review of read-3a, K2 and K9: the provenance is read from the folder (a kept run is
    `replayed`, whatever its record says); a counted run needs its kit, the same kit, and a
    gold the scorer builds."""
    runs_dir, kits = tmp_path / "runs", tmp_path / "kits"
    folder = runs_dir / "R-task"
    folder.mkdir(parents=True)
    kits.mkdir()
    (folder / runs.RUN_JSON).write_text(json.dumps(made()), encoding="ascii")
    (folder / "binding.json").write_text("{}", encoding="ascii")

    def read() -> list[tuple[str, str | None]]:
        return [(item.source, item.left_out) for item in repeats.collect(tmp_path, [runs_dir],
                                                                         kits)]

    assert read() == [("replayed", "not fresh: replayed")]
    (folder / "binding.json").unlink()
    assert read() == [("fresh", "kit_missing")]
    (kits / "kit-0").mkdir()
    (kits / "kit-0" / "kit.yaml").write_text("id: kit-0\n", encoding="ascii")
    assert read() == [("fresh", "kit_differs")]
    told = made(kit={"id": "kit-0", "kit_yaml_sha256": sha256_file(kits / "kit-0" / "kit.yaml")})
    (folder / runs.RUN_JSON).write_text(json.dumps(told), encoding="ascii")
    monkeypatch.setattr(runs, "machine_for", lambda root, kit_dir: (None, None, ["differs"]))
    assert read() == [("fresh", "no_gold")]


def test_a_line_of_a_unit_says_how_many_of_the_set_are_seen() -> None:
    """Review pass 4 of exam-1, P4-F3 (PLAN.md 6.7, ADR-041 decision 8): each score line of
    a unit says how many kits of the set the seen list marks for that unit; a kit seen for
    another unit, or out of the set, does not count."""
    seeds = {f"kit-{k}": f"{k + 1:064x}" for k in range(5)}
    draws = [planted(f"kit-{k}", "A", 20, n) for k in range(4) for n in range(3)]
    draws += [planted("kit-4", "A", 20, 0)]  # one run: kit-4 is out of the set
    for item in draws:
        item.seed = seeds[item.kit]
    rows = [{"kit": seeds["kit-1"], "unit": "adsl"}, {"kit": seeds["kit-2"], "unit": "adsl"},
            {"kit": seeds["kit-3"], "unit": "adae"}, {"kit": seeds["kit-4"], "unit": "adsl"}]
    item = the(repeats.summary(draws, rows))
    assert item["set"] == ["kit-0", "kit-1", "kit-2", "kit-3"]
    assert item["seen"] == {"adsl": {"seen": 2, "of": 4}}
    said = repeats.lines([item])
    assert "A: value, unit adsl: mean 80.0, range 80 to 80 of 88, seen 2 of 4 kits; " \
           "provenance fresh 13" in [line.strip() for line in said]
    assert not any("seen" in line for line in said if ", unit " not in line)
    unseen = the(repeats.summary(draws))
    assert unseen["seen"] == {"adsl": {"seen": 0, "of": 4}}
    assert any("unit adsl" in line and "seen 0 of 4 kits" in line
               for line in repeats.lines([unseen]))


def test_run_repeats_reads_the_kit_seed_and_the_checkouts_seen_list(tmp_path,
                                                                     monkeypatch) -> None:
    """P4-F3: a run carries the seed_sha256 of its kit, and `specfirst run repeats` holds
    the lines by unit to the checkout's seen list (kits/seen.yaml)."""
    from specfirst.gen import splits

    runs_dir, kits = tmp_path / "runs", tmp_path / "kits"
    folder = runs_dir / "R-task"
    folder.mkdir(parents=True)
    (kits / "kit-0").mkdir(parents=True)
    seed = "a" * 64
    (kits / "kit-0" / "kit.yaml").write_text(f"id: kit-0\nseed_sha256: {seed}\n",
                                             encoding="ascii")
    told = made(kit={"id": "kit-0", "kit_yaml_sha256": sha256_file(kits / "kit-0" / "kit.yaml")})
    (folder / runs.RUN_JSON).write_text(json.dumps(told), encoding="ascii")
    monkeypatch.setattr(runs, "machine_for", lambda root, kit_dir: (None, None, ["differs"]))
    assert [item.seed for item in repeats.collect(tmp_path, [runs_dir], kits)] == [seed]
    given: list = []
    monkeypatch.setattr(splits, "load", lambda root: [{"kit": seed, "unit": "adsl"}])
    monkeypatch.setattr(repeats, "summary", lambda draws, rows=(): given.append(rows) or [])
    assert command.main(tmp_path, ["repeats", "--runs", str(runs_dir), "--kits",
                                   str(kits)]) == 0
    assert given == [[{"kit": seed, "unit": "adsl"}]]


def test_the_line_of_a_record() -> None:
    """Review of read-3a, K7 and K9: the line is read from records; the kit and the
    condition are not part of it, the hashes and the reader's version are."""
    api_run = made(reader={"adapter": "api", "model": "m"},
                   api={"adapter_version": "api-1", "answer_mode": "schema"})
    assert repeats.line_of(api_run) == repeats.line_of(
        {**api_run, "kit": {"id": "kit-9"}, "condition": "catalog", "run": "B-2"})
    for change in ({"core": "d" * 64}, {"stage": "T"},
                   {"api": {"adapter_version": "api-2", "answer_mode": "schema"}},
                   {"api": {"adapter_version": "api-1", "answer_mode": "free_text_fallback"}}):
        assert repeats.line_of({**api_run, **change}) != repeats.line_of(api_run), change
    cli = made(reader={"adapter": "claude-code", "model": "m", "cli_version": "2.1.0"})
    assert repeats.line_of(cli) != repeats.line_of(
        made(reader={"adapter": "claude-code", "model": "m", "cli_version": "2.2.0"}))


def test_a_condition_with_no_counted_run_does_not_empty_the_set() -> None:
    """Review of read-3a, K10: a replay folder given beside a live one."""
    draws = [planted("kit-0", "A", right, n) for n, right in enumerate((18, 19, 20))]
    draws += [planted("kit-0", "B", 22, n, source="stored") for n in range(3)]
    item = the(repeats.summary(draws))
    assert item["conditions"] == ["A"] and item["uncounted"] == ["B"]
    assert item["set"] == ["kit-0"] and item["spread"]["A"]["total//value"]["low"] == 18
    assert any("condition B: no fresh run counted" in line for line in repeats.lines([item]))
    # Planted: a line with no counted run (a replay folder alone) has no set, not every
    # kit (the first run of the gate read-3a).
    alone = the(repeats.summary(draws[3:]))
    assert alone["counted"] == 0 and alone["conditions"] == [] and alone["set"] == []
    assert alone["differences"] == [] and alone["changing"] == {}


def test_what_a_cap_charges(tmp_path) -> None:
    """Review of read-3a, K4: a model's run of arm R that is fresh or of unknown
    provenance (made before read-3a) is charged; a stub's, a kept or a stored run, and
    arm S, are not."""
    old = made(cost={"usd": 3.0})
    old.pop("provenance")
    for name, given, kept in (
            ("R-fresh", made(cost={"usd": 1.0}), False),
            ("R-old", old, False),
            ("R-stub", made(cost={"usd": 9.0}, reader={"adapter": "stub", "model": "m"}), False),
            ("R-kept", made(cost={"usd": 9.0}), True),
            ("R-stored", made(cost={"usd": 9.0},
                              provenance=record.provenance("stored", "k")), False),
            ("S-arm", made(cost={"usd": 9.0}, arm="S"), False)):
        (tmp_path / name).mkdir()
        (tmp_path / name / runs.RUN_JSON).write_text(json.dumps(given), encoding="ascii")
        if kept:
            (tmp_path / name / "binding.json").write_text("{}", encoding="ascii")
    assert runs.spent(tmp_path) == (4.0, 3.0, 2)
    # Planted: a run that fits the cap to the cent starts (2.1 + 1.8 is not 3.9 in
    # floating point); a cent less refuses it.
    assert runs.cap_problem(3.9, 2.1, 0.9) is None and runs.cap_problem(3.89, 2.1, 0.9)
    assert [runs.charged(tmp_path / name) for name in ("R-fresh", "R-old", "R-stub")] == [
        1.0, 3.0, None]
    budget, refused = runs.cap_budget(tmp_path, 10.0, record.BUDGETS["R"])
    assert refused is None and budget.usd == min(record.BUDGETS["R"].usd, 6.0)
    budget, refused = runs.cap_budget(tmp_path, 9.9, record.BUDGETS["R"])
    assert refused and "(2 charged runs of arm R in" in refused


def test_the_budget_rule_holds_for_every_repeat(tmp_path) -> None:
    for number, usd in enumerate((0.8, 0.7, 0.9)):
        folder = tmp_path / f"R-task-r{number}"
        folder.mkdir()
        (folder / runs.RUN_JSON).write_text(json.dumps(made(cost={"usd": usd})),
                                            encoding="ascii")
    stored = tmp_path / "R-task-r9"
    stored.mkdir()
    (stored / runs.RUN_JSON).write_text(json.dumps(made(
        cost={"usd": 5.0}, provenance=record.provenance("stored", "k"))), encoding="ascii")
    spent, dearest, count = runs.spent(tmp_path)
    assert (spent, dearest, count) == (2.4, 0.9, 3)
    assert runs.cap_problem(4.2, spent, dearest) is None  # 2.4 + twice 0.9: at the cap
    refused = runs.cap_problem(4.1, spent, dearest)
    assert refused and "would pass the cap of USD 4.10" in refused
    assert runs.cap_problem(1.0, 0.0, 0.0) is None  # the first run: USD 1 held
    assert runs.cap_problem(0.9, 0.0, 0.0)


def test_run_arm_refuses_over_the_cap_before_anything_starts(tmp_path, monkeypatch,
                                                             capsys) -> None:
    runs_dir = tmp_path / "runs"
    (runs_dir / "R-task").mkdir(parents=True)
    (runs_dir / "R-task" / runs.RUN_JSON).write_text(json.dumps(made(cost={"usd": 3.0})),
                                                     encoding="ascii")
    started = []
    monkeypatch.setattr(runs, "run", lambda *a, **k: started.append(1))
    code = command.main(tmp_path, ["arm", str(tmp_path / "kit"), "--arm", "R", "--tasks",
                                   str(tmp_path / "tasks"), "--runs", str(runs_dir),
                                   "--cap", "8", "--repeat", "1"])
    assert code == 2 and not started
    assert "refused: USD 3.00 spent, and USD 6.00 held" in capsys.readouterr().out
