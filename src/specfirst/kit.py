"""Kits (PLAN.md section 8): one study, with inputs and gold kept apart.

A kit folder in the repository holds a manifest, kit.yaml, and no study data
or documents (rule 4 of section 2.1, E20). The manifest names every file of
the kit by pinned source, path and SHA-256. `assemble` copies those files
from the fetch cache into build/kits/<id>/ and refuses any file whose hash
is not the pinned one (rule R3: every replay checks for drift first).

What the machine builds (resolved specs, ADaM, graph) is written next to the
assembled files by specfirst.machine.build and is not listed here.
"""

from __future__ import annotations

import json
import posixpath
import re
import shutil
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml

from specfirst import kitdesign, outputid
from specfirst import sources as pinned
from specfirst.machine.canonical import sha256_bytes, sha256_file
from specfirst.paths import build_dir, cache_dir

FORMAT = 0
# PLAN.md section 6.1; D: a reproduction kit, public SDTM and a public reference ADaM made
# from it by another method, without documents (real-6, ADR-042).
TIERS = ("A", "B", "C", "D")
# The parts of an assembled kit that only the manifest may fill.
PINNED_AREAS = ("inputs", "gold/spec", "gold/reference", "gold/claims")
# The review lines of a kit's records (ADR-030, "What does not change"): one log a kit,
# beside its decision records, named by `build.reviews` (BACKLOG i35.kit-review-lines,
# ADR-051, decision 2); specfirst.edit.loop reads it under the same name.
REVIEW_LOG = "reviews.log.jsonl"

_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
# A source's pin: a git commit (40 hex digits), or the pin of a source of zips, the
# SHA-256 of its zips (64; specfirst.sources.zips_pin, ADR-047).
_COMMIT = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
# A version of the standard (ADR-020): catalog@<n> or <house>@<n>.
_LABEL = re.compile(r"^[a-z][a-z0-9-]*@[1-9][0-9]*$")
_PLAIN = re.compile(r"^[A-Za-z0-9_./-]+$")


class KitError(ValueError):
    """The kit manifest is not usable."""


@dataclass(frozen=True)
class KitFile:
    path: str  # in the kit, with forward slashes
    source: str  # a source of third_party/sources.yaml
    origin: str  # path in that source ("from" in the manifest)
    sha256: str


@dataclass(frozen=True)
class Document:
    id: str  # the <id> of doc:<id>#<anchor>
    file: str
    cited_as: tuple[str, ...]  # the names other projects use for it in their citations
    # "sponsor": a sponsor's program of a release whose terms for reuse are unclear; a
    # record quotes only names from it (ADR-047, decision 6; specfirst.reproduce).
    kind: str = ""


# The kinds of a document of a kit ("" is a document whose words a record may quote).
DOCUMENT_KINDS = ("", "sponsor")


@dataclass(frozen=True)
class CsrTable:
    """A table of a CSR that is the reference of a grid (ADR-012, decision 3; ADR-015)."""

    file: str  # the CSR: a pinned file of the kit
    page: int  # its page, counted from 1
    table: str  # its number, as the page prints it after "Table "
    # What made the reference, where the reference says it (issue #39, item 4; ADR-032,
    # decision 8): the engine ("SAS") and its release ("not stated"). None: not known.
    engine: str | None = None
    release: str | None = None
    # A table over pages (ADR-044, decision 2): its last page, `page` its first; None: a
    # table of one page. The reading of its pages (decision 3), as sorted pairs of an
    # option and its value (a list as a tuple): None when none is named, () for
    # `reading: {}`, a table of one page the wide reader reads without a reading (the
    # amendment of 2026-12-13 (2), item 1).
    last: int | None = None
    reading: tuple[tuple[str, int | tuple[int, ...]], ...] | None = None

    def reading_dict(self) -> dict | None:
        """The reading as kit.yaml names it; None when it names none."""
        if self.reading is None:
            return None
        return {key: list(value) if isinstance(value, tuple) else value
                for key, value in self.reading}


@dataclass(frozen=True)
class ReferenceRecord:
    """What a reference output says, as hashes only (issue #39, item 1; ADR-032, decision
    6): the source pin, the parser that read it, and the parsed grid. Written by
    `specfirst kit lock <kit> --references` (specfirst.machine.references)."""

    output: str
    file: str  # the source: a pinned file of the kit
    sha256: str  # of that file
    page: int  # the page, or the first of a table over pages
    table: str
    parser: str  # the module that parsed the page
    parser_sha256: str  # of its file
    poppler: str  # the version of the pdftotext that read the page
    grid: str  # the SHA-256 of the canonical JSON of the parsed grid
    last: int | None = None  # the last page of a table over pages (ADR-044, decision 2)

    def as_dict(self) -> dict:
        pages = {"page": self.page} if self.last is None else {"pages": [self.page,
                                                                         self.last]}
        return {"output": self.output,
                "source": {"file": self.file, "sha256": self.sha256, **pages,
                           "table": self.table},
                "parser": {"module": self.parser, "sha256": self.parser_sha256,
                           "poppler": self.poppler},
                "grid": self.grid}


@dataclass(frozen=True)
class Display:
    """One output of a reporting event that the kit builds as a grid (PLAN.md section 7.4)."""

    output: str  # the ID of the ARS output
    layout: str  # its layout: a file of our own in the kit folder
    # The CSR table its cells are compared with; None: the formatted values the
    # reporting event embeds are the reference (real-3a).
    reference: CsrTable | None = None
    # The table shell its mock shell is held against: a pinned PDF of the kit
    # (specfirst.machine.shells; the review of real-3a, F1). None: no shell.
    shell: str | None = None
    # Which output this is (issue #38, ADR-033; specfirst.outputid): its table family and
    # its variant key. None: the kit does not say (`family` is left out).
    variant: outputid.Variant | None = None


