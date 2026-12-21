"""A reader's answers as name/value text, and their reading back into decision records
(issue #41; docs/decisions/ADR-037.md).

A reader that answers through a JSON schema (the structured outputs of the Claude API)
cannot be given the decision record as that schema. The provider's documentation
("JSON Schema limitations" and "Schema complexity limits" of the page "Structured
outputs") allows no `oneOf`, no numeric limit, no string length limit, no array limit
beyond `minItems` 0 or 1, `additionalProperties` only as `false`, and per request at
most 24 optional parameters and 16 parameters with a union type.
`decision-record.v1` uses `oneOf` for `value` and `minLength` for `statement`, and a
typed value per catalog entry needs one union per entry with two alternatives.

So the reader answers in text and the harness reads the text back:

    answer     one decision: `entry`, `unit`, `rule`, `status`, `source`, `slots` as a
               list of {name, value}, `citations` as a list of {doc, anchor, quote}.
               Every field is required and every value is text: no union, no optional
               field. A decision without a value has the rule "" and no slot.
    reply      what one request returns: {"decisions": [answer, ...], "unmapped":
               [{doc, anchor, quote, note}, ...]}
    slot text  the text of a slot value is the one the standard form writes for it
               (specfirst.compile.slots): `30`, `2.5`, `"Week 24"`, `DM.ARM`,
               `18, 65`, records joined by `; `. A text that is not that form of a
               value of the slot's declared type is a problem, never a guess.
    read-back  `record_of`: each slot text is parsed by the type its alternative
               declares, the value is checked and rendered by the standard form
               (`StandardForm.check_value`, `render`), and the record is written with
               the fields a reader writes. A closed name (entry, unit, rule, status,
               source, document, slot name) that differs from a known one only in
               capitalization is read as the known one, and the read-back says so:
               the documentation warns that an `enum` value can come back in another
               capitalization. No other text is changed.

`schema_problems` holds a schema against the documented limits. `conversion` is the
conversion check: every record it is given is turned into an answer and back and must
come back the same, by canonical bytes, in the fields an answer carries; the other
fields of a record (the machine's) are counted by name, and a record outside the
catalog (`custom:`) is counted apart, because no entry declares its slots. No answer
carries a statement: the read-back renders it, and a record whose own statement is not
that rendering is listed. `probes`
makes records from every slot example of a catalog and from texts chosen to break a
converter (two blanks in a row, the separators of a list and of records inside a text).

The answer form is that of record version 1 (`source`; catalog@3 on). A record of
version 0 (`class`) is refused.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

from jsonschema import Draft202012Validator

from specfirst.compile import records as recordsmod
from specfirst.compile.catalog import Alternative, Catalog
from specfirst.compile.slots import Slot, SlotError, check_value, parse_value, render_value
from specfirst.compile.standard_form import StandardForm, StandardFormError
from specfirst.machine.canonical import content_hash, json_text

ANSWER = 1  # the version of the answer form
FIELDS = ("entry", "unit", "rule", "status", "source", "slots", "citations")
SLOT_FIELDS = ("name", "value")
CITATION_FIELDS = ("doc", "anchor", "quote")
UNMAPPED_FIELDS = ("doc", "anchor", "quote", "note")
REPLY_FIELDS = ("decisions", "unmapped")
NO_RULE = ""  # the rule of an answer without a value
# The enums of decision-record.v1 (tests/unit/test_answers.py holds them to the schema).
STATUSES = ("stated", "default", "asked", "conflict", "not_applicable")
SOURCES = ("document_rule", "house_default", "study_input", "none")
# The fields of a record that an answer carries, and those the machine fills or that
# point into the reference: no answer holds them, and the conversion check counts them.
RECORD_FIELDS = ("id", "unit", "value", "status", "source", "citations")
RENDERED = "statement"  # no answer carries it: the read-back renders it from the value
MACHINE_FIELDS = ("binds", "identifiable", "scoring", "separation", "evidence")
# Record version 2 (ADR-029, decision 2): the review, written by a person with a role of the
# catalog, never by an answer; counted with the machine's fields there only, as the check of
# a reader's outputs does (`outputs.MACHINE_FIELDS_V2`; catalog-4d2, the gate read-2c).
MACHINE_FIELDS_V2 = (*MACHINE_FIELDS, "review")
CITATION_MACHINE = ("sha256",)  # the kit's pin fills it (ADR-024, decision 2f)

# The documented limits ("Schema complexity limits", explicit limits).
OPTIONAL_LIMIT = 24
UNION_LIMIT = 16
# "JSON Schema limitations", supported features; annotations are fine.
SUPPORTED = ("type", "properties", "required", "additionalProperties", "items", "enum",
             "const", "anyOf", "allOf", "$ref", "$defs", "definitions", "default", "format",
             "minItems", "pattern", "title", "description", "$schema", "$id")
FORMATS = ("date-time", "time", "date", "duration", "email", "hostname", "uri", "ipv4", "ipv6",
           "uuid")
# "Not supported", by keyword, with the words of the documentation.
NOT_SUPPORTED = {
    "oneOf": "`oneOf` (use `anyOf` instead)",
    "not": "`not`",
    "minimum": "numerical constraints", "maximum": "numerical constraints",
    "exclusiveMinimum": "numerical constraints", "exclusiveMaximum": "numerical constraints",
    "multipleOf": "numerical constraints",
    "minLength": "string constraints", "maxLength": "string constraints",
    "maxItems": "array constraints beyond `minItems` of 0 or 1",
    "uniqueItems": "array constraints beyond `minItems` of 0 or 1",
    "contains": "array constraints beyond `minItems` of 0 or 1",
    "minContains": "array constraints beyond `minItems` of 0 or 1",
    "maxContains": "array constraints beyond `minItems` of 0 or 1",
    "prefixItems": "array constraints beyond `minItems` of 0 or 1",
}
_PATTERN_NOT_SUPPORTED = (
    (re.compile(r"\\[1-9]"), "a backreference"),
    (re.compile(r"\(\?<?[=!]"), "a lookahead or lookbehind assertion"),
    (re.compile(r"\\[bB]"), "a word boundary"),
)


class AnswerError(ValueError):
    """A record cannot be written as an answer."""


# ---- the schema of a reply ---------------------------------------------------------------


def _text() -> dict:
    return {"type": "string"}


def _closed(values: Iterable[str]) -> dict:
    return {"type": "string", "enum": list(values)}


def _object(properties: dict) -> dict:
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def reply_schema(catalog: Catalog, keys: Iterable[tuple[str, str]],
                 docs: Iterable[str]) -> dict:
    """The JSON schema of a reply to a task: the decisions `keys` (entry, unit), citing
    the documents `docs`. The closed names are enums; a rule and a slot name are text,
    because which ones fit depends on the entry, and that would be a union per entry."""
    keys = tuple(keys)
    entries = list(dict.fromkeys(entry for entry, _ in keys))
    units = list(dict.fromkeys(unit for _, unit in keys))
    documents = list(dict.fromkeys(docs))
    if not entries or not documents:
        raise AnswerError("a reply schema needs at least one decision and one document")
    answer = _object({
        "entry": _closed(entries),
        "unit": _closed(units),
        "rule": _text(),
        "status": _closed(STATUSES),
        "source": _closed(SOURCES),
        "slots": {"type": "array", "items": _object({"name": _text(), "value": _text()})},
        "citations": {"type": "array", "items": _object({
            "doc": _closed(documents), "anchor": _text(), "quote": _text()})},
    })
    unmapped = _object({"doc": _closed(documents), "anchor": _text(), "quote": _text(),
                        "note": _text()})
    return _object({"decisions": {"type": "array", "items": answer},
                    "unmapped": {"type": "array", "items": unmapped}})


def schema_sha256(schema: dict) -> str:
    return content_hash(schema)


def _nodes(schema: object, where: str = "#") -> Iterable[tuple[str, dict]]:
    """Every schema object of a schema, with its place."""
    if not isinstance(schema, dict):
        return
    yield where, schema
    for key in ("properties", "$defs", "definitions"):
        for name, child in (schema.get(key) or {}).items():
            yield from _nodes(child, f"{where}/{key}/{name}")
    for key in ("anyOf", "allOf", "oneOf"):
        for index, child in enumerate(schema.get(key) or []):
            yield from _nodes(child, f"{where}/{key}/{index}")
    for key in ("items", "not", "if", "then", "else", "contains", "additionalProperties",
                "propertyNames"):
        if isinstance(schema.get(key), dict):
            yield from _nodes(schema[key], f"{where}/{key}")


def _recursive(schema: dict) -> list[str]:
    """The definitions of a schema that reach themselves through `$ref`."""
    defs = {f"#/{key}/{name}": child for key in ("$defs", "definitions")
            for name, child in (schema.get(key) or {}).items()}
    reach = {name: {node["$ref"] for _, node in _nodes(child) if "$ref" in node}
             for name, child in defs.items()}
    found = []
    for name in sorted(defs):
        seen, todo = set(), list(reach[name])
        while todo:
            ref = todo.pop()
            if ref in seen:
                continue
            seen.add(ref)
            todo += list(reach.get(ref, ()))
        if name in seen:
            found.append(name)
    return found


def schema_counts(schema: dict) -> dict[str, int]:
    """The optional parameters and the parameters with a union type of a schema, as the
    documentation counts them: a property not listed in `required`; a schema that uses
    `anyOf` or an array of types."""
    optional = unions = 0
    for _, node in _nodes(schema):
        properties = node.get("properties")
        if isinstance(properties, dict):
            optional += len(set(properties) - set(node.get("required") or []))
        if "anyOf" in node or isinstance(node.get("type"), list):
            unions += 1
    return {"optional": optional, "unions": unions}


def schema_problems(schema: dict) -> list[str]:
    """Why a schema does not keep the documented limits of structured outputs."""
    found = []
    for where, node in _nodes(schema):
        for key in node:
            if key in NOT_SUPPORTED:
                found.append(f"{where}: `{key}`: not supported ({NOT_SUPPORTED[key]})")
            elif key not in SUPPORTED:
                found.append(f"{where}: `{key}` is not among the supported features")
        if node.get("type") == "object" or "properties" in node:
            if node.get("additionalProperties") is not False:
                found.append(f"{where}: an object must set `additionalProperties` to false")
        if "minItems" in node and node["minItems"] not in (0, 1):
            found.append(f"{where}: `minItems` {node['minItems']}: only 0 and 1 are "
                         "supported")
        if "format" in node and node["format"] not in FORMATS:
            found.append(f"{where}: the format `{node['format']}` is not supported")
        if "anyOf" in node and ("type" in node or "properties" in node):
            found.append(f"{where}: `anyOf` in the same schema object as `type` or "
                         "`properties`")
        members = node.get("allOf") or []
        if len(members) > 1 and any(isinstance(m, dict) and {"$ref", "anyOf", "allOf"} & set(m)
                                    for m in members):
            found.append(f"{where}: `allOf` with two or more schemas, one of which directly "
                         "contains `$ref`, `anyOf` or `allOf`")
        types = {json_text(m["type"]) for m in members if isinstance(m, dict) and "type" in m}
        if len(types) > 1:
            found.append(f"{where}: `allOf` with schemas that conflict (different types)")
        if isinstance(node.get("$ref"), str) and not node["$ref"].startswith("#"):
            found.append(f"{where}: an external `$ref`")
        values = list(node.get("enum") or []) + ([node["const"]] if "const" in node else [])
        if any(isinstance(value, (dict, list)) for value in values):
            found.append(f"{where}: complex types within an enum")
        folded = Counter(value.lower() for value in node.get("enum") or []
                         if isinstance(value, str))
        twice = sorted(value for value, count in folded.items() if count > 1)
        if twice:
            found.append(f"{where}: enum values that differ only in capitalization: "
                         + ", ".join(twice))
        if isinstance(node.get("pattern"), str):
            for pattern, what in _PATTERN_NOT_SUPPORTED:
                if pattern.search(node["pattern"]):
                    found.append(f"{where}: the pattern uses {what}")
    found += [f"{name}: a recursive schema" for name in _recursive(schema)]
    counts = schema_counts(schema)
    if counts["optional"] > OPTIONAL_LIMIT:
        found.append(f"{counts['optional']} optional parameters; the limit is "
                     f"{OPTIONAL_LIMIT} per request")
    if counts["unions"] > UNION_LIMIT:
        found.append(f"{counts['unions']} parameters with a union type; the limit is "
                     f"{UNION_LIMIT} per request")
    return found


# ---- a record as an answer ---------------------------------------------------------------


def is_custom(record: dict) -> bool:
    """A decision outside the catalog: no entry declares its slots."""
    return str(record.get("id")).startswith("custom:")


def answer_of(record: dict, catalog: Catalog) -> dict:
    """The answer that reads back as the reader's fields of a record of the catalog."""
    if "class" in record:
        raise AnswerError(f"{record.get('id')}: a record of version 0 (`class`); the answer "
                          f"form is that of {recordsmod.V1}")
    entry_id, unit = record.get("id"), record.get("unit")
    if entry_id not in catalog.entries:
        raise AnswerError(f"{entry_id}: not an entry of {catalog.label}")
    for name in ("status", "source"):
        if not isinstance(record.get(name), str):
            raise AnswerError(f"{entry_id}: no {name}")
    value = record.get("value")
    if value is None:
        rule, slots = NO_RULE, []
    else:
        try:
            alternative = StandardForm(catalog).check_value(entry_id, unit, value)
            slots = [{"name": slot.name, "value": render_value(slot, value[slot.name])}
                     for slot in alternative.slots]
        except (StandardFormError, SlotError) as error:
            raise AnswerError(f"{entry_id} ({unit}): {error}") from None
        rule = alternative.id
    citations = []
    for citation in record.get("citations") or []:
        extra = set(citation) - set(CITATION_FIELDS) - set(CITATION_MACHINE)
        if extra or not all(isinstance(citation.get(key), str) for key in CITATION_FIELDS):
            raise AnswerError(f"{entry_id}: a citation is doc, anchor and quote as text; "
                              f"got {sorted(citation)}")
        citations.append({key: citation[key] for key in CITATION_FIELDS})
    return {"entry": entry_id, "unit": unit, "rule": rule, "status": record["status"],
            "source": record["source"], "slots": slots, "citations": citations}


