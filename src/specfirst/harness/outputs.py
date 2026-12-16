"""Whether the output files of a run are valid (docs/decisions/ADR-010.md, decision 6).

    out/decisions.jsonl   every line a decision record of the schema the catalog
                          names (version 1 from catalog@3: `scoring` is filled with
                          `scored` before the check); one of the decisions the task
                          asks for; a value the standard form renders for that entry
                          and unit; no `binds` and no `identifiable`, nor in version 1
                          `scoring` or `separation` (the compiler and the machine fill
                          them, PLAN.md section 4.3); every citation names a document
                          the run may cite and an anchor that stands in it, or in
                          version 1 an answered ask of the run about the decision
                          (`answers`, `ask-<n>`; ADR-024, 2c) or a person's input the
                          task holds (`answers`, `person/<item>`; ADR-031, decision
                          7); one record per decision
    out/questions.jsonl   every line names a catalog entry and a question; the ask
                          log of the run, line for line
    out/unmapped.jsonl    every line names a document the run may cite and an anchor
                          that stands in it

All three files exist; each may be empty. Whether a quote stands inside its
anchor, and whether a value is right, is the reading score's to say, not
this module's. `bin/check` prints these problems to the reader.
"""

from __future__ import annotations

import json
from pathlib import Path

from specfirst import schemas
from specfirst.compile import records as recordsmod
from specfirst.compile.catalog import Catalog
from specfirst.compile.standard_form import StandardForm, StandardFormError
from specfirst.harness import task as tasks
from specfirst.score.reading import Documents

MACHINE_FIELDS = ("binds", "identifiable")
# Record version 1 (ADR-024, decision 2): how the reference is scored, and the class of
# separation, are the machine's too; a reader's record is checked with `scoring: scored`.
MACHINE_FIELDS_V1 = (*MACHINE_FIELDS, "scoring", "separation")
# Record version 2 (ADR-029, decision 2): a review is a person's, by a role of the
# catalog, never a reader's (catalog-4d).
MACHINE_FIELDS_V2 = (*MACHINE_FIELDS_V1, "review")
ANSWERS = "answers"  # the document a person's answer is cited from (ADR-024, 2c)


def split_lines(text: str) -> list[str]:
    """The lines of a file of JSON lines a run wrote (its outputs, the CLI's transcript):
    split at "\\n" only, a trailing "\\r" dropped. Not `str.splitlines`, which also breaks
    at U+2028, U+2029 and U+0085, characters JSON lets stand in a string (review of
    read-3a, third pass, K21; ADR-038, second amendment)."""
    return [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]


