"""The hash of a unit, so that a score names the exact unit it was made with (issue #46;
docs/decisions/ADR-031.md, decisions 1 to 4).

A unit (PLAN.md section 10) owns catalog entries with their statement and
compile templates, phrasings, reading notes and probes. Its hash is the
SHA-256 of a sorted manifest of (path, SHA-256) over what makes it up:

    its entries              standard/catalog@<n>/entries/<id>.yaml, each with the
                             reading note, the phrasings and the compile template
                             the entry names
    its declaration          `units.<unit>` of catalog.yaml (kind, title, phrase)
    its probes               the rows of probes.yaml that name one of its entries
    its house defaults       the items of the house's defaults.yaml for its entries
    its skill                every file of skills/<unit>/
    its code                 every file `units.<unit>.code` of catalog.yaml names
                             (a file or a folder; no frozen version names any)

Two shared components have a hash of their own: `core` (skills/core-reader/)
and `machine` (src/specfirst/compile/ and src/specfirst/machine/).

A part of a shared file (a row of probes.yaml, an item of defaults.yaml, a
unit's declaration) stands in the manifest as `<file>#<key>` with the
SHA-256 of its canonical JSON, so that a change of another unit's row
changes nothing here. A file is hashed with CRLF read as LF, and paths are
relative to the checkout, POSIX, sorted: the hash is the same on every
clone, whatever its line endings or the order its file system lists in.

`hashes` gives what a run record holds (record version 2: `units`, `core`,
`machine`). `pairing` says why two records do not pair for a unit, and
`currency` which hashes of a record are those of the checkout now.

    specfirst unit hash UNIT|core|machine|all [--catalog L] [--house L] [--files]
    specfirst unit current RUN...
    specfirst unit pair RUN RUN --unit UNIT
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import versions
from specfirst.compile.catalog import Catalog
from specfirst.compile.house import House
from specfirst.machine.canonical import content_hash

FORMAT = 1  # of the manifest that is hashed
CORE = "core"
MACHINE = "machine"
SHARED = {CORE: ("skills/core-reader",),
          MACHINE: ("src/specfirst/compile", "src/specfirst/machine")}
SKILLS = "skills"
# What a folder holds besides its files: the interpreter's caches.
SKIPPED_FOLDERS = ("__pycache__",)
SKIPPED_SUFFIXES = (".pyc", ".pyo")
CURRENT = "current"
NOT_CURRENT = "not current"
PAIRED = ("core", "machine")


class UnitError(ValueError):
    """A unit cannot be hashed: the catalog has none of that name, or a file it names is
    missing."""


def file_sha256(path: Path) -> str:
    """The SHA-256 of a file with every CRLF read as LF: the same for a checkout with
    either line ending."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _tree(root: Path, relative: str) -> list[tuple[str, str]]:
    """(path, SHA-256) of a file, or of every file of a folder, by path from the checkout."""
    start = root / relative
    if start.is_file():
        return [(Path(relative).as_posix(), file_sha256(start))]
    if not start.is_dir():
        raise UnitError(f"{relative}: no such file or folder in the checkout")
    found = []
    for path in start.rglob("*"):
        parts = path.relative_to(root).parts
        if (path.is_file() and path.suffix not in SKIPPED_SUFFIXES
                and not set(parts) & set(SKIPPED_FOLDERS)):
            found.append(("/".join(parts), file_sha256(path)))
    return sorted(found)


def _part(file: str, key: str, value: object) -> tuple[str, str]:
    """A part of a shared file: `<file>#<key>` with the SHA-256 of its canonical JSON."""
    return f"{file}#{key}", content_hash(value)


def _probes_of(catalog: Catalog, entry_id: str, listed: tuple[str, ...]) -> list[str]:
    """The probes of an entry: those it lists, and those whose row names it."""
    found = set(listed)
    for name, row in catalog.probes.items():
        named = [*(row.get("separates") or {}), *(row.get("varies") or {}),
                 *(row.get("stresses") or [])]
        if entry_id in named:
            found.add(name)
    return sorted(found)


