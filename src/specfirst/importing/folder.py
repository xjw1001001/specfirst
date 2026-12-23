"""`specfirst kit import DIR --out KIT`: a folder with a study's documents and SDTM becomes
a kit outside every checkout (ADR-052).

    KIT/
      kit.yaml                  as a generated kit's, tier E, split `imported`; the key
                                `imported` names every source file with its SHA-256 and
                                every file that was not taken
      README.md                 the same for a person, with the open points of the draft
      inputs/docs/              protocol.md, sap.md: anchored text (`text`)
      inputs/house/             the house standard, as a kit ships it
      inputs/data/sdtm/         one Parquet file per domain (`tables`)
      design/draft.yaml         the draft design (`draft`); no reader gets it
      gold/                     empty: no decision, no answer

Nothing is sent anywhere. The screen holds file names, counts, names of domains and
variables, and reasons in words of our own: no value of the data, no sentence of a
document. Everything is read and checked before the first file is written, and written into
a folder beside KIT that is renamed at the end: a failure leaves nothing. The kit holds no
time and no path of DIR: the same files give the same bytes.
"""

from __future__ import annotations

import contextlib
import os
import re
import shutil
import tempfile
from collections.abc import Iterator
from dataclasses import asdict
from pathlib import Path

import yaml

from specfirst import importing
from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, scopes
from specfirst.gen import gold as kitgold
from specfirst.gen import kits as genkits
from specfirst.harness import task as tasks
from specfirst.importing import draft, tables, text
from specfirst.machine.canonical import sha256_file, write_parquet

DOCUMENTS = ("protocol", "sap")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,62}\Z")  # of the kit: it is its ID
OUTPUT = "Out_AESUM"  # the one output of the slice, as a generated kit names it
STAGING = ".specfirst-import-"
USAGE, REFUSED = 2, 1
SHOWN = 20  # the files not taken that the screen names
OTHER = ("a file that is no part of the study's SDTM or documents: take it out of the folder")


class _Study:
    """What was read of a folder, before anything is written."""

    def __init__(self) -> None:
        self.documents: dict[str, tuple[str, text.Document]] = {}
        self.sdtm: dict[str, tuple[str, tables.Table]] = {}
        self.hashes: dict[str, str] = {}
        self.not_taken: list[tuple[str, str]] = []
        self.problems: list[str] = []
        self.failed: set[str] = set()  # the names of the datasets that a problem names


def run(root: Path, source: Path, out: Path, docs: dict[str, str], say=print) -> int:
    """The command: 0 when KIT was written, 1 for a study that is refused, 2 for a wrong
    use. `docs`: document ID -> a file of the folder, for one of another name."""
    wrong = _wrong_use(source, out, docs)
    if wrong:
        say(f"kit import: {wrong}")
        return USAGE
    out = out.resolve()
    try:
        study = _read(source.resolve(), docs)
        if study.problems:
            for problem in study.problems:
                say(f"refused: {_shown(problem)}")
            say(f"kit import: {len(study.problems)} problems; nothing was written ({OTHER})")
            return REFUSED
        with staged(out) as made:
            drafted = _write(root, study, made)
            if importing.changed(made):
                raise OSError("a file does not read back as it was written")
    except Exception as error:  # noqa: BLE001 - its text may hold a value: the kind alone
        say(f"kit import: stopped by {type(error).__name__} at {where(error)}; nothing was "
            "written")
        return REFUSED
    for line in _lines(study, drafted, out):
        say(line)
    return 0


def _shown(line: str) -> str:
    return line.encode("ascii", "backslashreplace").decode("ascii")


