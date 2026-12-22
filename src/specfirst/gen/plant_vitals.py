"""The probes of the vital signs table by visit (tfl-vitals-by-visit) and the module
mod-bds-visits: recipes and the checks that find them again.

A study of the scope m1 (docs/decisions/ADR-048.md, decision 4) carries the
probes of every family of M1. A recipe takes a `probes.Planter` and returns
a `probes.Planted` (or None); a check takes a line of probes.jsonl, the
datasets of the study (`present.Data`) and the design, and says why the
probe is not there. `probes.all_recipes` and `present.finders` merge
these with those of the slice.

The table shows, per treatment column, parameter and analysis visit (the
lists of tfl.vs.scope), the analysis records of ADVS (ANL01FL = Y) of its
analysis set: n, mean (SD), median, minimum and maximum of the value and of
the change from baseline. Baseline is the analysis visit "Baseline", not the
planned visit BASELINE of day 1.

Every recipe adds subjects who complete the study without adverse events
(`probes.Planter.fresh`) in an arm other than that of the count probes, and
changes only their visits, exposure records and vital signs. Each such
subject stays in every analysis set a table may be on: dosed, randomized,
at every planned visit, with a value of every test before and after the
first dose. A recipe plants on systolic blood pressure, which every list of
parameters holds (`_parameter`), and at visits every list of visits holds:
Baseline, the first visit after day 1 and the last treatment visit. When
the table cannot show what a recipe plants (the study does not plan it, or
its lists leave the parameter or the visit out), the recipe plants it all
the same and says so in the detail of its line ("shown", "not_shown").

How a probe makes two alternatives give different cells: mostly a planted
subject is in a cell under one and not under the other, so that n differs.
Where both give the subject a value in the cell, the two values lie
`_delta` apart: the mean of the column then moves by at least 0.2, twice
the largest unit in which a mean is shown (one decimal, tfl.decimals.rule),
whatever the rounding. Of two planted records that the rules of
bds.window.tiebreak, bds.unscheduled.use or bds.eot.record choose between,
the one dated later has the higher value, so that the planted values do not
cancel one another between the same two alternatives. (Where the base
process gives two alternatives different values as well, as it does for the
end-of-treatment record of a subject who completes the study, those differ
at random besides.)
"""

from __future__ import annotations

import copy
import dataclasses
import itertools
import math
from collections import Counter
from collections.abc import Callable
from fractions import Fraction

from specfirst.compile.template import midpoint_windows
from specfirst.gen import decisions, present, probes, reference, reference_vitals, sdtm, subjects
from specfirst.gen import design as designs
from specfirst.gen import reference_demog as demog
from specfirst.gen.subjects import DAY, Date, Dose, Subject, Visit, Vital

FAMILY = "tfl-vitals-by-visit"
# Subjects that later recipes may add to a treatment column: the probe of the display
# threshold pads the column of the highest dose to a size at which a count lies at the
# threshold (specfirst.gen.plant_socpt). The bound of a column's size in `_delta` adds them.
MARGIN = 40
# How much lower the second time point of a test (standing, after lying) is than the first,
# in units of its last decimal. Per recommendation, pending SME review: a small drop of
# systolic pressure on standing, well inside what a healthy subject shows.
STANDING_DROP = 6
# The last decimal of the value of data_decimals_differ_from_stated, which has one decimal
# more than its test: not zero, so that the value is written with all of them.
LAST_DECIMAL = 3
# The tests the demographics table reads (its baseline weight, height and body mass index):
# the part of statistic_at_rounding_half leaves their values alone.
DEMOGRAPHIC_TESTS = ("WEIGHT", "HEIGHT", "BMI")
# How far that part moves one value, in units of its test.
VALUE_STEP = 3
_OTHER_ROUNDING = {"half_even": "half_away_from_zero", "half_away_from_zero": "half_even"}


# -- what the table shows --------------------------------------------------------------


def _view(p: probes.Planter) -> dict[str, dict]:
    return p.view(FAMILY)


def _version(p: probes.Planter) -> int:
    """The version of the catalog the study is planted for: the reference reads by it."""
    return probes.catalog_number(p.ctx.design)


def _scope(p: probes.Planter) -> tuple[list[str], list[str]]:
    """The parameters and the analysis visits the table shows (tfl.vs.scope); without a
    stated scope, every test measured at more than one visit and every analysis visit."""
    design = p.ctx.design
    scope = _view(p).get("tfl.vs.scope") or {}
    later = [e["label"] for e in decisions.post_baseline_encounters(design)]
    parameters = list(scope.get("parameters") or decisions.repeated_tests(design))
    visits = list(scope.get("visits")
                  or [decisions.BASELINE_VISIT, *later, decisions.EOT_VISIT])
    return parameters, visits


def _shown(p: probes.Planter, test: str, *visits: str) -> dict:
    """Whether the table shows a parameter at analysis visits, and why not when it does
    not: the detail of a line of probes.jsonl."""
    parameters, listed = _scope(p)
    if not p.included(FAMILY):
        return {"shown": False, "not_shown": "the study does not plan the table"}
    if test not in parameters:
        return {"shown": False, "not_shown": f"the table does not show {test}"}
    missing = [visit for visit in visits if visit not in listed]
    if missing:
        return {"shown": False, "not_shown": f"the table does not show the visit {missing[0]}"}
    return {"shown": True}


def _parameter(p: probes.Planter) -> str:
    """The parameter the recipes plant on: systolic blood pressure, collected in whole units
    and on every list of parameters a study may state (decisions, tfl.vs.scope); else the
    first parameter of whole units the table shows."""
    parameters, _ = _scope(p)
    whole = [t["testCode"] for t in designs.vital_signs(p.ctx.design)
             if t["decimals"] == 0 and t["testCode"] in parameters]
    return "SYSBP" if "SYSBP" in parameters or not whole else whole[0]


def _delta(p: probes.Planter, subject: Subject) -> int:
    """How far apart two planted values of a parameter of whole units lie: a fifth of a bound
    of the size of the subject's treatment column, so that the mean of the column moves by
    at least 0.2 when one value takes the place of the other."""
    arm = subject.actual_arm
    size = sum(1 for other in p.people if arm in (other.planned_arm, other.actual_arm))
    return math.ceil((size + MARGIN) / 5)


# -- visits and records of a subject ----------------------------------------------------


def _day_1(design: dict) -> dict:
    return next(e for e in designs.encounters(design) if e["plannedDay"] == 1)


def _later(design: dict) -> list[dict]:
    return decisions.post_baseline_encounters(design)


def _last_treatment(design: dict) -> dict:
    return [e for e in _later(design) if e["epochId"] == "TREATMENT"][-1]


def _follow_up(design: dict) -> dict:
    return next(e for e in designs.encounters(design) if e["epochId"] == "FOLLOW-UP")


def _on_day(subject: Subject, day: int) -> Date:
    """The date of a study day (from 1, the day of the first dose)."""
    return subject.first_dose + (day - 1) * DAY


def _visit(subject: Subject, label: str) -> Visit:
    return next(v for v in subject.visits if v.name == label and v.planned_day is not None)


def _record(subject: Subject, test: str, visit: Visit) -> Vital:
    return next(v for v in subject.vitals if v.code == test and v.visit_number == visit.number)


def _without(subject: Subject, dropped: list[Vital]) -> None:
    gone = {id(vital) for vital in dropped}
    subject.vitals = [vital for vital in subject.vitals if id(vital) not in gone]


def _copy(record: Vital, visit: Visit, value: float, date: Date | None = None) -> Vital:
    """A record like another one, of a visit, with a value; untimed."""
    return dataclasses.replace(record, value=value, date=date or visit.date, time=None,
                               visit_number=visit.number, visit_name=visit.name,
                               planned_day=visit.planned_day)


def _unscheduled(subject: Subject, date: Date) -> Visit:
    """An unscheduled visit on a date, numbered after the last planned visit on or before it
    (VISITNUM 2.1 after visit 2) and named so (VISIT "UNSCHEDULED 2.1")."""
    before = max((v for v in subject.visits if v.planned_day is not None and v.date <= date),
                 key=lambda v: (v.date, v.number))
    taken = {v.number for v in subject.visits}
    number = round(before.number + 0.1, 1)
    while number in taken:
        number = round(number + 0.1, 1)
    visit = Visit(number=number, name=f"UNSCHEDULED {number:.1f}", planned_day=None, date=date)
    subject.visits.append(visit)
    return visit


def _recut(p: probes.Planter, subject: Subject) -> None:
    """The exposure records of a subject who completes the study, cut again as the base
    process cuts them (specfirst.gen.subjects): one record per interval between two
    attended treatment visits, up to the last dose; the first keeps its collected time."""
    treatment = {e["name"] for e in designs.encounters(p.ctx.design)
                 if e["epochId"] == "TREATMENT"}
    first = min(subject.doses, key=lambda d: d.start)
    starts = sorted(v.date for v in subject.visits if v.planned_day is not None
                    and v.encounter in treatment and v.date <= subject.last_dose)
    subject.doses = [
        Dose(treatment=first.treatment, dose=first.dose, start=start,
             end=starts[n + 1] - DAY if n + 1 < len(starts) else subject.last_dose,
             start_time=first.start_time if n == 0 else None)
        for n, start in enumerate(starts)]


def _move(p: probes.Planter, subject: Subject, label: str, day: int, *,
          ends: bool = True) -> Visit:
    """Move a planned visit and its records to a study day, and cut the exposure records
    again. The follow-up visit moves the end of the study with it (`probes.delay_end`).
    When the last treatment visit moves and `ends`, the last dose stays on the day before
    it, as in the base process."""
    visit = _visit(subject, label)
    date, old = _on_day(subject, day), visit.date
    if old == subject.end_of_study:
        probes.delay_end(subject, date)
        return visit
    for vital in subject.vitals:
        if vital.visit_number == visit.number and vital.date == old:
            vital.date = date
    visit.date = date
    if ends and visit.encounter == _last_treatment(p.ctx.design)["name"]:
        subject.last_dose = date - DAY
    _recut(p, subject)
    return visit


