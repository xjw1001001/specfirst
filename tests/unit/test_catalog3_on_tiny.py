"""The draft pair (catalog@3, open-default@3) on the tiny study and on changed copies of it.

The gate check "yamaa run" shows that every alternative of catalog@3 runs on
the tiny study; these cases show that the alternatives and the house changes
of ADR-024 run to the values their statements speak of: the disposition date
after a last exposure record without an end date (trt.end.source), an
adverse event without a start date (ae.teae.no_start), post-baseline records
of named questionnaires (pop.efficacy.rule), a body mass index stored rounded
(demo.bmi.rule), and ADVS with ASEQ as its key, DTYPE null on a collected
record and the time points of bds.timepoint.handling: refused under
one_per_visit, kept apart under per_timepoint, and a check left out where the
SDTM lacks the variable it reads; the end-of-treatment record of the last
analysis visit after a stated one (bds.eot.record/last_analysis_visit).
"""

from __future__ import annotations

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst.compile import checks, tiny
from specfirst.compile import house as house_module
from specfirst.compile.compiler import compile_decisions, relative_reference

PAIR = ("catalog@3", "open-default@3")
KEYS = {"ADSL": ["USUBJID"], "ADAE": ["USUBJID", "AESEQ"], "ADVS": ["USUBJID", "ASEQ"]}
SCALES = ["ALZHEIMER'S DISEASE ASSESSMENT SCALE",
          "CLINICIAN'S INTERVIEW-BASED IMPRESSION OF CHANGE (CIBIC+)"]
LYING, STANDING = "AFTER LYING DOWN FOR 5 MINUTES", "AFTER STANDING FOR 1 MINUTE"
PER_TIMEPOINT = {"bds.timepoint.handling": {"rule": "per_timepoint"}}


@pytest.fixture(scope="module")
def standard(root):
    catalog, house = house_module.load_pair(root, *PAIR)
    return catalog, house, checks.base_vector(catalog, house)


def _vs(tables: dict, changes: dict[int, dict]) -> dict:
    """S1's VS records of the given sequence numbers changed."""
    vs = tables["vs"]
    rows = vs.to_pylist()
    for row in rows:
        if row["USUBJID"] == "S1" and row["VSSEQ"] in changes:
            row.update(changes[row["VSSEQ"]])
    return {**tables, "vs": pa.Table.from_pylist(rows, schema=vs.schema)}


def _two_time_points(tables: dict) -> dict:
    """S1's two baseline SYSBP records lying and standing, the Week 2 record lying."""
    return _vs(tables, {2: {"VSTPT": LYING, "VSTPTNUM": 1.0},
                        3: {"VSTPT": STANDING, "VSTPTNUM": 2.0},
                        4: {"VSTPT": LYING, "VSTPTNUM": 1.0}})


def _two_positions(tables: dict) -> dict:
    """S1's two baseline SYSBP records at one time point, in two positions."""
    return _vs(tables, {2: {"VSTPT": LYING, "VSTPTNUM": 1.0, "VSPOS": "SUPINE"},
                        3: {"VSTPT": LYING, "VSTPTNUM": 1.0, "VSPOS": "STANDING"}})


def _without(tables: dict, *names: str) -> dict:
    return {**tables, "vs": tables["vs"].drop_columns(list(names))}


@pytest.fixture(scope="module")
def build(standard, tmp_path_factory):
    """Compile a changed base vector, run it on changed tiny data, and return the rows of
    each dataset by key, or the problems of the first run that fails."""
    catalog, house, base = standard
    built: dict[str, object] = {}

    def run(name: str, decisions: dict | None = None, change=None, known: bool = False):
        if name in built:
            return built[name]
        folder = tmp_path_factory.mktemp("tiny3")
        tables = tiny.tables()
        if change is not None:
            tables = change(tables)
        (folder / "sdtm").mkdir()
        for domain, table in tables.items():
            pq.write_table(table, folder / "sdtm" / f"{domain}.parquet")
        decisions = decisions or {}
        records = [{**r, "value": decisions[r["id"]]} if r["id"] in decisions else r
                   for r in base]
        sdtm = ({stem: table.column_names for stem, table in tables.items()} if known
                else None)
        compiled = compile_decisions(
            catalog, house, records, relative_reference(house.directory, folder / "spec" / "adam"),
            sdtm_dir="../../sdtm", adam_dir="../../adam", sdtm=sdtm)
        compiled.write(folder / "spec")
        (folder / "adam").mkdir()
        rows: dict = {"compiled": compiled}
        for dataset in compiled.datasets:
            problems = checks.yamaa_run(folder / "spec" / "adam" / f"{dataset.lower()}.yaml")
            if problems:
                rows = {"problems": problems, "dataset": dataset}
                break
            table = pq.read_table(folder / "adam" / f"{dataset.lower()}.parquet")
            rows[dataset] = {tuple(row[k] for k in KEYS[dataset]): row
                             for row in table.to_pylist()}
        built[name] = rows
        return rows

    return run


