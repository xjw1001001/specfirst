"""The content check of a round record, and the check that no committed one ever changed
(issue #47, items 1 and 9; docs/decisions/ADR-039.md).

A round record holds only integers, shares in whole percent, dollars, booleans, hashes
of the checkout and labels from closed lists (ADR-016, decision 4). Before a record is
written, every string in it, key or value, must be one of:

    a key of the schema (standard/schemas/round.schema.json)
    a label of its closed list: a unit of a catalog version, a selection of the input
        sets (specfirst.harness.task), a model with a price (specfirst.harness.record),
        a split, an archetype, a failure kind, a catalog or house label of
        standard/versions.yaml, a class, an arm, a stage, a condition, an adapter
    the hash of the unit, `core` and `machine` in the checkout, its commit, the version
        of specfirst

Anything else is refused, and the reason names what it is when it is one of the things
that must never be committed: a kit ID, the SHA-256 of a kit.yaml, a seed (a string whose
SHA-256, as it is or as the seed of a kit of its set, `<seed>/kit-<n>`, is a kit's
`seed_sha256`), a decision ID of a catalog, a string of a gold decision value of a kit,
and a string of a run's canary list (specfirst.harness.runs.kit_canaries, drawn without
the task's texts: more canaries than a run has, never fewer). A decision ID is refused
anywhere, so never beside a class or a status. Numbers are integers but `usd` and
`usd_recorded`. A round holds the kits of one split; in a round of dev, test or sealed
kits, a line or a ceiling scores none or at least five kits (`few_kits`): never the counts
of one dev kit. A line's `seen` counts no more kits than its `of`, nor `of` more than the
line's `kits` (`seen_problems`; ADR-041, the amendment of 2026-12-12). The freeze tag of a
sealed round is a label of the form of a git tag that is none of the kinds above and holds
nothing of the form of a kit ID (`roundfiles.KIT_ID`): a committed record is checked with
no kit given (lesson 117).

`committed_problems` holds every round file of the checkout to its name and its schema,
and the history of git to this: no round file was ever changed, deleted or renamed in a
commit HEAD reaches (merges with each of their parents).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path

from specfirst import schemas
from specfirst.compile import versions
from specfirst.harness import canary
from specfirst.harness import record as runrecord
from specfirst.harness import task as tasks
from specfirst.harness import units as unit_hashes
from specfirst.paths import git_env
from specfirst.roundfiles import KIT_ID  # sf and six letters of the generator's alphabet
from specfirst.score import rounds

SCHEMA = "round"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
FILE = re.compile(r"^round-([0-9]{3})\.json$")
SEED_KITS = 200  # kits of a set tried for a seed: `<seed>/kit-<n>`, n from 1
DOLLARS = ("usd", "usd_recorded")
# The freeze tag of a sealed round: a label of the form of a git tag, held besides to every
# kind never committed (`why`).
FREEZE = re.compile(r"^[a-z][a-z0-9._-]{0,63}$")
FREEZE_PATH = ("conditions", "freeze")
OUTSIDE = "a string outside the closed lists"
TRAIN = "train"  # the one split whose kits a round may score one by one


# ---- the closed lists ----------------------------------------------------------------------


@dataclass(frozen=True)
class Labels:
    units: frozenset[str]
    selections: frozenset[str]
    models: frozenset[str]
    archetypes: frozenset[str]
    failures: frozenset[str]
    catalogs: frozenset[str]
    houses: frozenset[str]
    keys: frozenset[str]  # property names of the schema
    static: frozenset[str]  # the enums of the schema

    def all(self) -> frozenset[str]:
        return (self.units | self.selections | self.models | self.archetypes | self.failures
                | self.catalogs | self.houses | self.keys | self.static)


def selections() -> frozenset[str]:
    """Every selection the input sets can give (specfirst.harness.task.Inputs)."""
    found = {tasks.DOCS.selection, tasks.Inputs("person").selection}
    names = sorted(tasks.EXTRAS)
    for size in range(1, len(names) + 1):
        for chosen in combinations(names, size):
            found.add(tasks.Inputs("extra", tuple(chosen)).selection)
    return frozenset(found)


def _schema_words(node: object, keys: set[str], enums: set[str]) -> None:
    if isinstance(node, dict):
        for name, value in node.items():
            if name == "properties" and isinstance(value, dict):
                keys.update(value)
            if name in ("enum",) and isinstance(value, list):
                enums.update(item for item in value if isinstance(item, str))
            if name == "const" and isinstance(value, str):
                enums.add(value)
            if name == "required" and isinstance(value, list):
                keys.update(item for item in value if isinstance(item, str))
            _schema_words(value, keys, enums)
    elif isinstance(node, list):
        for item in node:
            _schema_words(item, keys, enums)


def labels(root: Path) -> Labels:
    from specfirst.compile import catalog as catalogs
    from specfirst.gen import pgfix

    listed = versions.load(root)
    units: set[str] = set()
    for label, version in listed.items():
        if version.kind == "catalog":
            units |= set(catalogs.load(versions.folder(root, label)).units)
    keys: set[str] = set()
    enums: set[str] = set()
    _schema_words(schemas.load(SCHEMA, root), keys, enums)
    return Labels(
        units=frozenset(units), selections=selections(),
        models=frozenset(runrecord.PRICES), archetypes=frozenset({pgfix.ARCHETYPE}),
        failures=frozenset(rounds.FAILURES),
        catalogs=frozenset(label for label, v in listed.items() if v.kind == "catalog"),
        houses=frozenset(label for label, v in listed.items() if v.kind == "house"),
        keys=frozenset(keys), static=frozenset(enums))


# ---- what must never be committed ----------------------------------------------------------


class CanaryList:
    """The canaries of the runs of a round, each as it stands without the blanks at its
    edges: a piece of a long line (specfirst.harness.canary.pieces) may begin or end with
    a blank, and a record string that is the piece alone has none."""

    def __init__(self, items: dict[str, str] | None = None):
        self.items = dict(items or {})  # text -> the label of its source
        self.finder = canary.Finder(sorted(t for t in self.items if len(t) >= canary.MIN))
        self.short = sorted(t for t in self.items if len(t) < canary.MIN)

    @classmethod
    def of(cls, lists: list) -> CanaryList:
        items: dict[str, str] = {}
        for listed in lists:
            for item in listed.items.values():
                text = canary.squeeze(item.text)
                if text:
                    items.setdefault(text, item.source.rsplit(":", 1)[0])
        return cls(items)

    def find(self, text: str) -> list[str]:
        """The canaries that stand in a text, sorted."""
        text = canary.squeeze(text)
        return sorted(self.finder.found(text) | {t for t in self.short if t in text})


@dataclass
class Secrets:
    """What the kits of a round hold that a record must not."""

    kit_ids: set[str] = field(default_factory=set)
    kit_shas: set[str] = field(default_factory=set)
    seed_shas: set[str] = field(default_factory=set)
    decision_ids: set[str] = field(default_factory=set)
    values: set[str] = field(default_factory=set)
    canaries: CanaryList = field(default_factory=CanaryList)


def _texts(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield str(key)
            yield from _texts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _texts(item)


def decision_ids(root: Path) -> set[str]:
    """The entry IDs of every catalog version."""
    found: set[str] = set()
    for label, version in versions.load(root).items():
        if version.kind == "catalog":
            found |= {path.stem for path in (versions.folder(root, label) / "entries").glob(
                "*.yaml")}
    return found


def secrets_of(root: Path, kit_folders: list[Path]) -> Secrets:
    from specfirst.gen import kits as genkits
    from specfirst.harness import runs
    from specfirst.machine.canonical import sha256_file

    found = Secrets(decision_ids=decision_ids(root))
    drawn = []
    for folder in kit_folders:
        manifest = genkits.read_manifest(folder)
        kit_sha = sha256_file(folder / genkits.MANIFEST)
        found.kit_ids.add(str(manifest.get("id")))
        found.kit_shas.add(kit_sha)
        if manifest.get("seed_sha256"):
            found.seed_shas.add(str(manifest["seed_sha256"]))
        for record in genkits.read_decisions(folder):
            found.values.update(text for text in _texts(record.get("value")) if text)
            found.decision_ids.add(str(record.get("id")))
        drawn.append(runs.kit_canaries(root, folder, [], "R", kit_sha, None))
    found.canaries = CanaryList.of(drawn)
    return found


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def why(text: str, secrets: Secrets) -> str:
    """What a string outside the closed lists is, when it is something never committed."""
    from specfirst.gen import kits as genkits

    if text in secrets.kit_ids:
        return "a kit ID"
    if text in secrets.kit_shas:
        return "the SHA-256 of a kit.yaml"
    if secrets.seed_shas and (_sha(text) in secrets.seed_shas or any(
            _sha(genkits.kit_seed(text, number)) in secrets.seed_shas
            for number in range(1, SEED_KITS + 1))):
        return "a seed"
    if text in secrets.decision_ids:
        return "a decision ID"
    if text in secrets.values:
        return "a string of a gold decision value"
    hits = secrets.canaries.find(text)
    if hits:
        return f"a string of a run's canary list (from {secrets.canaries.items[hits[0]]})"
    if KIT_ID.search(text):  # a committed record is checked with no kit given
        return "a string of the form of a kit ID"
    if HEX64.match(text):
        return "a SHA-256 that is no hash of this checkout"
    return OUTSIDE


# ---- the check -----------------------------------------------------------------------------


def walk(value: object, path: tuple = ()) -> Iterator[tuple[tuple, str, object]]:
    """Every key and value of a record: (path, 'key' or 'value', the item)."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield (path, "key", key)
            yield from walk(item, (*path, key))
    elif isinstance(value, list):
        for number, item in enumerate(value):
            yield from walk(item, (*path, number))
    else:
        yield (path, "value", value)


