"""The generator on version 3 (catalog@3, open-default@3; std-2c2, step 4).

What version 3 adds to the slice: the entry ae.teae.no_start (the fixed rule
ae.teae.start/no_start_date of version 2 becomes a decision), the alternative
trt.end.source/last_ex_record_end_else_disposition, and an alternative of
pop.efficacy.rule that reads the questionnaires (QS), which a generated study does not
hold. Each new probe is planted, found again in the SDTM, missed when undone (rule R5),
and read by the reference as the catalog says.
"""

from __future__ import annotations

import copy

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, gate2, pgfix, present, probes, reference, sdtm, study
from specfirst.gen import design as designs
from specfirst.gen.rng import Stream

SEED = "gen-v3-a"
NEW_END = "last_ex_record_end_else_disposition"


@pytest.fixture(scope="module")
def pair(root):
    return houses.load_pair(root, "catalog@3", "open-default@3")


@pytest.fixture(scope="module")
def design(pair):
    return pgfix.sample(SEED, study.catalog_label(pair[0]))


def vector(pair, design) -> dict:
    """The vector of a study of the design under open-default@3, with an emergence window."""
    catalog, house = pair
    parameters = probes.Parameters.of(design)
    values = decisions.sample(catalog, house, design, parameters.as_record(),
                              Stream(SEED, "decisions", designs.study_id(design), 0))
    values["ae.teae.end"] = {"rule": "last_dose_plus_days", "days": parameters.window_days}
    return values


def twin(pair, design, values) -> tuple[list[dict], dict]:
    people, log = study.simulate(design, pair[0], SEED, "twin", values=values)
    return log, sdtm.build(design, people)


@pytest.fixture(scope="module")
def made(pair, design):
    values = vector(pair, design)
    values["ae.teae.no_start"] = {"rule": "not_emergent"}
    values["trt.end.source"] = {"rule": NEW_END}
    log, tables = twin(pair, design, values)
    return values, log, tables


def logged(log: list[dict], probe: str) -> dict:
    return next(record for record in log if record["probe"] == probe)


def test_a_generated_study_states_no_alternative_that_reads_questionnaires(pair, design):
    catalog, _ = pair
    entry = catalog.entry("pop.efficacy.rule")
    assert "post_baseline_records_of_scales" in [a.id for a in entry.alternatives]
    assert "post_baseline_records_of_scales" not in probes.alternatives_of(entry, design)
    # The matrix of gen-2a asks no kit to separate it (std-2c2: it was 2 holes).
    assert gate2.written_rules(entry) == ["baseline_and_postbaseline", "attended_visit"]
    assert gate2.written_rules(catalog.entry("trt.end.source"))[-1] == NEW_END
    assert "postbaseline_record_of_one_questionnaire_only" not in probes.needed(catalog, design)
    assert {"ae_without_start_date", "last_record_without_end_date"} <= set(
        probes.needed(catalog, design))


def test_reaches_has_a_row_for_every_entry_of_the_slice_of_version_3(pair, design, root):
    # Beside them the rows of the entries the default catalog adds (version 4 from
    # catalog-4d; tests/unit/test_default_pair_v4.py pins it), none named here.
    added = set(catalogs.load(catalogs.default_dir(root)).entries) - set(pair[0].entries)
    assert set(probes.REACHES) - added == {e.id for e in probes.slice_entries(pair[0], design)}


def test_the_twin_carries_the_new_probes_and_covers_every_pair(pair, design, made):
    _, log, tables = made
    pairs, checked, problems = present.coverage(pair[0], design, log, tables)
    assert problems == [] and checked == len(probes.needed(pair[0], design))
    record = logged(log, "partial_ae_start_before_month_of_first_dose")
    assert sorted(own["month"] for own in record["by_subject"].values()) == ["after", "before"]


def emergent(tables: dict, values: dict, subject: str) -> list[bool]:
    person = next(p for p in reference.people(tables, values) if p.usubjid == subject)
    return [event["emergent"] for event in person.events]


def test_the_reference_reads_ae_teae_no_start(made):
    values, log, tables = made
    subject = logged(log, "ae_without_start_date")["subjects"][0]
    assert emergent(tables, values, subject) == [False]
    assert emergent(tables, {**values, "ae.teae.no_start": {"rule": "emergent"}},
                    subject) == [True]
    # Version 2 has no such entry: its fixed rule made the event emergent.
    old = {key: value for key, value in values.items() if key != "ae.teae.no_start"}
    assert emergent(tables, old, subject) == [True]


def test_the_reference_reads_the_new_end_date(made):
    values, log, tables = made
    subject = logged(log, "last_record_without_end_date")["subjects"][0]
    assert emergent(tables, values, subject) == [True]
    for other in ("last_ex_end_date", "last_ex_record_end", "ds_date_when_ex_missing",
                  "last_ex_start_date"):
        assert emergent(tables, {**values, "trt.end.source": {"rule": other}},
                        subject) == [False], other


def test_under_not_emergent_a_partial_start_after_the_dose_month_is_separated(made):
    values, log, tables = made
    record = logged(log, "partial_ae_start_before_month_of_first_dose")
    after = next(s for s, own in record["by_subject"].items() if own["month"] == "after")
    found = {rule: emergent(tables, {**values, "ae.start.imputation": {"rule": rule}}, after)
             for rule in ("not_completed", "first_of_month",
                          "first_of_month_not_before_first_dose")}
    assert found == {"not_completed": [False], "first_of_month": [True],
                     "first_of_month_not_before_first_dose": [True]}


def _with_start(tables, record):
    for row in tables["AE"]:
        if row["USUBJID"] == record["subjects"][0] and not row["AESTDTC"]:
            row["AESTDTC"] = "2020-01-01"


def _last_ended(tables, record):
    rows = [r for r in tables["EX"] if r["USUBJID"] == record["subjects"][0]]
    max(rows, key=lambda r: r["EXSEQ"])["EXENDTC"] = rows[0]["EXENDTC"]


def _after_moved_before(tables, record):
    after = next(s for s, own in record["by_subject"].items() if own["month"] == "after")
    for row in tables["AE"]:
        if row["USUBJID"] == after and row["AESTDTC"] and len(row["AESTDTC"]) == 7:
            row["AESTDTC"] = "1999-01"


UNDO = {"ae_without_start_date": _with_start,
        "last_record_without_end_date": _last_ended,
        "partial_ae_start_before_month_of_first_dose": _after_moved_before}


@pytest.mark.parametrize("probe", sorted(UNDO))
def test_a_new_probe_undone_in_the_data_is_missed(design, made, probe):
    _, log, tables = made
    record = logged(log, probe)
    assert present.find(record, tables, design) == []
    broken = copy.deepcopy(tables)
    UNDO[probe](broken, record)
    assert present.find(record, broken, design) != []
