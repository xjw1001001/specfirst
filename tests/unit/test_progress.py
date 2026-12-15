"""The progress page from git only (issue #48, ADR-040): specfirst.progress, its reader of
round records (specfirst.roundfiles) and its checks (specfirst.progressgate).

Each acceptance point of the issue has a test here that first sees its planted defect.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import types
from fractions import Fraction
from pathlib import Path

import pytest

from specfirst import progress, progressgate, roundfiles

FIXTURES = Path(__file__).resolve().parent / "progress_fixtures"
DEV = "docs/rounds/tfl-ae-summary/round-001.json"


def _example(name: str = "dev-table-family") -> dict:
    return progressgate.example_round(name)


def _bytes(record: dict) -> bytes:
    return json.dumps(record).encode("ascii")


def _scored(record: dict) -> dict:
    """The line of arm R on docs of a record."""
    return next(line for line in record["lines"]
                if line["arm"] == "R" and line["selection"] == "docs")


# -- the reader of round records ------------------------------------------------------


def test_the_examples_of_round_0_are_read():
    found = roundfiles.parse(DEV, _bytes(_example()))
    assert (found.unit, found.kind, found.number, found.split) == (
        "tfl-ae-summary", "table_family", 1, "dev")
    assert (found.right, found.of, found.lines) == (310, 400, 1)
    assert progress.percent_text(found.share) == "77.5%"
    assert found.line == {"selection": "docs", "arm": "R", "stage": "C", "condition": "notes",
                          "adapter": "claude-code", "model": "claude-opus-5-5"}
    assert found.unit_hash == "1" * 64
    sealed = roundfiles.parse(DEV, _bytes(_example("sealed-table-family")))
    assert sealed.split == "sealed" and sealed.share == found.share
    module = roundfiles.parse("docs/rounds/mod-ae-emergence/round-000.json",
                              _bytes(_example("train-module")))
    assert (module.kind, module.number, module.split) == ("module", 0, "train")
    assert progress.percent_text(module.share) == "100.0%" and module.line["adapter"] == "api"


def test_a_round_record_with_a_kit_id_is_refused_without_repeating_it():
    planted = progressgate.with_kit_id(_example())
    with pytest.raises(roundfiles.RoundError, match="conditions/freeze") as raised:
        roundfiles.parse(DEV, _bytes(planted))
    assert "kit ID" in str(raised.value) and "sf4k7mzq" not in str(raised.value)
    # in a key too, and in upper case as a study code
    record = _example()
    record["kits"]["by_archetype"]["SF4K7MZQ"] = 1
    with pytest.raises(roundfiles.RoundError,
                       match="kits/by_archetype [(]key[)]: a kit ID") as raised:
        roundfiles.parse(DEV, _bytes(record))
    assert "SF4K7MZQ" not in str(raised.value)


def test_the_kit_id_pattern_takes_the_generators_alphabet():
    # the generator draws no I, O, 0 or 1 (specfirst.gen.pgfix._BASE32)
    assert roundfiles.KIT_ID.search("sf4k7mzq")
    assert not roundfiles.KIT_ID.search("sf4k7mzo")
    assert not roundfiles.KIT_ID.search("xsf4k7mzq")
    assert not roundfiles.KIT_ID.search("1" * 64)


def test_the_content_check_is_the_round_sessions_beside_the_kit_id_check(monkeypatch):
    theirs = types.ModuleType("specfirst.score.rounds")
    theirs.content_problems = lambda record: ["schema: breaks `const`"]
    monkeypatch.setitem(sys.modules, "specfirst.score.rounds", theirs)
    name, check = roundfiles.content_check()
    assert name.startswith("specfirst.score.rounds.content_problems (on the checkout) and")
    assert check(progressgate.with_kit_id(_example())) == [
        "conditions/freeze (value): a kit ID", "schema: breaks `const`"]
    # a check that takes the root is given the tree of the commit the page is built from
    theirs.content_problems = lambda record, root=None: [f"read {root}"]
    name, check = roundfiles.content_check(Path("exported"))
    assert "(on the commit)" in name and check(_example()) == ["read exported"]
    # without a root it reads the checkout, and its name says so (review P2-4)
    name, check = roundfiles.content_check()
    assert "(on the checkout)" in name and check(_example()) == ["read None"]
    # a module that is there but breaks is an error, never the kit-ID check alone
    monkeypatch.setitem(sys.modules, "specfirst.score.rounds",
                        types.ModuleType("specfirst.score.rounds"))
    with pytest.raises(ImportError):
        roundfiles.content_check()


def _set(path: str, value):
    def change(record: dict) -> dict:
        place = record
        parts = path.split("/")
        for part in parts[:-1]:
            place = place[int(part)] if part.isdigit() else place[part]
        place[parts[-1]] = value
        return record
    return change


@pytest.mark.parametrize("path, change, words", [
    ("docs/rounds/tfl-ae-summary/round-002.json", None, "names the round"),
    ("docs/rounds/mod-populations/round-001.json", None, "names the unit"),
    ("docs/rounds/round-001.json", None, "a round file is"),
    ("docs/rounds/tfl-ae-summary/round-0001.json", None, "a round file is"),
    ("docs/rounds/tfl-ae-summary/README.md", None, "a round file is"),
    (DEV, _set("schema", "specfirst/round@1"), "not a record of specfirst/round@0"),
    (DEV, _set("kind", "listing"), "kind"),
    (DEV, _set("conditions/split", "holdout"), "conditions.split"),
    (DEV, _set("conditions/unit", "3f2a"), "conditions.unit is not a SHA-256"),
    (DEV, _set("lines/1/build/twin/cells/right", 500), "is not a share"),
    (DEV, _set("lines/1/build/twin", None), "has no build.twin.cells"),
    (DEV, _set("lines/1/build/twin/outputs", None), "has no build.twin.outputs"),
    (DEV, _set("lines/1/build/twin/outputs/strict", 5), "not counts each within the next"),
    (DEV, _set("lines/1/build/twin/outputs/produced", 6), "not counts each within the next"),
])
def test_a_round_file_that_does_not_fit_its_place_is_refused(path, change, words):
    # The reading of this module, behind the kit-ID check alone: the round session's
    # content check (on main from read-1d) refuses some of these first, by its own words.
    record = change(_example()) if change else _example()
    with pytest.raises(roundfiles.RoundError, match=words):
        roundfiles.parse(path, _bytes(record), roundfiles.kit_id_problems)
    # The reading main runs (both checks) refuses each one too.
    with pytest.raises(roundfiles.RoundError, match=f"{words}|the content check refuses it"):
        roundfiles.parse(path, _bytes(record))


@pytest.mark.parametrize("path, change, words", [
    (DEV, _set("schema", "specfirst/round@1"), "schema: schema: breaks `const`"),
    (DEV, _set("conditions/unit", "3f2a"), "schema: conditions/unit: breaks `pattern`"),
    (DEV, _set("lines/1/build/twin", None), "schema: lines/1/build: breaks `oneOf`"),
    ("docs/rounds/tfl-nothing/round-001.json", _set("unit", "tfl-nothing"),
     "unit: no unit of a catalog"),
])
def test_the_round_sessions_content_check_refuses_these_first_by_its_own_words(
        path, change, words):
    """With specfirst.score.rounds on main (read-1d), its content check runs before this
    module's reading and refuses these planted records first."""
    with pytest.raises(roundfiles.RoundError, match="the content check refuses it") as raised:
        roundfiles.parse(path, _bytes(change(_example())))
    assert words in str(raised.value)


