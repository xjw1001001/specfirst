"""Two subjects who switch after the planned treatment, and a titrated arm, in a parallel
study over catalog@4 (ADR-030, decision 7; catalog-4d, part 4d2).

What the records may show and the design does not state: the consistency check of the
stated design (`kitdesign.check`) must list them for a person, and no decision may take
them as periods: catalog@4's design.crossover says that "a titration within one arm, a
rescue treatment and a switch after the planned treatment period are not periods"
(ADR-029, decision 7). The generator plants them in the base subjects of a study over
catalog@4 (`plant_design.plant`), before the probes, so that every recipe counts with
them; a study over catalog@3 or earlier has none, so its bytes stay.
"""

from __future__ import annotations

import datetime

import pytest

from specfirst import kitdesign
from specfirst.compile import house as houses
from specfirst.gen import decisions, gold, pgfix, plant_design, probes, reference, sdtm, study
from specfirst.gen import design as designs
from specfirst.gen.rng import Stream

SEED = "gen-v3-a"
ACTUAL = ("dm_actarm", "first_ex_treatment", "same_as_planned")


def _made(pair, design):
    catalog, house = pair
    values = decisions.sample(catalog, house, design, probes.Parameters.of(design).as_record(),
                              Stream(SEED, "decisions", designs.study_id(design), 0))
    people, _ = study.simulate(design, catalog, SEED, "twin", values=values)
    return values, sdtm.build(design, people)


@pytest.fixture(scope="module")
def pair(root):
    return houses.load_pair(root, "catalog@4", "open-default@4")


@pytest.fixture(scope="module")
def design(pair):
    return pgfix.sample(SEED, study.catalog_label(pair[0]))


@pytest.fixture(scope="module")
def made(pair, design):
    return _made(pair, design)


def stated(design: dict) -> kitdesign.Design:
    return kitdesign.Design(model="parallel", arms=tuple(
        kitdesign.Arm(arm["name"], arm["description"], float(arm["dose"]),
                      designs.intervention(design, arm["studyInterventionId"])["unit"])
        for arm in designs.arms(design)))


def test_two_subjects_switch_and_an_arm_is_titrated(design, made):
    found = plant_design.planted(design, made[1])
    assert len(found["switch_after_treatment"]) == 2
    assert found["titrated_arm"]
    assert not set(found["switch_after_treatment"]) & set(found["titrated_arm"])


def test_the_consistency_check_lists_them(design, made):
    findings = kitdesign.check(stated(design), plant_design.as_arrow(made[1]))
    found = plant_design.planted(design, made[1])
    assert plant_design.unlisted(found, findings) == []
    by_kind: dict[str, set[str]] = {}
    for finding in findings:   # a finding of dose levels per arm
        by_kind.setdefault(finding.kind, set()).update(finding.subjects)
    assert set(found["switch_after_treatment"]) <= by_kind["two_arms"]
    assert set(found["titrated_arm"]) <= by_kind["dose_levels"]


def test_a_finding_that_misses_a_planted_subject_is_a_defect(design, made):
    """The kit writer's check holds the consistency check to the plant (rule R5)."""
    findings = kitdesign.check(stated(design), plant_design.as_arrow(made[1]))
    found = plant_design.planted(design, made[1])
    switcher = found["switch_after_treatment"][0]
    cut = [kitdesign.Finding(f.kind, f.text, tuple(s for s in f.subjects if s != switcher))
           for f in findings]
    assert plant_design.unlisted(found, cut) == [
        f"the consistency check does not list {switcher}, planted as "
        "switch_after_treatment"]
    assert plant_design.unlisted({"switch_after_treatment": [], "titrated_arm": []},
                                 findings) == [
        "no subject switches after the planned treatment",
        "no arm is titrated"]


def test_no_decision_takes_a_switch_as_a_period(design, made):
    """A switcher stays in the column of its planned arm under every rule of the actual
    treatment: its first exposure record is its own arm's treatment (the texts differ by
    rule, DM.ACTARM or EX.EXTRT; the arm they name is the planned one)."""
    values, tables = made
    found = plant_design.planted(design, tables)
    for rule in ACTUAL:
        chosen = {**values, "trt.actual.source": {"rule": rule}}
        arms = gold.arms_of(design, chosen)

        def code(text, arms=arms):
            return next(arm["code"] for arm in arms if text in arm["names"])

        people = {p.usubjid: p for p in reference.people(tables, chosen, 4)}
        for subject in found["switch_after_treatment"]:
            assert code(people[subject].actual) == code(people[subject].planned)


