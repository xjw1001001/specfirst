"""The probes of the table of adverse events by organ class and term (tfl-ae-soc-pt):
recipes and the checks that find them again.

A study of the scope m1 (docs/decisions/ADR-048.md, decision 4) carries the
probes of every family of M1. A recipe takes a `probes.Planter` and returns
a `probes.Planted` (or None); a check takes a line of probes.jsonl, the
datasets of the study (`present.Data`) and the design, and says why the
probe is not there. `probes.all_recipes` and `present.finders` merge
these with those of the slice.

The table counts, per column, the subjects of its analysis set with a
treatment-emergent event of an organ class and of a term (`Counts`, by the
hand calculation of specfirst.gen.reference under the view of the table).
Its rows are sorted (tfl.ae.socpt.sort, specfirst.machine.grid): A to Z;
by the sum of the counts over the treatment columns, largest first; or the
organ classes A to Z and the terms by their count in one column. A
threshold (tfl.ae.socpt.threshold) shows a term only when its percentage is
at least the threshold in one treatment column, or from catalog@4 over all
treatment columns together (min_percent_overall), and an organ class only
with a term shown. A recipe that shows a term gives it the count that shows
it under the kit's rule (`shown_at`).

The recipes run after the count probes of the adverse event summary
(`probes.all_recipes`). The probe of the threshold adds subjects without
events to the column of the highest dose, so that a count lies exactly at
the threshold; every other recipe adds events only to subjects already in
a column, so that no column changes its size. An event is added to a
subject of the base process or of these probes only, two days after the
first dose (emergent under every rule), mild, not serious and not related
(the first value of the causality scale, which no value of ae.related.values
names). In the column of the arm of the count probes an event is added only
to a subject who has a treatment-emergent event in the adverse event
summary already, so that its counts stay as they were set. Each recipe
takes its own organ classes and terms; the probe of the order of organ
classes runs last and takes classes no other recipe uses.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from specfirst.gen import design as designs
from specfirst.gen import errors, probes, subjects
from specfirst.gen.subjects import DAY, Subject

FAMILY = "tfl-ae-soc-pt"
TOTAL = "Total"
Term = tuple[str, str]   # (organ class, preferred term), as AESOC and AEDECOD


@dataclass
class Counts:
    """Who the table counts: the members of each column, and the terms of each subject."""

    columns: dict[str, list[str]]    # column label -> USUBJID of its members, arms in order
    of_arm: dict[str, str]           # arm code -> the label of its column
    total: list[str] | None          # the members of the total column; None without one
    terms: dict[str, set[Term]]      # USUBJID -> the terms of its emergent events

    def n(self, members: list[str], term: Term) -> int:
        return sum(1 for member in members if term in self.terms.get(member, ()))

    def n_class(self, members: list[str], organ_class: str) -> int:
        return sum(1 for member in members
                   if any(found[0] == organ_class for found in self.terms.get(member, ())))

    def summed(self, term: Term) -> int:
        """The count over the treatment columns (the sort by frequency)."""
        return sum(self.n(members, term) for members in self.columns.values())

    def summed_class(self, organ_class: str) -> int:
        return sum(self.n_class(members, organ_class) for members in self.columns.values())

    def members_of(self, label: str) -> list[str] | None:
        """The members of a column by its label; the total column is `TOTAL`."""
        return self.total if label == TOTAL else self.columns.get(label)


def counts_of(tables: dict[str, list[dict]], view: dict[str, dict], design: dict) -> Counts:
    """The counts of the table in these SDTM rows under the view of the table.

    An arm whose subjects stand in more than one column has no column, except the arm of
    the highest dose, which every recipe reads: its column is then the one the table
    names it by (`decisions.column_label`), when its subjects stand in that one too
    (base's finding F8: by the treatment of the first exposure record the subject of
    first_exposure_other_treatment stands in the placebo column). The label is asked
    for only then, so that the counts of every study that had the column before stay
    as they were. The reference reads the rows for the catalog the design names."""
    from specfirst.gen import decisions, reference

    version = probes.catalog_number(design)
    people = reference.people(tables, view, version)
    named = {(row["USUBJID"], row["AESEQ"]): (row["AESOC"], row["AEDECOD"])
             for row in tables.get("AE", [])}
    terms = {person.usubjid: {named[(person.usubjid, event["seq"])]
                              for event in person.events if event["emergent"]}
             for person in people}
    columns: dict[str, list[str]] = {}
    of_arm: dict[str, str] = {}
    high = designs.dose_order(design)[-1]
    for arm in designs.arms(design):
        try:
            column = probes.spared_column(tables, view, arm["name"], version=version)
        except RuntimeError:
            if arm["name"] != high:
                continue
            try:
                column = probes.spared_column(
                    tables, view, high, named=decisions.column_label(design, view, high),
                    version=version)
            except RuntimeError:
                continue
        of_arm[arm["name"]] = column.label
        columns.setdefault(column.label, sorted(column.members))
    total_rule = view.get("tfl.columns.total") or {"rule": "none"}
    if total_rule["rule"] == "all_arms":
        total = sorted({member for members in columns.values() for member in members})
    elif total_rule["rule"] == "active_arms":
        total = sorted({member for label, members in columns.items()
                        if label != total_rule.get("control") for member in members})
    else:
        total = None
    return Counts(columns, of_arm, total, terms)


RULES = ("min_percent_any_arm", "min_percent_overall")   # the second from catalog@4


def threshold_of(view: dict[str, dict]) -> float | None:
    """The percentage a term must reach to be shown, in one column or over all treatment
    columns together (`rule_of`); None without a threshold."""
    value = view.get("tfl.ae.socpt.threshold") or {}
    return float(value["percent"]) if value.get("rule") in RULES else None


def rule_of(view: dict[str, dict]) -> str | None:
    """The rule of the kit's threshold (one of `RULES`); None without one."""
    rule = (view.get("tfl.ae.socpt.threshold") or {}).get("rule")
    return rule if rule in RULES else None


