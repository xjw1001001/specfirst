"""The probes of the vital signs table by visit and of the module mod-bds-visits: planted in
the twin of a study of the scope m1, found again in the SDTM, missed when broken (rule R5),
and separating what the catalog says by a calculation by hand of ADVS and of the table.

The calculation follows the house's spec of ADVS (standard/houses/open-default@3/adam/
advs.yaml) and the templates of the decisions of mod-bds-visits (catalog@3): baseline,
post-baseline, analysis visit, the record a tiebreak keeps, the end-of-treatment record,
and the refusals of bds.timepoint.handling. The table is taken on every dosed subject by
its actual arm; a cell differs between two vectors when its n differs, or a statistic by
more than the finest unit any decimals rule shows it in (mean and median 0.1, SD 0.01,
minimum and maximum 1).
"""

from __future__ import annotations

import copy
import datetime
import itertools
import statistics

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile.template import midpoint_windows
from specfirst.gen import (
    decisions,
    kits,
    plant_demog,
    plant_vitals,
    present,
    probes,
    scopes,
    sdtm,
    study,
    verify,
)
from specfirst.gen import design as designs

UNITS = ("mod-bds-visits", "tfl-vitals-by-visit")
PROBES = (
    "day_1_value_after_first_dose_time", "only_unscheduled_predose_value",
    "record_in_other_window_than_collected_visit", "record_in_gap_between_protocol_windows",
    "two_records_equally_far_from_target", "two_records_in_window_later_one_farther",
    "two_time_points_of_one_parameter_in_one_visit", "unscheduled_record_inside_window",
    "last_visit_after_treatment_end", "last_visit_early", "data_decimals_differ_from_stated",
)
# Kits of two sets of the scope m1: each scenario of the first (decisions.m1_scenario; kits
# 2, 6 and 9 have one treatment visit after day 1), and those of the second whose scenario
# decides a decision of mod-bds-visits or the analysis set of the table.
KITS = (*[("gen-1b", number) for number in range(1, 11)],
        *[("gen-1b-v3", number) for number in (2, 3, 4, 5, 9, 10)])
# Kit 1 plants the time points for per_timepoint, kit 4 for one_per_visit; kit 2 has one
# treatment visit after day 1.
DEFECTS = (("gen-1b", 1), ("gen-1b", 2), ("gen-1b", 4))
BDS = ("bds.baseline.rule", "bds.window.table", "bds.window.tiebreak", "bds.unscheduled.use",
       "bds.eot.record", "bds.timepoint.handling")
Date = datetime.date
DAY = datetime.timedelta(days=1)


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def planted(root, catalog):
    """kit -> (design, vector, log, SDTM) of each kit whose twin was planted, and kit -> the
    error of each kit that a recipe (of any family) could not plant."""
    house = houses.load(houses.default_dir(root))
    found, failed = {}, {}
    for seed, number in KITS:
        kit_seed = kits.kit_seed(seed, number)
        scenario = decisions.m1_scenario(number - 1)
        design, _ = kits.sample_design(kit_seed, study.catalog_label(catalog),
                                       kits.split_of(number), scenario, scopes.M1)
        vector = kits.draw_vector(catalog, house, design, kit_seed, kits.split_of(number),
                                  scenario["values"])
        try:
            people, log = study.simulate(design, catalog, kit_seed, "twin", vector=vector)
        except RuntimeError as error:
            failed[(seed, number)] = str(error)
            continue
        found[(seed, number)] = design, vector, log, sdtm.build(design, people)
    return found, failed


@pytest.fixture(scope="module")
def studies(planted):
    return planted[0]


def _kit(studies, kit):
    if kit not in studies:
        pytest.skip(f"kit {kit} was not planted (test_every_kit_is_planted)")
    return studies[kit]


def test_every_kit_is_planted(planted):
    """The other tests run on the kits that were planted; this one says which were not."""
    assert planted[1] == {}


def _mine(log):
    """The lines of the family's own probes; a part of a probe for another table (detail
    `family`, `present.part_name`) is not one of them."""
    return {record["probe"]: record for record in log if present.part_name(record) in PROBES}


def _view(vector):
    return scopes.view(vector, plant_vitals.FAMILY)


# -- the calculation by hand ------------------------------------------------------------


class Refused(Exception):
    """A verification of ADVS fails: no dataset, no table."""


def _date(text):
    return Date.fromisoformat(text[:10]) if text and len(text) >= 10 else None


def _moment(text):
    """The date and time of a collected text, and whether it has a time (00:00 imputed)."""
    if len(text) >= 16:
        return datetime.datetime.fromisoformat(text[:16]), True
    return datetime.datetime.combine(_date(text), datetime.time()), False


