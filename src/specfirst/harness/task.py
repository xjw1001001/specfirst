"""The task folder of a reading task (PLAN.md section 11.1; ADR-005, decision 2;
docs/decisions/ADR-010.md, decision 2).

    <task>/
      TASK.md                    what to do, the files, the formats, the tools
      inputs/docs/               protocol.md, sap.md: the natural form of the kit
      inputs/house/              the house standard of the kit
      inputs/data/sdtm/          stage C: the visible SDTM of the kit
      inputs/data/adam/          stage T only: the ADaM of gold on the visible data
      inputs/person/             input sets `person` and `extra`: outputs.yaml, start.yaml
      inputs/extra/<item>/       input set `extra`: the named items of the registry
      standard/catalog/          catalog.yaml and entries/
      standard/methods/registry.json, standard/schemas/<the catalog's record schema>
      knowledge/core-reader/SKILL.md, knowledge/<unit>/SKILL.md (condition `notes`)
      bin/ask, bin/check         written by the run (specfirst.harness.runs), not here
      out/                       what the reader writes

A task is a pure function of the kit, the stage, the condition, the input
set, the catalog and the skills of the checkout (rule R4). Its ID is a
prefix of the SHA-256 of its manifest: the SHA-256 of every file but those
of bin/ and out/. It names no kit, seed or split; the data and the documents
name the study.

The input set says what a person gave the reader besides the documents
(issue #51; docs/decisions/ADR-031.md, decisions 5 to 8):

    docs            the documents, the data, the house standard, the catalog
    person          docs and a person's standard inputs (specfirst.gen.person)
    extra:<names>   person and the named items of the registry `EXTRAS`

The builder takes a file of the kit only through the allow list of its stage
and its input set (issue #44; ADR-031, decision 9): `considered` gives every
file that kit.yaml lists a kind, and says whether a task of the stage and the
set takes it and where. No folder of the kit is listed and no other file of
it is opened; the run record holds the counts taken and refused by kind.

`problems` holds a task folder against the allow list and against the
files of the kit that a reader must not see (section 11.2).

A real study (tier C) gives its task through a folder of the same shape
(specfirst.harness.pilot): stage T only, the documents it has as text taken
from their PDF, anchored by page and paragraph (`render_real`).
"""

from __future__ import annotations

import contextlib
import shutil
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import IO

from specfirst import importing
from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import records as recordsmod
from specfirst.compile import versions
from specfirst.compile.catalog import Catalog
from specfirst.gen import gold as kitgold
from specfirst.gen import kits as genkits
from specfirst.gen import person as genperson
from specfirst.machine.canonical import content_hash, sha256_file

STAGES = ("C", "T")
CONDITIONS = ("catalog", "notes")
TASK_FILE = "TASK.md"
OUT = "out"
BIN = "bin"
# A build copies into a folder of its own in the tasks folder and puts its task in place
# under the lock of the tasks folder (issue #59).
BUILD_LOCK = ".build-lock"
STAGING = ".building-"
STAGING_LOCK = ".lock"  # in a build's staging folder, held while the build copies
HELD = ".held-"  # <tasks>/.held-<task ID>, held by the run of that task
OUTPUTS = ("decisions.jsonl", "questions.jsonl", "unmapped.jsonl")
CORE = "core-reader"
SKILLS = "skills"
KNOWLEDGE = "knowledge"
# The documents a reader cites, by ID: the natural form and the house standard.
DOCUMENTS = {"protocol": "inputs/docs/protocol.md", "sap": "inputs/docs/sap.md",
             "house": "inputs/house/STANDARD.md"}
SDTM = "inputs/data/sdtm"
ADAM = "inputs/data/adam"
STANDARD = ("standard/catalog/catalog.yaml", "standard/methods/registry.json")
SCHEMAS = "standard/schemas"
# A task ships the record schema its catalog names (ADR-024, decision 2): version 0 for
# catalog@1 and catalog@2, version 1 for catalog@3, version 2 from catalog@4 (ADR-029).
RECORD_SCHEMAS = tuple(f"{SCHEMAS}/{name}.schema.json"
                       for name in (recordsmod.V0, recordsmod.V1, recordsmod.V2))
ENTRIES = "standard/catalog/entries"
CATALOG = "standard/catalog/"  # in a task folder; in the checkout, standard/catalog@<n>/
# What a task folder may hold, by path prefix (bin/ and out/ are the run's).
PERSON = genperson.FOLDER  # a person's standard inputs, in the kit and in the task
EXTRA = "inputs/extra"  # the named extras, in the task
ALLOWED = (TASK_FILE, "inputs/docs/", "inputs/house/", f"{SDTM}/", f"{ADAM}/", f"{PERSON}/",
           f"{EXTRA}/", *STANDARD, *RECORD_SCHEMAS, f"{ENTRIES}/", f"{KNOWLEDGE}/", f"{BIN}/",
           f"{OUT}/")
# What the checkout gives a task, not the kit: no file of a kit goes there.
OWN = (TASK_FILE, *STANDARD, *RECORD_SCHEMAS, f"{ENTRIES}/", f"{KNOWLEDGE}/")
EMPTY_SHA256 = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
# A real study (PLAN.md section 6.1, tier C): its documents are text taken from a PDF, its
# anchors are page and paragraph, and its task is stage T (specfirst.harness.pilot).
REAL_TIER = "C"
REAL_ANCHORS = ("12/p3", "14/p2")  # the anchors of the examples of TASK.md


# TASK.md on a decision nobody states, and on the fields the machine fills, by the version
# of the record schema: an answer is `asked` in version 0, `stated` and cited in version 1
# (ADR-024, decisions 2b and 2c).
ANSWERED_V0 = (
    "- `asked`, class `study_input`: no document states it and the house standard has",
    "  no default. Ask (below) and record the answer as the value; no citation.")
