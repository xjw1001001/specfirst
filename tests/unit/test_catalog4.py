"""catalog@4 and open-default@4 (ADR-029, part catalog-4a): the review of a decision record
(version 2), provisional defaults (house defaults, version 1), known ambiguous wording (the
catalog entry, version 2), the subjects of ADSL and the design features by definition.

Every check is first shown to pass on the version as it stands and then to fail on a planted
defect (rule R5). The defects are planted in a copy of standard/ under the test's own folder.
"""

from __future__ import annotations

import shutil

import pytest
import yaml

from specfirst.compile import catalog as catalogs
from specfirst.compile import checks, migration, records
from specfirst.compile import house as houses
from specfirst.compile.standard_form import StandardForm, StandardFormError, decision_record

PAIR = ("catalog@4", "open-default@4")
THRESHOLD = "tfl.ae.socpt.threshold"
WORDING = "threshold_without_arm"
ROLES = {"study-team", "study-statistician", "safety-physician", "clinical-sme", "house"}


@pytest.fixture(scope="module")
def pair(root):
    return houses.load_pair(root, *PAIR)


@pytest.fixture(scope="module")
def copied(root, tmp_path_factory):
    """A copy of standard/ outside the checkout, made once: each test copies it again."""
    base = tmp_path_factory.mktemp("standard4")
    shutil.copytree(root / "standard", base / "standard")
    return base


@pytest.fixture
def planted(root, copied, tmp_path):
    """plant(relative path of standard/, change of the parsed YAML) -> (catalog, house, root)
    of a copy of the standard with that file changed; several files: call it again."""
    shutil.copytree(copied / "standard", tmp_path / "standard")
    # The pinned sources, which the check of a catalog's sources reads (third_party/).
    (tmp_path / "third_party").mkdir()
    shutil.copy(root / "third_party" / "sources.yaml", tmp_path / "third_party")

    def plant(relative: str, change, pair: tuple[str, str] = PAIR):
        path = tmp_path / "standard" / relative
        if relative.endswith(".md"):
            path.write_text(change(path.read_text(encoding="ascii")), encoding="ascii")
        else:
            raw = yaml.safe_load(path.read_text(encoding="ascii"))
            change(raw)
            path.write_text(yaml.safe_dump(raw, sort_keys=False, width=1000), encoding="ascii")
        return (*houses.load_pair(tmp_path, *pair), tmp_path)

    return plant


def any_with(problems: list[str], words: str) -> bool:
    return any(words in problem for problem in problems)


# ---- the version and its schemas ------------------------------------------------------------


def test_version_4_names_its_schemas_and_its_roles(root, pair):
    catalog, house = pair
    assert catalog.record_schema == records.V2
    assert catalog.entry_schema == "catalog-entry.v2" and not catalog.has_defaults
    assert house.defaults_schema == "house-defaults.v1"
    assert set(catalog.roles) == ROLES
    old, old_house = houses.load_pair(root, "catalog@3", "open-default@3")
    assert old.record_schema == records.V1 and old.entry_schema == "catalog-entry.v1"
    assert old.roles == {} and old_house.defaults_schema == "house-defaults"
    assert old_house.provisional_rules == [] and houses.provisional(old, old_house) == []


def test_the_checks_of_the_draft_pair_pass(root, pair):
    catalog, house = pair
    assert checks.catalog_problems(catalog, root) == []
    assert checks.wording_problems(catalog) == []
    assert checks.probe_problems(catalog) == []
    assert checks.roundtrip_problems(catalog)[0] == []
    assert checks.defaults_problems(catalog, house, root) == []
    assert checks.house_problems(catalog, house, root) == []


