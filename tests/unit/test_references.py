"""Issue #39, items 1 and 2 (ADR-032, decisions 6 and 7): the record of a reference, its
re-pin with a line in the change log, and the append-only sign-offs.

Nothing here reads a CSR: the kit, its cache and its pages are invented, and a
git repository is made in the test's folder for the history of the sign-offs.
"""

from __future__ import annotations

import copy
import hashlib
import json
import subprocess
from pathlib import Path

import pytest
import yaml

from specfirst import kit as kits
from specfirst.machine import csrparse, references

SHA = "a" * 64
PDF = b"%PDF-1.4 invented\n"
PDF_SHA = hashlib.sha256(PDF).hexdigest()
TABLE = {"reference": 1, "table": "9-1.01", "titles": ["Table 9-1.01"], "lines": [
    {"label": "n", "cells": ["10", "11"]}], "page": 3}
REFERENCE = {"csr": "gold/reference/csr/CSR.pdf", "page": 3, "table": "9-1.01"}


def manifest(references_block=None, **changes) -> dict:
    data = {
        "kit": 0, "id": "demo", "title": "Demo", "tier": "C",
        "pins": {"engines": {"yamaa": "0.7.0"}, "sources": {"p7": "b" * 40}},
        "build": {"project": "gold/spec/project.yaml", "sdtm": "inputs/data/sdtm",
                  "reference": "gold/reference/adam", "signoffs": "gold/signoffs.jsonl",
                  "reference_log": "gold/references.log.jsonl"},
        "standard": {"catalog": "catalog@3", "house": "open-default@3",
                     "accepted": "accepted@1"},
        "results": [{"id": "eff", "ars": "gold/events/eff.json", "outputs": [
            {"id": "Out1", "layout": "gold/layout/Out1.yaml",
             "reference": {**REFERENCE, "produced_by": {"engine": "SAS",
                                                        "release": "not stated"}}},
            {"id": "Out2", "layout": "gold/layout/Out2.yaml"}]}],
    }
    data.update(changes)
    if references_block is not None:
        data["references"] = references_block
    data["files"] = [  # the last key, as `specfirst kit lock` asks
        {"path": "gold/spec/project.yaml", "source": "p7", "from": "a/project.yaml",
         "sha256": SHA},
        {"path": "inputs/data/sdtm/dm.parquet", "source": "p7", "from": "a/dm.parquet",
         "sha256": SHA},
        {"path": "gold/reference/adam/adsl.parquet", "source": "p7", "from": "a/adsl.parquet",
         "sha256": SHA},
        {"path": "gold/reference/csr/CSR.pdf", "source": "p7", "from": "a/CSR.pdf",
         "sha256": PDF_SHA},
    ]
    return data


@pytest.fixture(autouse=True)
def poppler(monkeypatch):
    """The version of pdftotext, which a unit test does not have to have."""
    monkeypatch.setattr(csrparse, "poppler_version", lambda: "24.02.0")


def record_now(table=TABLE) -> dict:
    display = kits.parse_kit(manifest()).results[0].displays[0]
    return references.record(display, PDF_SHA, table).as_dict()


def test_a_kit_names_its_records_its_sign_offs_and_what_made_a_reference():
    kit = kits.parse_kit(manifest([record_now()]))
    assert kit.accepted == "accepted@1" and kit.standard == ("catalog@3", "open-default@3")
    assert (kit.signoffs, kit.reference_log) == ("gold/signoffs.jsonl",
                                                 "gold/references.log.jsonl")
    assert {kit.signoffs, kit.reference_log} <= set(kit.own_files())
    reference = kit.results[0].displays[0].reference
    assert (reference.engine, reference.release) == ("SAS", "not stated")
    [record] = kit.references
    assert (record.output, record.page, record.table, record.sha256) == (
        "Out1", 3, "9-1.01", PDF_SHA)
    assert record.parser == "specfirst.machine.csrparse"
    assert record.parser_sha256 == csrparse.parser_sha256()
    assert record.grid == csrparse.grid_sha256(TABLE)
    assert record.as_dict() == record_now()


def change(path: str, value) -> list[dict]:
    made = copy.deepcopy(record_now())
    target = made
    *keys, last = path.split(".")
    for key in keys:
        target = target[key]
    if value is None:
        del target[last]
    else:
        target[last] = value
    return [made]