@contextlib.contextmanager
def staged(out: Path) -> Iterator[Path]:
    """A new folder beside `out` that becomes `out` at the end of the block; a block that
    raises leaves nothing."""
    out = out.resolve()
    staging = Path(tempfile.mkdtemp(prefix=STAGING, dir=out.parent))
    try:
        made = staging / out.name
        made.mkdir()
        yield made
        if os.path.lexists(out):
            raise FileExistsError(out.name)
        made.rename(out)
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def where(error: BaseException) -> str:
    """The last place in specfirst's own code that an exception passed."""
    place, trace = "an unknown place", error.__traceback__
    while trace is not None:
        path = Path(trace.tb_frame.f_code.co_filename)
        if "specfirst" in path.parts:
            place = f"{path.name}:{trace.tb_lineno}"
        trace = trace.tb_next
    return place


def _wrong_use(source: Path, out: Path, docs: dict[str, str]) -> str | None:
    unknown = sorted(set(docs) - set(DOCUMENTS))
    if unknown:
        return f"--doc takes {' and '.join(DOCUMENTS)}, not '{unknown[0]}'"
    if not source.is_dir():
        return f"no folder {source}"
    problem = out_problem("--out", out, source, "the study's folder")
    if problem is None and not NAME.match(out.name):
        return ("the name of the --out folder is the ID of the kit: letters, digits, `.`, `_` "
                "and `-`, 63 at most")
    return problem


def out_problem(option: str, out: Path, source: Path, what: str) -> str | None:
    """Why a new folder of a study cannot be written at `out`: `source`, the folder it is
    made from, called `what` in the message."""
    home = tasks.inside_checkout(out)
    if home is not None:
        return (f"{option} lies inside the git work tree {home}: a study may be confidential, "
                "and what is made of it lies outside every checkout")
    if out.resolve().is_relative_to(source.resolve()):
        return f"{option} lies inside {what}"
    if os.path.lexists(out):
        return f"{out} exists: it is not replaced; name a new folder"
    if not out.resolve().parent.is_dir():
        return f"no folder {out.resolve().parent} to write into"
    return None


# ---- reading -------------------------------------------------------------------------------


def _files(source: Path) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """The files below a folder, by name; what is no plain file; and the folders that could
    not be read. No link is followed."""
    found, others, unread = [], [], []

    def failed(error: OSError) -> None:
        unread.append(Path(str(error.filename)).relative_to(source).as_posix())
    for folder, below, names in os.walk(source, onerror=failed, followlinks=False):
        here = Path(folder)
        for name in sorted(below):
            if (here / name).is_symlink():
                others.append(((here / name).relative_to(source).as_posix(), "a link"))
        for name in names:
            path = here / name
            relative = path.relative_to(source).as_posix()
            if path.is_symlink() or not path.is_file():
                others.append((relative, "a link, or no plain file"))
            else:
                found.append(relative)
    return sorted(found), sorted(others), sorted(unread)


def _read(source: Path, docs: dict[str, str]) -> _Study:
    """Read a folder. Every problem of it is listed, not only the first."""
    study = _Study()
    files, study.not_taken, unread = _files(source)
    study.problems += [f"{name}: not read: no right to open this folder" for name in unread]
    named: dict[str, list[str]] = {ident: [Path(name).as_posix()]
                                   for ident, name in docs.items()}
    for ident, [name] in sorted(named.items()):
        if name not in files:
            study.problems.append(f"{name}: --doc {ident} names a file that the folder does not "
                                  "have")
    given = {name for names in named.values() for name in names}
    for name in files:
        path = Path(name)
        ident = path.stem.lower()
        if name in given or path.suffix.lower() in tables.READERS:
            continue
        if ident in DOCUMENTS and ident not in docs \
                and path.suffix.lower() in text.SUFFIXES + text.WORD:
            named.setdefault(ident, []).append(name)
        elif ident in docs:
            study.not_taken.append((name, f"the {ident} is {docs[ident]} (--doc)"))
        else:
            study.not_taken.append((name, "neither a dataset nor `protocol` or `sap` (another "
                                    "name: --doc)"))
    _read_documents(source, study, {ident: [n for n in names if n in files]
                                    for ident, names in named.items()})
    _read_sdtm(source, study, [name for name in files if name not in given
                               and Path(name).suffix.lower() in tables.READERS])
    if not named:
        study.problems.append("the folder has no document: name the files protocol.* and sap.* "
                              "or give --doc sap=FILE")
    if "dm" not in study.sdtm and "dm" not in study.failed:
        study.problems.append("the folder has no DM: no dataset of subjects can be built")
    held = {domain: table.data for domain, (_, table) in study.sdtm.items()}
    study.problems += [f"{study.sdtm[domain][0]}: {why}"
                       for domain, why in draft.wrong_types(held)]
    if "dm" in held and not held["dm"].num_rows:
        study.problems.append(f"{study.sdtm['dm'][0]}: no rows: the study has no subjects")
    study.not_taken.sort()
    return study