def needed(percent: float | None, size: int) -> int:
    """The count that reaches a threshold in a column of this size (0 without one)."""
    if percent is None:
        return 0
    return math.ceil(Fraction(str(percent)) * size / 100)


def shown_at(view: dict[str, dict], counts: Counts, label: str, term: Term) -> int:
    """The count of the term in the treatment column `label` that shows it under the kit's
    threshold, the other columns as they stand: the threshold's count in that column
    (min_percent_any_arm), or what the column must add to the other columns' subjects
    with the term for all treatment columns together to reach it (min_percent_overall);
    0 without a threshold."""
    percent, members = threshold_of(view), counts.members_of(label) or []
    if rule_of(view) != "min_percent_overall":
        return needed(percent, len(members))
    size = sum(len(found) for found in counts.columns.values())
    return max(0, needed(percent, size) - (counts.summed(term) - counts.n(members, term)))


def sort_column(view: dict[str, dict], counts: Counts, design: dict) -> str:
    """The label of the column the terms are sorted by under soc_alpha_pt_descending_in_column:
    the kit's when it decides that sort, else the column of the highest dose (the value P4
    builds, `decisions.fit_slots`)."""
    value = view.get("tfl.ae.socpt.sort") or {}
    if value.get("rule") == "soc_alpha_pt_descending_in_column":
        return value["column"]
    return counts.of_arm[designs.dose_order(design)[-1]]


# ---- the study as it stands ----------------------------------------------------------------


@dataclass
class _Now:
    counts: Counts
    by_id: dict[str, Subject]
    tables: dict[str, list[dict]]


def _now(p: probes.Planter) -> _Now:
    from specfirst.gen import sdtm

    subjects.assign_identifiers(p.ctx.design, p.people)
    tables = sdtm.build(p.ctx.design, p.people, probes._REFERENCE_DOMAINS)
    return _Now(counts_of(tables, p.view(FAMILY), p.ctx.design),
                {subject.usubjid: subject for subject in p.people}, tables)


def _reserved(p: probes.Planter) -> dict[str, set]:
    """The organ classes and terms the recipes of this module have taken in this dataset."""
    found = p.__dict__.setdefault("socpt_reserved", {"classes": set(), "terms": set()})
    return found


def _free_terms(p: probes.Planter) -> dict[str, list[str]]:
    """organ class -> its terms A to Z, for the classes and terms no recipe has taken."""
    reserved = _reserved(p)
    found: dict[str, list[str]] = {}
    for row in p.ctx.dictionary:
        if row["soc"] not in reserved["classes"] and \
                (row["soc"], row["pt"]) not in reserved["terms"]:
            found.setdefault(row["soc"], []).append(row["pt"])
    return {name: sorted(terms) for name, terms in sorted(found.items())}


_PROBES = ("term_at_display_threshold", "term_frequency_order_not_alphabetical",
           "term_order_differs_between_columns", "terms_with_equal_frequency",
           "soc_frequency_order_not_alphabetical")


def _ae_blind() -> set[str]:
    """The probes whose subjects may be given an event: these, and those of the families
    whose tables read no adverse event (demographics, vital signs). Those families add
    subjects to a column (60 for a p-value below its display limit), so that without
    theirs a column may not have the subjects a threshold needs."""
    from specfirst.gen import plant_demog, plant_vitals

    return set(_PROBES) | {name.split("@")[0] for module in (plant_demog, plant_vitals)
                           for name in module.RECIPES}


def _changeable(subject: Subject, blind: set[str]) -> bool:
    """A subject of the base process or of the probes `blind` (`_ae_blind`), dosed for at
    least four days."""
    return (not subject.probes or set(subject.probes) <= blind) and \
        subject.first_dose is not None and subject.last_dose is not None and \
        subject.death is None and (subject.last_dose - subject.first_dose).days >= 3