# Each manifest is made in the test, under the fixture `poppler`: a record made when
# the tests are collected would name the pdftotext of the machine, none on CI's.
@pytest.mark.parametrize(("data", "message"), [
    (lambda: manifest(change("grid", "the grid itself")), "a reference record has exactly"),
    (lambda: manifest(change("grid", None)), "a reference record has exactly"),
    (lambda: manifest(change("parser.poppler", None)), "a reference record has exactly"),
    (lambda: manifest(change("source.page", "3")), "a reference record has exactly"),
    (lambda: manifest(change("output", "Out2")), "'Out2' is no output with a reference"),
    (lambda: manifest([record_now(), record_now()]), "output 'Out1' has two records"),
    (lambda: manifest({"Out1": record_now()}), "expected a list of reference records"),
    (lambda: manifest(build={**manifest()["build"], "signoffs": "gold/signoffs.txt"}),
     "build.signoffs: must be a .jsonl file of our own"),
    (lambda: manifest(build={**manifest()["build"], "reference_log": "gold/signoffs.jsonl"}),
     "build.reference_log: must be a .jsonl file of our own"),
    (lambda: manifest(standard={"catalog": "catalog@3", "house": "open-default@3",
                                "accepted": "open-default@3"}),
     "may name the catalogue of accepted"),
    (lambda: manifest(results=[{"id": "eff", "ars": "gold/events/eff.json", "outputs": [
        {"id": "Out1", "layout": "gold/layout/Out1.yaml",
         "reference": {**REFERENCE, "produced_by": {"engine": "SAS"}}}]}]),
     "'produced_by' names the 'engine' and its 'release'"),
])
def test_a_manifest_of_another_shape_is_refused(data, message):
    manifest_now = data()
    with pytest.raises(kits.KitError, match=message):
        kits.parse_kit(manifest_now)


# ---- a parse made now against the record ------------------------------------------------


def test_a_reference_that_moved_fails_and_says_what_moved(monkeypatch):
    kit = kits.parse_kit(manifest([record_now()]))
    display = kit.results[0].displays[0]
    assert references.problems(kit, display, TABLE) == []
    # The example of the issue: a parser fix moves a text into a cell; 2 cells become 3.
    moved = copy.deepcopy(TABLE)
    moved["lines"][0]["cells"].append("0.123")
    monkeypatch.setattr(csrparse, "parser_sha256", lambda: "9c1b" + "0" * 60)
    [problem] = references.problems(kit, display, moved)
    old = csrparse.grid_sha256(TABLE)[:12]
    assert f"reference grid of Out1 changed (grid {old} -> " in problem
    assert f"parser {record_now()['parser']['sha256'][:12]}" not in problem  # patched now
    assert "-> 9c1b00000000" in problem and "re-pin" in problem and "and sign off" in problem
    # Another parser behind the same grid: the record is stale, the sign-offs stand.
    [stale] = references.problems(kit, display, TABLE)
    assert "the grid is unchanged" in stale and "the sign-offs stand" in stale
    assert "parser" in stale and "sign off" not in stale


def test_another_poppler_another_source_and_no_record(monkeypatch):
    kit = kits.parse_kit(manifest([record_now()]))
    display = kit.results[0].displays[0]
    monkeypatch.setattr(csrparse, "poppler_version", lambda: "25.01.0")
    [problem] = references.problems(kit, display, TABLE)
    assert "poppler 24.02.0 -> 25.01.0" in problem and "the grid is unchanged" in problem
    monkeypatch.setattr(csrparse, "poppler_version", lambda: "24.02.0")
    files = manifest()["files"]
    files[-1] = dict(files[-1], sha256="c" * 64)
    other = kits.parse_kit({**manifest([record_now()]), "files": files})
    [problem] = references.problems(other, other.results[0].displays[0], TABLE)
    assert "source" in problem and "cccccccccccc" in problem
    bare = kits.parse_kit(manifest())
    [problem] = references.problems(bare, bare.results[0].displays[0], TABLE)
    assert "Out1 has no reference record" in problem and "--references" in problem


# ---- the re-pin -------------------------------------------------------------------------


def checkout(tmp_path: Path, data: dict) -> Path:
    """A checkout with the kit `demo`, its files of our own, and its source in a cache."""
    root = tmp_path / "checkout"
    folder = root / "kits" / "demo"
    (folder / "gold").mkdir(parents=True)
    (folder / "kit.yaml").write_text("# The demo kit.\n" + yaml.safe_dump(data, sort_keys=False),
                                     encoding="ascii", newline="\n")
    (folder / "gold" / "signoffs.jsonl").write_text("", encoding="ascii")
    cache = tmp_path / "cache" / "p7" / "a"
    cache.mkdir(parents=True)
    (cache / "CSR.pdf").write_bytes(PDF)
    return root