def _refuse(rows, view):
    """The verifications of bds.timepoint.handling over every record of one subject."""
    per_point = view["bds.timepoint.handling"]["rule"] == "per_timepoint"
    seen: dict[tuple, dict[str, set]] = {}
    for row in rows:
        key = (row["VSTESTCD"], row["VISITNUM"], row["VSTPT"] if per_point else "")
        found = seen.setdefault(key, {"points": set(), "positions": set()})
        if row["VSTPT"] is not None:
            found["points"].add(row["VSTPT"])
        if row["VSPOS"] is not None:
            found["positions"].add(row["VSPOS"])
    for found in seen.values():
        if len(found["positions"]) > 1 or (not per_point and len(found["points"]) > 1):
            raise Refused


def _windows_of(value):
    """The windows of a value of bds.window.table: [(visit, target, low, high)]."""
    if value["rule"] == "protocol_windows":
        return [(w["visit"], w["target"], w["low"], w["high"]) for w in value["windows"]]
    return [(w["visit"], w["target"], w["low"], w["high"])
            for w in midpoint_windows(value["visits"])]


def _analysis(rows, dm, view):
    """The analysis records of one subject and one test that the table counts, as
    (AVISIT, AVAL, CHG), sorted. A subject without a full first dose date (a probe of the
    slice) is left out: what the kit imputes for it is the same under every vector here."""
    if not _date(dm["RFXSTDTC"]):
        return []
    start, start_timed = _moment(dm["RFXSTDTC"])
    first = start.date()
    end = _date(dm["RFXENDTC"])
    baseline, window = view["bds.baseline.rule"], view["bds.window.table"]
    compete = view["bds.unscheduled.use"]["rule"] == "compete"
    per_point = view["bds.timepoint.handling"]["rule"] == "per_timepoint"
    found = []
    for row in rows:
        moment, timed = _moment(row["VSDTC"])
        when = moment.date()
        scheduled = row["VISITDY"] is not None and "UNSCHED" not in row["VISIT"]
        if baseline["rule"] == "last_before_first_dose":
            pre = when < first or (when == first and (not timed or not start_timed
                                                      or moment < start))
        elif baseline["rule"] == "last_on_or_before_first_dose_date":
            pre = when <= first
        else:
            pre = row["VISIT"] == baseline["visit"]
        post = when > first or (when == first and not pre and timed and start_timed
                                and moment >= start)
        day = sdtm.study_day(when.isoformat(), first.isoformat())
        if window["rule"] == "nominal_visit":
            visit, target, number = (row["VISIT"], row["VISITDY"], row["VISITNUM"]) \
                if scheduled else (None, row["VISITDY"], None)
        else:
            hit = [w for w in _windows_of(window)
                   if day >= w[2] and (w[3] is None or day <= w[3])]
            visit, target, number = (hit[0][0], hit[0][1], hit[0][1]) if hit else \
                (None, None, None)
        found.append({"row": row, "pre": pre, "post": post, "eligible": compete or scheduled,
                      "visit": visit, "target": target, "number": number,
                      "distance": None if target is None else abs(day - target),
                      "key": row["VSTPT"] if per_point else "", "when": when})
    records = []
    for key in sorted({item["key"] or "" for item in found}):
        group = [item for item in found if (item["key"] or "") == key]
        order = lambda item: (item["row"]["VSDTC"], item["row"]["VSSEQ"])   # noqa: E731
        candidates = [i for i in group if i["pre"] and i["eligible"]
                      and i["row"]["VSSTRESN"] is not None]
        flagged = max(candidates, key=order) if candidates else None
        base = flagged["row"]["VSSTRESN"] if flagged else None

        def change(item, base=base):
            value = item["row"]["VSSTRESN"]
            return value - base if item["post"] and base is not None else None

        if flagged:
            records.append(("Baseline", flagged["row"]["VSSTRESN"], None))
        competing = [i for i in group if i["post"] and i["eligible"] and i["visit"] is not None
                     and i["row"]["VSSTRESN"] is not None and i is not flagged]
        tiebreak = view["bds.window.tiebreak"]["rule"]
        for visit in sorted({i["visit"] for i in competing}):
            same = [i for i in competing if i["visit"] == visit]
            latest = sorted(same, key=order, reverse=True)
            if tiebreak == "closest_then_earlier":
                kept = sorted(same, key=lambda i: (i["distance"] is None, i["distance"] or 0,
                                                   order(i)))[0]
            elif tiebreak == "closest_then_later":
                kept = sorted(latest, key=lambda i: (i["distance"] is None,
                                                     i["distance"] or 0))[0]
            else:
                kept = latest[0]
            records.append((visit, kept["row"]["VSSTRESN"], change(kept)))
        eot = view["bds.eot.record"]
        usable = [i for i in group if i["post"] and i["eligible"]
                  and i["row"]["VSSTRESN"] is not None]
        if eot["rule"] == "last_on_treatment_value":
            chosen = [i for i in usable if end is None or i["when"] <= end]
            last = max(chosen, key=order) if chosen else None
        elif eot["rule"] == "last_analysis_visit":
            chosen = [i for i in usable if i["number"] is not None and i["number"] > eot["after"]]
            last = max(chosen, key=lambda i: (i["number"], *order(i))) if chosen else None
        else:
            last = None
        if last is not None:
            records.append((decisions.EOT_VISIT, last["row"]["VSSTRESN"], change(last)))
    return sorted(records, key=lambda r: (r[0], r[1], r[2] is None, r[2] or 0))