def _spared_label(p: probes.Planter, now: _Now) -> str | None:
    return now.counts.of_arm.get(p.parameters.spared_arm)


def _takers(p: probes.Planter, now: _Now, label: str, term: Term) -> list[Subject]:
    """The members of a column who may be given an event of the term, in the order of their
    identifiers. In the column of the arm of the count probes only those whom the adverse
    event summary counts already."""
    members = now.counts.members_of(label) or []
    allowed = set(members)
    if label == _spared_label(p, now):
        allowed &= set(probes.spared_column(
            now.tables, p.values, p.parameters.spared_arm,
            version=probes.catalog_number(p.ctx.design)).with_any_event)
    blind = _ae_blind()
    return [now.by_id[member] for member in sorted(allowed)
            if term not in now.counts.terms.get(member, ())
            and _changeable(now.by_id[member], blind)]


def _give(p: probes.Planter, subject: Subject, term: Term) -> None:
    """A mild event of the term two days after the first dose: emergent under every rule."""
    start = subject.first_dose + 2 * DAY
    p.event(subject, start, start + DAY, term=term[1])


def _raise_to(p: probes.Planter, probe: str, now: _Now, label: str, term: Term, count: int,
              changed: dict[str, list[str]]) -> None:
    """Give events of the term to members of a column until it counts `count` subjects."""
    lacking = count - now.counts.n(now.counts.members_of(label) or [], term)
    if lacking <= 0:
        return
    takers = p.rng.child(probe, "takers", label, *term).shuffled(_takers(p, now, label, term))
    if len(takers) < lacking:
        raise RuntimeError(f"probe {probe}: column {label!r} has {len(takers)} subjects who can "
                           f"be given {term[1]}, {lacking} are needed")
    for subject in takers[:lacking]:
        _give(p, subject, term)
        changed.setdefault(subject.key, []).append(term[1])


def _planted(probe: str, changed: dict[str, list[str]], added: list[str],
             detail: dict, view: dict[str, dict]) -> probes.Planted:
    keys = sorted(set(changed) | set(added))
    return probes.Planted(probe, "planted", keys, {**detail, "decisions": view},
                          per_key={key: {"terms_added": sorted(changed.get(key, [])),
                                         "added": key in added} for key in keys})


# ---- the recipes ---------------------------------------------------------------------------


def _at_threshold(p: probes.Planter) -> probes.Planted:
    """One term at the threshold in the column of the highest dose, one a subject below it.

    The column is made a size at which the threshold is a count (12.5 percent of a
    multiple of 8, 6.25 percent of a multiple of 16) by subjects without events; the
    threshold is the kit's, or the first one a study may state when the kit has none.
    Both terms stay below the threshold in every other column, so that only the first is
    shown under the threshold and both without it. The first is then below the threshold
    over all treatment columns together as well: it is also catalog@4's third term, which
    min_percent_any_arm shows and min_percent_overall does not (test_gen_socpt_v4).
    """
    from specfirst.gen import decisions

    probe = "term_at_display_threshold"
    view = p.view(FAMILY)
    percent = threshold_of(view) or float(decisions.SOCPT_PERCENT[0])
    share = Fraction(str(percent)) / 100
    arm = designs.dose_order(p.ctx.design)[-1]
    now = _now(p)
    label = now.counts.of_arm[arm]
    size = len(now.counts.columns[label])
    # A size at which the threshold is a count and a percentage can lie at a rounding half
    # at the table's decimals (the part of statistic_at_rounding_half for this table).
    halves = probes.half_sizes(view["tfl.percent.format"]["decimals"])
    target = size
    while (target * share).denominator != 1 or target * share < 2 or target % halves:
        target += 1
    added = [p.fresh(probe, number, arm=arm).key for number in range(1, target - size + 1)]
    p.__dict__["socpt_padded"] = label
    now = _now(p)
    if len(now.counts.columns[label]) != target:
        raise RuntimeError(f"probe {probe}: column {label!r} has "
                           f"{len(now.counts.columns[label])} subjects, not {target}")
    count = int(target * share)
    others = {other: members for other, members in now.counts.columns.items() if other != label}

    def fits(term: Term, wanted: int) -> bool:
        return now.counts.n(now.counts.columns[label], term) <= wanted and all(
            Fraction(now.counts.n(members, term), len(members)) < share
            for members in others.values() if members)

    candidates = sorted((now.counts.n(now.counts.columns[label], (organ_class, name)),
                         organ_class, name)
                        for organ_class, names in _free_terms(p).items() for name in names)
    at = next(((c, n) for _, c, n in candidates if fits((c, n), count)), None)
    below = next(((c, n) for _, c, n in candidates
                  if (c, n) != at and fits((c, n), count - 1)), None)
    if at is None or below is None:
        raise RuntimeError(f"probe {probe}: no two terms fit the threshold in {label!r}")
    _reserved(p)["terms"].update({at, below})
    changed: dict[str, list[str]] = {}
    _raise_to(p, probe, now, label, at, count, changed)
    now = _now(p)
    _raise_to(p, probe, now, label, below, count - 1, changed)
    return _planted(probe, changed, added, {
        "column": label, "subjects": target, "percent": percent,
        "at": list(at), "below": list(below), "count_at": count, "count_below": count - 1,
        "threshold_of_the_kit": threshold_of(view) is not None}, view)