def log_lines(root: Path) -> list[dict]:
    path = root / "kits" / "demo" / "gold" / "references.log.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="ascii").splitlines()]


def test_a_re_pin_rewrites_the_block_and_logs_what_changed(tmp_path, monkeypatch):
    root = checkout(tmp_path, manifest())
    monkeypatch.setattr("specfirst.paths.cache_dir", lambda _: tmp_path / "cache")
    table = copy.deepcopy(TABLE)
    monkeypatch.setattr(csrparse, "read_table", lambda pdf, page, name: copy.deepcopy(table))
    with pytest.raises(references.ReferencesError, match="needs its reason"):
        references.lock(root, "demo", " ")
    changed = references.lock(root, "demo", "the first record")
    assert len(changed) == 1 and changed[0].startswith("Out1: grid none -> ")
    kit = kits.load_kit(root, "demo")
    assert [item.as_dict() for item in kit.references] == [record_now()]
    text = (root / "kits" / "demo" / "kit.yaml").read_text(encoding="ascii")
    assert text.startswith("# The demo kit.\n") and text.index("\nreferences:\n") < text.index(
        "\nfiles:\n")
    assert yaml.safe_load(text)["files"] == manifest()["files"]
    assert log_lines(root) == [{"output": "Out1", "was": None, "now": record_now(),
                                "reason": "the first record"}]
    # Nothing moved: nothing is rewritten and nothing is logged.
    assert references.lock(root, "demo", "again") == []
    assert (root / "kits" / "demo" / "kit.yaml").read_text(encoding="ascii") == text
    assert len(log_lines(root)) == 1
    # The parse gives another grid: the record moves and the log says from what to what.
    table["lines"][0]["cells"].append("0.123")
    [line] = references.lock(root, "demo", "the parser reads the p-value as a cell")
    assert line.startswith("Out1: grid ") and "unchanged" not in line
    assert kits.load_kit(root, "demo").references[0].grid == csrparse.grid_sha256(table)
    last = log_lines(root)[-1]
    assert (last["was"], last["now"]["grid"]) == (record_now(), csrparse.grid_sha256(table))
    assert last["reason"] == "the parser reads the p-value as a cell"
    assert references.log_problems(root_with_git(root), kits.load_kit(root, "demo")) == []


def test_a_source_that_is_not_the_pinned_file_is_not_parsed(tmp_path, monkeypatch):
    root = checkout(tmp_path, manifest())
    monkeypatch.setattr("specfirst.paths.cache_dir", lambda _: tmp_path / "cache")
    (tmp_path / "cache" / "p7" / "a" / "CSR.pdf").write_bytes(PDF + b"changed")
    with pytest.raises(references.ReferencesError, match="is not the file kit.yaml pins"):
        references.lock(root, "demo", "a reason")


def test_kit_cut_with_references_cuts_and_re_pins_nothing(monkeypatch, capsys):
    """`--references` and `--reason` are options of `kit lock` only, as `--outputs` is of
    `kit cut` (issue #38, from the merge of main 377713d): elsewhere they are refused
    (exit 2), so `kit cut --references` cuts and re-pins nothing and the change log gets no
    line; and a `--reason` goes with `--references`, never dropped (F38 of the review).
    The cut is dispatched before `--references` too."""
    from specfirst import cli

    calls: list[tuple] = []
    monkeypatch.setattr(kits, "run_assemble", lambda root, kit_id: calls.append(
        ("assemble", kit_id)) or 0)
    monkeypatch.setattr(kits, "run_cut", lambda root, kit_id, outputs: calls.append(
        ("cut", kit_id, tuple(outputs))) or 0)
    monkeypatch.setattr(references, "lock", lambda root, kit_id, reason: calls.append(
        ("references", kit_id, reason)) or [])
    monkeypatch.setattr(kits, "lock", lambda root, kit_id: calls.append(("files", kit_id)) or [])
    for refused in (["kit", "cut", "demo", "--references", "--outputs", "Out1"],
                    ["kit", "cut", "demo", "--reason", "a reason", "--outputs", "Out1"],
                    ["kit", "assemble", "demo", "--references"],
                    ["kit", "assemble", "demo", "--reason", "a reason"],
                    ["kit", "lock", "demo", "--reason", "a reason"]):
        capsys.readouterr()
        assert cli.main(refused) == 2, refused
        assert calls == [], refused
        said = capsys.readouterr().out
        assert "--references" in said and "kit lock" in said, (refused, said)
    assert cli.main(["kit", "cut", "demo", "--outputs", "Out1"]) == 0
    assert calls == [("cut", "demo", ("Out1",))]
    calls.clear()
    assert cli.main(["kit", "assemble", "demo"]) == 0
    assert calls == [("assemble", "demo")]
    calls.clear()
    assert cli.main(["kit", "lock", "demo", "--references", "--reason", "a reason"]) == 0
    assert calls == [("references", "demo", "a reason")]
    calls.clear()
    assert cli.main(["kit", "lock", "demo"]) == 0
    assert calls == [("files", "demo")]