# ---- an answer read back -----------------------------------------------------------------


@dataclass
class Read:
    """An answer read back: the record, or why there is none; and what was read without
    regard to capitalization."""

    record: dict | None
    notes: list[dict] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


def _closed_name(name: str, got: object, allowed: Iterable[str], read: Read) -> str | None:
    """A closed name: exactly, or the one known name that differs in capitalization only
    (recorded in `read.notes`); else a problem."""
    allowed = list(allowed)
    if not isinstance(got, str):
        read.problems.append(f"`{name}` is not text: {got!r}")
        return None
    if got in allowed:
        return got
    same = [known for known in allowed if known.lower() == got.lower()]
    if len(same) == 1:
        read.notes.append({"field": name, "got": got, "read_as": same[0]})
        return same[0]
    shown = ", ".join(allowed[:12]) + (", ..." if len(allowed) > 12 else "")
    read.problems.append(f"`{name}` is '{got}', not one of {shown}")
    return None


def _shape(value: object, fields: tuple[str, ...], what: str, read: Read) -> bool:
    if not isinstance(value, dict) or sorted(value) != sorted(fields):
        got = sorted(value) if isinstance(value, dict) else type(value).__name__
        read.problems.append(f"{what} has exactly the fields {', '.join(fields)}; got {got}")
        return False
    return True