ANSWERED_V1 = (
    "- `stated`, source `study_input`: no document states it and the house standard has",
    "  no default. Ask (below) and record the answer as the value. Cite the answer:",
    "  `doc` `answers`, the anchor the answer names (`ask-<n>`), the answer as the quote.")
MACHINE_V0 = ("- Do not write `binds` or `identifiable`: the machine fills them.",)
# TASK.md on when to ask. From record version 2 (catalog@4) the three cases of ADR-030,
# decision 4, as the oracle's text of no answer and the rule of a kit's oracle file name them
# (catalog-4d, part 4d2): before it the first case only, so a task of version 3 keeps its
# bytes.
ASK_WHEN = (
    "The answer comes from a person who knows the study. Ask only about a decision that",
    "no document states and that the house standard has no default for. Every question",
    "is recorded in `out/questions.jsonl`; do not edit that file.")
ASK_WHEN_V2 = (
    "The answer comes from a person who knows the study. Ask only about a decision that",
    "no document states and that the house standard has no default for, that a document",
    "states in a wording its catalog entry lists under `ambiguous` and nothing else in the",
    "documents settles, or on which two documents disagree (one question that quotes",
    "both). Every question is recorded in `out/questions.jsonl`; do not edit that file.")
MACHINE_V1 = ("- Do not write `binds`, `identifiable`, `scoring` or `separation`: the machine",
              "  fills them.")
# Under record version 2 a record may also carry the state of its review, which a person
# gives and bin/check refuses from a reader (`outputs.MACHINE_FIELDS_V2`; BACKLOG
# i35.reader-review-field, ADR-051).
MACHINE_V2 = (*MACHINE_V1, "- Do not write `review` either: a person reviews the record later.")


class TaskError(RuntimeError):
    """A task folder cannot be written here, or from this kit."""


# ---- the input sets (issue #51; ADR-031, decisions 5 to 8) --------------------------------

INPUT_SETS = ("docs", "person", "extra")
# A person's standard inputs: a closed list, written by the generator from gold by a fixed
# rule (specfirst.gen.person). Name -> path, in the kit and in the task.
PERSON_ITEMS = dict(genperson.FILES)
PERSON_ANCHOR = "person/{name}"  # how a record cites one (the document `answers`)


@dataclass(frozen=True)
class Extra:
    """A named extra input: the kind of kit file it takes (`kind_of`), the folder a task
    holds it in, and its bullet of TASK.md."""
    kind: str
    folder: str
    words: tuple[str, ...]


# The registry of extras: a run names an item of it, or is refused.
EXTRAS = {
    "shells": Extra("shells", f"{EXTRA}/shells", (
        f"- `{EXTRA}/shells/<output>.shell.json`: the blank shell of every planned output,",
        "  as the person who runs the study drew it: its titles, its columns and its row",
        "  labels, with a mask in place of every number.")),
    "define": Extra("define", f"{EXTRA}/define", (
        f"- `{EXTRA}/define/define.xml`: the Define-XML of the analysis datasets of the",
        "  study.")),
}
PERSON_WORDS = (
    f"- `{PERSON_ITEMS['outputs']}` and `{PERSON_ITEMS['start']}`: what the person who",
    "  runs the study gave before the run: the outputs the study plans, each with its ID",
    "  and its unit, and the answers to the questions asked at the start. They are not",
    "  documents of the study and have no anchors.")
# TASK.md on a decision that only a person's input states, by the version of the record
# schema (as ANSWERED_V0 and ANSWERED_V1 above).
PERSON_V0 = (
    f"- A decision that only `{PERSON}/` states (no document states it and the house",
    "  standard has no default) is a person's answer given before the run. Do not ask:",
    "  record it `asked`, class `study_input`, the answer as the value; no citation.")
PERSON_V1 = (
    f"- A decision that only `{PERSON}/` states (no document states it and the house",
    "  standard has no default) is a person's answer given before the run. Do not ask:",
    "  record it `stated`, source `study_input`, and cite the file: `doc` `answers`, the",
    "  anchor `person/outputs` or `person/start`, the words of the file as the quote.")


@dataclass(frozen=True)
class Inputs:
    """The input set of a task, with the extras it names."""
    set: str = "docs"
    extras: tuple[str, ...] = ()

    @property
    def person(self) -> tuple[str, ...]:
        """The person's standard inputs a task of the set holds, by name."""
        return () if self.set == "docs" else tuple(sorted(PERSON_ITEMS))

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(sorted((*self.person, *self.extras)))

    @property
    def selection(self) -> str:
        """`<set>/<sorted names>`: what two runs share when their scores pair (issue #46)."""
        return f"{self.set}/{','.join(self.names)}" if self.names else self.set

    @property
    def label(self) -> str:
        """As the command line names it."""
        return f"{self.set}:{','.join(self.extras)}" if self.extras else self.set


DOCS = Inputs()


def parse_inputs(given: str | Inputs | None) -> Inputs:
    """`docs`, `person` or `extra:<name>[,<name>...]`. A set outside INPUT_SETS, `extra`
    without a name, and an item outside the registry are refused."""
    if given is None:
        return DOCS
    text = given.label if isinstance(given, Inputs) else str(given)
    name, _, rest = text.partition(":")
    if name not in INPUT_SETS:
        raise TaskError(f"an input set is one of docs, person, extra:<names>, not '{text}'")
    extras = [item.strip() for item in rest.split(",") if item.strip()]
    if name != "extra":
        if rest:
            raise TaskError(f"the input set `{name}` names no item: '{text}'")
        return Inputs(name)
    if not extras:
        raise TaskError("the input set `extra` names its items, extra:<name>[,<name>], of "
                        f"the registry: {', '.join(EXTRAS)}")
    outside = sorted(set(extras) - set(EXTRAS))
    if outside:
        raise TaskError(f"the item '{outside[0]}' is outside the registry of extra inputs "
                        f"({', '.join(EXTRAS)})")
    if len(set(extras)) != len(extras):
        raise TaskError(f"an extra input is named once: '{text}'")
    return Inputs("extra", tuple(sorted(extras)))