# ---- the sign-offs: append-only in git history ------------------------------------------


def git(root: Path, *arguments: str) -> None:
    # Never another repository: a GIT_DIR of the shell would make `git init` re-initialise it.
    subprocess.run(["git", "-C", str(root), "-c", "user.name=test", "-c",
                    "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                    *arguments], check=True, capture_output=True,
                   env=references.git_environment(root))


def root_with_git(root: Path) -> Path:
    if not (root / ".git").exists():
        git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "--allow-empty", "-m", "state")
    return root


def signoff(grid: str | None = None, **changes) -> str:
    line = {"reference": "Out1", "grid": grid or record_now()["grid"], "role": "reviewer",
            "compared": "the parsed grid with an image of the page"}
    line.update(changes)
    return json.dumps(line, sort_keys=True)


def signed(tmp_path: Path, *lines: str) -> tuple[Path, kits.Kit, Path]:
    root = checkout(tmp_path, manifest([record_now()]))
    path = root / "kits" / "demo" / "gold" / "signoffs.jsonl"
    path.write_text("".join(line + "\n" for line in lines), encoding="ascii", newline="\n")
    return root_with_git(root), kits.load_kit(root, "demo"), path


def test_a_record_signed_at_its_present_grid(tmp_path):
    root, kit, path = signed(tmp_path, signoff())
    assert references.signoff_problems(root, kit) == ([], {"reviewer": 1}, 1)
    # One more line, by another role: appended, so the history holds.
    path.write_text(path.read_text(encoding="ascii") + signoff(role="clinical-sme") + "\n",
                    encoding="ascii", newline="\n")
    assert references.signoff_problems(root, kit) == ([], {"clinical-sme": 1, "reviewer": 1}, 1)
    # A merge puts the lines of another branch first: every earlier line is still there.
    first, second = path.read_text(encoding="ascii").splitlines()
    path.write_text(signoff(role="owner") + "\n" + first + "\n" + second + "\n",
                    encoding="ascii", newline="\n")
    assert references.signoff_problems(root_with_git(root), kit)[0] == []


@pytest.mark.parametrize(("rewrite", "message"), [
    (lambda lines: [lines[0].replace("an image", "the text")], "is append-only"),
    (lambda lines: [], "is append-only"),
    (lambda lines: [lines[0], signoff(role="clinical-sme")], None),
    (lambda lines: [lines[0], signoff(role="Jane Doe")], "never a person"),
    (lambda lines: [lines[0], signoff(reference="Out2")], "'Out2' is no output with a reference"),
    (lambda lines: [lines[0], '{"reference": "Out1"}'], "a sign-off has exactly"),
    (lambda lines: [lines[0], "not json"], "not JSON"),
])
def test_an_earlier_line_never_changes_and_a_line_names_a_role(tmp_path, rewrite, message):
    root, kit, path = signed(tmp_path, signoff())
    lines = rewrite(path.read_text(encoding="ascii").splitlines())
    path.write_text("".join(line + "\n" for line in lines), encoding="ascii", newline="\n")
    problems = references.signoff_problems(root, kit)[0]
    if message is None:
        assert problems == []
    else:
        assert any(message in problem for problem in problems), problems


def test_a_re_pin_needs_a_new_sign_off(tmp_path):
    root, kit, path = signed(tmp_path, signoff(grid="d" * 64))
    problems, by_role, count = references.signoff_problems(root, kit)
    assert (by_role, count) == ({}, 0)
    assert len(problems) == 1 and "Out1: no sign-off of its present grid" in problems[0]
    path.write_text(path.read_text(encoding="ascii") + signoff() + "\n", encoding="ascii",
                    newline="\n")
    assert references.signoff_problems(root, kit) == ([], {"reviewer": 1}, 1)