def _cells(tables, view):
    """The cells of the table, (arm, parameter, visit, measure) -> values, on every dosed
    subject by its actual arm. Raises Refused."""
    scope = view["tfl.vs.scope"]
    dm = {row["USUBJID"]: row for row in tables["DM"]}
    by_subject: dict[str, list[dict]] = {}
    for row in tables["VS"]:
        by_subject.setdefault(row["USUBJID"], []).append(row)
    cells: dict[tuple, list[float]] = {}
    for subject, rows in sorted(by_subject.items()):
        _refuse(rows, view)
        person = dm[subject]
        if not person["RFXSTDTC"] or not person["ACTARMCD"]:
            continue
        for test in scope["parameters"]:
            own = [row for row in rows if row["VSTESTCD"] == test]
            for visit, value, change in _analysis(own, person, view):
                if visit not in scope["visits"]:
                    continue
                cells.setdefault((person["ACTARMCD"], test, visit, "value"), []).append(value)
                if visit != decisions.BASELINE_VISIT and change is not None:
                    cells.setdefault((person["ACTARMCD"], test, visit, "change"),
                                     []).append(change)
    return cells


def _summary(values):
    return (len(values), statistics.fmean(values),
            statistics.stdev(values) if len(values) > 1 else None,
            statistics.median(values), min(values), max(values))


UNITS_SHOWN = (None, 0.1, 0.01, 0.1, 1.0, 1.0)


def _differ(one, two):
    """Whether two tables differ under every decimals rule a study may state."""
    if one is None or two is None:
        return (one is None) != (two is None)
    if one.keys() != two.keys():
        return True
    for key in one:
        first, second = _summary(one[key]), _summary(two[key])
        if first[0] != second[0]:
            return True
        for unit, a, b in zip(UNITS_SHOWN[1:], first[1:], second[1:], strict=True):
            if (a is None) != (b is None) or (a is not None and abs(a - b) > unit + 1e-9):
                return True
    return False


def _table(tables, view):
    try:
        return _cells(tables, view)
    except Refused:
        return None


def _subset(tables, subjects):
    """The rows of DM and VS of some subjects: what their part of the table reads."""
    return {name: [row for row in tables[name] if row["USUBJID"] in subjects]
            for name in ("DM", "VS")}


def _unreachable(entry_id, view):
    """Why no study separates two alternatives of an entry under this view, if it cannot."""
    visits = view["tfl.vs.scope"]["visits"]
    if entry_id == "bds.eot.record" and decisions.EOT_VISIT not in visits:
        return "the table does not show End of Treatment"
    if entry_id == "bds.unscheduled.use" and \
            view["bds.baseline.rule"]["rule"] == "scheduled_baseline_visit" and \
            view["bds.window.table"]["rule"] == "nominal_visit" and \
            (view["bds.eot.record"]["rule"] != "last_on_treatment_value"
             or decisions.EOT_VISIT not in visits):
        return "an unscheduled record is in no cell"
    return None


# -- the tests --------------------------------------------------------------------------


def test_every_probe_of_the_family_has_a_recipe_and_a_check(catalog, studies):
    # A key with "@" is the part of a probe of the slice (test_gen_vitals_parts.py).
    assert sorted(p for p in plant_vitals.RECIPES if "@" not in p) == sorted(PROBES)
    assert sorted(plant_vitals.FINDERS) == sorted({**plant_vitals.RECIPES, **plant_vitals.LATE})
    for design, _, _, _ in studies.values():
        listed = set(probes.needed(catalog, design, UNITS))
        assert set(PROBES) <= listed


def test_the_twin_carries_every_probe_and_each_is_found(catalog, studies):
    for kit, (design, _, log, tables) in studies.items():
        mine = _mine(log)
        assert sorted(mine) == sorted(PROBES), kit
        for record in mine.values():
            assert present.find(record, tables, design) == [], (kit, record["probe"])
            assert record["separates"] == probes.claimed_pairs(catalog, design, record["probe"])
        _, _, problems = present.coverage(catalog, design, log, tables, units=UNITS)
        assert not [line for line in problems
                    if any(line.startswith(f"probe {probe}:") for probe in PROBES)], kit


