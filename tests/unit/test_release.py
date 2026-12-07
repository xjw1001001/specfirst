"""The checks of a release (issue #56, ADR-036).

The planted defects: a changelog whose list of decision records is not what
git added in the range, a version that differs between two files or is no
0.x version, a changelog out of form, and an engine manifest that lost an
entry since the last release.
"""

from __future__ import annotations

import pytest

from specfirst import engines, release

HEAD = "# Changelog\n\nThe form is Keep a Changelog.\n\n"
PARTS = ("### Standard versions frozen\n\n- none\n\n### Gates passed\n\n- none\n\n"
         "### Schema versions\n\n- none\n\n")


def records(*numbers: int) -> str:
    return "### Decision records\n\n" + "".join(
        f"- ADR-{n:03d}: the decision {n} (see ADR-000)\n" for n in numbers) + "\n"


def changelog(unreleased: tuple[int, ...] = (), **releases: tuple[int, ...]) -> str:
    """`releases` newest first: v0_2_0=(3,) writes the section [0.2.0]."""
    text = HEAD + "## [Unreleased]\n\n" + records(*unreleased)
    for name, numbers in releases.items():
        version = name.removeprefix("v").replace("_", ".")
        text += f"## [{version}] - 2027-01-0{len(text) % 9 + 1}\n\n" + records(*numbers) + PARTS
    return text


# ---- the files of the checkout ------------------------------------------------------------


def test_the_checkout_states_one_version(root):
    found = release.versions(root)
    assert set(found) == {"pyproject.toml", "src/specfirst/__init__.py", "CITATION.cff"}
    assert release.version_problems(root) == []
    assert len(set(found.values())) == 1


def test_the_changelog_of_the_checkout_has_the_form(root):
    text = (root / release.CHANGELOG).read_text(encoding="ascii")
    assert release.changelog_problems(text) == []
    found = release.sections(text)
    assert found[0][0] == release.UNRELEASED
    for name, _, parts in found:
        assert all(part in parts for part in release.PARTS), name
    # Every decision record a section lists is a file. That every file is listed, and in
    # the section of its range, is held by `python -m specfirst.release check` on git's
    # history (a shallow clone, as in CI, has none); it is not a unit test, so that a
    # track which merges a record does not fail here before the changelog has its line.
    listed = [adr for _, _, parts in found for adr in release.listed_adrs(parts)]
    files = {path.stem for path in (root / release.ADRS).glob("ADR-*.md")}
    assert len(listed) >= 27 and set(listed) <= files


# ---- the version --------------------------------------------------------------------------


@pytest.fixture
def checkout(repo, git):
    """A git repository with the files a release check reads; returns (path, commit)."""
    def write(path: str, text: str) -> None:
        file = repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text.encode("ascii"))

    def commit(message: str, **files: str) -> None:
        for path, text in files.items():
            write(path.replace("__", "/"), text)
        git(repo, "add", "-A")
        git(repo, "commit", "--quiet", "-m", message)

    write("pyproject.toml", '[project]\nname = "specfirst"\nversion = "0.1.0"\n')
    write("src/specfirst/__init__.py", '"""doc"""\n\n__version__ = "0.1.0"\n')
    write("CITATION.cff", 'cff-version: 1.2.0\ntitle: specfirst\nversion: "0.1.0"\n')
    write("docs/decisions/ADR-000.md", "# ADR-000: first\n")
    write("docs/decisions/ADR-001.md", "# ADR-001: second\n")
    write("CHANGELOG.md", changelog((0, 1)))
    git(repo, "add", "-A")
    git(repo, "commit", "--quiet", "-m", "two decision records")
    return repo, commit


def test_a_version_that_differs_or_is_no_0_x_version_fails(checkout):
    repo, _ = checkout
    assert release.version_problems(repo) == []
    assert release.version_problems(repo, "v0.1.0") == []
    assert release.version_problems(repo, "v0.2.0") == [
        "the tag v0.2.0 needs the version 0.2.0; the files state 0.1.0"]
    init = repo / "src" / "specfirst" / "__init__.py"
    init.write_text('__version__ = "0.1.1"\n', encoding="ascii")
    (problem,) = release.version_problems(repo)
    assert problem.startswith("the version differs: pyproject.toml 0.1.0, "
                              "src/specfirst/__init__.py 0.1.1")
    for bad in ("1.0.0", "0.1", "0.01.0", "0.1.0rc1", "v0.1.0"):
        for path, line in (("pyproject.toml", f'version = "{bad}"\n'),
                           ("src/specfirst/__init__.py", f'__version__ = "{bad}"\n'),
                           ("CITATION.cff", f'version: "{bad}"\n')):
            (repo / path).write_text(line, encoding="ascii")
        assert release.version_problems(repo) == [
            f"{bad}: not a version 0.MINOR.PATCH (Semantic Versioning; major 0 while the "
            "project is a prototype)"], bad
    (repo / "CITATION.cff").unlink()
    assert "CITATION.cff: states no version" in release.version_problems(repo)