def cell_signoff(**changes) -> str:
    line = {"cell": "cell:Out1/r2/c4", "class": "method_not_in_registry",
            "csr_sha256": "e" * 64, "role": "clinical-sme",
            "stated": "the SAP names the test; the CSR's footnote names the same test"}
    line.update(changes)
    return json.dumps(line, sort_keys=True)


def test_a_cell_of_another_method_is_signed_off_by_a_person_s_role(tmp_path):
    """Review of issue #39, pass 2, F1: what the page's counts cannot rule out, a person
    states. The line of a cell stands beside those of the grids, in the same file."""
    root, kit, _ = signed(tmp_path, signoff(), cell_signoff(), cell_signoff(role="owner"))
    assert references.signoff_problems(root, kit) == ([], {"reviewer": 1}, 1)
    assert references.cell_signoffs(root, kit) == {("cell:Out1/r2/c4", "e" * 64)}


@pytest.mark.parametrize(("line", "message"), [
    (cell_signoff(role="reviewer"), "a cell is signed off by owner or clinical-sme: the "
     "reviewer states no method"),
    (cell_signoff(role="Jane Doe"), "a role, never a person"),
    (cell_signoff(**{"class": "rule_choice"}), "for the class method_not_in_registry only"),
    (cell_signoff(cell="cell:Out2/r2/c4"), "'cell:Out2/r2/c4' is no cell of an output with "
     "a reference"),
    (cell_signoff(csr_sha256="0.0200"), "csr_sha256 is the SHA-256 of the CSR's text"),
    (cell_signoff(stated=" "), "every field is a text"),
    ('{"cell": "cell:Out1/r2/c4", "role": "owner"}', "or exactly cell, class, csr_sha256, "
     "role, stated"),
])
def test_a_cell_sign_off_that_signs_nothing(tmp_path, line, message):
    root, kit, _ = signed(tmp_path, signoff(), line)
    problems = references.signoff_problems(root, kit)[0]
    assert any(message in problem for problem in problems), problems
    assert references.cell_signoffs(root, kit) == set()


def test_the_check_of_a_kit_counts_the_sign_offs_by_role(tmp_path):
    # review of issue #39, pass 4, F18: a cell signed off by a person's role is counted
    root, _, path = signed(tmp_path, signoff(), cell_signoff(role="owner"))
    said: list[str] = []
    # The log does not hold the record yet: the record was written by hand.
    assert references.checks(root, "demo", said.append) is False
    assert any("is not the record of kit.yaml" in line for line in said)
    log = root / "kits" / "demo" / "gold" / "references.log.jsonl"
    log.write_text(json.dumps({"output": "Out1", "was": None, "now": record_now(),
                               "reason": "the first record"}) + "\n", encoding="ascii")
    said.clear()
    assert references.checks(root, "demo", said.append) is True
    assert said[-1] == ("references: 1 records for 1 outputs with a reference; 1 of them "
                        "signed off at their present grid (grid sign-offs by role: reviewer "
                        "1; by a person's role: 0); 1 cells signed off by a person's role; "
                        "pass")
    path.write_text("", encoding="ascii")
    said.clear()
    assert references.checks(root, "demo", said.append) is False
    assert said[-1].endswith("FAIL")


def test_a_file_without_a_repository_cannot_be_held(tmp_path):
    root = checkout(tmp_path, manifest([record_now()]))
    (root / "kits" / "demo" / "gold" / "signoffs.jsonl").write_text(signoff() + "\n",
                                                                    encoding="ascii")
    problems = references.signoff_problems(root, kits.load_kit(root, "demo"))[0]
    assert any("git cannot give its history" in problem for problem in problems)


def test_a_shallow_clone_cannot_hold_the_history(tmp_path):
    # The last commit removes the first sign-off and writes another: only the
    # history shows it, and a clone of depth 1 has no history.
    root, kit, path = signed(tmp_path, signoff(role="owner"))
    path.write_text(signoff() + "\n", encoding="ascii", newline="\n")
    root_with_git(root)
    assert any("is append-only" in problem
               for problem in references.signoff_problems(root, kit)[0])
    clone = tmp_path / "shallow"
    subprocess.run(["git", "clone", "-q", "--depth", "1", root.as_uri(), str(clone)],
                   check=True, capture_output=True, env=references.git_environment(root))
    problems = references.signoff_problems(clone, kits.load_kit(clone, "demo"))[0]
    assert any("shallow" in problem for problem in problems), problems
    assert not any("is append-only" in problem for problem in problems)