def _order_not_alphabetical(p: probes.Planter) -> probes.Planted:
    """Two terms of one organ class, the later one A to Z more frequent: in the column of
    the highest dose, in the column the kit sorts by, in the total column and over the
    treatment columns; both at the kit's threshold in the column of the highest dose."""
    probe = "term_frequency_order_not_alphabetical"
    view = p.view(FAMILY)
    percent = threshold_of(view)
    now = _now(p)
    label = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
    measures = _measures(now.counts, [label, sort_column(view, now.counts, p.ctx.design)])
    best = None
    for organ_class, names in _free_terms(p).items():
        for first, second in combinations(names, 2):
            a, b = (organ_class, first), (organ_class, second)
            a_need = max(0, shown_at(view, now.counts, label, a)
                         - now.counts.n(now.counts.columns[label], a))
            b_need = max([0, shown_at(view, now.counts, label, b)
                          - now.counts.n(now.counts.columns[label], b)]
                         + [measure(a) + a_need - measure(b) + 1 for measure in measures])
            room_a = len(_takers(p, now, label, a))
            room_b = len(_takers(p, now, label, b))
            if a_need <= room_a and b_need <= room_b:
                key = (a_need + b_need, organ_class, first, second)
                best = min(best, key) if best else key
    if best is None:
        raise RuntimeError(f"probe {probe}: no two terms of one organ class can be ordered")
    _, organ_class, first, second = best
    a, b = (organ_class, first), (organ_class, second)
    _reserved(p)["classes"].add(organ_class)
    changed: dict[str, list[str]] = {}
    target_a = max(now.counts.n(now.counts.columns[label], a),
                   shown_at(view, now.counts, label, a))
    _raise_to(p, probe, now, label, a, target_a, changed)
    now = _now(p)
    lacking = max([0] + [measure(a) - measure(b) + 1
                         for measure in _measures(now.counts, [label, sort_column(
                             view, now.counts, p.ctx.design)])])
    target_b = max(now.counts.n(now.counts.columns[label], b) + lacking,
                   shown_at(view, now.counts, label, b))
    _raise_to(p, probe, now, label, b, target_b, changed)
    return _planted(probe, changed, [], {
        "organ_class": organ_class, "terms": [first, second], "column": label,
        "sort_column": sort_column(view, now.counts, p.ctx.design), "percent": percent}, view)


def _measures(counts: Counts, labels: list[str]) -> list[Callable[[Term], int]]:
    """The counts by which a term is compared: in each named column that exists, and over
    the treatment columns."""
    found: list[Callable[[Term], int]] = [counts.summed]
    for label in dict.fromkeys(labels):
        members = counts.members_of(label)
        if members is not None:
            found.append(lambda term, members=members: counts.n(members, term))
    return found


def _order_differs(p: probes.Planter) -> probes.Planted:
    """Two terms of one organ class: the one more frequent over the treatment columns is
    the less frequent one in the column the terms are sorted by.

    The other term gets its events in a column outside the sort column: another active
    arm, or else the column of the arm of the count probes (only subjects it counts
    already). When the sort column is a total of every arm, the two orders are one; the
    probe is planted as far as it goes and says so.
    """
    probe = "term_order_differs_between_columns"
    view = p.view(FAMILY)
    percent = threshold_of(view)
    now = _now(p)
    high = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
    column = sort_column(view, now.counts, p.ctx.design)
    inside = set(now.counts.members_of(column) or [])
    outside = [label for label, members in now.counts.columns.items()
               if label != column and not set(members) & inside]
    spared = _spared_label(p, now)
    outside.sort(key=lambda label: (label == spared, label))
    # The sort column's events go to the column of the highest dose (in it, or in the total).
    target_label = column if column != TOTAL else high
    best = None
    for organ_class, names in _free_terms(p).items():
        for first, second in combinations(names, 2):
            for x_name, y_name in ((first, second), (second, first)):
                x, y = (organ_class, x_name), (organ_class, y_name)
                for other in outside:
                    plan = _differs_plan(p, now, view, column, target_label, other, x, y)
                    if plan is not None:
                        key = (plan[0] + plan[1], organ_class, x_name, y_name, other)
                        best = min(best, key) if best else key
    changed: dict[str, list[str]] = {}
    if best is None:
        return _planted(probe, changed, [], {
            "sort_column": column, "separable": False,
            "reason": "the sort column pools every treatment column, or no column outside it "
                      "can take events"}, view)
    _, organ_class, x_name, y_name, other = best
    x, y = (organ_class, x_name), (organ_class, y_name)
    _reserved(p)["classes"].add(organ_class)
    target_members = now.counts.members_of(target_label) or []
    y_need, _ = _differs_plan(p, now, view, column, target_label, other, x, y)
    _raise_to(p, probe, now, target_label, y, now.counts.n(target_members, y) + y_need, changed)
    now = _now(p)
    _, x_need = _differs_plan(p, now, view, column, target_label, other, x, y, room=False)
    _raise_to(p, probe, now, other, x,
              now.counts.n(now.counts.columns[other], x) + x_need, changed)
    return _planted(probe, changed, [], {
        "organ_class": organ_class, "more_over_columns": x_name, "more_in_column": y_name,
        "sort_column": column, "other_column": other, "percent": percent,
        "separable": True}, view)


