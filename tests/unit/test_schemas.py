"""The shared formats, version 0 (PLAN.md sections 13.2 and 13.4).

Each schema is a valid JSON Schema, accepts its valid examples and rejects
its planted invalid ones (rule R5).
"""

from __future__ import annotations

import json

import pytest
from jsonschema import Draft202012Validator

from specfirst import schemas

EXAMPLES = ("decision-record", "ard", "grid", "graph-node", "graph-edge", "catalog-entry",
            "catalog-entry.v1", "house-defaults", "decision-record.v1", "decision-record.v2",
            "catalog-entry.v2", "house-defaults.v1", "round")


def examples(root, name: str) -> dict:
    path = root / "standard" / "schemas" / "examples" / f"{name}.examples.json"
    with open(path, encoding="ascii") as handle:
        return json.load(handle)


def cases(kind: str) -> list:
    from specfirst.paths import repo_root

    root = repo_root()
    found = []
    for name in EXAMPLES:
        doc = examples(root, name)
        for case in doc[kind]:
            label = f"{name}: {case['name']}"
            found.append(pytest.param(doc["schema"], doc.get("part"), case, id=label))
    return found


@pytest.mark.parametrize("name", schemas.NAMES)
def test_schema_is_a_valid_json_schema(root, name):
    schema = schemas.load(name, root)
    Draft202012Validator.check_schema(schema)
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$id"] == schemas.schema_id(name)


@pytest.mark.parametrize("schema, part, case", cases("valid"))
def test_valid_example_is_accepted(root, schema, part, case):
    assert schemas.problems(schema, case["instance"], part, root) == []


@pytest.mark.parametrize("schema, part, case", cases("invalid"))
def test_planted_defect_is_rejected(root, schema, part, case):
    assert case["why"]
    assert schemas.problems(schema, case["instance"], part, root) != [], case["why"]


@pytest.mark.parametrize("name", EXAMPLES)
def test_every_schema_has_planted_defects(root, name):
    doc = examples(root, name)
    assert len(doc["valid"]) >= 2
    assert len(doc["invalid"]) >= 5


def test_a_graph_line_is_a_node_or_an_edge(root):
    node = examples(root, "graph-node")["valid"][0]["instance"]
    edge = examples(root, "graph-edge")["valid"][0]["instance"]
    assert schemas.problems("graph", node, root=root) == []
    assert schemas.problems("graph", edge, root=root) == []
    assert schemas.problems("graph", {**node, **edge}, root=root) != []


def test_element_ids_are_the_same_in_every_schema(root):
    patterns = {
        schemas.load(name, root)["$defs"]["element_id"]["pattern"]
        for name in ("decision-record", "graph")
    }
    assert len(patterns) == 1


def test_unknown_names_are_errors(root):
    with pytest.raises(KeyError):
        schemas.load("nope", root)
    with pytest.raises(KeyError):
        schemas.validator("graph", "nope", root)


def test_record_version_1_binds_every_element_of_the_graph_and_layout_parts(root):
    """Version 1 keeps the element IDs of version 0 and the graph, and adds the parts of a
    layout, layout:<unit>/<part> (ADR-024, decision 2h)."""
    import re

    old = re.compile(schemas.load("graph", root)["$defs"]["element_id"]["pattern"])
    new = re.compile(schemas.load("decision-record.v1", root)["$defs"]["element_id"]["pattern"])
    for element in ("adam:ADAE.TRTEMFL", "ars:An_01", "cell:Out14-5-01/r1c2", "doc:sap#9.2"):
        assert old.fullmatch(element) and new.fullmatch(element)
    for element in ("layout:tfl-ae-summary/rows", "layout:tfl-demographics/columns"):
        assert new.fullmatch(element) and not old.fullmatch(element)
    for element in ("layout:rows", "layout:ae-summary/rows", "layout:tfl-ae-summary/"):
        assert not new.fullmatch(element)


def test_evidence_of_record_version_1_points_into_the_reference_csr_adam_or_ars(root):
    """The owner's answer of 2026-12-05 (ADR-024): `evidence.in` takes `ars`, the reporting
    event of the reference; a document of the study is still cited, not evidence."""
    quirk = {"id": "ae.related.values", "unit": "mod-ae-emergence",
             "value": {"rule": "stated_list", "values": ["POSSIBLE", "PROBABLE"]},
             "status": "asked", "source": "none", "scoring": "rule_choice", "citations": []}
    for place, anchor in (("csr", "table 14-5.01, page 41"), ("adam", "ADAE.AEREL"),
                          ("ars", "Out14-3-1-1, the data subset Dss02_Related_TEAE")):
        record = {**quirk, "evidence": [{"in": place, "anchor": anchor, "shows": "x"}]}
        assert schemas.problems("decision-record.v1", record, None, root) == [], place
    for place in ("sap", "protocol", "ARS", ""):
        record = {**quirk, "evidence": [{"in": place, "anchor": "9.2", "shows": "x"}]}
        assert schemas.problems("decision-record.v1", record, None, root) != [], place