def test_a_partial_clone_without_its_remote_cannot_hold_the_history(tmp_path):
    """Review of issue #39, pass 2, F12: the blobs of earlier versions are not there and
    the remote that holds them is gone. An earlier version git cannot show is no
    deletion: the history cannot be held."""
    source, kit, path = signed(tmp_path / "source", signoff(role="owner"))
    path.write_text(signoff() + "\n", encoding="ascii", newline="\n")
    root_with_git(source)
    git(source, "config", "uploadpack.allowFilter", "true")
    clone = tmp_path / "partial"
    subprocess.run(["git", "clone", "-q", "--filter=blob:none", source.as_uri(), str(clone)],
                   check=True, capture_output=True, env=references.git_environment(source))
    source.rename(tmp_path / "gone")
    problems = references.signoff_problems(clone, kits.load_kit(clone, "demo"))[0]
    assert any("a version it cannot show" in problem for problem in problems), problems
    assert not any("is append-only" in problem for problem in problems)


def test_a_replaced_commit_does_not_hide_an_edit(tmp_path):
    """Review of issue #39, pass 2, F13: a replace ref makes the first commit show the
    edited file; the check reads the commits themselves."""
    root, kit, path = signed(tmp_path, signoff(role="owner"))
    env = references.git_environment(root)

    def out(*arguments: str) -> str:
        return subprocess.run(["git", "-C", str(root), "-c", "user.name=test", "-c",
                               "user.email=test@example.invalid", *arguments], check=True,
                              capture_output=True, text=True, env=env).stdout.strip()

    first = out("rev-parse", "HEAD")
    path.write_text(signoff() + "\n", encoding="ascii", newline="\n")
    root_with_git(root)
    stand_in = out("commit-tree", out("rev-parse", "HEAD^{tree}"), "-m", "the first")
    out("replace", first, stand_in)
    assert out("replace", "-l") == first
    assert any("is append-only" in problem
               for problem in references.signoff_problems(root, kit)[0])


@pytest.mark.parametrize("where", ["info", "variable"])
def test_a_grafts_file_does_not_hide_an_edit(tmp_path, monkeypatch, where):
    """Review of issue #39, pass 3, F15: a grafts file that makes HEAD a root would hide
    the commit with the earlier line, in .git/info/grafts or named by GIT_GRAFT_FILE."""
    root, kit, path = signed(tmp_path, signoff(role="owner"))
    path.write_text(signoff() + "\n", encoding="ascii", newline="\n")
    root_with_git(root)
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True,
                          capture_output=True, text=True,
                          env=references.git_environment(root)).stdout.strip()
    grafts = root / ".git" / "info" / "grafts" if where == "info" else tmp_path / "grafts"
    grafts.parent.mkdir(parents=True, exist_ok=True)
    grafts.write_text(head + "\n", encoding="ascii", newline="\n")
    if where == "variable":
        monkeypatch.setenv("GIT_GRAFT_FILE", str(grafts))
    assert any("is append-only" in problem
               for problem in references.signoff_problems(root, kit)[0])


@pytest.mark.parametrize("key", ["signoffs", "reference_log"])
def test_an_append_only_file_never_moves(tmp_path, key):
    # Review of issue #39, F2: under a new name the file would have a history of its
    # own, and its earlier lines could be rewritten unseen.
    root, _, path = signed(tmp_path, signoff())
    folder = root / "kits" / "demo"
    log = folder / "gold" / "references.log.jsonl"
    log.write_text(json.dumps({"output": "Out1", "was": None, "now": record_now(),
                               "reason": "the first record"}) + "\n", encoding="ascii")
    root_with_git(root)
    kit = kits.load_kit(root, "demo")
    assert references.signoff_problems(root, kit)[0] == []
    assert references.log_problems(root, kit) == []
    moved = {"signoffs": path, "reference_log": log}[key]
    renamed = moved.with_name("renamed.jsonl")
    renamed.write_text(moved.read_text(encoding="ascii"), encoding="ascii", newline="\n")
    moved.unlink()
    data = manifest([record_now()])
    data["build"][key] = "gold/renamed.jsonl"
    (folder / "kit.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="ascii",
                                     newline="\n")
    root_with_git(root)
    kit = kits.load_kit(root, "demo")
    problems = (references.signoff_problems(root, kit)[0] if key == "signoffs"
                else references.log_problems(root, kit))
    assert any(f"names gold/{moved.name} as" in problem and "never moves" in problem
               for problem in problems), problems