@dataclass(frozen=True)
class ResultSet:
    """One ARS reporting event of the kit, for the result engines (PLAN.md section 7.1)."""

    id: str
    # The reporting event: a pinned file, whose embedded results are a reference; or a
    # file of our own in the kit folder, written from the documents (ADR-015).
    ars: str
    schema: str | None  # the JSON Schema generated from the ARS model: a pinned file
    subject_key: str  # the column that says which records of two datasets belong together
    binding: dict  # ARS operations bound to the method registry, and method options
    # The outputs that are built as grids. This list is the limit of the display
    # checks: an output that is not listed is not built and not compared.
    displays: tuple[Display, ...] = ()


@dataclass(frozen=True)
class OwnProject:
    """A yamaa project of our own (`build.own_project`, ADR-044 decision 5): its project
    file and the specification files it runs, files of our own under gold/adam/."""

    project: str
    specs: tuple[str, ...]


# The folder of a project of our own in a kit folder (ADR-044, decision 5).
OWN_ADAM = "gold/adam/"


@dataclass(frozen=True)
class Kit:
    id: str
    title: str
    tier: str
    engines: dict[str, str]
    sources: dict[str, str]  # source name -> commit
    project: str  # the yamaa project file
    sdtm: str  # folder of the SDTM datasets
    reference: str  # folder of the reference ADaM datasets
    claims: str | None  # folder of imported claims files, if any
    documents: tuple[Document, ...]
    files: tuple[KitFile, ...]
    trace_gaps: dict[str, str]  # ADaM column ID -> why it has no complete trace
    results: tuple[ResultSet, ...] = ()
    # Our own files in the kit folder: the classified differences from the references. One
    # file, or one per part of a work package (ADR-044, decision 6); every section is read
    # from every file (specfirst.machine.kitexceptions).
    exceptions: tuple[str, ...] = ()
    # Our own files in the kit folder: decision records (PLAN.md section 4.3), one per
    # line: custom decisions the catalog does not hold yet (custom:<slug>, section 10) and,
    # with a `standard`, records of the catalog it names (issue #31, ADR-022).
    decisions: tuple[str, ...] = ()
    # The catalog and house version the kit's catalog records are written over (ADR-022):
    # (catalog label, house label), e.g. ("catalog@2", "open-default@2"), or None.
    standard: tuple[str, str] | None = None
    # Our own file in the kit folder: how the reference takes what a compiled fragment
    # computes, for the check by result (std-2a, ADR-025; specfirst.machine.byresult).
    sockets: str | None = None
    # The version of the catalogue of accepted text differences the kit's texts are
    # compared under (`standard.accepted`, ADR-032): "accepted@1", or None.
    accepted: str | None = None
    # The reference records (the block `references`), and our own files in the kit folder
    # that go with them: the append-only sign-offs and the log of re-pins (issue #39).
    references: tuple[ReferenceRecord, ...] = ()
    signoffs: str | None = None
    reference_log: str | None = None
    # Our own file beside the decision records: the append-only review lines of the kit's
    # records (`build.reviews`, always <the records' folder>/reviews.log.jsonl; ADR-030,
    # ADR-051). None: no person with a role has changed a review state of the kit yet.
    reviews: str | None = None
    # The features of the study's design (issue #38, ADR-033): `design.features` of
    # kit.yaml, a design feature of the catalog -> whether the study has it. A default of
    # the house may depend on them. None: the kit does not state them.
    features: dict[str, bool] | None = None
    # The other keys of the design record of the kit (ADR-030, decision 5): its model,
    # where the documents state it, its planned arms (`specfirst.kitdesign`). None: the kit
    # has no record `design`.
    design: kitdesign.Design | None = None
    # The ADaM datasets compiled from the kit's decision records over its `standard`, in
    # place of a yamaa project (`build.compile`; a reproduction kit, ADR-042). Empty: the
    # kit's ADaM is built by its pinned project.
    compile: tuple[str, ...] = ()
    # The key columns whose values a reproduction kit's report shows by their rank, `S<n>`,
    # never as they are (`build.mask`; a subject identifier of a release with no licence,
    # ADR-047, decision 8).
    mask: tuple[str, ...] = ()
    # The key columns of a dataset of `build.compile` where the reference's records are
    # matched by other columns than specfirst.reproduce.KEYS name (`build.keys`; the
    # sponsor's ADVS of mrna-1273-p201-d57 has no DTYPE and no ATPTN, ADR-047).
    keys: tuple[tuple[str, tuple[str, ...]], ...] = ()
    # A yamaa project of our own, run after `project` on the kit's SDTM and the datasets
    # `project` built (`build.own_project`, ADR-044 decision 5), or None.
    own_project: OwnProject | None = None

    def keys_of(self, dataset: str) -> tuple[str, ...] | None:
        """The key columns `build.keys` names for a dataset; None: the default keys."""
        return dict(self.keys).get(dataset)

    def paths(self) -> set[str]:
        return {entry.path for entry in self.files}

    def own_files(self) -> list[str]:
        """The files of our own that the kit folder holds next to the manifest."""
        layouts = [display.layout for spec in self.results for display in spec.displays]
        events = [spec.ars for spec in self.results if spec.ars not in self.paths()]
        named = [name for name in (*self.exceptions, *self.decisions, self.sockets,
                                   self.signoffs, self.reference_log, self.reviews) if name]
        own = (self.own_project.project, *self.own_project.specs) if self.own_project else ()
        return sorted({*layouts, *events, *named, *own})

    def displays(self) -> dict[str, Display]:
        """Every output the kit builds as a grid, by its ID, in the order of the kit."""
        return {display.output: display for spec in self.results for display in spec.displays}

    def variants(self) -> dict[str, outputid.Variant]:
        """Which output each output is (output ID -> variant), where the kit says."""
        return {name: display.variant for name, display in self.displays().items()
                if display.variant is not None}

    def document(self, cited_as: str) -> Document | None:
        for document in self.documents:
            if cited_as == document.file or cited_as in document.cited_as:
                return document
        return None


