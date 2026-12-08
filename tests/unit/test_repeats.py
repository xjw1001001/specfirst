"""The spread of fresh runs and the provenance of a run (issue #40; ADR-038). Each check
is planted first (rule R5): a difference inside the ranges, a short group, a stored run
among fresh ones, a changing decision."""

from __future__ import annotations

import json

import pytest

from specfirst.harness import command, record, repeats, runs

LINE = ("R", "C", "api", "claude-test", '"docs"', "c" * 64, "m" * 64, '{"adsl":"u"}')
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
            "inputs": {"selection": "docs", "trace": {"problems": []}}, "task_problems": []}
    return {**base, **more}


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
    folder = tmp_path / "A-run"
    folder.mkdir()
    (folder / runs.RUN_JSON).write_text(json.dumps(made(failure={"kind": "no_key"})),
                                        encoding="ascii")
    # No kit is read: the refusal comes first.
    assert runs.score(tmp_path, tmp_path / "no-kit", folder)[0].startswith("failed: no_key")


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