def test_a_re_pin_logs_first_and_a_lock_run_again_mends_a_stop(tmp_path, monkeypatch):
    # Review of issue #39, F4: a stop between the two writes leaves a log line that
    # kit.yaml does not hold yet, never a record that no line of the log gives.
    root = checkout(tmp_path, manifest())
    monkeypatch.setattr("specfirst.paths.cache_dir", lambda _: tmp_path / "cache")
    monkeypatch.setattr(csrparse, "read_table", lambda pdf, page, name: copy.deepcopy(TABLE))
    manifest_path = root / "kits" / "demo" / "kit.yaml"
    before = manifest_path.read_text(encoding="ascii")
    # A new text that does not parse writes nothing.
    with monkeypatch.context() as patched:
        patched.setattr(kits, "parse_kit", lambda data: (_ for _ in ()).throw(
            kits.KitError("planted")))
        with pytest.raises(kits.KitError, match="planted"):
            references.lock(root, "demo", "the first record")
    assert manifest_path.read_text(encoding="ascii") == before
    assert not (root / "kits" / "demo" / "gold" / "references.log.jsonl").exists()
    # A stop after the log: kit.yaml is not written.
    write_text = Path.write_text

    def stopped(self, *arguments, **options):
        if self.name == "kit.yaml":
            raise OSError("planted stop")
        return write_text(self, *arguments, **options)

    with monkeypatch.context() as patched:
        patched.setattr(Path, "write_text", stopped)
        with pytest.raises(OSError, match="planted stop"):
            references.lock(root, "demo", "the first record")
    assert manifest_path.read_text(encoding="ascii") == before
    assert len(log_lines(root)) == 1
    said: list[str] = []
    assert references.checks(root_with_git(root), "demo", said.append) is False
    assert "references: Out1 has no reference record in kit.yaml" in said
    # Run again, it writes the record; the log holds it as its last line.
    assert len(references.lock(root, "demo", "the first record, again")) == 1
    assert len(log_lines(root)) == 2
    assert references.log_problems(root_with_git(root), kits.load_kit(root, "demo")) == []


def test_a_re_pin_drops_the_record_of_an_output_without_a_reference(tmp_path, monkeypatch):
    # Review of issue #39, F4: the kit with such a record does not load, and the re-pin
    # is the way to take the record out, never an edit by hand.
    stale = {**record_now(), "output": "Out2"}
    root = checkout(tmp_path, manifest([record_now(), stale]))
    monkeypatch.setattr("specfirst.paths.cache_dir", lambda _: tmp_path / "cache")
    monkeypatch.setattr(csrparse, "read_table", lambda pdf, page, name: copy.deepcopy(TABLE))
    with pytest.raises(kits.KitError, match="'Out2' is no output with a reference"):
        kits.load_kit(root, "demo")
    assert references.lock(root, "demo", "Out2 has no reference") == [
        "Out2: the record is dropped; the output has no reference"]
    assert [item.as_dict() for item in kits.load_kit(root, "demo").references] == [
        record_now()]
    assert log_lines(root) == [{"output": "Out2", "was": stale, "now": None,
                                "reason": "Out2 has no reference"}]


def test_a_kit_with_a_csr_reference_names_its_catalogue():
    # Review of issue #43, F10: without `standard.accepted` the check would compare the
    # texts under a default the kit never named.
    from specfirst.machine import build

    assert build.catalogue_problem(kits.parse_kit(manifest())) is None
    unnamed = manifest(standard={"catalog": "catalog@3", "house": "open-default@3"})
    assert "names no catalogue of accepted text differences" in build.catalogue_problem(
        kits.parse_kit(unnamed))
    without = manifest(standard={"catalog": "catalog@3", "house": "open-default@3"})
    without["results"][0]["outputs"][0].pop("reference")
    without["build"] = {key: value for key, value in without["build"].items()
                        if key not in ("signoffs", "reference_log")}
    assert build.catalogue_problem(kits.parse_kit(without)) is None


# ---- a table over pages (real-4, ADR-044) ----------------------------------------------

PAGES = {"csr": "gold/reference/csr/CSR.pdf", "pages": [3, 5], "table": "9-1.01",
         "reading": {"stub": 1}}
