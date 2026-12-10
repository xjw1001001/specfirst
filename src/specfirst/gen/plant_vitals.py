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

import dataclasses
import math
from collections.abc import Callable

from specfirst.compile.template import midpoint_windows
from specfirst.gen import decisions, present, probes, sdtm
from specfirst.gen import design as designs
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


# -- what the table shows --------------------------------------------------------------


def _view(p: probes.Planter) -> dict[str, dict]:
    return p.view(FAMILY)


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
}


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


def _scheduled(row: dict) -> bool:
    """A record of a planned visit, as ADVS tells one (_SCHED: a planned study day, and a
    visit name without UNSCHED)."""
    return row["VISITDY"] is not None and "UNSCHED" not in (row["VISIT"] or "")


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
            if not before or any(_scheduled(r) for r in before):
                return f"the values of {test} before the first dose are not all unscheduled"
            return None
        if own["role"] == "other_planned_visit":
            if any(r["VISIT"] == detail["scheduled_baseline_visit"] for r in before):
                return f"a value of {test} at {detail['scheduled_baseline_visit']}"
            if not any(_scheduled(r) and r["VISIT"] == own["visit"] for r in before):
                return f"no value of {test} at {own['visit']} before the first dose"
            return None
        on = _ordered([r for r in rows if (d := _date(r["VSDTC"])) and first and end
                       and first < d <= end])
        if not on or _scheduled(on[-1]):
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
                         if r["VISIT"] == label and _scheduled(r)])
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
                   if r["VISIT"] == label and _scheduled(r)]
        if not planned:
            return f"no value of {test} at {label}"
        for row in rows:
            day = _study_day(data, subject, row)
            if not _scheduled(row) and _inside(day, window) and abs(day - target) < min(planned):
                return None
        return f"no unscheduled value of {test} in the window of {label}, closer to its " \
            "target day than its own"
    return _each(record, check)


def _find_after_end(record: dict, data: present.Data, design: dict) -> list[str]:
    test = record["detail"]["test"]

    def check(subject: str) -> str | None:
        first, end = data.first_dose(subject), data.last_dose(subject)
        rows = _ordered([r for r in data.vitals(subject, test)
                         if (d := _date(r["VSDTC"])) and first and d > first])
        if not rows or end is None:
            return f"no value of {test} after the first dose, or no last dose"
        final = rows[-1]
        if _date(final["VSDTC"]) <= end or not _scheduled(final):
            return f"the last value of {test} is not of a planned visit after the last dose"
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
}
