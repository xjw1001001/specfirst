"""Releases (issue #56, docs/decisions/ADR-036.md): what a release tag must hold.

    python -m specfirst.release check [vX.Y.Z]
    python -m specfirst.release adrs [vX.Y.Z]
    python -m specfirst.release notes vX.Y.Z

`check` without a tag holds the checkout to the rules of every commit: one
version, a Semantic Version 0.x, in pyproject.toml, the package and
CITATION.cff; CHANGELOG.md in the Keep a Changelog form; the decision
records its section "Unreleased" lists are those git added since the last
release tag; env/engines.json is the manifest of the checkout and continues
the one of the last release. With a tag it holds the commit to be that
release: the version is the tag's, the changelog has its section with a
date, that section lists the decision records of the range, and
"Unreleased" lists none.

`adrs` prints the decision records git added in the range, as the changelog
lists them. `notes` prints the changelog's section of a release: the text of
the draft release.

A release is the owner's act (rule 6 of PLAN.md section 2.1): the workflow
.github/workflows/release.yml runs these checks on a tag the owner pushed
and drafts the release; the owner publishes it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

from specfirst import engines
from specfirst.paths import git_env, repo_root

CHANGELOG = "CHANGELOG.md"
CITATION = "CITATION.cff"
ADRS = "docs/decisions"
UNRELEASED = "Unreleased"
RECORDS = "Decision records"
# The parts of a release section (issue #56, item 1), in this order.
PARTS = (RECORDS, "Standard versions frozen", "Gates passed", "Schema versions")
TAGS = "v[0-9]*"
# Semantic Versioning 2.0.0 without pre-release and build parts; major 0 while the
# project is a prototype (ADR-036, decision 2).
_VERSION = re.compile(r"^0\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
# A release section: "## [name]" and whatever follows the name on the line.
_SECTION = re.compile(r"^## \[([^\]]+)\](.*)$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_ADR = re.compile(r"^- ADR-(\d{3})\b")  # a list item of the part "Decision records"
_ADR_FILE = re.compile(r"^docs/decisions/ADR-(\d{3})\.md$")
Out = Callable[[str], None]


# ---- the version --------------------------------------------------------------------------


def versions(root: Path) -> dict[str, str | None]:
    """The version as each file states it; None where the file states none."""
    def find(path: str, pattern: str) -> str | None:
        file = root / path
        if not file.is_file():
            return None
        match = re.search(pattern, file.read_text(encoding="ascii"), re.MULTILINE)
        return match.group(1) if match else None

    return {
        "pyproject.toml": find("pyproject.toml", r'^version = "([^"]*)"\s*$'),
        "src/specfirst/__init__.py": find("src/specfirst/__init__.py",
                                          r'^__version__ = "([^"]*)"\s*$'),
        CITATION: find(CITATION, r'^version: "?([^"\s]*)"?\s*$'),
    }


def version_problems(root: Path, tag: str | None = None) -> list[str]:
    found = versions(root)
    problems = [f"{path}: states no version" for path, value in found.items() if value is None]
    stated = {value for value in found.values() if value is not None}
    if len(stated) > 1:
        problems.append("the version differs: " + ", ".join(
            f"{path} {value}" for path, value in found.items() if value is not None))
    for value in sorted(stated):
        if not _VERSION.match(value):
            problems.append(f"{value}: not a version 0.MINOR.PATCH (Semantic Versioning; "
                            "major 0 while the project is a prototype)")
    if tag is not None and stated != {tag.removeprefix("v")}:
        problems.append(f"the tag {tag} needs the version {tag.removeprefix('v')}; the files "
                        f"state {', '.join(sorted(stated)) or 'none'}")
    return problems


# ---- the changelog ------------------------------------------------------------------------


def _date(rest: str) -> str | None:
    """What a section heading says after its name: nothing (None), the date after " - ",
    or the rest as written when it has another form, so that it is held to the form."""
    rest = rest.rstrip()
    if not rest:
        return None
    return rest[3:].strip() if rest.startswith(" - ") else rest


def sections(text: str) -> list[tuple[str, str | None, dict[str, list[str]]]]:
    """The release sections of a changelog: (name, date, {part heading: its lines})."""
    found: list[tuple[str, str | None, dict[str, list[str]]]] = []
    part: list[str] | None = None
    for line in text.splitlines():
        match = _SECTION.match(line)
        if match:
            found.append((match.group(1), _date(match.group(2)), {}))
            part = None
        elif line.startswith("### ") and found:
            part = found[-1][2].setdefault(line[4:].strip(), [])
        elif line.startswith("## ") or line.startswith("# "):
            part = None
        elif part is not None:
            part.append(line)
    return found


def listed_adrs(parts: dict[str, list[str]]) -> list[str]:
    """The decision records a section lists, as ADR-nnn, in the order written."""
    return [f"ADR-{match.group(1)}" for line in parts.get(RECORDS, [])
            if (match := _ADR.match(line))]


def changelog_problems(text: str, tag: str | None = None) -> list[str]:
    """Why the text is no changelog in the form of ADR-036 (Keep a Changelog 1.1.0)."""
    problems = []
    if not text.startswith("# Changelog\n"):
        problems.append("the first line must be '# Changelog'")
    for number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("## ") and not _SECTION.match(line):
            problems.append(f"line {number}: a section heading is '## [name]', with ' - "
                            "YYYY-MM-DD' after the name of a release")
    found = sections(text)
    names = [name for name, _, _ in found]
    if not names or names[0] != UNRELEASED:
        problems.append(f"the first section must be '## [{UNRELEASED}]'")
    if len(set(names)) != len(names):
        problems.append("a section stands twice")
    for name, date, parts in found:
        where = f"[{name}]"
        if name == UNRELEASED:
            if date is not None:
                problems.append(f"{where}: carries no date")
        else:
            if not _VERSION.match(name):
                problems.append(f"{where}: a section is {UNRELEASED} or a version 0.MINOR.PATCH")
            if date is None or not _DATE.match(date):
                problems.append(f"{where}: needs its date, as '## [{name}] - YYYY-MM-DD'")
            missing = [part for part in PARTS if part not in parts]
            if missing:
                problems.append(f"{where}: lacks the part(s) " + ", ".join(missing))
        listed = listed_adrs(parts)
        if len(set(listed)) != len(listed):
            problems.append(f"{where}: a decision record is listed twice")
        if listed != sorted(listed):
            problems.append(f"{where}: the decision records are not in the order of their "
                            "numbers")
    released = [name for name in names if name != UNRELEASED and _VERSION.match(name)]
    if released != sorted(released, key=_key, reverse=True):
        problems.append("the releases are not in order, the newest first")
    twice = [adr for adr in _counted(found) if _counted(found)[adr] > 1]
    if twice:
        problems.append("listed in two sections: " + ", ".join(sorted(twice)))
    if tag is not None:
        version = tag.removeprefix("v")
        if version not in names:
            problems.append(f"no section '## [{version}] - YYYY-MM-DD' for the tag {tag}")
        elif names.index(version) != 1:
            problems.append(f"[{version}]: the release of the tag must be the first after "
                            f"{UNRELEASED}")
        if found and found[0][0] == UNRELEASED and listed_adrs(found[0][2]):
            problems.append(f"[{UNRELEASED}]: lists decision records at the tag {tag}; they "
                            f"belong to [{version}]")
    return problems


def _key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _counted(found: list[tuple[str, str | None, dict[str, list[str]]]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for _, _, parts in found:
        for adr in set(listed_adrs(parts)):
            counts[adr] = counts.get(adr, 0) + 1
    return counts


def section_text(text: str, version: str) -> str | None:
    """The lines of one release section, without its heading."""
    lines = text.splitlines()
    for start, line in enumerate(lines):
        match = _SECTION.match(line)
        if match and match.group(1) == version:
            end = next((i for i in range(start + 1, len(lines))
                        if _SECTION.match(lines[i]) or re.match(r"^\[[^\]]+\]: ", lines[i])),
                       len(lines))
            return "\n".join(lines[start + 1:end]).strip() + "\n"
    return None


# ---- git: the range of a release ----------------------------------------------------------


class GitError(RuntimeError):
    """git could not answer."""


def _git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                          env={**os.environ, **git_env(root)})
    if done.returncode != 0:
        message = (done.stderr or done.stdout).strip().splitlines()
        raise GitError(f"git {' '.join(args)}: {message[-1] if message else 'failed'}")
    return done.stdout


def previous_tag(root: Path, tag: str | None = None) -> str | None:
    """The newest release tag that HEAD holds, other than `tag`."""
    tags = _git(root, "tag", "--list", TAGS, "--merged", "HEAD", "--sort=-v:refname").split()
    tags = [name for name in tags if name != tag and _VERSION.match(name.removeprefix("v"))]
    return tags[0] if tags else None


def added_adrs(root: Path, since: str | None) -> list[str]:
    """The decision records git added after `since` (None: in the whole history) that
    HEAD still holds, as ADR-nnn in the order of their numbers."""
    if _git(root, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise GitError("the clone is shallow: the range of a release needs the history "
                       "(git fetch --unshallow, or fetch-depth: 0 in a workflow)")
    span = [f"{since}..HEAD"] if since else ["HEAD"]
    # --no-renames: a record renumbered with `git mv` is added under its new number, and the
    # answer does not turn on the diff.renames setting of whoever runs it (rule R4).
    names = _git(root, "log", "--no-renames", "--diff-filter=A", "--name-only", "--format=",
                 *span, "--", ADRS)
    added = {match.group(1) for name in names.splitlines()
             if (match := _ADR_FILE.match(name.strip()))}
    return [f"ADR-{number}" for number in sorted(added)
            if (root / ADRS / f"ADR-{number}.md").is_file()]


def adr_problems(root: Path, text: str, tag: str | None = None) -> list[str]:
    """Why the changelog's list of decision records is not git's for the release range."""
    since = previous_tag(root, tag)
    added = added_adrs(root, since)
    name = tag.removeprefix("v") if tag else UNRELEASED
    listed: list[str] = []
    for section, _, parts in sections(text):
        if section == name:
            listed = listed_adrs(parts)
    span = f"{since}..HEAD" if since else "the history up to HEAD"
    problems = []
    missing = [adr for adr in added if adr not in listed]
    extra = [adr for adr in listed if adr not in added]
    if missing:
        problems.append(f"[{name}]: git added {', '.join(missing)} in {span}; the changelog "
                        "does not list them")
    if extra:
        problems.append(f"[{name}]: lists {', '.join(extra)}, which git did not add in {span}")
    return problems


def engine_problems(root: Path, tag: str | None = None) -> list[str]:
    """Why env/engines.json is not the manifest of the checkout, or does not continue the
    manifest of the last release."""
    problems = engines.stale(root)
    since = previous_tag(root, tag)
    if since is None or problems:
        return problems
    try:
        old = json.loads(_git(root, "show", f"{since}:{engines.MANIFEST}"))
    except (GitError, json.JSONDecodeError):
        return problems  # the last release had no manifest
    if engines.manifest_problems(old):
        return problems
    return [f"{engines.MANIFEST} since {since}: {line}"
            for line in engines.history_problems(old, engines.load(root))]


def heading_line(text: str, name: str) -> int | None:
    """The index, among the lines of `text`, of the heading of the section `name`."""
    for index, line in enumerate(text.splitlines()):
        match = _SECTION.match(line)
        if match and match.group(1) == name:
            return index
    return None


def own_release(root: Path, text: str) -> str | None:
    """The tag of the release this commit is, or None: the version the checkout states
    has a section of its own in the changelog, and no tag of it lies on another commit.

    The commit of a release moves "Unreleased" into the section of its version
    (ADR-036, decision 3). Before and after its tag that commit is checked as the
    release; the next commit is an ordinary one again, its range starting at the tag.
    """
    version = versions(root)["pyproject.toml"]
    if not version or not _VERSION.match(version) or heading_line(text, version) is None:
        return None
    tag = f"v{version}"
    try:
        head = _git(root, "rev-parse", "HEAD").strip()
    except GitError:
        return None
    try:
        tagged = _git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}")
    except GitError:
        return tag  # not tagged yet
    return tag if tagged.strip() == head else None


def _tag_problems(root: Path, tag: str) -> list[str]:
    """A tag that exists names the commit checked: HEAD."""
    try:
        head = _git(root, "rev-parse", "HEAD").strip()
        tagged = _git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}")
    except GitError:
        return []  # no such tag yet: the commit that is to be tagged is checked
    if tagged.strip() != head:
        return [f"the tag {tag} is on {tagged.strip()[:12]}, not on HEAD {head[:12]}: check "
                "out the tag first"]
    return []


def problems(root: Path, tag: str | None = None) -> list[str]:
    if tag is not None and not (tag.startswith("v") and _VERSION.match(tag[1:])):
        return [f"{tag}: a release tag is v0.MINOR.PATCH"]
    path = root / CHANGELOG
    if not path.is_file():
        return [f"{CHANGELOG} is missing"]
    text = path.read_text(encoding="ascii")
    found = _tag_problems(root, tag) if tag is not None else []
    tag = tag or own_release(root, text)
    found += version_problems(root, tag) + changelog_problems(text, tag)
    try:
        found += adr_problems(root, text, tag) + engine_problems(root, tag)
    except GitError as error:
        found.append(str(error))
    return found


# ---- the command --------------------------------------------------------------------------


def run(root: Path, action: str, tag: str | None = None, out: Out = print) -> int:
    if action == "check":
        found = problems(root, tag)
        for line in found:
            out(f"release: {line}")
        own = None if tag or not (root / CHANGELOG).is_file() else own_release(
            root, (root / CHANGELOG).read_text(encoding="ascii"))
        what = (f"the release {tag}" if tag else
                f"the checkout, the commit of the release {own}," if own else "the checkout")
        out("release: FAILED" if found else f"release: {what} holds: one version "
            f"({versions(root)['pyproject.toml']}), the changelog and its decision records, "
            "the engine manifest")
        return 1 if found else 0
    if action == "adrs":
        try:
            since = previous_tag(root, tag)
            added = added_adrs(root, since)
        except GitError as error:
            out(f"release: {error}")
            return 1
        for adr in added:
            lines = (root / ADRS / f"{adr}.md").read_text(encoding="ascii").splitlines()
            title = lines[0].removeprefix("# ").removeprefix(f"{adr}:").strip() if lines else ""
            out(f"- {adr}: {title}")
        return 0
    text = section_text((root / CHANGELOG).read_text(encoding="ascii"),
                        (tag or "").removeprefix("v"))
    if text is None:
        out(f"release: {CHANGELOG} has no section of {tag}")
        return 1
    out(text.rstrip("\n"))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m specfirst.release",
                                     description=__doc__.split("\n", 1)[0])
    parser.add_argument("action", choices=("check", "adrs", "notes"))
    parser.add_argument("tag", nargs="?", help="a release tag, vX.Y.Z")
    args = parser.parse_args(argv)
    if args.action == "notes" and not args.tag:
        parser.error("notes needs a tag")
    return run(repo_root(), args.action, args.tag)


if __name__ == "__main__":
    sys.exit(main())