WIDE_TABLE = {**{key: value for key, value in TABLE.items() if key != "page"},
              "reference": 2, "pages": [3, 5], "reading": {"stub": 1}}


def over_pages(references_block=None) -> dict:
    data = manifest(references_block)
    data["results"][0]["outputs"][0]["reference"] = PAGES
    return data


def test_a_record_of_a_table_over_pages_names_its_pages():
    display = kits.parse_kit(over_pages()).results[0].displays[0]
    made = references.record(display, PDF_SHA, WIDE_TABLE)
    assert made.as_dict()["source"] == {"file": "gold/reference/csr/CSR.pdf",
                                        "sha256": PDF_SHA, "pages": [3, 5], "table": "9-1.01"}
    kit = kits.parse_kit(over_pages([made.as_dict()]))
    assert kit.references == (made,) and (made.page, made.last) == (3, 5)
    assert references.problems(kit, display, WIDE_TABLE) == []
    # A record of one page keeps its shape, byte for byte.
    assert list(record_now()["source"]) == ["file", "sha256", "page", "table"]
    for source, message in (
        ({**made.as_dict()["source"], "page": 3}, "a reference record has exactly"),
        ({**made.as_dict()["source"], "pages": [3]}, "a reference record has exactly"),
        ({**made.as_dict()["source"], "pages": "3-5"}, "a reference record has exactly"),
    ):
        with pytest.raises(kits.KitError, match=message):
            kits.parse_kit(over_pages([{**made.as_dict(), "source": source}]))


def test_a_record_whose_pages_moved_is_stale():
    display = kits.parse_kit(over_pages()).results[0].displays[0]
    kept = references.record(display, PDF_SHA, WIDE_TABLE).as_dict()
    kept["source"]["pages"] = [3, 6]
    kit = kits.parse_kit(over_pages([kept]))
    [stale] = references.problems(kit, display, WIDE_TABLE)
    assert "pages 3-6 -> 3-5" in stale and "the grid is unchanged" in stale


def test_a_re_pin_reads_the_pages_and_the_reading(tmp_path, monkeypatch):
    root = checkout(tmp_path, over_pages())
    monkeypatch.setattr("specfirst.paths.cache_dir", lambda _: tmp_path / "cache")
    calls = []

    def read_reference(pdf, table, first, last=None, reading=None):
        calls.append((pdf.name, table, first, last, reading))
        return copy.deepcopy(WIDE_TABLE)

    monkeypatch.setattr(csrparse, "read_reference", read_reference)
    [line] = references.lock(root, "demo", "the first record of a table over pages")
    assert line.startswith("Out1: grid none -> ")
    assert calls == [("CSR.pdf", "9-1.01", 3, 5, {"stub": 1})]
    [record] = kits.load_kit(root, "demo").references
    assert (record.page, record.last, record.grid) == (3, 5, csrparse.grid_sha256(WIDE_TABLE))


def test_the_build_reads_a_reference_through_its_reader(tmp_path, monkeypatch):
    """`build.csr_comparison` parses a reference as the re-pin does (`references.read`),
    so a table over pages or with a reading is read by the wide reader there too."""
    from specfirst.machine import build

    class Read(Exception):
        pass

    seen = []

    def read(origin, reference):
        seen.append((origin, reference))
        raise Read

    monkeypatch.setattr(references, "read", read)
    kit = kits.parse_kit(over_pages())
    display = kit.results[0].displays[0]
    with pytest.raises(Read):
        build.csr_comparison(tmp_path, kit, tmp_path / "kit", display, None, None, {}, {}, [])
    assert seen == [(tmp_path / "kit" / "gold/reference/csr/CSR.pdf", display.reference)]
    assert (display.reference.last, display.reference.reading_dict()) == (5, {"stub": 1})


def test_the_reader_gets_the_reading_as_the_kit_names_it(monkeypatch):
    """None: no reading (one page: format 1); {}: one page by the wide reader without a
    reading (ADR-044, second amendment of 2026-12-13, item 1); else the reading."""
    calls = []
    monkeypatch.setattr(csrparse, "read_reference",
                        lambda pdf, table, first, last, reading: calls.append(reading))
    for reading in (None, (), (("stub", 1),)):
        references.read(Path("CSR.pdf"), kits.CsrTable("CSR.pdf", 3, "9-1.01", reading=reading))
    assert calls == [None, {}, {"stub": 1}]