def _slots(given: list, alternative: Alternative, read: Read) -> dict | None:
    """The slots of an answer as typed values, by the declaration of the alternative."""
    declared = {slot.name: slot for slot in alternative.slots}
    values: dict[str, object] = {}
    for item in given:
        if not _shape(item, SLOT_FIELDS, "a slot", read):
            return None
        name = _closed_name("slot name", item["name"], declared, read)
        if name is None:
            return None
        if name in values:
            read.problems.append(f"slot '{name}' is given twice")
            return None
        text = item["value"]
        if not isinstance(text, str):
            read.problems.append(f"slot '{name}': the value is not text: {text!r}")
            return None
        slot: Slot = declared[name]
        try:
            value, end = parse_value(slot, text, 0)
        except SlotError as error:
            read.problems.append(f"{error} (type {slot.type}, text {text!r})")
            return None
        if end != len(text):
            read.problems.append(f"slot '{name}': the text goes on after the value of type "
                                 f"{slot.type} at position {end}: {text!r}")
            return None
        values[name] = value
    missing = sorted(set(declared) - set(values))
    if missing:
        read.problems.append(f"{alternative.id} needs the slots {sorted(declared)}; "
                             f"missing: {', '.join(missing)}")
        return None
    return values


def record_of(answer: object, catalog: Catalog, docs: Iterable[str] | None = None) -> Read:
    """An answer as a decision record with the fields a reader writes. `docs`, when
    given, are the documents a citation may name."""
    read = Read(None)
    if not _shape(answer, FIELDS, "an answer", read):
        return read
    assert isinstance(answer, dict)
    entry_id = _closed_name("entry", answer["entry"], catalog.entries, read)
    if entry_id is None:
        return read
    entry = catalog.entries[entry_id]
    unit = _closed_name("unit", answer["unit"], entry.units, read)
    status = _closed_name("status", answer["status"], STATUSES, read)
    source = _closed_name("source", answer["source"], SOURCES, read)
    given = answer["slots"]
    if not isinstance(given, list):
        read.problems.append("`slots` is not a list")
    value: dict | None = None
    statement = None
    if answer["rule"] == NO_RULE:
        if given:
            read.problems.append("an answer without a rule has no slots")
    elif isinstance(given, list):
        rule = _closed_name("rule", answer["rule"], [a.id for a in entry.alternatives], read)
        if rule is not None:
            slots = _slots(given, entry.alternative(rule), read)
            if slots is not None and unit is not None:
                value = {"rule": rule, **slots}
                try:
                    statement = StandardForm(catalog).render(entry_id, unit, value)
                except StandardFormError as error:
                    read.problems.append(str(error))
    citations = []
    known = list(docs) if docs is not None else None
    if not isinstance(answer["citations"], list):
        read.problems.append("`citations` is not a list")
    else:
        for citation in answer["citations"]:
            if not _shape(citation, CITATION_FIELDS, "a citation", read):
                continue
            doc = citation["doc"]
            if known is not None:
                doc = _closed_name("doc", doc, known, read)
            if not all(isinstance(citation[key], str) for key in CITATION_FIELDS):
                read.problems.append("a citation is doc, anchor and quote as text")
            elif doc is not None:
                citations.append({"doc": doc, "anchor": citation["anchor"],
                                  "quote": citation["quote"]})
    if read.problems:
        return read
    record: dict = {"id": entry_id, "unit": unit, "value": value, "status": status,
                    "source": source}
    if statement is not None:
        record["statement"] = statement
    record["citations"] = citations
    read.record = record
    return read