# ---- the form of the changelog ------------------------------------------------------------


def test_a_changelog_out_of_form_fails():
    good = changelog((5,), v0_2_0=(3, 4), v0_1_0=(0, 1, 2))
    assert release.changelog_problems(good) == []
    assert release.changelog_problems(good, "v0.2.0") == [
        "[Unreleased]: lists decision records at the tag v0.2.0; they belong to [0.2.0]"]
    at_tag = changelog((), v0_2_0=(3, 4), v0_1_0=(0, 1, 2))
    assert release.changelog_problems(at_tag, "v0.2.0") == []
    assert release.changelog_problems(at_tag, "v0.1.0") == [
        "[0.1.0]: the release of the tag must be the first after Unreleased"]
    assert release.changelog_problems(at_tag, "v0.3.0") == [
        "no section '## [0.3.0] - YYYY-MM-DD' for the tag v0.3.0"]

    def bad(text: str) -> str:
        return "; ".join(release.changelog_problems(text))

    assert "the first line must be" in bad(good.replace("# Changelog", "# Changes", 1))
    assert "the first section must be" in bad(good.replace("## [Unreleased]\n", "", 1))
    assert "needs its date" in bad(good.replace("## [0.2.0] - 2027", "## [0.2.0] 2027"))
    assert "needs its date" in bad(good.replace("[0.1.0] - 2027-01-0", "[0.1.0] - January "))
    assert "the releases are not in order" in bad(changelog((), v0_1_0=(0,), v0_2_0=(1,)))
    assert "lacks the part(s) Gates passed" in bad(good.replace("### Gates passed\n", "", 1))
    assert "listed in two sections: ADR-003" in bad(changelog((3,), v0_2_0=(3, 4)))
    assert "a decision record is listed twice" in bad(changelog((5, 5)))
    assert "not in the order of their numbers" in bad(changelog((6, 5)))
    assert "a section is Unreleased or a version" in bad(good.replace("[0.2.0]", "[next]"))
    assert "carries no date" in bad(good.replace("## [Unreleased]", "## [Unreleased] - 2027"))


def test_only_the_list_items_of_the_part_are_decision_records():
    """A title that names another record, and a record named in another part, add nothing."""
    text = changelog((1, 2)).replace("### Decision records", "### Added\n\n- ADR-099 is "
                                     "prepared\n\n### Decision records", 1)
    (_, _, parts), = release.sections(text)
    assert release.listed_adrs(parts) == ["ADR-001", "ADR-002"]
    assert release.section_text(changelog((7,), v0_1_0=(0, 1)), "0.1.0").startswith(
        "### Decision records\n\n- ADR-000")
    assert release.section_text(changelog((7,)), "0.1.0") is None


# ---- the range of a release ---------------------------------------------------------------


def test_the_changelog_lists_what_git_added_in_the_range(checkout, git):
    """The acceptance point of the issue: the list matches git log for the release range."""
    repo, commit = checkout
    assert release.added_adrs(repo, None) == ["ADR-000", "ADR-001"]
    assert release.adr_problems(repo, changelog((0, 1))) == []
    # Planted: a record the changelog lacks, and one git never added.
    assert release.adr_problems(repo, changelog((0,))) == [
        "[Unreleased]: git added ADR-001 in the history up to HEAD; the changelog does not "
        "list them"]
    assert release.adr_problems(repo, changelog((0, 1, 2))) == [
        "[Unreleased]: lists ADR-002, which git did not add in the history up to HEAD"]

    # The owner tags v0.1.0 on the commit whose changelog has the section.
    commit("release 0.1.0", **{"CHANGELOG.md": changelog((), v0_1_0=(0, 1))})
    text = (repo / "CHANGELOG.md").read_text(encoding="ascii")
    assert release.adr_problems(repo, text, "v0.1.0") == []  # before the tag exists
    git(repo, "tag", "v0.1.0")
    assert release.previous_tag(repo, "v0.1.0") is None and release.previous_tag(repo) == "v0.1.0"
    assert release.adr_problems(repo, text, "v0.1.0") == []  # and on the tag, as the workflow
    assert release.adr_problems(repo, text) == []  # nothing unreleased

    # After the release: one new record, and one amended.
    commit("ADR-002", **{"docs__decisions__ADR-002.md": "# ADR-002: third\n",
                         "docs__decisions__ADR-000.md": "# ADR-000: first, amended\n"})
    assert release.added_adrs(repo, "v0.1.0") == ["ADR-002"]
    assert release.adr_problems(repo, text) == [
        "[Unreleased]: git added ADR-002 in v0.1.0..HEAD; the changelog does not list them"]
    next_text = changelog((2,), v0_1_0=(0, 1))
    assert release.adr_problems(repo, next_text) == []
    moved = changelog((1, 2), v0_1_0=(0,))
    assert release.adr_problems(repo, moved) == [
        "[Unreleased]: lists ADR-001, which git did not add in v0.1.0..HEAD"]
    # A tag that is no release tag is not the start of a range.
    git(repo, "tag", "catalog@4")
    git(repo, "tag", "v-next")
    assert release.previous_tag(repo) == "v0.1.0"

    said: list[str] = []
    assert release.run(repo, "adrs", out=said.append) == 0
    assert said == ["- ADR-002: third"]
    said.clear()
    assert release.run(repo, "notes", "v0.1.0", out=said.append) == 0
    assert said[0].startswith("### Decision records\n\n- ADR-000")
    assert release.run(repo, "notes", "v0.9.0", out=said.append) == 1