def manifest(root: Path, unit: str, catalog: Catalog, house: House | None) -> list[list[str]]:
    """The manifest of a unit: every (path, SHA-256) of what makes it up, sorted by path."""
    if unit not in catalog.units:
        raise UnitError(f"{catalog.label} has no unit '{unit}' (its units: "
                        f"{', '.join(catalog.units)})")
    base = catalog.directory.relative_to(root).as_posix()
    found: dict[str, str] = {}
    declared = (catalog.raw.get("units") or {}).get(unit)
    declared = declared if isinstance(declared, dict) else {}
    found.update([_part(f"{base}/catalog.yaml", f"units.{unit}",
                        {key: value for key, value in declared.items() if key != "code"})])
    for entry in catalog.entries.values():
        if unit not in entry.units:
            continue
        found.update(_tree(root, f"{base}/entries/{entry.id}.yaml"))
        for named in (entry.reading, entry.phrasings, entry.compile):
            if named:
                found.update(_tree(root, f"{base}/{named}"))
        for probe in _probes_of(catalog, entry.id, entry.probes):
            if probe not in catalog.probes:
                raise UnitError(f"{entry.id} names the probe '{probe}', which probes.yaml of "
                                f"{catalog.label} lacks")
            found.update([_part(f"{base}/probes.yaml", probe, catalog.probes[probe])])
        if house is not None and house.defaults_file is not None:
            body = (house.defaults_file.get("defaults") or {}).get(entry.id)
            if entry.per_family and isinstance(body, dict) and "units" in body:
                body = (body.get("units") or {}).get(unit)
            found.update([_part(f"{versions.relative(house.label)}/defaults.yaml",
                                entry.id, body)])
    if (root / SKILLS / unit).is_dir():
        found.update(_tree(root, f"{SKILLS}/{unit}"))
    code = declared.get("code") or []
    if not isinstance(code, list):
        raise UnitError(f"{catalog.label}: units.{unit}.code is not a list of paths")
    for relative in code:
        found.update(_tree(root, str(relative)))
    return [[path, sha] for path, sha in sorted(found.items())]


def shared_manifest(root: Path, name: str) -> list[list[str]]:
    """The manifest of a shared component: `core` or `machine`."""
    if name not in SHARED:
        raise UnitError(f"a shared component is one of {', '.join(SHARED)}, not '{name}'")
    found: dict[str, str] = {}
    for relative in SHARED[name]:
        found.update(_tree(root, relative))
    return [[path, sha] for path, sha in sorted(found.items())]


def hash_of(listed: list[list[str]]) -> str:
    """The hash of a manifest: the SHA-256 of its canonical JSON, with the format."""
    return content_hash({"format": FORMAT, "files": listed})


def pair(root: Path, catalog_label: str | None = None,
         house_label: str | None = None) -> tuple[Catalog, House | None]:
    """The catalog and the house to hash against: by label, or the default pair. A house
    that does not fit the catalog is refused (`houses.load_pair`)."""
    try:
        return houses.load_pair(root, catalog_label, house_label)
    except (houses.HouseError, versions.VersionError, catalogs.CatalogError) as error:
        raise UnitError(str(error)) from None


def kit_pair(root: Path, kit_manifest: dict) -> tuple[Catalog, House | None]:
    """The pair a kit names in its kit.yaml; the default for what it does not name (a
    real kit names no catalog, BACKLOG i28.real-kit-pins)."""
    named = dict(versions.kit_labels(kit_manifest))
    house_label = named.get("house")
    if house_label is not None and not versions.folder(root, house_label).is_dir():
        house_label = None  # a real kit carries a house of its own, in the kit
    return pair(root, named.get("catalog"), house_label)


def unit_hash(root: Path, unit: str, catalog: Catalog | None = None,
              house: House | None = None) -> str:
    if catalog is None:
        catalog, house = pair(root)
    return hash_of(manifest(root, unit, catalog, house))


def shared_hash(root: Path, name: str) -> str:
    return hash_of(shared_manifest(root, name))


def hashes(root: Path, units: tuple[str, ...] | list[str], catalog: Catalog | None = None,
           house: House | None = None) -> dict:
    """What a run record holds (record version 2): the hash of every unit in scope, and
    of the two shared components."""
    if catalog is None:
        catalog, house = pair(root)
    return {"units": {unit: unit_hash(root, unit, catalog, house) for unit in units},
            CORE: shared_hash(root, CORE), MACHINE: shared_hash(root, MACHINE)}


# ---- the pairing rule and "current" (issue #46, items 4 and 5) -----------------------------


def _short(value: object) -> str:
    return str(value)[:12] if isinstance(value, str) and value else "none"


def selection_of(record: dict) -> object:
    return (record.get("inputs") or {}).get("selection")


def model_of(record: dict) -> object:
    return (record.get("reader") or {}).get("model")