def test_the_lines_say_what_they_planted(studies):
    for kit, (_, vector, log, _) in studies.items():
        view = _view(vector)
        mine = _mine(log)
        variant = mine["two_time_points_of_one_parameter_in_one_visit"]["detail"]["variant"]
        assert variant == view["bds.timepoint.handling"]["rule"], kit
        baseline = view["bds.baseline.rule"]
        in_play = mine["only_unscheduled_predose_value"]["detail"]["scheduled_baseline_visit"]
        assert in_play == (baseline["visit"] if baseline["rule"] == "scheduled_baseline_visit"
                           else "BASELINE"), kit
        for record in mine.values():
            detail = record["detail"]
            assert detail["shown"] == ("not_shown" not in detail)
            if not scopes.included(vector, plant_vitals.FAMILY):
                assert detail["not_shown"] == "the study does not plan the table"
            elif record["probe"] != "data_decimals_differ_from_stated":
                assert detail["test"] == "SYSBP"
                assert detail["shown"] == (
                    record["probe"] not in ("last_visit_after_treatment_end", "last_visit_early")
                    or decisions.EOT_VISIT in view["tfl.vs.scope"]["visits"]), kit


def test_the_planted_subjects_are_in_every_analysis_set(studies):
    """Dosed as randomized, at every planned visit, with a value of every test measured at
    more than one visit before and after the first dose."""
    for kit, (design, _, log, tables) in studies.items():
        data = present.Data(tables)
        planned = {e["label"] for e in designs.encounters(design)}
        for record in _mine(log).values():
            for subject in record["subjects"]:
                dm = data.dm[subject]
                assert dm["RFXSTDTC"] and dm["ARMCD"] == dm["ACTARMCD"], (kit, subject)
                assert planned <= {row["VISIT"] for row in data.rows("SV", subject)}
                first = _date(dm["RFXSTDTC"])
                for test in decisions.repeated_tests(design):
                    dates = [_date(r["VSDTC"]) for r in data.vitals(subject, test)]
                    assert any(d <= first for d in dates) and any(d > first for d in dates), \
                        (kit, record["probe"], subject, test)


def test_exposure_records_and_visits_stay_in_order(studies):
    """The exposure records of a planted subject follow one another without a gap, from the
    first dose to the last, and each starts at a planned treatment visit; visit numbers
    follow the visit dates; the keys of VS stay unique."""
    for kit, (design, _, log, tables) in studies.items():
        data = present.Data(tables)
        treatment = {e["label"] for e in designs.encounters(design) if e["epochId"] == "TREATMENT"}
        for record in _mine(log).values():
            for subject in record["subjects"]:
                rows = data.exposure(subject)
                assert rows[0]["EXSTDTC"] == data.dm[subject]["RFXSTDTC"], (kit, subject)
                assert rows[-1]["EXENDTC"] == data.dm[subject]["RFXENDTC"]
                for one, two in itertools.pairwise(rows):
                    assert _date(two["EXSTDTC"]) == _date(one["EXENDTC"]) + DAY, (kit, subject)
                starts = {row["SVSTDTC"] for row in data.rows("SV", subject)
                          if row["VISIT"] in treatment}
                assert {row["EXSTDTC"][:10] for row in rows} <= starts, (kit, subject)
                visits = sorted(data.rows("SV", subject), key=lambda row: row["VISITNUM"])
                assert [row["SVSTDTC"] for row in visits] == \
                    sorted(row["SVSTDTC"] for row in visits), (kit, subject)
                unscheduled = [row for row in visits if row["VISITDY"] is None]
                assert all(row["VISIT"] == f"UNSCHEDULED {row['VISITNUM']:.1f}"
                           and row["SVUPDES"] == "Unscheduled visit" for row in unscheduled)
        keys = [(r["USUBJID"], r["VSTESTCD"], r["VISITNUM"], r["VSTPTNUM"], r["VSDTC"])
                for r in tables["VS"]]
        assert len(keys) == len(set(keys)), kit


def test_the_day_1_records_are_timed_an_hour_after_the_first_dose(studies):
    for kit, (_, _, log, tables) in studies.items():
        record = _mine(log)["day_1_value_after_first_dose_time"]
        subject = record["subjects"][0]
        start = next(r for r in tables["DM"] if r["USUBJID"] == subject)["RFXSTDTC"]
        dose = datetime.datetime.fromisoformat(start)
        on_day = [r for r in tables["VS"] if r["USUBJID"] == subject
                  and r["VSDTC"][:10] == start[:10]]
        assert on_day and all(datetime.datetime.fromisoformat(r["VSDTC"]) - dose
                              == datetime.timedelta(hours=1) for r in on_day), kit
        # By hand: screening value, then the value of day 1 `delta` above it.
        test = record["detail"]["test"]
        values = [r["VSSTRESN"] for r in sorted(
            (r for r in tables["VS"] if r["USUBJID"] == subject and r["VSTESTCD"] == test),
            key=lambda r: r["VSDTC"])]
        assert values[1] - values[0] == record["detail"]["delta"], kit