# -- recipes ----------------------------------------------------------------------------


def _day_1_after_dose(p: probes.Planter) -> probes.Planted:
    """day_1_value_after_first_dose_time: the records of the day-1 visit timed an hour after
    the timed first dose, the value of the parameter on that day `_delta` above its value
    at screening.

    Under last_on_or_before_first_dose_date the day-1 value is baseline. Under
    last_before_first_dose the screening value is, and the day-1 record is post-baseline
    in no analysis visit the table shows (nominal: the visit BASELINE; windows: study day
    1 lies in no window). The Baseline cell and every change cell of the column move by
    delta / n. No other subject has a record timed on the day of its first dose, so
    nothing else differs between the two rules."""
    probe = "day_1_value_after_first_dose_time"
    design = p.ctx.design
    test = _parameter(p)
    subject = p.fresh(probe)
    delta = _delta(p, subject)
    hour, minute = (int(part) for part in subject.first_dose_time.split(":"))
    time = f"{hour + 1:02d}:{minute:02d}"
    day_1 = _visit(subject, _day_1(design)["label"])
    for vital in subject.vitals:
        if vital.visit_number == day_1.number:
            vital.time = time
    screening = _record(subject, test, _visit(subject, designs.encounters(design)[0]["label"]))
    _record(subject, test, day_1).value = screening.value + delta
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "delta": delta, "time": time,
        **_shown(p, test, decisions.BASELINE_VISIT)})


def _only_unscheduled(p: probes.Planter) -> probes.Planted:
    """only_unscheduled_predose_value: three subjects of one arm.

    The first has the parameter before the first dose only at an unscheduled visit the
    day before it: under compete and a rule by date its value is baseline; under excluded
    or the rule of a scheduled visit there is none (n of Baseline and of every change).
    The second has it before the first dose only at the planned visit that is not the
    scheduled baseline visit in play (the kit's, else the first a study may state): every
    rule by date gives a baseline, the scheduled visit none. The third has its value of the
    last treatment visit at an unscheduled visit on that visit's target day, the last day
    of dosing, `_delta` above its previous value (and its value at follow-up `_delta`
    above that): under windows the record is the only one in the window of that visit
    under compete and not counted under excluded (n); under nominal visits it is the
    last value on treatment under compete and not under excluded (the cell End of
    Treatment of last_on_treatment_value). Nothing else differs between compete and
    excluded under the rule of a scheduled baseline visit, nominal visits and another
    end-of-treatment record: no study separates the two there."""
    probe = "only_unscheduled_predose_value"
    design = p.ctx.design
    test = _parameter(p)
    rule = _view(p).get("bds.baseline.rule") or {}
    in_play = rule["visit"] if rule.get("rule") == "scheduled_baseline_visit" else \
        decisions.slot_values("bds.baseline.rule", "scheduled_baseline_visit", design,
                              p.parameters.as_record())["visit"][0]
    arm = p.arm(probe)
    one, two, three = (p.fresh(probe, number, arm=arm) for number in (1, 2, 3))
    delta = _delta(p, three)

    before = sorted((v for v in one.vitals if v.code == test and v.date <= one.first_dose),
                    key=lambda v: v.date)
    _without(one, before)
    first = _unscheduled(one, one.first_dose - DAY)
    one.vitals.append(_copy(before[-1], first, before[-1].value))

    kept = next(e["label"] for e in designs.encounters(design)
                if e["plannedDay"] <= 1 and e["label"] != in_play)
    _without(two, [_record(two, test, _visit(two, in_play))])

    last = _last_treatment(design)
    target = _on_day(three, last["plannedDay"])
    if _visit(three, last["label"]).date <= target:
        _move(p, three, last["label"], last["plannedDay"] + 1)
    replaced = _record(three, test, _visit(three, last["label"]))
    previous = max((v for v in three.vitals if v.code == test and v.date < target),
                   key=lambda v: (v.date, v.time or ""))
    _without(three, [replaced])
    on_treatment = _unscheduled(three, target)
    added = _copy(replaced, on_treatment, previous.value + delta)
    three.vitals.append(added)
    _record(three, test, _visit(three, _follow_up(design)["label"])).value = added.value + delta
    return probes.Planted(
        probe, "planted", [one.key, two.key, three.key],
        {"test": test, "scheduled_baseline_visit": in_play, "delta": delta,
         **_shown(p, test, decisions.BASELINE_VISIT, last["label"])},
        {one.key: {"role": "only_unscheduled", "visit": first.name},
         two.key: {"role": "other_planned_visit", "visit": kept},
         three.key: {"role": "unscheduled_on_treatment", "visit": on_treatment.name,
                     "instead_of": last["label"]}})


def _other_window(p: probes.Planter) -> probes.Planted:
    """record_in_other_window_than_collected_visit: the first visit after day 1 collected on
    the day before the target day of the next visit, which is collected on its target day.

    Under nominal visits the records are those of the first visit; under protocol or
    midpoint windows they lie in the window of the next one, whose own records are closer
    to its target and later, so that every tiebreak keeps those: the first visit loses the
    subject (n of every parameter). When the next visit is the follow-up visit, the end
    of the study moves with it, and the treatment visit keeps its last dose."""
    probe = "record_in_other_window_than_collected_visit"
    design = p.ctx.design
    test = _parameter(p)
    collected, holding = _later(design)[:2]
    subject = p.fresh(probe)
    _move(p, subject, holding["label"], holding["plannedDay"])
    _move(p, subject, collected["label"], holding["plannedDay"] - 1, ends=False)
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "collected": collected["label"], "window": holding["label"],
        "day": holding["plannedDay"] - 1, **_shown(p, test, collected["label"])})


def _in_gap(p: probes.Planter) -> probes.Planted:
    """record_in_gap_between_protocol_windows: the first visit after day 1 collected on the
    day before its protocol window opens. Under protocol windows the records are in no
    analysis visit; under midpoint windows (the first opens on day 2) and nominal visits
    they are those of that visit (n of every parameter)."""
    probe = "record_in_gap_between_protocol_windows"
    design = p.ctx.design
    test = _parameter(p)
    first = _later(design)[0]
    day = first["plannedDay"] - first["windowLower"] - 1
    subject = p.fresh(probe)
    _move(p, subject, first["label"], day)
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "visit": first["label"], "day": day, **_shown(p, test, first["label"])})


def _two_records(p: probes.Planter, probe: str, days: tuple[int, int]) -> probes.Planted:
    """The first visit after day 1 collected on a study day relative to its target day, and
    the parameter measured again at it on a later day, `_delta` higher."""
    design = p.ctx.design
    test = _parameter(p)
    first = _later(design)[0]
    target = first["plannedDay"]
    subject = p.fresh(probe)
    visit = _move(p, subject, first["label"], target + days[0])
    record = _record(subject, test, visit)
    delta = _delta(p, subject)
    second = _copy(record, visit, record.value + delta, _on_day(subject, target + days[1]))
    subject.vitals.append(second)
    visit.end = second.date
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "visit": first["label"], "days": [target + day for day in days],
        "delta": delta, **_shown(p, test, first["label"])})


def _equally_far(p: probes.Planter) -> probes.Planted:
    """two_records_equally_far_from_target: two records of the first visit after day 1, a
    day before and a day after its target day, in its window under every window table.
    closest_then_earlier keeps the first, closest_then_later the second (the mean)."""
    return _two_records(p, "two_records_equally_far_from_target", (-1, 1))


def _later_farther(p: probes.Planter) -> probes.Planted:
    """two_records_in_window_later_one_farther: two records of the first visit after day 1,
    on its target day and two days later, in its window under every window table (the
    windows of a PG-FIX design are at least two days wide on each side). A rule of the
    closest record keeps the first, last_record the second (the mean)."""
    return _two_records(p, "two_records_in_window_later_one_farther", (0, 2))


def _two_time_points(p: probes.Planter) -> probes.Planted:
    """two_time_points_of_one_parameter_in_one_visit, for the kit's bds.timepoint.handling.

    per_timepoint: a test of the time points measured at the second one as well, at the
    day-1 visit and at the first visit after it, `STANDING_DROP` lower. one_per_visit
    refuses the data (one-time-point-per-parameter-and-visit), which separates it.
    one_per_visit: the test measured at the first time point at day 1 and only at the
    second at the first visit after it. Under one_per_visit that value has a change from
    baseline; under per_timepoint its time point has no baseline (n of the change)."""
    probe = "two_time_points_of_one_parameter_in_one_visit"
    design = p.ctx.design
    parameters, _ = _scope(p)
    tests = designs.timepoint_tests(design)
    points = designs.timepoints(design)
    if len(points) < 2 or not tests:
        raise RuntimeError(f"probe {probe}: the design has fewer than two time points")
    test = next((code for code in ("SYSBP", *tests) if code in tests and code in parameters),
                tests[0])
    decimals = next(t["decimals"] for t in designs.vital_signs(design) if t["testCode"] == test)
    variant = (_view(p).get("bds.timepoint.handling") or {}).get("rule", "one_per_visit")
    subject = p.fresh(probe)
    day_1 = _visit(subject, _day_1(design)["label"])
    post = _visit(subject, _later(design)[0]["label"])
    second = points[1]
    if variant == "per_timepoint":
        for visit in (day_1, post):
            record = _record(subject, test, visit)
            subject.vitals.append(dataclasses.replace(
                record, timepoint=second["number"], position=second["position"],
                value=round(record.value - STANDING_DROP * 10.0 ** -decimals, decimals)))
    else:
        record = _record(subject, test, post)
        record.timepoint, record.position = second["number"], second["position"]
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "variant": variant, "baseline_visit": day_1.name, "visit": post.name,
        "points": [points[0]["number"], second["number"]],
        **_shown(p, test, decisions.BASELINE_VISIT, post.name)})