def expected(root: Path, unit: str) -> dict:
    """What the conditions of a record written now must be."""
    return rounds.conditions(root, unit)


def _place_problems(record: dict, names: Labels, catalog_kinds: dict[str, str]) -> list[str]:
    found = []
    unit = record.get("unit")
    if unit not in names.units:
        found.append("unit: no unit of a catalog")
    elif catalog_kinds.get(str(unit)) not in (None, record.get("kind")):
        found.append("kind: not the kind of its unit in the catalog")
    held = record.get("conditions") or {}
    if held.get("catalog") not in names.catalogs:
        found.append("conditions/catalog: not a catalog label of standard/versions.yaml")
    if held.get("house") is not None and held.get("house") not in names.houses:
        found.append("conditions/house: not a house label of standard/versions.yaml")
    if any(name not in names.units for name in (held.get("path") or {})):
        found.append("conditions/path: a key is no unit of a catalog")
    for number, line in enumerate(record.get("lines") or []):
        if line.get("selection") not in names.selections:
            found.append(f"lines/{number}/selection: not a selection of the input sets")
        if line.get("model") is not None and line.get("model") not in names.models:
            found.append(f"lines/{number}/model: not a model of the price list")
        for kind in (line.get("failed") or {}):
            if kind not in names.failures:
                found.append(f"lines/{number}/failed: a key is no failure kind")
    for kind in ((record.get("left_out") or {}).get("failed") or {}):
        if kind not in names.failures:
            found.append("left_out/failed: a key is no failure kind")
    for archetype in ((record.get("kits") or {}).get("by_archetype") or {}):
        if archetype not in names.archetypes:
            found.append("kits/by_archetype: a key is no archetype")
    return found + split_problems(record) + few_kits(record, names.all()) + seen_problems(
        record)