def test_a_delta_moves_the_mean_of_its_column_by_two_tenths(studies):
    for kit, (_, _, log, tables) in studies.items():
        arms = {r["USUBJID"]: r["ACTARMCD"] for r in tables["DM"]}
        for record in _mine(log).values():
            if "delta" not in record["detail"]:
                continue
            for subject in record["subjects"]:
                size = sum(1 for arm in arms.values() if arm == arms[subject])
                assert record["detail"]["delta"] / size >= 0.2, (kit, record["probe"])


def test_the_windows_are_those_of_the_design_by_hand():
    design = {"studyDesign": {"encounters": [
        {"name": "V1", "label": "SCREENING", "visitNumber": 1, "plannedDay": -14,
         "windowLower": 0, "windowUpper": 13, "epochId": "SCREENING"},
        {"name": "V2", "label": "BASELINE", "visitNumber": 2, "plannedDay": 1,
         "windowLower": 0, "windowUpper": 0, "epochId": "TREATMENT"},
        {"name": "V3", "label": "WEEK 2", "visitNumber": 3, "plannedDay": 15,
         "windowLower": 3, "windowUpper": 3, "epochId": "TREATMENT"},
        {"name": "V4", "label": "WEEK 4", "visitNumber": 4, "plannedDay": 29,
         "windowLower": 3, "windowUpper": 3, "epochId": "TREATMENT"},
        {"name": "V5", "label": "FOLLOW-UP", "visitNumber": 5, "plannedDay": 43,
         "windowLower": 3, "windowUpper": 3, "epochId": "FOLLOW-UP"}]}}
    assert plant_vitals.windows(design) == {
        "protocol_windows": {"WEEK 2": (12, 18), "WEEK 4": (26, 32), "FOLLOW-UP": (40, 46)},
        "midpoint_windows": {"WEEK 2": (2, 22), "WEEK 4": (23, 36), "FOLLOW-UP": (37, None)}}


def test_the_records_lie_on_the_study_days_of_the_recipes(studies):
    """By hand, from the windows of the design: the record collected at one visit lies in
    the window of the next; the record in a gap lies before the first protocol window and in
    the first midpoint window; the two records of a visit lie on the days the line names."""
    for kit, (design, _, log, tables) in studies.items():
        mine = _mine(log)
        later = decisions.post_baseline_encounters(design)
        first, second = later[0], later[1]
        other = mine["record_in_other_window_than_collected_visit"]["detail"]
        assert other["day"] == second["plannedDay"] - 1
        assert second["plannedDay"] - second["windowLower"] <= other["day"]
        assert other["day"] > (first["plannedDay"] + second["plannedDay"]) // 2
        gap = mine["record_in_gap_between_protocol_windows"]["detail"]
        assert gap["day"] == first["plannedDay"] - first["windowLower"] - 1 >= 2
        data = present.Data(tables)
        for probe, offsets in (("two_records_equally_far_from_target", (-1, 1)),
                               ("two_records_in_window_later_one_farther", (0, 2))):
            record = mine[probe]
            subject = record["subjects"][0]
            days = sorted(sdtm.study_day(r["VSDTC"], data.dm[subject]["RFSTDTC"])
                          for r in data.vitals(subject, record["detail"]["test"])
                          if r["VISIT"] == first["label"])
            assert days == [first["plannedDay"] + offset for offset in offsets], (kit, probe)


def test_the_probes_separate_their_pairs_in_the_table(catalog, studies):
    """P4 by hand on the table of each kit that plans it: every pair of the gold value and
    another alternative that a probe of this module claims gives two different tables,
    unless no study can show the difference (`_unreachable`). tfl.decimals.rule is not in
    the calculation."""
    checked = 0
    for kit, (design, vector, log, tables) in studies.items():
        if not scopes.included(vector, plant_vitals.FAMILY):
            continue
        view = _view(vector)
        parameters = probes.Parameters.of(design).as_record()
        gold = _table(tables, view)
        assert gold is not None, kit
        entries = {entry for record in _mine(log).values() for entry in record["separates"]}
        for entry_id in sorted(entries & set(BDS)):
            for other in verify.options(catalog.entry(entry_id), design, parameters, view)[1:]:
                if _unreachable(entry_id, {**view, entry_id: other}) and \
                        _unreachable(entry_id, view):
                    continue
                changed = _table(tables, {**view, entry_id: other})
                assert _differ(gold, changed), (kit, entry_id, view[entry_id], other)
                checked += 1
    assert checked >= 50