def _relative(path: object) -> bool:
    return (
        isinstance(path, str)
        and bool(path)
        and not path.startswith("/")
        and "\\" not in path
        and all(part not in ("", ".", "..") for part in path.split("/"))
    )


def _page_number(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def _first_last(pages: object) -> bool:
    """[first, last]: two page numbers, the last after the first."""
    return isinstance(pages, list) and len(pages) == 2 and all(
        _page_number(page) for page in pages) and pages[1] > pages[0]


def _reference_problem(given: object, seen: set[str]) -> str | None:
    """Why the CSR reference of an output is not one (ADR-012, decision 3; ADR-044,
    decisions 2 and 3); None when it is."""
    shape = ("a reference names the 'csr' (a listed file), its 'page' (or its 'pages', the "
             "first and the last) and its 'table', and may name its 'reading'")
    if not isinstance(given, dict):
        return shape
    keys = set(given) - {"produced_by", "reading"}
    if keys not in ({"csr", "page", "table"}, {"csr", "pages", "table"}) \
            or given.get("csr") not in seen or not isinstance(given.get("table"), str) \
            or not given["table"] or ("page" in given and not _page_number(given["page"])):
        return shape
    if "pages" in given and not _first_last(given["pages"]):
        return shape + "; 'pages' lists the first page and a later last one"
    if "reading" in given:
        from specfirst.machine.csrparse import reading_problems

        if given["reading"] == {} and "pages" in given:
            return "an empty reading over pages: leave it out (pages are read by the wide reader)"
        found = reading_problems(given["reading"])
        if found:
            return "; ".join(found)
    return None


def parse_kit(data: object) -> Kit:
    """Read a manifest. Every problem is reported at once."""
    if not isinstance(data, dict):
        raise KitError("kit.yaml: expected a mapping")
    problems: list[str] = []

    def text(mapping: dict, key: str, where: str) -> str:
        value = mapping.get(key)
        if not isinstance(value, str) or not value.strip():
            problems.append(f"{where}: '{key}' is missing or empty")
            return ""
        return value.strip()

    if data.get("kit") != FORMAT:
        problems.append(f"kit: this code reads manifest format {FORMAT}")
    kit_id = text(data, "id", "kit.yaml")
    if kit_id and not _ID.match(kit_id):
        problems.append(f"id: must match {_ID.pattern}")
    title = text(data, "title", "kit.yaml")
    tier = text(data, "tier", "kit.yaml")
    if tier and tier not in TIERS:
        problems.append(f"tier: must be one of {', '.join(TIERS)} (PLAN.md section 6.1)")

    pins = data.get("pins") if isinstance(data.get("pins"), dict) else {}
    engines = pins.get("engines") if isinstance(pins.get("engines"), dict) else {}
    commits = pins.get("sources") if isinstance(pins.get("sources"), dict) else {}
    if not engines or not all(isinstance(v, str) and v for v in engines.values()):
        problems.append("pins.engines: name each engine with its version as text")
    if not commits:
        problems.append("pins.sources: name each source with its commit")
    for name, commit in commits.items():
        if not isinstance(commit, str) or not _COMMIT.match(commit):
            problems.append(f"pins.sources.{name}: must be a commit (40 lower-case hex "
                            "digits) or the pin of a source of zips (64)")

    build = data.get("build") if isinstance(data.get("build"), dict) else {}
    # Either a pinned yamaa project builds the ADaM, or the kit's decisions are compiled
    # (`compile`: the datasets, ADR-042).
    compiled: tuple[str, ...] = ()
    given_compile = build.get("compile")
    if given_compile is None:
        project = text(build, "project", "build")
    else:
        project = ""
        names = given_compile.get("datasets") if isinstance(given_compile, dict) else None
        if (not isinstance(given_compile, dict) or set(given_compile) != {"datasets"}
                or not isinstance(names, list) or not names
                or not all(isinstance(n, str) and re.match(r"^[A-Z][A-Z0-9]*$", n) for n in names)
                or len(set(names)) != len(names)):
            problems.append("build.compile: names the 'datasets' compiled from the decisions, "
                            "each once, such as [ADSL, ADAE]")
        else:
            compiled = tuple(names)
        if "project" in build:
            problems.append("build: a kit has either a 'project' or 'compile', not both")
        if data.get("standard") is None or build.get("decisions") is None:
            problems.append("build.compile: the decisions are compiled over the kit's "
                            "'standard', so the kit names both")
    sdtm = text(build, "sdtm", "build")
    reference = text(build, "reference", "build")
    mask = build.get("mask", [])
    if (not isinstance(mask, list) or len(set(map(str, mask))) != len(mask)
            or not all(isinstance(n, str) and re.match(r"^[A-Z][A-Z0-9]*$", n) for n in mask)):
        problems.append("build.mask: names key columns, each once, such as [USUBJID]")
        mask = []
    if mask and not compiled:
        problems.append("build.mask: only a reproduction kit (build.compile) masks its keys")
    keys = build.get("keys", {})
    if not isinstance(keys, dict) or not all(
            name in compiled and isinstance(columns, list) and columns
            and len(set(map(str, columns))) == len(columns)
            and all(isinstance(c, str) and re.match(r"^_?[A-Z][A-Z0-9_]*$", c) for c in columns)
            for name, columns in keys.items()):
        problems.append("build.keys: maps a dataset of build.compile to its key columns, "
                        "each once, such as {ADVS: [USUBJID, PARAMCD, VSSEQ]}")
        keys = {}
    claims = build.get("claims")
    if claims is not None and not isinstance(claims, str):
        problems.append("build.claims: must be a folder or left out")
        claims = None

    files: list[KitFile] = []
    seen: set[str] = set()
    for i, entry in enumerate(data.get("files") or []):
        where = f"files[{i}]"
        if not isinstance(entry, dict):
            problems.append(f"{where}: expected a mapping")
            continue
        path = text(entry, "path", where)
        where = f"file '{path}'" if path else where
        source = text(entry, "source", where)
        origin = text(entry, "from", where)
        sha256 = text(entry, "sha256", where)
        if path and not _relative(path):
            problems.append(f"{where}: 'path' must be relative, with forward slashes")
        elif path and not any(path.startswith(area + "/") for area in PINNED_AREAS):
            problems.append(f"{where}: must be under one of {', '.join(PINNED_AREAS)}")
        if origin and not _relative(origin):
            problems.append(f"{where}: 'from' must be relative, with forward slashes")
        if sha256 and not _SHA256.match(sha256):
            problems.append(f"{where}: 'sha256' must be 64 lower-case hex digits")
        if source and source not in commits:
            problems.append(f"{where}: source '{source}' has no commit under pins.sources")
        if path in seen:
            problems.append(f"{where}: listed twice")
        seen.add(path)
        files.append(KitFile(path, source, origin, sha256))
    if not files:
        problems.append("files: the kit lists no file")

    documents: list[Document] = []
    for i, entry in enumerate(data.get("documents") or []):
        where = f"documents[{i}]"
        if not isinstance(entry, dict):
            problems.append(f"{where}: expected a mapping")
            continue
        doc_id = text(entry, "id", where)
        file = text(entry, "file", where)
        cited_as = entry.get("cited_as") or []
        kind = entry.get("kind", "")
        if kind not in DOCUMENT_KINDS[1:]:
            if "kind" in entry:
                problems.append(f"{where}: 'kind' must be one of {', '.join(DOCUMENT_KINDS[1:])}")
            kind = ""
        if doc_id and not _ID.match(doc_id):
            problems.append(f"{where}: 'id' must match {_ID.pattern}")
        if any(doc.id == doc_id for doc in documents):
            problems.append(f"{where}: id '{doc_id}' is used twice")
        if not isinstance(cited_as, list) or not all(isinstance(v, str) for v in cited_as):
            problems.append(f"{where}: 'cited_as' must be a list of names")
            cited_as = []
        if file and file not in seen:
            problems.append(f"{where}: '{file}' is not in the list of files")
        documents.append(Document(doc_id, file, tuple(cited_as), kind))

    if project and project not in seen:
        problems.append(f"build.project: '{project}' is not in the list of files")
    for key, folder in (("sdtm", sdtm), ("reference", reference), ("claims", claims)):
        if folder and not any(path.startswith(folder.rstrip("/") + "/") for path in seen):
            problems.append(f"build.{key}: no listed file is under '{folder}'")
    if sdtm and not sdtm.startswith("inputs/"):
        problems.append("build.sdtm: the SDTM datasets are inputs and belong under inputs/")
    for key, folder in (("reference", reference), ("claims", claims), ("project", project)):
        if folder and not folder.startswith("gold/"):
            problems.append(f"build.{key}: this is gold and belongs under gold/")

    gaps = data.get("trace_gaps") or {}
    if not isinstance(gaps, dict) or not all(
        isinstance(k, str) and isinstance(v, str) and v.strip() for k, v in gaps.items()
    ):
        problems.append("trace_gaps: must map a column ID to the reason, as text")
        gaps = {}

    def own(path: object) -> bool:
        """A file of our own: under gold/, and outside what only the manifest may fill."""
        return (_relative(path) and path.startswith("gold/") and path not in seen
                and not any(path.startswith(area + "/") for area in PINNED_AREAS))

    # A file, or a list of files: one per part of a work package (ADR-044, decision 6).
    given = build.get("exceptions")
    named = [given] if isinstance(given, str) else given if isinstance(given, list) else []
    exceptions: tuple[str, ...] = ()
    if given is not None and (not named or len(set(map(str, named))) != len(named) or not all(
            own(name) for name in named)):
        problems.append("build.exceptions: must be a file of our own under gold/, outside "
                        f"{', '.join(PINNED_AREAS)}, or a list of such files, each once")
    else:
        exceptions = tuple(named)
    # A file, or a list of files (issue #31: the efficacy records and the safety records).
    given = build.get("decisions")
    named = [given] if isinstance(given, str) else given if isinstance(given, list) else []
    decisions: tuple[str, ...] = ()
    if given is not None and (not named or len(set(named)) != len(named) or not all(
            own(name) and name not in exceptions for name in named)):
        problems.append("build.decisions: must be a file of our own under gold/, outside "
                        f"{', '.join(PINNED_AREAS)}, or a list of such files, each once")
    else:
        decisions = tuple(named)
    sockets = build.get("sockets")
    if sockets is not None and (not own(sockets) or sockets in (*exceptions, *decisions)):
        problems.append("build.sockets: must be a file of our own under gold/, outside "
                        f"{', '.join(PINNED_AREAS)}")
        sockets = None
    signoffs, reference_log = build.get("signoffs"), build.get("reference_log")
    taken = [*exceptions, *decisions, sockets]
    for key, name in (("signoffs", signoffs), ("reference_log", reference_log)):
        if name is not None and (not own(name) or name in taken or not str(name).endswith(
                ".jsonl")):
            problems.append(f"build.{key}: must be a .jsonl file of our own under gold/, "
                            f"outside {', '.join(PINNED_AREAS)}")
        taken.append(name)
    # The review log: beside the decision records, under its one name (ADR-030, ADR-051).
    reviews = build.get("reviews")
    folders = {posixpath.dirname(name) for name in decisions}
    if reviews is not None and (
            not own(reviews) or reviews in taken or not decisions or len(folders) != 1
            or reviews != posixpath.join(folders.pop(), REVIEW_LOG)):
        problems.append(f"build.reviews: the review log of the kit's records is a file of our "
                        f"own named {REVIEW_LOG} in the folder of its decision records "
                        "(build.decisions, one folder), and goes with them")
        reviews = None
    own_project = _own_project(build, own, taken, compiled, problems)
    standard, accepted = None, None
    pair = data.get("standard")
    if pair is not None:
        if (not isinstance(pair, dict) or set(pair) - {"accepted"} != {"catalog", "house"}
                or not all(isinstance(v, str) and _LABEL.match(v) for v in pair.values())
                or not pair["catalog"].startswith("catalog@")
                or not pair.get("accepted", "accepted@1").startswith("accepted@")):
            problems.append("standard: names the 'catalog' and the 'house' by their labels, "
                            "such as catalog@2 and open-default@2, and may name the "
                            "catalogue of accepted differences, 'accepted', such as "
                            "accepted@1")
        else:
            standard = (pair["catalog"], pair["house"])
            accepted = pair.get("accepted")

    result_sets: list[ResultSet] = []
    for i, entry in enumerate(data.get("results") or []):
        where = f"results[{i}]"
        if not isinstance(entry, dict):
            problems.append(f"{where}: expected a mapping")
            continue
        unknown = sorted(set(entry) - {"id", "ars", "schema", "subject_key", "binding",
                                       "outputs"})
        if unknown:
            problems.append(f"{where}: unknown key {', '.join(unknown)}")
        displays: list[Display] = []
        for item in entry.get("outputs") or []:
            if not isinstance(item, dict) or set(item) - {
                    "reference", "shell", "family", "variant"} != {
                    "id", "layout"} or not isinstance(item["id"], str) or not item["id"]:
                problems.append(f"{where}: an output needs exactly its 'id' and its 'layout', "
                                "and may name its 'reference', its 'shell', its 'family' and "
                                "its 'variant'")
                continue
            variant = None
            if "family" in item or "variant" in item:
                try:
                    variant = outputid.variant(item.get("family"), item.get("variant"))
                except outputid.IdentityError as error:
                    problems.append(f"{where}, output '{item['id']}': {error}")
            shell = item.get("shell")
            if shell is not None and (shell not in seen or not str(shell).endswith(".pdf")):
                problems.append(f"{where}, output '{item['id']}': its shell must be a listed "
                                "file, a PDF")
                shell = None
            if not own(item["layout"]) or item["layout"] in (*exceptions, *decisions, sockets):
                problems.append(f"{where}, output '{item['id']}': the layout must be a file of "
                                f"our own under gold/, outside {', '.join(PINNED_AREAS)}")
                continue
            if any(known.output == item["id"] for known in displays):
                problems.append(f"{where}: output '{item['id']}' is listed twice")
            csr_table = None
            given = item.get("reference")
            if given is not None:
                made_by = given.get("produced_by") if isinstance(given, dict) else None
                shape = _reference_problem(given, seen)
                if shape:
                    problems.append(f"{where}, output '{item['id']}': {shape}")
                elif made_by is not None and (
                        not isinstance(made_by, dict) or set(made_by) != {"engine", "release"}
                        or not all(isinstance(v, str) and v.strip() for v in made_by.values())):
                    problems.append(f"{where}, output '{item['id']}': 'produced_by' names the "
                                    "'engine' and its 'release', each as text")
                else:
                    pages = given.get("pages") or [given["page"], None]
                    csr_table = CsrTable(
                        given["csr"], pages[0], given["table"],
                        *((made_by["engine"], made_by["release"]) if made_by else (None, None)),
                        last=pages[1], reading=None if "reading" not in given else tuple(
                            sorted((key, tuple(value) if isinstance(value, list) else value)
                                   for key, value in given["reading"].items())))
            displays.append(Display(item["id"], item["layout"], csr_table, shell, variant))
        set_id = text(entry, "id", where)
        ars_file = text(entry, "ars", where)
        schema = entry.get("schema")
        subject_key = entry.get("subject_key", "USUBJID")
        binding = entry.get("binding") or {}
        if set_id and not _ID.match(set_id):
            problems.append(f"{where}: 'id' must match {_ID.pattern}")
        if any(known.id == set_id for known in result_sets):
            problems.append(f"{where}: id '{set_id}' is used twice")
        if ars_file and ars_file not in seen and (
                not own(ars_file) or ars_file in (*exceptions, *decisions, sockets)):
            problems.append(f"{where}: ars '{ars_file}' is neither in the list of files nor a "
                            f"file of our own under gold/, outside {', '.join(PINNED_AREAS)}")
        if schema is not None and schema not in seen:
            problems.append(f"{where}: schema '{schema}' is not in the list of files")
        if not isinstance(subject_key, str) or not subject_key:
            problems.append(f"{where}: 'subject_key' must name a column")
        if not isinstance(binding, dict) or set(binding) - {"operations", "options"} or not all(
                isinstance(part, dict) for part in binding.values()):
            problems.append(f"{where}: 'binding' may hold 'operations' and 'options', each a "
                            "mapping")
            binding = {}
        result_sets.append(ResultSet(set_id, ars_file, schema, str(subject_key), binding,
                                     tuple(displays)))
    layouts = [display.layout for spec in result_sets for display in spec.displays]
    if len(set(layouts)) != len(layouts):
        problems.append("results: two outputs name the same layout file")
    if set(layouts) & {spec.ars for spec in result_sets}:
        problems.append("results: a layout file is also a reporting event")
    # Which output each output is (issue #38, ADR-033): every output says, or none does,
    # and no two are the same output.
    every = [display for spec in result_sets for display in spec.displays]
    for name in sorted({display.output for display in every}):
        if sum(1 for display in every if display.output == name) > 1:
            # An output ID names one output of the kit: a cut, a score and a reference
            # pair outputs by it.
            problems.append(f"results: output '{name}' is listed twice (by two reporting "
                            "events, or twice by one)")
    named = {display.output: display.variant for display in every
             if display.variant is not None}
    unnamed = sorted({display.output for display in every} - set(named))
    if named and unnamed:
        problems.append("results: every output names its 'family', or none does: "
                        f"{', '.join(unnamed)} names none")
    problems += [f"results: {problem}" for problem in outputid.identity_problems(named)]

    if "features" in data:
        problems.append("features: the features of the design stand under design.features "
                        "(ADR-033, decision 3)")
    design = data.get("design")
    if design is not None and not isinstance(design, dict):
        problems.append("design: must be a mapping (the design record of the kit)")
        design = None
    features = (design or {}).get("features")
    if features is not None and (not isinstance(features, dict) or not features or not all(
            isinstance(name, str) and isinstance(value, bool)
            for name, value in features.items())):
        problems.append("design.features: must map each design feature of the study to "
                        "true or false")
        features = None
    stated_design = None
    if design is not None:
        stated_design, found = kitdesign.parse(design, {doc.id for doc in documents},
                                               features)
        problems += found

    references: list[ReferenceRecord] = []
    with_reference = {display.output: display.reference for spec in result_sets
                      for display in spec.displays if display.reference is not None}
    listed = data.get("references")
    if listed is not None and not isinstance(listed, list):
        problems.append("references: expected a list of reference records")
        listed = []
    for i, entry in enumerate(listed or []):
        where = f"references[{i}]"
        source = entry.get("source") if isinstance(entry, dict) else None
        parser = entry.get("parser") if isinstance(entry, dict) else None
        if not isinstance(entry, dict) or set(entry) != {"output", "source", "parser", "grid"} \
                or not isinstance(source, dict) or set(source) not in (
                    {"file", "sha256", "page", "table"}, {"file", "sha256", "pages", "table"}) \
                or not isinstance(parser, dict) or set(parser) != {"module", "sha256",
                                                                   "poppler"} \
                or not all(isinstance(value, str) and _SHA256.match(value) for value in
                           (source["sha256"], parser["sha256"], entry["grid"])) \
                or not all(isinstance(value, str) and value for value in
                           (entry["output"], source["file"], source["table"],
                            parser["module"], parser["poppler"])) \
                or not (_page_number(source["page"]) if "page" in source
                        else _first_last(source["pages"])):
            problems.append(f"{where}: a reference record has exactly output, source (file, "
                            "sha256, page or pages, table), parser (module, sha256, poppler) "
                            "and grid; `specfirst kit lock <kit> --references` writes it")
            continue
        if entry["output"] not in with_reference:
            problems.append(f"{where}: '{entry['output']}' is no output with a reference")
        if any(known.output == entry["output"] for known in references):
            problems.append(f"{where}: output '{entry['output']}' has two records")
        pages = source.get("pages") or [source["page"], None]
        references.append(ReferenceRecord(
            entry["output"], source["file"], source["sha256"], pages[0], source["table"],
            parser["module"], parser["sha256"], parser["poppler"], entry["grid"], pages[1]))
    if (signoffs or reference_log) and not with_reference:
        problems.append("build: sign-offs and a reference log go with outputs that have a "
                        "reference")

    if own_project is not None:
        others = {item.layout for spec in result_sets for item in spec.displays} | {
            spec.ars for spec in result_sets}
        if others & {own_project.project, *own_project.specs}:
            problems.append("build.own_project: a file of the project is also a layout or a "
                            "reporting event of the kit")
    if problems:
        raise KitError("; ".join(problems))
    return Kit(
        id=kit_id, title=title, tier=tier,
        engines={str(k): str(v) for k, v in engines.items()},
        sources={str(k): str(v) for k, v in commits.items()},
        project=project, sdtm=sdtm.rstrip("/"), reference=reference.rstrip("/"),
        claims=claims.rstrip("/") if claims else None,
        documents=tuple(documents), files=tuple(files), trace_gaps=dict(gaps),
        results=tuple(result_sets), exceptions=exceptions, decisions=decisions,
        standard=standard, sockets=sockets, accepted=accepted,
        references=tuple(references), signoffs=signoffs, reference_log=reference_log,
        reviews=reviews,
        compile=compiled, mask=tuple(mask),
        keys=tuple(sorted((name, tuple(columns)) for name, columns in keys.items())),
        features=None if features is None else dict(sorted(features.items())),
        own_project=own_project,
        design=stated_design,
    )


def _own_project(build: dict, own, taken: list, compiled: tuple[str, ...],
                 problems: list[str]) -> OwnProject | None:
    """`build.own_project` (ADR-044, decision 5): `project`, the project file, and `specs`,
    the specification files it runs, each a .yaml file of our own under gold/adam/, each
    once; only beside a pinned project (not `compile`)."""
    given = build.get("own_project")
    if given is None:
        return None
    specs = given.get("specs") if isinstance(given, dict) else None
    names = [given.get("project"), *specs] if isinstance(specs, list) and specs else []

    def ours(name: object) -> bool:
        return (own(name) and name.startswith(OWN_ADAM) and name.endswith(".yaml")
                and name not in taken)

    if (not isinstance(given, dict) or set(given) != {"project", "specs"} or not names
            or len(set(map(str, names))) != len(names) or not all(ours(n) for n in names)):
        problems.append(f"build.own_project: names the 'project' file and its 'specs', each a "
                        f".yaml file of our own under {OWN_ADAM}, each once, such as "
                        f"{{project: {OWN_ADAM}project.yaml, specs: [{OWN_ADAM}adcm.yaml]}}")
        return None
    if compiled:
        problems.append("build.own_project: runs after the kit's pinned project; a kit that "
                        "compiles its datasets (build.compile) has none")
        return None
    return OwnProject(names[0], tuple(names[1:]))


def cut(kit: Kit, outputs: list[str]) -> list[Display]:
    """The outputs a task cut from a kit takes, in the order of the kit (issue #38,
    ADR-033). Raises `KitError` for an output the kit does not have, for a kit that does
    not say which output each of its outputs is, and for a cut that takes some components
    of a table and not all: the components of a delivered table travel together."""
    displays = kit.displays()
    variants = kit.variants()
    if not outputs:
        raise KitError(f"kit {kit.id}: name the outputs the cut takes (--outputs ID...)")
    unknown = sorted(set(outputs) - set(displays))
    if unknown:
        raise KitError(f"kit {kit.id}: the kit has no output {', '.join(unknown)}")
    if len(variants) < len(displays):
        raise KitError(f"kit {kit.id}: its outputs name no 'family': a cut cannot tell the "
                       "components of a table from its other outputs")
    problems = outputid.cut_problems(variants, outputs)
    if problems:
        raise KitError(f"kit {kit.id}: " + "; ".join(problems))
    return [display for name, display in displays.items() if name in set(outputs)]


def manifest_path(root: Path, kit_id: str) -> Path:
    return root / "kits" / kit_id / "kit.yaml"


def load_kit(root: Path, kit_id: str) -> Kit:
    path = manifest_path(root, kit_id)
    if not path.is_file():
        raise KitError(f"no kit '{kit_id}': {path} does not exist")
    with open(path, encoding="ascii") as handle:
        kit = parse_kit(yaml.safe_load(handle))
    if kit.id != kit_id:
        raise KitError(f"{path}: the manifest names kit '{kit.id}'")
    return kit


def assembled_dir(root: Path, kit_id: str) -> Path:
    return build_dir(root) / "kits" / kit_id


def pin_problems(kit: Kit, manifest: pinned.Manifest) -> list[str]:
    """Why the kit's pins are not those of third_party/sources.yaml."""
    problems = []
    for name, commit in sorted(kit.sources.items()):
        try:
            expected = manifest.source(name).commit
        except KeyError:
            problems.append(f"source '{name}' is not in third_party/sources.yaml")
            continue
        if commit != expected:
            problems.append(f"source '{name}': kit pins {commit}, sources.yaml pins {expected}")
    return problems


def _pinned_files(dest: Path) -> set[str]:
    found: set[str] = set()
    for area in PINNED_AREAS:
        folder = dest / area
        if folder.is_dir():
            found |= {p.relative_to(dest).as_posix() for p in folder.rglob("*") if p.is_file()}
    return found


def verify_assembled(kit: Kit, dest: Path) -> list[str]:
    """Why the folder is not the kit the manifest describes."""
    problems = []
    for entry in kit.files:
        target = dest / entry.path
        if not target.is_file():
            problems.append(f"{entry.path}: missing")
        elif sha256_file(target) != entry.sha256:
            problems.append(f"{entry.path}: SHA-256 is not the pinned one")
    for stray in sorted(_pinned_files(dest) - kit.paths()):
        problems.append(f"{stray}: not in the manifest")
    return problems


def assemble(root: Path, kit: Kit, dest: Path | None = None) -> list[str]:
    """Copy the kit's files from the fetch cache, checking every hash.

    Returns the problems found; an empty list means dest now holds exactly
    the pinned files in its pinned areas.
    """
    dest = dest or assembled_dir(root, kit.id)
    cache = cache_dir(root)
    problems = pin_problems(kit, pinned.load_manifest(pinned.manifest_path(root)))
    for entry in kit.files:
        origin = cache / entry.source / entry.origin
        target = dest / entry.path
        if not origin.is_file():
            problems.append(
                f"{entry.path}: {entry.source}:{entry.origin} is not in the fetch cache"
            )
            continue
        if sha256_file(origin) != entry.sha256:
            problems.append(
                f"{entry.path}: {entry.source}:{entry.origin} does not have the pinned SHA-256"
            )
            continue
        if not target.is_file() or sha256_file(target) != entry.sha256:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origin, target)
    if problems:
        return problems
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(manifest_path(root, kit.id), dest / "kit.yaml")
    for name in kit.own_files():  # our own files of the kit folder, kept next to the manifest
        own = manifest_path(root, kit.id).parent / name
        if not own.is_file():
            return [f"{name}: named by the manifest, but not in kits/{kit.id}/"]
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(own, dest / name)
    return verify_assembled(kit, dest)


