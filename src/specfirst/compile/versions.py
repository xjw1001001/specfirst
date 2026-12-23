"""The versions of the standard: one folder each, frozen by its tree (ADR-020).

`standard/versions.yaml` lists every version of the catalog and of each
house standard with its status (`draft` or `frozen`), the date and the
answer that froze it, and, when frozen, the git tree hash of its folder:

    standard/catalog@<n>/                  a catalog version
    standard/houses/<house>@<n>/           a house version
    standard/accepted@<n>/                 a version of the catalogue of accepted
                                           text differences (ADR-032, decision 1)

A catalog version names the schema of its decision records (`record`,
ADR-024, decision 1): `decision-record` (version 0) for `catalog@1` and
`catalog@2`, `decision-record.v1` for `catalog@3`, `decision-record.v2` from
`catalog@4` (ADR-029); a house takes its catalog's (`record_schema`).

A label names a version: `catalog@2`, `open-default@2`. Every loader takes a
label; without one it takes the default pair below, the pair the slice of
ADR-005 is built on. A frozen folder never changes: a change is a new
version (ADR-020, decision 4), and `frozen_problems` computes each frozen
tree again and compares. A draft version may change, and no kit, task, run
or score may name it (`require_usable`).

The tree hash is git's own (`git rev-parse <commit>:<folder>`), computed
here from the files on disk without calling git, so it holds in any clone,
under Windows and under WSL. Every file counts as a regular file (mode
100644): a frozen folder of the standard holds no script and no link.
"""

from __future__ import annotations

import hashlib
import os
import re
from collections.abc import Iterable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from specfirst import repoyaml
from specfirst.paths import repo_root

VERSIONS = "standard/versions.yaml"
# The pair every loader takes when it is given no label (ADR-020, decision 3): version 4
# from catalog-4d (ADR-029 and ADR-030: the slice moves to version 4, part 4d2), version 3
# from std-2c2 (ADR-024), version 2 from catalog-2c (decision 8 as amended); versions 1 to
# 3 stay loadable by label.
DEFAULT_CATALOG = "catalog@4"
DEFAULT_HOUSE = "open-default@4"
STATUSES = ("draft", "frozen")
# The schemas of a decision record a catalog version may name (ADR-024, decision 1;
# ADR-029, decision 2: version 2 from `catalog@4`).
RECORD_SCHEMAS = ("decision-record", "decision-record.v1", "decision-record.v2")
# The tree of every frozen version, pinned here as well as in versions.yaml, so that
# a frozen folder changed together with its line of versions.yaml still fails (review
# of catalog-2a, F1). A freeze adds its line; nothing else changes one.
PINNED = {
    "catalog@1": "a25d42c08d37352131b9320a62c7fa2ce266cb9b",
    "open-default@1": "7ac0f4fc4d76333817b6e3edf21e156afec38ef4",
    "catalog@2": "1a3dcc6575849a57f47257b8daaf5eb30d995be9",
    "open-default@2": "550cb664b4d64a304f9d14bbd995379d16602601",
    "catalog@3": "4e3a7bd1e61b2d0646d93b49d08093b985891832",
    "open-default@3": "c2f4f54558cf046792a3297e5f281f36360153bf",
    "catalog@4": "9cd2f65796657b5cb0be438b3494faf0002aaae2",
    "open-default@4": "3391e89a46dc9e0c3174c4784a57de520e730f7b",
    "catalog@5": "7e972e8aa1d2cfea7fe834d25006084d126fd873",
    "open-default@5": "e3998353f89d80aecf5c28f5550bb126e568318a",
    "accepted@1": "fc348fae4a18f16cc3e683d103235fe13dd532cd",
}
_CATALOG = re.compile(r"^catalog@([1-9][0-9]*)$")
_ACCEPTED = re.compile(r"^accepted@([1-9][0-9]*)$")
_HOUSE = re.compile(r"^([a-z][a-z0-9-]*)@([1-9][0-9]*)$")


class VersionError(ValueError):
    """A label that names no version, or a version that may not be used here."""


@dataclass(frozen=True)
class Version:
    label: str
    kind: str  # catalog | house | accepted
    status: str  # draft | frozen
    date: str
    by: str
    tree: str
    catalog: str  # a house: the catalog version it needs
    record: str = ""  # a catalog: the schema of its decision records

    @property
    def number(self) -> int:
        return int(self.label.rsplit("@", 1)[1])


def catalog_number(label: str) -> int:
    match = _CATALOG.match(label)
    if not match:
        raise VersionError(f"'{label}' is not a catalog label (catalog@<n>)")
    return int(match.group(1))


def folder(root: Path | None, label: str) -> Path:
    """The folder of a version, from its label alone."""
    base = (root or repo_root()) / "standard"
    if _CATALOG.match(label) or _ACCEPTED.match(label):
        return base / label
    if _HOUSE.match(label):
        return base / "houses" / label
    raise VersionError(f"'{label}' is not a label (catalog@<n>, accepted@<n> or <house>@<n>)")


def relative(label: str) -> str:
    return folder(Path("."), label).as_posix()