def test_a_note_beside_the_records_is_not_a_record():
    assert roundfiles.is_note("docs/rounds/README.md")
    assert not roundfiles.is_note("docs/rounds/tfl-ae-summary/README.md")
    assert not roundfiles.is_note(DEV)


def test_a_stray_file_beside_the_readme_is_refused_not_taken_as_a_note():
    """The plant: a file directly in docs/rounds/ other than its README (review of
    read-1d, P2-N3)."""
    assert not roundfiles.is_note("docs/rounds/notes.txt")
    with pytest.raises(roundfiles.RoundError, match="a round file is"):
        roundfiles.parse("docs/rounds/notes.txt", b"{}")


@pytest.mark.parametrize("path", ["docs/rounds/sf4k7mzq/round-001.json",
                                  "docs/rounds/sf4k7mzq.json"])
def test_an_error_never_repeats_a_kit_id_of_the_path(path):
    """The plant: a kit ID as a folder or file name; the message shows that part as `?`
    (review of read-1d, P2-N3)."""
    assert roundfiles.KIT_ID.search(path)
    with pytest.raises(roundfiles.RoundError) as raised:
        roundfiles.parse(path, _bytes(_example()))
    assert "sf4k7mzq" not in str(raised.value)
    assert "docs/rounds/?" in str(raised.value)


