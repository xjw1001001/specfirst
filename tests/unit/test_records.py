"""Decision records of version 0 and 1 (ADR-024, decision 2; specfirst.compile.records)."""

from __future__ import annotations

import json
import shutil

import pytest
import yaml

from specfirst import schemas
from specfirst.compile import catalog as catalog_module
from specfirst.compile import house as house_module
from specfirst.compile import records, versions
from specfirst.compile.compiler import CompileError, compile_decisions

PILOT = "kits/cdiscpilot01/gold/decisions"


def pilot_records(root) -> list[dict]:
    found = []
    for name in ("safety", "efficacy"):
        with open(root / PILOT / f"{name}.jsonl", encoding="ascii") as handle:
            found += [json.loads(line) for line in handle if line.strip()]
    return found


@pytest.fixture(scope="module")
def catalogs(root):
    return {label: catalog_module.load(catalog_module.default_dir(root, label))
            for label in ("catalog@1", "catalog@2", "catalog@3", "catalog@4")}


def test_each_catalog_version_names_its_record_schema(root, catalogs):
    assert catalogs["catalog@1"].record_schema == records.V0
    assert catalogs["catalog@2"].record_schema == records.V0
    assert catalogs["catalog@3"].record_schema == records.V1
    assert versions.record_schema(root, "open-default@3") == records.V1
    assert versions.record_schema(root, "open-default@2") == records.V0
    with pytest.raises(versions.VersionError):
        versions.record_schema(root, "catalog@9")


@pytest.mark.parametrize("plant, expected", [
    (lambda raw: raw["catalogs"]["catalog@3"].update(record="decision-record.v9"),
     "catalog@3: names the record schema 'decision-record.v9'"),
    (lambda raw: raw["catalogs"]["catalog@3"].pop("record"),
     "catalog@3: names the record schema 'none'"),
    (lambda raw: raw["houses"]["open-default@3"].update(record="decision-record.v1"),
     "open-default@3: a house takes the record schema of its catalog"),
])
def test_a_planted_record_schema_of_a_version_fails(root, tmp_path, plant, expected):
    shutil.copytree(root / "standard", tmp_path / "standard")
    path = tmp_path / versions.VERSIONS
    raw = yaml.safe_load(path.read_text(encoding="ascii"))
    plant(raw)
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="ascii")
    problems = versions.frozen_problems(tmp_path)
    assert any(problem.startswith(expected) for problem in problems), problems


@pytest.mark.parametrize("klass, status, scoring, source, scored", [
    ("document_rule", "stated", None, "document_rule", "scored"),
    ("house_default", "default", None, "house_default", "scored"),
    ("study_input", "stated", None, "study_input", "scored"),
    ("study_input", "asked", None, "none", "scored"),
    ("no_gold", "stated", None, "none", "excluded"),
    ("gold_quirk", "asked", "reference_error", "none", "reference_error"),
    (None, "conflict", None, "none", None),
    (None, "conflict", "scored", "none", "scored"),
])
def test_version_0_maps_one_to_one(klass, status, scoring, source, scored):
    record = {"id": "ae.teae.end", "unit": "mod-ae-emergence", "value": None,
              "status": status, "binds": ["adam:ADAE.TRTEMFL"]}
    if klass is not None:
        record["class"] = klass
    moved = records.to_v1(record, scoring=scoring)
    assert "class" not in moved
    assert moved["source"] == source
    assert moved.get("scoring") == scored
    assert moved["binds"] == record["binds"]


@pytest.mark.parametrize("record, scoring", [
    ({"status": "asked", "class": "gold_quirk"}, None),
    ({"status": "asked", "class": "gold_quirk"}, "scored"),
    ({"status": "conflict", "class": "document_rule"}, None),
    ({"status": "stated", "class": "nowhere"}, None),
    ({"status": "stated", "class": "document_rule"}, "half"),
])
def test_a_record_that_does_not_map_is_refused(record, scoring):
    with pytest.raises(records.RecordError):
        records.to_v1({"id": "x.y", "unit": "mod-x", "value": None, **record}, scoring=scoring)


