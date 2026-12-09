"""`specfirst progress --out DIR`: the progress page, built from git only (issue #48, ADR-040).

It writes `index.html` (self-contained: inline CSS, one small inline script,
nothing fetched; a dashboard that reads on a phone, in a light and a dark theme, the
amendment of site-2) and `progress.json` from committed files only:

- the tree of one commit (`--rev`, default HEAD), exported by `git archive`
  into a scratch folder: the versions of the standard, the catalog's units
  and entries, the house, `standard/BACKLOG.yaml`, the round records
  `docs/rounds/` (read by `specfirst.roundfiles`, the one place their format
  lands), `docs/decisions/` and `docs/state/`;
- `git log` of that commit for the contributors of each unit (names only);
- the track branches as git knows them (`refs/remotes/origin/track/*`):
  which units they change, and which units have entries only there;
- optionally (`--api DIR`) the answers of the GitHub API that the workflow
  `.github/workflows/pages.yml` saved: pull request state and open issues by
  label. Without them the page says so.

It never reads a person's machine, a run folder or a kit, and opens no
network connection. progress.json is a function of the commit, the branch
tips it lists and the API answers: no clock (rule R4). The time of the build
is an input (`--built-at`, which the workflow gives), shown on the page and
kept out of progress.json; without it the page takes the commit's time.
"""

from __future__ import annotations

import hashlib
import html
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from fractions import Fraction
from math import floor
from pathlib import Path
from string import Template
from urllib.parse import quote

import yaml

from specfirst import roundfiles
from specfirst.paths import git_env

FORMAT = 2  # of progress.json; 2 adds `outputs` to each score (ADR-040, site-2)
STALE_HOURS = 26  # a daily build and slack for a late scheduled run (issue #48, item 3)
TEMPLATE = "viewer/progress.html"
OUT_FILES = ("index.html", "progress.json")
TRACK_REFS = "refs/remotes/origin/track/"
# What the build exports of a commit. A path a unit's `code` names is exported too.
EXPORTED = ("standard", "skills", "src/specfirst/compile", "src/specfirst/machine",
            roundfiles.FOLDER, "docs/decisions", "docs/state")
API_FILES = ("pulls.jsonl", "issues.jsonl")
STATES = ("no entries", "on a track branch only", "not scored", "scored on train or dev",
          "scored on test")
_BUILT_AT = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
_DEFAULTS_SCHEMA = re.compile(r"^house-defaults\.v([0-9]+)$")
_TOKEN = re.compile(r"[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+")


class ProgressError(RuntimeError):
    """The page cannot be built: a committed file is wrong, or git failed."""


# -- git ----------------------------------------------------------------------------


class Git:
    """git in a checkout, also one that the other operating system's git made."""

    def __init__(self, root: Path):
        self.root = root
        self.env = {**os.environ, **git_env(root), "LC_ALL": "C", "TZ": "UTC"}

    def run(self, *args: str) -> bytes:
        done = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=self.root,
                              env=self.env, capture_output=True)
        if done.returncode != 0:
            message = done.stderr.decode("utf-8", "replace").strip()
            raise ProgressError(f"git {' '.join(args[:3])} failed: {message}")
        return done.stdout

    def text(self, *args: str) -> str:
        return self.run(*args).decode("utf-8", "replace")

    def ok(self, *args: str) -> bool:
        return subprocess.run(["git", *args], cwd=self.root, env=self.env,
                              capture_output=True).returncode == 0

    def export(self, rev: str, paths: tuple[str, ...] | list[str], into: Path) -> None:
        """The files of `rev` under `paths` (those it has), written into `into`."""
        listed = [p for p in self.text("ls-tree", "--name-only", rev, "--", *paths)
                  .splitlines() if p]
        if not listed:
            return
        data = self.run("archive", "--format=tar", rev, "--", *listed)
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(into, filter="data")

    def time(self, rev: str, *paths: str) -> str | None:
        """The committer time of the newest commit of `rev` (that touches `paths`), UTC."""
        found = self.text("log", "-1", "--format=%ct", rev, "--", *paths).strip()
        return iso(int(found)) if found else None


def iso(seconds: int) -> str:
    return datetime.fromtimestamp(seconds, tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def seconds_of(text: str) -> int:
    if not _BUILT_AT.match(text):
        raise ProgressError(f"'{text}' is not a time of the form YYYY-MM-DDTHH:MM:SSZ (UTC)")
    return int(datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=UTC).timestamp())


HOUR_MS = 3600 * 1000


def freshness(built_ms: int, now_ms: int, limit_hours: int = STALE_HOURS) -> tuple[str, int]:
    """The rule of the page's one script (viewer/progress.html), in the same arithmetic:
    the word of the label and the whole hours since the build. A build more than
    `limit_hours` old is stale; one exactly that old is not (issue #48, item 3). The gate
    holds the page's script byte for byte to the template and this rule to the hours
    around the limit; pages.yml runs the script itself under node (ADR-040, decision 6)."""
    age = now_ms - built_ms
    hours = age // HOUR_MS if age > 0 else 0
    return ("Stale" if age > limit_hours * HOUR_MS else "Fresh"), hours


# The SHA-256 of the one script of viewer/progress.html (the ASCII text between its tags): the
# script whose rule `freshness` is, and the filter of the rows (ADR-040, amendment of site-2).
# A change of the script is a change of this pin, and of `freshness` when the rule changes, in
# the same commit. The gate holds the page's script to it, so a changed template is seen
# (review of site-1, pass 2, P2-1); pages.yml runs the script under node.
SCRIPT_SHA256 = "34f6bd8a0ed53ff38662e6bf76a582809e3b296f9c299e2a4f21ed1a22d79979"


# -- the standard of one tree -------------------------------------------------------


@dataclass
class Tree:
    """What the page reads of the standard of one commit."""
    root: Path
    versions: dict  # label -> versions.Version
    catalog: object | None = None  # the newest catalog version
    default: tuple | None = None  # the default pair (catalog, house), as runs hash
    house: object | None = None  # the newest version of the default house
    problems: list[str] = field(default_factory=list)  # no path: they reach progress.json
    details: list[str] = field(default_factory=list)  # the errors' own text, for the log


def _newest(versions: dict, kind: str, prefix: str | None = None) -> str | None:
    labels = [v.label for v in versions.values() if v.kind == kind
              and (prefix is None or v.label.split("@")[0] == prefix)]
    return max(labels, key=lambda label: int(label.rsplit("@", 1)[1])) if labels else None