def _unscheduled_inside(p: probes.Planter) -> probes.Planted:
    """unscheduled_record_inside_window: the first visit after day 1 collected two days after
    its target day, and an unscheduled visit on the target day with the parameter only,
    `_delta` lower (the record dated later is the higher one). Under compete a rule of the
    closest record keeps the unscheduled value, last_record the scheduled one."""
    probe = "unscheduled_record_inside_window"
    design = p.ctx.design
    test = _parameter(p)
    first = _later(design)[0]
    target = first["plannedDay"]
    subject = p.fresh(probe)
    visit = _move(p, subject, first["label"], target + 2)
    record = _record(subject, test, visit)
    delta = _delta(p, subject)
    unscheduled = _unscheduled(subject, _on_day(subject, target))
    subject.vitals.append(_copy(record, unscheduled, record.value - delta))
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "visit": first["label"], "unscheduled": unscheduled.name,
        "days": [target, target + 2], "delta": delta, **_shown(p, test, first["label"])})


def _after_treatment_end(p: probes.Planter) -> probes.Planted:
    """last_visit_after_treatment_end: a subject dosed up to the day of its last treatment
    visit, so that this visit's record is the last on treatment, and its follow-up visit on
    its target day (in its window under every window table), with the parameter `_delta`
    higher than at the last treatment visit. last_on_treatment_value takes the value of
    the last treatment visit, last_analysis_visit that of the follow-up visit (the cell End
    of Treatment)."""
    probe = "last_visit_after_treatment_end"
    design = p.ctx.design
    test = _parameter(p)
    last, follow = _last_treatment(design), _follow_up(design)
    subject = p.fresh(probe)
    visit = _visit(subject, last["label"])
    subject.last_dose = visit.date
    _recut(p, subject)
    probes.delay_end(subject, _on_day(subject, follow["plannedDay"]))
    delta = _delta(p, subject)
    value = _record(subject, test, visit).value + delta
    _record(subject, test, _visit(subject, follow["label"])).value = value
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "on_treatment": last["label"], "follow_up": follow["label"],
        "delta": delta, **_shown(p, test, decisions.EOT_VISIT)})


def _early(p: probes.Planter) -> probes.Planted:
    """last_visit_early: the parameter's records after day 1 stop at the second visit after
    day 1 (the first, when only one comes before the last); the subject attends the later
    visits. With a number of bds.eot.record/last_analysis_visit below that visit's number
    (target day under windows) the subject has an end-of-treatment record, with one at or
    above it none; under none nobody has one (the cell End of Treatment)."""
    probe = "last_visit_early"
    design = p.ctx.design
    test = _parameter(p)
    view = _view(p)
    later = _later(design)
    early = later[1] if len(later) > 2 else later[0]
    eot = view.get("bds.eot.record") or {}
    after = eot["after"] if eot.get("rule") == "last_analysis_visit" else \
        decisions.slot_values("bds.eot.record", "last_analysis_visit", design,
                              p.parameters.as_record())["after"][0]
    nominal = (view.get("bds.window.table") or {}).get("rule", "nominal_visit") == \
        "nominal_visit"
    number = early["visitNumber"] if nominal else early["plannedDay"]
    subject = p.fresh(probe)
    stop = _visit(subject, early["label"]).date
    _without(subject, [v for v in subject.vitals if v.code == test and v.date > stop])
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "visit": early["label"], "visit_number": int(early["visitNumber"]),
        "target_day": early["plannedDay"], "after": after,
        "end_of_treatment_record": number > after, **_shown(p, test, decisions.EOT_VISIT)})


def _more_decimals(p: probes.Planter) -> probes.Planted:
    """data_decimals_differ_from_stated: a value of the first parameter the table shows,
    collected with one decimal more than its test is (`Vital.decimals`), its last decimal
    not zero, at the first visit after day 1 that the table shows.

    tfl.decimals.rule relative_to_data takes the decimals of the data per row ("the values
    summarized in the row"): the rows of that visit then have one decimal more than those
    of every other visit of the parameter (Baseline among them), whose data have the
    test's decimals. stated_decimals gives every row the same decimals, whatever it states
    (the kit's, else the first values a study may state: mean 1, sd 2, median 1, range
    0), so it differs from relative_to_data at the planted visit or at Baseline. Per
    recommendation, pending SME review: a value collected with one decimal more than the
    protocol asks (another device at one visit) is plausible data, and the table shows
    it as it is. "beyond_stated": the value has more decimals than the stated minimum and
    maximum show."""
    probe = "data_decimals_differ_from_stated"
    design = p.ctx.design
    parameters, visits = _scope(p)
    collected = {t["testCode"]: t["decimals"] for t in designs.vital_signs(design)}
    test = next((code for code in parameters if code in collected), _parameter(p))
    later = _later(design)
    first = next((e for e in later if e["label"] in visits), later[0])
    decimals = collected[test] + 1
    rule = _view(p).get("tfl.decimals.rule") or {}
    stated = {name: rule[name] for name in decisions.STATED_DECIMALS} \
        if rule.get("rule") == "stated_decimals" else \
        {name: options[0] for name, options in decisions.STATED_DECIMALS.items()}
    subject = p.fresh(probe)
    record = _record(subject, test, _visit(subject, first["label"]))
    record.value = round(round(record.value, collected[test])
                         + LAST_DECIMAL * 10.0 ** -decimals, decimals)
    record.decimals = decimals
    return probes.Planted(probe, "planted", [subject.key], {
        "test": test, "visit": first["label"], "decimals": decimals, "stated": stated,
        "beyond_stated": decimals > stated["range"], **_shown(p, test, first["label"])})


# -- the parts of three probes of the slice (the amendment of gen-2c) -------------------
#
# The third writing of the m1 kits of gen-2c left three decisions of mod-treatment and
# mod-disposition unseparated in this table: the origin of the study day, the source of
# the treatment end date and the end-of-study record. A key "<probe>@tfl-vitals-by-visit"
# of RECIPES plants the part of the slice's probe of each for this table, where the
# conditions of reaches.REACHES_M1 say the table can show a difference.

# How many days before the first dose the part of reference_start_before_first_dose puts
# DM.RFSTDTC (the slice's recipe draws one to three).
ORIGIN_DAYS = 2
# How many days the exposure record of dose zero of the part of no_exposure_end_date lasts.
ZERO_DOSE_DAYS = 3


def _reads(p: probes.Planter, entry_id: str) -> bool:
    """Whether the study plans the table and, by the condition of reaches.REACHES_M1 under
    the kit's view, the table can show a difference between the alternatives of a decision."""
    from specfirst.gen import reaches

    return p.included(FAMILY) and reaches.claimed(FAMILY, entry_id, _view(p),
                                                  p.parameters.as_record(),
                                                  probes.catalog_number(p.ctx.design))


def _rule(view: dict[str, dict], entry_id: str, default: str) -> str:
    return (view.get(entry_id) or {}).get("rule", default)


def _origin_visit(p: probes.Planter, table: str, tiebreak: str) -> dict:
    """The visit the part of reference_start_before_first_dose plants at: the first
    treatment visit after day 1 that the table shows; under last_record one whose window
    has a last day."""
    design = p.ctx.design
    _, shown = _scope(p)
    for encounter in _later(design):
        if encounter["epochId"] != "TREATMENT" or encounter["label"] not in shown:
            continue
        if tiebreak == "last_record" and windows(design)[table][encounter["label"]][1] is None:
            continue
        return encounter
    raise RuntimeError("probe reference_start_before_first_dose: the table shows no "
                       "treatment visit after day 1 to plant at")


def _origin(p: probes.Planter) -> probes.Planted | None:
    """The part of reference_start_before_first_dose for this table: a subject whose
    DM.RFSTDTC (and randomization) lies ORIGIN_DAYS days before its first dose, with two
    records of the parameter at one treatment visit after day 1 that the table shows, the
    later `_delta` higher. Under dm_rfstdtc every study day (ADY) is ORIGIN_DAYS higher
    than under treatment_start.

    Under a rule of the closest record the records lie ORIGIN_DAYS days before the target
    day and a day after it: by the first dose the second is closer, by DM.RFSTDTC the first
    (on the target day). Under last_record (with windows: the table reads the study day
    only through them) they lie on the target day and on the last day of the visit's
    window: by the first dose the window holds both and keeps the later, by DM.RFSTDTC the
    later lies past the window and the first is kept. Either way the cell of that visit
    takes one value or the other. Planted where the table can show the difference
    (reaches.REACHES_M1), else not at all. The subject has no adverse event, so no other
    table numbers a day of it."""
    probe = "reference_start_before_first_dose"
    if not _reads(p, "date.studyday.origin"):
        return None
    design = p.ctx.design
    view = _view(p)
    table = _rule(view, "bds.window.table", "nominal_visit")
    tiebreak = _rule(view, "bds.window.tiebreak", "closest_then_earlier")
    test = _parameter(p)
    encounter = _origin_visit(p, table, tiebreak)
    target = encounter["plannedDay"]
    if tiebreak == "last_record":
        days = (0, windows(design)[table][encounter["label"]][1] - target)
    else:
        days = (-ORIGIN_DAYS, 1)
        if table != "nominal_visit":
            low, high = windows(design)[table][encounter["label"]]
            if target - ORIGIN_DAYS < low or (high is not None and target + 1 > high):
                raise RuntimeError(f"probe {probe}: the window of {encounter['label']} is "
                                   "too narrow for the part of the table")
    subject = p.fresh(f"{probe}-vitals")
    subject.reference_start = subject.first_dose - ORIGIN_DAYS * DAY
    subject.randomized_on = subject.reference_start
    for item in subject.dispositions:
        if item.decod == "RANDOMIZED":
            item.date = subject.reference_start
    visit = _move(p, subject, encounter["label"], target + days[0])
    record = _record(subject, test, visit)
    delta = _delta(p, subject)
    second = _copy(record, visit, record.value + delta, _on_day(subject, target + days[1]))
    subject.vitals.append(second)
    visit.end = second.date
    return probes.Planted(probe, "planted", [subject.key], {
        "family": FAMILY, "test": test, "visit": encounter["label"],
        "days_before": ORIGIN_DAYS, "days": [target + day for day in days],
        "window_table": table, "tiebreak": tiebreak, "delta": delta,
        **_shown(p, test, encounter["label"])})