@pytest.mark.parametrize("entry_id, first, second, removed", [
    ("bds.baseline.rule", "last_before_first_dose", "last_on_or_before_first_dose_date",
     ("day_1_value_after_first_dose_time",)),
    ("bds.window.tiebreak", "closest_then_earlier", "closest_then_later",
     ("two_records_equally_far_from_target",)),
    ("bds.window.tiebreak", "closest_then_earlier", "last_record",
     ("two_records_equally_far_from_target", "two_records_in_window_later_one_farther",
      "unscheduled_record_inside_window")),
    ("bds.unscheduled.use", "compete", "excluded",
     ("only_unscheduled_predose_value", "unscheduled_record_inside_window")),
])
def test_the_calculation_misses_a_pair_whose_probes_are_taken_out(studies, entry_id, first,
                                                                  second, removed):
    """R5 for the calculation by hand: the subjects of the probes of a pair taken out of the
    data, the two alternatives give one table (of the parameter the probes plant on)."""
    _, vector, log, tables = _kit(studies, DEFECTS[0])
    mine = _mine(log)
    view = {**_view(vector), "tfl.vs.scope": {
        **_view(vector)["tfl.vs.scope"], "parameters": [mine[removed[0]]["detail"]["test"]]}}
    one, two = {**view, entry_id: {"rule": first}}, {**view, entry_id: {"rule": second}}
    assert _differ(_table(tables, one), _table(tables, two))
    gone = {subject for probe in removed for subject in mine[probe]["subjects"]}
    kept = {name: [row for row in tables[name] if row["USUBJID"] not in gone]
            for name in ("DM", "VS")}
    assert not _differ(_table(kept, one), _table(kept, two))


def _combinations(catalog, design, view, entry_id):
    """Every view with each other decision of mod-bds-visits at each of its values."""
    parameters = probes.Parameters.of(design).as_record()
    others = [e for e in BDS if e != entry_id]
    choices = [verify.options(catalog.entry(e), design, parameters, view) for e in others]
    for values in itertools.product(*choices):
        yield {**view, **dict(zip(others, values, strict=True))}


# The probes whose subjects alone separate each pair they claim, under every value of the
# other decisions of mod-bds-visits (last_visit_early: only for a number below its visit's).
ALONE = ("day_1_value_after_first_dose_time", "only_unscheduled_predose_value",
         "record_in_other_window_than_collected_visit", "record_in_gap_between_protocol_windows",
         "two_records_equally_far_from_target", "two_records_in_window_later_one_farther",
         "two_time_points_of_one_parameter_in_one_visit", "last_visit_after_treatment_end")


@pytest.mark.parametrize("probe", ALONE)
def test_the_planted_subjects_alone_separate_the_pairs_under_every_other_decision(
        catalog, studies, probe):
    for kit in DEFECTS:
        if kit not in studies:
            continue
        design, vector, log, tables = studies[kit]
        view = _view(vector)
        record = _mine(log)[probe]
        own = _subset(tables, set(record["subjects"]))
        parameters = probes.Parameters.of(design).as_record()
        for entry_id, pairs in record["separates"].items():
            options = verify.options(catalog.entry(entry_id), design, parameters, view)
            claimed = [other for other in options[1:]
                       if {options[0]["rule"], other["rule"]} in map(set, pairs)]
            for seen in _combinations(catalog, design, view, entry_id):
                gold = {**seen, entry_id: options[0]}
                for other in claimed:
                    changed = {**seen, entry_id: other}
                    if _unreachable(entry_id, gold) and _unreachable(entry_id, changed):
                        continue
                    one, two = _table(own, gold), _table(own, changed)
                    assert one != two, (kit, probe, entry_id, other, {
                        e: seen[e]["rule"] for e in BDS if e != entry_id})


def test_a_subject_who_stops_early_has_an_end_of_treatment_record_as_its_line_says(studies):
    for kit, (_, vector, log, tables) in studies.items():
        view = _view(vector)
        record = _mine(log)["last_visit_early"]
        after = {**view, "bds.eot.record": {"rule": "last_analysis_visit",
                                            "after": record["detail"]["after"]}}
        own = _subset(tables, set(record["subjects"]))
        found = _table(own, after)
        shown = [key for key in found if key[2] == decisions.EOT_VISIT
                 and key[1] == record["detail"]["test"]]
        if decisions.EOT_VISIT in view["tfl.vs.scope"]["visits"]:
            assert bool(shown) == record["detail"]["end_of_treatment_record"], kit
        none = _table(own, {**view, "bds.eot.record": {"rule": "none"}})
        assert not [key for key in none if key[2] == decisions.EOT_VISIT]