def few_kits(record: dict, known: frozenset[str] = frozenset()) -> list[str]:
    """ADR-016, decision 4: the scores of kits outside train are given summed over the
    kits; the cell counts of one kit can narrow its table decisions. In a round of dev,
    test or sealed kits, a line or a ceiling scores none or at least MIN_SPREAD kits. A
    ceiling key outside the closed lists (`known`) is shown as `?`."""
    split = (record.get("conditions") or {}).get("split")
    if split == TRAIN:
        return []
    found = []
    places = [(f"lines/{number}", line) for number, line in
              enumerate(record.get("lines") or []) if isinstance(line, dict)]
    places += [(f"ceiling/{stage if stage in known else '?'}", item) for stage, item in
               sorted((record.get("ceiling") or {}).items()) if isinstance(item, dict)]
    for where, item in places:
        kits = item.get("kits")
        if isinstance(kits, int) and 0 < kits < rounds.MIN_SPREAD:
            found.append(f"{where}/kits: {kits}, in a round of kits outside {TRAIN}: the "
                         f"counts of fewer than {rounds.MIN_SPREAD} kits (ADR-016, "
                         "decision 4)")
    return found


def seen_problems(record: dict) -> list[str]:
    """Issue #37 (ADR-041, the amendment of 2026-12-12; read-1e's review, P3-N2): a line's
    `seen` counts kits of the line, `seen` at most `of` and `of` at most the line's
    `kits`. JSON Schema cannot compare two fields, so the check holds the bound; a value
    of another type is the schema's to refuse."""
    found = []
    for number, line in enumerate(record.get("lines") or []):
        held = line.get("seen") if isinstance(line, dict) else None
        if not isinstance(held, dict):
            continue
        seen, of, kits = held.get("seen"), held.get("of"), line.get("kits")
        if type(seen) is int and type(of) is int and seen > of:
            found.append(f"lines/{number}/seen: {seen} seen of {of}: `seen` is at most `of` "
                         "(ADR-041, the amendment of 2026-12-12)")
        if type(of) is int and type(kits) is int and of > kits:
            found.append(f"lines/{number}/seen: of {of}, above the line's {kits} kits: `of` "
                         "is at most `kits` (ADR-041, the amendment of 2026-12-12)")
    return found