def test_the_scored_line_is_arm_r_on_docs_with_the_most_kits():
    record = _example()
    other = json.loads(json.dumps(_scored(record)))
    other.update(adapter="api", kits=6)
    other["build"]["twin"]["cells"]["right"] = 360
    record["lines"].append(other)
    found = roundfiles.parse(DEV, _bytes(record))
    assert (found.right, found.lines, found.line["adapter"]) == (360, 2, "api")
    record["lines"] = [line for line in record["lines"] if line["arm"] != "R"]
    none = roundfiles.parse(DEV, _bytes(record))
    assert (none.line, none.share, none.lines) == (None, None, 0)
    assert roundfiles.pairing(none, found) == ["round 001: no line of arm R on docs"]


def test_two_rounds_pair_by_the_rule_of_the_unit_hashes():
    first = roundfiles.parse(DEV, _bytes(_example()))
    sealed = _example("sealed-table-family")
    sealed["round"] = 2
    second = roundfiles.parse("docs/rounds/tfl-ae-summary/round-002.json", _bytes(sealed))
    assert roundfiles.pairing(first, second) == []
    _scored(sealed).update(adapter="api", model="claude-sonnet-5-5")
    sealed["conditions"]["machine"] = "4" * 64
    other = roundfiles.parse("docs/rounds/tfl-ae-summary/round-002.json", _bytes(sealed))
    assert roundfiles.pairing(first, other) == [
        "machine: 333333333333 against 444444444444",
        "model: claude-opus-5-5 against claude-sonnet-5-5",
        "reader: claude-code against api"]


def test_shares_and_changes_are_rounded_half_away_from_zero():
    assert progress.percent_text(Fraction(1418, 1440)) == "98.5%"
    assert progress.percent_text(Fraction(310, 400)) == "77.5%"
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


def test_the_gate_site_2_holds_the_checks_of_site_1_and_three_more():
    from specfirst import gates

    names = [check.name for check in gates.GATES["site-2"]]
    assert names == ["environment", "lint", "unit tests", "workflow", "same bytes, no network",
                     "round files", "page", "no-JS reading", "card layout", "contrast",
                     "ASCII"]


# -- builds of a repository of the committed files ------------------------------------


@pytest.fixture(scope="module")
def built(root, tmp_path_factory):
    """One repository of HEAD's committed files with the dev example of round@0 and a
    README beside it committed, and its page, built with the saved API answers."""
    base = tmp_path_factory.mktemp("progress")
    repo = progressgate.repository_with_rounds(root, base / "repo", [_example()], note=True)
    out = base / "out"
    data = progress.build(repo, out, progress.Inputs(api=FIXTURES / "api",
                                                     built_at=progressgate.BUILT_AT))
    return repo, out, data