def _lines(path: Path, name: str, found: list[str]) -> list[tuple[int, dict]]:
    if not path.is_file():
        found.append(f"{name}: missing")
        return []
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as error:
        found.append(f"{name}: not UTF-8 ({error.reason})")
        return []
    records = []
    for number, line in enumerate(split_lines(text), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as error:
            found.append(f"{name}:{number}: not JSON ({error.msg})")
            continue
        except RecursionError:  # review of read-3a, fourth pass, K28
            found.append(f"{name}:{number}: not JSON (nested deeper than the decoder goes)")
            continue
        except ValueError:  # an integer of more than 4300 digits (fifth pass, K32)
            found.append(f"{name}:{number}: not JSON (a number longer than the decoder "
                         "converts)")
            continue
        if not isinstance(record, dict):
            found.append(f"{name}:{number}: not a JSON object")
            continue
        records.append((number, record))
    return records


def _cites(where: str, doc: object, anchor: object, documents: Documents) -> list[str]:
    if doc not in documents.texts:
        return [f"{where}: cites the document '{doc}'; a run cites "
                + ", ".join(sorted(documents.texts))]
    if not isinstance(anchor, str) or documents.span(str(doc), anchor) is None:
        return [f"{where}: the document '{doc}' has no anchor '{anchor}'"]
    return []


def _answer_problems(where: str, record: dict, anchor: object,
                     asks: list[dict] | None, person: tuple[str, ...] = ()) -> list[str]:
    """A citation of a person's answer names an answered ask of the run about its
    decision: `ask-<n>`, the number of the ask in the run's log. Or it names a person's
    input that the task holds: `person/<item>` (the input sets `person` and `extra`)."""
    if isinstance(anchor, str) and anchor.startswith("person/"):
        held = [tasks.PERSON_ANCHOR.format(name=name) for name in person]
        return [] if anchor in held else [
            f"{where}: cites the person's input '{anchor}'; the task holds "
            f"{', '.join(held) or 'none'}"]
    if asks is None:
        return [] if isinstance(anchor, str) and anchor.startswith("ask-") else [
            f"{where}: an answer is cited by its ask, ask-<n>, not '{anchor}'"]
    fit = [f"ask-{a.get('n')}" for a in asks if a.get("answered")
           and a.get("decision") == record.get("id") and a.get("unit") == record.get("unit")]
    if anchor not in fit:
        return [f"{where}: cites the answer '{anchor}'; the answered asks of the run about "
                f"{record.get('id')} ({record.get('unit')}) are {', '.join(fit) or 'none'}"]
    return []


def _key_problem(where: str, record: dict, wanted: set[tuple[str, str]],
                 seen: set[tuple[str, str]]) -> str | None:
    """A record of a key the task does not ask, or a second record of a key: the problems
    that change which decisions the scorer reads (ADR-037, decision 15)."""
    key = (str(record.get("id")), str(record.get("unit")))
    if key not in wanted:
        return f"{where}: {key[0]} ({key[1]}) is not a decision this task asks for"
    if key in seen:
        return f"{where}: a second record of {key[0]} ({key[1]})"
    seen.add(key)
    return None


def key_problems(out_dir: Path, keys: tuple[tuple[str, str], ...]) -> list[str]:
    """Of the problems of out/decisions.jsonl, those of its keys only: a key the task does
    not ask, a second record of a key. They void a run of the API reader; every other
    problem leaves it scored, as a run of the CLI reader is (ADR-037, decision 15)."""
    found: list[str] = []
    wanted, seen = set(keys), set()
    for number, record in _lines(out_dir / "decisions.jsonl", "decisions.jsonl", []):
        problem = _key_problem(f"decisions.jsonl:{number}", record, wanted, seen)
        if problem:
            found.append(problem)
    return found


def decision_problems(records: list[tuple[int, dict]], catalog: Catalog,
                      keys: tuple[tuple[str, str], ...], documents: Documents,
                      asks: list[dict] | None = None,
                      person: tuple[str, ...] = ()) -> list[str]:
    form = StandardForm(catalog)
    wanted = set(keys)
    seen: set[tuple[str, str]] = set()
    found = []
    v1 = recordsmod.split(catalog.record_schema)
    machine = (MACHINE_FIELDS_V2 if catalog.record_schema in recordsmod.REVIEWED
               else MACHINE_FIELDS_V1 if v1 else MACHINE_FIELDS)
    for number, record in records:
        where = f"decisions.jsonl:{number}"
        checked = ({**record, "scoring": "scored"} if v1 and "scoring" not in record
                   and record.get("status") != "conflict" else record)
        found += [f"{where}: {problem}" for problem in schemas.problems(catalog.record_schema,
                                                                       checked)]
        key = (str(record.get("id")), str(record.get("unit")))
        problem = _key_problem(where, record, wanted, seen)
        if problem:
            found.append(problem)
        for field in machine:
            if field in record:
                found.append(f"{where}: `{field}` is filled by the machine, not the reader")
        value = record.get("value")
        if key in wanted and value is not None:
            try:
                form.render(key[0], key[1], value)
            except (StandardFormError, KeyError, TypeError, ValueError) as error:
                found.append(f"{where}: the value is not one of {key[0]}: {error}")
        for index, citation in enumerate(record.get("citations") or []):
            if isinstance(citation, dict) and v1 and citation.get("doc") == ANSWERS:
                found += _answer_problems(f"{where}: citation {index + 1}", record,
                                          citation.get("anchor"), asks, person)
            elif isinstance(citation, dict):
                found += _cites(f"{where}: citation {index + 1}", citation.get("doc"),
                                citation.get("anchor"), documents)
    return found


def question_problems(records: list[tuple[int, dict]], catalog: Catalog,
                      asks: list[dict] | None) -> list[str]:
    found = []
    for number, record in records:
        where = f"questions.jsonl:{number}"
        if record.get("decision") not in catalog.entries:
            found.append(f"{where}: the catalog has no entry '{record.get('decision')}'")
        if not isinstance(record.get("question"), str) or not record["question"].strip():
            found.append(f"{where}: no question")
    if asks is not None:
        given = [(r.get("decision"), r.get("unit"), r.get("question")) for _, r in records]
        logged = [(a.get("decision"), a.get("unit"), a.get("question")) for a in asks]
        if given != logged:
            found.append(f"questions.jsonl: {len(given)} lines, the ask log of the run has "
                         f"{len(logged)}; they must be the same questions in the same order")
    return found


def unmapped_problems(records: list[tuple[int, dict]], documents: Documents) -> list[str]:
    found = []
    for number, record in records:
        found += _cites(f"unmapped.jsonl:{number}", record.get("doc"), record.get("anchor"),
                        documents)
    return found


def problems(out_dir: Path, catalog: Catalog, keys: tuple[tuple[str, str], ...],
             documents: Documents, asks: list[dict] | None = None,
             person: tuple[str, ...] = ()) -> list[str]:
    """Why the files of `out_dir` are not valid output files of the task. `person` names
    the person's inputs the task holds (`task.Inputs.person`)."""
    found: list[str] = []
    decisions = _lines(out_dir / "decisions.jsonl", "decisions.jsonl", found)
    questions = _lines(out_dir / "questions.jsonl", "questions.jsonl", found)
    unmapped = _lines(out_dir / "unmapped.jsonl", "unmapped.jsonl", found)
    found += decision_problems(decisions, catalog, keys, documents, asks, person)
    found += question_problems(questions, catalog, asks)
    found += unmapped_problems(unmapped, documents)
    return found


def task_documents(task_dir: Path) -> Documents:
    """The documents a reader cites, from a task folder (a task of a real study may lack
    the protocol)."""
    return Documents({doc: (task_dir / path).read_text(encoding="ascii")
                      for doc, path in tasks.DOCUMENTS.items() if (task_dir / path).is_file()})


def records_read(path: Path) -> int | None:
    """How many lines of an output file are JSON objects (blank lines aside): what the
    scorer reads back of it (`read`); None when the file is missing or not UTF-8 (review
    of read-3a, K11; ADR-038, amendment of K11 to K14)."""
    if not path.is_file():
        return None
    try:
        path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None
    return len(_lines(path, path.name, []))


def read(out_dir: Path, name: str) -> list[dict]:
    """The records of an output file (an empty list when it is missing)."""
    found: list[str] = []
    return [record for _, record in _lines(out_dir / name, name, found)]
