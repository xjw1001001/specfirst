"""Version 4: an exposure record of a zero-dose control has a dose under any name.

trt.start.source/first_ex_with_dose and the alternatives of trt.end.source that take the
records with a dose (last_ex_end_date, last_ex_start_date, ds_date_when_ex_missing);
BACKLOG `i24.placebo-any-name`, SME-130, per recommendation, pending SME review.

catalog@3, frozen, keeps a record with EXDOSE 0 only when EXTRT contains the upper-case
text PLACEBO: a placebo arm whose EXTRT reads Placebo, Vehicle or a coded name gets no
treatment start, leaves the safety set, and its column leaves the tables, while the build
says nothing. Version 4 keeps such a record when EXTRT names placebo in one of three
spellings (PLACEBO, Placebo, placebo), or when no exposure record of the subject has a dose
above zero.

On the tiny study (specfirst.compile.tiny): S1 in Low Dose, dosed with 10 from 2024-03-10
to 2024-04-20; S2 in Placebo, one record with EXDOSE 0 from 2024-03-12 to 2024-04-30; S3 in
Low Dose, never dosed. Two known gaps are held as they are and named, so that a later
change sees them; neither is a refusal:

- a zero-dose control not named placebo, in a subject who also has a record with a dose
  above zero (a crossover or a double-dummy design), does not count;
- a subject of an active arm whose every exposure record has EXDOSE 0 counts as dosed: wrong
  in a study that writes doses not given as EXDOSE 0 in EX, where SDTMIG puts them in EC
  with ECOCCUR N.
"""

from __future__ import annotations

import datetime as dt

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst.compile import checks, tiny
from specfirst.compile import house as house_module
from specfirst.compile.compiler import compile_decisions, relative_reference

PAIR = ("catalog@4", "open-default@4")
ENTRIES = {"start": "trt.start.source", "end": "trt.end.source",
           "imputation": "trt.date.imputation"}
CONTROL_NAMES = ("PLACEBO", "Placebo", "placebo", "Vehicle", "SALINE", "CTRL-0")
PLACEBO_SPELLINGS = ("PLACEBO", "Placebo", "placebo")


def ex_changed(name: str, extrt: dict[str, str] | None = None, extra: tuple = ()):
    """The tiny study with EX changed: `extrt` gives a subject's records another EXTRT,
    `extra` adds records (USUBJID, EXSEQ, EXTRT, EXDOSE, EXSTDTC, EXENDTC). A change of the
    tables, named for the build's cache."""
    def change(tables: dict) -> dict:
        ex = tables["ex"]
        rows = [{**row, **({"EXTRT": (extrt or {})[row["USUBJID"]]}
                           if row["USUBJID"] in (extrt or {}) else {})}
                for row in ex.to_pylist()]
        rows += [{**rows[0], "USUBJID": usubjid, "EXSEQ": seq, "EXTRT": treatment,
                  "EXDOSE": dose, "EXSTDTC": start, "EXENDTC": end}
                 for usubjid, seq, treatment, dose, start, end in extra]
        return {**tables, "ex": pa.Table.from_pylist(rows, schema=ex.schema)}

    change.__name__ = name
    return change


@pytest.fixture(scope="module")
def standard(root):
    catalog, house = house_module.load_pair(root, *PAIR)
    return catalog, house, checks.base_vector(catalog, house)


