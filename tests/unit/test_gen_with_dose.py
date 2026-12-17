"""The generator's reference knows catalog@4's rule of which exposure records have a dose.

catalog@4 (i24.placebo-any-name; issue #24, issue #60): a record has a dose when EXDOSE is
above zero, or zero with EXTRT naming placebo in one of three spellings (PLACEBO, Placebo,
placebo), or zero when no record of the subject has a dose above zero. catalog@3 counts a
record of dose zero only when its EXTRT contains PLACEBO. The generator writes PLACEBO,
and gives a subject a record of dose zero only in the placebo arm or beside a dose (the
probe first_exposure_other_treatment), so the two rules take the same records of every
generated study. The reference takes the rule of the default pair's catalog (catalog@3
until catalog-4d's part 4d2 moves the pair), the probe finders the rule of the catalog the
study's design names (catalog-4d; catalog-4c's report, "Where else the rule is written").
The first tests failed on main `eb99e42` (R5).
"""

from __future__ import annotations

import pyarrow.parquet as pq
import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, kits, present, reference, study


def ex(dose, extrt="DRUG X", seq=1):
    return {"USUBJID": "S1", "EXSEQ": seq, "EXDOSE": dose, "EXTRT": extrt,
            "EXSTDTC": "2024-01-01", "EXENDTC": "2024-01-02"}


@pytest.mark.parametrize("name", reference.PLACEBO_NAMES)
def test_a_zero_dose_control_has_a_dose_under_any_spelling(name):
    record = ex(0, f"{name} patch")
    assert reference.dosed([record], 4) == [record]
    assert reference.dosed([ex(10, seq=1), record], 4) == [ex(10, seq=1), record]


def test_a_zero_dose_beside_a_dose_and_not_named_placebo_has_none():
    assert reference.dosed([ex(10, seq=1), ex(0, "DRUG X", seq=2)], 4) == [ex(10, seq=1)]


def test_a_subject_whose_every_record_has_dose_zero_counts_as_dosed():
    """The second known gap of catalog@4 (SME-130): an active subject with doses of zero
    only counts as dosed. Known behaviour, held here as in the catalog's tests."""
    records = [ex(0, "DRUG X", seq=1), ex(0, "DRUG X", seq=2)]
    assert reference.dosed(records, 4) == records


def test_a_subject_without_a_dose_value_has_no_record_with_a_dose():
    assert reference.dosed([ex(None)], 4) == []
    assert reference.dosed([], 4) == []


def test_catalog_3s_rule_stays_as_it_was():
    assert reference.with_dose(ex(0, "PLACEBO")) and not reference.with_dose(ex(0, "Placebo"))
    assert reference.with_dose(ex(5)) and not reference.with_dose(ex(None))
    zeros = [ex(0, "DRUG X", seq=1), ex(0, "Placebo", seq=2)]
    assert reference.dosed(zeros, 3) == [] and reference.dosed(zeros, 4) == zeros


def test_the_reference_takes_the_rule_of_the_default_pairs_catalog(monkeypatch):
    """The reference reads the default pair: catalog@4's rule from catalog-4d (part 4d2),
    catalog@3's before it."""
    from specfirst.compile import versions

    zeros = [ex(0, "DRUG X", seq=1), ex(0, "DRUG X", seq=2)]
    assert versions.DEFAULT_CATALOG == "catalog@4" and reference.dosed(zeros) == zeros
    monkeypatch.setattr(versions, "DEFAULT_CATALOG", "catalog@3")
    assert reference.dosed(zeros) == []


@pytest.mark.parametrize("catalog, version, found", [
    ("specfirst-m1 4", 4, True), ("specfirst-m1 3", 3, False), (None, None, True)])
def test_present_reads_the_doses_by_the_rule_of_the_designs_catalog(catalog, version, found):
    """The finders read the rule of the catalog the study's design names: catalog@4's
    counts a subject whose every record has dose zero as dosed, catalog@3's does not
    (the planted change no_dose of tests/unit/test_gen_probes.py, F9). A design that names
    none takes the default pair's: catalog@4 from catalog-4d (part 4d2)."""
    rows = [ex(0, "DRUG X", seq=1), ex(0, "DRUG X", seq=2)]
    assert present.catalog_version({"catalog": catalog}) == version
    data = present.Data({"DM": [{"USUBJID": "S1", "RFXSTDTC": "2024-01-01",
                                 "RFXENDTC": "2024-01-02"}], "EX": rows}, version)
    assert data.dosed("S1") == (rows if found else [])


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def house(root):
    return houses.load(houses.default_dir(root))


@pytest.fixture(scope="module")
def slice_studies(root, catalog, house, tmp_path_factory):
    """The studies of the kits 1 to 10 of the seed gen-2a, the slice's gate kits."""
    made = []
    for number in range(1, 11):
        seed, split = kits.kit_seed("gen-2a", number), kits.split_of(number)
        scenario = decisions.SCENARIOS[kits.scenario_of(seed, number)]
        design, _ = kits.sample_design(seed, study.catalog_label(catalog), split, scenario)
        values = kits.draw_values(catalog, house, design, seed, split, scenario["values"])
        out = tmp_path_factory.mktemp(f"study{number}")
        study.generate(root, design, seed, out, values=values)
        made.append(out)
    return made


def exposure_of(folder) -> list[dict[str, list[dict]]]:
    """The EX records of a study by subject, in EXSEQ order: the visible SDTM, the twin."""
    found = sorted(folder.rglob("ex.parquet"))
    assert found, folder
    tables = []
    for path in found:
        by_subject: dict[str, list[dict]] = {}
        for row in pq.read_table(path).to_pylist():
            by_subject.setdefault(row["USUBJID"], []).append(row)
        tables.append({subject: sorted(rows, key=lambda row: row["EXSEQ"])
                       for subject, rows in by_subject.items()})
    return tables


def disagree(by_subject: dict[str, list[dict]]) -> list[str]:
    """The subjects whose records with a dose differ between the two versions' rules."""
    return [subject for subject, rows in sorted(by_subject.items())
            if reference.dosed(rows, 3) != reference.dosed(rows, 4)]


def test_both_rules_take_the_same_records_of_every_slice_study(slice_studies):
    subjects = records = 0
    for folder in slice_studies:
        for by_subject in exposure_of(folder):
            assert disagree(by_subject) == [], folder
            subjects += len(by_subject)
            records += sum(len(rows) for rows in by_subject.values())
    assert subjects > 100 and records > subjects


def test_the_comparison_finds_a_control_spelt_otherwise(slice_studies):
    """R5: the comparison above fails on a study whose placebo is spelt Placebo: catalog@4
    counts such a record, catalog@3 does not."""
    by_subject = exposure_of(slice_studies[0])[0]
    subject = next(subject for subject, rows in sorted(by_subject.items())
                   if all(row["EXDOSE"] == 0 and "PLACEBO" in row["EXTRT"] for row in rows))
    planted = {**by_subject, subject: [{**row, "EXTRT": row["EXTRT"].replace(
        "PLACEBO", "Placebo")} for row in by_subject[subject]]}
    assert disagree(by_subject) == [] and disagree(planted) == [subject]