def items_of(inputs: Inputs, found: dict[str, str]) -> list[dict]:
    """The items of an input set as a record names them: each with the SHA-256 of the
    canonical JSON of its files in the task, {path: SHA-256}."""
    items = []
    for name in inputs.names:
        held = ({PERSON_ITEMS[name]: found.get(PERSON_ITEMS[name])} if name in PERSON_ITEMS
                else {path: sha for path, sha in sorted(found.items())
                      if path.startswith(f"{EXTRAS[name].folder}/")})
        items.append({"name": name, "sha256": content_hash(held)})
    return items


def inputs_record(inputs: Inputs, found: dict[str, str]) -> dict:
    """`inputs` of task.json and of a run record (record version 2)."""
    return {"set": inputs.set, "items": items_of(inputs, found), "selection": inputs.selection}


def inputs_problems(held: object) -> list[str]:
    """Why the `inputs` of a record are not those of an input set: a set outside
    INPUT_SETS, an item outside the registry, a selection that is not `<set>/<names>`."""
    if not isinstance(held, dict) or not isinstance(held.get("items"), list):
        return ["inputs: the record names no input set and no items (record version 2)"]
    names = [item.get("name") if isinstance(item, dict) else None for item in held["items"]]
    if held.get("set") not in INPUT_SETS:
        return [f"inputs: the set {held.get('set')!r} is not one of {', '.join(INPUT_SETS)}"]
    outside = [name for name in names if name not in PERSON_ITEMS and name not in EXTRAS]
    if outside:
        return [f"inputs: the item {outside[0]!r} is outside the registry "
                f"({', '.join([*PERSON_ITEMS, *EXTRAS])})"]
    found = []
    extras = tuple(sorted(name for name in names if name in EXTRAS))
    if held["set"] != "extra" and extras:
        return [f"inputs: the set {held['set']} holds the extra {extras[0]}"]
    if held["set"] == "extra" and not extras:
        return ["inputs: the set extra names no extra"]
    wanted = Inputs(held["set"], extras)
    if sorted(names) != list(wanted.names):
        found.append(f"inputs: the items are {sorted(names)}, the set {wanted.label} holds "
                     f"{list(wanted.names)}")
    if held.get("selection") != wanted.selection:
        found.append(f"inputs: the selection is {held.get('selection')!r}, not "
                     f"{wanted.selection!r}")
    if any(not isinstance(item.get("sha256"), str) or len(item["sha256"]) != 64
           for item in held["items"]):
        found.append("inputs: an item has no SHA-256")
    return found


def inputs_of(record: dict) -> Inputs:
    """The input set a run record or a task.json names; `docs` for one that names none (a
    record of version 1). Raises `TaskError` for `inputs` that `inputs_problems` refuses."""
    held = record.get("inputs")
    if held is None:
        return DOCS
    refused = inputs_problems(held)
    if refused:
        raise TaskError(refused[0])
    return Inputs(held["set"], tuple(sorted(
        item["name"] for item in held["items"] if item["name"] in EXTRAS)))


# ---- the allow list (issue #44; ADR-031, decision 9) --------------------------------------

GOLD_ADAM = "gold/data/adam"
# The kind of a file of a kit, by its path: the first rule that fits. (kind, path or folder,
# suffix): a folder ends with `/`; a rule with a suffix fits the files directly in it.
KINDS = (
    ("manifest", genkits.MANIFEST, ""),
    ("study", "study.json", ""),
    *(("documents", DOCUMENTS[doc], "") for doc in ("protocol", "sap")),
    ("house", f"{kitgold.HOUSE}/", ""),
    ("sdtm", f"{SDTM}/", ""),
    *(("person", item, "") for item in sorted(PERSON_ITEMS.values())),
    ("inputs_other", "inputs/", ""),
    ("twin", "twin/", ""),
    ("gold_decisions", kitgold.DECISIONS, ""),
    ("answers", "gold/oracle.yaml", ""),
    ("standard_form", "gold/docs/", ""),
    ("layouts", f"{kitgold.SPEC}/layout/", ""),
    ("specs", f"{kitgold.SPEC}/", ""),
    ("specs", "gold/resolved/", ""),
    ("define", f"{GOLD_ADAM}/define.xml", ""),
    ("adam", f"{GOLD_ADAM}/", ".parquet"),
    ("shells", "gold/grid/", ".shell.json"),
    ("programs", "gold/programs/", ""),
    ("design", "gold/design.yaml", ""),
    *(("results", f"gold/{folder}/", "") for folder in ("ard", "ars", "grid", "out",
                                                         "reference", "key")),
    ("gold_other", "gold/", ""),
)
OTHER = "other"


def kind_of(path: str) -> str:
    """The kind of a file of a kit (`KINDS`); `other` for a path no rule names, and for a
    path that is not in normal form (`..`, `.`, an empty part, a backslash, a leading
    slash), whatever it starts with (review of read-2b, N9)."""
    if "\\" in path or any(part in ("", ".", "..") for part in path.split("/")):
        return OTHER
    for kind, prefix, suffix in KINDS:
        if not prefix.endswith("/"):
            if path == prefix:
                return kind
        elif path.startswith(prefix) and (not suffix or (
                path.endswith(suffix) and "/" not in path[len(prefix):])):
            return kind
    return OTHER