@pytest.fixture(scope="module")
def adsl(standard, tmp_path_factory):
    """Compile the house's vector with the given rules of the three entries, run ADSL on the
    changed study and return its records by subject."""
    catalog, house, base = standard
    built: dict[tuple, dict] = {}

    def run(change=None, **rules: str) -> dict[str, dict]:
        key = (getattr(change, "__name__", None), tuple(sorted(rules.items())))
        if key in built:
            return built[key]
        folder = tmp_path_factory.mktemp("zero_dose")
        tables = tiny.tables() if change is None else change(tiny.tables())
        (folder / "sdtm").mkdir()
        for domain, table in tables.items():
            pq.write_table(table, folder / "sdtm" / f"{domain}.parquet")
        values = {ENTRIES[name]: {"rule": rule} for name, rule in rules.items()}
        records = [{**r, "value": values[r["id"]]} if r["id"] in values else r for r in base]
        compiled = compile_decisions(
            catalog, house, records, relative_reference(house.directory, folder / "spec" / "adam"),
            sdtm_dir="../../sdtm", adam_dir="../../adam", allow_proposed=True)
        compiled.write(folder / "spec")
        (folder / "adam").mkdir()
        problems = checks.yamaa_run(folder / "spec" / "adam" / "adsl.yaml")
        assert not problems, problems
        rows = pq.read_table(folder / "adam" / "adsl.parquet").to_pylist()
        built[key] = {row["USUBJID"]: row for row in rows}
        return built[key]

    return run


def test_the_house_takes_the_rules_with_a_dose(standard):
    _, _, base = standard
    rules = {r["id"]: r["value"] for r in base if r["id"] in ENTRIES.values()}
    assert rules["trt.start.source"] == {"rule": "first_ex_with_dose"}
    assert rules["trt.end.source"] == {"rule": "last_ex_end_date"}


@pytest.mark.parametrize("name", CONTROL_NAMES)
def test_a_zero_dose_control_counts_under_any_name(adsl, name):
    """S2's only record has EXDOSE 0: it is the subject's treatment, whatever EXTRT calls
    it. catalog@3 dates it only for PLACEBO."""
    s2 = adsl(ex_changed(f"control_{name}", {"S2": name}))["S2"]
    assert (s2["TRTSDT"], s2["TRTEDT"], s2["SAFFL"]) == (
        dt.date(2024, 3, 12), dt.date(2024, 4, 30), "Y")


@pytest.mark.parametrize(("rule", "end"), [("last_ex_end_date", dt.date(2024, 4, 30)),
                                           ("last_ex_start_date", dt.date(2024, 3, 12)),
                                           ("ds_date_when_ex_missing", dt.date(2024, 4, 30))])
def test_each_end_rule_with_a_dose_counts_it(adsl, rule, end):
    s2 = adsl(ex_changed("control_Vehicle", {"S2": "Vehicle"}), end=rule)["S2"]
    assert (s2["TRTSDT"], s2["TRTEDT"]) == (dt.date(2024, 3, 12), end)


@pytest.mark.parametrize(("rule", "end"), [("last_ex_end_date", dt.date(2024, 4, 30)),
                                           ("last_ex_start_date", dt.date(2024, 3, 12)),
                                           ("ds_date_when_ex_missing", dt.date(2024, 4, 30))])
def test_the_dates_with_a_known_month_count_it_too(adsl, rule, end):
    """trt.date.imputation/first_day_of_month reads the candidates of dates with a known
    month (_TRTSDTCM, _TRTEDTCM; ds_date_when_ex_missing through _EXENDMAXM), which take
    the same records, in each end rule with a dose."""
    s2 = adsl(ex_changed("control_Vehicle", {"S2": "Vehicle"}), end=rule,
              imputation="first_day_of_month")["S2"]
    assert (s2["TRTSDT"], s2["TRTEDT"]) == (dt.date(2024, 3, 12), end)


# Two placebo records added to S1 (dosed with 10 from 2024-03-10 to 2024-04-20; records with
# a known month only, 2024-03 to 2024-05), one before its first dose and one after its last,
# and the dates they give: complete dates under not_completed, dates with a known month only
# under first_day_of_month (which a complete candidate leaves out).
SPELLING_DATES = {
    "not_completed": ((("2024-03-05", "2024-03-06"), ("2024-04-27", "2024-04-28")),
                      dt.date(2024, 3, 5),
                      {"last_ex_end_date": dt.date(2024, 4, 28),
                       "last_ex_start_date": dt.date(2024, 4, 27),
                       "ds_date_when_ex_missing": dt.date(2024, 4, 28)}),
    "first_day_of_month": ((("2024-02", "2024-02"), ("2024-06", "2024-06")),
                           dt.date(2024, 2, 1),
                           {"last_ex_end_date": dt.date(2024, 6, 1),
                            "last_ex_start_date": dt.date(2024, 6, 1),
                            "ds_date_when_ex_missing": dt.date(2024, 6, 1)}),
}