@dataclass
class ReplyRead:
    """A reply read back: the records, the unmapped lines, what was read without regard
    to capitalization, and every problem with its place."""

    records: list[dict] = field(default_factory=list)
    unmapped: list[dict] = field(default_factory=list)
    notes: list[dict] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    decisions: int = 0


def read_reply(reply: object, catalog: Catalog, docs: Iterable[str]) -> ReplyRead:
    """The decisions and unmapped lines of a reply. An answer that cannot be read back
    gives a problem and no record; it is never replaced by anything."""
    found = ReplyRead()
    docs = list(docs)
    if not isinstance(reply, dict) or sorted(reply) != sorted(REPLY_FIELDS) or not all(
            isinstance(reply[key], list) for key in REPLY_FIELDS):
        found.problems.append("a reply is an object with the lists `decisions` and `unmapped`")
        return found
    found.decisions = len(reply["decisions"])
    for index, answer in enumerate(reply["decisions"]):
        read = record_of(answer, catalog, docs)
        where = f"decisions[{index}]"
        if isinstance(answer, dict):
            where += f" ({answer.get('entry')}, {answer.get('unit')})"
        found.notes += [{"where": where, **note} for note in read.notes]
        found.problems += [f"{where}: {problem}" for problem in read.problems]
        if read.record is not None:
            found.records.append(read.record)
    for index, line in enumerate(reply["unmapped"]):
        read = Read(None)
        where = f"unmapped[{index}]"
        if _shape(line, UNMAPPED_FIELDS, "an unmapped line", read):
            doc = _closed_name("doc", line["doc"], docs, read)
            if not all(isinstance(line[key], str) for key in UNMAPPED_FIELDS):
                read.problems.append("an unmapped line is doc, anchor, quote and note as text")
            elif doc is not None:
                found.unmapped.append({**line, "doc": doc})
        found.notes += [{"where": where, **note} for note in read.notes]
        found.problems += [f"{where}: {problem}" for problem in read.problems]
    return found