def test_a_committed_round_record_is_scored_on_its_row(built):
    _, _, data = built
    rows = {row["unit"]: row for row in data["rows"]}
    row = rows["tfl-ae-summary"]
    assert row["state"] == "scored on train or dev"
    assert row["train"]["text"] == "77.5%" and row["train"]["current"] is False
    assert row["train"]["line"]["adapter"] == "claude-code" and row["train"]["lines"] == 1
    assert row["train"]["outputs"] == {"strict": 4, "lenient": 4, "produced": 4, "gold": 5}
    assert data["format"] == 2
    assert row["test"] is None and row["current"] is False
    assert data["rounds"] == 1
    assert row["open"]["issues"] == 1
    assert {r["state"] for u, r in rows.items() if u != "tfl-ae-summary"} == {"not scored"}
    assert set(progress.STATES) >= {r["state"] for r in rows.values()}


def test_the_page_reads_with_scripts_off_and_a_page_that_needs_them_fails(built):
    _, out, data = built
    page = (out / "index.html").read_text(encoding="ascii")
    assert progressgate.scripts_off_problems(page, data) == []
    assert progressgate.scripts_off_problems(progressgate.scripted_rows(page), data)
    assert '<span class="v">77.5%</span><span class="d">first, dev, older code</span>' in page


def test_the_page_fetches_nothing(built):
    _, out, _ = built
    page = (out / "index.html").read_text(encoding="ascii")
    assert "default-src 'none'" in page
    assert " src=" not in page and "<link" not in page and "@import" not in page
    assert len(progress.inline_blocks(page, "script")) == 1


def test_the_stale_rule_holds_at_26_hours_and_a_late_limit_is_found():
    assert progress.freshness(0, 26 * progress.HOUR_MS) == ("Fresh", 26)
    assert progress.freshness(0, 26 * progress.HOUR_MS + 1) == ("Stale", 26)
    assert progress.freshness(5000, 0) == ("Fresh", 0)  # a clock behind the build
    assert progressgate.rule_problems() == []
    assert progressgate.rule_problems(progressgate.late_rule)


def test_the_pages_script_is_the_pinned_one_and_its_label_holds_the_limit(built, root):
    _, out, _ = built
    page = (out / "index.html").read_text(encoding="ascii")
    template = (root / progress.TEMPLATE).read_text(encoding="ascii")
    script = progress.inline_blocks(template, "script")
    assert len(script) == 1 and "${" not in script[0]
    assert hashlib.sha256(script[0].encode("ascii")).hexdigest() == progress.SCRIPT_SHA256
    assert progressgate.script_problems(page) == []
    assert progressgate.label_problems(page) == []
    assert progressgate.label_problems(page.replace('data-stale-hours="26"',
                                                    'data-stale-hours="2600"'))
    assert progressgate.label_problems(page, built_at="2026-12-09T06:00:00Z")


def test_a_repository_with_rounds_holds_the_records_given_and_no_others(root, tmp_path):
    """read-3b: the commit's own round records (docs/rounds/ holds round 1 of the slice
    from read-3b) are left out, so that a repository made for a check holds the records it
    is given and no others; a commit with a record of its own is planted first."""
    def held(repo: Path) -> list[str]:
        return sorted(p.relative_to(repo).as_posix()
                      for p in (repo / roundfiles.FOLDER).glob("*/round-*.json"))

    record = _example()
    planted = f"{roundfiles.FOLDER}/{record['unit']}/round-{int(record['round']):03d}.json"
    first = progressgate.repository_with_rounds(root, tmp_path / "first", [record])
    assert held(first) == [planted]
    assert held(progressgate.repository_with_rounds(first, tmp_path / "again", [])) == []