@pytest.mark.parametrize("imputation", sorted(SPELLING_DATES))
@pytest.mark.parametrize("end", ["last_ex_end_date", "last_ex_start_date",
                                 "ds_date_when_ex_missing"])
@pytest.mark.parametrize("name", PLACEBO_SPELLINGS)
def test_each_candidate_with_a_dose_takes_a_placebo_record_in_each_spelling(
        adsl, name, end, imputation):
    """Every candidate of the records with a dose above zero or named placebo (suffix D:
    complete and with a known month, of the start and of each end rule) takes a placebo
    record beside a dose in each of the three spellings."""
    (early, late), start, ends = SPELLING_DATES[imputation]
    s1 = adsl(ex_changed(f"s1_placebo_{name}_{imputation}", extra=(
        ("S1", 5, f"{name} patch", 0.0, *early),
        ("S1", 6, f"{name} patch", 0.0, *late))), end=end, imputation=imputation)["S1"]
    assert (s1["TRTSDT"], s1["TRTEDT"]) == (start, ends[end])


def test_a_zero_dose_record_of_a_dosed_subject_still_has_no_dose(adsl):
    """The probes zero_dose_record_before_first_dose and undosed_record_after_last_dose: S1
    has records with a dose, so its records of the same treatment with EXDOSE 0, before the
    first dose and after the last, take no part."""
    s1 = adsl(ex_changed("s1_zero_dose_records", extra=(
        ("S1", 5, "Low Dose", 0.0, "2024-03-05", "2024-03-06"),
        ("S1", 6, "Low Dose", 0.0, "2024-04-25", "2024-04-28"))))["S1"]
    assert (s1["TRTSDT"], s1["TRTEDT"]) == (dt.date(2024, 3, 10), dt.date(2024, 4, 20))


@pytest.mark.parametrize("name", PLACEBO_SPELLINGS)
def test_a_placebo_record_of_a_dosed_subject_counts_in_each_spelling(adsl, name):
    """A placebo record beside records with a dose (a double-dummy design gives a subject
    both): EXTRT names placebo, so it has a dose, in each of the three spellings."""
    s1 = adsl(ex_changed(f"s1_placebo_{name}", extra=(
        ("S1", 5, f"{name} patch", 0.0, "2024-03-05", "2024-03-06"),)))["S1"]
    assert s1["TRTSDT"] == dt.date(2024, 3, 5)


def test_known_gap_a_control_not_named_placebo_beside_a_dose_takes_no_part(adsl):
    """Known gap 1 (SME-130): a zero-dose control that EXTRT does not name placebo, in a
    subject who also has records with a dose (a crossover or a double-dummy design), takes no
    part: S1's vehicle record before its first dose leaves the treatment start alone."""
    s1 = adsl(ex_changed("s1_vehicle", extra=(
        ("S1", 5, "Vehicle", 0.0, "2024-03-05", "2024-03-06"),)))["S1"]
    assert s1["TRTSDT"] == dt.date(2024, 3, 10)


def test_known_gap_an_active_subject_with_only_zero_doses_counts_as_dosed(adsl):
    """Known gap 2 (SME-130): S3, in Low Dose and never dosed, with one exposure record of
    its treatment at EXDOSE 0 (a study that writes a dose not given as EXDOSE 0 in EX; SDTMIG
    puts it in EC with ECOCCUR N), counts as dosed: it gets a treatment start and the safety
    flag. Held as it is, so that a later change of the rule sees it."""
    s3 = adsl(ex_changed("s3_zero_dose_only", extra=(
        ("S3", 1, "Low Dose", 0.0, "2024-03-15", "2024-03-20"),)))["S3"]
    assert (s3["TRTSDT"], s3["SAFFL"]) == (dt.date(2024, 3, 15), "Y")
