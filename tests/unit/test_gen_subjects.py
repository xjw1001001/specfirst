"""The subject process and the SDTM written from it (PLAN.md section 6.4, stages S2 and S4)."""

from __future__ import annotations

import datetime

import pyarrow.parquet as pq
import pytest

from specfirst.compile import catalog as catalogs
from specfirst.gen import GENERATOR, datasetjson, pgfix, sdtm, study, subjects
from specfirst.gen import design as designs
from specfirst.gen.rng import Stream

SEED = "test-subjects"


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def design(catalog):
    return pgfix.sample(SEED, study.catalog_label(catalog))


@pytest.fixture(scope="module")
def people(design):
    ctx = subjects.Context.of(design)
    found = subjects.base_subjects(ctx, Stream(SEED, "base"))
    subjects.assign_identifiers(design, found)
    return found


def test_every_arm_gets_exactly_its_planned_number(design, people):
    for arm in designs.arms(design):
        randomized = [s for s in people if s.planned_arm == arm["name"]]
        assert len(randomized) == arm["plannedNumber"]
        # In the base process a randomized subject is dosed with the planned treatment.
        assert all(s.actual_arm == s.planned_arm and s.first_dose for s in randomized)
    failures = [s for s in people if s.state == "screen_failure"]
    assert failures and all(s.planned_arm is None and not s.doses for s in failures)


def test_the_process_is_a_function_of_design_and_seed(design):
    ctx = subjects.Context.of(design)
    first = [subjects.as_record(s) for s in subjects.base_subjects(ctx, Stream(SEED, "base"))]
    again = [subjects.as_record(s) for s in subjects.base_subjects(ctx, Stream(SEED, "base"))]
    other = [subjects.as_record(s) for s in subjects.base_subjects(ctx, Stream("else", "base"))]
    assert first == again and first != other


def test_the_dates_of_a_subject_are_in_order(design, people):
    start = datetime.date.fromisoformat(design["study"]["startDate"])
    planned = designs.treatment_days(design)
    for s in people:
        assert start <= s.consent <= s.end_of_study
        if s.first_dose is None:
            continue
        assert s.consent < s.first_dose <= s.last_dose <= s.end_of_study
        assert (s.last_dose - s.first_dose).days + 1 <= planned + 8
        ordered = sorted(s.doses, key=lambda d: d.start)
        assert ordered[0].start == s.first_dose and ordered[0].start_time
        assert ordered[-1].end == s.last_dose
        for before, after in zip(ordered, ordered[1:], strict=False):
            assert before.end + subjects.DAY == after.start  # no gap, no overlap
        for event in s.events:
            assert event.end is None or event.start <= event.end
            assert event.start >= s.consent
        # Base events either end before the first dose or start after its day.
        assert all(e.start > s.first_dose or (e.end and e.end < s.first_dose) for e in s.events)
        # No base event starts after the last dose: such events come from probes.
        assert all(e.start <= s.last_dose for e in s.events)


def test_a_death_ends_everything(design):
    ctx = subjects.Context.of(design)
    found = []
    for number in range(40):
        found += subjects.base_subjects(ctx, Stream(f"deaths-{number}", "base"))
        dead = [s for s in found if s.death]
        if dead:
            break
    assert dead, "no fatal event in 40 studies: the model lost its deaths"
    for s in dead:
        assert s.end_of_study == s.death and s.last_dose <= s.death
        assert all(v.date <= s.death for v in s.visits)
        assert [d.decod for d in s.dispositions if d.category == "DISPOSITION EVENT"] == ["DEATH"]
        assert sum(e.fatal for e in s.events) == 1


def test_no_subject_of_the_spared_arm_dies(design):
    ctx = subjects.Context.of(design)
    for number in range(15):
        found = subjects.base_subjects(ctx, Stream(f"spared-{number}", "base"), spared="PBO")
        assert not any(s.death for s in found if s.planned_arm == "PBO")


def test_identifiers_are_unique_and_follow_the_consent(design, people):
    assert len({s.usubjid for s in people}) == len(people)
    assert [s.usubjid for s in people] == sorted(s.usubjid for s in people)
    study_id = designs.study_id(design)
    for s in people:
        assert s.usubjid == f"{study_id}-{s.subjid}" and s.subjid.startswith(s.site + "-")
    by_site: dict[str, list] = {}
    for s in people:
        by_site.setdefault(s.site, []).append(s)
    for members in by_site.values():
        assert [m.consent for m in members] == sorted(m.consent for m in members)


@pytest.fixture(scope="module")
def tables(design, people):
    return sdtm.build(design, people)


