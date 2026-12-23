"""The edit loop: one decision changed by a person, logged, rebuilt, shown (std-3).

PLAN.md section 7.6: the person says what to change; the agent finds the decision in the
catalog and shows the edit as two standard-form statements, old and new; `specfirst
rebuild --diff` recompiles, rebuilds what the graph says is affected and writes the diff;
the Changes view shows which decision changed and what it reached; the change is appended
to `decisions.log.jsonl` with the reason. The agent only edits the decision record:
`specfirst edit` is that edit, and everything after it is deterministic (ADR-028).

A study of the loop is one `specfirst.edit.rebuild` knows: the pilot's own vector
(`cdiscpilot01`), SEP01 or the folder of a generated kit. Its folder (`--folder`, default
build/edit/<study>/, never in git) holds:

    decisions.log.jsonl   one line per edit, append only: the decision, its old and new
                          value and statement, the reason, the time, the files of the diff
                          and of its grids with their SHA-256 (a custom edit: of its
                          proposal), whether every change was predicted, and the SHA-256 of
                          the line before (the first line: of the vector the log starts
                          from), so that a changed or removed line shows
    decisions.jsonl       the decision records the edits wrote (version of the catalog):
                          `stated`, `study_input`, citing the document `answers` at
                          `edit-<n>` with the reason as its quote (PLAN.md section 4.3)
    changes/<n>.json      the diff of edit n (`rebuild.diff`)
    changes/<n>.view.json the grids before and after edit n, for the Changes view
    proposals/<n>-<slug>.yaml   a proposal to extend the catalog, filed by a custom edit
    decisions.view.json   the vector after the edits, for the Decisions view
    index.html            the page (`specfirst.edit.page`)

The vector of the loop is the study's vector with the catalog edits of the log, in order.
Nothing is kept between runs but these files: each run builds the vector in full once,
then rebuilds the edit from it.

An edit with no catalog alternative (`classify`): the entry is not in the catalog, the
unit does not answer it, or the value is no complete value of an alternative. It is
flagged as custom: logged as `custom:<slug>` with the statement the person gives, never
compiled (the compiler refuses a custom record: no build of this chain takes a
hand-written fragment), and it files a proposal. The vector does not change. Filing here
is writing the file: an issue or a record of standard/BACKLOG.yaml is the owner's act.
"""

from __future__ import annotations

import dataclasses
import datetime
import hashlib
import json
import re
from collections.abc import Callable, Collection
from pathlib import Path

import yaml

from specfirst import kit as kits
from specfirst.compile import compiler, unconfirmed
from specfirst.compile import house as houses
from specfirst.compile import records as record_rules
from specfirst.compile.standard_form import StandardForm, StandardFormError
from specfirst.edit import rebuild
from specfirst.machine import decisions as record_files
from specfirst.machine import separation as sep
from specfirst.score.candidate import Build, Key

Out = Callable[[str], None]
LOG = "decisions.log.jsonl"
RECORDS = "decisions.jsonl"
CHANGES = "changes"
PROPOSALS = "proposals"
DECISIONS_VIEW = "decisions.view.json"
PAGE = "index.html"
ANSWERS = "answers"  # the document a person's answer is cited from (PLAN.md section 4.3)
_SLUG = re.compile(r"[^a-z0-9_]+")
_CUSTOM = re.compile(r"^custom:[a-z0-9][a-z0-9_-]*$")
_UNIT = re.compile(r"^(mod|tfl)-[a-z0-9]+(-[a-z0-9]+)*$")


class EditError(RuntimeError):
    """An edit that cannot be made: nothing is logged."""


def default_folder(root: Path, name: str) -> Path:
    return root / "build" / "edit" / Path(name).name


# ---- the log ----------------------------------------------------------------------------


def _line(entry: dict) -> str:
    return json.dumps(entry, sort_keys=True, ensure_ascii=True)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def vector_sha(records: list[dict]) -> str:
    """The SHA-256 of a vector (id, unit, value): what the first line of a log starts from."""
    return _sha(_line([{"id": r["id"], "unit": r["unit"], "value": r["value"]} for r in records]))


def log_sha(entries: list[dict]) -> str:
    """The SHA-256 of a whole log: the seal the Decisions view keeps of it."""
    return _sha("".join(_line(entry) + "\n" for entry in entries))


SEAL = (f"{LOG}: not the log the Decisions view was written from (a line was changed, "
        "removed or added since)")


def seal_problems(folder: Path, entries: list[dict], finished: bool = True) -> list[str]:
    """Why the Decisions view does not seal this log. The view keeps the SHA-256 of the
    whole log it was written from, which is what shows a change of the last line: no line
    follows it. A folder that is `finished` has the view of its whole log. A folder about
    to be read for the next edit (not `finished`) may also have the view of the log
    without its last line: an edit that was logged and then stopped before its views were
    written, which the next run writes. A folder without the view has no seal: the last
    line of its log is held by nothing."""
    path = folder / DECISIONS_VIEW
    if not path.is_file():
        return [f"{DECISIONS_VIEW}: not written"] if finished else []
    sealed = json.loads(path.read_text(encoding="ascii")).get("log_sha256")
    fits = [log_sha(entries)] + ([] if finished or not entries else [log_sha(entries[:-1])])
    return [] if sealed in fits else [SEAL]


def read_log(folder: Path) -> list[dict]:
    path = folder / LOG
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="ascii").splitlines()
            if line.strip()]