def test_a_study_over_catalog_3_has_no_plant(root, design):
    pair = houses.load_pair(root, "catalog@3", "open-default@3")
    older = pgfix.sample(SEED, study.catalog_label(pair[0]))
    found = plant_design.planted(older, _made(pair, older)[1])
    assert found == {"switch_after_treatment": [], "titrated_arm": []}


def test_a_follow_up_of_7_days_has_two_switchers_too(pair):
    """A switch fits between the last planned dose and the end of the participation: two
    days after the dose, up to a week, a day before the end at the latest. Before: it had to
    last a week, so a design whose follow-up visit comes 7 days after the last dose planted
    no switcher, and the kit writer refused its kits ("no subject switches after the planned
    treatment"; the kit of seed unit-kits 13 of tests/unit/test_gen_kits.py)."""
    seed = next(f"short-follow-up-{n}" for n in range(200)
                if designs.follow_up_days(pgfix.sample(f"short-follow-up-{n}",
                                                       study.catalog_label(pair[0]))) == 7)
    design = pgfix.sample(seed, study.catalog_label(pair[0]))
    catalog, house = pair
    values = decisions.sample(catalog, house, design, probes.Parameters.of(design).as_record(),
                              Stream(seed, "decisions", designs.study_id(design), 0))
    people, _ = study.simulate(design, catalog, seed, "twin", values=values)
    tables = sdtm.build(design, people)
    found = plant_design.planted(design, tables)
    assert len(found["switch_after_treatment"]) == 2
    ends = {row["USUBJID"]: row["RFPENDTC"] for row in tables["DM"]}
    for subject in found["switch_after_treatment"]:
        last = max(row["EXENDTC"] for row in tables["EX"] if row["USUBJID"] == subject)
        assert last[:10] < ends[subject][:10]


def test_a_design_that_doses_in_one_record_has_the_plant_too(pair):
    """A design with two treatment visits (day 1 and the end of treatment) doses each subject
    in one exposure record, and no subject was dosed as planned in two: the plant found none
    and the kit writer refused the kits 1 and 6 of gen-2a's seed ("no subject switches after
    the planned treatment", "no arm is titrated"). Now subjects dosed in one record switch,
    and the titrated arm's have their record split at its middle day, the first half at half
    the dose; only where no subject has two records, so the other studies keep their bytes."""
    label = study.catalog_label(pair[0])
    seed = next(f"one-record-{n}" for n in range(400)
                if sum(1 for encounter in designs.encounters(pgfix.sample(f"one-record-{n}",
                                                                          label))
                       if encounter["epochId"] == "TREATMENT") == 2
                and plant_design.applies(pgfix.sample(f"one-record-{n}", label), 4))
    design = pgfix.sample(seed, label)
    catalog, house = pair
    values = decisions.sample(catalog, house, design, probes.Parameters.of(design).as_record(),
                              Stream(seed, "decisions", designs.study_id(design), 0))
    people, _ = study.simulate(design, catalog, seed, "twin", values=values)
    tables = sdtm.build(design, people)
    found = plant_design.planted(design, tables)
    assert len(found["switch_after_treatment"]) == 2 and found["titrated_arm"]
    titrated, _ = plant_design._arms(design)
    dose = float(next(arm["dose"] for arm in designs.arms(design) if arm["name"] == titrated))
    for subject in found["titrated_arm"]:
        rows = sorted((row for row in tables["EX"] if row["USUBJID"] == subject),
                      key=lambda row: row["EXSTDTC"])
        assert [float(row["EXDOSE"]) for row in rows] == [dose * plant_design.TITRATION_SHARE,
                                                          dose]
        first_end = datetime.date.fromisoformat(rows[0]["EXENDTC"][:10])
        assert datetime.date.fromisoformat(rows[1]["EXSTDTC"][:10]) == (
            first_end + datetime.timedelta(days=1))
    assert plant_design.unlisted(found, kitdesign.check(stated(design),
                                                        plant_design.as_arrow(tables))) == []