def split_problems(record: dict) -> list[str]:
    """One split per round; a sealed round, and only a sealed round, names its freeze; the
    kit sets of a round are held as its split asks (ADR-046, decision 8)."""
    held = record.get("conditions") if isinstance(record.get("conditions"), dict) else {}
    split, freeze, kit_sets = held.get("split"), held.get("freeze"), held.get("kit_sets")
    found = []
    if (split == rounds.SEALED) != isinstance(freeze, str):
        found.append("conditions/freeze: a sealed round names its freeze tag, and only a "
                     "sealed round does")
    if split == TRAIN and kit_sets is not None:
        found.append("conditions/kit_sets: a train round holds no kit sets (null; ADR-046, "
                     "decision 8)")
    elif split == rounds.SEALED and kit_sets != "seeds":
        found.append("conditions/kit_sets: a sealed round is written by the exam job, its "
                     "kit sets held by its seeds (ADR-046, decision 8)")
    elif split in rounds.SPLITS and split not in (TRAIN, rounds.SEALED) and \
            kit_sets not in rounds.KIT_SETS:
        found.append("conditions/kit_sets: a dev or test round names how its kit sets are "
                     "held, by the ledger or by its seeds (ADR-046, decision 8)")
    by_split = (record.get("kits") or {}).get("by_split")
    if isinstance(by_split, dict) and set(by_split) - {split}:
        found.append("kits/by_split: a kit of another split than conditions/split")
    return found