def test_the_migration_from_version_3_is_complete(root, pair):
    from specfirst.compile import backlog

    old = catalogs.load(catalogs.default_dir(root, "catalog@3"))
    accepted = backlog.accepted_for(backlog.load(root), "catalog@4")
    assert migration.problems(old, pair[0], accepted) == []
    found = migration.differences(old, pair[0])
    assert found.added == {"pop.adsl.subjects/all_dm", "pop.adsl.subjects/exclude_screen_failures",
                           "pop.adsl.subjects/disposition_or_dosed",
                           "pop.adsl.subjects/randomized_or_dosed",
                           f"{THRESHOLD}/min_percent_overall"}
    assert found.changed == {"tfl.columns.arms/ascending_dose_placebo_first",
                             "tfl.columns.arms/protocol_order",
                             "pop.randomized.rule/all_randomized",
                             "pop.randomized.rule/randomized_with_postbaseline",
                             # i24.placebo-any-name: a zero-dose control has a dose under any
                             # name; trt.end.source's notes change its every alternative.
                             "trt.start.source/first_ex_with_dose",
                             "trt.end.source/last_ex_end_date",
                             "trt.end.source/last_ex_start_date",
                             "trt.end.source/ds_date_when_ex_missing",
                             "trt.end.source/last_ex_record_end",
                             "trt.end.source/last_ex_record_end_else_disposition"}
    assert found.terms == {"randomized subject": "changed"}
    assert found.removed == set() and found.units_added == {"pop.adsl.subjects@mod-populations"}
    # Planted: a difference without its line.
    assert any_with(migration.problems(old, pair[0], accepted - {"i34.threshold-overall"}),
                    "i34.threshold-overall")


@pytest.mark.parametrize(("change", "words"), [
    (lambda raw: raw["roles"].update({"Study Statistician": "A person."}),
     "is not the name of a role"),
    (lambda raw: raw["roles"].update({"data-manager": ""}), "has no line that says who it is"),
    (lambda raw: raw.update(roles=[]), "`roles` is a mapping"),
])
def test_a_planted_role_fails(planted, change, words):
    catalog, _, where = planted("catalog@4/catalog.yaml", change)
    assert any_with(checks.catalog_problems(catalog, where), words)


# ---- the decision record, version 2 ---------------------------------------------------------


def record_of(catalog, entry_id: str, unit: str, value: dict, status: str, source: str,
              review: dict | None = None) -> dict:
    form = StandardForm(catalog)
    parsed = {"id": entry_id, "unit": unit, "value": value, "anchor": "1/s1",
              "statement": form.render(entry_id, unit, value)}
    return decision_record(parsed, "sap", status, source, catalog.record_schema, review)


def test_a_record_of_version_2_is_one_of_version_1_with_a_review(root, pair):
    catalog, house = pair
    stated = record_of(catalog, "trt.start.source", "mod-treatment",
                       {"rule": "first_ex_with_dose"}, "stated", "document_rule")
    assert "review" not in stated and (stated["source"], stated["scoring"]) == \
        ("document_rule", "scored")
    assert records.problems(catalog, stated, root, house) == []
    assert records.review_state(stated) == "proposed"       # no review: a proposal
    confirmed = {**stated, "review": {"state": "confirmed", "by": "study-team",
                                      "point": "SME-01"}}
    assert records.problems(catalog, confirmed, root, house) == []
    assert records.review_state(confirmed) == "confirmed"
    assert records.review_state({**stated, "review": {"state": "rejected",
                                                      "by": "clinical-sme"}}) == "rejected"
    assert records.split(records.V2) and records.split(records.V1)
    assert not records.split(records.V0)
    assert records.provenance(records.V2, "study_input", "asked") == \
        {"source": "none", "scoring": "scored"}


def test_a_review_belongs_to_version_2_only(root):
    old = catalogs.load(catalogs.default_dir(root, "catalog@3"))
    with pytest.raises(ValueError, match="has no review"):
        record_of(old, "trt.start.source", "mod-treatment", {"rule": "first_ex_with_dose"},
                  "stated", "document_rule", {"state": "confirmed", "by": "study-team"})
    record = record_of(old, "trt.start.source", "mod-treatment",
                       {"rule": "first_ex_with_dose"}, "stated", "document_rule")
    assert records.problems(old, record, root) == []
    planted = {**record, "review": {"state": "confirmed", "by": "study-team"}}
    assert any_with(records.problems(old, planted, root), "review")