def test_a_committed_template_whose_script_changed_is_found(root, tmp_path):
    repo = progressgate.repository_with_rounds(root, tmp_path / "repo", [])
    progressgate.with_template_script_changed(repo)
    progress.build(repo, tmp_path / "site", progress.Inputs(built_at=progressgate.BUILT_AT))
    page = (tmp_path / "site" / "index.html").read_text(encoding="ascii")
    assert '(stale ? "Fresh: " : "Stale: ")' in page
    assert progressgate.script_problems(page)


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
    repo = progressgate.repository_with_rounds(root, tmp_path / "repo",
                                               [progressgate.with_kit_id(_example())])
    said = []
    code = progress.main(repo, tmp_path / "out", built_at=progressgate.BUILT_AT,
                         say=said.append)
    assert code == 1
    assert "kit ID" in said[0] and "round-001.json" in said[0]
    assert "sf4k7mzq" not in said[0]
    assert not (tmp_path / "out").exists()


def test_the_page_names_the_check_it_ran_on_the_commit(root, tmp_path, monkeypatch):
    """Review P2-5: the name in progress.json is that of the check the build ran."""
    roots = []
    theirs = types.ModuleType("specfirst.score.rounds")
    theirs.content_problems = lambda record, root=None: roots.append(root) or []
    monkeypatch.setitem(sys.modules, "specfirst.score.rounds", theirs)
    repo = progressgate.repository_with_rounds(root, tmp_path / "repo", [_example()])
    progress.build(repo, tmp_path / "out", progress.Inputs(built_at=progressgate.BUILT_AT))
    data = json.loads((tmp_path / "out" / "progress.json").read_text(encoding="ascii"))
    assert data["inputs"]["round_check"].startswith(
        "specfirst.score.rounds.content_problems (on the commit) and")
    assert roots and all(r is not None and str(r) != str(repo) for r in roots)


def test_a_round_of_a_unit_with_no_row_stops_the_build(root, tmp_path):
    record = _example()
    record["unit"] = "tfl-nothing"
    repo = progressgate.repository_with_rounds(root, tmp_path / "repo", [record])
    # the round session's content check (read-1d) refuses a unit of no catalog first
    with pytest.raises(progress.ProgressError,
                       match="a round of a unit with no entry|unit: no unit of a catalog"):
        progress.build(repo, tmp_path / "out", progress.Inputs(built_at=progressgate.BUILT_AT))


def test_a_branch_whose_standard_cannot_be_read_gives_the_same_bytes(root, tmp_path):
    repo = progressgate.repository_with_rounds(root, tmp_path / "repo", [])
    branch = progressgate.with_unreadable_branch(repo)
    texts = []
    for name in ("one", "two"):
        progress.build(repo, tmp_path / name, progress.Inputs(built_at=progressgate.BUILT_AT))
        texts.append((tmp_path / name / "progress.json").read_text(encoding="ascii"))
    assert texts[0] == texts[1]
    branches = {b["name"]: b for b in json.loads(texts[0])["inputs"]["branches"]}
    assert branches[branch]["problem"] == \
        "standard/versions.yaml cannot be read (FileNotFoundError)"
    assert "specfirst-progress-" not in texts[0] and str(tmp_path) not in texts[0]


