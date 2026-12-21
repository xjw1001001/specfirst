"""The parts of three probes of the slice for the vital signs table by visit (ADR-048, the
amendment of gen-2c; the third writing of the m1 kits of gen-2c left their decisions
unseparated in that table): reference_start_before_first_dose (date.studyday.origin),
no_exposure_end_date (trt.end.source) and two_disposition_events (disp.status.record).

Each is planted in the twin of a study of the scope m1 where the conditions of
reaches.REACHES_M1 say the table can show a difference, and not elsewhere; found again in
the SDTM; missed when undone (rule R5); and separating every pair of alternatives by a
calculation by hand of the record ADVS keeps (catalog@3: bds.window.table,
bds.window.tiebreak, bds.eot.record last_on_treatment_value, trt.end.source,
disp.status.record; open-default@3 advs.yaml: ADY, _AWDIFF, _EOTCAND).

Kits 1, 5 and 8 of the seed gen-2c: kit 1 nominal visits and closest_then_earlier, kit 5
midpoint windows and last_record (End of Treatment not shown in either), kit 8 nominal
visits and last_record with End of Treatment shown, the last value on treatment and the
treatment end ds_date_when_ex_missing.
"""

from __future__ import annotations

import copy
import datetime
import itertools

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile.template import midpoint_windows
from specfirst.gen import decisions, kits, plant_vitals, present, reaches, scopes, sdtm, study

KITS = (("gen-2c", 1), ("gen-2c", 5), ("gen-2c", 8))
FAMILY = plant_vitals.FAMILY
PARTS = {
    "reference_start_before_first_dose@tfl-vitals-by-visit": "date.studyday.origin",
    "no_exposure_end_date@tfl-vitals-by-visit": "trt.end.source",
    "two_disposition_events@tfl-vitals-by-visit": "disp.status.record",
}
Date = datetime.date
DAY = datetime.timedelta(days=1)


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def studies(root, catalog):
    """kit -> (design, vector, log, SDTM) of the twin of each kit."""
    house = houses.load(houses.default_dir(root))
    found = {}
    for seed, number in KITS:
        kit_seed = kits.kit_seed(seed, number)
        design, _, vector, _ = kits.m1_design(
            catalog, house, kit_seed, study.catalog_label(catalog), kits.split_of(number),
            decisions.m1_scenario(number - 1))
        people, log = study.simulate(design, catalog, kit_seed, "twin", vector=vector)
        found[(seed, number)] = design, vector, log, sdtm.build(design, people)
    return found


def _parts(log):
    return {present.part_name(record): record for record in log
            if present.part_name(record) in PARTS}


def _view(vector):
    return scopes.view(vector, FAMILY)


def _subjects(tables, subject, name):
    return [row for row in tables[name] if row["USUBJID"] == subject]


def _date(text):
    return Date.fromisoformat(text[:10]) if text and len(text) >= 10 else None


# -- the calculation by hand ------------------------------------------------------------


def _kept(tables, subject, test, visit, view, origin, target):
    """The value ADVS keeps for a subject at an analysis visit when the study day counts
    from `origin`; None when the visit has no record of it."""
    first = _date(next(r for r in tables["DM"] if r["USUBJID"] == subject)["RFXSTDTC"])
    rows = [r for r in _subjects(tables, subject, "VS")
            if r["VSTESTCD"] == test and _date(r["VSDTC"]) > first]
    window, tiebreak = view["bds.window.table"], view["bds.window.tiebreak"]["rule"]

    def day(row):
        return (_date(row["VSDTC"]) - origin).days + 1

    if window["rule"] == "nominal_visit":
        found = [r for r in rows if r["VISIT"] == visit and r["VISITDY"] is not None]
    else:
        listed = window["windows"] if window["rule"] == "protocol_windows" else \
            midpoint_windows(window["visits"])
        low, high = next((w["low"], w["high"]) for w in listed if w["visit"] == visit)
        found = [r for r in rows if day(r) >= low and (high is None or day(r) <= high)]
    if not found:
        return None
    ordered = sorted(found, key=lambda r: (r["VSDTC"], r["VSSEQ"]))
    if tiebreak == "last_record":
        return ordered[-1]["VSSTRESN"]
    if tiebreak == "closest_then_later":
        return sorted(reversed(ordered), key=lambda r: abs(day(r) - target))[0]["VSSTRESN"]
    return sorted(ordered, key=lambda r: abs(day(r) - target))[0]["VSSTRESN"]


def _complete(text):
    return bool(text) and len(text) >= 10 and "--" not in text


