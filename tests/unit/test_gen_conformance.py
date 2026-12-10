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
    judged = {f"{dataset}.{column}" for (dataset, column), (kind, _)
              in conformance.COLUMNS.items() if kind == conformance.ADAMIG}
    assert conformance.SME == "SME-93" and len(judged) == 6
    lines = conformance.listing()
    assert len(lines) == len(conformance.COLUMNS)
    assert "ADAE.AETERM: pharmaverseadam v1.4.0, dataset adae" in lines
    assert {line.split(":")[0] for line in lines if line.endswith("(SME-93)")} == judged


def test_a_named_column_the_rule_of_the_layers_counts_as_used_is_reported():
    """SME-85 (ADR-046 decision 1): a column made from one a decision sets, and a column
    an analysis no cell shows reads, are used; a name in the list must not cover them."""
    columns, edges = _graph()
    columns["ADSL"] += ["ITTFLN", "AGEU"]
    edges += [{"type": "derives_from", "from": "adam:ADSL.ITTFLN", "to": "adam:ADSL.ITTFL"},
              {"type": "reads", "from": "ars:An_Unshown", "to": "adam:ADSL.AGEU"}]
    named = {**NAMED, ("ADSL", "ITTFLN"): (conformance.ADAMIG, "a numeric flag"),
             ("ADSL", "AGEU"): (conformance.PUBLIC_ADAM, "adsl")}
    assert conformance.orphans(columns, edges, {"adam:ADSL.ITTFL"}, named) == []
    assert conformance.against_layers(columns, edges, {"adam:ADSL.ITTFL"}, named) == [
        "adam:ADSL.AGEU", "adam:ADSL.ITTFLN"]
    # SUBJID and USUBJID: named, read by nothing, made from nothing used.
    assert conformance.against_layers(columns, edges, {"adam:ADSL.ITTFL"}, NAMED) == []
    used = conformance.used_by_layers(columns, edges, {"adam:ADSL.ITTFL"})
    assert {"adam:ADSL.AGE", "adam:ADSL.AGEGR1", "adam:ADSL.SAFFL"} <= used
    assert "adam:ADSL.SUBJID" not in used


# The cases tests/unit/test_layers.py of track rounds pins for ADR-046 decision 1 (read
# 2026-12-10): the stand-in must give them the layers rounds' code gives (base).
ROUNDS_COLUMNS = {
    "ADSL": ["USUBJID", "STUDYID", "SITEID", "SAFFL", "TRT01A", "ARM", "AGE", "WEIGHTBL",
             "HEIGHTBL", "BMIBL", "RACEFL"],
    "ADAE": ["USUBJID", "AESEQ", "AEDECOD", "TRTEMFL", "ASTDT", "AESEV"],
}
ROUNDS_EDGES = [
    {"type": "shows", "from": "cell:Out/1", "to": "ard:A1/1"},
    {"type": "computes", "from": "ard:A1/1", "to": "ars:A1"},
    *({"type": "reads", "from": "ars:A1", "to": f"adam:{column}"}
      for column in ("ADAE.AEDECOD", "ADSL.SAFFL", "ADAE.TRTEMFL", "ADSL.TRT01A",
                     "ADSL.USUBJID", "ADAE.USUBJID")),
    {"type": "reads", "from": "ars:A2", "to": "adam:ADSL.AGE"},
    {"type": "reads", "from": "ars:A2", "to": "adam:ADSL.SAFFL"},
    {"type": "derives_from", "from": "adam:ADSL.TRT01A", "to": "adam:ADSL.ARM"},
    {"type": "derives_from", "from": "adam:ADSL.ARM", "to": "sdtm:DM.ARM"},
    {"type": "derives_from", "from": "adam:ADAE.TRTEMFL", "to": "adam:ADAE.ASTDT"},
    {"type": "derives_from", "from": "adam:ADAE.TRTEMFL", "to": "adam:ADSL.TRTSDT"},
    {"type": "derives_from", "from": "adam:ADSL.BMIBL", "to": "adam:ADSL.WEIGHTBL"},
    {"type": "derives_from", "from": "adam:ADSL.BMIBL", "to": "adam:ADSL.HEIGHTBL"},
    {"type": "derives_from", "from": "adam:ADSL.SITEID", "to": "sdtm:DM.SITEID"},
]
ROUNDS_BOUND = {"adam:ADSL.WEIGHTBL", "adam:ADSL._race_any", "ars:AS_SAF"}
ROUNDS_THROUGH = {"adam:ADSL.RACEFL": ["_race_any"]}


def test_the_stand_in_gives_the_layers_rounds_pins():
    used = conformance.used_by_layers(ROUNDS_COLUMNS, ROUNDS_EDGES, ROUNDS_BOUND,
                                      ROUNDS_THROUGH)
    # used when a decision sets them (WEIGHTBL; RACEFL through its working column), made
    # from one a decision sets (BMIBL), one a used column is made from (HEIGHTBL), or read
    # by an analysis no cell shows (AGE)
    assert {"adam:ADSL.WEIGHTBL", "adam:ADSL.BMIBL", "adam:ADSL.HEIGHTBL",
            "adam:ADSL.RACEFL", "adam:ADSL.AGE"} <= used
    # conformance
    assert not used & {"adam:ADSL.STUDYID", "adam:ADSL.SITEID", "adam:ADAE.AESEQ",
                       "adam:ADAE.AESEV"}
    # Planted: without its working column RACEFL is no longer decided.
    assert "adam:ADSL.RACEFL" not in conformance.used_by_layers(
        ROUNDS_COLUMNS, ROUNDS_EDGES, ROUNDS_BOUND)