def _read_documents(source: Path, study: _Study, named: dict[str, list[str]]) -> None:
    for ident, names in sorted(named.items()):
        if len(names) > 1:
            study.problems.append(f"{', '.join(sorted(names))}: {len(names)} files of one "
                                  f"document (the {ident}): name one with --doc")
            continue
        for name in names:
            try:
                study.documents[ident] = (name, text.read(source / name))
                study.hashes[name] = sha256_file(source / name)
            except tables.Refused as error:
                study.problems.append(f"{name}: {error}")


def _read_sdtm(source: Path, study: _Study, names: list[str]) -> None:
    stems: dict[str, list[str]] = {}
    for name in names:
        stem = Path(name).stem.lower()
        if tables.is_adam(stem):
            study.not_taken.append((name, "its name begins with AD, as those of ADaM do: left "
                                    "out by its name alone (if it is SDTM, rename it to its "
                                    "domain)"))
        else:
            stems.setdefault(stem, []).append(name)
    for stem, same in sorted(stems.items()):
        if len(same) > 1:
            study.failed.add(stem)
            study.problems.append(f"{', '.join(sorted(same))}: {len(same)} files of one domain: "
                                  "keep one")
            continue
        [name] = same
        try:
            table = tables.read(source / name)
            domain = tables.domain_of(stem, table.data)
        except tables.NoDataset as error:
            study.not_taken.append((name, str(error)))
            continue
        except tables.Refused as error:
            study.failed.add(stem)
            study.problems.append(f"{name}: {error}")
            continue
        if domain is None:
            study.not_taken.append((name, "no variable DOMAIN or RDOMAIN: not SDTM"))
            continue
        study.sdtm[domain] = (name, table)
        study.hashes[name] = sha256_file(source / name)


# ---- writing -------------------------------------------------------------------------------


def put(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="ascii", newline="\n")


def _yaml(value: object) -> str:
    return yaml.safe_dump(value, sort_keys=False, width=96)


def _write(root: Path, study: _Study, kit: Path) -> dict:
    """The files of the kit, its kit.yaml last. Returns the draft design."""
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    for ident, (_, document) in study.documents.items():
        problems = text.anchor_problems(document.text)
        if problems:  # the rule holds whatever wrote the text
            raise ValueError(f"{ident}: {len(problems)} paragraphs without an anchor")
        put(kit / tasks.DOCUMENTS[ident], document.text)
    kitgold.copy_house(house, kit)
    for domain, (_, table) in study.sdtm.items():
        write_parquet(kit / tasks.SDTM / f"{domain}.parquet", table.data)
    drafted = draft.of({domain: table.data for domain, (_, table) in study.sdtm.items()},
                       sorted(catalog.design_features))
    put(kit / draft.FILE, "# The draft design of an imported study (specfirst.importing.draft): "
         "proposals from\n# its SDTM, none confirmed. No reader gets this file.\n"
         + _yaml(drafted))
    put(kit / kitgold.DECISIONS, "")
    put(kit / "gold" / "oracle.yaml", "answers: []\n")
    imported = _imported(study)
    put(kit / "README.md", _readme(kit.name, imported, study, drafted))
    units = list(scopes.SLICE_UNITS)
    manifest = {
        "kit": genkits.FORMAT,
        "id": kit.name,
        "tier": importing.TIER,
        "slice": genkits.SLICE,
        "split": importing.SPLIT,
        "generator": importing.GENERATOR,
        "catalog": {"name": catalog.name, "version": catalog.version},
        "house": house.label,
        "units": units,
        "datasets": list(kitgold.SLICE_DATASETS),
        "outputs": [{"unit": decisions.OUTPUT_UNIT, "id": OUTPUT}],
        importing.KEY: imported,
        "files": genkits.all_files(kit),
    }
    put(kit / genkits.MANIFEST, "# An imported study (`specfirst kit import`, ADR-052). It may "
         "be confidential: keep it\n# outside every repository.\n" + _yaml(manifest))
    return drafted