@pytest.mark.parametrize(("review", "words"), [
    ({"state": "pending", "by": "study-team"}, "'pending' is not one of"),
    ({"state": "confirmed"}, "'by' is a required property"),
    ({"state": "confirmed", "by": "J. Smith"}, "does not match"),
    ({"state": "confirmed", "by": "study-team", "point": "35"}, "does not match"),
    ({"state": "confirmed", "by": "study-team", "date": "2026-12-07"},
     "Additional properties are not allowed"),
    ({"state": "confirmed", "by": "statistician"}, "the review names the role 'statistician'"),
    ({"state": "confirmed", "by": "house"}, "confirms a default record only"),
])
def test_a_planted_review_of_a_stated_record_fails(root, pair, review, words):
    catalog, house = pair
    record = record_of(catalog, "trt.start.source", "mod-treatment",
                       {"rule": "first_ex_with_dose"}, "stated", "document_rule", review)
    assert any_with(records.problems(catalog, record, root, house), words)


def test_a_default_record_carries_the_review_its_default_gives(root, pair):
    catalog, house = pair
    found = {(r["id"], r["unit"]): r for r in houses.default_records(catalog, house)}
    assert found[("trt.start.source", "mod-treatment")]["review"] == \
        {"state": "confirmed", "by": "house"}
    # A provisional default gives its point of docs/state/sme-review.md too.
    assert found[("pop.adsl.subjects", "mod-populations")]["review"] == \
        {"state": "proposed", "by": "study-statistician", "point": "SME-64"}
    assert found[("tfl.ae.summary.rows", "tfl-ae-summary")]["review"] == \
        {"state": "proposed", "by": "safety-physician", "point": "SME-74"}
    for record in found.values():
        assert records.problems(catalog, record, root, house) == []
    # A default by design: the case of the design, each case provisional.
    for randomized, rule in ((True, "randomized_and_dosed"), (False, "at_least_one_dose")):
        features = {name: True for name in catalog.design_features}
        features["design.randomized"] = randomized
        safety = next(r for r in houses.default_decisions(catalog, house, features)
                      if r["id"] == "pop.safety.rule")
        assert safety["value"] == {"rule": rule}
        assert safety["review"] == {"state": "proposed", "by": "study-statistician",
                                    "point": "SME-74"}
        assert records.problems(catalog, safety, root, house, features) == []
    proposed = [(item["id"], item["decides"]) for item in houses.provisional(catalog, house)]
    assert proposed == [("pop.adsl.subjects", "study-statistician"),
                        ("pop.safety.rule", "study-statistician"),
                        ("pop.safety.rule", "study-statistician"),
                        ("tfl.ae.summary.rows", "safety-physician")]


def test_the_default_records_of_version_3_have_no_review(root):
    old, old_house = houses.load_pair(root, "catalog@3", "open-default@3")
    assert all("review" not in record for record in houses.default_records(old, old_house))


def test_the_house_confirms_only_its_own_default_that_is_not_provisional(root, pair):
    catalog, house = pair
    house_says = {"state": "confirmed", "by": "house"}
    # Planted: a provisional default confirmed by the house.
    subjects = record_of(catalog, "pop.adsl.subjects", "mod-populations", {"rule": "all_dm"},
                         "default", "house_default", house_says)
    assert any_with(records.problems(catalog, subjects, root, house),
                    "marks the default provisional")
    # Planted: a value that is not the house's default, confirmed by the house.
    other = record_of(catalog, "trt.start.source", "mod-treatment", {"rule": "first_ex_record"},
                      "default", "house_default", house_says)
    assert any_with(records.problems(catalog, other, root, house),
                    "its value is not the default of open-default@4")
    # The default itself, and the provisional one proposed by its role: no problem.
    right = record_of(catalog, "trt.start.source", "mod-treatment",
                      {"rule": "first_ex_with_dose"}, "default", "house_default", house_says)
    assert records.problems(catalog, right, root, house) == []
    proposed = {**subjects, "review": {"state": "proposed", "by": "study-statistician"}}
    assert records.problems(catalog, proposed, root, house) == []
    # A person of the role confirms the provisional default for the study.
    confirmed = {**subjects, "review": {"state": "confirmed", "by": "study-statistician"}}
    assert records.problems(catalog, confirmed, root, house) == []