def test_scored_on_test_with_a_change_and_train_minus_test(root, tmp_path):
    """Rounds on the commit's own hashes: train, dev, then sealed; and a dev round on older
    code after them."""
    base = progressgate.repository_with_rounds(root, tmp_path / "base", [])
    now = progressgate.current_hashes(base, "tfl-ae-summary")
    records = []
    for number, name, split, right in ((1, "dev-table-family", "train", 300),
                                       (2, "dev-table-family", "dev", 310),
                                       (3, "sealed-table-family", "sealed", 302)):
        record = _example(name)
        record["round"] = number
        record["conditions"].update(now, split=split)
        if split == "train":  # a train round holds no kit sets (ADR-046, decision 8)
            record["conditions"]["kit_sets"] = None
        record["kits"]["by_split"] = {split: record["kits"]["count"]}
        _scored(record)["build"]["twin"]["cells"]["right"] = right
        records.append(record)
    repo = progressgate.repository_with_rounds(root, tmp_path / "repo", records)
    data = progress.build(repo, tmp_path / "site", progress.Inputs(
        built_at=progressgate.BUILT_AT))
    row = {r["unit"]: r for r in data["rows"]}["tfl-ae-summary"]
    assert row["state"] == "scored on test" and row["current"] is True
    assert row["hash"] == now["unit"]
    assert (row["train"]["text"], row["train"]["change"]) == (
        "77.5%", {"against": 1, "points": "+2.5"})
    assert (row["test"]["text"], row["test"]["split"], row["test"]["change"]) == (
        "75.5%", "sealed", None)
    assert row["train_minus_test"] == {"points": "2.0", "not_comparable": []}
    page = (tmp_path / "site" / "index.html").read_text(encoding="ascii")
    assert '<span class="v">77.5%</span><span class="d">+2.5 pts, dev</span>' in page
    assert '<span class="v">75.5%</span><span class="d">first, sealed</span>' in page
    assert '<span class="nw" aria-hidden="true">+2.0 &#9650;</span>' in page
    assert "train 2.0 points higher than test" in page

    older = _example()
    older["round"] = 4
    repo = progressgate.repository_with_rounds(root, tmp_path / "later", [*records, older])
    data = progress.build(repo, tmp_path / "later-site", progress.Inputs(
        built_at=progressgate.BUILT_AT))
    row = {r["unit"]: r for r in data["rows"]}["tfl-ae-summary"]
    assert row["state"] == "scored on test" and row["current"] is False
    assert row["train"]["current"] is False and row["train"]["change"]["against"] == 2
    gap = row["train_minus_test"]
    assert gap["points"] is None
    assert gap["not_comparable"][0].startswith("unit tfl-ae-summary: 111111111111 against ")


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
    # The newest house is the draft open-default@4 of ADR-029, which marks its defaults
    # (decision 3); open-default@3 marks none. Until catalog-4a this test marked @3 itself.
    from specfirst.compile import house as houses
    from specfirst.compile import versions as versioning

    repo, out, data = built
    known = versioning.load(repo)
    label = progress._newest(known, "house", "open-default")
    rows = {row["unit"]: row for row in data["rows"]}
    review = rows["tfl-ae-summary"]["review"]
    assert review["house"] == label and review["pending"] >= 1  # the fatal row (#35)
    assert review["confirmed"] + review["pending"] == review["of"]
    # A unit counts its own entries only: the provisional defaults of mod-populations and
    # tfl-ae-summary are not tfl-demographics' (the unit filter of review_counts; review H1
    # of catalog-4a).
    assert rows["tfl-demographics"]["review"]["pending"] == 0
    page = (out / "index.html").read_text(encoding="ascii")
    assert f"{review['confirmed']} of {review['of']}" in page
    marks_none = progress.Tree(repo, known, house=houses.load(
        versioning.folder(repo, "open-default@3")))
    assert progress.review_counts(marks_none, "tfl-ae-summary") is None
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "--quiet", str(repo), str(clone)], check=True,
                   capture_output=True)
    defaults = versioning.folder(clone, label) / "defaults.yaml"
    text, count = re.subn(r"  tfl\.ae\.summary\.rows:[^\n]*\n(?:    [^\n]*\n)+",
                          "  tfl.ae.summary.rows: {rule: standard_rows}\n",
                          defaults.read_text(encoding="ascii"), count=1)
    assert count == 1
    defaults.write_text(text, encoding="ascii")
    git(clone, "commit", "--quiet", "-am", "the fatal row confirmed by the house")
    found = progress.build(clone, tmp_path / "site", progress.Inputs(
        built_at=progressgate.BUILT_AT))
    rows = {row["unit"]: row for row in found["rows"]}
    after = rows["tfl-ae-summary"]["review"]
    assert (after["pending"], after["confirmed"], after["of"]) == (
        review["pending"] - 1, review["confirmed"] + 1, review["of"])
    assert rows["tfl-demographics"]["review"]["pending"] == 0
    page = (tmp_path / "site" / "index.html").read_text(encoding="ascii")
    assert f"{after['confirmed']} of {after['of']}" in page