def pairing(first: dict, second: dict, unit: str) -> list[str]:
    """Why two run records do not pair for a unit (a train score with a test score, say):
    they pair only when the unit hash, the core and machine hashes, the input selection
    and the model are equal. An empty list: comparable."""
    found = []
    for name, record in (("first", first), ("second", second)):
        if not isinstance(record.get("units"), dict) or unit not in record["units"]:
            found.append(f"the {name} record holds no hash of the unit {unit} (record "
                         f"version {record.get('record')})")
    if found:
        return found
    if first["units"][unit] != second["units"][unit]:
        found.append(f"unit {unit}: {_short(first['units'][unit])} against "
                     f"{_short(second['units'][unit])}")
    for name in PAIRED:
        if first.get(name) != second.get(name) or not first.get(name):
            found.append(f"{name}: {_short(first.get(name))} against {_short(second.get(name))}")
    if selection_of(first) != selection_of(second) or not selection_of(first):
        found.append(f"input selection: {selection_of(first)} against {selection_of(second)}")
    if model_of(first) != model_of(second):
        found.append(f"model: {model_of(first)} against {model_of(second)}")
    return found


def pairing_line(first: dict, second: dict, unit: str) -> str:
    found = pairing(first, second, unit)
    return (f"unit {unit}: comparable" if not found
            else f"unit {unit}: not comparable: " + "; ".join(found))


def currency(root: Path, record: dict, catalog: Catalog | None = None,
             house: House | None = None) -> dict[str, str]:
    """Which hashes of a run record are those of the checkout now, by name: every unit of
    the record, `core` and `machine`. A score is current when its unit hash equals the
    hash of that unit in the checkout (on `main`: of a checkout of `main`); a record of
    version 1 holds no hash and is not current. The pair is the default one unless
    given: a unit of an older catalog version is an older unit."""
    if catalog is None:
        catalog, house = pair(root)
    found = {}
    held = record.get("units") if isinstance(record.get("units"), dict) else {}
    for unit, value in sorted(held.items()):
        try:
            now = unit_hash(root, unit, catalog, house)
        except UnitError:
            now = None
        found[unit] = CURRENT if value and value == now else NOT_CURRENT
    for name in SHARED:
        found[name] = (CURRENT if record.get(name) and record.get(name) == shared_hash(
            root, name) else NOT_CURRENT)
    return found


def currency_lines(root: Path, record: dict) -> list[str]:
    """What `specfirst unit current` prints for a record."""
    found = currency(root, record)
    if not isinstance(record.get("units"), dict):
        return [f"run {record.get('run')}: record version {record.get('record')} holds no "
                f"unit hash: {NOT_CURRENT}"]
    return [f"run {record.get('run')}: {name}: "
            + (CURRENT if state == CURRENT else f"{NOT_CURRENT} (older code)")
            for name, state in found.items()]


# ---- the command line -----------------------------------------------------------------------


def _record(path: Path) -> dict:
    path = path / "run.json" if path.is_dir() else path
    return json.loads(path.read_text(encoding="utf-8"))


def main(root: Path, argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="specfirst unit", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="what", required=True)
    p_hash = commands.add_parser("hash", help="the hash of a unit, of core, of machine, or all")
    p_hash.add_argument("unit", help="a unit of the catalog, `core`, `machine` or `all`")
    p_hash.add_argument("--catalog", metavar="LABEL")
    p_hash.add_argument("--house", metavar="LABEL")
    p_hash.add_argument("--files", action="store_true", help="print the manifest too")
    p_current = commands.add_parser("current", help="which hashes of a run record are those "
                                    "of this checkout")
    p_current.add_argument("runs", nargs="+", help="a run folder or its run.json")
    p_pair = commands.add_parser("pair", help="whether two run records pair for a unit")
    p_pair.add_argument("runs", nargs=2, help="a run folder or its run.json")
    p_pair.add_argument("--unit", required=True)
    args = parser.parse_args(argv)
    try:
        if args.what == "hash":
            catalog, house = pair(root, args.catalog, args.house)
            names = ([*catalog.units, *SHARED] if args.unit == "all" else [args.unit])
            for name in names:
                listed = (shared_manifest(root, name) if name in SHARED
                          else manifest(root, name, catalog, house))
                print(f"{hash_of(listed)}  {name}")
                if args.files:
                    for path, sha in listed:
                        print(f"  {sha}  {path}")
            return 0
        if args.what == "current":
            stale = False
            for given in args.runs:
                lines = currency_lines(root, _record(Path(given)))
                stale = stale or any(NOT_CURRENT in line for line in lines)
                print("\n".join(lines))
            return 1 if stale else 0
        first, second = (_record(Path(given)) for given in args.runs)
        print(pairing_line(first, second, args.unit))
        return 1 if pairing(first, second, args.unit) else 0
    except UnitError as error:
        print(f"specfirst unit: {error}")
        return 2