def _imported(study: _Study) -> dict:
    sources = []
    for ident, (name, _) in study.documents.items():
        sources.append({"file": name, "sha256": study.hashes[name], "reader": "text",
                        "target": tasks.DOCUMENTS[ident]})
    for domain, (name, table) in study.sdtm.items():
        sources.append({"file": name, "sha256": study.hashes[name], "reader": table.reader,
                        "target": f"{tasks.SDTM}/{domain}.parquet",
                        "rows": table.data.num_rows, "columns": table.data.num_columns})
    documents = []
    for ident, (_, document) in sorted(study.documents.items()):
        told = {key: value for key, value in asdict(document).items()
                if key not in ("text", "not_found", "left_out")}
        documents.append({"document": ident, **told,
                          "headings_not_found": len(document.not_found)})
    return {"format": importing.FORMAT,
            "sources": sorted(sources, key=lambda item: item["file"]), "text": documents,
            "not_taken": [{"file": name, "reason": why} for name, why in study.not_taken],
            "design": draft.FILE}


def _readme(name: str, imported: dict, study: _Study, drafted: dict) -> str:
    """The import as a person reads it. It is part of the kit and may hold its values."""
    out = [f"# {name}: an imported study", "",
           "Written by `specfirst kit import` (ADR-052). The study may be confidential: keep "
           "this", "folder outside every repository.", "", "## Data", "",
           "| File | Rows | Columns |", "| --- | --- | --- |"]
    out += [f"| {item['file']} | {item['rows']} | {item['columns']} |"
            for item in imported["sources"] if "rows" in item]
    out += ["", "Hold the rows against what the study says it has: a transport file states no "
            "number of", "rows, so a file that was cut at the end of a record and of a row "
            "reads as a whole one."]
    unprinted = [(item, table.unprinted) for item, (_, table) in sorted(study.sdtm.items())
                 if table.unprinted]
    if unprinted:
        out += ["", "Characters of another encoding than Latin-1 (0x80 to 0x9f), kept as they "
                "are: " + ", ".join(f"{domain.upper()} {count}" for domain, count in unprinted)
                + "."]
    garbled = _garbled(study)
    if garbled:
        out += ["", "Texts that look like UTF-8. A transport file names no encoding and is read "
                "as Latin-1, so", "their signs are garbled; a Dataset-JSON file of the same data "
                "is UTF-8 by its standard: "
                + ", ".join(f"{domain.upper()} {count}" for domain, _, count in garbled) + "."]
    out += ["", "## Documents", ""]
    for ident, (file, document) in sorted(study.documents.items()):
        out += [f"- {ident} from {file}: {document.pages} pages, {document.paragraphs} "
                f"paragraphs, {document.headings} headings.",
                f"  Written in ASCII: {document.replaced} characters; as `<U+XXXX>`: "
                f"{document.unknown}."]
        if document.left_out:
            out.append(f"  Left out as page headers and footers, {document.repeated} paragraphs. "
                       "Each stands once, before\n  the pages named here:")
            out += [f"  - pages {_ranges(pages)}: {words}" for words, pages in document.left_out]
        if document.pages == 1 and document.entries:
            out.append("  The text has no page breaks, so a heading is an entry whose number "
                       "and title stand once.")
        if not document.entries and not document.headings:
            out.append("  No heading: no table of contents was read (its entries have a number, "
                       "a leader of\n  dots and a page).")
        if document.empty_pages:
            out.append("  Pages without text (a scan, a figure?): "
                       + ", ".join(map(str, document.empty_pages)) + ".")
        if document.not_found:
            out.append("  Entries of its table of contents without a heading: the number and "
                       "the title do not\n  stand on the page it gives, or stand there twice, "
                       "or its pages do not settle where:")
            out += [f"  - {entry}" for entry in document.not_found]
    out += ["", "A table of a PDF is given as short paragraphs in reading order: which cell "
            "belongs to", "which row and column can be lost. Read a table in the PDF.", "",
            "## The draft design", "",
            f"`{draft.FILE}` holds {len(drafted['items'])} proposals from the SDTM. Nobody "
            "confirmed one.", "Open points:", ""]
    out += [f"- {item['id']}: {point['text']}" for item in drafted["items"]
            for point in item["open"]]
    if drafted["findings"]:
        out += ["", f"The design check has {len(drafted['findings'])} findings on the proposed "
                "arms (`findings` in the file)."]
    out += ["", "## Not taken", ""]
    out += [f"- {item['file']}: {item['reason']}" for item in imported["not_taken"]] or ["Nothing."]
    return "\n".join(out).encode("ascii", "backslashreplace").decode("ascii") + "\n"