def _end(tables, subject, source, end_of_study):
    """The treatment end date of a subject under a source of trt.end.source and a value of
    disp.status.record, by hand from the templates of catalog@3."""
    exposure = sorted(_subjects(tables, subject, "EX"), key=lambda r: r["EXSEQ"])
    dosed = [r for r in exposure
             if r["EXDOSE"] > 0 or (r["EXDOSE"] == 0 and "PLACEBO" in r["EXTRT"].upper())]
    events = sorted((r for r in _subjects(tables, subject, "DS")
                     if r["DSCAT"] == "DISPOSITION EVENT"), key=lambda r: r["DSSEQ"])
    own = events if end_of_study["rule"] == "disposition_event" else \
        [r for r in events if r["DSSCAT"] == end_of_study["subcategory"]]
    ends = [_date(r["EXENDTC"]) for r in dosed if _complete(r["EXENDTC"])]
    if source == "last_ex_end_date":
        return max(ends, default=None)
    if source == "last_ex_record_end":
        return max((_date(r["EXENDTC"]) for r in exposure if _complete(r["EXENDTC"])),
                   default=None)
    if source == "last_ex_start_date":
        return max(_date(r["EXSTDTC"]) for r in dosed)
    if source == "ds_date_when_ex_missing":
        return max(ends) if ends else (_date(own[-1]["DSSTDTC"]) if own else None)
    if not exposure[-1]["EXENDTC"]:
        return _date(events[0]["DSSTDTC"]) if events else None
    return _date(exposure[-1]["EXENDTC"])


def _end_of_treatment(tables, subject, test, end):
    """The last value on treatment: the last after the first dose date, on or before the
    end date (every one when there is none)."""
    first = _date(next(r for r in tables["DM"] if r["USUBJID"] == subject)["RFXSTDTC"])
    rows = sorted((r for r in _subjects(tables, subject, "VS")
                   if r["VSTESTCD"] == test and _date(r["VSDTC"]) > first
                   and (end is None or _date(r["VSDTC"]) <= end)),
                  key=lambda r: (r["VSDTC"], r["VSSEQ"]))
    return rows[-1]["VSSTRESN"] if rows else None


def _column_moves(tables, record, values, one, two):
    """Whether the logged subjects give the cell End of Treatment of some treatment column
    another n or sum under two values of the decision; values: subject -> value -> cell."""
    arms = {r["USUBJID"]: r["ACTARMCD"] for r in tables["DM"]}
    for arm in {arms[s] for s in record["subjects"]}:
        own = [values[s] for s in record["subjects"] if arms[s] == arm]
        first = [v[one] for v in own if v[one] is not None]
        second = [v[two] for v in own if v[two] is not None]
        if len(first) != len(second) or abs(sum(first) - sum(second)) > 1e-9:
            return True
    return False


SOURCES = ("last_ex_end_date", "last_ex_record_end", "last_ex_start_date",
           "ds_date_when_ex_missing", "last_ex_record_end_else_disposition")


# -- the tests --------------------------------------------------------------------------


def test_every_part_has_a_recipe_and_a_check():
    for part in PARTS:
        assert part in plant_vitals.RECIPES and part in plant_vitals.FINDERS


def test_a_part_is_planted_where_the_table_can_show_its_decision_and_only_there(studies):
    planted = {}
    for kit, (_, vector, log, _) in studies.items():
        view = _view(vector)
        found = _parts(log)
        for part, entry_id in PARTS.items():
            wanted = scopes.included(vector, FAMILY) and reaches.claimed(
                FAMILY, entry_id, view, {}, 4)
            assert (part in found) is wanted, (kit, part)
            planted[(kit, part)] = part in found
    # The three kits plant every part somewhere and leave every part out somewhere.
    for part in PARTS:
        assert {planted[(kit, part)] for kit in studies} == {True, False}, part


def test_every_part_is_found_again(studies):
    for kit, (design, _, log, tables) in studies.items():
        for part, record in _parts(log).items():
            assert present.find(record, tables, design) == [], (kit, part)
            assert record["detail"]["family"] == FAMILY
            assert record["detail"]["shown"], (kit, part)


def test_the_two_origins_keep_different_values_at_the_planted_visit(studies):
    seen = set()
    for kit, (design, vector, log, tables) in studies.items():
        record = _parts(log).get("reference_start_before_first_dose@tfl-vitals-by-visit")
        if record is None:
            continue
        view = _view(vector)
        detail = record["detail"]
        (subject,) = record["subjects"]
        dm = next(r for r in tables["DM"] if r["USUBJID"] == subject)
        target = next(e["plannedDay"] for e in decisions.post_baseline_encounters(design)
                      if e["label"] == detail["visit"])
        values = [_kept(tables, subject, detail["test"], detail["visit"], view,
                        _date(dm[name]), target) for name in ("RFSTDTC", "RFXSTDTC")]
        assert values[0] != values[1], kit
        assert detail["visit"] in view["tfl.vs.scope"]["visits"]
        seen.add((view["bds.window.table"]["rule"], view["bds.window.tiebreak"]["rule"]))
    assert seen == {("nominal_visit", "closest_then_earlier"),
                    ("midpoint_windows", "last_record")}