def test_a_unit_with_entries_only_on_a_track_branch(built, tmp_path, git):
    repo, _, _ = built
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "--quiet", str(repo), str(clone)], check=True,
                   capture_output=True)
    git(clone, "checkout", "--quiet", "-b", "side")
    from specfirst.compile import versions as versioning

    # The page reads the newest catalog: the draft catalog@4 from catalog-4a (ADR-029).
    folder = versioning.folder(clone, progress._newest(versioning.load(clone), "catalog"))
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
    assert '/tree/track/example">track/example</a>' in page
    assert '/pull/9">PR #9</a> open</span>' in page


# -- the page of site-2 (ADR-040, amendment of site-2) ---------------------------------


@pytest.fixture(scope="module")
def scored(root, tmp_path_factory):
    """The page of a repository with round records on four rows, in four states."""
    base = tmp_path_factory.mktemp("scored")
    repo = progressgate.scored_repository(root, base / "repo")
    data = progress.build(repo, base / "site", progress.Inputs(
        api=FIXTURES / "api", built_at=progressgate.BUILT_AT))
    return (base / "site" / "index.html").read_text(encoding="ascii"), data


def test_the_scored_repository_puts_four_rows_in_their_states(scored):
    _, data = scored
    rows = {row["unit"]: row for row in data["rows"]}
    assert rows["tfl-ae-summary"]["state"] == "scored on test"
    assert rows["tfl-ae-summary"]["train_minus_test"] == {"points": "2.0", "not_comparable": []}
    assert rows["tfl-demographics"]["state"] == "scored on train or dev"
    assert rows["tfl-vitals-by-visit"]["state"] == "scored on train or dev"
    assert rows["tfl-vitals-by-visit"]["test"]["current"] is False
    assert rows["mod-ae-emergence"]["train"]["text"] == "80.0%"


def test_the_overall_block_counts_four_classes_strict_first(scored):
    page, data = scored
    assert progressgate.overall_counts(data) == {
        "train": {"strict": 10, "lenient": 3, "produced": 2, "not produced": 1},
        "test": {"strict": 4, "lenient": 3, "produced": 1, "not produced": 2}}
    shown = progressgate.plain(page[page.index('id="h-overall"'):])
    assert "strict 10 (62.5%)" in shown and "not produced 2 (20.0%)" in shown
    assert "Cells right: 966 of 1280 (75.5%)" in shown
    bars = re.findall(r'<rect class="(c[1-4])" x="([0-9.]+)%" y="0" width="([0-9.]+)%"', page)
    assert [b[0] for b in bars] == ["c1", "c2", "c3", "c4", "c1", "c2", "c3", "c4"]
    ends = [float(x) + float(w) for _, x, w in bars]
    assert ends[3] == ends[7] == 100.0


def test_a_part_at_zero_draws_nothing_and_nothing_scored_says_so(root, tmp_path):
    assert progress._bar([("strict", "c1", 0), ("lenient", "c2", 3)], 3).count("<rect") == 1
    repo = progressgate.repository_with_rounds(root, tmp_path / "repo", [])
    progress.build(repo, tmp_path / "site", progress.Inputs(built_at=progressgate.BUILT_AT))
    page = (tmp_path / "site" / "index.html").read_text(encoding="ascii")
    assert "Nothing is scored yet" in page and "<svg" not in page


def test_the_tiles_are_counted_from_progress_json(scored):
    _, data = scored
    tiles = dict((label.split(" (")[0], number) for number, label in progress.tiles(data))
    assert tiles["rows: 5 units, 4 table families"] == "9"
    assert tiles["with a train or dev round"] == "4" and tiles["with a test round"] == "2"
    assert tiles["not scored"] == "5" and tiles["open issues on units"] == "3"
    unavailable = {**data, "inputs": {**data["inputs"], "api": {"state": "unavailable"}}}
    assert ("-", "open issues on units (no API answers)") in progress.tiles(unavailable)