def read_tree(root: Path, want_default: bool = True) -> Tree:
    from specfirst.compile import catalog as catalogs
    from specfirst.compile import house as houses
    from specfirst.compile import versions as versioning

    try:
        known = versioning.load(root)
    except (OSError, yaml.YAMLError) as error:
        # The type of the error only: its text names the scratch folder, and progress.json
        # is the same for the same commit (rule R4, review of site-1 pass 1, finding 1).
        return Tree(root, {}, problems=[
            f"standard/versions.yaml cannot be read ({type(error).__name__})"],
            details=[str(error)])
    tree = Tree(root, known)
    try:
        newest = _newest(known, "catalog")
        if newest:
            tree.catalog = catalogs.load(versioning.folder(root, newest))
        house_id = versioning.DEFAULT_HOUSE.split("@")[0]
        newest_house = _newest(known, "house", house_id)
        if newest_house:
            tree.house = houses.load(versioning.folder(root, newest_house))
        if want_default:
            tree.default = houses.load_pair(root)
    except Exception as error:  # a branch may hold a standard this code cannot read
        tree.problems.append(f"the standard cannot be read ({type(error).__name__})")
        tree.details.append(str(error))
    return tree


def units_with_entries(catalog) -> set[str]:
    return {unit for entry in catalog.entries.values() for unit in entry.units} \
        if catalog is not None else set()


def unit_pathspecs(tree: Tree, unit: str) -> list[str]:
    """The paths that make a unit up, in every version of the standard (for `git log`):
    its entries and the files they name, its house templates, its skill, its code."""
    specs: set[str] = set()
    catalogs = [c for c in (tree.catalog, tree.default[0] if tree.default else None) if c]
    houses = [h for h in (tree.house, tree.default[1] if tree.default else None) if h]
    for catalog in catalogs:
        for entry in catalog.entries.values():
            if unit not in entry.units:
                continue
            for named in (f"entries/{entry.id}.yaml", entry.reading, entry.phrasings,
                          entry.compile):
                if named:
                    specs.add(f":(glob)standard/catalog@*/{named}")
        code = ((catalog.raw.get("units") or {}).get(unit) or {}).get("code") \
            if isinstance((catalog.raw.get("units") or {}).get(unit), dict) else None
        for path in code or []:
            specs.add(str(path))
    for house in houses:
        for named in ((house.ars.get("families") or {}).get(unit),
                      (house.layout.get("families") or {}).get(unit)):
            if named:
                specs.add(f":(glob)standard/houses/*/{named}")
    specs.add(f"skills/{unit}")
    return sorted(specs)


def review_counts(tree: Tree, unit: str) -> dict | None:
    """Of the unit's entries that have a house default in the newest house version: how
    many are provisional (pending review) and how many are not (confirmed by the house),
    as ADR-029, decision 3 marks them. None when that version marks nothing."""
    house = tree.house
    if house is None or house.defaults_file is None:
        return None
    matched = _DEFAULTS_SCHEMA.match(str(house.raw.get("defaults_schema") or ""))
    if not matched or int(matched.group(1)) < 1:
        return None
    from specfirst.compile import catalog as catalogs
    from specfirst.compile import versions as versioning

    try:
        catalog = catalogs.load(versioning.folder(tree.root, house.catalog_label))
    except Exception:
        return None
    defaults = house.defaults_file.get("defaults") or {}
    confirmed = pending = 0
    for entry in catalog.entries.values():
        if unit not in entry.units:
            continue
        body = defaults.get(entry.id)
        if entry.per_family and isinstance(body, dict) and "units" in body:
            body = (body.get("units") or {}).get(unit)
        if not isinstance(body, dict):
            continue
        cases = [body, *[c for c in (body.get("cases") or []) if isinstance(c, dict)]]
        if any(case.get("provisional") is True for case in cases):
            pending += 1
        else:
            confirmed += 1
    return {"confirmed": confirmed, "pending": pending, "of": confirmed + pending,
            "house": house.label}


# -- the API answers ----------------------------------------------------------------


def read_api(folder: Path | None) -> dict:
    """The answers the workflow saved: pull requests by head branch, open issues by label.
    Unavailable, with the reason, when a file is missing or unreadable."""
    if folder is None:
        return {"state": "unavailable", "reason": "no API answers were given (--api)"}
    hashes, lines = {}, {}
    for name in API_FILES:
        path = folder / name
        if not path.is_file():
            return {"state": "unavailable", "reason": f"the API answer {name} is missing "
                    "(the call failed or was not made)"}
        data = path.read_bytes()
        hashes[name] = hashlib.sha256(data).hexdigest()
        try:
            lines[name] = [json.loads(line) for line in data.decode("utf-8").splitlines()
                           if line.strip()]
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            return {"state": "unavailable", "reason": f"the API answer {name} is not JSON "
                    f"lines ({error})"}
    pulls: dict[str, dict] = {}
    for item in lines["pulls.jsonl"]:
        if not (isinstance(item, dict) and isinstance(item.get("number"), int)
                and isinstance(item.get("head"), str)):
            return {"state": "unavailable", "reason": "a line of pulls.jsonl lacks number "
                    "or head"}
        state = "merged" if item.get("merged") else str(item.get("state"))
        known = pulls.get(item["head"])
        if known is None or item["number"] > known["number"]:
            pulls[item["head"]] = {"number": item["number"], "state": state}
    issues: dict[str, int] = {}
    for item in lines["issues.jsonl"]:
        if not (isinstance(item, dict) and isinstance(item.get("labels"), list)):
            return {"state": "unavailable", "reason": "a line of issues.jsonl lacks labels"}
        for label in item["labels"]:
            issues[str(label)] = issues.get(str(label), 0) + 1
    return {"state": "available", "sha256": hashes,
            "pulls": dict(sorted(pulls.items())), "issues": dict(sorted(issues.items()))}


# -- numbers ------------------------------------------------------------------------


def _tenths(value: Fraction) -> int:
    """A value in tenths, rounded half away from zero."""
    scaled = abs(value) * 10
    whole = floor(scaled + Fraction(1, 2))
    return whole if value >= 0 else -whole


def percent_text(share: Fraction) -> str:
    tenths = _tenths(share * 100)
    return f"{tenths // 10}.{tenths % 10}%"