def _garbled(study: _Study) -> list[tuple[str, str, int]]:
    """(domain, file, texts) of the transport files whose texts look like UTF-8."""
    return [(domain, name, table.utf8) for domain, (name, table) in sorted(study.sdtm.items())
            if table.utf8]


def _ranges(pages: list[int]) -> str:
    """`2 to 6, 9`, of the pages 2, 3, 4, 5, 6 and 9."""
    found: list[list[int]] = []
    for page in sorted(set(pages)):
        if found and page == found[-1][-1] + 1:
            found[-1].append(page)
        else:
            found.append([page])
    return ", ".join(f"{run[0]} to {run[-1]}" if len(run) > 1 else str(run[0]) for run in found)


def _lines(study: _Study, drafted: dict, out: Path) -> list[str]:
    """The screen after an import."""
    said = [f"{name}: {domain.upper()}, {table.data.num_rows} rows, {table.data.num_columns} "
            f"variables ({table.reader})" for domain, (name, table) in sorted(study.sdtm.items())]
    for ident, (name, document) in sorted(study.documents.items()):
        said.append(f"{name}: the {ident}, {document.pages} pages, {document.paragraphs} "
                    f"paragraphs, {document.repeated} repeated ones left out, "
                    f"{document.headings} headings; {document.unknown} characters marked, "
                    f"{len(document.empty_pages)} pages without text")
    said += [f"{name}: {count} texts look like UTF-8 and were read as Latin-1: their signs are "
             "garbled (README.md of the kit)" for _, name, count in _garbled(study)]
    said += [f"not taken: {name} ({why})" for name, why in study.not_taken[:SHOWN]]
    if len(study.not_taken) > SHOWN:
        said.append(f"not taken: {len(study.not_taken) - SHOWN} more (README.md of the kit)")
    said += [f"open: {ident} ({', '.join(points)})" for ident, points in draft.kinds(drafted)]
    if drafted["findings"]:
        said.append(f"the design check has {len(drafted['findings'])} findings on the arms "
                    f"({draft.FILE} of the kit)")
    said.append(f"kit import: {out} written; read its README.md. The draft design is proposed "
                "until a person confirms it")
    return [_shown(line) for line in said]