def _previous_visit(design: dict, label: str) -> dict:
    """The planned visit before a visit after day 1 (day 1 itself, the first time)."""
    encounters = designs.encounters(design)
    day = next(e["plannedDay"] for e in encounters if e["label"] == label)
    return max((e for e in encounters if 1 <= e["plannedDay"] < day),
               key=lambda e: e["plannedDay"])


def _step_up(subject: Subject, test: str, labels: tuple[str, ...], steps: tuple[int, ...]
             ) -> None:
    """Each visit's value of a test `steps` above that of the visit before it in `labels`."""
    for (before, after), step in zip(itertools.pairwise(labels), steps, strict=True):
        _record(subject, test, _visit(subject, after)).value = \
            _record(subject, test, _visit(subject, before)).value + step


def _without_exposure_end(subject: Subject) -> None:
    """No exposure record of the subject has an end date, and DM.RFXENDTC is empty (as in
    the slice's recipe of no_exposure_end_date)."""
    for dose in subject.doses:
        dose.end = None
    subject.last_dose = None


def _disposition_events(subject: Subject, *events: tuple[str, Date, str]) -> None:
    """The disposition events of a subject: (DSDECOD, date, DSSCAT) each."""
    subject.dispositions = [d for d in subject.dispositions if d.category != "DISPOSITION EVENT"]
    subject.dispositions += [subjects.Disposition("DISPOSITION EVENT", decod, date, subcategory)
                             for decod, date, subcategory in events]


def _treatment_end(p: probes.Planter) -> probes.Planted | None:
    """The part of no_exposure_end_date for this table, where the table reads the treatment
    end date (the last value on treatment, End of Treatment shown): two subjects of the
    parameter, its value at the last treatment visit above that of the visit before it,
    and at the follow-up visit above that again; the cell End of Treatment takes the last
    value on or before the end date (every value when it has none).

    The first has no exposure end date at all and one disposition event of the kind the
    kit's end-of-study record takes, on the date of its last treatment visit (with a study
    record at the end of the study as well when that record is the treatment record):
    last_ex_end_date and last_ex_record_end give it no end date (the follow-up value),
    last_ex_start_date the start of its last exposure record (the value of the visit
    before), ds_date_when_ex_missing and last_ex_record_end_else_disposition the date of
    the disposition event (the value of the last treatment visit). The second, of an
    active arm, has after its last dose an exposure record of dose zero, not placebo,
    from its last treatment visit for ZERO_DOSE_DAYS days: last_ex_end_date,
    last_ex_start_date and ds_date_when_ex_missing end it on the day before that visit
    (the value of the visit before), last_ex_record_end and
    last_ex_record_end_else_disposition (the last record by sequence) at the end of the
    record of dose zero (the value of the last treatment visit). So every two sources
    give one of them different values; its steps are twice the first's, so that the two
    do not cancel in one column (last_ex_end_date against
    last_ex_record_end_else_disposition moves them in opposite directions).

    Per recommendation, pending SME review: a subject still in the study after its
    treatment-level disposition event (as in the slice's recipe), and, where the kit's
    end-of-study record is the study participation record, a study-level disposition
    event on the date of the last treatment visit followed by the follow-up visit (the
    slice's recipe has an adverse event reported after the end of the study)."""
    probe = "no_exposure_end_date"
    if not _reads(p, "trt.end.source"):
        return None
    design = p.ctx.design
    test = _parameter(p)
    last, follow = _last_treatment(design), _follow_up(design)
    before = _previous_visit(design, last["label"])
    names = design["collection"]["disposition"]["subcategories"]
    record = _view(p).get("disp.status.record") or {}
    by = record.get("subcategory") \
        if record.get("rule") == "disposition_event_by_subcategory" else None
    active = [arm for arm in p.active if arm in p.others] or p.active
    second_arm = p.rng.child(probe, "vitals", "arm").choice(active)
    others = [arm for arm in p.others if arm != second_arm] or p.others
    first_arm = p.rng.child(probe, "vitals", "other").choice(others)
    one = p.fresh(f"{probe}-vitals", 1, arm=first_arm)
    two = p.fresh(f"{probe}-vitals", 2, arm=second_arm)
    delta = max(_delta(p, one), _delta(p, two))
    labels = (before["label"], last["label"], follow["label"])

    on_last = _visit(one, last["label"]).date
    _without_exposure_end(one)
    if by == names["study"]:
        events = [("COMPLETED", on_last, names["study"])]
    elif by == names["treatment"]:
        events = [("COMPLETED", on_last, names["treatment"]),
                  ("COMPLETED", one.end_of_study, names["study"])]
    else:
        events = [("COMPLETED", on_last, names["treatment"])]
    _disposition_events(one, *events)
    _step_up(one, test, labels, (delta, delta))

    on_last = _visit(two, last["label"]).date
    zero_end = on_last + (ZERO_DOSE_DAYS - 1) * DAY
    if zero_end >= two.end_of_study:
        raise RuntimeError(f"probe {probe}: the follow-up visit comes too soon after the "
                           "last treatment visit for the part of the table")
    final = max(two.doses, key=lambda d: d.start)
    two.doses.append(Dose(treatment=final.treatment, dose=0.0, start=on_last, end=zero_end))
    two.doses.sort(key=lambda d: d.start)
    _step_up(two, test, labels[:2], (2 * delta,))
    return probes.Planted(probe, "planted", [one.key, two.key], {
        "family": FAMILY, "test": test, "visits": list(labels), "delta": delta,
        "end_of_study_record": record, **_shown(p, test, decisions.EOT_VISIT)},
        {one.key: {"role": "without_end",
                   "disposition_events": [subcategory for _, _, subcategory in events]},
         two.key: {"role": "zero_dose_after_last_dose", "zero_dose_days": ZERO_DOSE_DAYS}})


def _end_of_study(p: probes.Planter) -> probes.Planted | None:
    """The part of two_disposition_events for this table, where the table reads the
    end-of-study record (the treatment end of a subject without an exposure end date,
    ds_date_when_ex_missing; the last value on treatment, End of Treatment shown): two
    subjects without an exposure end date, the value of the parameter at the follow-up
    visit `_delta` above that of the last treatment visit; the treatment end date is the
    date of the end-of-study record.

    The first has a treatment-level disposition event on the date of its last treatment
    visit and a study-level one at the end of the study (the follow-up visit): the last
    disposition event and the study record end its treatment at the follow-up visit, the
    treatment record at the last treatment visit. The second has the treatment-level
    event only and is still in the study: the last disposition event and the treatment
    record end its treatment at the last treatment visit, the study record not at all
    (every value). So every two values of the decision give one of them different values
    in the cell End of Treatment, in the same direction where both differ. Per
    recommendation, pending SME review: a subject still in the study after its
    treatment-level disposition event (as in the slice's recipe of no_exposure_end_date)."""
    probe = "two_disposition_events"
    if not _reads(p, "disp.status.record"):
        return None
    design = p.ctx.design
    test = _parameter(p)
    last, follow = _last_treatment(design), _follow_up(design)
    names = design["collection"]["disposition"]["subcategories"]
    one = p.fresh(f"{probe}-vitals", 1)
    two = p.fresh(f"{probe}-vitals", 2)
    delta = max(_delta(p, one), _delta(p, two))
    for subject, study in ((one, True), (two, False)):
        on_last = _visit(subject, last["label"]).date
        _without_exposure_end(subject)
        events = [("COMPLETED", on_last, names["treatment"])]
        if study:
            events.append(("COMPLETED", subject.end_of_study, names["study"]))
        _disposition_events(subject, *events)
        _step_up(subject, test, (last["label"], follow["label"]), (delta,))
    return probes.Planted(probe, "planted", [one.key, two.key], {
        "family": FAMILY, "test": test, "visits": [last["label"], follow["label"]],
        "delta": delta, "subcategories": [names["treatment"], names["study"]],
        **_shown(p, test, decisions.EOT_VISIT)},
        {one.key: {"role": "treatment_then_study"}, two.key: {"role": "treatment_only"}})


RECIPES: dict[str, Callable] = {
    "day_1_value_after_first_dose_time": _day_1_after_dose,
    "only_unscheduled_predose_value": _only_unscheduled,
    "record_in_other_window_than_collected_visit": _other_window,
    "record_in_gap_between_protocol_windows": _in_gap,
    "two_records_equally_far_from_target": _equally_far,
    "two_records_in_window_later_one_farther": _later_farther,
    "two_time_points_of_one_parameter_in_one_visit": _two_time_points,
    "unscheduled_record_inside_window": _unscheduled_inside,
    "last_visit_after_treatment_end": _after_treatment_end,
    "last_visit_early": _early,
    "data_decimals_differ_from_stated": _more_decimals,
    # The parts of three probes of the slice (the amendment of gen-2c).
    "reference_start_before_first_dose@tfl-vitals-by-visit": _origin,
    "no_exposure_end_date@tfl-vitals-by-visit": _treatment_end,
    "two_disposition_events@tfl-vitals-by-visit": _end_of_study,
}


# -- the part of statistic_at_rounding_half (decision 4 of ADR-048) -----------------------