def points_text(delta: Fraction, signed: bool = True) -> str:
    tenths = _tenths(delta * 100)
    sign = "+" if tenths > 0 and signed else ("-" if tenths < 0 else "")
    tenths = abs(tenths)
    return f"{sign}{tenths // 10}.{tenths % 10}"


def _score(newest: roundfiles.Round | None, before: roundfiles.Round | None,
           current_hash: str | None) -> dict | None:
    if newest is None:
        return None
    share = newest.share
    found: dict = {"round": newest.number, "split": newest.split,
                   "line": newest.line, "lines": newest.lines,
                   "cells": {"right": newest.right, "of": newest.of},
                   "outputs": newest.outputs,
                   "text": percent_text(share) if share is not None else None,
                   "current": bool(current_hash) and newest.unit_hash == current_hash,
                   "file": newest.path}
    if before is not None and before.share is not None and share is not None:
        found["change"] = {"against": before.number,
                           "points": points_text(share - before.share)}
    else:
        found["change"] = None
    return found


# -- the build ----------------------------------------------------------------------


@dataclass
class Inputs:
    rev: str = "HEAD"
    api: Path | None = None
    built_at: str | None = None


def _branches(git: Git, head: str) -> list[dict]:
    found = []
    listed = git.text("for-each-ref", "--format=%(refname) %(objectname)", TRACK_REFS)
    for line in sorted(listed.splitlines()):
        ref, _, commit = line.partition(" ")
        if not commit:
            continue
        name = "track/" + ref[len(TRACK_REFS):]
        merged = git.ok("merge-base", "--is-ancestor", commit, head)
        found.append({"name": name, "commit": commit, "merged": merged})
    return found


def _rounds(git: Git, head: str, export: Path) -> tuple[str, list[roundfiles.Round]]:
    """The name of the content check, as run on the exported commit, and the rounds."""
    name, check = roundfiles.content_check(export)
    folder = export / roundfiles.FOLDER
    if not folder.is_dir():
        return name, []
    found = []
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        relative = path.relative_to(export).as_posix()
        if roundfiles.is_note(relative):
            continue
        try:
            found.append(roundfiles.parse(relative, path.read_bytes(), check))
        except roundfiles.RoundError as error:
            raise ProgressError(str(error)) from None
    return name, found


def _backlog_open(export: Path) -> list[dict]:
    path = export / "standard" / "BACKLOG.yaml"
    if not path.is_file():
        return []
    raw = yaml.safe_load(path.read_text(encoding="ascii")) or {}
    records = raw.get("records") if isinstance(raw, dict) else None
    return [r for r in records or [] if isinstance(r, dict) and r.get("status") == "open"]


def _names_entry(target: str, entries: set[str], unit: str) -> bool:
    if unit in re.findall(r"[a-z][a-z0-9-]*", target):
        return True
    for token in _TOKEN.findall(target):
        for suffix in (".md", ".yaml"):
            if token.endswith(suffix):
                token = token[:-len(suffix)]
        if token in entries:
            return True
    return False


def history(git: Git, *revs: str) -> list[tuple[str, list[str]]]:
    """(author name, files changed) of every commit of `revs` that is not a merge, in one
    pass of git log."""
    raw = git.text("log", "--no-merges", "--no-renames", "--format=%x00%an", "--name-only",
                   *revs)
    found = []
    for block in raw.split("\0")[1:]:
        lines = block.splitlines()
        found.append((lines[0].strip() if lines else "", [f for f in lines[1:] if f]))
    return found


def _glob(pattern: str) -> re.Pattern[str]:
    """A pathspec of glob magic: `*` matches within one folder name."""
    return re.compile("".join("[^/]*" if c == "*" else re.escape(c) for c in pattern) + "$")


def matcher(specs: list[str]) -> Callable[[str], bool]:
    """Whether a path falls under one of the pathspecs of `unit_pathspecs`."""
    globs = [_glob(s[len(":(glob)"):]) for s in specs if s.startswith(":(glob)")]
    plain = [s.rstrip("/") for s in specs if not s.startswith(":(glob)")]

    def matches(path: str) -> bool:
        return any(g.match(path) for g in globs) or any(
            path == p or path.startswith(p + "/") for p in plain)
    return matches


def _contributors(commits: list[tuple[str, list[str]]], specs: list[str]) -> list[str]:
    matches = matcher(specs)
    return sorted({name for name, files in commits if name and any(map(matches, files))})


def _touches(commits: list[tuple[str, list[str]]], specs: list[str]) -> bool:
    matches = matcher(specs)
    return any(any(map(matches, files)) for _, files in commits)


def _first_line(path: Path) -> str:
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip():
            return line.lstrip("#").strip()
    return ""