# kits/<name>/ is a kit folder, but kits/seeds/: the encrypted seeds of the exam
# (issue #57, specfirst.exam.seeds). No kit has this name.
SEEDS_FOLDER = "seeds"

# Formats of study data and study documents. A kit of real data or real
# documents (tiers B, C and D) keeps them in the fetch cache, never in git.
DATA_SUFFIXES = frozenset({
    ".parquet", ".xpt", ".sas7bdat", ".csv", ".tsv", ".rds", ".rda", ".feather", ".arrow",
    ".pdf", ".rtf", ".doc", ".docx", ".xls", ".xlsx",
})


# An XML document whose root element is ODM, with or without a namespace
# prefix: after an optional declaration, comments, processing instructions and
# a document type.
_ODM_ROOT = re.compile(
    r"\A\s*(?:(?:<\?.*?\?>|<!--.*?-->|<!DOCTYPE[^>\[]*(?:\[.*?\])?[^>]*>)\s*)*"
    r"<(?:[A-Za-z_][\w.-]*:)?ODM[\s/>]",
    re.DOTALL,
)


def is_odm(data: bytes) -> bool:
    """Whether the bytes are a Define-XML or other ODM file, in UTF-8 or UTF-16.

    Decided by the root element, not by the name of the file or by where in
    the file the element starts.
    """
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        encodings = ("utf-16",)
    elif b"\x00" in data[:64]:
        encodings = ("utf-16-le", "utf-16-be")
    else:
        encodings = ("utf-8-sig",)
    return any(_ODM_ROOT.match(data.decode(encoding, errors="replace")) for encoding in encodings)