def cells(tables: dict[str, list[dict]], view: dict[str, dict], *, version: int | None
          ) -> dict[tuple[str, str, str], list[tuple[str, Fraction, Fraction | None]]]:
    """(parameter, analysis visit, column) -> (USUBJID, value, change from baseline) of the
    analyzed values of the vital signs table under a view, as `reference_vitals.table`
    forms them from the same functions, for every parameter of tfl.vs.scope. `version`:
    the catalog's of the study's design, here and in the two functions below."""
    members, groups, _ = reference.columns(tables, view, [], version)
    dm = {row["USUBJID"]: row for row in tables["DM"]}
    rows: dict[tuple[str, str], list[dict]] = {}
    for row in tables.get("VS", []):
        rows.setdefault((row["USUBJID"], row["VSTESTCD"]), []).append(row)
    found: dict[tuple[str, str, str], list[tuple[str, Fraction, Fraction | None]]] = {}
    for person, group in members:
        for parameter in view["tfl.vs.scope"]["parameters"]:
            for visit, value, change in reference_vitals.analysis_records(
                    person, dm[person.usubjid], rows.get((person.usubjid, parameter), []),
                    view, version):
                for label, pool in groups:
                    if group in pool:
                        found.setdefault((parameter, visit, label), []).append(
                            (person.usubjid, value, change))
    return found


def _row_decimals(found: dict, parameter: str, visit: str, view: dict[str, dict]) -> int:
    """The decimals of the mean in the row of a parameter and visit: of the data of the row,
    its values and, side by side, its changes (`reference_vitals.table`)."""
    side = view["tfl.vs.layout"]["rule"] == "side_by_side"
    numbers = [number for (test, at, _), items in found.items() if (test, at) == (parameter, visit)
               for _, value, change in items
               for number in ([value, change] if side and change is not None else [value])]
    return demog._decimals(view, reference_vitals._data([numbers]))["mean"]


def _tables(p: probes.Planter) -> dict[str, list[dict]]:
    subjects.assign_identifiers(p.ctx.design, p.people)
    return sdtm.build(p.ctx.design, p.people, probes._REFERENCE_DOMAINS)


def _rounding_half(p: probes.Planter) -> probes.Planted:
    """The part of statistic_at_rounding_half for this table: the mean of a parameter of
    whole units at an analysis visit after day 1, in one column, at a rounding half exact in
    binary at the decimals of its row (a mean of an integer measurement, decision 4 of
    ADR-048), so that the two rounding rules print it apart.

    Planted last (`probes.all_recipes`): every subject is there, so the numbers of values
    are final. A mean of whole numbers lies at such a half at d decimals only when the
    number of values is a multiple of 2**(d+1) (`probes.at_half`). Of the cells of the
    parameters of tfl.vs.scope (not weight, height or body mass index, which the
    demographics table reads) whose number of values allows it, those the table shows
    first (`_shown`), as they are and then given a size (below), the one whose sum lies
    nearest a half first: values of subjects whom no line
    that holds values of the vital signs names (`_values_kept`), those no line names first
    (`probes.Planter.taken`), one record of the parameter at that visit each, take a unit
    more or less in turn, `VALUE_STEP` at most each, until the sum lies there (a sum there
    already: one value a unit up, another a unit down, so that the line names the subjects
    that hold it); the table is calculated again and must print the mean of the cell apart
    under the other rule (`mean_texts`). When no cell has such a number of values, a cell
    is given one: the values of a few such subjects at that visit are left out (a test not
    done at a visit the subject attends), never the last value after day 1 of the test of
    pop.efficacy.rule. A choice is kept only when every line planted so far is still found
    in the data (`probes.lines_hold`). Only when no cell the table shows can carry the
    half, a size given included, is a cell it does not show taken (the detail says so):
    every cell when the study does not plan the table; for a table it plans, a cell its
    lists leave out, and only when that table prints apart under the two rules all the
    same (`table_apart`; finding J17 of the third review).
    Raises RuntimeError when no cell allows it. Per recommendation, pending SME review: a
    pressure or a pulse a few units from the drawn one is as plausible as it, and so is a
    test not done at one visit."""
    probe = "statistic_at_rounding_half"
    why: Counter = Counter()
    before = set(probes.lines_hold(p))
    for hidden in (False, True):
        planted = _half_in_cells(p, why, before, hidden=hidden)
        if planted is not None:
            return planted
        for cell, count in _resizable(p, hidden):
            dropped = _drop_values(p, cell, count)
            if dropped is None:
                continue
            planted = _half_in_cells(p, why, before, only=cell)
            if planted is not None:
                planted.keys[:0] = [subject.key for subject, _, _ in dropped
                                    if subject.key not in planted.keys]
                for subject, record, _ in dropped:
                    planted.per_key.setdefault(subject.key, {}).update(
                        {"dropped": {"test": record.code, "visit": record.visit_name}})
                planted.detail["resized"] = {"dropped": len(dropped)}
                return planted
            for subject, _, records in dropped:
                subject.vitals = records
    raise RuntimeError(f"probe {probe}: no cell of the vital signs table can carry a mean at "
                       "a rounding half: " + "; ".join(f"{count} cells: {text}" for text, count
                                                       in sorted(why.items())))


def _values_kept(p: probes.Planter) -> set[str]:
    """The subjects whose values of the vital signs a line planted so far holds: those a
    line of this table names, and those of a line whose detail, or whose own detail of the
    subject, names a test, tests, a value or vital signs (the probes of the slice on VS,
    the parts of the demographics table on weight and height)."""
    words = ("test", "tests", "value", "vitals")
    kept = set()
    for line in p.results:
        family = line.detail.get("family")
        name = f"{line.probe}@{family}" if family else line.probe
        whole = name in FINDERS or any(word in line.detail for word in words)
        kept |= {key for key in line.keys
                 if whole or any(word in line.per_key.get(key, {}) for word in words)}
    return kept


def _candidates(p: probes.Planter, items: list, test: str, visit: str,
                kept: set[str]) -> list[tuple[Subject, Vital]]:
    """The records of a cell whose values the part may move or leave out: one record of
    the parameter at that visit, of a subject whose values no line holds, those no line
    names first."""
    by_id = {subject.usubjid: subject for subject in p.people}
    found = []
    for usubjid, value, _ in sorted(items, key=lambda item: item[0]):
        subject = by_id[usubjid]
        if subject.key in kept:
            continue
        own = [v for v in subject.vitals if v.code == test and v.visit_name == visit]
        if len(own) == 1 and own[0].value == float(value):
            found.append((subject, own[0]))
    return sorted(found, key=lambda pair: (pair[0].key in p.taken, pair[0].usubjid))


def _half_in_cells(p: probes.Planter, why: Counter, before: set[str],
                   only: tuple[str, str, str] | None = None,
                   hidden: bool | None = None) -> probes.Planted | None:
    """`_rounding_half` on the cells as they are (`only`: one of them; `hidden`: those the
    table does not show, or those it shows): the line, or None with the reasons counted in
    `why`."""
    probe = "statistic_at_rounding_half"
    design = p.ctx.design
    view = _view(p)
    whole = {t["testCode"] for t in designs.vital_signs(design) if t["decimals"] == 0} \
        - set(DEMOGRAPHIC_TESTS)
    later = [e["label"] for e in decisions.post_baseline_encounters(design)]
    version = _version(p)
    found = cells(_tables(p), view, version=version)
    kept = _values_kept(p)
    plans = []
    for order, ((test, visit, label), items) in enumerate(sorted(found.items())):
        if test not in whole or visit not in later or \
                only is not None and (test, visit, label) != only:
            continue
        unseen = not _shown(p, test, visit)["shown"]
        if hidden is not None and unseen != hidden:
            continue
        places = _row_decimals(found, test, visit, view)
        if len(items) % 2 ** (places + 1):
            why[f"values not a multiple of {2 ** (places + 1)}"] += 1
            continue
        total = sum(value for _, value, _ in items)
        shift = min((delta for delta in range(-len(items), len(items) + 1)
                     if probes.at_half((total + delta) / len(items), places)),
                    key=lambda delta: (abs(delta), delta), default=None)
        if shift is None:
            why["no sum at a half"] += 1
            continue
        records = _candidates(p, items, test, visit, kept)
        plans.append((unseen, abs(shift), order, test, visit, label, shift, records, places))
    for unseen, _, _, test, visit, label, shift, records, places in sorted(
            plans, key=lambda x: x[:3]):
        moved = _move_values(records, shift)
        if moved is None:
            why["too few free values to move the sum"] += 1
            continue
        tables = _tables(p)
        after = cells(tables, view, version=version).get((test, visit, label), [])
        texts = mean_texts(tables, view, test, visit, label, version=version)
        if after and probes.at_half(sum(v for _, v, _ in after) / len(after), places) and \
                (texts is None or texts[0] != texts[1]) and \
                (not unseen or table_apart(tables, view, version=version)):
            lost = set(probes.lines_hold(p)) - before
            if not lost:
                total = sum(v for _, v, _ in after)
                detail = {"family": FAMILY, "test": test, "visit": visit, "column": label,
                          "n": len(after), "sum": str(total), "mean": str(total / len(after)),
                          "decimals": places, "decisions": copy.deepcopy(view),
                          **_shown(p, test, visit)}
                return probes.Planted(probe, "planted", [s.key for s, _, _ in moved], detail,
                                      {s.key: {"test": test, "visit": visit, "value": r.value,
                                               "drawn": drawn} for s, r, drawn in moved})
            why["a line planted before is lost"] += 1
        else:
            why["the two rules print the cell alike"] += 1
        for _, record, drawn in moved:
            record.value = drawn
    return None


def table_apart(tables: dict[str, list[dict]], view: dict[str, dict], *,
                version: int | None) -> bool:
    """Whether the vital signs table prints apart under the two rules of tfl.rounding.rule
    (a row whose texts differ); True when the study does not plan it or it cannot be
    calculated, where the part's own cell decides (`mean_texts`). A planned table that
    cannot be calculated leaves `mean_texts` nothing to compare either, so nothing decides
    for a cell it does not show: not met with catalog@3 (finding J20 of the fourth review
    of gen-1b), and P2 refuses a kit whose table cannot be calculated."""
    other = {**view, "tfl.rounding.rule":
             {"rule": _OTHER_ROUNDING[view["tfl.rounding.rule"]["rule"]]}}
    try:
        one = reference_vitals.table(tables, view, [], version)
        two = reference_vitals.table(tables, other, [], version)
    except reference.CannotCalculate:
        return True
    return one is None or two is None or one.rows != two.rows