def test_every_row_has_every_variable_of_its_domain(design, tables):
    assert list(tables) == list(sdtm.ORDER)
    for name, rows in tables.items():
        names = [v.name for v in sdtm.domain_of(name, design).variables]
        assert rows, name
        assert all(list(row) == names for row in rows)
        assert all(row["DOMAIN"] == name for row in rows)
        for variable in sdtm.domain_of(name, design).variables:
            if variable.core == "Req":
                assert all(row[variable.name] is not None for row in rows), variable.name


def test_keys_are_unique_and_sequence_numbers_count_from_one(tables):
    for name, rows in tables.items():
        domain = sdtm.DOMAINS[name]
        keys = [tuple(row[key] for key in domain.keys) for row in rows]
        if name != "VS":  # the natural key of VS is not unique for repeated measurements
            assert len(set(keys)) == len(keys), name
        seq = f"{name}SEQ"
        if seq in rows[0] and "USUBJID" in rows[0]:
            per_subject: dict[str, list[int]] = {}
            for row in rows:
                per_subject.setdefault(row["USUBJID"], []).append(row[seq])
            assert all(numbers == list(range(1, len(numbers) + 1))
                       for numbers in per_subject.values()), name


def test_dm_follows_sdtmig_3_4_for_subjects_without_an_arm(design, people, tables):
    by_subject = {row["USUBJID"]: row for row in tables["DM"]}
    assert len(by_subject) == len(people)
    for s in people:
        row = by_subject[s.usubjid]
        if s.state == "screen_failure":
            assert (row["ARMCD"], row["ARM"], row["ACTARMCD"]) == (None, None, None)
            assert row["ARMNRS"] == "SCREEN FAILURE" and row["RFSTDTC"] is None
        else:
            arm = designs.arm(design, s.planned_arm)
            assert (row["ARMCD"], row["ARM"]) == (arm["name"], arm["description"])
            assert row["ARMNRS"] is None
            assert row["RFSTDTC"] == s.first_dose.isoformat()
            assert row["RFXSTDTC"] == f"{s.first_dose.isoformat()}T{s.first_dose_time}"
            assert row["RFXENDTC"] == row["RFENDTC"] == s.last_dose.isoformat()
        assert row["DTHFL"] == ("Y" if s.death else None)
    # The values SCRNFAIL and NOTASSGN of earlier SDTMIG versions are never written.
    assert not {row["ARMCD"] for row in tables["DM"]} & {"SCRNFAIL", "NOTASSGN"}


def test_an_element_is_ordered_within_the_planned_arm_only(design, people, catalog):
    """Review of gen-1a, finding F24: the screening element of a subject without an arm."""
    twin, _ = study.simulate(design, catalog, SEED, "twin")
    rows = sdtm.build(design, twin, ("TA", "SE"))
    order = {(row["ARMCD"], row["ETCD"]): row["TAETORD"] for row in rows["TA"]}
    by_subject = {s.usubjid: s for s in twin}
    without_arm = 0
    for row in rows["SE"]:
        subject = by_subject[row["USUBJID"]]
        if subject.planned_arm is None:
            # A screen failure, or the subject who was dosed without being assigned.
            assert row["TAETORD"] is None
            without_arm += 1
        else:
            # The order of TA for the planned arm; empty for the element of another arm.
            assert row["TAETORD"] == order.get((subject.planned_arm, row["ETCD"]))
    assert without_arm > 3
    # catalog@4's probe subject_without_disposition_or_dose adds a subject still in
    # screening (catalog-4a; the default pair from catalog-4d).
    still = {"in_screening"} if "pop.adsl.subjects" in catalog.entries else set()
    assert {s.state for s in twin if s.planned_arm is None} == {
        "screen_failure", "not_assigned", *still}


def test_a_record_after_the_end_of_participation_is_in_follow_up(design, catalog):
    """Review of gen-1a, finding F28: the epoch is that of an element of the subject; an
    event after the last element lies after the treatment, never in it. (Leaving the epoch
    empty was tried first: CORE-000701 reports such a record.)"""
    twin, log = study.simulate(design, catalog, SEED, "twin")
    rows = sdtm.build(design, twin, ("DM", "SE", "AE", "DS", "VS", "EX"))
    ends = {row["USUBJID"]: row["RFPENDTC"] for row in rows["DM"]}
    elements: dict[str, list[dict]] = {}
    for row in rows["SE"]:
        elements.setdefault(row["USUBJID"], []).append(row)
    late = set()
    for row in rows["AE"]:
        start, subject = row["AESTDTC"], row["USUBJID"]
        if not start or len(start) < 10:
            continue  # a partial or missing date falls in no element by itself
        inside = [e["EPOCH"] for e in elements[subject]
                  if e["SESTDTC"] <= start and (start < e["SEENDTC"] or (
                      start == e["SEENDTC"] and e is elements[subject][-1]))]
        if start > ends[subject]:
            assert row["EPOCH"] == "FOLLOW-UP" and not inside
            late.add(subject)
        else:
            assert row["EPOCH"] is not None and row["EPOCH"] in inside
    # catalog@2 has no probe of an event after the end of the study (#3): the subject
    # without an exposure end date has the only one.
    planted = {s for r in log if r["probe"] == "no_exposure_end_date" for s in r["subjects"]}
    assert late == planted and len(planted) == 1
    # No other record of a subject lies after the end of the participation. A subject
    # still in screening (catalog@4's probe subject_without_disposition_or_dose) has no
    # end of participation yet, and only the records of the screening visit.
    screening = {s.usubjid for s in twin if s.state == "in_screening"}
    assert {subject for subject, end in ends.items() if end is None} == screening
    for name, variable in (("DS", "DSSTDTC"), ("VS", "VSDTC"), ("EX", "EXSTDTC")):
        for row in rows[name]:
            assert row["EPOCH"] is not None
            if row["USUBJID"] in screening:
                assert name != "EX" and row["EPOCH"] == "SCREENING"
                continue
            assert row[variable][:10] <= ends[row["USUBJID"]] or len(row[variable]) < 10