def _differs_plan(p: probes.Planter, now: _Now, view: dict[str, dict], column: str,
                  target_label: str, other: str, x: Term, y: Term,
                  room: bool = True) -> tuple[int, int] | None:
    """How many events of y (in the target column) and of x (in the other column) make y
    the more frequent in the sort column and x over the treatment columns; None when the
    columns cannot take them."""
    counts = now.counts
    in_column = counts.members_of(column) or []
    target_members = counts.members_of(target_label) or []
    other_members = counts.columns[other]
    y_need = max(0, counts.n(in_column, x) - counts.n(in_column, y) + 1,
                 shown_at(view, counts, target_label, y) - counts.n(target_members, y))
    x_need = max(0, counts.summed(y) + y_need - counts.summed(x) + 1,
                 shown_at(view, counts, other, x) - counts.n(other_members, x))
    if room and (len(_takers(p, now, target_label, y)) < y_need
                 or len(_takers(p, now, other, x)) < x_need):
        return None
    return y_need, x_need


def _equal_goals(view: dict[str, dict], counts: Counts, high: str, u: Term,
                 v: Term) -> dict[str, int]:
    """The count of each of two terms in each treatment column that makes them equal: the
    larger of the two, and in the column of the highest dose at least one subject and what
    shows them under the kit's threshold (`shown_at`, with the other columns at their
    goals)."""
    goals = {label: max(counts.n(members, u), counts.n(members, v))
             for label, members in counts.columns.items()}
    percent = threshold_of(view)
    if rule_of(view) == "min_percent_overall":
        size = sum(len(members) for members in counts.columns.values())
        floor = needed(percent, size) - sum(goal for label, goal in goals.items()
                                            if label != high)
    else:
        floor = needed(percent, len(counts.columns[high]))
    goals[high] = max(goals[high], floor, 1)
    return goals


def _equal_frequency(p: probes.Planter) -> probes.Planted:
    """Two terms of one organ class with the same count in every treatment column, at the
    kit's threshold (and in one subject at least) in the column of the highest dose: the
    sorts by frequency fall back on A to Z. In the column of the arm of the count probes
    the term behind is given events
    only by subjects the adverse event summary counts already (`_takers`): a mild,
    unrelated event changes none of its rows for them."""
    probe = "terms_with_equal_frequency"
    view = p.view(FAMILY)
    percent = threshold_of(view)
    now = _now(p)
    high = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
    best = None
    for organ_class, names in _free_terms(p).items():
        for first, second in combinations(names, 2):
            u, v = (organ_class, first), (organ_class, second)
            cost, feasible = 0, True
            goals = _equal_goals(view, now.counts, high, u, v)
            for label, members in now.counts.columns.items():
                one, two = now.counts.n(members, u), now.counts.n(members, v)
                goal = goals[label]
                if goal - one > len(_takers(p, now, label, u)) or \
                        goal - two > len(_takers(p, now, label, v)):
                    feasible = False
                    break
                cost += 2 * goal - one - two
            if feasible:
                key = (cost, organ_class, first, second)
                best = min(best, key) if best else key
    if best is None:
        raise RuntimeError(f"probe {probe}: no two terms of one organ class can be made equal")
    _, organ_class, first, second = best
    u, v = (organ_class, first), (organ_class, second)
    _reserved(p)["classes"].add(organ_class)
    changed: dict[str, list[str]] = {}
    goals = _equal_goals(view, now.counts, high, u, v)
    for label in list(now.counts.columns):
        goal = goals[label]
        _raise_to(p, probe, now, label, u, goal, changed)
        now = _now(p)
        _raise_to(p, probe, now, label, v, goal, changed)
        now = _now(p)
    return _planted(probe, changed, [], {
        "organ_class": organ_class, "terms": [first, second], "column": high,
        "percent": percent}, view)