# ---- provisional defaults (house defaults, version 1) ---------------------------------------


def test_the_house_document_prints_what_is_provisional(pair):
    catalog, house = pair
    text = houses.standards_document(catalog, house)
    lines = text.split("\n")
    at = lines.index("[pop.adsl.subjects] ADSL holds every subject in DM.")
    after = [line for line in lines[at + 1:at + 10] if line]
    assert after[0].startswith("Meaning: ") and after[1].startswith("Source: ")
    assert any(line.startswith("Provisional: decided by the study statistician. Public sources "
                               "keep every subject of DM") for line in after)
    assert text.count("\nProvisional: decided by the study statistician. ") == 3
    assert text.count("\nProvisional: decided by the safety physician. ") == 1
    assert "## Provisional rules of the parent specs" in text
    assert "- `adae.population-flags`: ADAE carries the safety flag (SAFFL)" in text
    assert "Design: Whether a design feature holds is what the design section" in text
    # The parser skips the lines, and reads the defaults as before.
    form = StandardForm(catalog)
    _, parsed, cases, _ = form.parse_full(text)
    assert ("pop.adsl.subjects", "mod-populations") in {(r["id"], r["unit"]) for r in parsed}
    assert len(cases[("pop.safety.rule", "mod-populations")]) == 2
    # Planted: the statement of pop.adsl.subjects without its anchor. Only a line with
    # the prefix of a note is skipped, so the parser refuses it.
    with pytest.raises(StandardFormError, match="a statement without its anchor"):
        form.parse_full(text.replace("[pop.adsl.subjects] ADSL holds", "ADSL holds"))


def test_the_house_document_of_version_3_is_as_it_was(root):
    old, old_house = houses.load_pair(root, "catalog@3", "open-default@3")
    text = houses.standards_document(old, old_house)
    assert text == (old_house.directory / "STANDARD.md").read_text(encoding="ascii")
    assert "Provisional" not in text and "\nDesign: " not in text


def _first(raw: dict, entry_id: str) -> dict:
    return raw["defaults"][entry_id]


@pytest.mark.parametrize(("change", "words"), [
    (lambda raw: _first(raw, "pop.adsl.subjects").update(decides="statistician"),
     "which is not a role of catalog@4"),
    (lambda raw: _first(raw, "pop.adsl.subjects").update(decides="house"),
     "a default the house decides is not provisional"),
    (lambda raw: _first(raw, "pop.adsl.subjects").pop("reason"), "schema"),
    (lambda raw: _first(raw, "pop.adsl.subjects").pop("provisional"), "schema"),
    (lambda raw: _first(raw, "pop.adsl.subjects").update(reason="no sentence"), "schema"),
    (lambda raw: _first(raw, "pop.adsl.subjects").update(point="thirty-five"), "schema"),
    (lambda raw: raw["defaults"].update({"pop.efficacy.rule": {
        "rule": None, "provisional": True, "decides": "study-statistician",
        "reason": "No default."}}), "provisional, but no default"),
    (lambda raw: _first(raw, "pop.safety.rule")["cases"][0].update(decides="sponsor"),
     "which is not a role of catalog@4"),
])
def test_a_planted_provisional_default_fails(planted, change, words):
    catalog, house, where = planted("houses/open-default@4/defaults.yaml", change)
    assert any_with(checks.defaults_problems(catalog, house, where), words)


def test_the_defaults_of_version_0_mark_nothing_provisional(planted):
    change = lambda raw: raw["defaults"]["trt.start.source"].update(  # noqa: E731
        provisional=True, decides="study-statistician", reason="A reason.")
    catalog, house, where = planted("houses/open-default@3/defaults.yaml", change,
                                    ("catalog@3", "open-default@3"))
    assert any_with(checks.defaults_problems(catalog, house, where), "schema")