def collect(root: Path, inputs: Inputs | None = None) -> dict:
    """Everything the page shows, as progress.json holds it."""
    from specfirst.compile import backlog
    from specfirst.harness import units as harness_units

    inputs = inputs or Inputs()
    git = Git(root)
    head = git.text("rev-parse", "--verify", f"{inputs.rev}^{{commit}}").strip()
    api = read_api(inputs.api)
    branches = _branches(git, head)
    with tempfile.TemporaryDirectory(prefix="specfirst-progress-") as scratch:
        export = Path(scratch) / "head"
        export.mkdir()
        git.export(head, EXPORTED, export)
        tree = read_tree(export)
        if tree.problems or tree.default is None:
            raise ProgressError("; ".join(tree.details or tree.problems)
                                or "no default pair of the standard")
        default_catalog, default_house = tree.default
        code = sorted({str(path) for body in (default_catalog.raw.get("units") or {}).values()
                       if isinstance(body, dict) for path in body.get("code") or []})
        if code:
            git.export(head, code, export)
        check_name, rounds = _rounds(git, head, export)

        # the units of the track branches that are not merged
        branch_units: dict[str, set[str]] = {}
        branch_trees: dict[str, Tree] = {}
        for branch in branches:
            if branch["merged"]:
                continue
            into = Path(scratch) / ("branch-" + hashlib.sha256(
                branch["name"].encode()).hexdigest()[:12])
            into.mkdir()
            git.export(branch["commit"], ("standard", "skills"), into)
            other = read_tree(into, want_default=False)
            if other.problems:
                branch["problem"] = "; ".join(other.problems)
            branch_trees[branch["name"]] = other
            branch_units[branch["name"]] = units_with_entries(other.catalog)

        main_units = units_with_entries(tree.catalog) | units_with_entries(default_catalog)
        order: list[str] = []
        kinds: dict[str, str] = {}
        titles: dict[str, str] = {}
        for catalog in (default_catalog, tree.catalog):
            for unit_id, unit in (catalog.units if catalog else {}).items():
                if unit_id not in order:
                    order.append(unit_id)
                    kinds[unit_id] = str(unit.kind)
                    titles[unit_id] = str(unit.title)
        for house in (default_house, tree.house):
            for family in sorted({*(house.ars.get("families") or {}),
                                  *(house.layout.get("families") or {})} if house else ()):
                if family not in order:
                    order.append(family)
                    kinds[family] = "table_family"
                    titles[family] = ""
        on_branches = sorted({u for found in branch_units.values() for u in found}
                             - set(order))
        for unit_id in on_branches:
            order.append(unit_id)
            for name in sorted(branch_trees):
                catalog = branch_trees[name].catalog
                if catalog is not None and unit_id in catalog.units:
                    kinds[unit_id] = str(catalog.units[unit_id].kind)
                    titles[unit_id] = str(catalog.units[unit_id].title)
                    break

        # A round of a unit with no row would be counted and shown nowhere (review of
        # site-1, pass 1, finding 4): it stops the build, as the round session's check
        # refuses a unit outside the catalog.
        for found in rounds:
            if found.unit not in order:
                raise ProgressError(f"{found.path}: a round of a unit with no entry on this "
                                    "commit or an unmerged track branch")
            if found.kind != kinds.get(found.unit, found.kind):
                raise ProgressError(f"{found.path}: a round of a {found.kind}, the unit is a "
                                    f"{kinds[found.unit]}")

        open_records = _backlog_open(export)
        commits = history(git, head)
        branch_commits = {b["name"]: history(git, f"{head}..{b['commit']}")
                          for b in branches if not b["merged"]}
        rows = []
        for unit_id in order:
            in_default = unit_id in default_catalog.units
            current = harness_units.unit_hash(export, unit_id, default_catalog,
                                              default_house) if in_default else None
            specs = unit_pathspecs(tree, unit_id)
            if unit_id in on_branches:
                for name in sorted(branch_trees):
                    if unit_id in branch_units.get(name, set()):
                        specs = sorted(set(specs) | set(unit_pathspecs(branch_trees[name],
                                                                       unit_id)))
            own = [r for r in rounds if r.unit == unit_id]
            train = _score(*roundfiles.newest(own, roundfiles.TRAINING), current)
            test = _score(*roundfiles.newest(own, roundfiles.TESTING), current)
            if test and test["current"]:
                state = "scored on test"
            elif own:
                state = "scored on train or dev"
            elif unit_id in main_units:
                state = "not scored"
            elif any(unit_id in found for found in branch_units.values()):
                state = "on a track branch only"
            else:
                state = "no entries"
            gap = None
            if train and test:
                newest_train = roundfiles.newest(own, roundfiles.TRAINING)[0]
                newest_test = roundfiles.newest(own, roundfiles.TESTING)[0]
                why = roundfiles.pairing(newest_train, newest_test)
                if why:
                    gap = {"points": None, "not_comparable": why}
                elif newest_train.share is not None and newest_test.share is not None:
                    gap = {"points": points_text(newest_train.share - newest_test.share,
                                                 signed=False),
                           "not_comparable": []}
            entries = {e.id for c in (default_catalog, tree.catalog) if c
                       for e in c.entries.values() if unit_id in e.units}
            backlog_open = sorted(str(r.get("id")) for r in open_records
                                  if _names_entry(str(r.get("target") or ""), entries,
                                                  unit_id))
            touched = [b for b in branches
                       if not b["merged"] and _touches(branch_commits[b["name"]], specs)]
            newest_round = max(own, key=lambda r: r.number) if own else None
            rows.append({
                "unit": unit_id, "kind": kinds.get(unit_id, ""), "title": titles.get(unit_id, ""),
                "state": state,
                "hash": current,
                "train": train, "test": test,
                "current": (None if not (train or test) else
                            all(s["current"] for s in (train, test) if s)),
                "train_minus_test": gap,
                "review": review_counts(tree, unit_id),
                "open": {"backlog": backlog_open,
                         "issues": (api["issues"].get(unit_id, 0)
                                    if api["state"] == "available" else None)},
                "contributors": _contributors(commits, specs),
                "branches": [{"name": b["name"],
                              "pr": (api["pulls"].get(b["name"], {"number": None,
                                                                  "state": "none"})
                                     if api["state"] == "available" else None)}
                             for b in touched],
                "newest_round": ({"file": newest_round.path,
                                  "committed": git.time(head, newest_round.path)}
                                 if newest_round else None),
            })

        shared = {}
        for name in harness_units.SHARED:
            try:
                shared[name] = harness_units.shared_hash(export, name)
            except harness_units.UnitError:
                shared[name] = None
        records = backlog.load(export) if (export / backlog.FILE).is_file() else []
        counts = {status: sum(1 for r in records if r.get("status") == status)
                  for status in backlog.STATUSES}
        decisions = sorted((p.name[:-3], _first_line(p))
                           for p in (export / "docs" / "decisions").glob("ADR-*.md"))
        state_files = sorted((p.name, _first_line(p))
                             for p in (export / "docs" / "state").glob("*.md"))
        versions = [{"label": v.label, "kind": v.kind, "status": v.status, "date": v.date}
                    for v in sorted(tree.versions.values(),
                                    key=lambda v: (v.kind, v.label.split("@")[0],
                                                   int(v.label.rsplit("@", 1)[1])))]
    return {
        "format": FORMAT,
        "head": {"commit": head, "time": git.time(head)},
        "inputs": {
            "branches": [{k: b[k] for k in ("name", "commit", "merged", "problem") if k in b}
                         for b in branches],
            "api": {k: api[k] for k in ("state", "reason", "sha256") if k in api},
            "round_check": check_name,
        },
        "standard": {"default": {"catalog": default_catalog.label,
                                 "house": default_house.label},
                     "newest": {"catalog": tree.catalog.label if tree.catalog else None,
                                "house": tree.house.label if tree.house else None},
                     "versions": versions},
        "shared": shared,
        "states": list(STATES),
        "stale_hours": STALE_HOURS,
        "rows": rows,
        "backlog": counts,
        "decisions": [{"id": d, "title": t} for d, t in decisions],
        "state_files": [{"file": f, "title": t} for f, t in state_files],
        "rounds": len(rounds),
    }