def _class_order(p: probes.Planter) -> probes.Planted:
    """Two organ classes, the later one A to Z more frequent over the treatment columns,
    each with a term at the kit's threshold in the column of the highest dose."""
    probe = "soc_frequency_order_not_alphabetical"
    view = p.view(FAMILY)
    percent = threshold_of(view)
    now = _now(p)
    label = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
    members = now.counts.columns[label]
    free = _free_terms(p)
    best = None
    for first, second in combinations(sorted(free), 2):
        shown_cost = []
        for organ_class in (first, second):
            costs = [(max(0, shown_at(view, now.counts, label, (organ_class, name))
                          - now.counts.n(members, (organ_class, name))), name)
                     for name in free[organ_class]]
            shown_cost.append(min(costs))
        (a_cost, a_term), (b_cost, b_term) = shown_cost
        gap = now.counts.summed_class(first) - now.counts.summed_class(second) + 1
        # Events of b_term given to members without any event of the class raise its count.
        takers = {subject.usubjid for subject in _takers(p, now, label, (second, b_term))}
        without = [member for member in members
                   if member in takers and now.counts.n_class([member], second) == 0]
        extra = max(0, gap)
        if extra <= len(without) and a_cost <= len(_takers(p, now, label, (first, a_term))):
            key = (a_cost + max(b_cost, extra), first, second, a_term, b_term)
            best = min(best, key) if best else key
    if best is None:
        raise RuntimeError(f"probe {probe}: no two organ classes can be ordered")
    _, first, second, a_term, b_term = best
    _reserved(p)["classes"].update({first, second})
    changed: dict[str, list[str]] = {}
    _raise_to(p, probe, now, label, (first, a_term),
              shown_at(view, now.counts, label, (first, a_term)), changed)
    now = _now(p)
    gap = now.counts.summed_class(first) - now.counts.summed_class(second) + 1
    fresh = [subject for subject in _takers(p, now, label, (second, b_term))
             if now.counts.n_class([subject.usubjid], second) == 0]
    for subject in p.rng.child(probe, "class").shuffled(fresh)[:max(0, gap)]:
        _give(p, subject, (second, b_term))
        changed.setdefault(subject.key, []).append(b_term)
    now = _now(p)
    _raise_to(p, probe, now, label, (second, b_term),
              shown_at(view, now.counts, label, (second, b_term)), changed)
    return _planted(probe, changed, [], {
        "organ_classes": [first, second], "shown_terms": [a_term, b_term], "column": label,
        "percent": percent}, view)


def _rounding_half(p: probes.Planter) -> probes.Planted:
    """The part of statistic_at_rounding_half for this table: a term whose percentage in the
    column of the highest dose lies exactly at a rounding half at the table's decimals,
    shown under the kit's threshold, so that the two rounding rules print it apart.

    The column is made a multiple of `probes.half_sizes` by subjects without events,
    unless the probe of the threshold made it one already.
    """
    probe = "statistic_at_rounding_half"
    view = p.view(FAMILY)
    decimals = view["tfl.percent.format"]["decimals"]
    percent = threshold_of(view)
    arm = designs.dose_order(p.ctx.design)[-1]
    now = _now(p)
    label = now.counts.of_arm[arm]
    size = len(now.counts.columns[label])
    step = probes.half_sizes(decimals)
    added = []
    if size % step:
        if p.__dict__.get("socpt_padded") == label:
            raise RuntimeError(f"probe {probe}: column {label!r} was padded to {size}, not a "
                               f"multiple of {step}")
        added = [p.fresh(f"{probe}-socpt", number, arm=arm).key
                 for number in range(1, (-size) % step + 1)]
        now = _now(p)
        size = len(now.counts.columns[label])
    members = now.counts.columns[label]
    best = None
    for organ_class, names in _free_terms(p).items():
        for name in names:
            term = (organ_class, name)
            have = now.counts.n(members, term)
            floor = max(1, shown_at(view, now.counts, label, term))
            goal = next((count for count in range(max(have, floor), size + 1)
                         if probes.is_rounding_half(count, size, decimals)), None)
            if goal is not None and goal - have <= len(_takers(p, now, label, term)):
                key = (goal - have, organ_class, name)
                best = min(best, key) if best else key
    if best is None:
        raise RuntimeError(f"probe {probe}: no term of {label!r} can reach a rounding half")
    _, organ_class, name = best
    term = (organ_class, name)
    _reserved(p)["terms"].add(term)
    floor = max(1, shown_at(view, now.counts, label, term))
    goal = next(count for count in range(max(now.counts.n(members, term), floor), size + 1)
                if probes.is_rounding_half(count, size, decimals))
    changed: dict[str, list[str]] = {}
    _raise_to(p, probe, now, label, term, goal, changed)
    return _planted(probe, changed, added, {
        "family": FAMILY, "column": label, "subjects": size, "term": list(term),
        "count": goal, "decimals": decimals, "percent": percent}, view)


