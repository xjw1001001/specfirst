"""The hand calculation of the vital signs table by visit (P2).

The reference of a kit of the scope m1 for the family tfl-vitals-by-visit
(docs/decisions/ADR-048.md, decision 5): SDTM rows and the view of the
decision vector in, the texts of the table out, with no part of the machine
in between. The analysis set, the columns and the treatment start and end
dates of a subject come from specfirst.gen.reference (`reference.columns`,
`reference.people`), as for the adverse event summary; the statistics and
their texts from specfirst.gen.reference_demog.

The analysis records, by the words of the entries of mod-bds-visits
(catalog@3), per subject, parameter (PARAMCD, the test code VSTESTCD) and,
under bds.timepoint.handling per_timepoint, time point (VSTPT):

    values        the non-missing results (VSSTRESN) of VS with a full date
    unscheduled   a record whose visit has no planned study day or whose name
                  contains UNSCHED (the fixed rule of bds.unscheduled.use);
                  under `excluded` it is not used for baseline, for an
                  analysis visit or for the end-of-treatment record
    Baseline      the last value before the first dose, on or before the
                  treatment start date, or at the scheduled visit
                  (bds.baseline.rule); the last by date, then a value without
                  a time before those with one, then time, then VSSEQ
    post-baseline as the alternative of bds.baseline.rule says
    analysis visit
                  of a post-baseline record (bds.window.table): its collected
                  visit; the protocol window that holds its study day; or the
                  visit with the nearest target day from study day 2
    analyzed      of the records of one analysis visit, the one
                  bds.window.tiebreak keeps
    End of Treatment
                  the last post-baseline value on or before the treatment end
                  date, or the latest value of the last analysis visit after
                  a number (bds.eot.record)
    change        the value minus the baseline value, after baseline only

The table, as the house standard open-default@3 lays it out
(layout/vitals-by-visit.yaml) and tfl.vs.scope and tfl.vs.layout state it:

    header        (N=n) per column (side by side: in the first column of each
                  treatment, the second empty)
    per parameter and analysis visit of tfl.vs.scope, in the order of its
    lists:
      stacked       "<visit>: observed value", a row without cells, then n,
                    Mean (SD), Median, Min, Max of the values; after it (not
                    at Baseline) "<visit>: change from baseline" and the same
                    rows of the changes
      side by side  "<visit>", a row without cells, then the same four rows,
                    each cell of a treatment as two columns, Observed and
                    Change from baseline (empty at Baseline)

A cell summarizes the values of the members of its column at the parameter
and visit: n counts values, so a subject has one per time point under
per_timepoint. The decimals of a statistic follow tfl.decimals.rule; under
relative_to_data the decimals of the data are the largest among the values
the row summarizes, in all its columns.

Readings where the words leave a choice are marked READING; each is per
recommendation, pending SME review.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from specfirst.compile import versions
from specfirst.gen import reference
from specfirst.gen import reference_demog as demog
from specfirst.gen.reference import CannotCalculate, Date, Person, Table, Tables, Values

BASELINE = "Baseline"
EOT = "End of Treatment"
# The labels of the layout (layout/vitals-by-visit.yaml): the headings of the stacked
# blocks, the columns of a treatment side by side, the statistic rows.
OBSERVED, CHANGE = "observed value", "change from baseline"
WITHIN = ("Observed", "Change from baseline")
STATISTICS = ("n", "Mean (SD)", "Median", "Min, Max")
# The median is the same by every definition of tfl.quantile.definition, which the
# table does not read; summary() asks for one.
MEDIAN_DEFINITION = "r7"


@dataclass(frozen=True)
class Record:
    """A non-missing value of VS with a full date, as the analysis reads it."""

    value: Fraction
    date: Date
    timed: bool
    seconds: int
    seq: int
    visit: str
    number: float | None
    planned_day: int | None
    scheduled: bool
    point: str | None

    def order(self) -> tuple[Date, bool, int, int]:
        """Earlier to later: by date; on a day a value without a time first, then by time;
        the sequence number breaks a remaining tie (bds.baseline.rule and
        bds.window.tiebreak, notes)."""
        return (self.date, self.timed, self.seconds, self.seq)


@dataclass(frozen=True)
class Visit:
    """The analysis visit of a post-baseline record: its label, its target study day and
    its number (AVISITN)."""

    label: str
    target: int | None
    number: float | None


# ---- the records ---------------------------------------------------------------------


# The spellings of UNSCHED both matches of the house's ADVS read from open-default@5:
# the flag _SCHED of the layer for an SDTM without VISITDY and the match behind
# `_VISITDY IS NOT NULL` in the parent spec (ADR-051, decision 3d; SME-134, Recommended,
# pending SME review).
UNSCHEDULED_NAMES = ("UNSCHED", "Unsched", "unsched")


def scheduled(row: dict, version: int | None = None) -> bool:
    """The fixed rule of bds.unscheduled.use: a visit is unscheduled when it has no planned
    study day or its name contains UNSCHED; without the variable VISITDY, by its name.
    From version 5 the name is matched in any of `UNSCHEDULED_NAMES`, in both matches of
    the house's ADVS. `version`: the catalog's (None: the default pair's)."""
    if version is None:
        version = versions.catalog_number(versions.DEFAULT_CATALOG)
    name = row.get("VISIT") or ""
    if "VISITDY" in row and row["VISITDY"] is None:
        return False
    words = UNSCHEDULED_NAMES if version >= 5 else ("UNSCHED",)
    return not any(word in name for word in words)


def _record(row: dict, version: int | None = None) -> Record | None:
    value = demog.number(row.get("VSSTRESN"))
    date = reference.full_date(row.get("VSDTC"))
    if value is None or date is None:
        # READING: a value without a full date has no place in the order of the values
        # and no study day: it is neither baseline nor post-baseline.
        return None
    text = str(row["VSDTC"])
    return Record(value=value, date=date, timed=text[10:11] == "T",
                  seconds=reference.seconds_of(text), seq=row["VSSEQ"],
                  visit=row.get("VISIT") or "", number=row.get("VISITNUM"),
                  planned_day=row.get("VISITDY"), scheduled=scheduled(row, version),
                  point=row.get("VSTPT") or None)


def refused(rows: list[dict], values: Values) -> str | None:
    """Why bds.timepoint.handling does not build the analysis data set on these rows of VS,
    or None: two time points or two positions of a parameter in a visit (one_per_visit),
    two positions of a parameter and time point in a visit (per_timepoint). A record
    without a time point or a position adds none."""
    rule = values["bds.timepoint.handling"]["rule"]
    if rule not in ("one_per_visit", "per_timepoint"):
        raise CannotCalculate(f"bds.timepoint.handling: {rule}")
    found: dict[tuple, dict[str, set]] = {}
    for row in rows:
        # READING: a visit is its number (VISITNUM), the key of a visit in SDTM.
        key = (row["USUBJID"], row["VSTESTCD"], row.get("VISITNUM"))
        if rule == "per_timepoint":
            key += (row.get("VSTPT") or None,)
        seen = found.setdefault(key, {"VSTPT": set(), "VSPOS": set()})
        for name in seen:
            if row.get(name):
                seen[name].add(row[name])
    for key, seen in sorted(found.items(), key=lambda item: str(item[0])):
        names = ["VSPOS"] if rule == "per_timepoint" else ["VSTPT", "VSPOS"]
        for name in names:
            if len(seen[name]) > 1:
                return (f"bds.timepoint.handling {rule}: {key[0]} has {len(seen[name])} "
                        f"values of {name} for {key[1]} in visit {key[2]}")
    return None


def _study_day(date: Date, origin: Date | None) -> int | None:
    """The study day of a date (date.studyday.origin): no day 0."""
    if origin is None:
        return None
    days = (date - origin).days
    return days + 1 if days >= 0 else days


def _origin(person: Person, dm: dict, values: Values) -> Date | None:
    # READING: the study days of the windows and of the target days are those of
    # date.studyday.origin; bds.window.table does not name another origin.
    rule = values["date.studyday.origin"]["rule"]
    if rule == "treatment_start":
        return person.start
    if rule == "dm_rfstdtc":
        return reference.full_date(dm.get("RFSTDTC"))
    raise CannotCalculate(f"date.studyday.origin: {rule}")


def _dose_timed(person: Person) -> bool:
    # READING (as specfirst.gen.reference reads ae.teae.start): the time of the first dose
    # counts as collected when it is after 00:00.
    return person.start is not None and person.start_time > 0


def _at_or_after_dose(record: Record, person: Person) -> bool:
    """On the treatment start date, timed, with a timed first dose, and not earlier."""
    return (record.date == person.start and record.timed and _dose_timed(person)
            and record.seconds >= person.start_time)


def _before(record: Record, person: Person, rule: dict) -> bool:
    """Whether a record may be baseline by bds.baseline.rule (before its eligibility)."""
    if rule["rule"] == "scheduled_baseline_visit":
        return record.visit == rule["visit"]
    if person.start is None:
        return False
    if rule["rule"] == "last_before_first_dose":
        return record.date < person.start or (record.date == person.start
                                              and not _at_or_after_dose(record, person))
    if rule["rule"] == "last_on_or_before_first_dose_date":
        return record.date <= person.start
    raise CannotCalculate(f"bds.baseline.rule: {rule['rule']}")


def _post(record: Record, person: Person, rule: dict) -> bool:
    """Whether a record is post-baseline by bds.baseline.rule."""
    if person.start is None:
        return False
    if record.date > person.start:
        return True
    if rule["rule"] == "last_before_first_dose":
        return _at_or_after_dose(record, person)
    if rule["rule"] == "last_on_or_before_first_dose_date":
        return False
    if rule["rule"] == "scheduled_baseline_visit":
        return record.visit != rule["visit"] and _at_or_after_dose(record, person)
    raise CannotCalculate(f"bds.baseline.rule: {rule['rule']}")


def _analysis_visit(record: Record, day: int | None, table: dict) -> Visit | None:
    """The analysis visit of a post-baseline record (bds.window.table)."""
    if table["rule"] == "nominal_visit":
        # "A record of an unscheduled visit has no analysis visit." READING: AVISITN is the
        # visit number (VISITNUM).
        if not record.scheduled:
            return None
        return Visit(record.visit, record.planned_day, record.number)
    return window(day, table)


def window(day: int | None, table: dict) -> Visit | None:
    """The analysis visit of a post-baseline study day under study day windows
    (bds.window.table protocol_windows or midpoint_windows), from the words of the entry:
    both limits of a protocol window belong to it; the nearest target day from study day
    2, the earlier visit on a tie."""
    if day is None:
        return None
    # READING: under study day windows AVISITN is the target day of the window: the
    # entries give a window no other number.
    if table["rule"] == "protocol_windows":
        for window in table["windows"]:
            if window["low"] <= day <= window["high"]:
                return Visit(window["visit"], window["target"], window["target"])
        return None
    if table["rule"] == "midpoint_windows":
        if day < 2:
            return None
        nearest = min(table["visits"], key=lambda visit: (abs(day - visit["target"]),
                                                          visit["target"]))
        return Visit(nearest["visit"], nearest["target"], nearest["target"])
    raise CannotCalculate(f"bds.window.table: {table['rule']}")


def _kept(found: list[tuple[Record, int | None]], target: int | None, rule: str) -> Record:
    """The record bds.window.tiebreak analyzes of the records of one analysis visit."""
    def distance(item: tuple[Record, int | None]) -> tuple[int, int]:
        # READING: a record without a study day (no origin) is farther than every record
        # with one.
        day = item[1]
        return (1, 0) if day is None or target is None else (0, abs(day - target))

    if rule == "closest_then_earlier":
        return min(found, key=lambda item: (distance(item), item[0].order()))[0]
    if rule == "closest_then_later":
        nearest = min(distance(item) for item in found)
        return max((item for item in found if distance(item) == nearest),
                   key=lambda item: item[0].order())[0]
    if rule == "last_record":
        return max(found, key=lambda item: item[0].order())[0]
    raise CannotCalculate(f"bds.window.tiebreak: {rule}")


def _eot(post: list[tuple[Record, int | None, Visit | None]], person: Person,
         rule: dict) -> Record | None:
    """The record End of Treatment repeats (bds.eot.record), of the post-baseline records
    that may be used."""
    if rule["rule"] == "none":
        return None
    if rule["rule"] == "last_on_treatment_value":
        # READING: "post-baseline value" whatever its analysis visit: a value outside
        # every window counts; an unscheduled one only where unscheduled records are used.
        found = [record for record, _, _ in post
                 if person.end is None or record.date <= person.end]
        return max(found, key=Record.order, default=None)
    if rule["rule"] == "last_analysis_visit":
        later = [(visit.number, record) for record, _, visit in post
                 if visit is not None and visit.number is not None
                 and visit.number > rule["after"]]
        if not later:
            return None
        last = max(number for number, _ in later)
        return max((record for number, record in later if number == last), key=Record.order)
    raise CannotCalculate(f"bds.eot.record: {rule['rule']}")


def analysis_records(person: Person, dm: dict, rows: list[dict], values: Values,
                     version: int | None = None
                     ) -> list[tuple[str, Fraction, Fraction | None]]:
    """The analyzed records of one subject and one parameter: (analysis visit, value,
    change from baseline or None), Baseline and End of Treatment among them.
    `version`: the catalog's (None: the default pair's)."""
    rule = values["bds.baseline.rule"]
    use = values["bds.unscheduled.use"]["rule"]
    if use not in ("compete", "excluded"):
        raise CannotCalculate(f"bds.unscheduled.use: {use}")
    by_point = values["bds.timepoint.handling"]["rule"] == "per_timepoint"
    origin = _origin(person, dm, values)
    found = [record for row in rows if (record := _record(row, version)) is not None
             and (record.scheduled or use == "compete")]
    made = []
    for point in sorted({record.point if by_point else None for record in found},
                        key=lambda point: (point is not None, point or "")):
        own = [record for record in found if not by_point or record.point == point]
        base = max((record for record in own if _before(record, person, rule)),
                   key=Record.order, default=None)

        def change(record: Record, base: Record | None = base) -> Fraction | None:
            return None if base is None else record.value - base.value

        if base is not None:
            made.append((BASELINE, base.value, None))
        post = []
        for record in own:
            if _post(record, person, rule):
                day = _study_day(record.date, origin)
                post.append((record, day, _analysis_visit(record, day,
                                                          values["bds.window.table"])))
        visits: dict[str, list[tuple[Record, int | None]]] = {}
        targets: dict[str, int | None] = {}
        for record, day, visit in post:
            if visit is not None:
                visits.setdefault(visit.label, []).append((record, day))
                targets[visit.label] = visit.target
        for label, records in visits.items():
            kept = _kept(records, targets[label], values["bds.window.tiebreak"]["rule"])
            made.append((label, kept.value, change(kept)))
        last = _eot(post, person, values["bds.eot.record"])
        if last is not None:
            made.append((EOT, last.value, change(last)))
    return made


# ---- the table -------------------------------------------------------------------------


def _texts(found: list[Fraction], decimals: dict[str, int], rounding: str) -> list[str]:
    """The texts of the four statistic rows of one cell."""
    cell = demog.summary(found, MEDIAN_DEFINITION)
    return [str(int(cell["n"])),
            f"{demog.shown(cell['mean'], decimals['mean'], rounding)} "
            f"({demog.sqrt_shown(cell['variance'], decimals['sd'], rounding)})",
            demog.shown(cell["median"], decimals["median"], rounding),
            f"{demog.shown(cell['min'], decimals['range'], rounding)}, "
            f"{demog.shown(cell['max'], decimals['range'], rounding)}"]


def _data(cells: list[list[Fraction]]) -> int:
    """The decimals of the data of a row: the largest among the values it summarizes."""
    return max((demog.data_decimals(value) for cell in cells for value in cell), default=0)


def table(tables: Tables, values: Values, arms: list[reference.Arm],
          version: int | None = None) -> Table | None:
    """The vital signs table by visit of a study under the view of a vector; None when it
    is not planned. Raises CannotCalculate where the analysis data set is not built.
    `version`: the catalog's (None: the default pair's)."""
    if values["tfl.output.include"]["rule"] == "not_included":
        return None
    scope = values.get("tfl.vs.scope") or {}
    if scope.get("rule") != "stated_lists":
        raise CannotCalculate(f"tfl.vs.scope: {scope.get('rule')}")
    layout = values["tfl.vs.layout"]["rule"]
    if layout not in ("stacked", "side_by_side"):
        raise CannotCalculate(f"tfl.vs.layout: {layout}")
    rounding = values["tfl.rounding.rule"]["rule"]
    why = refused(tables.get("VS", []), values)
    if why is not None:
        raise CannotCalculate(f"the analysis data set is not built: {why}")
    members, groups, sizes = reference.columns(tables, values, arms, version)
    # A column without subjects (version 5; under side_by_side, a group's two columns).
    empty = [reference.without_subjects(size, version) for size in sizes]
    demography = {row["USUBJID"]: row for row in tables["DM"]}
    vitals: dict[tuple[str, str], list[dict]] = {}
    for row in tables.get("VS", []):
        vitals.setdefault((row["USUBJID"], row["VSTESTCD"]), []).append(row)
    # (parameter, analysis visit) -> (column group, value), and the same of the changes.
    # READING: a parameter of tfl.vs.scope (PARAMCD) is the test code VSTESTCD; the table
    # has no row per time point, so a cell counts every analyzed value, one per time point
    # of a subject under per_timepoint.
    observed: dict[tuple[str, str], list[tuple[str, Fraction]]] = {}
    changes: dict[tuple[str, str], list[tuple[str, Fraction]]] = {}
    for person, group in members:
        for parameter in scope["parameters"]:
            for visit, value, change in analysis_records(
                    person, demography[person.usubjid],
                    vitals.get((person.usubjid, parameter), []), values, version):
                observed.setdefault((parameter, visit), []).append((group, value))
                if change is not None and visit != BASELINE:
                    changes.setdefault((parameter, visit), []).append((group, change))

    def columns_of(found: list[tuple[str, Fraction]]) -> list[list[Fraction]]:
        return [[value for group, value in found if group in pool] for _, pool in groups]

    def decimals(*cells: list[list[Fraction]]) -> dict[str, int]:
        # READING: side by side, a row summarizes the values and the changes of its visit,
        # so the decimals of its data are the largest among both; stacked, each block its
        # own. A row without values has data of no decimals.
        return demog._decimals(values, _data([cell for part in cells for cell in part]))

    rows: list[tuple[str, list[str]]] = []
    width = len(groups) * (2 if layout == "side_by_side" else 1)
    for parameter in scope["parameters"]:
        for visit in scope["visits"]:
            seen = columns_of(observed.get((parameter, visit), []))
            moved = columns_of(changes.get((parameter, visit), []))
            with_change = visit != BASELINE   # the layout skips the change at Baseline
            if layout == "stacked":
                rows.append((f"{visit}: {OBSERVED}", [""] * width))
                rows += _stat_rows([seen], decimals(seen), rounding, empty)
                if with_change:
                    rows.append((f"{visit}: {CHANGE}", [""] * width))
                    rows += _stat_rows([moved], decimals(moved), rounding, empty)
                continue
            rows.append((visit, [""] * width))
            parts = [seen, moved] if with_change else [seen]
            together = _stat_rows(parts, decimals(*parts), rounding, empty)
            rows += [(label, [text for n in range(len(groups)) for text in (
                texts[n], texts[len(groups) + n] if with_change else "")])
                for label, texts in together]
    labels = [label for label, _ in groups]
    header = [reference.header_text(size) for size in sizes]
    shown_columns = labels
    if layout == "side_by_side":
        shown_columns = [name for _ in labels for name in WITHIN]
        header = [text for count in header for text in (count, "")]
    return Table(shown_columns, header, rows,
                 {"N": dict(zip(labels, sizes, strict=True))})


def _stat_rows(parts: list[list[list[Fraction]]], decimals: dict[str, int],
               rounding: str, empty: list[bool] | None = None
               ) -> list[tuple[str, list[str]]]:
    """The four statistic rows of the cells of one or more parts (observed, change), the
    columns of each part after those of the part before. A cell of a column `empty`
    (without subjects, version 5) shows n and the missing text for each statistic."""
    made = [[] for _ in STATISTICS]
    for part in parts:
        for n, cell in enumerate(part):
            texts = _texts(cell, decimals, rounding)
            if empty and empty[n]:
                texts = [texts[0], "", "", ""]
            for place, text in enumerate(texts):
                made[place].append(text)
    return list(zip(STATISTICS, made, strict=True))