def current(records: list[dict], entries: list[dict], order: list[Key]) -> list[dict]:
    """A vector with the catalog edits of a log, in catalog order. A record keeps its
    review; a decision the log edits has none: nobody confirmed its new value (ADR-030,
    decision 1)."""
    values = {(r["id"], r["unit"]): r["value"] for r in records}
    reviews = {(r["id"], r["unit"]): r["review"] for r in records if r.get("review")}
    for entry in entries:
        if entry.get("kind") == "catalog":
            values[(entry["id"], entry["unit"])] = entry["new"]
            reviews.pop((entry["id"], entry["unit"]), None)
    known = set(order)
    keys = [key for key in order if key in values] + sorted(k for k in values if k not in known)
    return [{"id": key[0], "unit": key[1], "value": values[key],
             **({"review": reviews[key]} if key in reviews else {})}
            for key in keys if values[key] is not None]


def log_problems(folder: Path, records: list[dict], name: str = LOG, start: str | None = None,
                 roles: Collection[str] | None = None) -> list[str]:
    """Why a log is not the log of this vector, written by appending only: a line that is
    no JSON, a number out of order, a line that does not name the SHA-256 of the line
    before it (the first: of the vector, or `start`), an old value that is not the vector's
    at that point, a diff, grids or a proposal that are not the file the line names. A
    line of the kind `review` (ADR-030, "What does not change") changes a review state and
    nothing else, and stands only in a kit's reviews.log.jsonl, which holds no other kind;
    `name` and `start` read that file, whose first line follows the SHA-256 of the records
    file it reviews, and `roles` are the catalog's."""
    path = folder / name
    if not path.is_file():
        return [f"{name}: not written"]
    found = []
    values = {(r["id"], r["unit"]): r["value"] for r in records}
    states = {(r["id"], r["unit"]): record_rules.review_state(r) for r in records}
    previous = vector_sha(records) if start is None else start
    for number, text in enumerate(path.read_text(encoding="ascii").splitlines(), start=1):
        try:
            entry = json.loads(text)
        except json.JSONDecodeError as error:
            return [*found, f"{name} line {number}: not JSON ({error})"]
        if text != _line(entry):
            found.append(f"{name} line {number}: not in the canonical form")
        if type(entry.get("n")) is not int or entry["n"] != number:
            found.append(f"{name} line {number}: numbered {entry.get('n')!r}")
        if entry.get("previous") != previous:
            found.append(f"{name} line {number}: does not follow the line before it "
                         "(a line was changed, removed or put in, or the vector is another)")
        previous = _sha(text)
        if not str(entry.get("reason") or "").strip():
            found.append(f"{name} line {number}: no reason")
        if entry.get("kind") == "review":
            if name != REVIEW_LOG:
                found.append(f"{name} line {number}: a review line stands in {REVIEW_LOG} "
                             "beside the kit's records, not here")
            found += review_line_problems(f"{name} line {number}", entry, states, roles)
            continue
        if name == REVIEW_LOG:
            found.append(f"{name} line {number}: kind {entry.get('kind')!r}: {REVIEW_LOG} "
                         "holds review lines only")
            continue
        for field in ("diff", "view", "proposal", "fragment"):
            if field not in entry:
                continue
            file = folder / entry[field]
            if not file.is_file():
                found.append(f"{name} line {number}: {entry[field]} is not there")
            elif hashlib.sha256(file.read_bytes()).hexdigest() != entry.get(f"{field}_sha256"):
                found.append(f"{name} line {number}: {entry[field]} is not the file the line "
                             "names (another SHA-256)")
        if entry.get("kind") == "catalog":
            key = (entry.get("id"), entry.get("unit"))
            if sep._canonical(values.get(key)) != sep._canonical(entry.get("old")):
                found.append(f"{name} line {number}: the old value of {key[0]} ({key[1]}) is "
                             "not the vector's at that point")
            values[key] = entry.get("new")
        elif entry.get("kind") != "custom":
            found.append(f"{name} line {number}: kind {entry.get('kind')!r}")
    return found


REVIEW_LOG = kits.REVIEW_LOG  # beside a kit's records: kits/<kit>/gold/decisions/
REVIEW_FIELDS = ("n", "kind", "id", "unit", "from", "to", "by", "time", "reason", "previous")
_UTC = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
_POINT = re.compile(r"^SME-[0-9]+$")


def review_line_problems(where: str, entry: dict, states: dict[Key, str],
                         roles: Collection[str] | None) -> list[str]:
    """A line that changes the review state of one record (ADR-030): its fields and
    nothing else (no value, no diff), `from` the state the earlier lines leave, `to`
    another state, `by` a role of the catalog, `time` an ISO time in UTC, `point` a point
    of the review list. `states` is brought up to date."""
    found = []
    missing = [field for field in REVIEW_FIELDS if field not in entry]
    other = sorted(set(entry) - {*REVIEW_FIELDS, "point"})
    if missing:
        found.append(f"{where}: a review line has no {', '.join(missing)}")
    if other:
        found.append(f"{where}: a review line changes a review state and nothing else, not "
                     f"{', '.join(other)}")
    key = (entry.get("id"), entry.get("unit"))
    to = entry.get("to")
    if key not in states:
        found.append(f"{where}: {key[0]} ({key[1]}) is no record of the vector")
    elif entry.get("from") != states[key]:
        found.append(f"{where}: {key[0]} ({key[1]}) is {states[key]!r} at that point, not "
                     f"{entry.get('from')!r}")
    if to not in record_rules.REVIEW_STATES or to == entry.get("from"):
        found.append(f"{where}: `to` is {to!r}: another state of "
                     f"{', '.join(record_rules.REVIEW_STATES)}")
    elif key in states:
        states[key] = to
    if roles is not None and entry.get("by") not in roles:
        found.append(f"{where}: `by` is {entry.get('by')!r}, no role of the catalog")
    if not _utc(str(entry.get("time") or "")):
        found.append(f"{where}: `time` is {entry.get('time')!r}, not an ISO time in UTC")
    if "point" in entry and not _POINT.match(str(entry["point"])):
        found.append(f"{where}: `point` is {entry['point']!r}, not SME-<n>")
    return found