def target_of(path: str, kind: str, stage: str, inputs: Inputs) -> str | None:
    """Where a task of a stage and an input set holds a file of a kit: the allow list.
    None: the task does not take the file."""
    if kind in ("documents", "house"):
        return path
    if kind == "sdtm":
        return path if stage == "C" else None
    if kind == "adam":
        # Stage T: the ADaM of gold on the visible data, an exception to section 11.2
        # for this stage only (ADR-005, decision 2).
        return f"{ADAM}/{path.rsplit('/', 1)[1]}" if stage == "T" else None
    if kind == "person":
        return path if path in {PERSON_ITEMS[name] for name in inputs.person} else None
    for name in inputs.extras:
        if EXTRAS[name].kind == kind:
            return f"{EXTRAS[name].folder}/{path.rsplit('/', 1)[1]}"
    return None


@dataclass(frozen=True)
class Considered:
    path: str  # in the kit
    kind: str
    target: str | None  # in the task; None: refused


def considered(files: dict[str, str] | list[str], stage: str,
               inputs: Inputs = DOCS, imported: bool = False) -> tuple[Considered, ...]:
    """Every file a kit.yaml lists, and kit.yaml itself, with its kind and where a task of
    the stage and the input set holds it. The builder takes a file of the kit only so. The
    task of an imported kit has none of its data (ADR-052, decision 5)."""
    if stage not in STAGES:
        raise TaskError(f"a stage is one of {', '.join(STAGES)}, not '{stage}'")
    found = []
    for path in sorted({genkits.MANIFEST, *(str(path) for path in files)}):
        kind = kind_of(path)
        target = target_of(path, kind, stage, inputs)
        found.append(Considered(path, kind, None if imported and kind == "sdtm" else target))
    return tuple(found)


def counts(plan: tuple[Considered, ...]) -> dict[str, dict[str, int]]:
    """The files a builder considered, taken and refused, by kind: what a run record
    holds (`inputs.considered`)."""
    found: dict[str, dict[str, int]] = {"taken": {}, "refused": {}}
    for item in plan:
        side = found["taken" if item.target else "refused"]
        side[item.kind] = side.get(item.kind, 0) + 1
    return {side: dict(sorted(kinds.items())) for side, kinds in found.items()}


@dataclass(frozen=True)
class Task:
    folder: Path
    id: str
    stage: str
    condition: str
    units: tuple[str, ...]
    keys: tuple[tuple[str, str], ...]  # (entry, unit): the decisions to make
    manifest: dict[str, str]  # path -> SHA-256, every file but bin/ and out/
    inputs: Inputs = DOCS
    considered: tuple[Considered, ...] = ()  # every file of the kit, taken or refused

    @property
    def knowledge(self) -> list[str]:
        return sorted(path for path in self.manifest if path.startswith(f"{KNOWLEDGE}/"))

    @property
    def taken(self) -> dict[str, str]:
        """The files of the kit the task took: path in the kit -> path in the task."""
        return {item.path: item.target for item in self.considered if item.target}

    @property
    def inputs_record(self) -> dict:
        return inputs_record(self.inputs, self.manifest)


def record_schema_path(catalog: Catalog) -> str:
    """The record schema of a catalog, as a task ships it."""
    return f"{SCHEMAS}/{catalog.record_schema}.schema.json"


def scope(catalog: Catalog, units: tuple[str, ...], stage: str) -> tuple[str, ...]:
    """The units a task scores: the units of the kit in stage C, its table families in T."""
    if stage not in STAGES:
        raise TaskError(f"a stage is one of {', '.join(STAGES)}, not '{stage}'")
    if stage == "C":
        return tuple(units)
    return tuple(unit for unit in units if catalog.units[unit].kind == "table_family")


def keys_of(catalog: Catalog, units: tuple[str, ...]) -> tuple[tuple[str, str], ...]:
    """Every catalog question of the units, in catalog order, as (entry, unit)."""
    return tuple((entry.id, unit) for unit in units for entry in catalog.entries.values()
                 if unit in entry.units)


def inside_checkout(path: Path) -> Path | None:
    """The checkout a path lies in (a folder with PLAN.md or .git), or None."""
    path = path.resolve()
    for folder in (path, *path.parents):
        if (folder / "PLAN.md").is_file() or (folder / ".git").exists():
            return folder
    return None


def manifest(folder: Path) -> dict[str, str]:
    """SHA-256 of every file of a task folder but those of bin/ and out/, by path."""
    found = {}
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder).as_posix()
        if path.is_file() and not relative.startswith((f"{BIN}/", f"{OUT}/")):
            found[relative] = sha256_file(path)
    return found


def manifest_problems(folder: Path, found: dict[str, str]) -> list[str]:
    """How a task folder is not the task its manifest names (issue #59): a file of the
    manifest it lacks or holds with other bytes, a file the manifest does not name (bin/
    and out/ aside)."""
    now = manifest(folder) if folder.is_dir() else {}
    problems = [f"{path}: in the manifest, not in the task folder"
                for path in sorted(set(found) - set(now))]
    problems += [f"{path}: in the task folder, not in the manifest"
                 for path in sorted(set(now) - set(found))]
    problems += [f"{path}: not the bytes the manifest names"
                 for path in sorted(set(found) & set(now)) if found[path] != now[path]]
    return sorted(problems)


def task_id(found: dict[str, str]) -> str:
    return f"task-{content_hash(found)[:12]}"


def skill_path(root: Path, name: str) -> Path:
    return root / SKILLS / name / "SKILL.md"


def kit_catalog(root: Path, kit_manifest: dict) -> str:
    """The catalog label a kit names (kit.yaml, `catalog: {name, version}`), or the default.

    A kit that names a draft version is refused (ADR-020, decision 1).
    """
    labels = versions.kit_labels(kit_manifest)
    try:
        versions.require_usable(root, [label for _, label in labels], "the kit")
    except versions.VersionError as error:
        raise TaskError(str(error)) from None
    named = [label for kind, label in labels if kind == "catalog"]
    return named[0] if named else versions.DEFAULT_CATALOG