@pytest.mark.parametrize(("change", "words"), [
    (lambda rules: rules[0].update(decides="statistician"), "which is not a role of catalog@4"),
    (lambda rules: rules[0].update(decides="house"), "other than the house"),
    (lambda rules: rules.append(dict(rules[0])), "an ID of its own"),
    (lambda rules: rules[0].update(id="pop.safety.rule"), "an entry of the catalog has this ID"),
    (lambda rules: rules[0].pop("reason"), "`reason` is a sentence"),
    (lambda rules: rules[0].update(text="no full stop"), "`text` is a sentence"),
    (lambda rules: rules[0].update(point="35"), "`point` names a point"),
    (lambda rules: rules[0].update(when="design.randomized"), "the unknown field 'when'"),
])
def test_a_planted_provisional_rule_fails(planted, change, words):
    catalog, house, where = planted("houses/open-default@4/house.yaml",
                                    lambda raw: change(raw["provisional_rules"]))
    assert any_with(checks.defaults_problems(catalog, house, where), words)


def test_a_house_of_version_0_defaults_lists_no_provisional_rule(planted):
    rule = {"id": "adae.flags", "text": "A rule.", "decides": "house", "reason": "A reason."}
    catalog, house, where = planted("houses/open-default@3/house.yaml",
                                    lambda raw: raw.update(provisional_rules=[rule]),
                                    ("catalog@3", "open-default@3"))
    assert any_with(checks.defaults_problems(catalog, house, where),
                    "the defaults schema of version 0")


# ---- known ambiguous wording (the catalog entry, version 2) ---------------------------------


def test_the_threshold_lists_its_ambiguous_wording(pair):
    catalog, _ = pair
    entry = catalog.entry(THRESHOLD)
    assert [a.id for a in entry.alternatives] == ["none", "min_percent_any_arm",
                                                  "min_percent_overall"]
    (item,) = entry.ambiguous
    assert item["id"] == WORDING and len(item["readings"]) == 3
    assert [reading.get("alternative") for reading in item["readings"]] == \
        ["min_percent_any_arm", "min_percent_overall", None]
    assert all(reading["sources"] for reading in item["readings"])
    form = StandardForm(catalog)
    statement = form.ask_statement(THRESHOLD, WORDING)
    assert form.asked(statement) == (THRESHOLD, WORDING)
    assert form.matches(statement) == [] and "{" not in statement
    assert form.asked("Every preferred term with at least one event is shown.") is None
    with pytest.raises(StandardFormError, match="no ambiguous wording"):
        form.ask_statement(THRESHOLD, "another")


def asking_document(catalog, anchors: str = "position") -> str:
    stated = [{"id": "tfl.ae.socpt.sort", "unit": "tfl-ae-soc-pt",
               "value": {"rule": "alphabetical"}},
              {"id": THRESHOLD, "unit": "tfl-ae-soc-pt", "ask": WORDING},
              {"id": "trt.start.source", "unit": "mod-treatment",
               "value": {"rule": "first_ex_with_dose"}}]
    return StandardForm(catalog).render_document("sap", "Analysis plan", stated,
                                                 anchors=anchors)


@pytest.mark.parametrize("anchors", ["position", "entry"])
def test_a_document_that_asks_is_read_by_parse_asked_only(pair, anchors):
    catalog, _ = pair
    form = StandardForm(catalog)
    text = asking_document(catalog, anchors)
    doc, stated, cases, fixed, asks = form.parse_asked(text)
    assert doc == "sap" and cases == {} and fixed == []
    assert [(r["id"], r["value"]["rule"]) for r in stated] == \
        [("trt.start.source", "first_ex_with_dose"), ("tfl.ae.socpt.sort", "alphabetical")]
    (ask,) = asks
    assert (ask["id"], ask["unit"], ask["ask"]) == (THRESHOLD, "tfl-ae-soc-pt", WORDING)
    assert ask["anchor"] == ("2/s2" if anchors == "position" else THRESHOLD)
    assert f"[{ask['anchor']}] {ask['statement']}" in text
    # A reader of decisions never loses the question: it refuses the document.
    with pytest.raises(StandardFormError, match="asks about 1 ambiguous wordings"):
        form.parse_full(text)
    with pytest.raises(StandardFormError, match="asks about 1 ambiguous wordings"):
        form.parse_document(text)