def _utc(text: str) -> bool:
    """An ISO time in UTC to the second, a time that exists."""
    if not _UTC.match(text):
        return False
    try:
        datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def records_sha(folder: Path, names: Collection[str]) -> str:
    """What the first line of a kit's review log follows (ADR-051, decision 2): the SHA-256
    of the bytes of the kit's records files, one after another in the order of their sorted
    paths; with one file, that file's SHA-256."""
    digest = hashlib.sha256()
    for name in sorted(names):
        digest.update((folder / name).read_bytes())
    return digest.hexdigest()


def kit_review_problems(root: Path, kit: kits.Kit, folder: Path) -> tuple[list[str], list[str]]:
    """The check of a kit's review log, (lines, problems) (BACKLOG i35.kit-review-lines;
    ADR-030, "What does not change"; ADR-051, decision 2). `folder` holds the kit's own
    files where the manifest names them (the kit folder, or an assembled kit). The log,
    one a kit, is read by `log_problems` over the kit's records, its first line following
    `records_sha` of the records files, with the roles of the kit's catalog, which must be
    of record version 2."""
    if not kit.reviews:
        return ["reviews: the kit names no review log (build.reviews)"], []
    if kit.standard is None:
        return [], [f"{kit.reviews}: a review log goes with a catalog of record version 2; "
                    "the kit names no standard"]
    catalog = houses.load_pair(root, *kit.standard)[0]
    if not unconfirmed.reviewed(catalog):
        return [], [f"{kit.reviews}: a review log goes with a catalog of record version 2; "
                    f"{kit.standard[0]} is not"]
    records = [record for name in kit.decisions for record in record_files.load(folder / name)]
    log = folder / kit.reviews
    problems = log_problems(log.parent, records, REVIEW_LOG, records_sha(folder, kit.decisions),
                            catalog.roles)
    count = len(log.read_text(encoding="ascii").splitlines()) if log.is_file() else 0
    files = len(kit.decisions)
    return [f"reviews: {count} lines in {kit.reviews}, the first following the {files} "
            f"records file{'' if files == 1 else 's'} in the order of their sorted paths"], \
        problems


def _append(folder: Path, entry: dict) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / LOG, "a", encoding="ascii", newline="\n") as handle:
        handle.write(_line(entry) + "\n")


def _now() -> str:
    """The time of a log line. A log of human edits may carry a time stamp; what is built
    from it may not read the clock (rule R4): the page shows the log's own text."""
    return datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---- catalog or custom ------------------------------------------------------------------


def classify(study: rebuild.Study, key: Key, value: object) -> str:
    """Empty when `value` is a complete value of an alternative of the catalog entry for
    this unit; else why no catalog alternative fits: the edit is custom."""
    if key[0].startswith("custom:"):
        return f"{key[0]} is no entry of {study.machine.catalog.label}"
    try:
        StandardForm(study.machine.catalog).render(key[0], key[1], value)
    except (StandardFormError, ValueError, KeyError) as error:
        return str(error)
    return ""


def custom_id(key: Key, value: object) -> str:
    """`custom:<slug>` for an edit no alternative fits: the ID as given when it is one,
    else the entry and the rule asked for."""
    if _CUSTOM.match(key[0]):
        return key[0]
    rule = value.get("rule") if isinstance(value, dict) else None
    words = [key[0].removeprefix("custom:"), *([str(rule)] if rule else [])]
    slug = "-".join(part for part in (_SLUG.sub("-", word.lower()).strip("-") for word in words)
                    if part)
    return f"custom:{slug or 'edit'}"


def proposal(study: rebuild.Study, number: int, key: Key, value: object, statement: str,
             reason: str, why: str, custom: str) -> dict:
    """A proposal to extend the catalog, in the words of a record of standard/BACKLOG.yaml
    (`specfirst.compile.backlog`): layer, target, kind, status, reason. It has no issue
    yet: opening one, or adding the record to the backlog, is the owner's act."""
    catalog = study.machine.catalog
    known = key[0] in catalog.entries
    made = {"id": f"p{number:04d}.{custom.removeprefix('custom:')}", "layer": "catalog",
            "target": key[0] if known else f"{key[1]} (a new entry)",
            "kind": "add an alternative" if known else "add an entry", "status": "open",
            "catalog": catalog.label, "study": study.name, "unit": key[1],
            "record": custom, "value": value, "statement": statement, "reason": reason,
            "no_alternative_fits": why, "log_line": number}
    if known:
        made["alternatives"] = [alternative.id
                                for alternative in catalog.entry(key[0]).alternatives]
    return made


