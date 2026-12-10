"""P3 of a kit of the scope m1: no ADaM column is unused (ADR-048 decision 6). The check
fails on a planted orphan column and on a conformance rule taken away (rule R5)."""

from __future__ import annotations

import yaml

from specfirst.gen import conformance


def _graph():
    """A small graph: two cells of one output, what they show and read, and derivations."""
    edges = [
        {"type": "shows", "from": "cell:Out/r1/c1", "to": "ard:An_N/Mth/Grp_1"},
        {"type": "shows", "from": "cell:Out/r2/c1", "to": "ard:An_Age/Mth/Grp_1"},
        {"type": "computes", "from": "ard:An_N/Mth/Grp_1", "to": "ars:An_N"},
        {"type": "computes", "from": "ard:An_Age/Mth/Grp_1", "to": "ars:An_Age"},
        {"type": "reads", "from": "ars:An_N", "to": "adam:ADSL.SAFFL"},
        {"type": "reads", "from": "ars:An_Age", "to": "adam:ADSL.AGEGR1"},
        {"type": "derives_from", "from": "adam:ADSL.AGEGR1", "to": "adam:ADSL.AGE"},
        {"type": "derives_from", "from": "adam:ADSL.AGE", "to": "sdtm:DM.AGE"},
        {"type": "decides", "from": "decision:pop.itt.rule", "to": "adam:ADSL.ITTFL"},
    ]
    columns = {"ADSL": ["AGE", "AGEGR1", "ITTFL", "SAFFL", "SUBJID", "USUBJID"]}
    return columns, edges


NAMED = {("ADSL", "SUBJID"): (conformance.PUBLIC_ADAM, "adsl"),
         ("ADSL", "USUBJID"): (conformance.PUBLIC_ADAM, "adsl")}


def test_a_column_on_the_way_of_a_cell_set_by_a_decision_or_named_is_used():
    columns, edges = _graph()
    assert conformance.orphans(columns, edges, {"adam:ADSL.ITTFL"}, NAMED) == []


def test_an_orphan_column_is_reported():
    columns, edges = _graph()
    columns["ADSL"].append("RACEGR9")
    assert conformance.orphans(columns, edges, {"adam:ADSL.ITTFL"}, NAMED) == [
        "adam:ADSL.RACEGR9"]


def test_a_conformance_rule_taken_away_or_a_decision_missing_is_reported():
    columns, edges = _graph()
    fewer = {key: value for key, value in NAMED.items() if key != ("ADSL", "SUBJID")}
    assert conformance.orphans(columns, edges, {"adam:ADSL.ITTFL"}, fewer) == [
        "adam:ADSL.SUBJID"]
    assert conformance.orphans(columns, edges, set(), NAMED) == ["adam:ADSL.ITTFL"]


def test_a_cell_is_the_only_start_of_the_way():
    columns, edges = _graph()
    # An analysis no cell shows reads AGE only through itself: not on the way of a cell.
    edges = [edge for edge in edges if edge["from"] != "cell:Out/r2/c1"]
    assert conformance.orphans(columns, edges, {"adam:ADSL.ITTFL"}, NAMED) == [
        "adam:ADSL.AGE", "adam:ADSL.AGEGR1"]


def test_every_catalog_source_is_a_note_of_the_catalog_that_names_the_column(root):
    with open(root / "standard" / "catalog@3" / "catalog.yaml", encoding="utf-8") as handle:
        deferred = yaml.safe_load(handle)["deferred"]
    for (_, column), (kind, place) in conformance.COLUMNS.items():
        if kind == conformance.CATALOG:
            note = deferred[place[len("deferred: "):]]
            assert column in note and "conformance variable" in " ".join(note.split())


def test_every_source_is_of_a_known_kind():
    kinds = {conformance.CATALOG, conformance.PUBLIC_ADAM, conformance.ADAMIG}
    assert {kind for kind, _ in conformance.COLUMNS.values()} <= kinds
    for (dataset, _), (kind, place) in conformance.COLUMNS.items():
        if kind == conformance.PUBLIC_ADAM:
            assert place == dataset.lower()


def test_a_public_source_names_its_pinned_tag_and_a_judged_one_its_sme_number(root):
    pinned = [line for line in (root / "third_party" / "SOURCES.md").read_text().splitlines()
              if line.startswith("| pharmaverseadam |")]
    assert len(pinned) == 1 and f"Tag {conformance.PUBLIC_ADAM_TAG}." in pinned[0]
    judged = {key for key, (kind, _) in conformance.COLUMNS.items()
              if kind == conformance.ADAMIG}
    assert set(conformance.SME) == judged
    assert len(set(conformance.SME.values())) == len(judged)
    lines = conformance.listing()
    assert len(lines) == len(conformance.COLUMNS)
    assert "ADAE.AETERM: pharmaverseadam v1.4.0, dataset adae" in lines
    assert any(line.startswith("ADSL.RANDFL: ADaMIG") and "(SME-96)" in line
               for line in lines)
