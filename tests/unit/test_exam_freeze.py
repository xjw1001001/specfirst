"""The code of a freeze (review N9 of exam-2; ADR-041, the amendment of 2026-12-11): a
sealed exam runs main as it is, but only while main's code is that of the commit of its
freeze tag. Fail closed: every path is held but docs/, kits/, tests/, scripts/, the rest
of .github/ and the texts of the top folder (a module there is imported first by `python
-m`, review P11-F1); the hashes of ADR-031 are a second guard. A scratch repository holds
the checkout's held paths under tags: one of the same tree, and one per planted change
(rule R5: each refusal is planted)."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from specfirst.exam import freeze, job
from specfirst.harness import units

ROOT = Path(__file__).resolve().parents[2]
UNIT = "tfl-ae-summary"
NEW = "added-folder/README.md"
CHANGES = {"unit": f"skills/{UNIT}/SKILL.md", "machine": "src/specfirst/machine/__init__.py",
           "scorer": "src/specfirst/score/rounds.py", "env": "env/requirements.lock",
           "workflow": ".github/workflows/exam.yml", "sources": "third_party/sources.yaml",
           "new": NEW, "top": "yaml.py"}
UNHELD = ("docs/rounds/x/round-001.json", "kits/seeds/seeds.yaml", "kits/seen.yaml",
          "tests/unit/test_x.py", "scripts/x.sh", ".github/workflows/ci.yml", "README.md",
          "Makefile")
ENV = {key: value for key, value in os.environ.items()
       if not key.startswith("GIT_")}  # never the caller's repository (lesson 98)
ENV.update({"GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})


def _git(folder: Path, *words: str) -> None:
    subprocess.run(["git", *words], cwd=folder, env=ENV, check=True, capture_output=True)


def _add_line(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((path.read_bytes() if path.exists() else b"")
                     + b"\n# a line the checkout does not have\n")


@pytest.fixture(scope="module")
def repo(tmp_path_factory) -> Path:
    """A scratch repository: the checkout's held paths and its .gitignore as they are under
    `same`, a line added to one file under each tag of CHANGES, to every UNHELD file
    under `unheld`, a branch `branch` and no tag of that name."""
    folder = tmp_path_factory.mktemp("freeze") / "repo"
    folder.mkdir()
    for relative in [*freeze.held_paths(ROOT), ".gitignore"]:
        (folder / relative).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, folder / relative)
    _git(folder, "init", "-q", "-b", "main")
    _git(folder, "add", "-A")
    _git(folder, "commit", "-q", "-m", "the freeze")
    _git(folder, "tag", "same")
    _git(folder, "branch", "branch")
    _git(folder, "update-ref", "refs/heads/refs/tags/fake", "same")  # a branch, not a tag
    for tag, paths in [*((tag, [path]) for tag, path in CHANGES.items()),
                       ("unheld", list(UNHELD))]:
        _git(folder, "checkout", "-q", "same")
        for relative in paths:
            _add_line(folder / relative)
        _git(folder, "add", "-A")
        _git(folder, "commit", "-q", "-m", f"{tag} changed")
        _git(folder, "tag", tag)
    _git(folder, "checkout", "-q", "main")
    return folder


def _line(what: str, tag: str) -> str:
    return f"exam: refused: {what} differs from the freeze {tag}"


def test_held_fails_closed() -> None:
    for path in ("src/specfirst/exam/job.py", "standard/versions.yaml", "env/r-version.txt",
                 "third_party/sources.yaml", ".claude/settings.json", "pyproject.toml",
                 ".github/workflows/exam.yml", NEW, "a-new-top/x/y.txt", "setup.py",
                 "setup.cfg", "yaml.py", "specfirst.py", ".gitattributes", ".gitignore"):
        assert freeze.held(path), path
    for path in UNHELD:
        assert not freeze.held(path), path
    assert freeze.part_of("a-new-top/x/y.txt") == freeze.OTHER
    assert freeze.part_of("yaml.py") == freeze.OTHER
    assert freeze.part_of(".github/workflows/exam.yml") == ".github/workflows/exam.yml"


def test_the_checkout_holds_the_code_of_a_tag_of_its_own_tree(repo) -> None:
    assert freeze.kits_problems(ROOT, repo, "same") == []


def test_a_change_of_an_unheld_path_is_no_difference(repo) -> None:
    # The state the job reads after the freeze, and what it does not run.
    assert freeze.kits_problems(ROOT, repo, "unheld") == []


def test_a_unit_changed_after_the_freeze_is_refused(repo) -> None:
    assert freeze.kits_problems(ROOT, repo, "unit") == [
        _line("skills/", "unit"), _line(f"the unit {UNIT}", "unit")]


def test_the_machine_changed_after_the_freeze_is_refused(repo) -> None:
    assert freeze.kits_problems(ROOT, repo, "machine") == [
        _line("src/", "machine"), _line("the machine", "machine")]


def test_code_in_no_units_hash_changed_after_the_freeze_is_refused(repo) -> None:
    # The scorer, a lock, the workflow, a list of sources, a folder no list names: no
    # hash of ADR-031 covers them.
    assert freeze.kits_problems(ROOT, repo, "scorer") == [_line("src/", "scorer")]
    assert freeze.kits_problems(ROOT, repo, "env") == [_line("env/", "env")]
    assert freeze.kits_problems(ROOT, repo, "workflow") == [
        _line(".github/workflows/exam.yml", "workflow")]
    assert freeze.kits_problems(ROOT, repo, "sources") == [_line("third_party/", "sources")]
    assert freeze.kits_problems(ROOT, repo, "new") == [_line(freeze.OTHER, "new")]
    # A module of the top folder: `python -m specfirst` imports it before the venv's.
    assert freeze.kits_problems(ROOT, repo, "top") == [_line(freeze.OTHER, "top")]


def test_a_tag_the_repository_does_not_hold_is_refused(repo) -> None:
    # A branch of that name is no freeze, nor a branch named refs/tags/<name>: only the
    # ref refs/tags/<name> itself names one (review P11-N1).
    for name in ("gate-freeze-9", "branch", "fake"):
        assert freeze.kits_problems(ROOT, repo, name) == [
            f"exam: refused: the freeze {name} is no tag of the repository"]


def test_a_record_of_a_sealed_round_is_held_to_the_freeze(repo) -> None:
    catalog, house = units.pair(ROOT)
    here = units.hashes(ROOT, [UNIT, "mod-treatment"], catalog, house)
    records = [{"unit": name, "conditions": {"unit": here["units"][name],
                                             "core": here[units.CORE],
                                             "machine": here[units.MACHINE]}}
               for name in (UNIT, "mod-treatment")]
    assert freeze.record_problems(ROOT, records, repo, "same") == []
    assert freeze.record_problems(ROOT, records, repo, "unit") == [
        _line("skills/", "unit"), _line(f"the unit {UNIT}", "unit")]
    assert freeze.record_problems(ROOT, records, repo, "scorer") == [_line("src/", "scorer")]
    assert freeze.record_problems(ROOT, records, repo, "gate-freeze-9") == [
        "exam: refused: the freeze gate-freeze-9 is no tag of the repository"]
    planted = [dict(records[0], conditions=dict(records[0]["conditions"], core="0" * 64))]
    assert freeze.record_problems(ROOT, planted, repo, "same") == [
        _line("the core reader", "same")]


def test_the_checkouts_own_paths_fail_closed(repo, tmp_path) -> None:
    clone = tmp_path / "clone"
    _git(tmp_path, "clone", "-q", str(repo), str(clone))
    assert freeze.kits_problems(clone, clone, "same") == []
    # What an install, a system or an editor leaves, a CRLF checkout, the state the job
    # reads: no difference.
    for relative in ("src/specfirst.egg-info/PKG-INFO", "src/specfirst/__pycache__/x.pyc",
                     "standard/Thumbs.db", "src/specfirst/x.py~", "docs/rounds/y.json",
                     "kits/seeds/z.age"):
        (clone / relative).parent.mkdir(parents=True, exist_ok=True)
        (clone / relative).write_bytes(b"left by a tool\n")
    scorer = clone / CHANGES["scorer"]
    scorer.write_bytes(scorer.read_bytes().replace(b"\n", b"\r\n"))
    assert freeze.kits_problems(clone, clone, "same") == []
    # A folder added on main, untracked or not, and a held file changed or deleted.
    (clone / "a-new-top").mkdir()
    (clone / "a-new-top" / "x.py").write_bytes(b"print('held')\n")
    assert freeze.kits_problems(clone, clone, "same") == [_line(freeze.OTHER, "same")]
    shutil.rmtree(clone / "a-new-top")
    for name in ("specfirst.py", "setup.py"):  # imported or run from the top folder
        (clone / name).write_bytes(b"print('held')\n")
        assert freeze.kits_problems(clone, clone, "same") == [_line(freeze.OTHER, "same")]
        (clone / name).unlink()
    (clone / "README.md").write_bytes(b"a text no step reads\n")
    assert freeze.kits_problems(clone, clone, "same") == []
    scorer.write_bytes(scorer.read_bytes() + b"# changed\r\n")
    (clone / "pyproject.toml").unlink()
    assert freeze.kits_problems(clone, clone, "same") == [
        _line("src/", "same"), _line("pyproject.toml", "same")]


def test_every_line_is_a_line_of_the_job_and_names_no_hash() -> None:
    catalog, _ = units.pair(ROOT)
    tag = "gate-freeze-1"
    lines = [_line(f"the unit {name}", tag) for name in sorted(catalog.units)]
    lines += [_line(part, tag) for part in (*freeze.NAMED, freeze.OTHER)]
    lines += [_line("the core reader", tag), _line("the machine", tag),
              f"exam: refused: the freeze {tag} is no tag of the repository",
              f"exam: the code is that of the freeze {tag}"]
    assert all(job.allowed(line) for line in lines), [line for line in lines
                                                       if not job.allowed(line)]
    # Every held part of the checkout is named (OTHER is for a folder added later).
    assert {freeze.part_of(path) for path in freeze.held_paths(ROOT)} <= set(freeze.NAMED)