def test_planted_defects_of_a_document_that_asks_are_refused(pair):
    catalog, _ = pair
    form = StandardForm(catalog)
    text = asking_document(catalog)
    sentence = form.ask_statement(THRESHOLD, WORDING)
    with pytest.raises(StandardFormError, match="a statement without its anchor"):
        form.parse_asked(text.replace(f"[2/s2] {sentence}", sentence))
    stated = "Every preferred term with at least one event is shown."
    with pytest.raises(StandardFormError, match="is stated twice"):
        form.parse_asked(text.replace(f"[2/s2] {sentence}",
                                      f"[2/s2] {sentence}\n\n[2/s3] {stated}"))
    with pytest.raises(StandardFormError, match="which is not a unit of the entry"):
        form.parse_asked(text.replace(f"[2/s2] {sentence}\n\n", "").replace(
            "[1/s1] ", f"[1/s2] {sentence}\n\n[1/s1] "))
    by_entry = asking_document(catalog, "entry")
    with pytest.raises(StandardFormError, match="does not name"):
        form.parse_asked(by_entry.replace(f"[{THRESHOLD}] {sentence}",
                                          f"[tfl.ae.socpt.counts] {sentence}"))


def _item(raw: dict) -> dict:
    return raw["ambiguous"][0]


@pytest.mark.parametrize(("change", "words"), [
    (lambda raw: _item(raw)["readings"][0].update(alternative="min_percent_in_arm"),
     "which is not an alternative of the entry"),
    (lambda raw: _item(raw)["readings"][1].update(alternative="min_percent_any_arm"),
     "two readings name the same alternative"),
    (lambda raw: _item(raw)["examples"].append("Events within {days} days are shown."),
     "an example uses '{days}'"),
    (lambda raw: _item(raw).update(
        statement="Every preferred term with at least one event is shown."),
     "its statement is the statement of an alternative"),
    (lambda raw: raw["ambiguous"].append(dict(_item(raw))), "ID is used twice"),
    (lambda raw: raw["ambiguous"].append({**_item(raw), "id": "another"}),
     "the same sentence as"),
    (lambda raw: _item(raw).update(readings=_item(raw)["readings"][:1]), "schema"),
    (lambda raw: _item(raw)["readings"][2].pop("sources"), "schema"),
    (lambda raw: _item(raw).update(statement="The study is asked about {percent}."), "schema"),
    (lambda raw: _item(raw).pop("statement"), "schema"),
])
def test_a_planted_ambiguous_wording_fails(planted, change, words):
    catalog, _, where = planted(f"catalog@4/entries/{THRESHOLD}.yaml", change)
    assert any_with(checks.catalog_problems(catalog, where), words)


def test_an_entry_of_version_1_lists_no_ambiguous_wording(planted, pair):
    item = dict(pair[0].entry(THRESHOLD).ambiguous[0])
    item["readings"] = [reading for reading in item["readings"] if "alternative" in reading][:1] \
        + [{"text": "Another reading.", "sources": [{"ref": "fda-stf", "where": "Table 15"}]}]
    catalog, _, where = planted(f"catalog@3/entries/{THRESHOLD}.yaml",
                                lambda raw: raw.update(ambiguous=[item]),
                                ("catalog@3", "open-default@3"))
    assert any_with(checks.catalog_problems(catalog, where), "schema")


def test_the_sentence_of_a_wording_makes_the_round_trip(pair, planted):
    catalog, _ = pair
    assert checks.ask_problems(catalog) == ([], 1)
    assert checks.roundtrip_problems(catalog)[1] == len(checks.decision_samples(catalog)) + 1
    # Planted: two wordings of two entries with one sentence: the second reads back to
    # the first.
    item = {**catalog.entry(THRESHOLD).ambiguous[0], "id": "copied",
            "readings": [{"text": "One.", "sources": [{"ref": "fda-stf", "where": "Table 15"}]},
                         {"text": "Two.", "sources": [{"ref": "fda-stf", "where": "Table 15"}]}],
            "examples": ["A sentence."]}
    changed, _, _ = planted("catalog@4/entries/tfl.ae.socpt.counts.yaml",
                            lambda raw: raw.update(ambiguous=[item]))
    assert any_with(checks.ask_problems(changed)[0], "reads back to")