def test_a_renumbered_record_is_added_under_its_new_number(checkout, git):
    """Review of repo-1, F2: a record renumbered with git mv is a rename to git's log, which
    would leave it out of the range; the check reads adds without rename detection, under
    any setting of diff.renames."""
    repo, commit = checkout
    body = "".join(f"Line {n} of the record, the same before and after.\n" for n in range(30))
    commit("ADR-002", **{"docs__decisions__ADR-002.md": "# ADR-002: third\n" + body})
    git(repo, "mv", "docs/decisions/ADR-002.md", "docs/decisions/ADR-003.md")
    (repo / "docs/decisions/ADR-003.md").write_bytes(("# ADR-003: third\n" + body).encode("ascii"))
    commit("renumber ADR-002 to ADR-003 after merging main")
    for setting in ("true", "copies", "false"):
        git(repo, "config", "diff.renames", setting)
        assert release.added_adrs(repo, None) == ["ADR-000", "ADR-001", "ADR-003"], setting
    assert release.adr_problems(repo, changelog((0, 1, 3))) == []
    assert release.adr_problems(repo, changelog((0, 1))) == [
        "[Unreleased]: git added ADR-003 in the history up to HEAD; the changelog does not "
        "list them"]


def test_the_gate_check_at_a_release_and_after_it(checkout, git, monkeypatch):
    """Review of repo-1, F1: the check of the gate passes on the commit of a release, before
    and after its tag, and on the commit after it, with its plants seen on each."""
    from specfirst import repogate

    monkeypatch.setattr(release, "engine_problems", lambda root, tag=None: [])
    repo, commit = checkout

    def gate() -> list[str]:
        said: list[str] = []
        assert repogate.release_check(repo, said.append), said
        assert not [line for line in said if "NOT SEEN" in line]
        return said

    said = gate()  # records under [Unreleased]
    assert said[0].startswith("release: the checkout holds")
    assert len([line for line in said if line.startswith("planted:")]) == 2

    commit("release 0.1.0", **{"CHANGELOG.md": changelog((), v0_1_0=(0, 1))})
    assert release.own_release(repo, changelog((), v0_1_0=(0, 1))) == "v0.1.0"
    said = gate()  # the commit of the release, before its tag
    assert said[0].startswith("release: the checkout, the commit of the release v0.1.0, holds")
    assert "planted: [0.1.0] without ADR-001: seen" in said
    git(repo, "tag", "v0.1.0")
    assert gate()[0].startswith("release: the checkout, the commit of the release v0.1.0,")

    commit("after the release", **{"README.md": "more\n"})
    assert release.own_release(repo, changelog((), v0_1_0=(0, 1))) is None
    said = gate()  # an ordinary commit again, its range from the tag
    assert said[0] == ("release: the checkout holds: one version (0.1.0), the changelog and "
                       "its decision records, the engine manifest")
    assert any(line.startswith("planted: [Unreleased] without a record: not made") for line in said)

    # The check of a tag names the commit of that tag.
    said = []
    assert release.run(repo, "check", "v0.1.0", out=said.append) == 1
    assert said[0].startswith("release: the tag v0.1.0 is on ")
    assert release.run(repo, "check", "0.1.0", out=said.append) == 1
    assert said[-2] == "release: 0.1.0: a release tag is v0.MINOR.PATCH"