# -- the page -----------------------------------------------------------------------
#
# The page of the amendment of site-2 (ADR-040): a header with the provenance and the
# freshness pill, summary tiles, the Overall block, the table (a card per row under
# 43.75rem), lettered notes, "How to read this page" and the rest. Everything below is
# a function of progress.json, the time of the build and the template.


def _e(value: object) -> str:
    return html.escape(str(value), quote=True)


def _url(*parts: str) -> str:
    from specfirst.engines import REPOSITORY

    return _e("/".join((REPOSITORY, *(quote(p, safe="/") for p in parts))))


def _time_text(stamp: str | None) -> str:
    """A UTC time of the form YYYY-MM-DDTHH:MM:SSZ as the page prints it, to the minute."""
    return f"{stamp[:10]} {stamp[11:16]} UTC" if stamp else ""


STATE_CLASS = {"no entries": "st-empty", "on a track branch only": "st-branch",
               "not scored": "st-none", "scored on train or dev": "st-train",
               "scored on test": "st-test"}
# The four classes of the outputs of a score, strict first (ADR-040, amendment of site-2):
# (name, css class, the count from `outputs`).
CLASSES = (("strict", "c1", lambda o: o["strict"]),
           ("lenient", "c2", lambda o: o["lenient"] - o["strict"]),
           ("produced", "c3", lambda o: o["produced"] - o["lenient"]),
           ("not produced", "c4", lambda o: o["gold"] - o["produced"]))
SPLITS_SHOWN = (("train", "Train or dev"), ("test", "Test"))
# The columns: (header, cell classes, note letter). On a phone each row is a compact card
# (ADR-040, amendment of site-2) whose lines the class c-* of a cell places: the unit, its
# kind and its state, then the title; the scores and the gap (c-score, c-gap); the open
# items, branches and confirmed defaults (c-open, c-branch, c-conf); a muted last line
# (c-meta). The state's own cell (c-state) gives way to a copy on the first line.
COLUMNS = (("Unit", "", ""), ("State", "c-state", ""), ("Train", "num c-score", "a"),
           ("Test", "num c-score", "a"), ("Train - test", "num c-gap", "b"),
           ("Open", "c-open", "c"), ("Branches", "c-branch", "d"), ("Confirmed", "num c-conf", ""),
           ("Contributors", "c-meta", ""), ("Newest round", "c-meta c-new", ""),
           ("Unit hash", "c-meta", ""))
NONE = '<span class="muted">-</span>'  # a cell with nothing to show; left out of a card
NOTES = (
    ("a", "Train, Test: the newest round on train or dev kits, and on test or sealed kits: "
     "the share of the twin's gold cells right on the line of the reader's arm R on the "
     "documents alone (input set docs), with its change in points against the round "
     "before in the same column, or 'first'. The split is named when it is dev or sealed; "
     "'older code' when the round's unit hash is not the current one; 'no score' for a "
     "round without such a line. When a round has more than one such line, the one with "
     "the most kits."),
    ("b", "Train - test: the difference in points, with its sign and an arrow (up when train "
     "is higher), only for two rounds that the pairing rule of ADR-031 allows; otherwise "
     "'not comparable', with the reasons in progress.json."),
    ("c", "Open: open records of standard/BACKLOG.yaml that name the unit or one of its "
     "entries, and open issues labelled with the unit (from the GitHub API). An issue with "
     "two such labels counts on both rows, and twice in the tile."),
    ("d", "Branches: unmerged branches track/* with commits that change the unit's files, "
     "with the state of their newest pull request (from the GitHub API)."),
    ("e", "Overall: the outputs of the newest round of each row in the column, summed, in "
     "four classes. Strict: its rows, columns and every cell equal gold's. Lenient: every "
     "gold cell present and equal, more rows or columns allowed. Produced: built, not "
     "lenient. Not produced: in gold, not built. Outputs that wait for a decision are left "
     "out (ADR-014); rounds on older code count too."),
)


def _note(letter: str) -> str:
    return (f'<sup class="nm"><a href="#note-{letter}" aria-label="note {letter}">{letter}</a>'
            "</sup>")


def _fold(title: str, inner: str) -> str:
    """A block as a closed details element, shown on a phone in place of its wide form
    (class wide): one line until it is opened; the same content, without ids."""
    return f'<details class="card fold"><summary>{_e(title)}</summary>{inner}</details>'


def _share(part: int, whole: int) -> str:
    return percent_text(Fraction(part, whole)) if whole else "-"


def _signed(points: str) -> str:
    """A difference in points as the page prints it: sign, number, arrow."""
    if points.startswith("-"):
        return f"&#8722;{_e(points[1:])} &#9660;"
    if points.strip("0.") == "":
        return f"{_e(points)} ="
    return f"+{_e(points)} &#9650;"


def _score_cell(score: dict | None) -> str:
    if not score:
        return NONE
    if score.get("text") is None:
        return _e(f"round {score['round']:03d}: no score")
    change = score.get("change")
    detail = [f"{change['points']} pts" if change else "first"]
    if score["split"] in ("dev", "sealed"):
        detail.append(score["split"])
    if not score["current"]:
        detail.append("older code")
    return (f'<span class="v">{_e(score["text"])}</span>'
            f'<span class="d">{_e(", ".join(detail))}</span>')


def _gap_cell(gap: dict | None) -> str:
    if not gap:
        return NONE
    points = gap["points"]
    if points is None:
        return "not comparable"
    if points.strip("0.-") == "":
        said = "train equal to test"
    else:
        side = "lower" if points.startswith("-") else "higher"
        said = f"train {points.lstrip('-')} points {side} than test"
    return (f'<span class="nw" aria-hidden="true">{_signed(points)}</span>'
            f'<span class="vh">{_e(said)}</span>')


def _age(seconds: int) -> str:
    hours = max(seconds, 0) // 3600
    return f"{hours} h" if hours < 48 else f"{hours // 24} d"