# ---- the conversion check ----------------------------------------------------------------


def reader_part(record: dict) -> dict:
    """The fields of a record that an answer carries, as the read-back writes them: a
    record without `citations` has none, and a citation is doc, anchor and quote. The
    statement is not among them: it is the rendering of the value."""
    part = {key: record[key] for key in RECORD_FIELDS if key in record}
    part["citations"] = [{key: citation[key] for key in CITATION_FIELDS if key in citation}
                         for citation in record.get("citations") or []]
    return part


@dataclass
class Conversion:
    """The result of the conversion check on a list of records."""

    records: int = 0
    same: int = 0
    custom: int = 0
    statements: list[str] = field(default_factory=list)  # own statement, not the rendering
    other_fields: Counter = field(default_factory=Counter)  # the machine's, by name
    slot_types: Counter = field(default_factory=Counter)  # of the slots converted
    problems: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        """Every record of the catalog came back the same in what an answer carries."""
        return not self.problems and self.same + self.custom == self.records

    @property
    def exact(self) -> bool:
        """And every statement a record holds is the rendering of its value."""
        return self.passed and not self.statements

    def lines(self, name: str) -> list[str]:
        types = ", ".join(f"{kind} {count}" for kind, count in sorted(self.slot_types.items()))
        others = ", ".join(f"{key} {count}" for key, count in sorted(self.other_fields.items()))
        return [f"{name}: {self.records} records; {self.same} came back the same; "
                f"{self.custom} outside the catalog (custom:), not converted; "
                f"{len(self.problems)} problems; {len(self.statements)} with a statement of "
                "their own that is not the rendering of the value",
                f"  slots converted: {types or 'none'}",
                f"  fields no answer carries (counted, left as they are): {others or 'none'}",
                *[f"  {problem}" for problem in self.problems[:20]],
                *[f"  {line}" for line in self.statements[:20]]]