def _advs(rows: dict) -> dict:
    """ADVS rows by (USUBJID, PARAMCD, VSSEQ, DTYPE)."""
    return {(r["USUBJID"], r["PARAMCD"], r["VSSEQ"], r["DTYPE"]): r for r in rows["ADVS"].values()}


@pytest.mark.parametrize("subject, expected", [
    ("S4", "2024-04-15"),  # its one record has no end date: the first disposition event
    ("S2", "2024-04-30"),  # the end date of its last record
    ("S3", None),  # never dosed: no treatment end, whatever the disposition
])
def test_the_disposition_date_ends_treatment_after_a_last_record_without_end(build, subject,
                                                                            expected):
    adsl = build("ex-fallback", {"trt.end.source": {
        "rule": "last_ex_record_end_else_disposition"}})["ADSL"]
    value = adsl[(subject,)]["TRTEDT"]
    assert (None if value is None else str(value)) == expected


@pytest.mark.parametrize("rule, expected", [("emergent", "Y"), ("not_emergent", None)])
def test_an_event_without_a_start_date_is_emergent_as_the_decision_says(build, rule, expected):
    adae = build(f"no-start-{rule}", {"ae.start.imputation": {"rule": "not_completed"},
                                      "ae.teae.no_start": {"rule": rule}})["ADAE"]
    assert adae[("S2", 1)]["ASTDT"] is None
    assert adae[("S2", 1)]["TRTEMFL"] == expected
    assert adae[("S1", 2)]["TRTEMFL"] == "Y"  # a dated event is not affected


def test_efficacy_evaluable_needs_a_post_baseline_record_of_each_questionnaire(build):
    adsl = build("scales", {"pop.efficacy.rule": {
        "rule": "post_baseline_records_of_scales", "scales": SCALES}})["ADSL"]
    assert adsl[("S1",)]["SAFFL"] == "Y" and adsl[("S1",)]["EFFFL"] == "Y"
    assert adsl[("S2",)]["EFFFL"] == "N"  # one questionnaire only
    assert adsl[("S3",)]["EFFFL"] == "N"  # no record, not dosed
    one = build("one-scale", {"pop.efficacy.rule": {
        "rule": "post_baseline_records_of_scales", "scales": SCALES[:1]}})["ADSL"]
    assert one[("S2",)]["EFFFL"] == ("Y" if one[("S2",)]["SAFFL"] == "Y" else "N")


def test_a_body_mass_index_stored_rounded_is_the_derived_one_rounded(build):
    derived = build("base")["ADSL"][("S1",)]["BMIBL"]
    rounded = build("bmi-1", {"demo.bmi.rule": {"rule": "derived_rounded", "decimals": 1}})
    assert derived is not None and round(derived, 1) != derived
    assert rounded["ADSL"][("S1",)]["BMIBL"] == pytest.approx(round(derived, 1))


def test_advs_is_keyed_by_aseq_and_dtype_is_null_on_a_collected_record(build):
    rows = build("base")
    advs = list(rows["ADVS"].values())
    for subject in ("S1", "S2"):
        numbers = sorted(r["ASEQ"] for r in advs if r["USUBJID"] == subject)
        assert numbers == list(range(1, len(numbers) + 1))
    assert {r["DTYPE"] for r in advs if r["AVISIT"] != "End of Treatment"} == {None}
    eot = [r for r in advs if r["AVISIT"] == "End of Treatment"]
    assert eot and {r["DTYPE"] for r in eot} == {"LOV"}
    by_record = _advs(rows)
    s1 = sorted((r["PARAMCD"], r["VSSEQ"], r["DTYPE"] or "", r["ASEQ"]) for r in advs
                if r["USUBJID"] == "S1")
    assert [entry[3] for entry in s1] == list(range(1, len(s1) + 1))  # by parameter, then seq
    assert "ATPT" not in by_record[("S1", "SYSBP", 2, None)]


def test_one_per_visit_refuses_two_time_points_in_one_visit(build):
    rows = build("two-time-points", change=_two_time_points)
    assert rows.get("dataset") == "ADVS"
    assert any("range_failed" in p and "_NTPTVIS" in p for p in rows["problems"]), rows


