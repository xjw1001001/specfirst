"""The review lines of a decision log (ADR-030, "What does not change"): a kit's
gold/decisions/reviews.log.jsonl, read by std-3's `loop.log_problems` as a branch of its
own. Each check is shown to hold on a log written by appending, then to fail on a planted
defect (rule R5)."""

from __future__ import annotations

import hashlib

import pytest

from specfirst.compile import house as houses
from specfirst.edit import loop
from specfirst.paths import repo_root

RECORDS = [
    {"id": "pop.safety.rule", "unit": "mod-populations", "value": {"rule": "treated"},
     "review": {"state": "proposed", "by": "clinical-sme", "point": "SME-74"}},
    {"id": "ae.teae.end", "unit": "mod-ae-emergence", "value": {"rule": "no_end"}},
]


@pytest.fixture(scope="module")
def roles():
    return houses.load_pair(repo_root(), "catalog@4", "open-default@4")[0].roles


def line(n: int, **more) -> dict:
    return {"n": n, "kind": "review", "id": "pop.safety.rule", "unit": "mod-populations",
            "from": "proposed", "to": "confirmed", "by": "study-statistician",
            "time": "2026-12-11T10:00:00Z", "reason": "the plan names the set", **more}


def written(folder, lines: list[dict], start: str) -> str:
    """Write the lines as appending writes them, each naming the SHA-256 of the one before
    (the first: `start`), unless a line names its own `previous`."""
    previous, texts = start, []
    for entry in lines:
        entry = {"previous": previous, **entry}
        texts.append(loop._line(entry))
        previous = loop._sha(texts[-1])
    (folder / loop.REVIEW_LOG).write_text("".join(t + "\n" for t in texts), encoding="ascii",
                                          newline="\n")
    return start


@pytest.fixture
def check(tmp_path, roles):
    records_file = tmp_path / "safety.jsonl"
    records_file.write_text("".join(loop._line(r) + "\n" for r in RECORDS), encoding="ascii",
                            newline="\n")
    start = hashlib.sha256(records_file.read_bytes()).hexdigest()

    def run(lines: list[dict]) -> list[str]:
        written(tmp_path, lines, start)
        return loop.log_problems(tmp_path, RECORDS, loop.REVIEW_LOG, start, roles)

    return run


GOOD = [line(1, point="SME-74"),
        line(2, id="ae.teae.end", unit="mod-ae-emergence", by="safety-physician"),
        line(3, **{"from": "confirmed", "to": "rejected"}, reason="the SME reads it otherwise",
             by="clinical-sme")]


def test_a_review_log_written_by_appending_holds(check):
    assert check(GOOD) == []


@pytest.mark.parametrize(("planted", "message"), [
    ([GOOD[0], GOOD[1], {**GOOD[2], "from": "proposed"}],
     "line 3: pop.safety.rule (mod-populations) is 'confirmed' at that point, not 'proposed'"),
    ([{**GOOD[0], "to": "proposed"}], "line 1: `to` is 'proposed': another state of"),
    ([{**GOOD[0], "to": "accepted"}], "line 1: `to` is 'accepted'"),
    ([{**GOOD[0], "by": "a reviewer"}], "line 1: `by` is 'a reviewer', no role of the catalog"),
    ([{**GOOD[0], "time": "2026-12-11 10:00"}], "not an ISO time in UTC"),
    ([{**GOOD[0], "time": "2026-13-45T99:99:99Z"}], "not an ISO time in UTC"),
    ([GOOD[0], {"n": 2, "kind": "catalog", "id": "ae.teae.end", "unit": "mod-ae-emergence",
                "old": {"rule": "no_end"}, "new": {"rule": "end"}, "reason": "an edit"}],
     "line 2: kind 'catalog': reviews.log.jsonl holds review lines only"),
    ([{**GOOD[0], "point": "74"}], "line 1: `point` is '74', not SME-<n>"),
    ([{**GOOD[0], "value": {"rule": "x"}}],
     "line 1: a review line changes a review state and nothing else, not value"),
    ([{**GOOD[0], "diff": "changes/0001.json"}], "nothing else, not diff"),
    ([{k: v for k, v in GOOD[0].items() if k != "by"}], "line 1: a review line has no by"),
    ([{**GOOD[0], "id": "pop.efficacy.rule"}],
     "line 1: pop.efficacy.rule (mod-populations) is no record of the vector"),
    ([{**GOOD[0], "reason": " "}], "line 1: no reason"),
    ([{**GOOD[0], "previous": "0" * 64}], "line 1: does not follow the line before it"),
    ([GOOD[1], {**GOOD[0], "n": 2}], "line 1: numbered 2"),
])
def test_a_planted_defect_of_a_review_line_shows(check, planted, message):
    assert any(message in problem for problem in check(planted)), check(planted)


def test_a_changed_records_file_breaks_the_first_line(tmp_path, roles, check):
    check(GOOD)
    other = hashlib.sha256(b"another records file").hexdigest()
    found = loop.log_problems(tmp_path, RECORDS, loop.REVIEW_LOG, other, roles)
    assert found == [f"{loop.REVIEW_LOG} line 1: does not follow the line before it (a line "
                     "was changed, removed or put in, or the vector is another)"]


def test_a_catalog_without_roles_has_no_review_line(tmp_path, check):
    check(GOOD)
    version_3 = houses.load_pair(repo_root(), "catalog@3", "open-default@3")[0].roles
    found = loop.log_problems(tmp_path, RECORDS, loop.REVIEW_LOG,
                              hashlib.sha256((tmp_path / "safety.jsonl").read_bytes()).hexdigest(),
                              version_3)
    assert len(found) == 3 and all("no role of the catalog" in p for p in found)


def test_a_review_line_changes_no_value_of_the_vector():
    order = [(r["id"], r["unit"]) for r in RECORDS]
    assert loop.current(RECORDS, GOOD, order) == RECORDS
    # A catalog edit sets a value nobody confirmed: its record has no review.
    edit = {"kind": "catalog", "id": "pop.safety.rule", "unit": "mod-populations",
            "new": {"rule": "dosed"}}
    assert loop.current(RECORDS, [edit], order) == [
        {"id": "pop.safety.rule", "unit": "mod-populations", "value": {"rule": "dosed"}},
        RECORDS[1]]


def test_a_review_line_stands_only_in_the_review_log(tmp_path, roles, check):
    """Review G6: the edit loop reads every line of decisions.log.jsonl that is no catalog
    edit as a custom one, so a review line there is a problem."""
    check(GOOD)
    (tmp_path / loop.LOG).write_bytes((tmp_path / loop.REVIEW_LOG).read_bytes())
    start = hashlib.sha256((tmp_path / "safety.jsonl").read_bytes()).hexdigest()
    found = loop.log_problems(tmp_path, RECORDS, loop.LOG, start, roles)
    assert found == [f"{loop.LOG} line {n}: a review line stands in {loop.REVIEW_LOG} beside "
                     "the kit's records, not here" for n in (1, 2, 3)]