def fragment_text(path: Path) -> str:
    """The text of a hand-written fragment given with a custom edit (PLAN.md section 7.6,
    step 2): ASCII, and a YAML mapping. It is kept with the proposal as it is; it is not
    compiled, run or checked beyond that (ADR-028, decision 6)."""
    try:
        text = path.read_text(encoding="ascii")
        parsed = yaml.safe_load(text)
    except (UnicodeDecodeError, yaml.YAMLError) as error:
        raise EditError(f"the fragment {path.name} cannot be read as ASCII YAML "
                        f"({' '.join(str(error).split())[:100]}); nothing is logged") from None
    if not isinstance(parsed, dict) or not parsed:
        raise EditError(f"the fragment {path.name} is no YAML mapping; nothing is logged")
    return text


# ---- records ----------------------------------------------------------------------------


def edited_record(study: rebuild.Study, number: int, key: Key, value: dict,
                  reason: str) -> dict:
    """The decision record an edit writes: a person's answer (PLAN.md section 4.3)."""
    form = StandardForm(study.machine.catalog)
    record = {"id": key[0], "unit": key[1], "value": value, "status": "stated"}
    if record_rules.split(study.machine.catalog.record_schema):
        record |= {"source": "study_input", "scoring": "scored"}
    else:
        record |= {"status": "asked", "class": "study_input"}
    record["statement"] = form.render(key[0], key[1], value)
    record["citations"] = [{"doc": ANSWERS, "anchor": f"edit-{number}", "quote": reason}]
    return record


def custom_record(number: int, custom: str, unit: str, value: object, statement: str,
                  reason: str, schema: str) -> dict:
    """The record of a custom edit: waiting for a person (the catalog's owner), its value
    kept only when it has the form of one. It is not scored (`excluded`): the chain builds
    no custom decision, so no reference follows it."""
    kept = value if isinstance(value, dict) and isinstance(value.get("rule"), str) and re.match(
        r"^[a-z][a-z0-9_]*$", value["rule"]) else None
    record = {"id": custom, "unit": unit, "value": kept, "status": "asked"}
    if record_rules.split(schema):
        record |= {"source": "none", "scoring": "excluded"}
    else:
        record["class"] = "study_input"
    record["statement"] = statement
    record["citations"] = [{"doc": ANSWERS, "anchor": f"edit-{number}", "quote": reason}]
    return record


def write_records(folder: Path, study: rebuild.Study, entries: list[dict]) -> list[dict]:
    """decisions.jsonl: the record each edited decision has now (its last edit), then the
    custom records, in log order."""
    schema = study.machine.catalog.record_schema
    last: dict[Key, dict] = {}
    customs = []
    for entry in entries:
        if entry["kind"] == "catalog":
            last[(entry["id"], entry["unit"])] = entry
        else:
            customs.append(custom_record(entry["n"], entry["id"], entry["unit"],
                                         entry.get("value"), entry["statement"],
                                         entry["reason"], schema))
    order = list(study.machine.catalog.keys())
    records = [edited_record(study, last[key]["n"], key, last[key]["new"], last[key]["reason"])
               for key in order if key in last and last[key]["new"] is not None]
    records += customs
    folder.mkdir(parents=True, exist_ok=True)
    (folder / RECORDS).write_text("".join(_line(record) + "\n" for record in records),
                                  encoding="ascii", newline="\n")
    return records


# ---- the Decisions view -----------------------------------------------------------------


def known_records(root: Path, study: rebuild.Study) -> dict[Key, dict]:
    """The decision records a study has outside the loop, by decision: the house defaults
    as records that cite the standards document and, for the pilot, the catalog records of
    its kit (the file its vector is read from, `rebuild.pilot_vector`). A decision of
    SEP01 or of a generated kit's folder that is no house default is shown without a
    record: `rebuild.study` reads their vectors as values only."""
    catalog, house = study.machine.catalog, study.machine.house
    features = None
    files: list[Path] = []
    if study.name == rebuild.PILOT:
        from specfirst.score import pilot as scorepilot

        # The features of the design, as the kit of this root states them (issue #38,
        # ADR-033 decision 3).
        features = scorepilot.features(root)
        files = [root / "kits" / rebuild.PILOT / "gold" / "decisions" / "safety.jsonl"]
    found = {(r["id"], r["unit"]): {**r, "origin": "house default"}
             for r in houses.default_decisions(catalog, house, features)}
    for path in files:
        for line in path.read_text(encoding="ascii").splitlines():
            if line.strip():
                record = json.loads(line)
                if not record["id"].startswith("custom:"):
                    found[(record["id"], record["unit"])] = {**record, "origin": "kit record"}
    return found


def _sdtm(study: rebuild.Study) -> dict[str, set[str]] | None:
    return None if study.data.sdtm is None else {
        stem: set(table.column_names) for stem, table in study.data.sdtm.items()}


def reach_of(study: rebuild.Study, build: Build, key: Key) -> tuple[int, set[str]]:
    """The other values of a decision that compile, and the printed cells of the build
    that one of them reaches by the graph (`rebuild.static_cells`): static, the compile
    and the trace, not the data. Whether such a cell changes is what an edit shows."""
    from specfirst.score import candidate

    records = study.records
    value = next(r["value"] for r in records if (r["id"], r["unit"]) == key)
    sdtm = _sdtm(study)
    base = study.machine.compile(records, sdtm)
    base = None if isinstance(base, str) else base
    elements: set[str] = set()
    tried = 0
    if key[0] not in study.machine.catalog.entries:
        return 0, set()
    for other in compiler.other_values(study.machine.catalog, key[0], value):
        compiled = study.machine.compile(study.edited({key: other}), sdtm)
        if isinstance(compiled, str):
            continue
        tried += 1
        elements |= candidate.element_changes(base, compiled)
        elements |= rebuild.extra_elements(base, compiled)
    return tried, rebuild.static_cells(build, elements)