def _zero_count(p: probes.Planter) -> probes.Planted:
    """The part of category_with_zero_count for this table: a term shown under the kit's
    threshold (in the column of the highest dose) with no subject in another treatment
    column, the column of the arm of the count probes first, so that a count of zero
    prints with or without its percentage (tfl.percent.format)."""
    probe = "category_with_zero_count"
    view = p.view(FAMILY)
    percent = threshold_of(view)
    now = _now(p)
    label = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
    members = now.counts.columns[label]
    spared = _spared_label(p, now)
    others = sorted((other for other in now.counts.columns if other != label),
                    key=lambda other: (other != spared, other))
    best = None
    for organ_class, names in _free_terms(p).items():
        for name in names:
            term = (organ_class, name)
            empty = [other for other in others
                     if now.counts.n(now.counts.columns[other], term) == 0]
            goal = max(1, shown_at(view, now.counts, label, term))
            lacking = goal - now.counts.n(members, term)
            if empty and lacking <= len(_takers(p, now, label, term)):
                key = (others.index(empty[0]), max(0, lacking), organ_class, name)
                best = min(best, key) if best else key
    if best is None:
        raise errors.PlantLimit(f"probe {probe}: no term can be shown with a column of zero")
    zero_at, _, organ_class, name = best
    term = (organ_class, name)
    _reserved(p)["terms"].add(term)
    changed: dict[str, list[str]] = {}
    _raise_to(p, probe, now, label, term, max(1, shown_at(view, now.counts, label, term)),
              changed)
    return _planted(probe, changed, [], {
        "family": FAMILY, "column": label, "term": list(term), "zero_column": others[zero_at],
        "percent": percent}, view)


RECIPES: dict[str, Callable] = {
    "term_at_display_threshold": _at_threshold,
    "statistic_at_rounding_half@tfl-ae-soc-pt": _rounding_half,
    "category_with_zero_count@tfl-ae-soc-pt": _zero_count,
    "term_frequency_order_not_alphabetical": _order_not_alphabetical,
    "term_order_differs_between_columns": _order_differs,
    "terms_with_equal_frequency": _equal_frequency,
    "soc_frequency_order_not_alphabetical": _class_order,
}


# ---- the checks ----------------------------------------------------------------------------


def _find_at_threshold(record: dict, data, design: dict) -> list[str]:
    detail = record["detail"]
    counts = _counts_with(record, data, design)
    if isinstance(counts, str):
        return [counts]
    members = counts.columns.get(detail["column"])
    if members is None or len(members) != detail["subjects"]:
        return [f"column {detail['column']!r} has {len(members or [])} subjects, the log says "
                f"{detail['subjects']}"]
    share = Fraction(str(detail["percent"])) / 100
    problems = []
    for key, wanted in (("at", detail["count_at"]), ("below", detail["count_below"])):
        term = tuple(detail[key])
        found = counts.n(members, term)
        if found != wanted:
            problems.append(f"{term[1]}: {found} subjects in {detail['column']!r}, not {wanted}")
        for label, others in counts.columns.items():
            if label != detail["column"] and others and \
                    Fraction(counts.n(others, term), len(others)) >= share:
                problems.append(f"{term[1]} reaches the threshold in {label!r} too")
    if not problems and Fraction(detail["count_at"], len(members)) != share:
        problems.append(f"{detail['count_at']} of {len(members)} is not {detail['percent']} "
                        "percent")
    return problems


def _counts_with(record: dict, data, design: dict) -> Counts | str:
    try:
        return counts_of(data.tables, record["detail"]["decisions"], design)
    except (RuntimeError, ValueError, KeyError) as error:
        return f"the counts of the table cannot be calculated: {error}"


def _shown(counts: Counts, term: Term, detail: dict) -> bool:
    """Whether the kit's threshold (the decisions of the probe's line) shows the term."""
    percent = detail["percent"]
    if percent is None:
        return True
    share = Fraction(str(percent)) / 100
    if rule_of(detail["decisions"]) == "min_percent_overall":
        size = sum(len(members) for members in counts.columns.values())
        return bool(size) and Fraction(counts.summed(term), size) >= share
    return any(members and Fraction(counts.n(members, term), len(members)) >= share
               for members in counts.columns.values())