def _row(row: dict, data: dict, built: int) -> str:
    review = row["review"]
    opened = row["open"]
    backlog = opened["backlog"]
    open_parts = [f'<span class="nw" title="{_e(", ".join(backlog))}">backlog {len(backlog)}'
                  "</span>" if backlog else '<span class="nw">backlog 0</span>']
    if opened["issues"] is not None:
        issues = f"issues {opened['issues']}"
        open_parts.append(
            f'<a class="nw" href="{_url("issues")}?q=is%3Aissue+is%3Aopen+label%3A'
            f'{_e(row["unit"])}">{issues}</a>' if opened["issues"] else
            f'<span class="nw">{issues}</span>')
    branches = []
    for branch in row["branches"]:
        link = f'<a href="{_url("tree", branch["name"])}">{_e(branch["name"])}</a>'
        pr = branch["pr"]
        if pr and pr["number"]:
            link += (f'<span class="d"><a href="{_url("pull", str(pr["number"]))}">'
                     f'PR #{pr["number"]}</a> {_e(pr["state"])}</span>')
        elif pr:
            link += '<span class="d">no pull request</span>'
        branches.append(f"<li>{link}</li>")
    newest = row["newest_round"]
    if newest and newest["committed"]:
        age = _age(built - seconds_of(newest["committed"]))
        fresh = (f'<a class="nw" href="{_url("blob", data["head"]["commit"], newest["file"])}">'
                 f'{_e(newest["committed"][:10])}</a><span class="d">{_e(age)} before the '
                 "build</span>")
    else:
        fresh = NONE
    state = STATE_CLASS.get(row["state"], "st-none")
    cells = [
        f'<span class="pill {state}">{_e(row["state"])}</span>',
        _score_cell(row["train"]),
        _score_cell(row["test"]),
        _gap_cell(row["train_minus_test"]),
        " <br>".join(open_parts),
        f"<ul>{''.join(branches)}</ul>" if branches else NONE,
        f"{review['confirmed']} of {review['of']}" if review and review["of"] else NONE,
        _e(", ".join(row["contributors"])) or NONE,
        fresh,
        f'<code title="{_e(row["hash"])}">{_e(row["hash"][:12])}</code>' if row["hash"] else
        NONE,
    ]
    # On a card the state stands on the first line, beside the unit and its kind: a copy
    # that only a phone shows (class m), named for screen readers; the State cell gives way.
    head = (f'<th scope="row" role="rowheader" aria-colindex="1"><code>{_e(row["unit"])}</code> '
            f'<span class="chip">{_e(row["kind"].replace("_", " "))}</span> '
            f'<span class="pill {state} m"><span class="vh">State: </span>'
            f'{_e(row["state"])}</span>'
            + (f'<span class="title">{_e(row["title"])}</span>' if row["title"] else "")
            + "</th>")
    tds = []
    for number, ((name, css, _), cell) in enumerate(zip(COLUMNS[1:], cells, strict=True), 2):
        # A cell with nothing to show is left out of a card, but for the two scores.
        classes = " ".join(c for c in (css, "empty" if cell == NONE and name not in (
            "Train", "Test") else "") if c)
        shown = f' class="{classes}"' if classes else ""
        tds.append(f'<td role="cell" aria-colindex="{number}"{shown} data-label="{_e(name)}">'
                   f"<div>{cell}</div></td>")
    # The roles keep the table's semantics where a card's CSS display drops them.
    return (f'<tr role="row" data-kind="{_e(row["kind"])}" data-state="{_e(row["state"])}" '
            f'data-who="{_e(chr(10).join(row["contributors"]))}">{head}{"".join(tds)}</tr>')


def overall(data: dict) -> dict:
    """The Overall block's numbers: for train and test, the rows with a score whose
    outputs are known, the four classes, the outputs in gold, and the cells right."""
    found = {}
    for column, _ in SPLITS_SHOWN:
        scores = [r[column] for r in data["rows"]
                  if r[column] and r[column].get("outputs") and r[column]["outputs"]["gold"]]
        found[column] = {
            "rows": len(scores),
            "classes": [(name, css, sum(count(s["outputs"]) for s in scores))
                        for name, css, count in CLASSES],
            "gold": sum(s["outputs"]["gold"] for s in scores),
            "right": sum(s["cells"]["right"] for s in scores),
            "cells": sum(s["cells"]["of"] for s in scores)}
    return found


def _bar(classes: list, gold: int) -> str:
    """One stacked bar of the four classes as SVG: widths in percent of gold, from the
    rounded running sums, so the parts add up to the whole; a part at zero draws nothing."""
    rects, before = [], 0
    for name, css, count in classes:
        if not count:
            continue
        start = _tenths(Fraction(before, gold) * 100)
        before += count
        end = _tenths(Fraction(before, gold) * 100)
        rects.append(f'<rect class="{css}" x="{start / 10:g}%" y="0" '
                     f'width="{(end - start) / 10:g}%" height="12">'
                     f"<title>{_e(name)}: {count} of {gold} outputs ({_share(count, gold)})"
                     "</title></rect>")
    return ('<div class="bar"><svg aria-hidden="true" focusable="false" '
            'xmlns="http://www.w3.org/2000/svg">' + "".join(rects) + "</svg></div>")


def _overall(data: dict) -> str:
    numbers = overall(data)
    parts = ['<section class="card" aria-labelledby="h-overall">',
             f'<h2 id="h-overall">Overall&#160;{_note("e")}</h2>']
    if not any(numbers[c]["rows"] for c, _ in SPLITS_SHOWN):
        parts.append("<p>Nothing is scored yet: no unit or table family has a round record "
                     "with a score.</p></section>")
        return "\n".join(parts)
    parts.append('<div class="overall">')
    for column, title in SPLITS_SHOWN:
        found = numbers[column]
        rows = found["rows"]
        parts.append(f'<div class="split"><h3>{title} <span class="muted">{rows} '
                     f"{'row' if rows == 1 else 'rows'}</span></h3>")
        if not rows:
            parts.append(f"<p>No row has a {title.lower()} round with a score yet.</p></div>")
            continue
        parts.append(_bar(found["classes"], found["gold"]))
        parts.append('<ul class="legend">' + "".join(
            f'<li><span class="sw {css}" aria-hidden="true"></span>{_e(name)} '
            f'<span class="num">{count} ({_share(count, found["gold"])})</span></li>'
            for name, css, count in found["classes"]) + "</ul>")
        parts.append(f'<p class="muted">Of {found["gold"]} outputs in gold. Cells right: '
                     f'{found["right"]} of {found["cells"]} '
                     f'({_share(found["right"], found["cells"])}).</p></div>')
    parts.append("</div></section>")
    return "\n".join(parts)