def test_one_value_has_one_decimal_more_than_its_test(studies):
    """The planted value is the only one of its parameter with more decimals than the test
    is collected with: under relative_to_data its rows have one decimal more than those of
    every other visit, Baseline among them. The part for the demographics table takes
    another test unless that table shows the weight alone (`plant_demog._more_decimals`);
    then its subject's values up to the first dose have the decimals too."""
    for kit, (design, vector, log, tables) in studies.items():
        record = _mine(log)["data_decimals_differ_from_stated"]
        detail = record["detail"]
        part = next(r for r in log if present.part_name(r) ==
                    "data_decimals_differ_from_stated@tfl-demographics")
        if part["detail"]["test"] == detail["test"]:
            assert "HEIGHTBL" not in plant_demog.shown_rows(part["detail"]["decisions"]), kit
        demog = set(part["subjects"]) if part["detail"]["test"] == detail["test"] else set()
        view = _view(vector)
        scope = view["tfl.vs.scope"]
        collected = {t["testCode"]: t["decimals"] for t in designs.vital_signs(design)}
        assert detail["test"] == scope["parameters"][0], kit
        assert detail["decimals"] == collected[detail["test"]] + 1, kit
        more = [(row["USUBJID"], row["VISIT"]) for row in tables["VS"]
                if row["VSTESTCD"] == detail["test"] and row["USUBJID"] not in demog
                and plant_vitals._places(row["VSSTRESC"]) > collected[detail["test"]]]
        assert more == [(record["subjects"][0], detail["visit"])], kit
        rule = view["tfl.decimals.rule"]
        range_decimals = rule["range"] if rule["rule"] == "stated_decimals" else 0
        assert detail["beyond_stated"] == (detail["decimals"] > range_decimals), kit
        assert detail["shown"] == (detail["visit"] in scope["visits"]
                                   and scopes.included(vector, plant_vitals.FAMILY)), kit


# -- planted defects (R5) ---------------------------------------------------------------


def _rows(tables, subject, test=None):
    return [r for r in tables["VS"] if r["USUBJID"] == subject
            and (test is None or r["VSTESTCD"] == test)]


def _on(tables, subject, day):
    start = next(r for r in tables["DM"] if r["USUBJID"] == subject)["RFSTDTC"]
    return (Date.fromisoformat(start) + (day - 1) * DAY).isoformat()


def _undo_day_1(t, r, d):
    subject = r["subjects"][0]
    start = next(row for row in t["DM"] if row["USUBJID"] == subject)["RFXSTDTC"]
    for row in _rows(t, subject):
        if row["VSDTC"][:10] == start[:10]:
            row["VSDTC"] = row["VSDTC"][:10]


def _undo_only_unscheduled(t, r, d):
    subject = next(s for s, own in r["by_subject"].items() if own["role"] == "only_unscheduled")
    for row in _rows(t, subject):
        if row["VISITDY"] is None:
            row["VISITDY"], row["VISIT"] = 1, "BASELINE"


def _undo_other_window(t, r, d):
    subject, detail = r["subjects"][0], r["detail"]
    for row in _rows(t, subject):
        if row["VISIT"] == detail["collected"]:
            row["VSDTC"] = _on(t, subject, row["VISITDY"])


def _undo_gap(t, r, d):
    subject = r["subjects"][0]
    for row in _rows(t, subject):
        if row["VISIT"] == r["detail"]["visit"]:
            row["VSDTC"] = _on(t, subject, row["VISITDY"])


def _undo_equally_far(t, r, d):
    subject, detail = r["subjects"][0], r["detail"]
    for row in _rows(t, subject, detail["test"]):
        if row["VSDTC"] == _on(t, subject, detail["days"][1]):
            row["VSDTC"] = _on(t, subject, detail["days"][1] + 1)


def _undo_later_farther(t, r, d):
    subject, detail = r["subjects"][0], r["detail"]
    for row in _rows(t, subject, detail["test"]):
        if row["VSDTC"] == _on(t, subject, detail["days"][0]):
            row["VSDTC"] = _on(t, subject, detail["days"][0] - 2)


def _undo_time_points(t, r, d):
    first = designs.timepoints(d)[0]
    for row in _rows(t, r["subjects"][0], r["detail"]["test"]):
        row["VSTPTNUM"], row["VSTPT"] = first["number"], first["name"]


def _undo_unscheduled_inside(t, r, d):
    subject, detail = r["subjects"][0], r["detail"]
    for row in _rows(t, subject, detail["test"]):
        if row["VISITDY"] is None:
            row["VSDTC"] = _on(t, subject, detail["days"][0] + 3)


def _undo_after_end(t, r, d):
    subject, test = r["subjects"][0], r["detail"]["test"]
    rows = sorted(_rows(t, subject, test), key=lambda row: row["VSDTC"])
    rows[-1]["VSSTRESN"] = rows[-2]["VSSTRESN"]


def _undo_early(t, r, d):
    subject, test = r["subjects"][0], r["detail"]["test"]
    like = dict(max(_rows(t, subject, test), key=lambda row: row["VSDTC"]))
    last = max(row["SVSTDTC"] for row in t["SV"] if row["USUBJID"] == subject)
    like.update(VSDTC=last, VISIT="FOLLOW-UP", VSSEQ=like["VSSEQ"] + 1000)
    t["VS"].append(like)