def _grid_view(grid: dict) -> dict:
    return {"titles": list(grid.get("titles") or []),
            "columns": [{"id": column["id"], "label": column.get("label")}
                        for column in grid.get("columns") or []],
            "rows": [{"label": row.get("label"),
                      "cells": [{"id": cell["id"], "column": cell["column"],
                                 "text": cell.get("text")} for cell in row.get("cells") or []]}
                     for row in grid.get("rows") or []],
            "footnotes": list(grid.get("footnotes") or [])}


def _reach_view(build: Build, cells: set[str]) -> dict:
    """The cells a decision reaches, by output: how many of how many, and by row label the
    column labels reached (`all` for a whole row)."""
    found = {}
    for output, grid in sorted(build.grids.items()):
        labels = {column["id"]: column.get("label") for column in grid.get("columns") or []}
        rows, count, total = [], 0, 0
        for row in grid.get("rows") or []:
            ids = [cell for cell in row.get("cells") or []]
            total += len(ids)
            reached = [cell for cell in ids if cell["id"] in cells]
            count += len(reached)
            if reached:
                rows.append([row.get("label"), "all" if len(reached) == len(ids) else
                             [labels.get(cell["column"]) for cell in reached]])
        if count:
            found[output] = {"cells": count, "of": total,
                             "rows": "all" if count == total else rows}
    return found


def decisions_view(root: Path, study: rebuild.Study, build: Build, entries: list[dict]) -> dict:
    """The vector after the edits, for the Decisions view: each decision with its
    statement, where its value comes from (an edit of the log, a record of the kit, the
    house default, or neither), its citations, and the cells it reaches by the graph."""
    form = StandardForm(study.machine.catalog)
    known = known_records(root, study)
    last = {(e["id"], e["unit"]): e for e in entries if e["kind"] == "catalog"}
    decisions = []
    for record in study.records:
        key = (record["id"], record["unit"])
        value = record["value"]
        item = {"id": key[0], "unit": key[1], "value": value,
                "statement": rebuild.statement(form, key, value)}
        have = known.get(key)
        if key in last:
            edited = edited_record(study, last[key]["n"], key, value, last[key]["reason"])
            item |= {"origin": f"edit {last[key]['n']}", "status": edited["status"],
                     "source": edited.get("source", edited.get("class")),
                     "citations": edited["citations"], "default": False}
        elif have is not None and sep._canonical(have.get("value")) == sep._canonical(value):
            item |= {"origin": have["origin"], "status": have.get("status"),
                     "source": have.get("source", have.get("class")),
                     "citations": have.get("citations") or [],
                     "default": have.get("status") == "default"}
            for field in ("scoring", "separation", "identifiable"):
                if field in have:
                    item[field] = have[field]
        else:
            item |= {"origin": "the study's vector (no record)", "status": None, "source": None,
                     "citations": [], "default": False}
        tried, cells = reach_of(study, build, key)
        item["values_tried"] = tried
        item["reach"] = _reach_view(build, cells)
        item["cells"] = len(cells)
        decisions.append(item)
    customs = [{"n": e["n"], "id": e["id"], "unit": e["unit"], "value": e.get("value"),
                "statement": e["statement"], "reason": e["reason"], "why": e["why"],
                "proposal": e["proposal"]} for e in entries if e["kind"] == "custom"]
    totals = {output: sum(len(row.get("cells") or []) for row in grid.get("rows") or [])
              for output, grid in sorted(build.grids.items())}
    return {"study": study.name, "data": study.data.name,
            "catalog": study.machine.catalog.label, "house": study.machine.house.label,
            "edits": len(entries), "log_sha256": log_sha(entries), "outputs": totals,
            "not_produced": dict(sorted(build.not_produced.items())),
            "decisions": decisions, "custom": customs}


def changes_view(old: Build, new: Build) -> dict:
    """The grids before and after an edit, for the Changes view. `before` is null where
    the output prints the same."""
    outputs = {}
    for output in sorted(set(old.grids) | set(new.grids)):
        before = _grid_view(old.grids[output]) if output in old.grids else None
        after = _grid_view(new.grids[output]) if output in new.grids else None
        same = before is not None and after is not None and before == after
        outputs[output] = {"before": None if same else before, "after": after,
                           "same": same}
    gone = {output: why for output, why in sorted(new.not_produced.items())}
    return {"outputs": outputs, "not_produced": gone}


def _write_json(path: Path, value: object) -> str:
    text = json.dumps(value, indent=1, sort_keys=True, ensure_ascii=True, default=str) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
    return _sha(text)


# ---- the commands -----------------------------------------------------------------------


def _study(root: Path, name: str, folder: Path) -> tuple[rebuild.Study, rebuild.Study, list[dict]]:
    """The study, the study at the vector of its log, and the log. A folder whose log does
    not hold, or is not the log its Decisions view seals, is refused: an edit appended to
    it, and the views written again, would hide the change."""
    base = rebuild.study(root, name)
    entries = read_log(folder)
    problems = (log_problems(folder, base.records, roles=base.machine.catalog.roles)
                if entries else [])
    problems += seal_problems(folder, entries, finished=False)
    if problems:
        raise EditError("the log of this folder does not hold: " + "; ".join(problems[:3]))
    now = dataclasses.replace(base, records=current(base.records, entries,
                                                     list(base.machine.catalog.keys())))
    return base, now, entries


