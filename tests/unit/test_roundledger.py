"""The kit sets of two rounds of a line are equal or share no kit (review N5 of read-1d;
docs/decisions/ADR-046.md, decision 8): the ledger of kit sets outside every checkout.

No kit and no run: records and kit sets written by hand. Each refusal is planted first
(rule R5): an overlap without equality, a missing and an empty ledger for a unit and split
that have a committed round, a line edited after the fact, a ledger without the line of a
committed round, a ledger inside the checkout. No message names a kit.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from specfirst.score import roundcheck, roundledger, rounds

UNIT = "tfl-ae-summary"
DOCS_S = ("docs", "S", "C", "notes", "none", None)
DOCS_R = ("docs", "R", "C", "notes", "claude-code", "a-model")
FIRST = [f"sfaaaa{n:02d}" for n in range(5)]     # the kits of round 1
SECOND = [f"sfbbbb{n:02d}" for n in range(5)]    # another five kits
MIXED = FIRST[:4] + SECOND[:1]                    # four of round 1 and one more
EVERY_KIT = FIRST + SECOND


HELD_BY = {"train": None, "sealed": "seeds"}  # dev and test: "ledger" (`round record`)


def _record(number: int, split: str, kit_sets: dict[tuple, list[str]],
            unit: str = UNIT, held: str | None = "") -> dict:
    """The fields of a round record that the ledger reads."""
    held = HELD_BY.get(split, "ledger") if held == "" else held
    return {"unit": unit, "round": number,
            "conditions": {"split": split, "kit_sets": held},
            "lines": [{**dict(zip(rounds.KEY_FIELDS, key, strict=True)), "kits": len(kits)}
                      for key, kits in sorted(kit_sets.items(), key=repr)]}


def _ledger(tmp_path: Path, *rounds_written: tuple[int, str, dict]) -> Path:
    path = tmp_path / "outside" / "rounds.ledger.jsonl"
    path.parent.mkdir(exist_ok=True)
    for number, split, kit_sets in rounds_written:
        roundledger.append(path, UNIT, split, number, kit_sets)
    return path


def _before(tmp_path: Path, path: Path | None, number: int, split: str, kit_sets: dict,
            committed: list[dict]) -> tuple[list[str], str | None]:
    root = tmp_path / "checkout"
    root.mkdir(exist_ok=True)
    return roundledger.before_write(root, path, _record(number, split, kit_sets), kit_sets,
                                    committed)


def _no_kit_in(problems: list[str]) -> None:
    for problem in problems:
        assert not any(kit in problem for kit in EVERY_KIT), problem


# ---- the ledger: one canonical line per round, chained ----------------------------------


def test_a_ledger_line_names_its_count_the_hash_before_it_and_the_sorted_kits(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: list(reversed(FIRST))}),
                   (2, "dev", {DOCS_S: SECOND}))
    raw = path.read_bytes()
    lines = raw.decode("ascii").splitlines(keepends=True)
    first, second = (json.loads(line) for line in lines)
    assert first["count"] == 0 and second["count"] == 1
    assert first["before"] == roundledger.sha256_of(b"")
    assert second["before"] == roundledger.sha256_of(lines[0].encode("ascii"))
    assert first["lines"][0]["kits"] == sorted(FIRST)
    assert lines[0] == json.dumps(first, sort_keys=True, ensure_ascii=True,
                                  separators=(",", ":")) + "\n"
    entries, problems = roundledger.read(path)
    assert problems == [] and [entry["round"] for entry in entries] == [1, 2]


# ---- the rule: equal or disjoint ---------------------------------------------------------


def test_a_kit_set_that_overlaps_an_earlier_round_of_the_line_without_being_equal_is_refused(
        tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    committed = [_record(1, "dev", {DOCS_S: FIRST})]
    problems, _ = _before(tmp_path, path, 2, "dev", {DOCS_S: MIXED}, committed)
    assert len(problems) == 1
    assert "4 of its 5 kits" in problems[0] and "round 001" in problems[0]
    _no_kit_in(problems)


@pytest.mark.parametrize("kits", [FIRST, SECOND], ids=["equal", "disjoint"])
def test_an_equal_or_a_disjoint_kit_set_is_taken(tmp_path, kits):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    committed = [_record(1, "dev", {DOCS_S: FIRST})]
    assert _before(tmp_path, path, 2, "dev", {DOCS_S: kits}, committed) == ([], None)


def test_the_rule_holds_per_line_unit_and_split(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    committed = [_record(1, "dev", {DOCS_S: FIRST})]
    # another line of the same round's kits: no earlier round of that line
    assert _before(tmp_path, path, 2, "dev", {DOCS_R: MIXED}, committed)[0] == []
    # another split
    assert _before(tmp_path, path, 2, "test", {DOCS_S: MIXED}, committed)[0] == []
    # a train round is exempt and a sealed round holds the rule through exam-2: no ledger
    for split in ("train", "sealed"):
        assert _before(tmp_path, None, 2, split, {DOCS_S: MIXED}, committed) == ([], None)


def test_check_finds_every_pair_of_rounds_of_a_line_that_overlap(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}), (2, "dev", {DOCS_S: SECOND}),
                   (3, "dev", {DOCS_S: MIXED}))
    committed = [_record(n, "dev", {DOCS_S: kits})
                 for n, kits in ((1, FIRST), (2, SECOND), (3, MIXED))]
    problems = roundledger.check(path, committed)
    assert len(problems) == 2           # round 3 against round 1 and against round 2
    assert all("round 003" in problem for problem in problems)
    _no_kit_in(problems)


# ---- a missing, an empty or a short ledger ----------------------------------------------


@pytest.mark.parametrize("state", ["missing", "empty", "no path"])
def test_a_missing_or_empty_ledger_is_refused_when_the_unit_and_split_have_a_round(
        tmp_path, state):
    path = tmp_path / "outside" / "rounds.ledger.jsonl"
    path.parent.mkdir()
    if state == "empty":
        path.write_bytes(b"")
    committed = [_record(1, "dev", {DOCS_S: FIRST})]
    problems, note = _before(tmp_path, None if state == "no path" else path, 2, "dev",
                             {DOCS_S: SECOND}, committed)
    assert len(problems) == 1 and note is None
    if state != "no path":
        assert "restore the ledger or start a new split" in problems[0]
        assert not path.exists() or path.read_bytes() == b""


def test_a_missing_ledger_is_started_for_the_first_round_of_a_unit_and_split(tmp_path):
    path = tmp_path / "outside" / "rounds.ledger.jsonl"
    path.parent.mkdir()
    committed = [_record(1, "test", {DOCS_S: FIRST})]    # of another split
    problems, note = _before(tmp_path, path, 1, "dev", {DOCS_S: FIRST}, committed)
    assert problems == [] and note is not None and "started" in note


def test_the_ledger_holds_only_rounds_whose_kit_sets_it_holds(tmp_path):
    """A round the exam job writes ("seeds": a dev or test seed of kits/seeds/, every
    sealed round) holds the rule through exam-2 (ADR-041): it needs no ledger, has no line
    in one, and is no earlier round of a line (ADR-046, decision 8)."""
    path = tmp_path / "outside" / "rounds.ledger.jsonl"
    path.parent.mkdir()
    seeds = [_record(1, "dev", {DOCS_S: FIRST}, held="seeds"),
             _record(2, "sealed", {DOCS_S: FIRST})]
    assert _before(tmp_path, None, 3, "dev", {DOCS_S: MIXED}, seeds)[0] != []  # "ledger"
    seeds_round = _record(3, "dev", {DOCS_S: MIXED}, held="seeds")
    assert roundledger.before_write(tmp_path, None, seeds_round, {DOCS_S: MIXED},
                                    seeds) == ([], None)
    problems, note = _before(tmp_path, path, 3, "dev", {DOCS_S: MIXED}, seeds)
    assert problems == [] and "started" in note
    roundledger.append(path, UNIT, "dev", 3, {DOCS_S: MIXED})
    assert roundledger.check(path, seeds + [_record(3, "dev", {DOCS_S: MIXED})]) == []


def test_a_ledger_without_the_line_of_a_committed_round_is_refused(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    committed = [_record(1, "dev", {DOCS_S: FIRST}), _record(2, "dev", {DOCS_S: SECOND})]
    problems, _ = _before(tmp_path, path, 3, "dev", {DOCS_S: SECOND}, committed)
    assert any("no line for round 002" in problem for problem in problems)
    assert any("no line for round 002" in problem for problem in roundledger.check(
        path, committed))


def test_a_ledger_line_that_disagrees_with_its_committed_record_is_refused(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST[:4]}))
    committed = [_record(1, "dev", {DOCS_S: FIRST})]      # five kits in the record
    problems = roundledger.check(path, committed)
    assert len(problems) == 1 and "differs from its committed record" in problems[0]


def test_a_round_written_twice_into_the_ledger_is_refused(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    problems, _ = _before(tmp_path, path, 1, "dev", {DOCS_S: FIRST},
                          [_record(1, "dev", {DOCS_S: FIRST})])
    assert any("in the ledger already" in problem for problem in problems)


# ---- a line edited after the fact --------------------------------------------------------


def _edited(path: Path, at: int, change) -> None:
    lines = path.read_bytes().decode("ascii").splitlines(keepends=True)
    entry = json.loads(lines[at])
    change(entry)
    lines[at] = json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n"
    path.write_bytes("".join(lines).encode("ascii"))


def _swap_a_kit(entry: dict) -> None:
    entry["lines"][0]["kits"] = sorted(entry["lines"][0]["kits"][1:] + ["sfcccc00"])


def test_a_line_edited_after_the_fact_breaks_the_chain_of_the_lines_after_it(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}), (2, "dev", {DOCS_S: SECOND}))
    _edited(path, 0, _swap_a_kit)
    _, problems = roundledger.read(path)
    assert problems == ["ledger line 2: `before` is not the SHA-256 of the lines before it "
                        "(a line before it was changed)"]
    committed = [_record(1, "dev", {DOCS_S: FIRST}), _record(2, "dev", {DOCS_S: SECOND})]
    assert roundledger.check(path, committed) == problems
    assert _before(tmp_path, path, 3, "dev", {DOCS_S: SECOND}, committed)[0] == problems


@pytest.mark.parametrize(("change", "words"), [
    (lambda entry: entry.update(count=5), "`count` is not the number of lines before it"),
    (lambda entry: entry.update(round="one"), "not a line of the ledger"),
])
def test_a_line_whose_own_fields_were_changed_is_refused(tmp_path, change, words):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    _edited(path, 0, change)
    _, problems = roundledger.read(path)
    assert problems and words in problems[0]


def test_a_line_not_in_the_canonical_form_is_refused(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    entry = json.loads(path.read_text(encoding="ascii"))
    path.write_text(json.dumps(entry, sort_keys=True) + "\n", encoding="ascii")  # blanks
    _, problems = roundledger.read(path)
    assert problems and "canonical" in problems[0]
    _no_kit_in(problems)


def test_an_edited_last_line_is_seen_when_its_counts_disagree_with_the_record(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    committed = [_record(1, "dev", {DOCS_S: FIRST})]
    _edited(path, 0, _swap_a_kit)          # the same count of kits: the limit of decision 8
    assert roundledger.check(path, committed) == []
    _edited(path, 0, lambda entry: entry["lines"][0]["kits"].pop())
    assert len(roundledger.check(path, committed)) == 1


# ---- where the ledger lies ---------------------------------------------------------------


def test_a_ledger_inside_the_checkout_is_refused(tmp_path):
    root = tmp_path / "checkout"
    inside = root / "build" / "rounds.ledger.jsonl"
    inside.parent.mkdir(parents=True)
    problems, _ = roundledger.before_write(root, inside, _record(1, "dev", {DOCS_S: FIRST}),
                                           {DOCS_S: FIRST}, [])
    assert problems == ["the ledger names kit IDs: it lies outside every checkout, not in "
                        "build/rounds.ledger.jsonl"]


def test_append_refuses_a_ledger_whose_last_line_has_no_line_end(tmp_path):
    path = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    path.write_bytes(path.read_bytes().rstrip(b"\n"))
    with pytest.raises(roundledger.LedgerError, match="does not end with a line end"):
        roundledger.append(path, UNIT, "dev", 2, {DOCS_S: SECOND})


def test_the_ledger_keys_a_line_as_the_round_record_does():
    assert roundledger.KEY_FIELDS == rounds.KEY_FIELDS


# ---- the command: refused before the write, appended after -------------------------------


def _command(tmp_path, monkeypatch, made: rounds.Made, committed: list[dict], ledger: Path):
    root = tmp_path / "checkout"
    root.mkdir(exist_ok=True)
    out = tmp_path / "out"
    written: list[dict] = []
    asked: list[dict] = []
    monkeypatch.setattr(rounds, "make", lambda *args, **kwargs: asked.append(kwargs) or made)
    monkeypatch.setattr(rounds, "write", lambda root, made, out=None: written.append(
        made.record) or out / "round.json")
    monkeypatch.setattr(roundledger, "committed", lambda root: committed)
    monkeypatch.setattr(rounds, "summary", lambda record: [])
    said: list[str] = []
    code = rounds.main(root, ["record", "--unit", UNIT, "--round", str(made.record["round"]),
                              "--runs", str(tmp_path), "--out", str(out),
                              "--ledger", str(ledger)], said.append)
    assert asked == [{"kit_sets": "ledger"}]  # the CLI writes no round of the exam job
    return code, written, said


def test_round_record_refuses_an_overlap_before_the_write(tmp_path, monkeypatch):
    ledger = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    before = ledger.read_bytes()
    made = rounds.Made(_record(2, "dev", {DOCS_S: MIXED}), [], {DOCS_S: MIXED})
    code, written, said = _command(tmp_path, monkeypatch, made,
                                   [_record(1, "dev", {DOCS_S: FIRST})], ledger)
    assert code == 1 and written == [] and ledger.read_bytes() == before
    assert "the ledger of kit sets refuses the round" in said[0]
    _no_kit_in(said)


def test_round_record_appends_the_round_after_the_write(tmp_path, monkeypatch):
    ledger = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    made = rounds.Made(_record(2, "dev", {DOCS_S: SECOND}), [], {DOCS_S: SECOND})
    code, written, _ = _command(tmp_path, monkeypatch, made,
                                [_record(1, "dev", {DOCS_S: FIRST})], ledger)
    assert code == 0 and len(written) == 1
    entries, problems = roundledger.read(ledger)
    assert problems == [] and [entry["round"] for entry in entries] == [1, 2]


def test_round_record_leaves_the_ledger_alone_for_a_train_round(tmp_path, monkeypatch):
    ledger = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}))
    before = ledger.read_bytes()
    made = rounds.Made(_record(1, "train", {DOCS_S: MIXED}), [], {DOCS_S: MIXED})
    code, written, _ = _command(tmp_path, monkeypatch, made, [], ledger)
    assert code == 0 and len(written) == 1 and ledger.read_bytes() == before


def test_round_check_holds_the_ledger_when_given(tmp_path, monkeypatch):
    ledger = _ledger(tmp_path, (1, "dev", {DOCS_S: FIRST}), (2, "dev", {DOCS_S: MIXED}))
    root = tmp_path / "checkout"
    root.mkdir()
    monkeypatch.setattr(roundcheck, "committed_problems", lambda root: [])
    monkeypatch.setattr(roundledger, "committed", lambda root: [
        _record(1, "dev", {DOCS_S: FIRST}), _record(2, "dev", {DOCS_S: MIXED})])
    said: list[str] = []
    assert rounds.main(root, ["check", "--ledger", str(ledger)], said.append) == 1
    assert said[-1] == "round check: 1 problems"
    assert rounds.main(root, ["check"], said.append) == 0


def test_committed_rounds_are_read_from_the_folder_of_rounds(tmp_path):
    folder = tmp_path / "docs" / "rounds" / UNIT
    folder.mkdir(parents=True)
    (tmp_path / "docs" / "rounds" / "README.md").write_text("note\n", encoding="ascii")
    (folder / "round-001.json").write_text(json.dumps(_record(1, "dev", {DOCS_S: FIRST})),
                                           encoding="ascii")
    found = roundledger.committed(tmp_path)
    assert [(record["unit"], record["round"]) for record in found] == [(UNIT, 1)]
