"""`specfirst progress --out DIR`: the progress page, built from git only (issue #48, ADR-040).

It writes `index.html` (self-contained: inline CSS, one small inline script,
nothing fetched) and `progress.json` from committed files only:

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

import yaml

from specfirst import roundfiles
from specfirst.paths import git_env

FORMAT = 1  # of progress.json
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
# script whose rule `freshness` is. A change of the script is a change of this pin and of
# `freshness` in the same commit. The gate holds the page's script to it, so a changed
# template is seen (review of site-1, pass 2, P2-1); pages.yml runs the script under node.
SCRIPT_SHA256 = "d5f329c9da5bfd6e608f266b822542e9ba94015d8329305333ac48130c5cc982"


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


def _e(value: object) -> str:
    return html.escape(str(value), quote=True)


def _score_cell(score: dict | None) -> str:
    if not score:
        return "-"
    if score.get("text") is None:
        return _e(f"round {score['round']:03d}: no score")
    text = score["text"]
    change = score.get("change")
    text += f" ({change['points']})" if change else " (first)"
    if score["split"] in ("dev", "sealed"):
        text += f", {score['split']}"
    if not score["current"]:
        text += ", older code"
    return _e(text)


def _age(seconds: int) -> str:
    hours = max(seconds, 0) // 3600
    return f"{hours} h" if hours < 48 else f"{hours // 24} d"


def _row(row: dict, built: int) -> str:
    review = row["review"]
    gap = row["train_minus_test"]
    opened = row["open"]
    open_text = f"backlog {len(opened['backlog'])}" + (
        f", issues {opened['issues']}" if opened["issues"] is not None else "")
    branches = ", ".join(
        b["name"] + (f" (PR #{b['pr']['number']} {b['pr']['state']})"
                     if b["pr"] and b["pr"]["number"] else
                     " (no pull request)" if b["pr"] else "")
        for b in row["branches"]) or "-"
    newest = row["newest_round"]
    if newest and newest["committed"]:
        age = _age(built - seconds_of(newest["committed"]))
        fresh = f"{newest['committed'][:10]} ({age} before the build)"
    else:
        fresh = "-"
    current = {None: "-", True: "yes", False: "older code"}[row["current"]]
    cells = [
        f'<th scope="row"><code>{_e(row["unit"])}</code><br><small>{_e(row["title"])}</small></th>',
        _e(row["kind"].replace("_", " ")),
        f'<span class="state">{_e(row["state"])}</span>',
        f'<code title="{_e(row["hash"])}">{_e(row["hash"][:12])}</code>' if row["hash"] else "-",
        _score_cell(row["train"]),
        _score_cell(row["test"]),
        current,
        _e(gap["points"]) if gap and gap["points"] is not None else
        ("not comparable" if gap else "-"),
        f"{review['confirmed']} of {review['of']}" if review and review["of"] else "-",
        _e(open_text),
        _e(", ".join(row["contributors"]) or "-"),
        _e(branches),
        _e(fresh),
    ]
    return "<tr>" + "".join(c if c.startswith("<th") else f"<td>{c}</td>" for c in cells) \
        + "</tr>"


COLUMNS = ("Unit", "Kind", "State", "Unit hash", "Train (change)", "Test (change)", "Current",
           "Train - test", "Confirmed", "Open", "Contributors", "Branches", "Newest round")


def _body(data: dict, built: int) -> str:
    parts = ['<div class="wide"><table>',
             "<thead><tr>" + "".join(f'<th scope="col">{c}</th>' for c in COLUMNS)
             + "</tr></thead><tbody>"]
    parts += [_row(row, built) for row in data["rows"]]
    parts.append("</tbody></table></div>")
    parts.append("<h2>What the columns say</h2><dl>")
    legend = [
        ("State", "one of: " + "; ".join(data["states"]) + ". On a track branch only: "
         "entries on an unmerged branch track/*, none on this commit. Scored on test: a test "
         "round on the current unit hash; a test round on older code counts as scored on "
         "train or dev."),
        ("Unit hash", "the hash of the unit on this commit against the default pair of the "
         "standard (specfirst unit hash, ADR-031)."),
        ("Train, Test", "the newest round on train or dev, and on test or sealed kits (the "
         "split is named when it is dev or sealed): the share of the twin's gold cells right "
         "on the line of the reader's arm R on the documents alone (input set docs), with "
         "its change in points against the round before; when a round has more than one "
         "such line, the one with the most kits. 'Older code' when the round's unit hash "
         "is not the current one; 'no score' for a round with no such line."),
        ("Train - test", "only for two rounds that the pairing rule of ADR-031 allows."),
        ("Confirmed", "of the unit's entries with a house default in the newest house "
         "version, those not marked provisional (ADR-029); '-' until a version marks them."),
        ("Open", "open records of standard/BACKLOG.yaml that name the unit or one of its "
         "entries, and open issues labelled with the unit (from the API)."),
        ("Contributors", "author names of the commits that changed the unit's files, from "
         "git log."),
        ("Branches", "unmerged branches track/* with commits that change the unit's files, "
         "with their pull request state (from the API)."),
    ]
    parts += [f"<dt>{_e(t)}</dt><dd>{_e(d)}</dd>" for t, d in legend]
    parts.append("</dl>")

    shared = data["shared"]
    parts.append("<h2>Shared components</h2><ul>")
    parts += [f"<li>{_e(n)}: <code>{_e((h or '-')[:12])}</code></li>"
              for n, h in shared.items()]
    parts.append("</ul>")
    std = data["standard"]
    parts.append("<h2>Versions of the standard</h2>")
    parts.append(f"<p>Default pair: <code>{_e(std['default']['catalog'])}</code> with "
                 f"<code>{_e(std['default']['house'])}</code>. Newest: "
                 f"<code>{_e(std['newest']['catalog'])}</code>, "
                 f"<code>{_e(std['newest']['house'])}</code>.</p><ul>")
    parts += [f"<li><code>{_e(v['label'])}</code>: {_e(v['status'])}"
              + (f", {_e(v['date'])}" if v["date"] else "") + "</li>"
              for v in std["versions"]]
    parts.append("</ul>")
    parts.append("<h2>Review backlog</h2><p>standard/BACKLOG.yaml: " + _e(", ".join(
        f"{n} {s}" for s, n in data["backlog"].items() if n) or "no records") + ".</p>")
    parts.append(f"<h2>Decision records</h2><p>{len(data['decisions'])} records in "
                 "docs/decisions/.</p><ul class=\"cols\">")
    parts += [f"<li>{_e(d['title'] or d['id'])}</li>" for d in data["decisions"]]
    parts.append("</ul>")
    parts.append("<h2>Track handovers</h2><ul>")
    parts += [f"<li>docs/state/{_e(s['file'])}: {_e(s['title'])}</li>"
              for s in data["state_files"]]
    parts.append("</ul>")
    inputs = data["inputs"]
    parts.append("<h2>How this page was built</h2><ul>")
    parts.append(f"<li>From the commit <code>{_e(data['head']['commit'])}</code> only: "
                 "committed files and git log, no run folder, no kit.</li>")
    parts.append(f"<li>{data['rounds']} round records read; each passed the content check "
                 f"<code>{_e(inputs['round_check'])}</code>.</li>")
    listed = ", ".join(f"{b['name']} {b['commit'][:7]}" + (" (merged)" if b["merged"] else "")
                       for b in inputs["branches"]) or "none"
    parts.append(f"<li>Track branches read from git: {_e(listed)}.</li>")
    parts.append("<li>Branch and pull request state: " + _e(
        "from the GitHub API, read-only" if inputs["api"]["state"] == "available"
        else "not available: " + inputs["api"]["reason"]) + ".</li>")
    parts.append("<li>The machine-readable form: <a href=\"progress.json\">progress.json"
                 "</a>.</li></ul>")
    return "\n".join(parts)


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
        "built_text": built_at.replace("T", " ").replace("Z", " UTC"),
        "built_ms": str(built * 1000),
        "stale_hours": str(data["stale_hours"]),
        "head_short": _e(head["commit"][:12]),
        "head_time": _e((head["time"] or "").replace("T", " ").replace("Z", " UTC")),
        "api_line": _e("Branch and pull request state come from the GitHub API."
                       if api["state"] == "available" else
                       "Branch and pull request state are not shown: " + api["reason"] + "."),
        "body": _body(data, built),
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