def pinned_hashes(root: Path) -> dict[str, str]:
    """SHA-256 -> name, for every file a kit manifest or sources.yaml pins."""
    found: dict[str, str] = {}
    try:
        manifest = pinned.load_manifest(pinned.manifest_path(root))
        found.update({pin.sha256: f"{pin.source}:{pin.path}" for pin in manifest.files})
    except (OSError, ValueError, yaml.YAMLError):
        pass
    for path in sorted((root / "kits").glob("*/kit.yaml")):
        try:
            with open(path, encoding="ascii") as handle:
                kit = parse_kit(yaml.safe_load(handle))
        except (OSError, ValueError, yaml.YAMLError):
            continue
        if kit.tier != "A":
            found.update({entry.sha256: f"{entry.path} of kit {kit.id}" for entry in kit.files})
    return found


def tracked_data_problems(root: Path, names: list[str]) -> list[str]:
    """Why the maintained files `names` break rule 4 of PLAN.md section 2.1 (E20).

    Three checks. A kit folder of tier B, C or D may hold kit.yaml and README.md
    only (a generated kit, tier A, may hold its small fixtures). Outside
    such a folder, no file may have the suffix of a data or document format,
    be a Define-XML or other ODM file (an XML document with the root element
    ODM, in UTF-8 or UTF-16, under any name), or be byte for byte a file that
    a kit of tier B, C or D or third_party/sources.yaml pins. A folder whose
    manifest says tier A is spared the suffixes only: its fixtures are data
    of our own, and the tier is what its own manifest says (issue #55). A
    study document retyped or converted to another format is beyond these
    checks, and so is an ODM file in another encoding or compressed.
    """
    problems = []
    tiers: dict[str, str] = {}
    own: dict[str, set[str]] = {}  # what a kit folder of tier B, C or D may hold
    pinned_files = pinned_hashes(root)
    for name in names:
        parts = name.split("/")
        tier = None
        # kits/seeds/ is no kit: it holds the encrypted seeds of the exam (issue #57).
        if parts[0] == "kits" and len(parts) >= 3 and parts[1] != SEEDS_FOLDER:
            kit_id = parts[1]
            if kit_id not in tiers:
                own[kit_id] = {"kit.yaml", "README.md"}
                try:
                    kit = load_kit(root, kit_id)
                    tiers[kit_id] = kit.tier
                    own[kit_id] |= set(kit.own_files())
                except (KitError, OSError, yaml.YAMLError) as error:
                    tiers[kit_id] = "?"
                    problems.append(f"kits/{kit_id}: no usable kit.yaml ({error})")
            tier = tiers[kit_id]
            if tier != "A" and "/".join(parts[2:]) not in own[kit_id]:
                problems.append(f"{name}: a tier {tier} kit folder holds kit.yaml, README.md "
                                "and the files of our own its manifest names (the exceptions, "
                                "the layouts), nothing else")
                continue
        path = root / name
        if tier != "A" and path.suffix.lower() in DATA_SUFFIXES:
            problems.append(f"{name}: study data or a study document in git")
        elif path.is_file():
            data = path.read_bytes()
            if is_odm(data):
                problems.append(f"{name}: a Define-XML or other ODM file in git")
            elif (same := pinned_files.get(sha256_bytes(data))) is not None:
                problems.append(f"{name}: byte for byte {same}, which stays in the fetch cache")
    return problems