def show(study: rebuild.Study, key: Key, value: object, out: Out) -> str:
    """The edit as two standard-form statements, old and new (section 7.6, step 2), or why
    no catalog alternative fits. Returns that reason, empty for a catalog edit."""
    form = StandardForm(study.machine.catalog)
    old = next((r["value"] for r in study.records if (r["id"], r["unit"]) == key), None)
    why = classify(study, key, value)
    out(f"edit {key[0]} ({key[1]}) of {study.name}:")
    out(f"  old: {rebuild.statement(form, key, old) if old is not None else '(no value)'}")
    if not why:
        out(f"  new: {form.render(key[0], key[1], value)}")
    else:
        out(f"  new: no catalog alternative fits: {why}")
        out("  a custom edit: give its statement in words (--statement); it is flagged, not "
            "built, and files a proposal")
    return why


def listing(study: rebuild.Study, entry_id: str | None, out: Out) -> int:
    """The vector in standard form; with an entry, its alternatives with their slots."""
    catalog = study.machine.catalog
    form = StandardForm(catalog)
    if entry_id is None:
        for record in study.records:
            key = (record["id"], record["unit"])
            out(f"{key[0]} ({key[1]}): {rebuild.statement(form, key, record['value'])}")
            out(f"    value: {json.dumps(record['value'], sort_keys=True)}")
        return 0
    if entry_id not in catalog.entries:
        out(f"edit: {catalog.label} has no entry {entry_id!r}")
        return 1
    entry = catalog.entry(entry_id)
    out(f"{entry_id}: {' '.join(str(entry.question).split())}")
    out(f"  units: {', '.join(entry.units)}")
    for alternative in entry.alternatives:
        slots = ", ".join(f"{slot.name} ({slot.type}; for example "
                          f"{json.dumps(slot.examples[0])})" for slot in alternative.slots)
        out(f"  {alternative.id}" + (f": slots {slots}" if slots else ""))
        example = {"rule": alternative.id, **{s.name: s.examples[0] for s in alternative.slots}}
        try:
            out(f"    {json.dumps(example, sort_keys=True)}: "
                f"{form.render(entry_id, entry.units[0], example)}")
        except (StandardFormError, KeyError, ValueError) as error:
            out(f"    (no statement: {error})")
    return 0


def folder_problems(root: Path, name: str, folder: Path,
                    study: rebuild.Study | None = None) -> list[str]:
    """Why an edit folder does not hold what the gate of std-3 asks of it (PLAN.md section
    13.4): the log is written and is the log of the study's vector (`log_problems`), sealed
    by the Decisions view (the SHA-256 of the whole log, so that a changed last line
    shows); every catalog edit names a value that is a complete value of an alternative,
    has its diff, and every change of it was predicted; an edit with no catalog
    alternative is flagged as custom, has its record (`custom:<slug>`, asked) and its
    proposal, and no catalog edit takes a value that fits no alternative; every edited
    decision has its record; the page is the page of these files (`page.problems`)."""
    from specfirst.compile import records as record_checks
    from specfirst.edit import page

    study = study or rebuild.study(root, name)
    found = log_problems(folder, study.records, roles=study.machine.catalog.roles)
    if found and found[0].endswith("not written"):
        return found
    try:
        entries = read_log(folder)
    except json.JSONDecodeError:
        return found
    if any(type(entry.get("n")) is not int for entry in entries):
        # `log_problems` names each line whose number is not an integer; the files of an
        # edit are found by its number, so nothing more is read from such a log.
        return found
    found += seal_problems(folder, entries)
    found += view_problems(folder, study, entries)
    written = {}
    if (folder / RECORDS).is_file():
        for line in (folder / RECORDS).read_text(encoding="ascii").splitlines():
            record = json.loads(line)
            written[(record["id"], record["unit"])] = record
            found += [f"{RECORDS}: {problem}" for problem in record_checks.problems(
                study.machine.catalog, record, root=root)]
    for entry in entries:
        number, key = entry.get("n"), (str(entry.get("id")), str(entry.get("unit")))
        if entry.get("kind") == "catalog":
            why = classify(study, key, entry.get("new"))
            if why:
                found.append(f"edit {number}: no catalog alternative fits ({why}), and it is "
                             "logged as a catalog edit, not flagged as custom")
            if not entry.get("sound"):
                found.append(f"edit {number}: a change was not predicted: "
                             + "; ".join((entry.get("problems") or ["no problem named"])[:3]))
            elif entry.get("problems"):
                found.append(f"edit {number}: " + "; ".join(entry["problems"][:3]))
            if "diff" not in entry:
                found.append(f"edit {number}: no diff")
            found += _bound(folder, entry)
        elif entry.get("kind") == "custom":
            if not _CUSTOM.match(key[0]):
                found.append(f"edit {number}: a custom edit with the ID {key[0]!r}")
            if "proposal" not in entry:
                found.append(f"edit {number}: a custom edit that files no proposal")
            record = written.get(key)
            if record is None or record.get("status") != "asked":
                found.append(f"edit {number}: the custom record {key[0]} is not in {RECORDS} "
                             "as asked")
    last = {(e["id"], e["unit"]): e for e in entries if e.get("kind") == "catalog"}
    for key, entry in last.items():
        record = written.get(key)
        if entry.get("new") is not None and (record is None or sep._canonical(
                record.get("value")) != sep._canonical(entry["new"])):
            found.append(f"{RECORDS}: no record of {key[0]} ({key[1]}) with the value of "
                         f"edit {entry['n']}")
    found += page.problems(folder)
    return found