def load(root: Path | None = None) -> dict[str, Version]:
    """Every version of `standard/versions.yaml`, by label. The file is read on every call and
    parsed once for the bytes it holds (BACKLOG i54.versions-read-once): a file changed in the
    same second, or another root's, is never taken for it. The dict is the caller's own."""
    return dict(_listed(((root or repo_root()) / VERSIONS).read_bytes()))


@lru_cache(maxsize=16)
def _listed(body: bytes) -> dict[str, Version]:
    """The versions the bytes of a versions.yaml list. Kept by those bytes alone; `load`
    hands out a copy, and a `Version` cannot be changed."""
    raw = repoyaml.load(body.decode("ascii")) or {}
    found: dict[str, Version] = {}
    for kind, key in (("catalog", "catalogs"), ("house", "houses"), ("accepted", "accepted")):
        for label, body in (raw.get(key) or {}).items():
            body = body if isinstance(body, dict) else {}
            found[str(label)] = Version(
                label=str(label), kind=kind, status=str(body.get("status", "")),
                date=str(body.get("date") or ""), by=str(body.get("by") or ""),
                tree=str(body.get("tree") or ""), catalog=str(body.get("catalog") or ""),
                record=str(body.get("record") or ""))
    return found


# -- git's tree hash ----------------------------------------------------------


def _object(kind: bytes, body: bytes) -> bytes:
    return hashlib.sha1(kind + b" " + str(len(body)).encode() + b"\0" + body).digest()


def _tree(path: str) -> bytes | None:
    """The tree object ID of a folder, or None for a folder without files (git keeps none)."""
    items = []
    with os.scandir(path) as listing:
        for item in listing:
            name = item.name.encode("utf-8")
            if item.is_dir(follow_symlinks=False):
                digest = _tree(item.path)
                if digest is not None:
                    items.append((name + b"/", b"40000 " + name + b"\0" + digest))
            else:
                with open(item.path, "rb") as handle:
                    digest = _object(b"blob", handle.read())
                items.append((name, b"100644 " + name + b"\0" + digest))
    if not items:
        return None
    return _object(b"tree", b"".join(entry for _, entry in sorted(items)))


def tree_hash(path: Path) -> str:
    """git's tree hash of a folder as it is on disk (every file a regular file)."""
    digest = _tree(str(path))
    return digest.hex() if digest is not None else ""


# -- checks -------------------------------------------------------------------


def frozen_problems(root: Path) -> list[str]:
    """Every frozen folder has the tree it was frozen with; every folder is listed."""
    problems = []
    try:
        versions = load(root)
    except (OSError, yaml.YAMLError) as error:
        return [f"{VERSIONS}: {error}"]
    for label, version in versions.items():
        try:
            path = folder(root, label)
        except VersionError as error:
            problems.append(f"{VERSIONS}: {error}")
            continue
        if version.kind == "catalog" and not _CATALOG.match(label):
            problems.append(f"{VERSIONS}: '{label}' is listed as a catalog")
        if (version.kind == "accepted") != bool(_ACCEPTED.match(label)):
            problems.append(f"{VERSIONS}: '{label}' is listed under "
                            f"{'accepted' if version.kind == 'accepted' else 'another key'}; "
                            "accepted@<n> names a catalogue of accepted differences")
        if version.status not in STATUSES:
            problems.append(f"{label}: the status '{version.status}' is not one of "
                            f"{', '.join(STATUSES)}")
        if version.kind == "catalog" and version.record not in RECORD_SCHEMAS:
            problems.append(f"{label}: names the record schema '{version.record or 'none'}', "
                            f"not one of {', '.join(RECORD_SCHEMAS)} (ADR-024, decision 1)")
        if version.kind == "house" and version.record:
            problems.append(f"{label}: a house takes the record schema of its catalog")
        if version.kind == "house" and version.catalog not in versions:
            problems.append(f"{label}: needs the catalog '{version.catalog}', which "
                            f"{VERSIONS} does not list")
        if not path.is_dir():
            problems.append(f"{label}: no folder {relative(label)}")
            continue
        problems += _label_problems(label, version, path)
        if label in PINNED and version.tree != PINNED[label]:
            problems.append(f"{label}: {VERSIONS} records the tree {version.tree or 'none'}, "
                            f"the code pins {PINNED[label]}: a frozen version does not change")
        if version.status == "frozen":
            if not (version.date and version.by and version.tree):
                problems.append(f"{label}: a frozen version names its date, what froze it "
                                "and its tree")
            found = tree_hash(path)
            if found != version.tree:
                problems.append(
                    f"{label}: the folder {relative(label)} has the tree {found}, frozen as "
                    f"{version.tree}: a frozen version does not change; a change is a new "
                    "version (ADR-020, decision 4)")
    for label, pinned in PINNED.items():  # whatever the default pair (review, pass 2, G1)
        version = versions.get(label)
        if version is None or version.status != "frozen":
            said = "does not list it" if version is None else f"calls it {version.status}"
            problems.append(f"{label}: pinned as frozen, and {VERSIONS} {said}")
        path = folder(root, label)
        found = tree_hash(path) if path.is_dir() else "none"
        if found != pinned:
            problems.append(f"{label}: the folder {relative(label)} has the tree {found}, "
                            f"pinned as {pinned}: a frozen version does not change")
    base = root / "standard"
    on_disk = sorted(p.name for p in base.glob("catalog@*") if p.is_dir())
    on_disk += sorted(p.name for p in (base / "houses").glob("*@*") if p.is_dir())
    on_disk += sorted(p.name for p in base.glob("accepted@*") if p.is_dir())
    for label in on_disk:
        if label not in versions:
            problems.append(f"{label}: a folder that {VERSIONS} does not list")
    if (base / "catalog").exists():
        problems.append("standard/catalog: a catalog lives in standard/catalog@<n>/")
    for label in (DEFAULT_CATALOG, DEFAULT_HOUSE):
        problems += named_problems(versions, [("the default pair", label)])
    return problems + named_problems(versions, kits_named(root))