def test_per_timepoint_keeps_baseline_and_visits_per_time_point(build):
    rows = build("per-timepoint", PER_TIMEPOINT, _two_time_points)
    advs = _advs(rows)
    assert advs[("S1", "SYSBP", 2, None)]["ATPT"] == LYING
    assert advs[("S1", "SYSBP", 3, None)]["ATPTN"] == 2.0
    assert advs[("S1", "SYSBP", 2, None)]["ABLFL"] == "Y"  # the baseline of lying
    assert advs[("S1", "SYSBP", 3, None)]["ABLFL"] == "Y"  # the baseline of standing
    assert advs[("S1", "SYSBP", 4, None)]["BASE"] == 124.0  # lying: from record 2
    base = _advs(build("base"))
    assert base[("S1", "SYSBP", 4, None)]["BASE"] == 130.0  # one group: record 3


@pytest.mark.parametrize("decisions", [{}, PER_TIMEPOINT])
def test_two_positions_at_one_time_point_are_refused_either_way(build, decisions):
    rows = build(f"two-positions-{bool(decisions)}", decisions, _two_positions)
    assert rows.get("dataset") == "ADVS"
    assert any("range_failed" in p and ("_NPOSVIS" in p or "_NPOSTPT" in p)
               for p in rows["problems"]), rows


def test_a_check_is_left_out_where_the_sdtm_lacks_its_variable(build):
    rows = build("no-vstpt", change=lambda t: _without(t, "VSTPT", "VSTPTNUM"), known=True)
    assert "ADVS" in rows, rows.get("problems")
    fragment = rows["compiled"].files["adam/fragments/advs/bds.timepoint.handling.yaml"]
    assert "_NTPTVIS" not in fragment and "_NPOSVIS" in fragment
    assert ("adam:ADVS._NTPTVIS" not in
            rows["compiled"].binds[("bds.timepoint.handling", "mod-bds-visits")])
    known = build("known-columns", known=True)
    assert "_NTPTVIS" in known["compiled"].files["adam/fragments/advs/bds.timepoint.handling.yaml"]


def test_per_timepoint_without_vstpt_leaves_advs_out_with_a_warning(build):
    """Its records rest on the time point: the end-of-treatment record is one per time
    point (ADR-014: a dataset whose records rest on a variable the SDTM lacks)."""
    rows = build("per-timepoint-no-vstpt", PER_TIMEPOINT,
                 lambda t: _without(t, "VSTPT", "VSTPTNUM"), known=True)
    compiled = rows["compiled"]
    assert "ADVS" not in compiled.datasets and "ADSL" in rows
    assert "VSTPT" in compiled.left_out["adam:ADVS"]
    assert any(warning.startswith("ADVS is left out") for warning in compiled.warnings)


def test_without_visitdy_a_visit_is_unscheduled_by_its_name(build):
    """ADR-024, decision 6: in an SDTM without VISITDY the house's layer decides; a visit
    named UNSCHED... is unscheduled, every other one is scheduled."""
    rows = build("no-visitdy", change=lambda t: _without(t, "VISITDY"), known=True)
    assert "ADVS" in rows, rows.get("problems")
    entry = rows["compiled"].files["adam/advs.yaml"]
    assert "advs-without-visitdy.yaml" in entry
    advs = _advs(rows)
    assert advs[("S1", "SYSBP", 4, None)]["AVISIT"] == "WEEK 2"
    assert advs[("S1", "SYSBP", 5, None)]["AVISIT"] is None  # UNSCHEDULED 3.1
    excluded = _advs(build("no-visitdy-excluded", {"bds.unscheduled.use": {"rule": "excluded"}},
                           lambda t: _without(t, "VISITDY"), known=True))
    assert excluded[("S2", "SYSBP", 1, None)]["ABLFL"] is None  # UNSCHEDULED 1.1
    known = build("known-columns", known=True)
    assert "advs-without-visitdy.yaml" not in known["compiled"].files["adam/advs.yaml"]


def _eot(rows: dict, subject: str) -> list[dict]:
    return [r for r in rows["ADVS"].values()
            if r["USUBJID"] == subject and r["PARAMCD"] == "SYSBP" and r["DTYPE"] == "LOV"]


def test_the_last_analysis_visit_is_taken_whatever_the_treatment_end(build):
    """S1's last SYSBP record (Week 6) lies after its treatment end date: the default takes
    Week 4, the last on or before it; last_analysis_visit takes Week 6, and none when the
    stated visit is the last one."""
    base = _eot(build("base"), "S1")
    assert [(r["AVAL"], r["VISIT"], r["AVISITN"]) for r in base] == [(122.0, "WEEK 4", 9999)]
    later = _eot(build("eot-last-visit", {"bds.eot.record": {
        "rule": "last_analysis_visit", "after": 2}}), "S1")
    assert [(r["AVAL"], r["VISIT"], r["AVISIT"]) for r in later] == [
        (118.0, "WEEK 6", "End of Treatment")]
    assert _eot(build("eot-none-after", {"bds.eot.record": {
        "rule": "last_analysis_visit", "after": 9}}), "S1") == []