def test_the_pilot_is_on_version_2_and_its_conflicts_of_one_place_have_evidence(root,
                                                                                  catalogs):
    """ADR-024, decision 2d: the pilot's records were of version 1 over catalog@3
    (std-2c2); over catalog@4 they are of version 2 (catalog-4d, part 4d2), 28 of them with
    a review, which version 1 does not have. 11 of its 22 conflicts contradict the
    reference, not a second document: without their evidence they fail the schema, with
    it they hold; so do the three rule choices (the two gold quirks, and from catalog@4 the
    rule of which subjects ADSL holds)."""
    found = pilot_records(root)
    assert [p for record in found for p in records.problems(catalogs["catalog@4"], record,
                                                             root)] == []
    assert sum(1 for record in found if schemas.problems(records.V1, record, root=root)) == 28
    needs_evidence = []
    for record in found:
        bare = {key: value for key, value in record.items() if key != "evidence"}
        if schemas.problems(records.V2, bare, root=root):
            needs_evidence.append(record["id"])
            assert record["evidence"] and (record["status"] == "conflict"
                                           or record["scoring"] == "rule_choice")
    assert sum(record["status"] == "conflict" for record in found) == 22
    assert len(needs_evidence) == 14


def test_a_statement_that_is_not_the_rendering_of_its_value_fails(catalogs):
    catalog = catalogs["catalog@3"]
    record = {"id": "ae.teae.end", "unit": "mod-ae-emergence",
              "value": {"rule": "last_dose_plus_days", "days": 30}}
    from specfirst.compile.standard_form import StandardForm

    rendered = StandardForm(catalog).render("ae.teae.end", "mod-ae-emergence", record["value"])
    assert records.statement_problems(catalog, {**record, "statement": rendered}) == []
    assert records.statement_problems(catalog, {**record, "statement": " " + rendered}) == []
    wrong = rendered.replace("30", "28")
    assert records.statement_problems(catalog, {**record, "statement": wrong})
    assert records.statement_problems(catalog, {**record, "id": "custom:x",
                                                "statement": wrong}) == []


def test_version_1_checks_the_schema_the_statement_and_the_scope(root, catalogs):
    catalog = catalogs["catalog@3"]
    parsed = {"id": "ae.teae.end", "unit": "mod-ae-emergence",
              "value": {"rule": "last_dose_plus_days", "days": 30}, "anchor": "9.2"}
    from specfirst.compile.standard_form import StandardForm

    parsed["statement"] = StandardForm(catalog).render(parsed["id"], parsed["unit"],
                                                       parsed["value"])
    record = records.make(parsed, "sap", "stated", "document_rule", catalog.record_schema)
    assert record["source"] == "document_rule" and record["scoring"] == "scored"
    assert records.problems(catalog, record, root) == []
    assert any("scope is reserved" in problem for problem in
               records.problems(catalog, {**record, "scope": {"output": "Out1"}}, root))
    old = records.make(parsed, "sap", "stated", "document_rule", records.V0)
    assert old["class"] == "document_rule" and "source" not in old
    assert records.problems(catalogs["catalog@2"], old, root) == []
    assert records.problems(catalog, old, root) != []


def test_the_house_defaults_of_version_3_are_records_of_version_1(root, catalogs):
    catalog, house = house_module.load_pair(root, "catalog@3", "open-default@3")
    defaults = house_module.default_decisions(catalog, house)
    assert defaults
    for record in defaults:
        assert record["source"] == "house_default" and "class" not in record
        assert records.problems(catalog, record, root) == []


def test_the_compiler_refuses_a_scope(root):
    catalog, house = house_module.load_pair(root, "catalog@3", "open-default@3")
    defaults = house_module.default_decisions(catalog, house)
    scoped = [{**defaults[0], "scope": {"parameters": ["SYSBP"]}}, *defaults[1:]]
    with pytest.raises(CompileError) as error:
        compile_decisions(catalog, house, scoped, "../house")
    assert any("scope is reserved" in problem for problem in error.value.problems)
