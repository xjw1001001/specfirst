"""Decision records of either schema version, and the checks the schema cannot make.

PLAN.md section 4.3; ADR-024, decision 2. A catalog version names the
schema of its records in standard/versions.yaml (`Catalog.record_schema`):
version 0, `decision-record`, for `catalog@1` and `catalog@2`; version 1,
`decision-record.v1`, from `catalog@3`. Version 1 splits the field `class`
of version 0 in two: `source`, where the information lives, and `scoring`,
how the reference is scored on it. Version 0 maps one to one (`to_v1`):

    document_rule  ->  document_rule  scored
    house_default  ->  house_default  scored
    study_input    ->  study_input    scored (stated); none (asked)
    gold_quirk     ->  none           rule_choice or reference_error, which the
                                      record's evidence says: given by the caller
    no_gold        ->  none           excluded
    (conflict)     ->  none           as the caller gives it, or none yet

What the code holds besides the schema (decision 2i): the statement of a
catalog record is the rendering of its value in the standard form, and a
record with a `scope` is refused, because no version compiles one yet
(decision 2e).
"""

from __future__ import annotations

from specfirst import schemas
from specfirst.compile.catalog import Catalog
from specfirst.compile.standard_form import StandardForm, StandardFormError, decision_record

V0 = "decision-record"
V1 = "decision-record.v1"
SCORINGS = ("scored", "rule_choice", "reference_error", "excluded")
QUIRKS = ("rule_choice", "reference_error")


class RecordError(ValueError):
    """A record that cannot be moved to version 1 as it stands."""


def make(parsed: dict, doc: str, status: str, source: str, schema: str = V0) -> dict:
    """A record of one parsed statement, citing it, in the schema a catalog names."""
    return decision_record(parsed, doc, status, source, schema)


def provenance(schema: str, klass: str, status: str) -> dict:
    """The fields that say where a record's value comes from, in the schema a catalog
    names: `class` in version 0; `source` and `scoring` in version 1, as `to_v1` maps a
    class that is scored (an asked or conflicting record has the source `none`)."""
    if schema != V1:
        return {"class": klass}
    return {"source": "none" if status in ("asked", "conflict") else klass,
            "scoring": "scored"}


def class_of(record: dict) -> str | None:
    """The class of version 0 that a record of either version stands for: the scorer's
    reading (section 4.5). A record of version 1 gives its source when it is scored and
    not asked, `study_input` when it is asked (an asked record of version 0 has that
    class), `gold_quirk` for a rule choice or a reference error, `no_gold` when it is
    excluded; a conflict has none."""
    if "class" in record:
        return record["class"]
    scoring, status = record.get("scoring"), record.get("status")
    if scoring in QUIRKS:
        return "gold_quirk"
    if scoring == "excluded":
        return "no_gold"
    if status == "conflict":
        return None
    if status == "asked":
        return "study_input"
    source = record.get("source")
    return source if source in ("document_rule", "house_default", "study_input") else None


def answered(record: dict) -> bool:
    """A reader's record of a person's answer: `asked` with the class study_input in
    version 0; `stated` with the source study_input in version 1 (ADR-024, 2b)."""
    if "class" in record:
        return record.get("status") == "asked" and record.get("class") == "study_input"
    return record.get("status") == "stated" and record.get("source") == "study_input"


def to_v1(record: dict, scoring: str | None = None, evidence: list | None = None) -> dict:
    """A record of version 0 as a record of version 1 (ADR-024, decision 2a).

    `scoring` is needed for a gold quirk (rule_choice or reference_error) and
    may be given for a conflict; `evidence` is added to the record.
    """
    record = dict(record)
    klass = record.pop("class", None)
    status = record.get("status")
    if scoring is not None and scoring not in SCORINGS:
        raise RecordError(f"{record.get('id')}: '{scoring}' is not a scoring")
    if status == "conflict":
        if klass is not None:
            raise RecordError(f"{record.get('id')}: a conflict of version 0 has no class")
        source = "none"
    elif klass == "gold_quirk":
        if scoring not in QUIRKS:
            raise RecordError(f"{record.get('id')}: a gold quirk is a rule_choice or a "
                              "reference_error, and its evidence says which")
        source = "none"
    elif klass == "no_gold":
        source, scoring = "none", scoring or "excluded"
    elif klass in ("document_rule", "house_default", "study_input"):
        source = "none" if status == "asked" else klass
        scoring = scoring or "scored"
    else:
        raise RecordError(f"{record.get('id')}: the class '{klass}' is not one of version 0")
    moved = {key: record[key] for key in ("id", "unit", "value", "status") if key in record}
    moved["source"] = source
    if scoring is not None:
        moved["scoring"] = scoring
    for key in ("statement", "citations"):
        if key in record:
            moved[key] = record[key]
    if evidence:
        moved["evidence"] = list(evidence)
    for key in ("binds", "identifiable"):
        if key in record:
            moved[key] = record[key]
    return moved


def statement_problems(catalog: Catalog, record: dict) -> list[str]:
    """A catalog record's statement is the rendering of its value (ADR-024, decision 2i)."""
    name = str(record.get("id"))
    value = record.get("value")
    if name not in catalog.entries or not isinstance(value, dict) or "statement" not in record:
        return []
    try:
        rendered = StandardForm(catalog).render(name, str(record.get("unit")), value)
    except (StandardFormError, KeyError) as error:
        return [f"{name}: its value does not render: {error}"]
    if " ".join(str(record["statement"]).split()) != " ".join(rendered.split()):
        return [f"{name}: the statement {record['statement']!r} is not the rendering of its "
                f"value, {rendered!r}"]
    return []


def problems(catalog: Catalog, record: dict, root=None) -> list[str]:
    """Why a record does not fit the record schema its catalog names, and the code's checks.

    The statement is held for version 1 only: version 0 keeps what it held.
    """
    schema = catalog.record_schema
    found = schemas.problems(schema, record, root=root)
    if schema == V1:
        found += statement_problems(catalog, record)
        if "scope" in record:
            found.append(f"{record.get('id')}: a scope is reserved, and {catalog.label} "
                         "compiles none (ADR-024, decision 2e)")
    return found