def problems(root: Path, record: dict, secrets: Secrets | None = None,
             strict: bool = True) -> list[str]:
    """Why a round record may not be committed. `strict` (a record written now): its
    hashes and commit are those of the checkout. Without it (a committed record): they
    are a SHA-256 and a commit's 40 hex. No problem repeats a string it refuses: a
    refused key in a path is shown as `?`."""
    from specfirst import __version__

    if not isinstance(record, dict):
        return ["the record is not a JSON object"]
    secrets = secrets or Secrets(decision_ids=decision_ids(root))
    found: list[str] = []
    names = labels(root)
    allowed = names.all()
    held = record.get("conditions") if isinstance(record.get("conditions"), dict) else {}
    hashes: set[str] = set()
    if strict:
        now = expected(root, str(record.get("unit")))
        for name in ("unit", "core", "machine", "commit", "specfirst"):
            if held.get(name) != now[name]:
                found.append(f"conditions/{name}: not that of the checkout now")
        hashes = {str(now[name]) for name in ("unit", "core", "machine", "commit")}
        allowed = allowed | {__version__}
    else:
        hashes = {str(held.get(name)) for name in ("unit", "core", "machine")
                  if HEX64.match(str(held.get(name) or ""))}
        if HEX40.match(str(held.get("commit") or "")):
            hashes.add(str(held["commit"]))
        if isinstance(held.get("specfirst"), str) and re.match(
                r"^[0-9]+\.[0-9]+\.[0-9]+$", held["specfirst"]):
            allowed = allowed | {held["specfirst"]}
    catalog, house = unit_hashes.pair(root)
    on_path = held.get("path") if isinstance(held.get("path"), dict) else {}
    if strict:  # the units on the path with their hashes now (ADR-046, decision 5)
        for name in sorted(set(on_path) & set(catalog.units)):
            now_hash = unit_hashes.unit_hash(root, name, catalog, house)
            hashes.add(now_hash)
            if on_path[name] != now_hash:
                found.append(f"conditions/path/{name}: not that of the checkout now")
    else:
        hashes |= {value for value in on_path.values()
                   if isinstance(value, str) and HEX64.match(value)}
    kinds = {name: str(unit.kind) for name, unit in catalog.units.items()}
    try:
        found += _place_problems(record, names, kinds)
    except (AttributeError, KeyError, TypeError, ValueError):  # one plain line, no raise
        found.append("the record is not of the shape of round@0 (its schema problems say "
                     "where)")
    known = allowed | hashes

    def shown_of(path: Iterable) -> str:
        # A problem never repeats what it refuses: a key outside the lists is shown as `?`.
        return "/".join(str(part) if isinstance(part, int) or part in known else "?"
                        for part in path) or "<root>"

    # The schema by the place and the rule broken; its own messages quote the instance.
    errors = schemas.validator(SCHEMA, None, root).iter_errors(record)
    found[:0] = sorted({f"schema: {shown_of(error.path)}: breaks `{error.validator}`"
                        for error in errors})
    for path, where, item in walk(record):
        shown = shown_of(path)
        if isinstance(item, str):
            if item in allowed or item in hashes:
                continue
            reason = why(item, secrets)
            if path == FREEZE_PATH and where == "value" and FREEZE.match(item) and (
                    reason == OUTSIDE):
                continue
            found.append(f"{shown} ({where}): refused, {reason}")
        elif isinstance(item, float) and (not path or path[-1] not in DOLLARS):
            found.append(f"{shown}: a number that is not an integer")
    return found


# ---- committed records ---------------------------------------------------------------------


NOTE = "README.md"  # the one file of docs/rounds/ that is no record, beside the unit folders


def shown_path(relative: str, units: frozenset[str] = frozenset()) -> str:
    """A path under docs/rounds/ as a problem may print it: the folder, a unit of the
    catalogs, a round file's name and the note; any other part as `?` (lesson 120)."""
    parts = relative.split("/")
    head = len(rounds.FOLDER)
    return "/".join(part if (number < head and part == rounds.FOLDER[number])
                    or part in units or FILE.match(part) or part == NOTE else "?"
                    for number, part in enumerate(parts))