def _scalar(value: str) -> str:
    return value if _PLAIN.match(value) else json.dumps(value)


def files_block(entries: list[KitFile]) -> str:
    lines = ["files:"]
    for entry in sorted(entries, key=lambda e: e.path):
        lines += [
            f"  - path: {_scalar(entry.path)}",
            f"    source: {_scalar(entry.source)}",
            f"    from: {_scalar(entry.origin)}",
            f"    sha256: {entry.sha256}",
        ]
    return "\n".join(lines) + "\n"


def lock(root: Path, kit_id: str) -> list[str]:
    """Rewrite the SHA-256 of every listed file from the fetch cache.

    `files:` must be the last key of kit.yaml: everything before it is kept
    as written. Returns the paths whose hash changed.
    """
    path = manifest_path(root, kit_id)
    text = path.read_text(encoding="ascii")
    marker = "\nfiles:\n"
    if marker not in text:
        raise KitError(f"{path}: no 'files:' key")
    head = text[: text.index(marker) + 1]
    data = yaml.safe_load(text)
    cache = cache_dir(root)
    entries, changed = [], []
    for entry in data.get("files") or []:
        origin = cache / entry["source"] / entry["from"]
        if not origin.is_file():
            raise KitError(
                f"{entry['path']}: {entry['source']}:{entry['from']} is not in the fetch cache"
            )
        digest = sha256_file(origin)
        if digest != entry.get("sha256"):
            changed.append(entry["path"])
        entries.append(KitFile(entry["path"], entry["source"], entry["from"], digest))
    path.write_text(head + files_block(entries), encoding="ascii", newline="\n")
    parse_kit(yaml.safe_load(path.read_text(encoding="ascii")))
    return changed