def mean_texts(tables: dict[str, list[dict]], view: dict[str, dict], test: str, visit: str,
               column: str, *, version: int | None) -> tuple[str, str] | None:
    """The text of the mean of one cell of the vital signs table (parameter, analysis visit,
    column) under the view's rounding rule and under the other rule of tfl.rounding.rule,
    from the table cut to that parameter and visit (the decimals of a row rest on the data
    of the row alone, `reference_vitals.table`), as the table would show it when the study
    does not plan it; None when the table cannot be calculated or has no such column."""
    texts = []
    for rule in (view["tfl.rounding.rule"]["rule"],
                 _OTHER_ROUNDING[view["tfl.rounding.rule"]["rule"]]):
        cut = {**view, "tfl.rounding.rule": {"rule": rule},
               "tfl.output.include": {"rule": "included"},
               "tfl.vs.scope": {**view["tfl.vs.scope"], "parameters": [test],
                                "visits": [visit]}}
        try:
            made = reference_vitals.table(tables, cut, [], version)
        except reference.CannotCalculate:
            return None
        labels = list(made.counts["N"])
        if column not in labels:
            return None
        place = labels.index(column) * (2 if view["tfl.vs.layout"]["rule"] == "side_by_side"
                                        else 1)
        row = next(texts_of for label, texts_of in made.rows
                   if label == reference_vitals.STATISTICS[1])
        texts.append(row[place].partition(" (")[0])
    return texts[0], texts[1]


def _resizable(p: probes.Planter, hidden: bool | None = None
               ) -> list[tuple[tuple[str, str, str], int]]:
    """The cells that `_rounding_half` may give a number of values a mean at a half needs,
    with how many values each leaves out: the cells the table shows first (`hidden`: only
    those it does not show, or only those it shows), the fewest values left out first."""
    design = p.ctx.design
    view = _view(p)
    whole = {t["testCode"] for t in designs.vital_signs(design) if t["decimals"] == 0} \
        - set(DEMOGRAPHIC_TESTS)
    later = [e["label"] for e in decisions.post_baseline_encounters(design)]
    found = cells(_tables(p), view, version=_version(p))
    plans = []
    for order, ((test, visit, label), items) in enumerate(sorted(found.items())):
        if test in whole and visit in later:
            count = len(items) % 2 ** (_row_decimals(found, test, visit, view) + 1)
            unseen = not _shown(p, test, visit)["shown"]
            if count and count < len(items) and hidden in (None, unseen):
                plans.append((unseen, count, order, (test, visit, label)))
    return [(cell, count) for _, count, _, cell in sorted(plans)]


def _drop_values(p: probes.Planter, cell: tuple[str, str, str], count: int
                 ) -> list[tuple[Subject, Vital, list[Vital]]] | None:
    """Leave out `count` values of a cell (`_rounding_half`): the subjects, the records left
    out and the subjects' records before, or None (nothing left out) when the cell has too
    few. A subject keeps its last value after day 1 of the test of pop.efficacy.rule
    (baseline_and_postbaseline)."""
    test, visit, label = cell
    view = _view(p)
    rule = view.get("pop.efficacy.rule") or {}
    items = cells(_tables(p), view, version=_version(p)).get(cell, [])
    dropped = []
    for subject, record in _candidates(p, items, test, visit, _values_kept(p)):
        if len(dropped) == count:
            break
        if rule.get("rule") == "baseline_and_postbaseline" and rule.get("test") == test and \
                subject.first_dose is not None and sum(
                    1 for v in subject.vitals
                    if v.code == test and v.date > subject.first_dose) < 2:
            continue
        dropped.append((subject, record))
    if len(dropped) < count:
        return None
    done = []
    for subject, record in dropped:
        done.append((subject, record, subject.vitals))
        subject.vitals = [v for v in subject.vitals if v is not record]
    return done


def _move_values(records: list[tuple[Subject, Vital]], shift: int
                 ) -> list[tuple[Subject, Vital, float]] | None:
    """Move the values by `shift` units in all, a unit each in turn and `VALUE_STEP` at most
    each: the records moved with their former values, or None (nothing moved) when they
    cannot take it all. A shift of zero moves two values, one a unit up and one down, so
    that the line names subjects whose values hold the half."""
    moved: list[tuple[Subject, Vital, float]] = []

    def move(subject: Subject, record: Vital, sign: int) -> None:
        if not any(r is record for _, r, _ in moved):
            moved.append((subject, record, record.value))
        record.value += sign

    if shift == 0:
        if len(records) < 2:
            return None
        move(*records[0], 1)
        move(*records[1], -1)
        return moved
    sign = 1 if shift > 0 else -1
    left = abs(shift)
    for _ in range(VALUE_STEP):
        for subject, record in records:
            if left:
                move(subject, record, sign)
                left -= 1
    if left:
        for _, record, drawn in moved:
            record.value = drawn
        return None
    return moved