@pytest.mark.parametrize(("change", "words"), [
    (lambda text: text.replace("## Known ambiguous wording", "## Wording"),
     "lack the heading '## Known ambiguous wording'"),
    (lambda text: text.replace("- `threshold_without_arm`: a threshold", "- A threshold"),
     "does not name `threshold_without_arm`"),
])
def test_a_reading_note_names_each_ambiguous_wording(planted, change, words):
    catalog, _, _ = planted(f"catalog@4/knowledge/{THRESHOLD}.md", change)
    assert any_with(checks.wording_problems(catalog), words)


def test_a_reading_note_has_the_section_only_with_a_wording(planted):
    catalog, _, _ = planted("catalog@4/knowledge/tfl.ae.socpt.counts.md",
                            lambda text: text + "\n## Known ambiguous wording\n\n- None.\n")
    assert any_with(checks.wording_problems(catalog), "the entry lists no such wording")


def test_every_reading_cites_a_source_of_the_catalog(root, pair, planted):
    assert checks.source_problems(pair[0], root) == []
    catalog, _, where = planted(
        f"catalog@4/entries/{THRESHOLD}.yaml",
        lambda raw: _item(raw)["readings"][0]["sources"][0].update(ref="rtables"))
    assert any_with(checks.source_problems(catalog, where),
                    f"{THRESHOLD}/{WORDING}, reading 1: the source 'rtables' is not in")


# ---- the subjects of ADSL and the design by definition --------------------------------------


def test_the_subjects_of_adsl_are_a_decision_with_a_provisional_default(pair):
    catalog, house = pair
    entry = catalog.entry("pop.adsl.subjects")
    assert entry.applies_when == "design.always" and entry.units == ("mod-populations",)
    assert [a.id for a in entry.alternatives] == [
        "all_dm", "exclude_screen_failures", "disposition_or_dosed", "randomized_or_dosed"]
    assert all(alternative.sources for alternative in entry.alternatives)
    assert list(catalog.entries).index("pop.adsl.subjects") < \
        list(catalog.entries).index("pop.randomized.rule")
    found = houses.choice(catalog, house, "pop.adsl.subjects", "mod-populations")
    assert (found["rule"], found["provisional"], found["decides"]) == \
        ("all_dm", True, "study-statistician")
    # The two probes separate every pair between them, and neither does alone.
    probes = [catalog.probes[name]["separates"]["pop.adsl.subjects"] for name in entry.probes]
    pairs = {frozenset(pair) for probe in probes for pair in probe}
    assert len(pairs) == 6 and all(len({frozenset(p) for p in probe}) == 4 for probe in probes)


def test_a_planted_gap_between_the_probes_of_adsl_fails(planted):
    def change(raw):
        del raw["probes"]["subject_without_disposition_or_dose"]["separates"][
            "pop.adsl.subjects"][3]

    catalog, _, _ = planted("catalog@4/probes.yaml", change)
    assert any_with(checks.probe_problems(catalog),
                    "no probe separates exclude_screen_failures from randomized_or_dosed")


def test_the_design_is_stated_and_its_new_features_are_defined(pair):
    catalog, _ = pair
    assert "never derived from the records" in " ".join(catalog.raw["design_rule"].split())
    crossover = catalog.design_features["design.crossover"]
    assert "sequence of two or more treatments in planned periods" in crossover
    assert "A titration within one arm" in crossover
    cohorts = catalog.design_features["design.ascending_dose_cohorts"]
    assert "cohorts one after another at ascending dose levels" in cohorts
    named = " ".join(entry.applies_when for entry in catalog.entries.values())
    assert "design.crossover" not in named and "design.ascending_dose_cohorts" not in named
    for alternative in catalog.entry("tfl.columns.arms").alternatives:
        assert "planned arms of the design the protocol states" in alternative.definition
        assert "still a column, with a count of 0" in alternative.definition