def test_every_two_sources_of_the_treatment_end_differ_in_a_column(studies):
    found = 0
    for kit, (_, vector, log, tables) in studies.items():
        record = _parts(log).get("no_exposure_end_date@tfl-vitals-by-visit")
        if record is None:
            continue
        found += 1
        view = _view(vector)
        test = record["detail"]["test"]
        values = {s: {source: _end_of_treatment(tables, s, test, _end(
            tables, s, source, view["disp.status.record"])) for source in SOURCES}
                  for s in record["subjects"]}
        for one, two in itertools.combinations(SOURCES, 2):
            assert _column_moves(tables, record, values, one, two), (kit, one, two)
    assert found


def test_every_two_end_of_study_records_differ_in_a_column(studies):
    found = 0
    for kit, (design, vector, log, tables) in studies.items():
        record = _parts(log).get("two_disposition_events@tfl-vitals-by-visit")
        if record is None:
            continue
        found += 1
        assert _view(vector)["trt.end.source"]["rule"] == "ds_date_when_ex_missing"
        names = design["collection"]["disposition"]["subcategories"]
        options = {"event": {"rule": "disposition_event"},
                   **{name: {"rule": "disposition_event_by_subcategory", "subcategory": name}
                      for name in (names["treatment"], names["study"])}}
        test = record["detail"]["test"]
        values = {s: {label: _end_of_treatment(tables, s, test, _end(
            tables, s, "ds_date_when_ex_missing", value)) for label, value in options.items()}
                  for s in record["subjects"]}
        for one, two in itertools.combinations(sorted(options), 2):
            assert _column_moves(tables, record, values, one, two), (kit, one, two)
    assert found


# -- planted defects (rule R5) ----------------------------------------------------------


def _undo_origin(tables, record):
    """DM.RFSTDTC back on the first dose date."""
    (subject,) = record["subjects"]
    for row in tables["DM"]:
        if row["USUBJID"] == subject:
            row["RFSTDTC"] = row["RFXSTDTC"]


def _undo_origin_records(tables, record):
    """The later record of the planted visit moved onto the date of the first."""
    (subject,) = record["subjects"]
    rows = sorted((r for r in tables["VS"] if r["USUBJID"] == subject
                   and r["VSTESTCD"] == record["detail"]["test"]
                   and r["VISIT"] == record["detail"]["visit"]), key=lambda r: r["VSDTC"])
    rows[1]["VSDTC"] = rows[0]["VSDTC"]


def _undo_end_dates(tables, record):
    """The subject without an exposure end date gets one on every record."""
    subject = record["subjects"][0]
    for row in tables["EX"]:
        if row["USUBJID"] == subject:
            row["EXENDTC"] = row["EXSTDTC"]


def _undo_zero_dose(tables, record):
    """The record of dose zero gets the dose of the others."""
    subject = record["subjects"][1]
    rows = [r for r in tables["EX"] if r["USUBJID"] == subject]
    dose = max(r["EXDOSE"] for r in rows)
    for row in rows:
        row["EXDOSE"] = dose


def _undo_follow_up_value(tables, record):
    """The follow-up value of the subjects equal to their value of the last treatment
    visit: no source leaves the cell another value between those two visits."""
    test = record["detail"]["test"]
    last, follow = record["detail"]["visits"][-2:]
    for subject in record["subjects"]:
        rows = {r["VISIT"]: r for r in tables["VS"]
                if r["USUBJID"] == subject and r["VSTESTCD"] == test}
        rows[follow]["VSSTRESN"] = rows[last]["VSSTRESN"]


def _undo_study_record(tables, record):
    """The first subject loses its study-level disposition event."""
    subject = record["subjects"][0]
    study = record["detail"]["subcategories"][1]
    tables["DS"] = [r for r in tables["DS"] if not (
        r["USUBJID"] == subject and r["DSCAT"] == "DISPOSITION EVENT" and r["DSSCAT"] == study)]


DEFECTS = (
    ("reference_start_before_first_dose@tfl-vitals-by-visit", _undo_origin),
    ("reference_start_before_first_dose@tfl-vitals-by-visit", _undo_origin_records),
    ("no_exposure_end_date@tfl-vitals-by-visit", _undo_end_dates),
    ("no_exposure_end_date@tfl-vitals-by-visit", _undo_zero_dose),
    ("no_exposure_end_date@tfl-vitals-by-visit", _undo_follow_up_value),
    ("two_disposition_events@tfl-vitals-by-visit", _undo_study_record),
    ("two_disposition_events@tfl-vitals-by-visit", _undo_follow_up_value),
)


@pytest.mark.parametrize("part, undo", DEFECTS, ids=[f"{part.split('@')[0]}-{undo.__name__}"
                                                     for part, undo in DEFECTS])
def test_a_part_that_is_undone_in_the_data_is_missed(studies, part, undo):
    for kit, (design, _, log, tables) in studies.items():
        record = _parts(log).get(part)
        if record is None:
            continue
        broken = copy.deepcopy(tables)
        undo(broken, record)
        assert present.find(record, broken, design), (kit, part, undo.__name__)
