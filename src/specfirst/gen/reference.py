"""The reference of a generated study: the adverse event summary, calculated by hand.

Property P2 asks that a build equals its reference (PLAN.md section 4.6). A
real study has a reference: what it delivered. A generated study has none,
so this module is one: it calculates the output of the slice from the SDTM
rows and the decision values, by the words of the catalog entries of the
default pair (`catalog@3`, `open-default@3` from std-2c2, ADR-024; the entries
of version 2 before it, which it still reads), the way a statistician would
check a table with a second program.

It shares no code with the machine: no compiler, no template, no yamaa, no
result engine, no grid builder, no method registry. It reads SDTM as rows
(Dataset-JSON), works with dates and whole numbers, and rounds exact
fractions. Where the two agree, two independent readings of the catalog
agree; where they differ, one of them is wrong, or the catalog can be read
in two ways. `verify` holds every build against it.

What it takes from elsewhere, and says so:

- The text of a cell: `cell_text` and `header_text` follow the display of
  specfirst.gen.display (a count, and a percentage in brackets with the
  decimals of tfl.percent.format, padded to its mask when it has decimals).
- The arms of the protocol, which no decision carries (`Arm`): their order,
  their doses, and the texts that can name each arm in a treatment column.
  The caller makes them with `gold.arms_of`, the function the machine uses,
  so the two share that input. `column_order` is the rule of
  `gold.order_values` written a second time, not a second reading: an arm
  that `arms_of` names wrongly stands last in both.
- The labels of the rows and of the total column (`ROW_LABELS`,
  `TOTAL_LABEL`): copied from the ARS and layout templates of the house
  standard.
- The label of the default pair's catalog (`specfirst.compile.versions`),
  which picks the rules that changed with catalog@4 when the caller names no
  version: a record with a dose (`dosed`), the arm codes of a subject who
  is not randomized (`_not_randomized_codes`), the subjects of ADSL
  (`pop.adsl.subjects`) and the treatment columns (`columns`: the planned
  arms; catalog-4d); and with version 5 the cells of a column without
  subjects (`without_subjects`; ADR-051, decision 3c).

Readings where the words of an entry leave a choice are marked READING. A
reading that the machine shares does not show as a difference.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field
from fractions import Fraction

from specfirst.compile import versions

Date = datetime.date
Tables = dict[str, list[dict]]
Values = dict[str, dict]
DAY = datetime.timedelta(days=1)

ROW_LABELS = {
    "ANY": "Any adverse event",
    "RELATED": "Related adverse event",
    "SERIOUS": "Serious adverse event",
    "SERIOUS_RELATED": "Serious related adverse event",
    "DISCONTINUATION": "Adverse event leading to discontinuation of study treatment",
    "DOSE_MODIFIED": "Adverse event leading to dose modification",
    "FATAL": "Fatal adverse event",
    "FATAL_RELATED": "Fatal related adverse event",
}
# tfl.ae.summary.rows/standard_rows: the rows of the ARS example in its order, without
# its rows of related fatal events and of events leading to dose modification.
STANDARD_ROWS = ("ANY", "RELATED", "SERIOUS", "SERIOUS_RELATED", "FATAL", "DISCONTINUATION")
# AEACN of an event leading to dose modification (tfl.ae.summary.rows, notes).
DOSE_MODIFIED = ("DOSE REDUCED", "DRUG INTERRUPTED")
TOTAL_LABEL = "Total"


class CannotCalculate(ValueError):
    """The decisions cannot be calculated by this reference."""


@dataclass(frozen=True)
class Arm:
    """What the protocol says of one arm; the list of arms is in its order."""

    code: str
    dose: float
    names: tuple[str, ...]   # every text that names the arm in a treatment column
    label: str = ""          # the protocol's name: heads the column of an arm nobody entered


def arms_from(arms: list[dict]) -> list[Arm]:
    """The arms of `gold.arms_of` as this module takes them."""
    return [Arm(arm["code"], arm["dose"], tuple(arm["names"]), arm.get("label") or "")
            for arm in arms]


@dataclass
class Person:
    """One subject of DM with what the decisions make of it."""

    usubjid: str
    planned: str | None = None      # TRT01P
    actual: str | None = None       # TRT01A
    start: Date | None = None       # TRTSDT
    start_time: int = 0             # seconds of the day of the first dose; 0 without a time
    end: Date | None = None         # TRTEDT
    end_of_study: Date | None = None
    randomized: bool = False        # RANDFL
    in_adsl: bool = True            # pop.adsl.subjects: ADSL holds the subject (catalog@4)
    in_randomized: bool = False     # ITTFL
    in_safety: bool = False         # SAFFL
    in_efficacy: bool = False       # EFFFL
    events: list[dict] = field(default_factory=list)   # per event: start, emergent, kinds


@dataclass
class Table:
    """The adverse event summary as texts: what the grid must show."""

    columns: list[str]
    header: list[str]
    rows: list[tuple[str, list[str]]]
    counts: dict = field(default_factory=dict)   # numbers behind the texts, for a report

    def cells(self) -> dict[tuple[str, str], str]:
        """(row label, column label) -> text, the header row under the label ''."""
        found = {("", column): text for column, text in zip(self.columns, self.header,
                                                             strict=True)}
        for label, texts in self.rows:
            found.update({(label, column): text
                          for column, text in zip(self.columns, texts, strict=True)})
        return found


# ---- dates ---------------------------------------------------------------------------


def full_date(text: object) -> Date | None:
    """The date of a text that has a year, a month and a day; None for anything less."""
    if not isinstance(text, str) or len(text) < 10:
        return None
    try:
        return Date.fromisoformat(text[:10])
    except ValueError:
        return None


def known_month(text: object) -> Date | None:
    """The first day of the month of a text that has a year and a month and no day."""
    if not isinstance(text, str) or len(text) != 7 or text[4] != "-":
        return None
    try:
        return Date(int(text[:4]), int(text[5:7]), 1)
    except ValueError:
        return None


def seconds_of(text: object) -> int:
    """The time of day of a date and time, in seconds; 0 when no time was collected. A time
    of the hour alone ("T09") counts from the start of that hour, as the compile template
    reads it (its missing minutes are imputed first)."""
    if not isinstance(text, str) or len(text) < 13 or text[10] != "T":
        return 0
    parts = [int(part) for part in text[11:].split(":")[:3]]
    parts += [0] * (3 - len(parts))
    return 3600 * parts[0] + 60 * parts[1] + parts[2]


def _by_subject(rows: list[dict]) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        grouped.setdefault(row["USUBJID"], []).append(row)
    return grouped


# ---- the modules -----------------------------------------------------------------------


# The spellings of placebo in EXTRT that give a record of dose zero a dose (catalog@4,
# BACKLOG i24.placebo-any-name; issue #24, issue #60). yamaa's LIKE keeps the case.
PLACEBO_NAMES = ("PLACEBO", "Placebo", "placebo")


def with_dose(record: dict) -> bool:
    """catalog@3's rule of a record with a dose (trt.start.source/first_ex_with_dose):
    EXDOSE above zero, or zero with an EXTRT that contains PLACEBO."""
    dose = record.get("EXDOSE")
    return dose is not None and (dose > 0 or (dose == 0 and "PLACEBO" in (record.get("EXTRT")
                                                                          or "")))


def dosed(exposure: list[dict], version: int | None = None) -> list[dict]:
    """The exposure records of one subject that have a dose, by the rule of catalog
    version `version` (None: the catalog of the default pair, which this module reads).

    From catalog@4 (trt.start.source/first_ex_with_dose and the end rules with a dose;
    SME-130): EXDOSE above zero, or zero with an EXTRT that names placebo in one of
    `PLACEBO_NAMES`, or zero when no record of the subject has a dose above zero (a
    subject whose every record has dose zero counts as dosed, the second known gap).
    Before it, `with_dose`. On a generated study the two take the same records: the
    generator writes PLACEBO and gives a subject dose zero only in the placebo arm or
    beside a dose (tests/unit/test_gen_with_dose.py), so a kit keeps its truth when the
    default pair moves to version 4 (catalog-4d)."""
    if version is None:
        version = versions.catalog_number(versions.DEFAULT_CATALOG)
    if version < 4:
        return [record for record in exposure if with_dose(record)]
    largest = max((record["EXDOSE"] for record in exposure
                   if record.get("EXDOSE") is not None), default=None)
    if largest == 0:
        return [record for record in exposure if record.get("EXDOSE") == 0]
    return [record for record in exposure if (dose := record.get("EXDOSE")) is not None
            and (dose > 0 or (dose == 0 and any(name in (record.get("EXTRT") or "")
                                                for name in PLACEBO_NAMES)))]


def _usable(text: object, imputation: str) -> tuple[Date, int] | None:
    """An exposure date as trt.date.imputation lets it take part: (date, seconds of the day)."""
    date = full_date(text)
    if date is not None:
        return date, seconds_of(text)
    if imputation == "first_day_of_month":
        month = known_month(text)
        if month is not None:
            return month, 0
    return None


def _treatment_dates(person: Person, dm: dict, exposure: list[dict], values: Values,
                     disposition: list[dict] | tuple = (), version: int | None = None) -> None:
    start, end = values["trt.start.source"]["rule"], values["trt.end.source"]["rule"]
    imputation = values["trt.date.imputation"]["rule"]
    with_a_dose = dosed(exposure, version)
    if start == "first_ex_with_dose":
        texts = [record["EXSTDTC"] for record in with_a_dose]
    elif start == "first_ex_record":
        texts = [record["EXSTDTC"] for record in exposure]
    elif start == "dm_rfxstdtc":
        texts = [dm.get("RFXSTDTC")]
    else:
        raise CannotCalculate(f"trt.start.source: {start}")
    starts = [found for text in texts if (found := _usable(text, imputation)) is not None]
    if starts:
        person.start, person.start_time = min(starts)
    if end == "last_ex_record_end_else_disposition":
        # catalog@3: "the end date of the last exposure record by sequence, or the date of
        # the first disposition event when that record has no end date ... taken only for a
        # subject with a treatment start". As the compiled fragment reads it: a subject
        # without an exposure record has no end date there either, so the disposition date
        # stands in; an end date that is there but partial does not send it to the
        # disposition date: it gives what trt.date.imputation makes of it (none under
        # not_completed, the first of its month under first_day_of_month, as `_usable`).
        if person.start is not None:
            last = max(exposure, key=lambda record: record["EXSEQ"], default=None)
            text = (last or {}).get("EXENDTC")
            if not text:
                events = [record for record in disposition
                          if record["DSCAT"] == "DISPOSITION EVENT"]
                text = min(events, key=lambda record: record["DSSEQ"])["DSSTDTC"] \
                    if events else None
            found = _usable(text, imputation)
            if found is not None:
                person.end = found[0]
        return
    field_name = {"last_ex_end_date": "EXENDTC", "ds_date_when_ex_missing": "EXENDTC",
                  "last_ex_start_date": "EXSTDTC", "last_ex_record_end": "EXENDTC"}.get(end)
    if field_name is None:
        raise CannotCalculate(f"trt.end.source: {end}")
    # last_ex_record_end: every exposure record takes part, whatever its dose.
    records = exposure if end == "last_ex_record_end" else with_a_dose
    ends = [found[0] for record in records
            if (found := _usable(record[field_name], imputation)) is not None]
    if ends:
        person.end = max(ends)
    elif end == "ds_date_when_ex_missing" and person.start is not None:
        # "or the end-of-study disposition date when no such record has an end date ...
        # taken only for a subject with a treatment start"
        person.end = person.end_of_study


def _end_of_study(disposition: list[dict], value: dict) -> Date | None:
    events = [record for record in disposition if record["DSCAT"] == "DISPOSITION EVENT"]
    if value["rule"] == "disposition_event_by_subcategory":
        events = [record for record in events if record["DSSCAT"] == value["subcategory"]]
    elif value["rule"] != "disposition_event":
        raise CannotCalculate(f"disp.status.record: {value['rule']}")
    if not events:
        return None
    return full_date(max(events, key=lambda record: record["DSSEQ"])["DSSTDTC"])


def _results(vitals: list[dict], test: str) -> list[Date]:
    """The dates of the non-missing results of a vital sign test."""
    return [date for record in vitals
            if record["VSTESTCD"] == test and record["VSSTRESN"] is not None
            and (date := full_date(record["VSDTC"])) is not None]


# The arm codes of a subject who is not randomized (the fixed rule randomized_subject of
# pop.randomized.rule): catalog@4 reads each also with a capital first letter only or in
# small letters (the CDISC pilot writes Scrnfail).
_SCREEN_FAILED = ("SCRNFAIL", "Scrnfail", "scrnfail")


def _not_randomized_codes(version: int | None = None) -> tuple[str, ...]:
    """The planned arm codes of a subject who is not randomized, by the catalog of
    version `version` (None: the default pair's)."""
    if version is None:
        version = versions.catalog_number(versions.DEFAULT_CATALOG)
    if version < 4:
        return ("SCRNFAIL", "NOTASSGN")
    return _SCREEN_FAILED + ("NOTASSGN", "Notassgn", "notassgn")


def _held(person: Person, dm: dict, disposition: list[dict], exposure: list[dict],
          values: Values) -> bool:
    """pop.adsl.subjects (catalog@4): whether ADSL holds the subject. A vector without
    the decision (a catalog before version 4) holds every subject of DM."""
    rule = (values.get("pop.adsl.subjects") or {"rule": "all_dm"})["rule"]
    events = [record for record in disposition if record["DSCAT"] == "DISPOSITION EVENT"]
    if rule == "all_dm":
        return True
    if rule == "exclude_screen_failures":
        # "the reason for having no arm (DM.ARMNRS) is SCREEN FAILURE; in an SDTM without
        # ARMNRS, a subject whose planned arm code is SCRNFAIL, Scrnfail or scrnfail; or a
        # subject who has a disposition event ... SCREEN FAILURE and who is not randomized"
        if "ARMNRS" in dm:
            by_dm = dm["ARMNRS"] == "SCREEN FAILURE"
        else:
            by_dm = dm.get("ARMCD") in _SCREEN_FAILED
        by_event = any(record["DSDECOD"] == "SCREEN FAILURE" for record in events)
        return not by_dm and (not by_event or person.randomized)
    if rule == "disposition_or_dosed":
        # "a disposition record of the category DISPOSITION EVENT"; "any record ... in EX"
        return bool(events) or bool(exposure)
    if rule == "randomized_or_dosed":
        return person.randomized or bool(exposure)
    raise CannotCalculate(f"pop.adsl.subjects: {rule}")


def _populations(person: Person, dm: dict, disposition: list[dict], vitals: list[dict],
                 visits: list[dict], values: Values, by_disposition: bool,
                 questionnaires: list[dict] | tuple = (), exposure: list[dict] | tuple = (),
                 version: int | None = None) -> None:
    # pop.randomized.rule, fixed rule randomized_subject: a disposition record RANDOMIZED;
    # when no subject of the study has one, the planned arm code.
    if by_disposition:
        person.randomized = any(record.get("DSDECOD") == "RANDOMIZED"
                                for record in disposition)
    else:
        code = dm.get("ARMCD")
        person.randomized = bool(code) and code not in _not_randomized_codes(version)
    # A flag is a variable of ADSL, so a subject ADSL does not hold is in no analysis set
    # (catalog@4's notes of pop.adsl.subjects: the decision fixes "the subjects that any
    # flag, any later dataset and any table can count").
    person.in_adsl = _held(person, dm, disposition, list(exposure), values)
    rule = values["pop.randomized.rule"]
    if rule["rule"] == "all_randomized":
        person.in_randomized = person.randomized
    elif rule["rule"] == "randomized_with_postbaseline":
        after = person.start is not None and any(
            date > person.start for date in _results(vitals, rule["test"]))
        person.in_randomized = person.randomized and after
    else:
        raise CannotCalculate(f"pop.randomized.rule: {rule['rule']}")
    person.in_randomized = person.in_randomized and person.in_adsl
    dosed = person.start is not None
    rule = values["pop.safety.rule"]["rule"]
    if rule == "at_least_one_dose":
        person.in_safety = dosed
    elif rule == "randomized_and_dosed":
        person.in_safety = dosed and person.randomized
    else:
        raise CannotCalculate(f"pop.safety.rule: {rule}")
    person.in_safety = person.in_safety and person.in_adsl
    rule = values.get("pop.efficacy.rule")
    if rule is None:
        person.in_efficacy = False
    elif rule["rule"] == "baseline_and_postbaseline":
        dates = _results(vitals, rule["test"])
        person.in_efficacy = person.in_safety and any(d <= person.start for d in dates) \
            and any(d > person.start for d in dates)
    elif rule["rule"] == "attended_visit":
        person.in_efficacy = person.in_safety and any(
            record["VISIT"] == rule["visit"] for record in visits)
    elif rule["rule"] == "post_baseline_records_of_scales":
        # catalog@3: "at least one post-baseline record of each of the questionnaires":
        # a record of the category (QSCAT, compared exactly) dated after the treatment
        # start date, whatever its result; a partial date is no date. A generated study
        # holds no questionnaire (probes.NOT_WRITTEN); the tiny study does.
        person.in_efficacy = person.in_safety and person.start is not None and all(
            any(record["QSCAT"] == scale and (date := full_date(record["QSDTC"])) is not None
                and date > person.start for record in questionnaires)
            for scale in rule["scales"])
    else:
        raise CannotCalculate(f"pop.efficacy.rule: {rule['rule']}")


def _treatments(person: Person, dm: dict, exposure: list[dict], values: Values) -> None:
    rule = values["trt.planned.source"]
    if rule["rule"] == "dm_arm":
        person.planned = dm.get("ARM") or None
    elif rule["rule"] == "dm_armcd_map":
        labels = {pair["code"]: pair["label"] for pair in rule["map"]}
        person.planned = labels.get(dm.get("ARMCD"))
    else:
        raise CannotCalculate(f"trt.planned.source: {rule['rule']}")
    rule = values["trt.actual.source"]["rule"]
    if rule == "dm_actarm":
        person.actual = dm.get("ACTARM") or None
    elif rule == "first_ex_treatment":
        # READING: "the one with the earliest start date; the lowest EXSEQ breaks a tie".
        # A partial start date is ordered as its text, which puts it before every date
        # of its month.
        first = min(exposure, key=lambda r: (r["EXSTDTC"] or "", r["EXSEQ"]), default=None)
        person.actual = first["EXTRT"] if first else None
    elif rule == "same_as_planned":
        person.actual = person.planned
    else:
        raise CannotCalculate(f"trt.actual.source: {rule}")


def analysis_start(text: object, treatment_start: Date | None, rule: str) -> Date | None:
    """ASTDT of an adverse event (ae.start.imputation)."""
    date = full_date(text)
    if date is not None:
        return date
    month = known_month(text)
    if month is None or rule == "not_completed":
        return None
    if rule == "first_of_month":
        return month
    if rule == "first_of_month_not_before_first_dose":
        # READING: "completed with the first day of that month, or with the treatment
        # start date when it falls in that month": the treatment start date is taken
        # only when it lies in the month of the event. A partial date in an earlier
        # month keeps the first day of its own month.
        if treatment_start is not None and (treatment_start.year, treatment_start.month) == (
                month.year, month.month):
            return treatment_start
        return month
    raise CannotCalculate(f"ae.start.imputation: {rule}")


def _emergent(person: Person, event: dict, start: Date | None, values: Values) -> bool:
    """TRTEMFL of one event (ae.teae.start with its notes, ae.teae.no_start, ae.teae.end).

    An event without an analysis start date: catalog@3 asks (ae.teae.no_start); before it,
    the fixed rule ae.teae.start/no_start_date made it emergent, as the alternative
    `emergent` does.
    """
    if person.start is None:
        return False
    # READING: "an event that ends before the treatment start date" needs a complete
    # end date; a partial end date is no end. And when an event has no analysis start
    # date and a complete end date before the treatment start, two notes of the entry
    # apply (not emergent because it ended; emergent because the start is missing): the
    # end decides.
    ended = full_date(event.get("AEENDTC"))
    if ended is not None and ended < person.start:
        return False
    if start is None:
        rule = (values.get("ae.teae.no_start") or {"rule": "emergent"})["rule"]
        if rule not in ("emergent", "not_emergent"):
            raise CannotCalculate(f"ae.teae.no_start: {rule}")
        return rule == "emergent"
    rule = values["ae.teae.start"]["rule"]
    if rule == "on_or_after_first_dose_date":
        begins = start >= person.start
    elif rule == "at_or_after_first_dose_time":
        # A start without a collected time, a completed one included, counts from 00:00.
        collected = seconds_of(event["AESTDTC"]) if full_date(event["AESTDTC"]) else 0
        begins = (start, collected) >= (person.start, person.start_time)
    elif rule == "by_time_when_collected":
        # On the first dose date an event is not emergent only when both times were
        # collected and it starts before the dose. READING: the time of the first dose
        # counts as collected when it is after 00:00 (nothing precedes 00:00 on its day).
        timed = full_date(event["AESTDTC"]) is not None and str(event["AESTDTC"])[10:11] == "T"
        if start == person.start and timed and person.start_time > 0:
            begins = seconds_of(event["AESTDTC"]) >= person.start_time
        else:
            begins = start >= person.start
    else:
        raise CannotCalculate(f"ae.teae.start: {rule}")
    rule = values["ae.teae.end"]
    if rule["rule"] == "no_end":
        within = True
    elif rule["rule"] == "last_dose_plus_days":
        within = person.end is None or start <= person.end + rule["days"] * DAY
    else:
        raise CannotCalculate(f"ae.teae.end: {rule['rule']}")
    return begins and within


def people(tables: Tables, values: Values, version: int | None = None) -> list[Person]:
    """Every subject of DM with its treatments, dates, analysis sets and events; `version`
    is the catalog's (None: the default pair's), for the rules that changed with it."""
    exposure, disposition = _by_subject(tables.get("EX", [])), _by_subject(tables.get("DS", []))
    vitals, visits = _by_subject(tables.get("VS", [])), _by_subject(tables.get("SV", []))
    events = _by_subject(tables.get("AE", []))
    questionnaires = _by_subject(tables.get("QS", []))
    related = set((values.get("ae.related.values") or {}).get("values") or ())
    imputation = values["ae.start.imputation"]["rule"]
    by_disposition = any(record.get("DSDECOD") == "RANDOMIZED"
                         for record in tables.get("DS", []))
    found = []
    for dm in tables["DM"]:
        subject = dm["USUBJID"]
        person = Person(subject)
        person.end_of_study = _end_of_study(disposition.get(subject, []),
                                            values["disp.status.record"])
        _treatment_dates(person, dm, exposure.get(subject, []), values,
                         disposition.get(subject, []), version)
        _populations(person, dm, disposition.get(subject, []), vitals.get(subject, []),
                     visits.get(subject, []), values, by_disposition,
                     questionnaires.get(subject, []), exposure.get(subject, []), version)
        _treatments(person, dm, exposure.get(subject, []), values)
        for event in events.get(subject, []):
            start = analysis_start(event["AESTDTC"], person.start, imputation)
            kinds = {"ANY"}
            if event.get("AEREL") in related:
                kinds.add("RELATED")
            if event.get("AESER") == "Y":
                kinds.add("SERIOUS")
            if event.get("AEACN") == "DRUG WITHDRAWN":
                kinds.add("DISCONTINUATION")
            if event.get("AEACN") in DOSE_MODIFIED:
                kinds.add("DOSE_MODIFIED")
            if event.get("AESDTH") == "Y":
                kinds.add("FATAL")
            if "RELATED" in kinds and "SERIOUS" in kinds:
                kinds.add("SERIOUS_RELATED")
            if "RELATED" in kinds and "FATAL" in kinds:
                kinds.add("FATAL_RELATED")
            person.events.append({"seq": event["AESEQ"], "start": start, "kinds": kinds,
                                  "emergent": _emergent(person, event, start, values)})
        found.append(person)
    return found


# ---- the table ---------------------------------------------------------------------------


def rounded(value: Fraction, decimals: int, rule: str) -> str:
    """An exact fraction as text with `decimals` decimals (tfl.rounding.rule)."""
    if rule not in ("half_away_from_zero", "half_even"):
        raise CannotCalculate(f"tfl.rounding.rule: {rule}")
    scaled = value * 10 ** decimals
    whole, rest = divmod(scaled.numerator, scaled.denominator)   # value >= 0 here
    twice = 2 * rest
    if twice > scaled.denominator or (twice == scaled.denominator and (
            rule == "half_away_from_zero" or whole % 2 == 1)):
        whole += 1
    text = str(whole).rjust(decimals + 1, "0")
    return text if decimals == 0 else f"{text[:-decimals]}.{text[-decimals:]}"


def header_text(count: int) -> str:
    return f"(N={count})"


def cell_text(count: int, total: int, values: Values) -> str:
    """A count and its percentage, as the display shows them: "12 ( 37.5)" with one
    decimal, padded to the mask "XXX.X"; "12 (38)" with none, the mask "XXX" is not
    padded (display.pattern)."""
    show = values["tfl.percent.format"]["rule"]
    if show not in ("one_decimal_zero_blank", "one_decimal_always"):
        raise CannotCalculate(f"tfl.percent.format: {show}")
    if count == 0 and show == "one_decimal_zero_blank":
        return str(count)
    if total == 0:
        # A column without a subject (a planned arm from catalog@4) has no percentage: the
        # house's cell "{n} {pct}" shows its missing part as "" (layout `missing`), so a
        # count of zero shown with its percent reads "0 " (BACKLOG i42.empty-column-cell;
        # from version 5 the caller shows a column without subjects by
        # `without_subjects`). A count above zero over no subject cannot occur; it is
        # shown alone, as before. Under tfl.denominator subjects_with_data a column with
        # subjects can have none with data: its cell keeps this form in every version.
        return "0 " if count == 0 else str(count)
    decimals = values["tfl.percent.format"]["decimals"]
    percent = rounded(Fraction(100 * count, total), decimals,
                      values["tfl.rounding.rule"]["rule"])
    return f"{count} ({percent.rjust(4 + decimals) if decimals else percent})"


def without_subjects(size: int, version: int | None = None) -> bool:
    """Whether a column of `size` subjects is a column without subjects whose cells show
    only their parts that have a value. From open-default@5 its four layouts name the
    subjects of a column (ADR-003, amendment under ADR-051; decision 3c; SME-132,
    Recommended, pending SME review): where they are 0, a count with its percent shows
    the count alone and a statistic the layout's missing text "". The rule is keyed on
    the subjects of the column (its N), never on the denominator of a percentage.
    `version`: the catalog's (None: the default pair's); a house is for its catalog."""
    if version is None:
        version = versions.catalog_number(versions.DEFAULT_CATALOG)
    return version >= 5 and size == 0


def count_text(count: int, total: int, size: int, values: Values,
               version: int | None = None) -> str:
    """The cell of a count with its percent in a column of `size` subjects: `cell_text`,
    or the count alone in a column without subjects (`without_subjects`)."""
    text = cell_text(count, total, values)
    return str(count) if without_subjects(size, version) else text


def shown_rows(values: Values) -> list[str]:
    rule = values["tfl.ae.summary.rows"]
    if rule["rule"] == "standard_rows":
        return list(STANDARD_ROWS)
    if rule["rule"] == "stated_rows":
        return list(rule["rows"])
    raise CannotCalculate(f"tfl.ae.summary.rows: {rule['rule']}")


def column_order(labels: list[str], arms: list[Arm], rule: str) -> list[str]:
    """The treatment columns in the order of tfl.columns.arms.

    A label that names several arms stands where the first of them stands; a
    label that names none comes last. Equal places are ordered by the label.
    """
    if rule == "protocol_order":
        place = {arm.code: number for number, arm in enumerate(arms)}
    elif rule == "ascending_dose_placebo_first":
        ranked = sorted(arms, key=lambda arm: (arm.dose, arm.code))
        place = {arm.code: number for number, arm in enumerate(ranked)}
    else:
        raise CannotCalculate(f"tfl.columns.arms: {rule}")

    def key(label: str) -> tuple[int, str]:
        places = [place[arm.code] for arm in arms if label in arm.names]
        return (min(places) if places else len(arms), label)

    return sorted(labels, key=key)


def _planned(found: list[str], everyone: list[Person], by_actual: bool,
             arms: list[Arm]) -> list[str]:
    """The treatment columns of catalog@4's tfl.columns.arms: every planned arm.

    "A planned arm that no subject entered is still a column, with a count of 0." An arm
    whose subjects are in ADSL and none in the analysis set takes the value they have in
    the grouping; an arm nobody entered is headed by the protocol's name (`label`). An
    arm a subject of the set entered keeps the value of the grouping, as the build does
    (gen.gold.planned_values): the catalog heads each column by "the protocol's name of
    the treatment", and the build and this reference take that only for an arm nobody
    entered (review F7 of catalog-4d1; per recommendation, pending SME review). A
    grouping none of whose values names an arm keeps what it found.
    """
    everywhere = sorted({person.actual if by_actual else person.planned
                         for person in everyone if person.in_adsl} - {None, ""})
    if not any(value in arm.names for value in everywhere for arm in arms):
        return found
    values = set(found)
    for arm in arms:
        if any(value in arm.names for value in found):
            continue
        entered = [value for value in everywhere if value in arm.names]
        values.add(entered[0] if entered else (arm.label or arm.names[0]))
    return sorted(values)


def columns(tables: Tables, values: Values, arms: list[Arm], version: int | None = None
            ) -> tuple[list[tuple[Person, str]], list[tuple[str, set[str]]], list[int]]:
    """The columns of a table on its analysis set: the members with the label of their
    treatment group, the columns as (label, the groups it pools) with the total last, and
    the size of each column. From catalog@4 (`version`; None: the default pair's) the
    treatment columns are the planned arms (`_planned`), so an arm without a subject in
    the set has a column of 0, and a set without a subject gives every arm one."""
    if version is None:
        version = versions.catalog_number(versions.DEFAULT_CATALOG)
    population = values["tfl.population"]["rule"]
    flag = {"safety": "in_safety", "randomized": "in_randomized",
            "efficacy": "in_efficacy"}.get(population)
    if flag is None or (population == "efficacy" and values.get("pop.efficacy.rule") is None):
        raise CannotCalculate(f"tfl.population: {population}")
    # pop.safety.grouping: it holds for an output on the safety set; an output on
    # another analysis set groups by planned treatment.
    by_actual = population == "safety" and values["pop.safety.grouping"]["rule"] == "actual"
    everyone = people(tables, values, version)
    members = [(person, person.actual if by_actual else person.planned)
               for person in everyone if getattr(person, flag)]
    # READING: a subject of the analysis set without a treatment in the grouping stands
    # in no column, the total column included ("pools all treatment arms"); and before
    # catalog@4 an arm without a subject in the analysis set has no column. So a subject
    # who is dosed without being randomized is in no table by planned treatment.
    members = [(person, group) for person, group in members if group]
    found = sorted({group for _, group in members})
    if version >= 4:
        found = _planned(found, everyone, by_actual, arms)
    if not found:
        raise CannotCalculate("no subject of the analysis set has a treatment: the table "
                              "has no treatment column")
    labels = column_order(found, arms, values["tfl.columns.arms"]["rule"])
    total = values["tfl.columns.total"]
    if total["rule"] == "all_arms":
        pooled = set(labels)
    elif total["rule"] == "active_arms":
        pooled = set(labels) - {total["control"]}
    elif total["rule"] == "none":
        pooled = None
    else:
        raise CannotCalculate(f"tfl.columns.total: {total['rule']}")
    groups: list[tuple[str, set[str]]] = [(label, {label}) for label in labels]
    if pooled is not None:
        groups.append((TOTAL_LABEL, pooled))
    sizes = [sum(1 for _, group in members if group in pool) for _, pool in groups]
    return members, groups, sizes


def table(tables: Tables, values: Values, arms: list[Arm],
          version: int | None = None) -> Table | None:
    """The adverse event summary of a study under a decision vector; None when it is
    not a planned output. `version`: the catalog's (None: the default pair's)."""
    if values["tfl.output.include"]["rule"] == "not_included":
        return None
    members, groups, sizes = columns(tables, values, arms, version)
    rows, counts = [], {"N": dict(zip([label for label, _ in groups], sizes, strict=True))}
    for code in shown_rows(values):
        texts, numbers = [], {}
        for (label, pool), size in zip(groups, sizes, strict=True):
            count = sum(1 for person, group in members if group in pool and any(
                event["emergent"] and code in event["kinds"] for event in person.events))
            texts.append(count_text(count, size, size, values, version))
            numbers[label] = count
        rows.append((ROW_LABELS[code], texts))
        counts[code] = numbers
    return Table([label for label, _ in groups], [header_text(size) for size in sizes], rows,
                 counts)


def as_record(found: Table | None) -> dict:
    """A table as plain data, for a file of a kit."""
    if found is None:
        return {"included": False}
    return {"included": True, "columns": found.columns, "header": found.header,
            "rows": [{"label": label, "cells": texts} for label, texts in found.rows],
            "counts": found.counts}