def view_problems(folder: Path, study: rebuild.Study, entries: list[dict]) -> list[str]:
    """The Decisions view is the vector of the log: every decision of the study's vector
    with the catalog edits of the log applied, with its value, no more and no fewer, and
    the custom edits of the log."""
    path = folder / DECISIONS_VIEW
    if not path.is_file():
        return []
    view = json.loads(path.read_text(encoding="ascii"))
    drawn = {(item.get("id"), item.get("unit")): sep._canonical(item.get("value"))
             for item in view.get("decisions") or []}
    vector = {(record["id"], record["unit"]): sep._canonical(record["value"])
              for record in current(study.records, entries,
                                    list(study.machine.catalog.keys()))}
    found = []
    differ = sorted({key for key in set(drawn) | set(vector) if drawn.get(key) != vector.get(
        key)}, key=str)
    if differ:
        found.append(f"{DECISIONS_VIEW}: not the vector of the log: {len(differ)} decisions "
                     f"differ, the first {differ[0][0]} ({differ[0][1]})")
    customs = [(item.get("n"), item.get("id")) for item in view.get("custom") or []]
    if customs != [(e["n"], e["id"]) for e in entries if e.get("kind") == "custom"]:
        found.append(f"{DECISIONS_VIEW}: not the custom edits of the log")
    return found


def _bound(folder: Path, entry: dict) -> list[str]:
    """A catalog line and the files it names belong together: its diff and grids are the
    files of its number (which the page reads), and the diff changes the line's decision
    from its old to its new value. The SHA-256 of a line binds the bytes, not this."""
    number, found = entry.get("n"), []
    for field, name in (("diff", f"{CHANGES}/{number:04d}.json"),
                        ("view", f"{CHANGES}/{number:04d}.view.json")):
        if field in entry and entry[field] != name:
            found.append(f"edit {number}: names the {field} {entry[field]}, not {name}")
    path = folder / str(entry.get("diff"))
    if "diff" in entry and path.is_file():
        decisions = json.loads(path.read_text(encoding="ascii")).get("decisions") or []
        if not any((item.get("id"), item.get("unit")) == (entry.get("id"), entry.get("unit"))
                   and sep._canonical(item.get("old")) == sep._canonical(entry.get("old"))
                   and sep._canonical(item.get("new")) == sep._canonical(entry.get("new"))
                   for item in decisions):
            found.append(f"edit {number}: its diff does not change {entry.get('id')} "
                         f"({entry.get('unit')}) from the line's old value to its new one")
    return found


def _finish(root: Path, folder: Path, study: rebuild.Study, build: Build,
            entries: list[dict], out: Out) -> list[str]:
    """Write the records, the Decisions view and the page; the page's problems."""
    from specfirst.edit import page

    write_records(folder, study, entries)
    _write_json(folder / DECISIONS_VIEW, decisions_view(root, study, build, entries))
    problems = page.write(folder)
    out(f"  page: {folder / PAGE}"
        + ("" if not problems else f" ({len(problems)} problems: {'; '.join(problems[:3])})"))
    return problems


def main(root: Path, name: str, folder: Path | None = None, sets: list[str] | None = None,
         reason: str | None = None, statement: str | None = None, fragment: Path | None = None,
         full: bool = False, show_only: bool = False, list_entry: str | None = None,
         do_list: bool = False, page_only: bool = False, time: str | None = None,
         by: str | None = None, out: Out = print,
         plants: rebuild.Plants | None = None, allow_proposed: bool = False) -> int:
    """`specfirst edit <study> [--folder DIR] [--list [ID]] [--set ID UNIT VALUE --reason
    TEXT [--show] [--full] [--statement TEXT] [--fragment FILE]] [--page]
    [--allow-proposed]`. A vector of a catalog of record version 2 that holds a rejected
    record, or an unconfirmed one without --allow-proposed, is not built (ADR-030,
    decision 1)."""
    from specfirst.compile import unconfirmed
    from specfirst.score.kit import KitError

    folder = folder or default_folder(root, name)
    try:
        if page_only:
            from specfirst.edit import page

            problems = page.write(folder)
            out(f"edit: page {folder / PAGE}"
                + ("" if not problems else f": {'; '.join(problems)}"))
            return 1 if problems else 0
        base, study, entries = _study(root, name, folder)
        if do_list or list_entry:
            return listing(study, list_entry, out)
        refused = unconfirmed.refused(study.machine.catalog, study.records, allow_proposed)
        if refused:
            raise EditError("; ".join(refused))
        if sets is None:
            old = rebuild.old_build(study)
            out(f"edit {study.name}: the vector after {len(entries)} edits "
                f"({len(study.records)} decisions) built on {study.data.name}")
            return 1 if _finish(root, folder, study, old, entries, out) else 0
        key, value = (sets[0], sets[1]), json.loads(sets[2])
        if not _UNIT.match(key[1]) or key[1] not in study.machine.catalog.units:
            raise EditError(f"{key[1]!r} is no unit of {study.machine.catalog.label}")
        why = show(study, key, value, out)
        if show_only:
            return 0
        if not str(reason or "").strip():
            raise EditError("an edit needs its reason (--reason)")
        number = len(entries) + 1
        previous = _sha(_line(entries[-1])) if entries else vector_sha(base.records)
        head = {"n": number, "time": time or _now(), "study": study.name, "reason": reason,
                "previous": previous, **({"by": by} if by else {})}
        if why:
            return _custom(root, folder, study, entries, head, key, value, why, statement,
                           fragment, out)
        # The value an edit sets is unconfirmed (ADR-030, decision 1).
        if unconfirmed.reviewed(study.machine.catalog):
            refused = unconfirmed.refused(study.machine.catalog, study.edited({key: value}),
                                          allow_proposed)
            if refused:
                raise EditError("; ".join(refused))
        return _catalog(root, folder, study, entries, head, key, value, full, out, plants)
    except (EditError, rebuild.RebuildError, KitError, OSError, ValueError, KeyError) as error:
        out(f"edit: FAIL ({error})")
        return 1