def _copy(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


@contextlib.contextmanager
def build_lock(tasks_dir: Path) -> Iterator[None]:
    """Hold a tasks folder while a build puts its task in place (issue #59): an exclusive
    lock on <tasks>/.build-lock, waited for. Builds copy at once, each into a folder of its
    own; only the step that keeps or replaces <tasks>/<task ID> is one at a time. A lock
    of flock(2), like `runs.cap_lock`'s, but a build waits for it."""
    import fcntl

    with open(tasks_dir / BUILD_LOCK, "a+b") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        yield


class TaskHeld(TaskError):
    """A run of another process, or of this one, holds the task folder (`Hold`)."""


class Hold:
    """A run's hold of its task folder (i59.task-folder-per-run; ADR-010, amendment of
    read-3d): the lock of flock(2) on <tasks>/.held-<task ID> that `build` takes for it
    without waiting, until the `with` block ends. The reader is handed the descriptor
    (`adapter.run`), so a reader that outlives its run keeps the folder held: the lock ends
    with the last process that has it. The file stays, empty."""

    def __init__(self) -> None:
        self.handle: IO[bytes] | None = None

    def __enter__(self) -> Hold:
        return self

    def __exit__(self, *raised: object) -> None:
        if self.handle is not None:
            self.handle.close()
            self.handle = None


@contextlib.contextmanager
def _staged(tasks_dir: Path) -> Iterator[Path]:
    """A folder of this build's own in `tasks_dir`, whose lock it holds until it is done, and
    removes then. The folders of builds that were killed are cleared first: those whose lock
    is free. Both under the lock of `tasks_dir`, so a folder is never seen between its making
    and its lock (i59.building-left)."""
    import fcntl

    with build_lock(tasks_dir):
        for left in sorted(tasks_dir.glob(f"{STAGING}*")):
            try:
                with open(left / STAGING_LOCK, "r+b") as handle:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:  # its build still copies, or it holds no lock (before read-3d)
                continue
            shutil.rmtree(left, ignore_errors=True)
        own = Path(tempfile.mkdtemp(prefix=STAGING, dir=tasks_dir))
        lock = open(own / STAGING_LOCK, "a+b")
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        yield own
    finally:
        lock.close()
        shutil.rmtree(own, ignore_errors=True)


def _files_of(folder: Path) -> dict[str, str | None]:
    """Every file of a folder with its SHA-256 and every folder in it with None, by path:
    the whole of a task folder, bin/ and out/ included."""
    if not folder.is_dir():
        return {}
    return {path.relative_to(folder).as_posix(): sha256_file(path) if path.is_file() else None
            for path in sorted(folder.rglob("*"))}


def _place(staging: Path, folder: Path, aside: Path, hold: Hold | None) -> None:
    """Put a built task in place, under the lock of its tasks folder: a folder of its ID
    that holds the same files and folders, byte for byte, stays (a run of another process
    may be about to use it); any other is moved aside and the new one renamed in. A run
    (`hold`) takes the lock of the task and keeps it; a folder another run holds refuses a
    run, and any build that would replace it (`TaskHeld`)."""
    import fcntl

    with build_lock(folder.parent):
        handle = open(folder.parent / f"{HELD}{folder.name}", "a+b")
        try:
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                free = True
            except OSError:
                free = False
            same = folder.is_dir() and _files_of(folder) == _files_of(staging)
            if not free and (hold is not None or not same):
                what = "run" if hold is not None else "build"
                raise TaskHeld(f"another run holds {folder.name} in this tasks folder; give "
                               f"this {what} another --tasks folder, or wait")
            if not same:
                if folder.exists() or folder.is_symlink():
                    folder.rename(aside)
                staging.rename(folder)
            if hold is not None:
                hold.handle, handle = handle, None
        finally:
            if handle is not None:
                handle.close()


def build(root: Path, kit_dir: Path, tasks_dir: Path, stage: str = "C",
          condition: str = "notes", inputs: str | Inputs | None = None,
          hold: Hold | None = None, *, allow_imported: bool = False) -> Task:
    """Write the task folder of a kit into `tasks_dir`, as `tasks_dir/<task ID>`.

    The task is copied into a folder of this build's own in `tasks_dir` and put in
    place under the lock of `tasks_dir` (issue #59): a folder of that ID that is the
    task, file for file, stays; any other is replaced. Builds into one tasks folder at
    once each give the whole task. A run gives `hold`: the task is held from the moment it
    is in place, and one another run holds is refused (`TaskHeld`); so is any build that
    would replace a held folder. `tasks_dir` must lie outside every checkout (section
    11.2). Of the kit the builder opens kit.yaml and the files `considered` takes,
    nothing else, and lists no folder of it. An imported kit is refused without
    `allow_imported`: a reader sends its documents to the provider of a model (ADR-052).
    """
    if condition not in CONDITIONS:
        raise TaskError(f"a condition is one of {', '.join(CONDITIONS)}, not '{condition}'")
    chosen = parse_inputs(inputs)
    home = inside_checkout(tasks_dir)
    if home is not None:
        raise TaskError(f"{tasks_dir} lies inside the checkout {home}: a task folder lies "
                        "outside every checkout (PLAN.md section 11.2)")
    kit_manifest = genkits.read_manifest(kit_dir)
    refused = importing.guard(kit_dir, kit_manifest, allow_imported)
    if refused:
        raise TaskError(refused)
    imported = importing.is_imported(kit_manifest)
    catalog = catalogs.load(catalogs.default_dir(root, kit_catalog(root, kit_manifest)))
    units = scope(catalog, tuple(kit_manifest["units"]), stage)
    keys = keys_of(catalog, units)
    real = kit_manifest.get("tier") == REAL_TIER
    plan = considered(kit_manifest.get("files") or {}, stage, chosen, imported)
    targets = [item.target for item in plan if item.target]
    docs = tuple(doc for doc in ("protocol", "sap") if DOCUMENTS[doc] in targets)
    if imported and (not docs or stage != "C"):
        raise TaskError("a task of an imported kit has stage C and at least one document "
                        "(ADR-052)")
    if not real and not imported and docs != ("protocol", "sap"):
        raise TaskError(f"the kit {kit_dir} lacks a document: a generated kit has the natural "
                        "protocol and SAP")
    if real and (not docs or stage != "T"):
        raise TaskError("a task of a real study has stage T and at least one document "
                        "(ADR-005, decision 5)")
    lacking = [PERSON_ITEMS[name] for name in chosen.person
               if PERSON_ITEMS[name] not in targets]
    lacking += [f"a file of the extra input `{name}`" for name in chosen.extras
                if not any(target.startswith(f"{EXTRAS[name].folder}/") for target in targets)]
    if lacking:
        raise TaskError(f"the kit {kit_dir} lists no {lacking[0]}: a task of the input set "
                        f"`{chosen.label}` cannot be built from it")
    if len(set(targets)) != len(targets):
        raise TaskError(f"the kit {kit_dir} gives two files for one path of the task")
    tasks_dir.mkdir(parents=True, exist_ok=True)
    with _staged(tasks_dir) as own:
        staging = own / "task"
        staging.mkdir()
        for item in plan:
            if item.target:
                _copy_listed(kit_dir, item.path, staging / item.target)
                if imported and sha256_file(staging / item.target) != \
                        kit_manifest["files"][item.path]:
                    raise TaskError(f"{kit_dir.name}: {item.path} changed after the import")
        # The catalog the kit names goes to standard/catalog/ in the task, whatever its
        # folder in the checkout (ADR-020, decision 3): a task's bytes stay its own.
        for relative in (*STANDARD, record_schema_path(catalog)):
            source = (catalog.directory / relative[len(CATALOG):]
                      if relative.startswith(CATALOG) else root / relative)
            _copy(source, staging / relative)
        for path in sorted((catalog.directory / "entries").glob("*.yaml")):
            _copy(path, staging / ENTRIES / path.name)
        skills = [CORE] + (list(units) if condition == "notes" else [])
        for name in skills:
            source = skill_path(root, name)
            if not source.is_file():
                raise TaskError(f"no skill {source.relative_to(root)}: write it first "
                                "(`specfirst run skills --write`)")
            _copy(source, staging / KNOWLEDGE / name / "SKILL.md")
        knowledge = [f"{KNOWLEDGE}/{name}/SKILL.md" for name in skills]
        text = (render_imported(catalog, units, keys, docs, knowledge, chosen) if imported
                else render_real(catalog, units, keys, docs, knowledge, chosen) if real
                else render(catalog, units, keys, stage, knowledge, chosen))
        (staging / TASK_FILE).write_text(text, encoding="ascii", newline="\n")
        (staging / OUT).mkdir()
        found = manifest(staging)
        ident = task_id(found)
        folder = tasks_dir / ident
        _place(staging, folder, own / "replaced", hold)
    return Task(folder, ident, stage, condition, units, keys, found, chosen, plan)


def _copy_listed(kit_dir: Path, path: str, target: Path) -> None:
    """Copy a file kit.yaml lists into the task. A copy that fails says why: the kit
    lacks the file only when it does (issue #59: not a folder another build removed)."""
    source = kit_dir / path
    try:
        _copy(source, target)
    except OSError as error:
        if not source.is_file():
            raise TaskError(f"the kit {kit_dir} lists {path} and does not hold it") from None
        raise TaskError(f"the copy of {path} of the kit {kit_dir} into the task failed: "
                        f"{type(error).__name__}: {error}") from None


def render(catalog: Catalog, units: tuple[str, ...], keys: tuple[tuple[str, str], ...],
           stage: str, knowledge: list[str], inputs: Inputs = DOCS) -> str:
    """TASK.md: the task, in words. It names the files present, never a kit. The fields
    of a record are those of the record schema the catalog names (ADR-024, decision 2).
    A task of the input set `docs` has the text it had before the input sets."""
    v1 = recordsmod.split(catalog.record_schema)
    field = "source" if v1 else "class"
    data = (f"- `{SDTM}/`: the visible SDTM data of the study: one Dataset-JSON file per\n"
            "  domain (one record per line), the same tables as Parquet, and define.xml.\n"
            "  The decisions are in the documents; look at the data only when a document\n"
            "  sends you there."
            if stage == "C" else
            # Population flags by meaning (ADR-030, decision 6).
            f"- `{ADAM}/`: the analysis datasets ADSL and ADAE of the study (Parquet),\n"
            "  already built. Only the table decisions are asked here. A table's analysis\n"
            "  set is a population flag of ADSL. Match an analysis set to its flag by the\n"
            "  flag's label first, where the data has one (the column's label in the\n"
            "  Parquet file's field metadata), then by the plan's definition of the set,\n"
            "  never by the variable's name alone.")
    lines = [
        "# Reading task",
        "",
        "You read the protocol and the statistical analysis plan of one clinical study and",
        "record, for every catalog question listed below, the decision the study makes. You",
        "write three files in `out/`. Work only inside this folder.",
        "",
        # Issue #70; the amendment of read-3c to ADR-010, decision 3.
        "Run bin/ask and bin/check with Bash, by these relative paths from this folder; the",
        "run's permission rules allow no other command. Read files with Read, Glob and Grep.",
        "",
        "## The files",
        "",
        "- `inputs/docs/protocol.md` (document ID `protocol`) and `inputs/docs/sap.md`",
        "  (document ID `sap`): the documents of the study. Every paragraph starts with its",
        "  anchor in brackets, for example `[4.1/p2]`.",
        "- `inputs/house/STANDARD.md` (document ID `house`): the house standard. Each of its",
        "  anchored statements, for example `[trt.start.source]`, is the default that holds",
        "  when the documents do not state the decision. A default that depends on the",
        "  design has one statement per case, for example `[pop.safety.rule/1]`, after a",
        "  line that says when it holds. A fixed rule, for example",
        f"  `[{houses.fixed_example(catalog)}]`, holds for every alternative and is not a",
        "  decision. The other files of `inputs/house/` are the templates the house builds",
        "  with.",
        data,
        *(PERSON_WORDS if inputs.person else ()),
        *(line for name in inputs.extras for line in EXTRAS[name].words),
        "- `standard/catalog/catalog.yaml` and `standard/catalog/entries/<id>.yaml`: the",
        "  decision catalog. Each entry is a question with its alternatives; each",
        "  alternative has an ID (`rule`), a statement template and typed slots.",
        f"- `{record_schema_path(catalog)}`: the format of a decision record.",
        "- `standard/methods/registry.json`: the statistical methods the standard knows.",
        "",
        "Read these files first, in this order:",
        "",
        *[f"- `{path}`" for path in knowledge],
        "",
        "## The decisions to make",
        "",
        "One record per line below, for the unit named. An entry that is answered once per",
        "table family (its entry file lists `units`) is answered for the unit named here.",
        "",
        "| Entry | Unit |",
        "| --- | --- |",
        *[f"| `{entry}` | `{unit}` |" for entry, unit in keys],
        "",
        "A question that does not apply to this study (the study has nothing it asks about)",
        "gets no record.",
        "",
        "## out/decisions.jsonl",
        "",
        "One JSON object per line, one per decision:",
        "",
        "```json",
        '{"id": "<entry>", "unit": "<unit>", "value": {"rule": "<alternative>", '
        f'"<slot>": <value>}}, "status": "stated", "{field}": "document_rule", '
        '"statement": "<the statement template, its slots filled>", "citations": '
        '[{"doc": "sap", "anchor": "4.1/p2", "quote": "<words copied from that paragraph>"}]}',
        "```",
        "",
        f"- `stated`, {field} `document_rule`: a document states the decision. Cite the",
        "  paragraph (`doc`, `anchor`, and a `quote` copied exactly from it).",
        f"- `default`, {field} `house_default`: no document states it and the house standard",
        "  has a default. Cite the statement of the house standard (`doc` `house`).",
        *(ANSWERED_V1 if v1 else ANSWERED_V0),
        *((PERSON_V1 if v1 else PERSON_V0) if inputs.person else ()),
        "- `value` holds the alternative's ID as `rule` and every slot of that alternative.",
        *(MACHINE_V2 if catalog.record_schema in recordsmod.REVIEWED
          else MACHINE_V1 if v1 else MACHINE_V0),
        "",
        "## Asking: bin/ask",
        "",
        "```",
        'bin/ask "<your question>" --decision <entry> --unit <unit>',
        "```",
        "",
        *(ASK_WHEN_V2 if catalog.record_schema in recordsmod.REVIEWED else ASK_WHEN),
        "",
        "## out/unmapped.jsonl",
        "",
        "One JSON object per line for a paragraph that states an analysis convention that",
        "no catalog entry asks about:",
        "",
        "```json",
        '{"doc": "sap", "anchor": "5/p1", "quote": "<words copied from it>", '
        '"note": "<what it decides>"}',
        "```",
        "",
        "The file may be empty, but write it.",
        "",
        "## Check before you finish",
        "",
        "```",
        "bin/check",
        "```",
        "",
        "It reads `out/` and prints every problem it finds. Fix them and run it again. When",
        "it prints no problem, reply with the single word: done.",
        "",
    ]
    return "\n".join(lines)


def render_real(catalog: Catalog, units: tuple[str, ...], keys: tuple[tuple[str, str], ...],
                docs: tuple[str, ...], knowledge: list[str], inputs: Inputs = DOCS) -> str:
    """TASK.md of a real study (tier C, stage T; specfirst.harness.pilot): its documents
    are text taken from their PDF, with an anchor of page and paragraph before every
    paragraph. Everything else is the text of `render` at stage T."""
    text = render(catalog, units, keys, "T", knowledge, inputs)
    names = {"protocol": "the protocol", "sap": "the statistical analysis plan"}
    files = " and ".join(f"`{DOCUMENTS[doc]}` (document ID `{doc}`)" for doc in docs)
    missing = [names[doc].removeprefix("the ") for doc in ("protocol", "sap") if doc not in docs]
    swaps = [
        ("You read the protocol and the statistical analysis plan of one clinical study and\n",
         f"You read {' and '.join(names[doc] for doc in docs)} of one clinical study and\n"),
        ("- `inputs/docs/protocol.md` (document ID `protocol`) and `inputs/docs/sap.md`\n"
         "  (document ID `sap`): the documents of the study. Every paragraph starts with its\n"
         "  anchor in brackets, for example `[4.1/p2]`.\n",
         _wrap(f"- {files}: {' and '.join(names[doc] for doc in docs)} of the study, as text "
               "taken from the PDF. Every paragraph starts with its anchor in brackets: the "
               "page of the PDF and the number of the paragraph on that page, for example "
               f"`[{REAL_ANCHORS[0]}]`."
               + (f" The {' and the '.join(missing)} is not given." if missing else ""))),
        ('"anchor": "4.1/p2"', f'"anchor": "{REAL_ANCHORS[0]}"'),
        ('"anchor": "5/p1"', f'"anchor": "{REAL_ANCHORS[1]}"'),
    ]
    for old, new in swaps:
        if text.count(old) != 1:
            raise TaskError(f"TASK.md of a real study: the text of a kit task changed ({old!r})")
        text = text.replace(old, new)
    return text


def render_imported(catalog: Catalog, units: tuple[str, ...], keys: tuple[tuple[str, str], ...],
                    docs: tuple[str, ...], knowledge: list[str], inputs: Inputs = DOCS) -> str:
    """TASK.md of an imported kit (tier E; ADR-052): the documents the study has, and none
    of its data. Everything else is the text of `render` at stage C."""
    text = render(catalog, units, keys, "C", knowledge, inputs)
    names = {"protocol": "the protocol", "sap": "the statistical analysis plan"}
    files = " and ".join(f"`{DOCUMENTS[doc]}` (document ID `{doc}`)" for doc in docs)
    missing = [names[doc].removeprefix("the ") for doc in ("protocol", "sap") if doc not in docs]
    data = text.index(f"- `{SDTM}/`")
    swaps = [
        ("You read the protocol and the statistical analysis plan of one clinical study and\n",
         f"You read {' and '.join(names[doc] for doc in docs)} of one clinical study and\n"),
        ("- `inputs/docs/protocol.md` (document ID `protocol`) and `inputs/docs/sap.md`\n"
         "  (document ID `sap`): the documents of the study. Every paragraph starts with its\n"
         "  anchor in brackets, for example `[4.1/p2]`.\n",
         _wrap(f"- {files}: {' and '.join(names[doc] for doc in docs)} of the study. Every "
               f"paragraph starts with its anchor in brackets, for example `[{REAL_ANCHORS[0]}]`: "
               "in a text taken from a PDF the page and the number of the paragraph on that "
               "page. A line that starts with `##` is a heading. A paragraph that repeats as "
               "a page header, a page footer or a page number is left out after its first "
               "place, so the numbers of some paragraphs are missing. A table of a PDF is "
               "given as "
               "short paragraphs in reading order. A character that ASCII does not have is "
               "written in words or as `<U+XXXX>`."
               + (f" The {' and the '.join(missing)} is not given." if missing else ""))),
        (text[data:text.index("\n- `", data + 1) + 1],
         _wrap("- The data of the study are not given: the decisions are in the documents.")),
        ('"anchor": "4.1/p2"', f'"anchor": "{REAL_ANCHORS[0]}"'),
        ('"anchor": "5/p1"', f'"anchor": "{REAL_ANCHORS[1]}"'),
    ]
    for old, new in swaps:
        if text.count(old) != 1:
            raise TaskError(f"TASK.md of an imported kit: the text of a kit task changed ({old!r})")
        text = text.replace(old, new)
    return text


def _wrap(text: str, width: int = 86) -> str:
    """A bullet of TASK.md, its lines at most `width` characters, the rest indented."""
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = "  " + word
        else:
            line = f"{line} {word}" if line else word
    lines.append(line)
    return "\n".join(lines) + "\n"


def protected_hashes(kit_dir: Path, taken: set[str] | None = None) -> dict[str, str]:
    """The SHA-256 of every file of the kit a reader must not see, by SHA-256: the path.
    With `taken` (the files of the kit a task took), every other file of the kit; without
    it, every file outside inputs/. A file that has the bytes of a file the reader gets
    (the trial design tables of the twin) is no secret."""
    files = genkits.read_manifest(kit_dir).get("files") or {}
    if taken is None:
        taken = {str(path) for path in files if str(path).startswith("inputs/")}
    seen = {sha for path, sha in files.items() if str(path) in taken}
    found = {sha: path for path, sha in sorted(files.items())
             if str(path) not in taken and sha not in seen and sha != EMPTY_SHA256}
    found.setdefault(sha256_file(kit_dir / genkits.MANIFEST), genkits.MANIFEST)
    return found


def problems(folder: Path, kit_dir: Path, stage: str | None = None,
             inputs: str | Inputs | None = None) -> list[str]:
    """Why a task folder is not one a reader may get: a path outside the allow list, or
    a file of the kit that the task does not take. With a stage (and an input set,
    `docs` when none is named) the folder is held to the allow list of that stage and
    set (`considered`): under inputs/ it holds no other path, and no file of it has the
    bytes of a file of the kit that the list refuses. Without a stage, as before the
    input sets: any path of the allow list, and no file of the kit outside inputs/ (stage
    T may hold the ADaM of gold on the visible data, ADR-005, decision 2)."""
    found = []
    targets: set[str] | None = None
    if stage is None:
        protected = protected_hashes(kit_dir)
    else:
        chosen = parse_inputs(inputs)
        held = genkits.read_manifest(kit_dir)
        plan = considered(held.get("files") or {}, stage, chosen, importing.is_imported(held))
        targets = {item.target for item in plan if item.target}
        protected = protected_hashes(kit_dir, {item.path for item in plan if item.target})
    allowed_adam = {sha for sha, path in protected.items()
                    if path.startswith(f"{GOLD_ADAM}/")} if stage is None else set()
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(folder).as_posix()
        if not relative.startswith(ALLOWED):
            found.append(f"{relative}: not a file a task holds")
            continue
        if targets is not None and relative.startswith("inputs/") and relative not in targets:
            found.append(f"{relative}: not a file a task of stage {stage} and the input set "
                         f"`{chosen.label}` holds")
            continue
        sha = sha256_file(path)
        if sha in protected and not (relative.startswith(f"{ADAM}/") and sha in allowed_adam):
            found.append(f"{relative}: the file {protected[sha]} of the kit")
    return found