def test_study_days_have_no_day_zero(tables):
    assert sdtm.study_day("2021-03-10", "2021-03-10") == 1
    assert sdtm.study_day("2021-03-09", "2021-03-10") == -1
    assert sdtm.study_day("2021-03-12T08:00", "2021-03-10") == 3
    assert sdtm.study_day("2021-03", "2021-03-10") is None
    assert sdtm.study_day("2021-03-12", None) is None
    days = [row["AESTDY"] for row in tables["AE"] if row["AESTDY"] is not None]
    assert days and 0 not in days


def test_what_the_house_specs_rely_on(design, tables):
    """docs/state/std.md, 'For other tracks': the conventions of the SDTM that the specs read."""
    read = {
        "DM": ["ARM", "ARMCD", "ACTARM", "RFSTDTC", "RFXSTDTC", "AGE", "AGEU", "SEX", "RACE",
               "ETHNIC", "SUBJID", "SITEID"],
        "EX": ["EXSEQ", "EXTRT", "EXDOSE", "EXSTDTC", "EXENDTC"],
        "DS": ["DSSEQ", "DSCAT", "DSSCAT", "DSDECOD", "DSSTDTC"],
        "SV": ["VISIT", "VISITNUM"],
        "VS": ["VSSEQ", "VSTESTCD", "VSTEST", "VSSTRESN", "VSDTC", "VISIT", "VISITNUM",
               "VISITDY"],
        "AE": ["AESEQ", "AETERM", "AEDECOD", "AESOC", "AESEV", "AESER", "AEREL", "AEACN",
               "AEOUT", "AESDTH", "AESTDTC", "AEENDTC"],
    }
    for name, variables in read.items():
        assert set(variables) <= set(tables[name][0]), name
    placebo = [row for row in tables["EX"] if row["EXDOSE"] == 0]
    assert placebo and all("PLACEBO" in row["EXTRT"] for row in placebo)
    assert all("PLACEBO" not in row["EXTRT"] for row in tables["EX"] if row["EXDOSE"] > 0)
    assert all(row["VISITDY"] is not None for row in tables["VS"])  # no unscheduled visit yet
    assert {row["DSCAT"] for row in tables["DS"]} == {"DISPOSITION EVENT", "PROTOCOL MILESTONE"}
    scale = set(design["collection"]["adverseEvents"]["causality"])
    assert {row["AEREL"] for row in tables["AE"]} <= scale


def test_controlled_terms_are_terms_of_the_table(tables):
    from specfirst.gen import terms

    for name, rows in tables.items():
        for variable in sdtm.DOMAINS[name].variables:
            if variable.codelist in terms.CT:
                allowed = set(terms.CT[variable.codelist]["terms"])
                used = {row[variable.name] for row in rows} - {None}
                assert used <= allowed, (name, variable.name, sorted(used - allowed))
    decods = {row["DSDECOD"] for row in tables["DS"]}
    assert decods <= set(terms.CT["NCOMPLT"]["terms"]) | set(terms.CT["PROTMLST"]["terms"])


def test_the_dictionary_is_ours_and_complete():
    from specfirst.gen import terms

    rows = terms.ae_terms()
    assert len({row["pt"] for row in rows}) == len(rows) >= 30
    assert len({row["pt_code"] for row in rows}) == len(rows)
    assert all(row[key] for row in rows for key in ("soc", "hlgt", "hlt", "pt", "llt"))
    assert terms.AE_DICTIONARY != "MedDRA"