def _undo_decimals(t, r, d):
    subject, detail = r["subjects"][0], r["detail"]
    own = detail["decimals"] - 1
    for row in _rows(t, subject, detail["test"]):
        if row["VISIT"] == detail["visit"]:
            text = f"{row['VSSTRESN']:.{own}f}"
            row["VSSTRESN"], row["VSSTRESC"], row["VSORRES"] = float(text), text, text


UNDO = {
    "day_1_value_after_first_dose_time": _undo_day_1,
    "only_unscheduled_predose_value": _undo_only_unscheduled,
    "record_in_other_window_than_collected_visit": _undo_other_window,
    "record_in_gap_between_protocol_windows": _undo_gap,
    "two_records_equally_far_from_target": _undo_equally_far,
    "two_records_in_window_later_one_farther": _undo_later_farther,
    "two_time_points_of_one_parameter_in_one_visit": _undo_time_points,
    "unscheduled_record_inside_window": _undo_unscheduled_inside,
    "last_visit_after_treatment_end": _undo_after_end,
    "last_visit_early": _undo_early,
    "data_decimals_differ_from_stated": _undo_decimals,
}


def test_there_is_a_planted_defect_for_every_probe():
    assert sorted(UNDO) == sorted(PROBES)


@pytest.mark.parametrize("kit", DEFECTS)
@pytest.mark.parametrize("probe", PROBES)
def test_a_probe_that_is_undone_in_the_data_is_missed(catalog, studies, probe, kit):
    design, _, log, tables = _kit(studies, kit)
    record = _mine(log)[probe]
    assert present.find(record, tables, design) == []
    broken, changed = copy.deepcopy(tables), copy.deepcopy(design)
    UNDO[probe](broken, record, changed)
    assert present.find(record, broken, changed), f"the check still finds {probe}"
    _, _, missing = present.coverage(catalog, changed, log, broken, units=UNITS)
    assert any(line.startswith(f"probe {probe}:") for line in missing)


def _baseline_visit_too(t, r, d):
    """The subject of the role other_planned_visit has its value before the first dose at
    the scheduled baseline visit again."""
    subject = next(s for s, own in r["by_subject"].items()
                   if own["role"] == "other_planned_visit")
    for row in _rows(t, subject, r["detail"]["test"]):
        if row["VISIT"] == r["by_subject"][subject]["visit"]:
            row["VISIT"] = r["detail"]["scheduled_baseline_visit"]


def _scheduled_on_treatment(t, r, d):
    """The unscheduled values of the subject of the role unscheduled_on_treatment written at
    the last treatment visit."""
    subject = next(s for s, own in r["by_subject"].items()
                   if own["role"] == "unscheduled_on_treatment")
    last = plant_vitals._last_treatment(d)
    for row in _rows(t, subject, r["detail"]["test"]):
        if row["VISITDY"] is None:
            row["VISIT"], row["VISITNUM"] = last["label"], float(last["visitNumber"])
            row["VISITDY"] = last["plannedDay"]


# The two roles of only_unscheduled_predose_value that UNDO does not break (finding J7 of the
# first review of gen-1b).
ROLES = {"other_planned_visit": _baseline_visit_too,
         "unscheduled_on_treatment": _scheduled_on_treatment}


@pytest.mark.parametrize("role", sorted(ROLES))
def test_each_role_of_the_unscheduled_probe_is_missed_when_undone(studies, role):
    for kit in DEFECTS:
        design, _, log, tables = _kit(studies, kit)
        record = _mine(log)["only_unscheduled_predose_value"]
        broken = copy.deepcopy(tables)
        ROLES[role](broken, record, design)
        subject = next(s for s, own in record["by_subject"].items() if own["role"] == role)
        problems = present.find(record, broken, design)
        assert any(problem.startswith(subject) for problem in problems), (kit, role, problems)


def test_a_value_after_the_end_outside_every_window_is_missed(studies):
    """last_visit_after_treatment_end: the follow-up record moved to a day after every window
    of the follow-up visit is no analysis visit (finding J6 of the first review of gen-1b)."""
    for kit in DEFECTS:
        design, _, log, tables = _kit(studies, kit)
        record = _mine(log)["last_visit_after_treatment_end"]
        subject, detail = record["subjects"][0], record["detail"]
        assert present.find(record, tables, design) == []
        latest = max(high or low for table in plant_vitals.windows(design).values()
                     for low, high in table.values())
        broken = copy.deepcopy(tables)
        for row in _rows(broken, subject, detail["test"]):
            if row["VISIT"] == detail["follow_up"]:
                row["VSDTC"] = _on(broken, subject, latest + 30)
        problems = present.find(record, broken, design)
        assert any("outside the window" in problem for problem in problems), (kit, problems)


def test_a_line_without_subjects_is_missed(studies):
    design, _, log, tables = _kit(studies, DEFECTS[0])
    for record in _mine(log).values():
        assert present.find({**record, "subjects": []}, tables, design) == \
            ["the log names no subject"]