def test_a_heading_without_brackets_is_reported():
    text = changelog((5,), v0_1_0=(0,)).replace("## [0.1.0] - ", "## 0.1.0 - ")
    assert any(problem.startswith("line ") and "a section heading is" in problem
               for problem in release.changelog_problems(text))


def test_the_release_workflow_runs_on_a_tag_only_and_publishes_nothing(root):
    """Review of repo-1, N3: what ADR-036 decision 4 says of release.yml, held."""
    import re

    import yaml

    flow = yaml.safe_load((root / ".github/workflows/release.yml").read_text(encoding="ascii"))
    assert flow[True] == {"push": {"tags": ["v[0-9]*"]}}  # YAML reads the key `on` as True
    assert flow["permissions"] == {"contents": "read"}
    (job,) = flow["jobs"].values()
    assert job["if"] == "github.repository == 'xjw1001001/specfirst'"
    assert job["permissions"] == {"contents": "write"}
    checkout = job["steps"][0]
    assert re.fullmatch(r"actions/checkout@[0-9a-f]{40}", checkout["uses"])
    assert checkout["with"] == {"fetch-depth": 0, "persist-credentials": False}
    assert [step["uses"] for step in job["steps"] if "uses" in step] == [checkout["uses"]]
    scripts = "\n".join(step.get("run", "") for step in job["steps"])
    assert "specfirst.release check \"$GITHUB_REF_NAME\"" in scripts
    assert "gh release create" in scripts and "--draft" in scripts and "--verify-tag" in scripts
    assert "gh release edit" not in scripts and "upload" not in scripts
    assert "secrets." not in (root / ".github/workflows/release.yml").read_text(encoding="ascii")


def test_a_shallow_clone_cannot_tell_the_range(checkout, git, tmp_path):
    repo, commit = checkout
    commit("ADR-002", **{"docs__decisions__ADR-002.md": "# ADR-002: third\n"})
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "--quiet", "--depth", "1", repo.as_uri(), str(shallow))
    with pytest.raises(release.GitError, match="the clone is shallow"):
        release.added_adrs(shallow, None)
    (found,) = [line for line in release.problems(shallow) if "shallow" in line]
    assert "fetch-depth: 0" in found


def test_the_whole_check_of_a_checkout(checkout, git, monkeypatch):
    """`python -m specfirst.release check`, with the engine manifest: stale, then written,
    then an entry lost since the last release."""
    repo, commit = checkout
    for path, _ in engines.FILES:
        file = repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(f"content of {path}\n".encode("ascii"))
    (repo / engines.UPSTREAM).write_bytes(b"# no file of another engine\n")
    said: list[str] = []
    assert release.run(repo, "check", out=said.append) == 1
    assert said == ["release: env/engines.json is missing: specfirst engines manifest --write",
                    "release: FAILED"]

    def write_manifest() -> dict:
        path = repo / engines.MANIFEST
        old = engines.load(repo) if path.is_file() else engines.empty()
        new = engines.updated(old, engines.current(repo))
        path.write_bytes(engines.text_of(new).encode("ascii"))
        return new

    first = write_manifest()
    commit("the engine manifest", **{"CHANGELOG.md": changelog((), v0_1_0=(0, 1))})
    said.clear()
    assert release.run(repo, "check", "v0.1.0", out=said.append) == 0, said
    assert said == ["release: the release v0.1.0 holds: one version (0.1.0), the changelog "
                    "and its decision records, the engine manifest"]
    git(repo, "tag", "v0.1.0")
    assert release.run(repo, "check", "v0.1.0", out=said.append) == 0
    assert release.run(repo, "check", out=said.append) == 0
    assert release.run(repo, "check", "v1.0.0", out=said.append) == 1
    assert said[-2] == "release: v1.0.0: a release tag is v0.MINOR.PATCH"

    # A lock changes: the manifest is stale until it is written again, and then it
    # continues the manifest of v0.1.0.
    (repo / "env" / "r-packages.lock").write_bytes(b"another library\n")
    assert any("env/r-packages.lock" in line for line in release.engine_problems(repo))
    second = write_manifest()
    assert len(second["superseded"]) == 1
    commit("a new R library")
    assert release.engine_problems(repo) == []

    # Planted: the manifest is written anew from nothing, and the superseded entry is lost.
    lost = engines.updated(engines.empty(), engines.current(repo))
    (repo / engines.MANIFEST).write_bytes(engines.text_of(lost).encode("ascii"))
    old = next(e for e in first["entries"] if e["name"] == "env/r-packages.lock")
    assert release.engine_problems(repo) == [
        f"env/engines.json since v0.1.0: env/r-packages.lock at {old['sha256'][:12]}: "
        "removed from the manifest"]