def name_problems(relative: str, record: dict, units: frozenset[str] = frozenset()) -> list[str]:
    """A file docs/rounds/<unit>/round-<NNN>.json names the record's unit and round."""
    parts = relative.split("/")
    shown = shown_path(relative, units)
    if len(parts) != 4 or parts[:2] != list(rounds.FOLDER) or not FILE.match(parts[3]):
        return [f"{shown}: a round file is docs/rounds/<unit>/round-<NNN>.json"]
    found = []
    if parts[2] != record.get("unit"):
        found.append(f"{shown}: the record names another unit than its folder")
    if int(FILE.match(parts[3]).group(1)) != record.get("round"):
        found.append(f"{shown}: the record names another round than its file")
    return found


def _git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                          env={**os.environ, **git_env(root)})
    if done.returncode:
        raise rounds.RoundError(f"git {' '.join(args[:2])}: {done.stderr.strip()}")
    return done.stdout


def _raw_changes(text: str) -> Iterator[tuple[str, str, str, str]]:
    """(commit, status, new blob, path) of `git log --raw -z --format=@%H`: the paths
    as they are, never quoted, whatever bytes they hold."""
    commit, info = "", None
    for token in text.split("\0"):
        if info is not None:  # the path of the entry before it
            fields = info.split()
            yield commit, fields[4][0], fields[3], token
            info = None
            continue
        for piece in token.split("\n"):
            if piece.startswith("@"):
                commit = piece[1:]
            elif piece.startswith(":"):
                info = piece


def history_problems(root: Path, units: frozenset[str] = frozenset()) -> list[str]:
    """Every change of a round file in the history HEAD reaches: only additions, each path
    with one content. Every commit is read, side branches too (`--full-history`), a merge
    against each of its parents (`-m`), renames as a deletion and an addition; paths are
    read unquoted (`-z`) and shown by `shown_path`."""
    folder = "/".join(rounds.FOLDER) + "/"
    text = _git(root, "log", "-m", "--full-history", "--no-renames", "--raw", "--no-abbrev",
                "-z", "--format=@%H", "HEAD", "--", folder)
    found: list[str] = []
    blobs: dict[str, set[str]] = {}
    for commit, status, new, path in _raw_changes(text):
        if not FILE.match(path.rsplit("/", 1)[-1]):
            continue
        if status == "A":
            blobs.setdefault(path, set()).add(new)
        else:
            what = {"M": "changed", "D": "deleted", "T": "changed in type"}.get(status, status)
            found.append(f"{shown_path(path, units)}: {what} in {commit[:12]}; a round file "
                         "is written once")
    found += [f"{shown_path(path, units)}: added with {len(held)} contents; a round file is "
              "written once" for path, held in sorted(blobs.items()) if len(held) > 1]
    return sorted(set(found))


def committed_problems(root: Path) -> list[str]:
    """Every file of docs/rounds/ at any depth but the note beside the unit folders: its
    name, its canonical text, its schema and closed lists, no secret of the catalog; and
    the history (`history_problems`). A problem shows its path by `shown_path`."""
    found = []
    base = root.joinpath(*rounds.FOLDER)
    units = labels(root).units if base.is_dir() else frozenset()
    note = "/".join((*rounds.FOLDER, NOTE))
    for path in sorted(p for p in base.rglob("*") if p.is_file()) if base.is_dir() else []:
        relative = path.relative_to(root).as_posix()
        if relative == note:
            continue
        shown = shown_path(relative, units)
        try:
            text = path.read_text(encoding="ascii")
            record = json.loads(text)
        except (OSError, ValueError):
            found.append(f"{shown}: a round file is docs/rounds/<unit>/round-<NNN>.json, "
                         "ASCII JSON")
            continue
        if text != rounds.text_of(record):
            found.append(f"{shown}: not in the canonical form (sorted keys, indent 1)")
        found += name_problems(relative, record if isinstance(record, dict) else {}, units)
        found += [f"{shown}: {problem}" for problem in problems(root, record, strict=False)]
    return found + history_problems(root, units)