def record_schema(root: Path | None, label: str) -> str:
    """The schema of the decision records of a catalog version, or of a house's catalog."""
    known = load(root)
    version = known.get(label)
    if version is None:
        raise VersionError(f"'{label}' names no version of {VERSIONS}")
    if version.kind == "house":
        return record_schema(root, version.catalog)
    if version.record not in RECORD_SCHEMAS:
        raise VersionError(f"{label}: {VERSIONS} names no record schema for it")
    return version.record


def _read(path: Path) -> dict:
    try:
        with open(path, encoding="ascii") as handle:
            raw = repoyaml.load(handle)
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}
    return raw if isinstance(raw, dict) else {}


def _label_problems(label: str, version: Version, path: Path) -> list[str]:
    """A folder holds the version its name says, and a house the catalog versions.yaml names.

    The label of a loaded catalog or house comes from its files (catalog.yaml,
    house.yaml); a folder copied under another name would load as the version it
    was copied from (review of catalog-2a, F2).
    """
    if version.kind == "catalog":
        index = _read(path / "catalog.yaml")
        found = f"catalog@{index.get('version')}"
        return [] if found == label else [
            f"{label}: its catalog.yaml says version {index.get('version')}, not {label}"]
    if version.kind == "accepted":
        index = _read(path / "accepted.yaml")
        found = f"accepted@{index.get('accepted')}"
        return [] if found == label else [
            f"{label}: its accepted.yaml says version {index.get('accepted')}, not {label}"]
    manifest = _read(path / "house.yaml")
    problems = []
    found = f"{manifest.get('house')}@{manifest.get('version')}"
    if found != label:
        problems.append(f"{label}: its house.yaml says {found}, not {label}")
    needs = f"catalog@{manifest.get('catalog_version', 1)}"
    if needs != version.catalog:
        problems.append(f"{label}: its house.yaml needs {needs}, {VERSIONS} says "
                        f"{version.catalog}")
    return problems


def kits_named(root: Path) -> list[tuple[str, str]]:
    """(where, label) for every label the kits of the repository name (kits/*/kit.yaml)."""
    named = []
    for path in sorted((root / "kits").glob("*/kit.yaml")):
        with open(path, encoding="ascii") as handle:
            manifest = yaml.safe_load(handle)
        if isinstance(manifest, dict):
            named += [(f"{path.relative_to(root).as_posix()} ({kind})", label)
                      for kind, label in kit_labels(manifest)]
    return named


def named_problems(versions: dict[str, Version],
                   named: Iterable[tuple[str, str]]) -> list[str]:
    """Why a kit, task, run or score may not name these labels (where, label)."""
    problems = []
    for where, label in named:
        version = versions.get(label)
        if version is None:
            problems.append(f"{where}: names '{label}', which {VERSIONS} does not list")
        elif version.status != "frozen":
            problems.append(f"{where}: names '{label}', a {version.status} version; only a "
                            "frozen version may be named by a kit, a task, a run or a score "
                            "(ADR-020, decision 1)")
    return problems


def kit_labels(manifest: dict) -> list[tuple[str, str]]:
    """The labels a kit's kit.yaml names: the catalog (name and version) and the house of a
    generated kit; the catalog, the house and the catalogue of accepted differences that a
    kit of real data names under `standard` (ADR-022, ADR-032)."""
    found = []
    standard = manifest.get("standard")
    if isinstance(standard, dict):
        found += [(kind, str(standard[kind])) for kind in ("catalog", "house", "accepted")
                  if standard.get(kind)]
    catalog = manifest.get("catalog")
    if isinstance(catalog, dict) and catalog.get("version") not in (None, ""):
        found.append(("catalog", f"catalog@{catalog['version']}"))
    if manifest.get("house"):
        found.append(("house", str(manifest["house"])))
    return found


def require_usable(root: Path, labels: Iterable[str], where: str) -> None:
    """Raise unless every label names a frozen version."""
    problems = named_problems(load(root), [(where, label) for label in labels])
    if problems:
        raise VersionError("; ".join(problems))