def tiles(data: dict) -> list[tuple[str, str]]:
    """The summary tiles: (number, label), counted from progress.json."""
    rows = data["rows"]
    families = sum(1 for r in rows if r["kind"] == "table_family")
    api = data["inputs"]["api"]["state"] == "available"
    issues = sum(r["open"]["issues"] or 0 for r in rows) if api else None
    return [
        (str(len(rows)), f"rows: {len(rows) - families} units, {families} table families"),
        (str(sum(1 for r in rows if r["train"])), "with a train or dev round"),
        (str(sum(1 for r in rows if r["test"])), "with a test round"),
        (str(sum(1 for r in rows if r["state"] == "not scored")), "not scored"),
        (str(data["backlog"].get("open", 0)), "open backlog records"),
        ("-" if issues is None else str(issues), "open issues on units"
         + ("" if api else " (no API answers)")),
        (str(sum(1 for b in data["inputs"]["branches"] if not b["merged"])),
         "track branches in flight"),
    ]


def _tiles(data: dict) -> str:
    return ('<ul class="tiles" aria-label="Summary">' + "".join(
        f'<li class="tile"><span class="n">{_e(n)}</span><span class="l">{_e(label)}</span>'
        "</li>" for n, label in tiles(data)) + "</ul>")


def _option(value: str, shown: str | None = None) -> str:
    return f'<option value="{_e(value)}">{_e(shown if shown is not None else value)}</option>'


def _table(data: dict, built: int) -> str:
    rows = data["rows"]
    kinds = sorted({r["kind"] for r in rows})
    names = sorted({n for r in rows for n in r["contributors"]})
    filters = (
        '<div class="filters" id="filters" role="search" aria-label="Filter the rows" hidden>'
        '<div class="field"><label for="f-kind">Kind</label><select id="f-kind">'
        + _option("", "All kinds") + "".join(_option(k, k.replace("_", " ")) for k in kinds)
        + '</select></div><div class="field"><label for="f-state">State</label>'
        '<select id="f-state">' + _option("", "All states")
        + "".join(_option(s) for s in data["states"])
        + '</select></div><div class="field"><label for="f-who">Contributor</label>'
        '<select id="f-who">' + _option("", "Anyone") + "".join(_option(n) for n in names)
        + '</select></div><div class="field grow"><label for="f-text">Search</label>'
        '<input id="f-text" type="search" autocomplete="off" '
        'placeholder="unit, title, branch, name"></div>'
        '<p id="f-shown" aria-live="polite"></p></div>')
    head = "".join(
        f'<th scope="col" role="columnheader" aria-colindex="{number}">{_e(name)}'
        f'{"&#160;" + _note(letter) if letter else ""}</th>'
        for number, (name, _, letter) in enumerate(COLUMNS, 1))
    body = "\n".join(_row(row, data, built) for row in rows)
    notes = ('<ol class="notes wide" type="a">' + "".join(
        f'<li id="note-{letter}">{_e(text)}</li>' for letter, text in NOTES) + "</ol>\n"
        + _fold("Notes", '<ol class="notes" type="a">' + "".join(
            f"<li>{_e(text)}</li>" for _, text in NOTES) + "</ol>"))
    return "\n".join([
        '<section class="card flush" aria-labelledby="h-units">',
        '<h2 id="h-units">Units and table families</h2>', filters,
        '<div class="tablebox"><table id="units" class="units" role="table" '
        f'aria-colcount="{len(COLUMNS)}">',
        f'<thead role="rowgroup"><tr role="row">{head}</tr></thead>',
        f'<tbody role="rowgroup">\n{body}\n</tbody>',
        "</table></div>", notes, "</section>"])


def _howto(data: dict) -> str:
    meanings = {
        "no entries": "the unit has no entry in the catalog of this commit or of an unmerged "
                      "track branch.",
        "on a track branch only": "entries on an unmerged branch track/*, none on this "
                                  "commit.",
        "not scored": "entries on this commit, no round record.",
        "scored on train or dev": "round records, but no test round on the current unit "
                                  "hash; a test round on older code counts here.",
        "scored on test": "the newest round on test or sealed kits is on the current unit "
                          "hash."}
    states = "".join(
        f'<dt><span class="pill {STATE_CLASS[s]}">{_e(s)}</span></dt><dd>'
        f"{_e(meanings.get(s, ''))}</dd>" for s in data["states"])
    terms = [
        ("Unit hash", "the hash of the unit on this commit against the default pair of the "
         "standard (specfirst unit hash, ADR-031); the first 12 characters, the whole hash in "
         "its title."),
        ("Confirmed", "of the unit's entries with a house default in the newest house "
         "version, those not marked provisional (ADR-029); '-' until a version marks them."),
        ("Contributors", "author names of the commits that changed the unit's files, from "
         "git log."),
        ("Newest round", "the date its file was committed, and how long before the build."),
        ("Freshness", f"the page does not update itself. With scripts on, the pill says Fresh "
         f"or Stale: a build more than {data['stale_hours']} hours old is stale. With "
         "scripts off it gives the rule, and the time of the build stands above it."),
        ("Filters", "with scripts on, the filters above the table hide rows by kind, state, "
         "contributor and text; nothing else changes. With scripts off every row is shown "
         "and the filters are not."),
        ("On a phone", "each row is a card: the unit and its kind on top, then the columns "
         "in the same order, each with its name; a column with nothing to show is left out "
         "of the card, but for the two scores."),
    ]
    return "\n".join([
        '<details class="card" id="howto"><summary>How to read this page</summary>',
        "<h3>States</h3>", f'<dl class="states">{states}</dl>',
        "<h3>Columns and more</h3>", '<dl class="states">' + "".join(
            f"<dt>{_e(t)}</dt><dd>{_e(d)}</dd>" for t, d in terms) + "</dl>",
        "<p>The notes under the table, lettered, say what the scores, the gap, the open "
        "items, the branches and the Overall block count.</p>", "</details>"])