def conversion(records: Iterable[dict], catalog: Catalog,
               to_answer: Callable[[dict, Catalog], dict] = answer_of,
               to_record: Callable[..., Read] = record_of) -> Conversion:
    """Every record to an answer and back: the canonical bytes of what comes back are
    those of the reader's part of the record. The answer also fits the reply schema of
    its own decision and documents. A record's own statement is compared, character by
    character, with the rendering the read-back writes, and listed when it differs.
    `to_answer` and `to_record` are the converters under test (a planted one must fail
    here, rule R5)."""
    done = Conversion()
    form = StandardForm(catalog)
    machine = (MACHINE_FIELDS_V2 if catalog.record_schema in recordsmod.REVIEWED
               else MACHINE_FIELDS)
    for number, record in enumerate(records, start=1):
        done.records += 1
        where = f"record {number} ({record.get('id')}, {record.get('unit')})"
        if is_custom(record):
            done.custom += 1
            continue
        unknown = sorted(set(record) - set(RECORD_FIELDS) - set(machine) - {RENDERED})
        if unknown:
            done.problems.append(f"{where}: the fields {', '.join(unknown)} are neither an "
                                 "answer's nor the machine's")
            continue
        try:
            answer = to_answer(record, catalog)
        except AnswerError as error:
            done.problems.append(f"{where}: no answer: {error}")
            continue
        docs = sorted({citation.get("doc") for citation in record.get("citations") or []})
        schema = reply_schema(catalog, [(record["id"], record["unit"])], docs or ["none"])
        errors = sorted(Draft202012Validator(schema).iter_errors(
            {"decisions": [answer], "unmapped": []}), key=lambda e: list(e.path))
        if errors:
            done.problems.append(f"{where}: the answer does not fit the reply schema: "
                                 f"{errors[0].message}")
            continue
        read = to_record(answer, catalog, docs)
        if read.record is None or read.notes:
            done.problems.append(f"{where}: not read back: "
                                 + "; ".join(read.problems or [str(read.notes)]))
            continue
        wanted = reader_part(record)
        got = {key: value for key, value in read.record.items() if key != RENDERED}
        if json_text(got) != json_text(wanted):
            differ = sorted(key for key in set(wanted) | set(got)
                            if json_text(wanted.get(key)) != json_text(got.get(key)))
            first = differ[0]
            done.problems.append(
                f"{where}: came back different in {', '.join(differ)}: {first} was "
                f"{json_text(wanted.get(first))[:160]}, is {json_text(got.get(first))[:160]}")
            continue
        done.same += 1
        own, rendered = record.get(RENDERED), read.record.get(RENDERED)
        if own is None and rendered is not None:
            done.other_fields["(no `statement` field: rendered)"] += 1
        elif own != rendered:
            done.statements.append(f"{where}: the statement {own!r} is not the rendering "
                                   f"{rendered!r}")
        done.other_fields.update(key for key in record if key in machine)
        if "citations" not in record:
            done.other_fields["(no `citations` field: read as none)"] += 1
        if any(key in CITATION_MACHINE for citation in record.get("citations") or []
               for key in citation):
            done.other_fields["citations.sha256"] += 1
        if record.get("value") is not None:
            alternative = form.check_value(record["id"], record["unit"], record["value"])
            done.slot_types.update(slot.type for slot in alternative.slots)
    return done