def _find_order_not_alphabetical(record: dict, data, design: dict) -> list[str]:
    detail = record["detail"]
    counts = _counts_with(record, data, design)
    if isinstance(counts, str):
        return [counts]
    a, b = ((detail["organ_class"], name) for name in detail["terms"])
    if not a[1] < b[1]:
        return ["the terms are not logged in their order A to Z"]
    problems = [f"{b[1]} is not more frequent than {a[1]} by one of the counts"
                for measure in _measures(counts, [detail["column"], detail["sort_column"]])
                if measure(b) <= measure(a)][:1]
    problems += [f"{term[1]} is below the threshold in every column"
                 for term in (a, b) if not _shown(counts, term, detail)]
    return problems


def _find_order_differs(record: dict, data, design: dict) -> list[str]:
    detail = record["detail"]
    if not detail.get("separable"):
        return [] if record["subjects"] == [] else ["a probe without terms names subjects"]
    counts = _counts_with(record, data, design)
    if isinstance(counts, str):
        return [counts]
    x = (detail["organ_class"], detail["more_over_columns"])
    y = (detail["organ_class"], detail["more_in_column"])
    column = counts.members_of(detail["sort_column"])
    if column is None:
        return [f"no column {detail['sort_column']!r}"]
    problems = []
    if counts.n(column, y) <= counts.n(column, x):
        problems.append(f"{y[1]} is not more frequent than {x[1]} in {detail['sort_column']!r}")
    if counts.summed(x) <= counts.summed(y):
        problems.append(f"{x[1]} is not more frequent than {y[1]} over the treatment columns")
    problems += [f"{term[1]} is below the threshold in every column"
                 for term in (x, y) if not _shown(counts, term, detail)]
    return problems


def _find_equal_frequency(record: dict, data, design: dict) -> list[str]:
    detail = record["detail"]
    counts = _counts_with(record, data, design)
    if isinstance(counts, str):
        return [counts]
    u, v = ((detail["organ_class"], name) for name in detail["terms"])
    problems = [f"column {label!r}: {counts.n(members, u)} and {counts.n(members, v)} subjects"
                for label, members in counts.columns.items()
                if counts.n(members, u) != counts.n(members, v)]
    problems += [f"{term[1]} is below the threshold in every column"
                 for term in (u, v) if not _shown(counts, term, detail)]
    if not problems and counts.summed(u) == 0:
        problems.append("neither term occurs")
    return problems


def _find_class_order(record: dict, data, design: dict) -> list[str]:
    detail = record["detail"]
    counts = _counts_with(record, data, design)
    if isinstance(counts, str):
        return [counts]
    first, second = detail["organ_classes"]
    problems = []
    if not first < second:
        problems.append("the organ classes are not logged in their order A to Z")
    if counts.summed_class(second) <= counts.summed_class(first):
        problems.append(f"{second} is not more frequent than {first} over the treatment "
                        "columns")
    for organ_class, name in zip((first, second), detail["shown_terms"], strict=True):
        if not _shown(counts, (organ_class, name), detail):
            problems.append(f"{organ_class}: {name} is below the threshold in every column")
    return problems


def _find_rounding_half(record: dict, data, design: dict) -> list[str]:
    detail = record["detail"]
    counts = _counts_with(record, data, design)
    if isinstance(counts, str):
        return [counts]
    members = counts.columns.get(detail["column"]) or []
    term = tuple(detail["term"])
    found = counts.n(members, term)
    if len(members) != detail["subjects"] or found != detail["count"]:
        return [f"{term[1]}: {found} of {len(members)} subjects in {detail['column']!r}, the "
                f"log says {detail['count']} of {detail['subjects']}"]
    if not probes.is_rounding_half(found, len(members), detail["decimals"]):
        return [f"{found} of {len(members)} is not at a rounding half at "
                f"{detail['decimals']} decimals"]
    return [] if _shown(counts, term, detail) else \
        [f"{term[1]} is below the threshold in every column"]


def _find_zero_count(record: dict, data, design: dict) -> list[str]:
    detail = record["detail"]
    counts = _counts_with(record, data, design)
    if isinstance(counts, str):
        return [counts]
    term = tuple(detail["term"])
    zero = counts.columns.get(detail["zero_column"])
    if zero is None:
        return [f"no column {detail['zero_column']!r}"]
    problems = [f"{term[1]}: {counts.n(zero, term)} subjects in {detail['zero_column']!r}"
                ] if counts.n(zero, term) else []
    if not _shown(counts, term, detail) or counts.summed(term) == 0:
        problems.append(f"{term[1]} is not shown")
    return problems


FINDERS: dict[str, Callable] = {
    "term_at_display_threshold": _find_at_threshold,
    "statistic_at_rounding_half@tfl-ae-soc-pt": _find_rounding_half,
    "category_with_zero_count@tfl-ae-soc-pt": _find_zero_count,
    "term_frequency_order_not_alphabetical": _find_order_not_alphabetical,
    "term_order_differs_between_columns": _find_order_differs,
    "terms_with_equal_frequency": _find_equal_frequency,
    "soc_frequency_order_not_alphabetical": _find_class_order,
}
