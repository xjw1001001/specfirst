"""The progress page from git only (issue #48, ADR-040): specfirst.progress, its reader of
round records (specfirst.roundfiles) and its checks (specfirst.progressgate).

Each acceptance point of the issue has a test here that first sees its planted defect.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

import pytest

from specfirst import progress, progressgate, roundfiles

FIXTURES = Path(__file__).resolve().parent / "progress_fixtures"


def _example() -> dict:
    return json.loads((FIXTURES / "round-005.json").read_text(encoding="ascii"))


def _bytes(record: dict) -> bytes:
    return json.dumps(record).encode("ascii")


# -- the reader of round records ------------------------------------------------------


def test_the_example_round_of_issue_47_is_read():
    found = roundfiles.parse("docs/rounds/tfl-ae-summary/round-005.json", _bytes(_example()))
    assert (found.unit, found.number, found.split) == ("tfl-ae-summary", 5, "dev")
    assert (found.right, found.of) == (1418, 1440)
    assert progress.percent_text(found.share) == "98.5%"
    assert found.unit_hash == "3f2a"


def test_a_round_record_with_a_kit_id_is_refused():
    planted = progressgate.with_kit_id(_example())
    with pytest.raises(roundfiles.RoundError, match="kit ID"):
        roundfiles.parse("docs/rounds/tfl-ae-summary/round-005.json", _bytes(planted))
    # in a key too, and in upper case as a study code
    record = _example()
    record["kits"]["SF4K7MZQ"] = 1
    with pytest.raises(roundfiles.RoundError, match="kit ID"):
        roundfiles.parse("docs/rounds/tfl-ae-summary/round-005.json", _bytes(record))


def test_the_kit_id_pattern_takes_the_generators_alphabet():
    # the generator draws no I, O, 0 or 1 (specfirst.gen.pgfix._BASE32)
    assert roundfiles.KIT_ID.search("sf4k7mzq")
    assert not roundfiles.KIT_ID.search("sf4k7mzo")
    assert not roundfiles.KIT_ID.search("xsf4k7mzq")
    assert not roundfiles.KIT_ID.search(
        "3f2a7c9e0b1d4f6a8c2e5b7d9f1a3c5e7b9d2f4a6c8e0b2d4f6a8c0e2b4d6f8a")


@pytest.mark.parametrize("path, change, words", [
    ("docs/rounds/tfl-ae-summary/round-006.json", {}, "names the round"),
    ("docs/rounds/mod-populations/round-005.json", {}, "names the unit"),
    ("docs/rounds/round-005.json", {}, "a round file is"),
    ("docs/rounds/tfl-ae-summary/round-005.json", {"split": "holdout"}, "split"),
    ("docs/rounds/tfl-ae-summary/round-005.json",
     {"arms": {"R": {"cells": {"right": 5, "of": 4}}}}, "is not a share"),
])
def test_a_round_file_that_does_not_fit_its_place_is_refused(path, change, words):
    record = {**_example(), **change}
    with pytest.raises(roundfiles.RoundError, match=words):
        roundfiles.parse(path, _bytes(record))


def test_two_rounds_pair_only_on_the_same_conditions():
    first = roundfiles.parse("docs/rounds/tfl-ae-summary/round-005.json", _bytes(_example()))
    record = {**_example(), "round": 6, "split": "test"}
    second = roundfiles.parse("docs/rounds/tfl-ae-summary/round-006.json", _bytes(record))
    assert roundfiles.pairing(first, second) == []
    record["conditions"] = {**record["conditions"], "selection": "docs"}
    other = roundfiles.parse("docs/rounds/tfl-ae-summary/round-006.json", _bytes(record))
    assert roundfiles.pairing(first, other) == ["selection: person/outputs against docs"]


def test_shares_and_changes_are_rounded_half_away_from_zero():
    assert progress.percent_text(Fraction(1418, 1440)) == "98.5%"
    assert progress.percent_text(Fraction(9845, 10000)) == "98.5%"
    assert progress.percent_text(Fraction(9825, 10000)) == "98.3%"  # not to the even 98.2
    assert progress.points_text(Fraction(-5, 10000)) == "-0.1"
    assert progress.points_text(Fraction(12, 1000)) == "+1.2"
    assert progress.points_text(Fraction(0)) == "0.0"
    assert progress.points_text(Fraction(25, 1000), signed=False) == "2.5"


# -- the API answers ----------------------------------------------------------------


def test_the_api_answers_are_read_or_said_to_be_missing(tmp_path):
    assert progress.read_api(None)["state"] == "unavailable"
    assert "missing" in progress.read_api(tmp_path / "none")["reason"]
    read = progress.read_api(FIXTURES / "api")
    assert read["state"] == "available"
    assert read["pulls"] == {"track/example": {"number": 9, "state": "open"}}
    assert read["issues"] == {"docs": 1, "mod-populations": 2, "tfl-ae-summary": 1}
    broken = tmp_path / "broken"
    shutil.copytree(FIXTURES / "api", broken)
    (broken / "issues.jsonl").write_text("{not json\n", encoding="ascii")
    assert "not JSON lines" in progress.read_api(broken)["reason"]


def test_a_pathspec_of_glob_magic_matches_within_one_folder_name():
    matches = progress.matcher([":(glob)standard/catalog@*/entries/a.b.yaml", "skills/u"])
    assert matches("standard/catalog@3/entries/a.b.yaml")
    assert not matches("standard/catalog@3/x/entries/a.b.yaml")
    assert not matches("standard/catalog@3/entries/a.bc.yaml")
    assert matches("skills/u/SKILL.md")
    assert not matches("skills/u2/SKILL.md")


# -- the workflow ---------------------------------------------------------------------


def test_the_workflow_follows_the_rules_of_issue_48(root):
    text = (root / progressgate.WORKFLOW).read_text(encoding="ascii")
    assert progressgate.workflow_problems(text) == []


@pytest.mark.parametrize("name", sorted(progressgate.PLANTED_WORKFLOWS))
def test_each_planted_workflow_is_found(root, name):
    text = (root / progressgate.WORKFLOW).read_text(encoding="ascii")
    planted = progressgate.PLANTED_WORKFLOWS[name](text)
    assert planted != text, f"the plant '{name}' changed nothing"
    assert progressgate.workflow_problems(planted)


def test_the_gate_site_1_holds_each_acceptance_point():
    from specfirst import gates

    names = [check.name for check in gates.GATES["site-1"]]
    assert names == ["environment", "lint", "unit tests", "workflow", "same bytes, no network",
                     "round files", "page", "ASCII"]


# -- builds of a repository of the committed files ------------------------------------


@pytest.fixture(scope="module")
def built(root, tmp_path_factory):
    """One repository of HEAD's committed files with the example round committed, and its
    page, built with the saved API answers."""
    base = tmp_path_factory.mktemp("progress")
    repo = progressgate.repository_with_round(root, base / "repo", _example())
    out = base / "out"
    data = progress.build(repo, out, progress.Inputs(api=FIXTURES / "api",
                                                     built_at=progressgate.BUILT_AT))
    return repo, out, data


def test_a_committed_round_record_is_scored_on_its_row(built):
    _, _, data = built
    rows = {row["unit"]: row for row in data["rows"]}
    row = rows["tfl-ae-summary"]
    assert row["state"] == "scored on train or dev"
    assert row["train"]["text"] == "98.5%" and row["train"]["current"] is False
    assert row["test"] is None and row["current"] is False
    assert row["open"]["issues"] == 1
    assert {r["state"] for u, r in rows.items() if u != "tfl-ae-summary"} == {"not scored"}
    assert set(progress.STATES) >= {r["state"] for r in rows.values()}


def test_the_page_reads_with_scripts_off_and_a_page_that_needs_them_fails(built):
    _, out, data = built
    page = (out / "index.html").read_text(encoding="ascii")
    assert progressgate.scripts_off_problems(page, data) == []
    assert progressgate.scripts_off_problems(progressgate.scripted_rows(page), data)
    assert "98.5% (first), older code" in page


def test_the_page_fetches_nothing(built):
    _, out, _ = built
    page = (out / "index.html").read_text(encoding="ascii")
    assert "default-src 'none'" in page
    assert " src=" not in page and "<link" not in page and "@import" not in page
    assert len(progress.inline_blocks(page, "script")) == 1


@pytest.mark.skipif(progressgate.node() is None, reason="node runs the page's script")
def test_a_late_build_shows_stale_after_26_hours(built):
    _, out, _ = built
    page = (out / "index.html").read_text(encoding="ascii")
    node = progressgate.node()
    assert progressgate.stale_problems(page, node) == []
    assert progressgate.run_freshness(page, 27, node)["cls"] == "stale"
    assert progressgate.stale_problems(progressgate.never_stale(page), node)


def test_the_build_time_is_on_the_page_and_not_in_the_json(built, tmp_path):
    repo, out, _ = built
    later = tmp_path / "later"
    progress.build(repo, later, progress.Inputs(api=FIXTURES / "api",
                                                built_at="2026-12-09T07:00:00Z"))
    assert (later / "progress.json").read_bytes() == (out / "progress.json").read_bytes()
    assert (later / "index.html").read_bytes() != (out / "index.html").read_bytes()
    assert '<time datetime="2026-12-09T07:00:00Z">' in (later / "index.html").read_text(
        encoding="ascii")


def test_without_api_answers_the_page_says_so(built, tmp_path):
    repo, _, _ = built
    data = progress.build(repo, tmp_path / "site", progress.Inputs(
        built_at=progressgate.BUILT_AT))
    page = (tmp_path / "site" / "index.html").read_text(encoding="ascii")
    assert data["inputs"]["api"]["state"] == "unavailable"
    assert "Branch and pull request state are not shown: no API answers were given" in page
    assert all(row["open"]["issues"] is None for row in data["rows"])


def test_the_page_passes_the_push_scan_and_names_no_kit(built, root):
    from specfirst import pushcheck

    _, out, data = built
    assert pushcheck.scan_folder(out, pushcheck.load_allow(root)).findings == []
    page = (out / "index.html").read_text(encoding="ascii")
    assert progress.leak_problems(page) == []
    assert progress.leak_problems(page + "sf4k7mzq")
    assert all(ord(c) < 128 for c in page)


def test_a_committed_round_with_a_kit_id_stops_the_build(root, tmp_path):
    repo = progressgate.repository_with_round(root, tmp_path / "repo",
                                              progressgate.with_kit_id(_example()))
    said = []
    code = progress.main(repo, tmp_path / "out", built_at=progressgate.BUILT_AT,
                         say=said.append)
    assert code == 1
    assert "kit ID" in said[0] and "round-005.json" in said[0]
    assert not (tmp_path / "out").exists()


def test_a_file_that_is_not_committed_is_not_read(built, tmp_path):
    repo, out, _ = built
    loose = repo / roundfiles.FOLDER / "tfl-demographics" / "round-001.json"
    loose.parent.mkdir(parents=True)
    loose.write_text(json.dumps(progressgate.with_kit_id(_example())), encoding="ascii")
    try:
        progress.build(repo, tmp_path / "site", progress.Inputs(
            api=FIXTURES / "api", built_at=progressgate.BUILT_AT))
    finally:
        shutil.rmtree(loose.parent)
    assert (tmp_path / "site" / "progress.json").read_bytes() == \
        (out / "progress.json").read_bytes()


def test_the_same_commit_and_answers_give_the_same_bytes_in_other_processes(built, tmp_path):
    repo, out, _ = built
    first = progressgate.run_build(repo, tmp_path / "one", api=FIXTURES / "api", seed="7",
                                   zone="Pacific/Auckland", locale="C.UTF-8")
    assert first.returncode == 0, first.stdout + first.stderr
    for name in progress.OUT_FILES:
        assert (tmp_path / "one" / name).read_bytes() == (out / name).read_bytes(), name
    other = tmp_path / "other-api"
    shutil.copytree(FIXTURES / "api", other)
    (other / "issues.jsonl").write_text('{"number": 1, "labels": ["tfl-ae-summary"]}\n',
                                        encoding="ascii")
    second = progressgate.run_build(repo, tmp_path / "two", api=other)
    assert second.returncode == 0
    assert (tmp_path / "two" / "progress.json").read_bytes() != \
        (out / "progress.json").read_bytes()


def test_a_process_that_opens_a_connection_under_the_cut_fails():
    cut, why = progressgate.network_is_cut()
    assert cut, why


def test_confirmed_and_pending_come_from_a_house_that_marks_its_defaults(built, tmp_path, git):
    repo, _, data = built
    assert {row["review"] is None for row in data["rows"]} == {True}  # no version marks any
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "--quiet", str(repo), str(clone)], check=True,
                   capture_output=True)
    house = clone / "standard" / "houses" / "open-default@3"
    text = (house / "house.yaml").read_text(encoding="ascii")
    (house / "house.yaml").write_text(text + "defaults_schema: house-defaults.v1\n",
                                      encoding="ascii")
    text = (house / "defaults.yaml").read_text(encoding="ascii")
    marked = ("  tfl.ae.summary.rows:\n    rule: standard_rows\n    provisional: true\n"
              "    decides: safety-physician\n    reason: The fatal row is one rule of three.\n")
    assert "  tfl.ae.summary.rows: {rule: standard_rows}\n" in text
    (house / "defaults.yaml").write_text(text.replace(
        "  tfl.ae.summary.rows: {rule: standard_rows}\n", marked), encoding="ascii")
    git(clone, "commit", "--quiet", "-am", "a provisional default (ADR-029, decision 3)")
    found = progress.build(clone, tmp_path / "site", progress.Inputs(
        built_at=progressgate.BUILT_AT))
    rows = {row["unit"]: row for row in found["rows"]}
    review = rows["tfl-ae-summary"]["review"]
    assert review["pending"] == 1 and review["confirmed"] == review["of"] - 1 >= 1
    assert rows["tfl-demographics"]["review"]["pending"] == 0
    page = (tmp_path / "site" / "index.html").read_text(encoding="ascii")
    assert f"{review['confirmed']} of {review['of']}" in page


def test_a_unit_with_entries_only_on_a_track_branch(built, tmp_path, git):
    repo, _, _ = built
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "--quiet", str(repo), str(clone)], check=True,
                   capture_output=True)
    git(clone, "checkout", "--quiet", "-b", "side")
    folder = clone / "standard" / "catalog@3"
    entry = (folder / "entries" / "tfl.vs.layout.yaml").read_text(encoding="ascii")
    (folder / "entries" / "tfl.example.rows.yaml").write_text(
        entry.replace("id: tfl.vs.layout", "id: tfl.example.rows").replace(
            "unit: tfl-vitals-by-visit", "unit: tfl-example"), encoding="ascii")
    catalog = (folder / "catalog.yaml").read_text(encoding="ascii")
    catalog = catalog.replace(
        "  tfl-vitals-by-visit:\n", "  tfl-example:\n    kind: table_family\n"
        "    title: An example family\n    phrase: the example table\n"
        "  tfl-vitals-by-visit:\n", 1).replace(
        "  - tfl.vs.layout\n", "  - tfl.vs.layout\n  - tfl.example.rows\n", 1)
    (folder / "catalog.yaml").write_text(catalog, encoding="ascii")
    git(clone, "add", "-A")
    git(clone, "commit", "--quiet", "-m", "a unit on a branch")
    side = git(clone, "rev-parse", "HEAD")
    git(clone, "checkout", "--quiet", "main")
    git(clone, "update-ref", "refs/remotes/origin/track/example", side)
    data = progress.build(clone, tmp_path / "site", progress.Inputs(
        api=FIXTURES / "api", built_at=progressgate.BUILT_AT))
    rows = {row["unit"]: row for row in data["rows"]}
    assert rows["tfl-example"]["state"] == "on a track branch only"
    assert rows["tfl-example"]["branches"] == [
        {"name": "track/example", "pr": {"number": 9, "state": "open"}}]
    assert rows["tfl-example"]["hash"] is None
    assert rows["tfl-vitals-by-visit"]["branches"] == []
    assert [b["name"] for b in data["inputs"]["branches"]] == ["track/example"]
    page = (tmp_path / "site" / "index.html").read_text(encoding="ascii")
    assert "track/example (PR #9 open)" in page