# Texts chosen to break a converter: two blanks in a row (issue #41), the separator of a
# list and of records inside an item, what reads as a number or a name, a brace.
HARD_TEXTS = ("SCREENING  1", "Week 2, Day 1", "x; y", "30", "-0.50", "DM.ARM", "{days}",
              "a  b   c", "It's 100% #1")


def _hard(slot: Slot, example: object) -> list[object]:
    """Values of a slot with a hard text in every place a text stands."""
    found: list[object] = []
    for text in HARD_TEXTS:
        if slot.type == "text":
            value: object = text
        elif slot.item_type == "text":
            value = [text, "plain"]
        elif slot.type == "records" and any(kind == "text" for _, kind in slot.fields):
            value = [{name: (text if kind == "text" else item[name])
                      for name, kind in slot.fields} for item in example[:1]]
        else:
            continue
        try:
            check_value(slot, value)
        except SlotError:
            continue  # the slot's own rules (its choices) refuse this text
        found.append(value)
    return found


def probes(catalog: Catalog) -> list[dict]:
    """Records made to try a converter: for every alternative of every entry, in its
    first unit, one record per example of its slots, and one per hard text that a slot
    of text accepts. The records are valid values of the catalog; they come from no
    study."""
    form = StandardForm(catalog)
    made = []

    def add(entry_id: str, unit: str, value: dict) -> None:
        try:
            statement = form.render(entry_id, unit, value)
        except StandardFormError:
            return
        made.append({"id": entry_id, "unit": unit, "value": value, "status": "stated",
                     "source": "document_rule", "statement": statement,
                     "citations": [{"doc": "sap", "anchor": "1/p1",
                                    "quote": "Two  blanks, a comma; and a \"quote\"."}]})

    for entry in catalog.entries.values():
        unit = entry.units[0]
        for alternative in entry.alternatives:
            slots = alternative.slots
            if not slots:
                add(entry.id, unit, {"rule": alternative.id})
                continue
            most = max(len(slot.examples) for slot in slots)
            for index in range(most):
                add(entry.id, unit, {"rule": alternative.id, **{
                    slot.name: slot.examples[min(index, len(slot.examples) - 1)]
                    for slot in slots}})
            for slot in slots:
                for value in _hard(slot, slot.examples[0]):
                    add(entry.id, unit, {"rule": alternative.id, **{
                        other.name: other.examples[0] for other in slots}, slot.name: value})
    return made


def has_text(slot: Slot) -> bool:
    """Whether a value of the slot holds free text anywhere."""
    return (slot.type == "text" or slot.item_type == "text"
            or (slot.type == "records" and any(kind == "text" for _, kind in slot.fields)))


