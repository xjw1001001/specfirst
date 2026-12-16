"""The record `design` of a generated kit's kit.yaml (ADR-030, decisions 5 and 7; catalog-4d,
part 4d2).

A generated kit takes the record from its design file: the model, every design feature
of the kit's catalog, where the protocol states the design (its synopsis and its list of
the arms, quoted in the natural form a reader gets), and the planned arms in the
protocol's order with their dose and unit. `kitdesign.parse` reads it as it reads a real
kit's record. A kit over catalog@3 or earlier names no record, so its bytes stay.
"""

from __future__ import annotations

import pytest

from specfirst import kitdesign
from specfirst.compile import house as houses
from specfirst.gen import decisions, documents, gold, pgfix, probes, study
from specfirst.gen import design as designs
from specfirst.gen.rng import Stream

SEED = "gen-v3-a"


@pytest.fixture(scope="module")
def pair(root):
    return houses.load_pair(root, "catalog@4", "open-default@4")


@pytest.fixture(scope="module")
def design(pair):
    return pgfix.sample(SEED, study.catalog_label(pair[0]))


@pytest.fixture(scope="module")
def written(pair, design, tmp_path_factory):
    catalog, house = pair
    values = decisions.sample(catalog, house, design, probes.Parameters.of(design).as_record(),
                              Stream(SEED, "decisions", designs.study_id(design), 0))
    listed = decisions.vector(catalog, house, design, values)
    kit = tmp_path_factory.mktemp("kit")
    documents.write(catalog, house, design, listed, "full", decisions.SLICE_UNITS,
                    Stream(SEED, "documents"), kit)
    return kit, values


@pytest.fixture(scope="module")
def record(pair, design, written):
    return documents.design_record(design, pair[0], written[0])


def test_the_record_reads_as_a_kits_record(record, written):
    texts = documents.read_texts(written[0])
    stated, problems = kitdesign.parse(record, set(texts), record["features"])
    assert problems == []
    assert stated.model == "parallel" and stated.periods == ()


def test_the_arms_are_the_protocols_in_its_order(record, design, written):
    arms = designs.arms(design)
    assert [arm["code"] for arm in record["arms"]] == [arm["name"] for arm in arms]
    # Each arm's name heads its column when no subject entered it (gen.gold.arms_of).
    given = gold.arms_of(design, written[1])
    assert [(arm["code"], arm["name"], arm["dose"]) for arm in record["arms"]] == [
        (arm["code"], arm["label"], arm["dose"]) for arm in given]
    assert all(arm["unit"] == designs.intervention(design, one["studyInterventionId"])["unit"]
               for arm, one in zip(record["arms"], arms, strict=True))


def test_every_quote_stands_in_its_paragraph_of_the_natural_protocol(record, written):
    texts = documents.read_texts(written[0])
    assert [cite["doc"] for cite in record["cites"]] == ["protocol", "protocol"]
    for cite in record["cites"]:
        assert cite["quote"] in documents.paragraphs(texts[cite["doc"]])[cite["anchor"]]
    # The synopsis names the model, the list of the arms their order.
    assert "parallel design" in record["cites"][0]["quote"]
    assert "lists the arms in this order" in record["cites"][1]["quote"]


def test_the_features_are_every_design_feature_of_the_catalog(record, pair, design):
    catalog = pair[0]
    assert list(record["features"]) == sorted(catalog.design_features)
    own = designs.features(design)
    assert {name: value for name, value in record["features"].items() if name in own} == own
    # A parallel study of PG-FIX: no crossover, no ascending dose cohorts (catalog@4's
    # definitions, ADR-029 decision 7).
    assert record["features"]["design.crossover"] is False
    assert record["features"]["design.ascending_dose_cohorts"] is False


def test_a_catalog_before_version_4_has_no_record(root, design, written):
    catalog, _ = houses.load_pair(root, "catalog@3", "open-default@3")
    assert documents.design_record(design, catalog, written[0]) is None


# ---- the scorer reads the record (score.kit) --------------------------------------------


def test_the_scorer_takes_the_stated_design_and_its_features(record, design, written):
    from specfirst.score import kit as scorekit

    texts = set(documents.read_texts(written[0]))
    stated, problems = scorekit.stated_design({"design": record}, design, texts)
    assert problems == [] and [arm.code for arm in stated.arms] == [
        arm["name"] for arm in designs.arms(design)]
    assert scorekit.features_of({"design": record}, design) == record["features"]
    # A kit of version 3: no record, the features of the design file.
    assert scorekit.stated_design({}, design, texts) == (None, [])
    assert scorekit.features_of({}, design) == designs.features(design)


@pytest.mark.parametrize("change, wanted", [
    (lambda record: record["arms"].reverse(), "the record design states the arms"),
    (lambda record: record["arms"][0].update(dose=99.0), "the record design states the arms"),
    (lambda record: record.update(periods=[1]), "design.periods"),
    (lambda record: record["cites"][0].update(doc="csr"), "no document 'csr'"),
])
def test_a_record_that_is_not_the_design_files_is_refused(record, design, written, change,
                                                          wanted):
    import copy

    from specfirst.score import kit as scorekit

    changed = copy.deepcopy(record)
    change(changed)
    _, problems = scorekit.stated_design({"design": changed}, design,
                                         set(documents.read_texts(written[0])))
    assert any(wanted in problem for problem in problems), problems