def test_parquet_and_dataset_json_hold_the_same_rows(design, tables, people, tmp_path):
    label = "specfirst-m1 test"
    study.write_dataset(tmp_path, design, tables, label, study.data_stamp(people))
    for name, rows in tables.items():
        names, read_back = datasetjson.read_rows(tmp_path / f"{name.lower()}.json")
        assert names == [v.name for v in sdtm.domain_of(name, design).variables]
        table = pq.read_table(tmp_path / f"{name.lower()}.parquet")
        assert table.column_names == names
        assert table.to_pylist() == read_back == rows, name
        note = table.schema.metadata[b"specfirst"].decode("ascii")
        assert GENERATOR in note and label in note
    text = (tmp_path / "define.xml").read_text(encoding="ascii")
    assert f"for the catalog {label}" in text and 'def:DefineVersion="2.1.0"' in text
    for name in tables:
        assert f'<ItemGroupDef OID="IG.{name}"' in text
    assert text.count("<ItemDef ") == sum(len(sdtm.domain_of(n, design).variables) for n in tables)
    assert 'def:HasNoData="Yes"' in text  # ACTARMUD holds no value
    # Text files carry no clock: the stamp is the last date of the study.
    stamp = study.data_stamp(people)
    assert f'CreationDateTime="{stamp}"' in text
    assert max(s.end_of_study for s in people).isoformat() in stamp


def test_a_domain_list_limits_what_is_written(design, people):
    limited = sdtm.build(design, people, ("DM", "AE"))
    assert list(limited) == ["DM", "AE"]


def test_a_study_of_the_scope_m1_writes_time_points_and_the_body_mass_index(catalog, design,
                                                                             people):
    m1 = pgfix.sample(SEED, study.catalog_label(catalog), "m1")
    # The draws of the slice stay: the same subjects, measured alike.
    assert designs.scope(m1) == "m1" and designs.scope(design) == "ae-summary-first"
    assert {k: v for k, v in m1.items() if k not in ("scope", "generator", "studyDesign",
                                                      "collection")} == \
        {k: v for k, v in design.items() if k not in ("generator", "studyDesign",
                                                       "collection")}
    ctx = subjects.Context.of(m1)
    found = subjects.base_subjects(ctx, Stream(SEED, "base"))
    subjects.assign_identifiers(m1, found)
    assert [(s.usubjid, [(v.code, v.value) for v in s.vitals if v.code != "BMI"])
            for s in found] == [(s.usubjid, [(v.code, v.value) for v in s.vitals])
                                for s in people]
    rows = sdtm.build(m1, found, ("VS",))["VS"]
    first = designs.timepoints(m1)[0]
    for row in rows:
        timed = row["VSTESTCD"] in designs.timepoint_tests(m1)
        assert (row["VSTPT"], row["VSTPTNUM"], row["VSPOS"]) == (
            (first["name"], first["number"], first["position"]) if timed else (None, None, None))
    assert "VSTPT" not in sdtm.build(design, people, ("VS",))["VS"][0]
    assert sdtm.domain_of("VS", m1).keys[-2:] == ("VSTPTNUM", "VSDTC")
    # The body mass index of the screening visit: its weight over the square of its height.
    by_visit: dict[tuple[str, float], dict[str, float]] = {}
    for row in rows:
        by_visit.setdefault((row["USUBJID"], row["VISITNUM"]), {})[row["VSTESTCD"]] = \
            row["VSSTRESN"]
    collected = [values for values in by_visit.values() if "BMI" in values]
    assert collected and all(
        values["BMI"] == round(values["WEIGHT"] / (values["HEIGHT"] / 100) ** 2, 1)
        for values in collected)
    assert {row["VISITNUM"] for row in rows if row["VSTESTCD"] == "BMI"} == {1.0}


def test_the_last_result_before_exposure_compares_times_in_a_study_of_the_scope_m1(catalog):
    m1 = pgfix.sample(SEED, study.catalog_label(catalog), "m1")
    ctx = subjects.Context.of(m1)
    subject = next(s for s in subjects.base_subjects(ctx, Stream(SEED, "base")) if s.dosed)
    subjects.assign_identifiers(m1, [subject])
    day1 = [v for v in subject.vitals if v.date == subject.first_dose and v.code == "PULSE"]
    assert len(day1) == 1
    later = subjects.Vital(**{**day1[0].__dict__, "value": day1[0].value + 7,
                              "time": "23:59", "timepoint": 2, "position": "STANDING"})
    subject.vitals.append(later)
    rows = [r for r in sdtm.build(m1, [subject], ("VS",))["VS"] if r["VSTESTCD"] == "PULSE"]
    flagged = [r for r in rows if r["VSLOBXFL"] == "Y"]
    assert len(flagged) == 1 and flagged[0]["VSDTC"] == day1[0].date.isoformat()
    timed = next(r for r in rows if r["VSDTC"].endswith("T23:59"))
    assert timed["VSTPTNUM"] == 2 and timed["VSPOS"] == "STANDING"