def _catalog(root: Path, folder: Path, study: rebuild.Study, entries: list[dict], head: dict,
             key: Key, value: dict, full: bool, out: Out,
             plants: rebuild.Plants | None = None) -> int:
    old_value = next((r["value"] for r in study.records if (r["id"], r["unit"]) == key), None)
    if sep._canonical(old_value) == sep._canonical(value):
        raise EditError(f"{key[0]} ({key[1]}) has that value already: nothing to edit")
    number = head["n"]
    old = rebuild.old_build(study)
    made, new, whole = rebuild.edit_builds(study, old, f"edit-{number}", {key: value}, full,
                                           plants)
    for line in rebuild.lines(made):
        out(line)
    if made.get("failure"):
        raise EditError(f"the edited vector does not build ({made['failure']}): the edit is "
                        "not made")
    name = f"{CHANGES}/{number:04d}.json"
    rebuild.write(made, folder / name)
    truth = whole if whole is not None else new
    view = f"{CHANGES}/{number:04d}.view.json"
    view_sha = _write_json(folder / view, changes_view(old, truth))
    decision = made["decisions"][0]
    problems = rebuild.problems(made)
    entry = {**head, "kind": "catalog", "id": key[0], "unit": key[1], "old": old_value,
             "new": value, "old_statement": decision["old_statement"],
             "new_statement": decision["new_statement"], "diff": name,
             "diff_sha256": hashlib.sha256((folder / name).read_bytes()).hexdigest(),
             "view": view, "view_sha256": view_sha,
             "referee": made["referee"], "sound": rebuild.sound(made),
             "cells": {**{k: made["surplus"]["cells"][k] for k in ("predicted", "changed",
                                                                   "surplus")},
                       **rebuild.place_counts(made)}}
    if problems:
        entry["problems"] = problems
    _append(folder, entry)
    out(f"  log: {folder / LOG} line {number}")
    edited = dataclasses.replace(study, records=study.edited({key: value}))
    page_problems = _finish(root, folder, edited, truth, [*entries, entry], out)
    failed = bool(problems or page_problems)
    out(f"edit: {'FAIL' if failed else 'PASS'}")
    return 1 if failed else 0


def _custom(root: Path, folder: Path, study: rebuild.Study, entries: list[dict], head: dict,
            key: Key, value: object, why: str, statement: str | None, fragment: Path | None,
            out: Out) -> int:
    if not str(statement or "").strip():
        raise EditError("a custom edit needs its statement in words (--statement); nothing "
                        "is logged")
    number = head["n"]
    custom = custom_id(key, value)
    if any(entry["kind"] == "custom" and entry["id"] == custom for entry in entries):
        custom = f"{custom}-{number}"
    filed = proposal(study, number, key, value, statement, head["reason"], why, custom)
    name = f"{PROPOSALS}/{number:04d}-{custom.removeprefix('custom:')}.yaml"
    entry = {**head, "kind": "custom", "id": custom, "unit": key[1], "value": value,
             "statement": statement, "why": why, "proposal": name}
    if key[0] in study.machine.catalog.entries:
        entry["entry"] = key[0]
    if fragment is not None:
        text = fragment_text(fragment)
        kept = f"{PROPOSALS}/{number:04d}-{custom.removeprefix('custom:')}.fragment.yaml"
        (folder / PROPOSALS).mkdir(parents=True, exist_ok=True)
        (folder / kept).write_text(text, encoding="ascii", newline="\n")
        filed["fragment"] = kept
        entry |= {"fragment": kept,
                  "fragment_sha256": hashlib.sha256((folder / kept).read_bytes()).hexdigest()}
    text = yaml.safe_dump({"proposal": filed}, sort_keys=True, allow_unicode=False,
                          default_flow_style=False, width=88)
    (folder / PROPOSALS).mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="ascii", newline="\n")
    entry["proposal_sha256"] = hashlib.sha256((folder / name).read_bytes()).hexdigest()
    _append(folder, entry)
    out(f"  custom: flagged as {custom}; not built (the chain builds catalog decisions only)")
    out(f"  proposal: {folder / name}")
    if "fragment" in entry:
        out(f"  fragment: {folder / entry['fragment']} (kept with the proposal, not built)")
    out(f"  log: {folder / LOG} line {number}")
    old = rebuild.old_build(study)
    page_problems = _finish(root, folder, study, old, [*entries, entry], out)
    out(f"edit: {'FAIL' if page_problems else 'PASS'}")
    return 1 if page_problems else 0