def test_the_gap_has_a_sign_and_an_arrow_never_colour_alone():
    assert progress._signed("2.0") == "+2.0 &#9650;"
    assert progress._signed("-1.5") == "&#8722;1.5 &#9660;"
    assert progress._signed("0.0") == "0.0 ="
    assert "train 1.5 points lower than test" in progress._gap_cell(
        {"points": "-1.5", "not_comparable": []})


def test_the_scored_page_reads_without_scripts_and_each_plant_is_found(scored):
    page, data = scored
    assert progressgate.nojs_problems(page, data) == []
    for name, plant in progressgate.NOJS_PLANTS:
        planted = plant(page)
        assert planted != page, name
        assert progressgate.nojs_problems(planted, data), name


def test_each_row_is_a_card_on_a_phone_and_each_plant_is_found(scored):
    page, _ = scored
    assert progressgate.card_problems(page) == []
    for name, plant in progressgate.CARD_PLANTS:
        planted = plant(page)
        assert planted != page, name
        assert progressgate.card_problems(planted), name


def _with_rule(page: str, rule: str, narrow: bool = False) -> str:
    """The page with one more rule, at the end of the stylesheet or of its narrow block."""
    if not narrow:
        return page.replace("</style>", rule + "\n</style>", 1)
    return progressgate._narrow_edit(page, "  .units td.empty {",
                                     "  " + rule + "\n  .units td.empty {")


def test_the_forms_review_pass_4_named_are_read_as_they_mean(scored):
    """Review pass 4 (P4-1, P4-2): a clip of none or auto, written as the template writes,
    clips nothing; a column name that wraps (pre-wrap, pre-line) passes; text-wrap
    nowrap, a fold hidden from screen readers and a note link after plain text are
    found."""
    page, data = scored
    for rule in (".overall { clip-path: none; }", ".overall { clip: auto; }"):
        assert progressgate.nojs_problems(_with_rule(page, rule), data) == [], rule
    assert progressgate.nojs_problems(
        _with_rule(page, ".units tbody { clip-path: inset(50%); }"), data)
    for rule in (".units td.c-score::before { white-space: pre-wrap; }",
                 ".units td.c-score::before { white-space: pre-line; }"):
        assert progressgate.card_problems(_with_rule(page, rule, narrow=True)) == [], rule
    assert progressgate.card_problems(_with_rule(
        page, ".units td.c-score::before { text-wrap: nowrap; }", narrow=True))
    assert progressgate.card_problems(page.replace(
        '<details class="card fold"><summary>Notes</summary>',
        '<details class="card fold" aria-hidden="true"><summary>Notes</summary>', 1))
    assert progressgate.card_problems(page.replace(
        '<sup class="nm"><a href="#note-', 'see <a href="#note-', 1))


def test_the_colours_hold_in_both_themes_and_each_plant_is_found(scored):
    page, _ = scored
    themes = progressgate.themes(page)
    assert set(themes) == {"light", "dark"} and themes["light"] != themes["dark"]
    assert progressgate.contrast_problems(page) == []
    for name, plant in progressgate.CONTRAST_PLANTS:
        planted = plant(page)
        assert planted != page, name
        assert progressgate.contrast_problems(planted), name
    assert round(progressgate.contrast("#000000", "#ffffff"), 2) == 21.0


def test_the_filters_wait_for_the_script_and_the_script_writes_no_row(scored, root):
    page, data = scored
    template = (root / progress.TEMPLATE).read_text(encoding="ascii")
    script = progress.inline_blocks(template, "script")[0]
    assert "innerHTML" not in script and "insertRow" not in script
    assert "createElement" not in script and "appendChild" not in script
    assert 'id="filters" role="search" aria-label="Filter the rows" hidden>' in page
    assert len(progressgate.body_rows(page)) == len(data["rows"])
    assert "prefers-reduced-motion" in template and "prefers-color-scheme: dark" in template