def run_cut(root: Path, kit_id: str, outputs: list[str],
            out: Callable[[str], None] = print) -> int:
    """`specfirst kit cut <id> --outputs ID...`: the outputs a task cut from the kit takes,
    each with its variant ID, or why the cut is refused (issue #38, ADR-033)."""
    try:
        kit = load_kit(root, kit_id)
        taken = cut(kit, outputs)
    except KitError as error:
        out(f"kit {kit_id}: cut refused: {str(error).removeprefix(f'kit {kit_id}: ')}")
        return 1
    for display in taken:
        out(f"kit {kit_id}: {display.output} = {display.variant.id}")
    out(f"kit {kit_id}: the cut takes {len(taken)} of {len(kit.displays())} outputs, every "
        "component of each table it takes")
    return 0


def run_assemble(root: Path, kit_id: str, out: Callable[[str], None] = print) -> int:
    """`specfirst kit assemble <id>`."""
    try:
        kit = load_kit(root, kit_id)
    except KitError as error:
        out(f"kit {kit_id}: {error}")
        return 1
    dest = assembled_dir(root, kit_id)
    problems = assemble(root, kit, dest)
    for problem in problems:
        out(f"kit {kit_id}: {problem}")
    if problems:
        out(f"kit {kit_id}: NOT assembled ({len(problems)} problems)")
        return 1
    inputs = sum(1 for entry in kit.files if entry.path.startswith("inputs/"))
    out(f"kit {kit_id}: {len(kit.files)} files match their pinned SHA-256 "
        f"({inputs} inputs, {len(kit.files) - inputs} gold) in {dest}")
    return 0