def _about(data: dict) -> str:
    std = data["standard"]
    inputs = data["inputs"]
    shared = "".join(f'<li>{_e(n)}: <code title="{_e(h)}">{_e(h[:12])}</code></li>' if h else
                     f"<li>{_e(n)}: <code>-</code></li>" for n, h in data["shared"].items())
    versions = "".join(f"<li><code>{_e(v['label'])}</code>: {_e(v['status'])}"
                       + (f", {_e(v['date'])}" if v["date"] else "") + "</li>"
                       for v in std["versions"])
    backlog = _e(", ".join(f"{n} {s}" for s, n in data["backlog"].items() if n)
                 or "no records")
    decisions = "".join(f"<li>{_e(d['title'] or d['id'])}</li>" for d in data["decisions"])
    handovers = "".join(f"<li>docs/state/{_e(s['file'])}: {_e(s['title'])}</li>"
                        for s in data["state_files"])
    listed = ", ".join(f'{_e(b["name"])} <code title="{_e(b["commit"])}">{_e(b["commit"][:12])}'
                       "</code>" + (" (merged)" if b["merged"] else "")
                       for b in inputs["branches"]) or "none"
    api = ("from the GitHub API, read-only" if inputs["api"]["state"] == "available"
           else "not available: " + inputs["api"]["reason"])
    standard = "".join([
        f"<p>Default pair: <code>{_e(std['default']['catalog'])}</code> with "
        f"<code>{_e(std['default']['house'])}</code>. Newest: "
        f"<code>{_e(std['newest']['catalog'])}</code>, "
        f"<code>{_e(std['newest']['house'])}</code>.</p>",
        f"<ul>{versions}</ul>",
        f"<p>Shared components:</p><ul>{shared}</ul>",
        f"<p>Review backlog, standard/BACKLOG.yaml: {backlog}.</p>"])
    built = "".join([
        "<ul>",
        f"<li>From the commit <code>{_e(data['head']['commit'])}</code> only: committed "
        "files and git log, no run folder, no kit.</li>",
        f"<li>{data['rounds']} round records read; each passed the content check "
        f"<code>{_e(inputs['round_check'])}</code>.</li>",
        f"<li>Track branches read from git: {listed}.</li>",
        f"<li>Branch and pull request state: {_e(api)}.</li></ul>"])
    return "\n".join([
        '<div class="grid2 wide">',
        '<section class="card" aria-labelledby="h-standard">',
        f'<h2 id="h-standard">The standard</h2>{standard}</section>',
        '<section class="card" aria-labelledby="h-built">',
        f'<h2 id="h-built">How this page was built</h2>{built}</section>',
        "</div>",
        _fold("The standard", standard),
        _fold("How this page was built", built),
        '<details class="card" id="decisions"><summary>Decision records '
        f"({len(data['decisions'])})</summary>",
        f'<ul class="cols">{decisions}</ul></details>',
        '<details class="card" id="handovers"><summary>Track handovers '
        f"({len(data['state_files'])})</summary>",
        f"<ul>{handovers}</ul></details>"])


def _csp_hash(text: str) -> str:
    import base64

    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("ascii")).digest()) \
        .decode("ascii") + "'"


def inline_blocks(page: str, tag: str) -> list[str]:
    return re.findall(rf"<{tag}>(.*?)</{tag}>", page, flags=re.S)


def render(data: dict, built_at: str, template: str) -> str:
    built = seconds_of(built_at)
    head = data["head"]
    api = data["inputs"]["api"]
    values = {
        "built_iso": built_at,
        "built_text": _time_text(built_at),
        "built_ms": str(built * 1000),
        "stale_hours": str(data["stale_hours"]),
        "head_full": _e(head["commit"]),
        "head_short": _e(head["commit"][:12]),
        "head_url": _url("commit", head["commit"]),
        "head_iso": _e(head["time"] or ""),
        "head_text": _e(_time_text(head["time"])),
        "api_line": _e("Branch and pull request state come from the GitHub API."
                       if api["state"] == "available" else
                       "Branch and pull request state are not shown: " + api["reason"] + "."),
        "tiles": _tiles(data),
        "overall": _overall(data),
        "table": _table(data, built),
        "howto": _howto(data),
        "about": _about(data),
        "csp": "",
    }
    page = Template(template).substitute(values)
    styles = inline_blocks(page, "style")
    scripts = inline_blocks(page, "script")
    csp = ("default-src 'none'; base-uri 'none'; form-action 'none'; "
           "style-src " + " ".join(_csp_hash(s) for s in styles) + "; "
           "script-src " + " ".join(_csp_hash(s) for s in scripts))
    values["csp"] = csp
    page = Template(template).substitute(values)
    return page.encode("ascii", "xmlcharrefreplace").decode("ascii")


def dumps(data: dict) -> str:
    return json.dumps(data, indent=1, sort_keys=True, ensure_ascii=True) + "\n"


def leak_problems(text: str) -> list[str]:
    """What the page may not hold beyond the push scan: a kit ID (ADR-016)."""
    return [f"a kit ID: {m.group(0)}" for m in roundfiles.KIT_ID.finditer(text)]


def build(root: Path, out: Path, inputs: Inputs | None = None) -> dict:
    """Write index.html and progress.json into `out`; nothing is written on an error. The
    template is the committed one, of the same commit."""
    inputs = inputs or Inputs()
    if inputs.built_at is not None:
        seconds_of(inputs.built_at)
    data = collect(root, inputs)
    built_at = inputs.built_at or data["head"]["time"]
    try:
        template = Git(root).run("show", f"{data['head']['commit']}:{TEMPLATE}").decode("ascii")
    except (ProgressError, UnicodeDecodeError) as error:
        raise ProgressError(f"{TEMPLATE} of the commit: {error}") from None
    page = render(data, built_at, template)
    text = dumps(data)
    found = leak_problems(page) + leak_problems(text)
    if found:
        raise ProgressError("the page would name what it may not: " + "; ".join(found))
    out.mkdir(parents=True, exist_ok=True)
    (out / "progress.json").write_text(text, encoding="ascii", newline="\n")
    (out / "index.html").write_text(page, encoding="ascii", newline="\n")
    return data


def main(root: Path, out: Path, rev: str = "HEAD", api: Path | None = None,
         built_at: str | None = None, say: Callable[[str], None] = print) -> int:
    try:
        data = build(root, out, Inputs(rev=rev, api=api, built_at=built_at))
    except (ProgressError, roundfiles.RoundError) as error:
        say(f"progress: {error}")
        return 1
    states = {s: sum(1 for r in data["rows"] if r["state"] == s) for s in STATES}
    say(f"progress: {len(data['rows'])} rows (" + ", ".join(
        f"{n} {s}" for s, n in states.items() if n) + f"); commit {data['head']['commit'][:12]}"
        f"; API {data['inputs']['api']['state']}; wrote {out / 'index.html'} and "
        f"{out / 'progress.json'}")
    return 0