def _find_rounding_half(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    view = detail["decisions"]

    def check(subject: str) -> str | None:
        wanted = record["by_subject"][subject]
        if "dropped" in wanted:
            gone = wanted["dropped"]
            if any(r["VISIT"] == gone["visit"] for r in data.vitals(subject, gone["test"])):
                return f"a value of {gone['test']} at {gone['visit']}"
            if "value" not in wanted:
                return None
        values = [r["VSSTRESN"] for r in data.vitals(subject, wanted["test"])
                  if r["VISIT"] == wanted["visit"]]
        return None if wanted["value"] in values else \
            f"no {wanted['test']} of {wanted['value']} at {wanted['visit']}: {values}"

    problems = present._each(record, check)
    found = cells(data.tables, view, version=data.version).get(
        (detail["test"], detail["visit"], detail["column"]), [])
    if not found or not probes.at_half(sum(v for _, v, _ in found) / len(found),
                                       detail["decimals"]):
        problems.append(f"the mean of {detail['test']} at {detail['visit']} in "
                        f"{detail['column']} is not at a rounding half at {detail['decimals']} "
                        "decimals")
    else:
        texts = mean_texts(data.tables, view, detail["test"], detail["visit"],
                           detail["column"], version=data.version)
        if texts is None and detail["shown"]:
            problems.append("the table cannot be calculated, or has no column "
                            f"{detail['column']}")
        elif texts is not None and texts[0] == texts[1]:
            problems.append(f"the mean of {detail['test']} at {detail['visit']} in "
                            f"{detail['column']} shows {texts[0]} under both rules of "
                            "tfl.rounding.rule")
        elif not detail["shown"] and not table_apart(data.tables, view, version=data.version):
            problems.append(f"{detail['not_shown']}, and the table prints alike under both "
                            "rules of tfl.rounding.rule")
    return problems


# -- checks -----------------------------------------------------------------------------


def _each(record: dict, check: Callable[[str], str | None]) -> list[str]:
    """Run a check for every logged subject; a probe without subjects is not there."""
    if not record["subjects"]:
        return ["the log names no subject"]
    return [f"{subject}: {problem}" for subject in record["subjects"]
            if (problem := check(subject)) is not None]


def _date(text: object) -> Date | None:
    if not isinstance(text, str) or len(text) < 10:
        return None
    try:
        return Date.fromisoformat(text[:10])
    except ValueError:
        return None


def _study_day(data: present.Data, subject: str, row: dict) -> int | None:
    return sdtm.study_day(row["VSDTC"], data.dm[subject]["RFSTDTC"])


def _scheduled(data: present.Data, row: dict) -> bool:
    """A record of a planned visit, as ADVS of the study's catalog tells one (_SCHED: a
    planned study day, and a visit name without UNSCHED, from version 5 in any of its
    spellings)."""
    return reference_vitals.scheduled(row, data.version)


def _ordered(rows: list[dict]) -> list[dict]:
    return sorted(rows, key=lambda r: (r["VSDTC"], r["VSSEQ"]))


def windows(design: dict) -> dict[str, dict[str, tuple[int, int | None]]]:
    """The windows of the analysis visits after day 1 that a study of this design states
    (bds.window.table, decisions): rule -> visit -> (first day, last day or None)."""
    def slot(rule: str, name: str) -> list[dict]:
        return decisions.slot_values("bds.window.table", rule, design, {})[name][0]

    return {
        "protocol_windows": {w["visit"]: (w["low"], w["high"])
                             for w in slot("protocol_windows", "windows")},
        "midpoint_windows": {w["visit"]: (w["low"], w["high"])
                             for w in midpoint_windows(slot("midpoint_windows", "visits"))},
    }


def _inside(day: int | None, window: tuple[int, int | None]) -> bool:
    low, high = window
    return day is not None and day >= low and (high is None or day <= high)


def _places(text: str | None) -> int:
    """The decimals of a collected number: those after the point, but trailing zeros."""
    if not text or "." not in text:
        return 0
    return len(text.split(".", 1)[1].rstrip("0"))


def _find_day_1(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    test = detail["test"]

    def check(subject: str) -> str | None:
        start = data.dm[subject]["RFXSTDTC"] or ""
        first = _date(start)
        if first is None or len(start) < 16:
            return "the first dose has no collected time"
        exposure = [r["EXSTDTC"] for r in data.dosed(subject)]
        if start not in exposure:
            return "no exposure record starts at the timed first dose"
        rows = data.vitals(subject, test)
        timed = [r for r in rows if _date(r["VSDTC"]) == first and len(r["VSDTC"]) >= 16
                 and r["VSDTC"][11:16] > start[11:16]]
        before = _ordered([r for r in rows if (d := _date(r["VSDTC"])) and d < first])
        if not timed:
            return f"no value of {test} on the first dose date timed after the first dose"
        if not before:
            return f"no value of {test} before the first dose date"
        if abs(timed[0]["VSSTRESN"] - before[-1]["VSSTRESN"]) < detail["delta"]:
            return f"the timed value of {test} lies less than {detail['delta']} from the " \
                "last value before the first dose date"
        return None
    return _each(record, check)


def _find_only_unscheduled(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    test = detail["test"]
    protocol = windows(design)["protocol_windows"]
    last = _last_treatment(design)["label"]

    def check(subject: str) -> str | None:
        own = record["by_subject"][subject]
        first, end = data.first_dose(subject), data.last_dose(subject)
        rows = data.vitals(subject, test)
        before = [r for r in rows if (d := _date(r["VSDTC"])) and first and d <= first]
        if own["role"] == "only_unscheduled":
            if not before or any(_scheduled(data, r) for r in before):
                return f"the values of {test} before the first dose are not all unscheduled"
            return None
        if own["role"] == "other_planned_visit":
            if any(r["VISIT"] == detail["scheduled_baseline_visit"] for r in before):
                return f"a value of {test} at {detail['scheduled_baseline_visit']}"
            if not any(_scheduled(data, r) and r["VISIT"] == own["visit"] for r in before):
                return f"no value of {test} at {own['visit']} before the first dose"
            return None
        on = _ordered([r for r in rows if (d := _date(r["VSDTC"])) and first and end
                       and first < d <= end])
        if not on or _scheduled(data, on[-1]):
            return f"the last value of {test} on treatment is not unscheduled"
        if not _inside(_study_day(data, subject, on[-1]), protocol[last]):
            return f"the unscheduled value of {test} lies outside the window of {last}"
        if any(r["VISIT"] == last for r in rows):
            return f"a value of {test} at {last}"
        return None
    return _each(record, check)


def _find_other_window(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    test, collected, holding = detail["test"], detail["collected"], detail["window"]
    tables = windows(design)

    def check(subject: str) -> str | None:
        for row in data.vitals(subject, test):
            day = _study_day(data, subject, row)
            if row["VISIT"] == collected and all(
                    _inside(day, table[holding]) and not _inside(day, table[collected])
                    for table in tables.values()):
                return None
        return f"no value of {test} at {collected} lies in the window of {holding}, and " \
            "outside its own, under both window tables"
    return _each(record, check)


def _find_gap(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    test = detail["test"]
    protocol = windows(design)["protocol_windows"]

    def check(subject: str) -> str | None:
        for row in data.vitals(subject, test):
            day = _study_day(data, subject, row)
            if row["VISIT"] == detail["visit"] and day is not None and day >= 2 and \
                    not any(_inside(day, window) for window in protocol.values()):
                return None
        return f"no value of {test} at {detail['visit']} on a day after day 1 that no " \
            "protocol window holds"
    return _each(record, check)


def _two_in_window(record: dict, data: present.Data, design: dict,
                   holds: Callable[[int, int, int], bool], what: str) -> list[str]:
    detail = record["detail"]
    test, label = detail["test"], detail["visit"]
    window = windows(design)["protocol_windows"][label]

    def check(subject: str) -> str | None:
        rows = _ordered([r for r in data.vitals(subject, test)
                         if r["VISIT"] == label and _scheduled(data, r)])
        for n, one in enumerate(rows):
            for two in rows[n + 1:]:
                first, second = _study_day(data, subject, one), _study_day(data, subject, two)
                if _inside(first, window) and _inside(second, window) and first < second \
                        and holds(first, second, one["VISITDY"]) \
                        and one["VSSTRESN"] != two["VSSTRESN"]:
                    return None
        return f"no two values of {test} at {label} in its window {what}, with different " \
            "values"
    return _each(record, check)


def _find_equally_far(record: dict, data: present.Data, design: dict) -> list[str]:
    return _two_in_window(record, data, design,
                          lambda one, two, target: one < target < two
                          and target - one == two - target,
                          "equally far before and after its planned day")


def _find_later_farther(record: dict, data: present.Data, design: dict) -> list[str]:
    return _two_in_window(record, data, design,
                          lambda one, two, target: abs(two - target) > abs(one - target),
                          "the later one farther from its planned day")


def _find_time_points(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    test = detail["test"]
    first, second = detail["points"]

    def check(subject: str) -> str | None:
        rows = data.vitals(subject, test)
        at = {label: [r for r in rows if r["VISIT"] == label]
              for label in (detail["baseline_visit"], detail["visit"])}
        if _date(at[detail["baseline_visit"]][0]["VSDTC"]) != data.first_dose(subject):
            return f"{detail['baseline_visit']} is not on the first dose date"
        if detail["variant"] == "per_timepoint":
            for label, found in at.items():
                values = {r["VSTPTNUM"]: r["VSSTRESN"] for r in found}
                if len(values) < 2 or len(set(values.values())) < 2:
                    return f"no values of {test} at two time points at {label}, different " \
                        "by time point"
            return None
        if {r["VSTPTNUM"] for r in at[detail["baseline_visit"]]} != {first}:
            return f"{test} at {detail['baseline_visit']} is not at time point {first} only"
        if {r["VSTPTNUM"] for r in at[detail["visit"]]} != {second}:
            return f"{test} at {detail['visit']} is not at time point {second} only"
        return None
    return _each(record, check)


def _find_unscheduled_inside(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    test, label = detail["test"], detail["visit"]
    window = windows(design)["protocol_windows"][label]
    target = next(e["plannedDay"] for e in designs.encounters(design) if e["label"] == label)

    def check(subject: str) -> str | None:
        rows = data.vitals(subject, test)
        planned = [abs(_study_day(data, subject, r) - target) for r in rows
                   if r["VISIT"] == label and _scheduled(data, r)]
        if not planned:
            return f"no value of {test} at {label}"
        for row in rows:
            day = _study_day(data, subject, row)
            if not _scheduled(data, row) and _inside(day, window) and \
                    abs(day - target) < min(planned):
                return None
        return f"no unscheduled value of {test} in the window of {label}, closer to its " \
            "target day than its own"
    return _each(record, check)


def _find_after_end(record: dict, data: present.Data, design: dict) -> list[str]:
    """The last value lies at a planned visit after the last dose, inside the window of the
    follow-up visit under every window table (so that it is an analysis visit whatever
    bds.window.table decides; finding J6 of the first review of gen-1b), and differs from
    the last value on treatment."""
    test = record["detail"]["test"]
    follow = record["detail"]["follow_up"]
    tables = [table for table in windows(design).values() if follow in table]

    def check(subject: str) -> str | None:
        first, end = data.first_dose(subject), data.last_dose(subject)
        rows = _ordered([r for r in data.vitals(subject, test)
                         if (d := _date(r["VSDTC"])) and first and d > first])
        if not rows or end is None:
            return f"no value of {test} after the first dose, or no last dose"
        final = rows[-1]
        if _date(final["VSDTC"]) <= end or not _scheduled(data, final):
            return f"the last value of {test} is not of a planned visit after the last dose"
        day = _study_day(data, subject, final)
        if not tables or not all(_inside(day, table[follow]) for table in tables):
            return f"the last value of {test} lies outside the window of {follow}"
        on = [r for r in rows if _date(r["VSDTC"]) <= end]
        if not on:
            return f"no value of {test} after the first dose and on or before the last dose"
        if on[-1]["VSSTRESN"] == final["VSSTRESN"]:
            return f"the last value of {test} is that of the last record on treatment"
        return None
    return _each(record, check)


def _find_early(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    test = detail["test"]

    def check(subject: str) -> str | None:
        first = data.first_dose(subject)
        rows = _ordered([r for r in data.vitals(subject, test)
                         if (d := _date(r["VSDTC"])) and first and d > first])
        if not rows or rows[-1]["VISIT"] != detail["visit"]:
            return f"the values of {test} after the first dose do not stop at {detail['visit']}"
        stop = _date(rows[-1]["VSDTC"])
        if not any(_date(r["SVSTDTC"]) > stop for r in data.rows("SV", subject)
                   if r["VISITDY"] is not None):
            return f"no planned visit after {detail['visit']}"
        return None
    return _each(record, check)


def _find_decimals(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    test = detail["test"]
    own = next((t["decimals"] for t in designs.vital_signs(design) if t["testCode"] == test),
               None)

    def check(subject: str) -> str | None:
        if own is None or detail["decimals"] != own + 1:
            return f"the line's {detail['decimals']} decimals are not one more than {test} " \
                "is collected with"
        for row in data.vitals(subject, test):
            places = _places(row["VSSTRESC"])
            if row["VISIT"] == detail["visit"] and places == detail["decimals"] and \
                    (places > detail["stated"]["range"]) == detail["beyond_stated"]:
                return None
        return f"no value of {test} at {detail['visit']} with {detail['decimals']} decimals"
    return _each(record, check)


def _kept_by_origin(data: present.Data, subject: str, detail: dict, design: dict,
                    origin: Date) -> tuple[str, float] | None:
    """The record of the planted visit that ADVS keeps when the study day counts from
    `origin`: (VSDTC, value), or None when the visit has none."""
    test, label = detail["test"], detail["visit"]
    table, tiebreak = detail["window_table"], detail["tiebreak"]
    first = data.first_dose(subject)
    target = next(e["plannedDay"] for e in designs.encounters(design) if e["label"] == label)
    rows = [r for r in data.vitals(subject, test)
            if (d := _date(r["VSDTC"])) and first and d > first]
    if table == "nominal_visit":
        found = [r for r in rows if r["VISIT"] == label and _scheduled(data, r)]
    else:
        window = windows(design)[table][label]
        found = [r for r in rows if _inside((_date(r["VSDTC"]) - origin).days + 1, window)]
    if not found:
        return None

    def distance(row: dict) -> int:
        return abs((_date(row["VSDTC"]) - origin).days + 1 - target)

    ordered = _ordered(found)
    if tiebreak == "last_record":
        kept = ordered[-1]
    elif tiebreak == "closest_then_later":
        kept = min(reversed(ordered), key=distance)
    else:
        kept = min(ordered, key=distance)
    return kept["VSDTC"], kept["VSSTRESN"]


def _find_origin(record: dict, data: present.Data, design: dict) -> list[str]:
    """DM.RFSTDTC lies the logged days before the first dose, the two records of the
    parameter lie at the planted visit on the logged study days (by the first dose), the
    later `delta` higher, and the two origins of the study day keep different records."""
    detail = record["detail"]
    test, label = detail["test"], detail["visit"]

    def check(subject: str) -> str | None:
        reference_start = _date(data.dm[subject]["RFSTDTC"])
        first = data.first_dose(subject)
        if reference_start is None or first is None or \
                (first - reference_start).days != detail["days_before"]:
            return f"DM.RFSTDTC is not {detail['days_before']} days before the first dose"
        rows = _ordered([r for r in data.vitals(subject, test)
                         if r["VISIT"] == label and _scheduled(data, r)])
        days = [(_date(r["VSDTC"]) - first).days + 1 for r in rows]
        if days != detail["days"]:
            return f"the records of {test} at {label} lie on the study days {days}, not " \
                f"{detail['days']}"
        if rows[1]["VSSTRESN"] - rows[0]["VSSTRESN"] < detail["delta"]:
            return f"the later record of {test} at {label} is not {detail['delta']} higher"
        if _kept_by_origin(data, subject, detail, design, reference_start) == \
                _kept_by_origin(data, subject, detail, design, first):
            return f"the two origins of the study day keep the same record of {test} at " \
                f"{label}"
        return None
    return _each(record, check)


def _complete(text: object) -> bool:
    """A date text that takes part as complete (catalog@3, trt.end.source): YYYY-MM-DD,
    with or without a time, and no two hyphens in a row."""
    return isinstance(text, str) and len(text) >= 10 and _date(text) is not None \
        and "--" not in text


def treatment_ends(data: present.Data, subject: str, end_of_study: dict, design: dict
                   ) -> dict[str, Date | None]:
    """The treatment end date of a subject under each alternative of trt.end.source, as the
    templates of catalog@3 take it from EX and DS, the end-of-study record being the
    value `end_of_study` of disp.status.record. The records with a dose are those of the
    study's catalog (`reference.dosed`, by `data.version`): from catalog@4 a zero-dose
    control under any name has a dose (review F11 of catalog-4d1)."""
    exposure = data.exposure(subject)
    dosed = reference.dosed(exposure, data.version)
    events = sorted((r for r in data.rows("DS", subject) if r["DSCAT"] == "DISPOSITION EVENT"),
                    key=lambda r: r["DSSEQ"])
    if end_of_study.get("rule") == "disposition_event_by_subcategory":
        events_of = [r for r in events if r["DSSCAT"] == end_of_study["subcategory"]]
    else:
        events_of = events
    started = any(_complete(r["EXSTDTC"]) for r in dosed)

    def latest(rows: list[dict], name: str) -> Date | None:
        return max((_date(r[name]) for r in rows if _complete(r[name])), default=None)

    last_end = latest(dosed, "EXENDTC")
    eos = _date(events_of[-1]["DSSTDTC"]) if events_of and _complete(
        events_of[-1]["DSSTDTC"]) else None
    final = exposure[-1] if exposure else None
    first_event = events[0]["DSSTDTC"] if events else None
    if final is not None and not final["EXENDTC"] and _complete(first_event):
        else_disposition = _date(first_event)
    elif final is not None and _complete(final["EXENDTC"]):
        else_disposition = _date(final["EXENDTC"])
    else:
        else_disposition = None
    return {
        "last_ex_end_date": last_end,
        "last_ex_record_end": latest(exposure, "EXENDTC"),
        "last_ex_start_date": latest(dosed, "EXSTDTC"),
        "ds_date_when_ex_missing": last_end if last_end is not None else (
            eos if started else None),
        "last_ex_record_end_else_disposition": else_disposition if started else None,
    }


def last_on_treatment(data: present.Data, subject: str, test: str, end: Date | None
                      ) -> float | None:
    """The value of the end-of-treatment record last_on_treatment_value of a subject
    without collected times after day 1: the last value after the first dose date on or
    before the treatment end date (every value when it has none)."""
    first = data.first_dose(subject)
    rows = [r for r in data.vitals(subject, test)
            if (d := _date(r["VSDTC"])) and first and d > first and (end is None or d <= end)
            and r["VSSTRESN"] is not None]
    return _ordered(rows)[-1]["VSSTRESN"] if rows else None


def _separated(data: present.Data, subjects_of: list[str],
               values: dict[str, dict[str, float | None]],
               pairs: list[tuple[str, str]]) -> list[str]:
    """The pairs of values of a decision that leave the cell End of Treatment of every
    treatment column of the logged subjects the same (n and sum): values maps subject ->
    value of the decision -> the subject's value in the cell."""
    unseparated = []
    for one, two in pairs:
        moved = False
        for arm in sorted({data.dm[s]["ACTARMCD"] for s in subjects_of}):
            own = [values[s] for s in subjects_of if data.dm[s]["ACTARMCD"] == arm]
            first = [v[one] for v in own if v[one] is not None]
            second = [v[two] for v in own if v[two] is not None]
            if len(first) != len(second) or abs(sum(first) - sum(second)) > 1e-9:
                moved = True
        if not moved:
            unseparated.append(f"{one} and {two}")
    return unseparated


def _find_treatment_end(record: dict, data: present.Data, design: dict) -> list[str]:
    """The first logged subject has no exposure end date and its first disposition event on
    the date of its last treatment visit; the second has after its last dose a record of
    dose zero, not placebo, that starts on that date; and, by the treatment end date each
    source of trt.end.source gives them, every two sources give the cell End of Treatment
    of their treatment columns different values."""
    detail = record["detail"]
    test = detail["test"]
    last_label = detail["visits"][1]

    def last_visit(subject: str) -> Date | None:
        return next((_date(r["VSDTC"]) for r in data.vitals(subject, test)
                     if r["VISIT"] == last_label and _scheduled(data, r)), None)

    def check(subject: str) -> str | None:
        role = record["by_subject"][subject]["role"]
        exposure = data.exposure(subject)
        if role == "without_end":
            if any(r["EXENDTC"] for r in exposure):
                return "an exposure record has an end date"
            events = sorted((r for r in data.rows("DS", subject)
                             if r["DSCAT"] == "DISPOSITION EVENT"), key=lambda r: r["DSSEQ"])
            if not events or _date(events[0]["DSSTDTC"]) != last_visit(subject):
                return f"the first disposition event is not on the date of {last_label}"
            return None
        final = exposure[-1] if exposure else None
        if final is None or final in reference.dosed(exposure, data.version) or \
                _date(final["EXSTDTC"]) != last_visit(subject):
            return f"the last exposure record is not of dose zero from {last_label}"
        return None

    problems = _each(record, check)
    if problems:
        return problems
    values = {subject: {source: last_on_treatment(data, subject, test, end)
                        for source, end in treatment_ends(
                            data, subject, detail["end_of_study_record"], design).items()}
              for subject in record["subjects"]}
    sources = sorted(next(iter(values.values())))
    return [f"the subjects leave the cell End of Treatment the same under {pair}"
            for pair in _separated(data, record["subjects"], values,
                                   list(itertools.combinations(sources, 2)))]


def _find_end_of_study(record: dict, data: present.Data, design: dict) -> list[str]:
    """Both logged subjects have no exposure end date, the first a treatment-level and then
    a study-level disposition event, the second the treatment-level one only; and, by the
    treatment end date ds_date_when_ex_missing gives them under each value of
    disp.status.record, every two values give the cell End of Treatment of their treatment
    columns different values."""
    detail = record["detail"]
    test = detail["test"]
    treatment, study = detail["subcategories"]

    def check(subject: str) -> str | None:
        role = record["by_subject"][subject]["role"]
        if any(r["EXENDTC"] for r in data.exposure(subject)):
            return "an exposure record has an end date"
        events = [r["DSSCAT"] for r in sorted(data.rows("DS", subject), key=lambda r: r["DSSEQ"])
                  if r["DSCAT"] == "DISPOSITION EVENT"]
        wanted = [treatment, study] if role == "treatment_then_study" else [treatment]
        if events != wanted:
            return f"the disposition events are of {events}, not {wanted}"
        return None

    problems = _each(record, check)
    if problems:
        return problems
    options = {"disposition_event": {"rule": "disposition_event"},
               **{f"by_subcategory({name})": {"rule": "disposition_event_by_subcategory",
                                               "subcategory": name}
                  for name in (treatment, study)}}
    values = {}
    for subject in record["subjects"]:
        values[subject] = {}
        for label, value in options.items():
            end = treatment_ends(data, subject, value, design)["ds_date_when_ex_missing"]
            values[subject][label] = last_on_treatment(data, subject, test, end)
    return [f"the subjects leave the cell End of Treatment the same under {pair}"
            for pair in _separated(data, record["subjects"], values,
                                   list(itertools.combinations(sorted(options), 2)))]


FINDERS: dict[str, Callable] = {
    "day_1_value_after_first_dose_time": _find_day_1,
    "only_unscheduled_predose_value": _find_only_unscheduled,
    "record_in_other_window_than_collected_visit": _find_other_window,
    "record_in_gap_between_protocol_windows": _find_gap,
    "two_records_equally_far_from_target": _find_equally_far,
    "two_records_in_window_later_one_farther": _find_later_farther,
    "two_time_points_of_one_parameter_in_one_visit": _find_time_points,
    "unscheduled_record_inside_window": _find_unscheduled_inside,
    "last_visit_after_treatment_end": _find_after_end,
    "last_visit_early": _find_early,
    "data_decimals_differ_from_stated": _find_decimals,
    "statistic_at_rounding_half@tfl-vitals-by-visit": _find_rounding_half,
    "reference_start_before_first_dose@tfl-vitals-by-visit": _find_origin,
    "no_exposure_end_date@tfl-vitals-by-visit": _find_treatment_end,
    "two_disposition_events@tfl-vitals-by-visit": _find_end_of_study,
}
# The parts planted after every recipe that adds subjects (`probes.all_recipes`).
LATE: dict[str, Callable] = {
    "statistic_at_rounding_half@tfl-vitals-by-visit": _rounding_half,
}
