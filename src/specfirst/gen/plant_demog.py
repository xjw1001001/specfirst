"""The probes of the demographics table (tfl-demographics) and of the module
mod-demographics: recipes and the checks that find them again.

A study of the scope m1 (docs/decisions/ADR-048.md, decision 4) carries the
probes of every family of M1. A recipe takes a `probes.Planter` and returns
a `probes.Planted` (or None); a check takes a line of probes.jsonl, the
datasets of the study (`present.Data`) and the design, and says why the
probe is not there. `probes.all_recipes` and `present.finders` merge
these with those of the slice.

The table is calculated here by hand from the SDTM rows (`Table`, `texts`),
under the view of the decision vector that the table reads: the columns of
its analysis set as specfirst.gen.reference forms them (`reference.columns`),
the characteristics as the house's ADSL derives them (demo.age.groups,
demo.race.pooling, demo.baseline.record, demo.bmi.rule), the statistics of
tfl.demog.stats by the method registry (`methods.summary_continuous`) with
the decimals of tfl.decimals.rule and the rounding of tfl.rounding.rule,
the percentages of tfl.percent.format over the denominator of
tfl.denominator, and the p-values of tfl.tests.include in the format of
tfl.pvalue.format (Fisher's test by `specfirst.gen.exact`). The recipes
plant for the kit's own decisions and test on this calculation that the
pairs a probe claims give different cells; the checks calculate it again
on the rows that were written, under the decisions the log repeats.

Every recipe adds subjects (`Planter.fresh`: randomized, dosed, completing
the study; never in the spared arm) and changes only what it added, with two
exceptions: pvalue_below_display_limit changes the age and the sex of base
subjects of one arm, and of the subjects of this module's recipes in it
whose probe leaves them free (its docstring says how); and the planter
changes subjects that later recipes add (`_Hold`, below). A probe is planted
whatever the kit's table shows of it: a table the kit does not include, a
table without quartiles, p-values or the probe's row; its detail then says
so.

The order of the recipes is that of RECIPES. The probes whose property rests
on the sizes and contents of whole columns (LAST) are tuned on the data as
they stand when they run; the recipes after them in `probes.all_recipes`
(plant_vitals, the count probes of the slice, plant_socpt) add subjects that
could move them, so the planter keeps them from then on (`_Hold`: it gives
those subjects another age, sex, race or ethnicity where the drawn one would
move a kept property), and the checks find them on the data that were written.
Domain choices are marked "per recommendation, pending SME review".
"""

from __future__ import annotations

import copy
import math
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from fractions import Fraction

from specfirst.compile.template import cut_labels
from specfirst.gen import decisions, errors, exact, present, probes, reference, sdtm, subjects
from specfirst.gen import design as designs
from specfirst.gen.subjects import Subject
from specfirst.machine import ard, methods

FAMILY = "tfl-demographics"
CONTINUOUS = ("AGE", "HEIGHTBL", "WEIGHTBL", "BMIBL")
CATEGORICAL = ("AGEGR1", "SEX", "RACEGR1", "ETHNIC")
_TESTS = ("WEIGHT", "HEIGHT", "BMI")
_MODES = {"half_away_from_zero": ROUND_HALF_UP, "half_even": ROUND_HALF_EVEN}
# The statistics of a continuous row by line, and the decimals each one is shown with
# (tfl.decimals.rule): the quartiles take those of the median (statistic_part of the house's
# layout); relative to the data, the mean one more, the sd two more, the median one more.
_LINES = (("n", ("n",)), ("Mean (SD)", ("mean", "sd")), ("Median", ("median",)),
          ("Q1, Q3", ("q1", "q3")), ("Min, Max", ("min", "max")))
_PART = {"mean": "mean", "sd": "sd", "median": "median", "q1": "median", "q3": "median",
         "min": "range", "max": "range"}
_RELATIVE = {"mean": 1, "sd": 2, "median": 1, "range": 0}
# The p-values of pvalue_below_display_limit: one characteristic below 0.0001 (by a margin,
# so that subjects added after the recipe leave it there) and one between 0.0001 and 0.001
# (inside the margins below, around the middle of that decade on a log scale), under the
# kit's test of a categorical row (both tests when the table shows none).
_BELOW = 1e-7
_INSIDE = (1.5e-4, 6.5e-4)
_CENTRE = math.sqrt(1e-4 * 1e-3)
# The subjects of the recipes of this module whose age, or sex, pvalue_below_display_limit
# may change: their probe leaves it free.
_FREE_AGE = frozenset({"race_value_the_map_regroups", "missing_characteristic_value",
                       "weight_at_screening_and_day_1", "derived_bmi_with_more_decimals",
                       "collected_bmi_differs_from_derived", "sparse_categorical_row"})
_FREE_SEX = _FREE_AGE | {"age_at_cut_points"}
# The p-value of AGE the planter keeps while later recipes add subjects (`_Hold`).
_HELD_AGE = 1e-6
# sparse_categorical_row: the chi-square and the Fisher p-value differ by at least this, and
# neither is below SPARSE_FLOOR, so that the texts differ at three and at four decimals with
# room for the subjects later recipes add. The category: a value the base process never
# draws (ETHNIC) or draws least (RACE), and the value a later subject drawn with it gets.
_SPARSE_GAP = 0.01
_SPARSE_FLOOR = 0.005
# The largest walk of the Fisher test of the row (exact.walk_size) the probe plants on: a
# quarter of what fisher_p takes, as the subjects later recipes add make the walk larger
# (kit 2 of the set gen-1b: 206 subjects, 1,630,479 partial tables; 235 subjects at the
# end, 2,456,325, above exact.MAX_TABLES).
_SPARSE_WALK = exact.MAX_TABLES // 4
_SPARSE_VALUES = {"ETHNIC": "NOT REPORTED", "RACE": "NATIVE HAWAIIAN OR OTHER PACIFIC ISLANDER"}
_SPARSE_OTHER = {"ETHNIC": "NOT HISPANIC OR LATINO", "RACE": "WHITE"}
# The value of the part of category_with_zero_count for this table: a term of CDISC CT
# (Ethnic Group C66790, Race C74457: UNKNOWN, C17998) that the base process never draws.
_ZERO_VALUE = "UNKNOWN"
# The last decimal of the weight of the part of data_decimals_differ_from_stated: not zero,
# so that the value is written with all its decimals.
_LAST_DECIMAL = 3
# How far the part of statistic_at_rounding_half moves the age of one subject, in years.
_AGE_STEP = 2
# How many shifts of the sum of ages the part tries in a column (`_rounding_half`).
_SHIFTS = 4
# How the part gives a column a size a mean at a half needs (`_resize`), in this order.
_LEVERS = ("withdrawn", "not_evaluable")
_OTHER_ROUNDING = {"half_even": "half_away_from_zero", "half_away_from_zero": "half_even"}


# ---- the table by hand ---------------------------------------------------------------------


@dataclass
class Table:
    """The columns of the demographics table of a study, by hand.

    For every column its label and the subjects of the analysis set in it, each as a
    record of what the SDTM rows say of it: AGE, SEX, RACE and ETHNIC of DM, the start of
    treatment (TRTSDT of `reference.people`), and its records of weight, height and body
    mass index in VS. The treatment columns come first, the total column last when the
    table has one. The columns depend on the analysis set, the grouping and the total of
    the view; the characteristics are derived for any view (`value`), so that one table
    serves every alternative of a decision of the module or of the statistics.
    """

    columns: list[tuple[str, list[dict]]]
    treatments: int             # how many of the columns are treatment columns
    arms: dict[str, str]        # arm code -> the label of the column of its subjects

    def column(self, label: str) -> list[dict]:
        return next(records for name, records in self.columns if name == label)

    def groups(self) -> list[tuple[str, list[dict]]]:
        """The treatment columns: what the tests compare."""
        return self.columns[:self.treatments]


def table(tables: dict[str, list[dict]], view: dict[str, dict], design: dict) -> Table:
    """The columns of the demographics table of these SDTM rows under a view.

    The column of an arm is that of its own subjects (DM.ARMCD = DM.ACTARMCD = the arm).
    Where they stand in more than one column (by the treatment of its first exposure record
    the subject of first_exposure_other_treatment stands in the placebo column), it is the
    column the table names the arm by (`decisions.column_label`), and an arm that does not
    stand in that column raises PlantLimit (base's follow-up of gen-f8, item 2). The
    reference reads the rows for the catalog the design names."""
    members, groups, _ = reference.columns(tables, view, [], probes.catalog_number(design))
    dm = {row["USUBJID"]: row for row in tables["DM"]}
    vitals: dict[str, list[dict]] = {}
    for row in tables.get("VS", []):
        if row["VSTESTCD"] in _TESTS:
            vitals.setdefault(row["USUBJID"], []).append(row)
    records: dict[str, dict] = {}
    own: dict[str, Counter] = {}
    for person, group in members:
        row = dm[person.usubjid]
        records[person.usubjid] = {
            "USUBJID": person.usubjid, "AGE": row["AGE"], "SEX": row["SEX"] or None,
            "RACE": row["RACE"] or None, "ETHNIC": row["ETHNIC"] or None,
            "start": person.start, "vitals": vitals.get(person.usubjid, [])}
        if row["ARMCD"] and row["ARMCD"] == row["ACTARMCD"]:
            own.setdefault(row["ARMCD"], Counter())[group] += 1
    arms = {arm: _arm_column(design, view, arm, counts) for arm, counts in own.items()}
    columns = [(label, [records[person.usubjid] for person, group in members if group in pool])
               for label, pool in groups]
    total = view["tfl.columns.total"]["rule"] != "none"
    return Table(columns, len(columns) - (1 if total else 0), arms)


def _arm_column(design: dict, view: dict[str, dict], arm: str, counts: Counter) -> str:
    """The column of an arm whose own subjects stand in the columns `counts` (label ->
    how many), the first of them being the column of its first subject."""
    if len(counts) == 1:
        return next(iter(counts))
    named = decisions.column_label(design, view, arm)
    if named in counts:
        return named
    raise errors.PlantLimit(
        f"the subjects of the arm {arm} stand in the columns "
        + ", ".join(f"{label} ({count})" for label, count in counts.items())
        + f" of the demographics table, none of them the column the table names it by "
        f"({named})")


def shown_rows(view: dict[str, dict]) -> list[str]:
    """The characteristics the table shows (tfl.demog.rows; the first list a study may
    state when the view holds none)."""
    value = view.get("tfl.demog.rows") or {}
    return list(value.get("rows") or decisions.DEMOG_ROWS[0])


def cut_points(value: dict) -> list[int]:
    """The ages at which a group of demo.age.groups starts, after the first group."""
    if value["rule"] == "lt65_ge65":
        return [65]
    if value["rule"] == "lt65_65to80_gt80":
        return [65, 81]
    if value["rule"] == "stated_cuts":
        return [int(cut) for cut in value["cuts"]]
    raise KeyError(f"demo.age.groups: {value['rule']}")


def age_group(age: float | None, value: dict) -> str | None:
    """AGEGR1 of an age under a value of demo.age.groups (the house's ADSL)."""
    if age is None:
        return None
    if value["rule"] == "lt65_65to80_gt80":
        return "<65" if age < 65 else "65-80" if age <= 80 else ">80"
    if value["rule"] == "lt65_ge65":
        return "<65" if age < 65 else ">=65"
    if value["rule"] == "stated_cuts":
        cuts = list(value["cuts"])
        return cut_labels(cuts)[sum(1 for cut in cuts if age >= cut)]
    raise KeyError(f"demo.age.groups: {value['rule']}")


def race_group(race: str | None, value: dict) -> str | None:
    """RACEGR1 of a race under a value of demo.race.pooling (the house's ADSL)."""
    if not race:
        return None
    if value["rule"] == "not_pooled":
        return race
    if value["rule"] == "fixed_groups":
        for pair in value["map"]:
            if pair["race"] == race:
                return pair["group"]
        return value["other"]
    raise KeyError(f"demo.race.pooling: {value['rule']}")


def baseline(record: dict, test: str, value: dict) -> float | None:
    """The baseline value of a vital sign test under a value of demo.baseline.record: the last
    record on or before the start of treatment, by date and time and then VSSEQ; or the last
    record of the stated visit, by VSSEQ."""
    rows = [row for row in record["vitals"]
            if row["VSTESTCD"] == test and row["VSSTRESN"] is not None]
    if value["rule"] == "at_visit":
        rows = sorted((row for row in rows if row["VISIT"] == value["visit"]),
                      key=lambda row: row["VSSEQ"])
    elif value["rule"] == "last_on_or_before_first_dose":
        start = record["start"]
        rows = sorted((row for row in rows if start is not None and
                       (day := present._date(row["VSDTC"])) is not None and day <= start),
                      key=lambda row: (row["VSDTC"], row["VSSEQ"]))
    else:
        raise KeyError(f"demo.baseline.record: {value['rule']}")
    return float(rows[-1]["VSSTRESN"]) if rows else None


def rounded_away(number: float, places: int) -> float:
    """round_half_away_from_zero of yamaa: the decimal text of the number rounded, a half
    away from zero."""
    return float(Decimal(repr(float(number))).quantize(Decimal(1).scaleb(-places),
                                                       rounding=ROUND_HALF_UP))


def body_mass_index(weight: float | None, height: float | None, collected: float | None,
                    value: dict) -> float | None:
    """BMIBL under a value of demo.bmi.rule (the house's ADSL)."""
    if value["rule"] == "as_collected":
        return collected
    if weight is None or not height:
        return None
    raw = weight / (height / 100) ** 2
    if value["rule"] == "derived":
        return raw
    if value["rule"] == "derived_rounded":
        return rounded_away(raw, int(value["decimals"]))
    raise KeyError(f"demo.bmi.rule: {value['rule']}")


def value(record: dict, row: str, view: dict[str, dict]) -> float | str | None:
    """A characteristic of a subject under a view: a row of the table."""
    if row == "AGE":
        return record["AGE"]
    if row in ("SEX", "ETHNIC"):
        return record[row]
    if row == "AGEGR1":
        return age_group(record["AGE"], view["demo.age.groups"])
    if row == "RACEGR1":
        return race_group(record["RACE"], view["demo.race.pooling"])
    record_rule = view["demo.baseline.record"]
    if row == "WEIGHTBL":
        return baseline(record, "WEIGHT", record_rule)
    if row == "HEIGHTBL":
        return baseline(record, "HEIGHT", record_rule)
    if row == "BMIBL":
        return body_mass_index(baseline(record, "WEIGHT", record_rule),
                               baseline(record, "HEIGHT", record_rule),
                               baseline(record, "BMI", record_rule), view["demo.bmi.rule"])
    raise KeyError(f"not a row of the demographics table: {row}")


def shown(number: float | None, places: int, rule: str) -> str:
    """A number as the display shows it (display.pattern): its decimal text rounded to
    `places` decimals by a rule of tfl.rounding.rule."""
    if number is None:
        return ""
    text = format(Decimal(repr(float(number))).quantize(Decimal(1).scaleb(-places),
                                                        rounding=_MODES[rule]), "f")
    return text[1:] if text.startswith("-") and not text.strip("-0.") else text


def decimals_of(view: dict[str, dict], part: str, data: int) -> int:
    """The decimals of a statistic (mean, sd, median, range) under tfl.decimals.rule, for
    data with `data` decimals."""
    rule = view["tfl.decimals.rule"]
    if rule["rule"] == "relative_to_data":
        return data + _RELATIVE[part]
    return int(rule[part])


def summaries(found: Table, row: str, view: dict[str, dict]) -> dict[str, dict]:
    """The statistics of a continuous row by column (summary.continuous)."""
    definition = view["tfl.quantile.definition"]["rule"]
    return {label: methods.summary_continuous(
        [v for record in records if (v := value(record, row, view)) is not None], definition)
        for label, records in found.columns}


def data_decimals(found: Table, row: str, view: dict[str, dict]) -> int:
    """The largest number of decimals among the values a continuous row summarizes."""
    return max((ard.decimals_of(v) for _, records in found.columns for record in records
                if (v := value(record, row, view)) is not None), default=0)


def _continuous(found: Table, row: str, view: dict[str, dict]) -> dict[tuple[str, str], str]:
    rule = view["tfl.rounding.rule"]["rule"]
    quartiles = view["tfl.demog.stats"]["rule"] == "with_quartiles"
    data = data_decimals(found, row, view)
    texts = {}
    for label, summary in summaries(found, row, view).items():
        for line, names in _LINES:
            if line == "Q1, Q3" and not quartiles:
                continue
            parts = [str(summary[name]) if name == "n" else
                     shown(summary[name], decimals_of(view, _PART[name], data), rule)
                     for name in names]
            texts[(line, label)] = parts[0] if len(parts) == 1 else \
                f"{parts[0]} ({parts[1]})" if line == "Mean (SD)" else ", ".join(parts)
    return texts


def _categorical(found: Table, row: str, view: dict[str, dict]) -> dict[tuple[str, str], str]:
    rule = view["tfl.rounding.rule"]["rule"]
    percent = view["tfl.percent.format"]
    places = int(percent.get("decimals", 1))
    blank = percent["rule"] == "one_decimal_zero_blank"
    with_data = view["tfl.denominator"]["rule"] == "subjects_with_data"
    by_column = [(label, [value(record, row, view) for record in records])
                 for label, records in found.columns]
    categories = sorted({v for _, values in by_column for v in values if v is not None})
    texts = {}
    for label, values in by_column:
        total = sum(1 for v in values if v is not None) if with_data else len(values)
        for category in categories:
            count = values.count(category)
            texts[(str(category), label)] = str(count) if total == 0 or (
                count == 0 and blank) else f"{count} ({shown(100.0 * count / total, places, rule)})"
    return texts


def counts(found: Table, row: str, view: dict[str, dict]) -> list[list[int]]:
    """The table of a test of a categorical row: treatment columns by categories."""
    by_group = [[value(record, row, view) for record in records]
                for _, records in found.groups()]
    categories = sorted({v for values in by_group for v in values if v is not None})
    return [[values.count(category) for category in categories] for values in by_group]


def pvalue(found: Table, row: str, view: dict[str, dict], test: str | None = None
           ) -> float | None:
    """The p-value of a row by the test of tfl.tests.include (or `test`): the F test of a
    continuous row, the chi-square or Fisher's test of a categorical one, over the treatment
    columns; none for a row without values. Fisher's test of a table too large for an exact
    sum raises exact.TableTooLarge."""
    test = test or view["tfl.tests.include"]["rule"]
    if row in CONTINUOUS:
        return methods.anova_oneway_p(
            [[v for record in records if (v := value(record, row, view)) is not None]
             for _, records in found.groups()])
    table_of = counts(found, row, view)
    if not table_of or not table_of[0]:
        return None
    return exact.fisher_p(table_of) if test == "anova_fisher" else methods.chisq_p(table_of)


def pvalue_text(number: float | None, view: dict[str, dict]) -> str:
    """A p-value as tfl.pvalue.format shows it: below the smallest number shown, "<0.001"."""
    places = 3 if view["tfl.pvalue.format"]["rule"] == "three_decimals" else 4
    if number is None:
        return ""
    if number < 10.0 ** -places:
        return "<0." + "0" * (places - 1) + "1"
    return shown(number, places, view["tfl.rounding.rule"]["rule"])


def texts(found: Table, view: dict[str, dict]) -> dict[tuple[str, str, str], str]:
    """Every cell of the table under a view: (row, line or category, column) -> text; the
    p-value of a row has the column "p-value"."""
    cells = {("N", "", label): str(len(records)) for label, records in found.columns}
    tests = view["tfl.tests.include"]["rule"] != "none"
    for row in shown_rows(view):
        part = _continuous if row in CONTINUOUS else _categorical
        cells.update({(row, line, label): text
                      for (line, label), text in part(found, row, view).items()})
        if tests:
            try:
                cells[(row, "", "p-value")] = pvalue_text(pvalue(found, row, view), view)
            except exact.TableTooLarge:
                cells[(row, "", "p-value")] = "refused"
    return cells


def differences(found: Table, view: dict[str, dict], entry: str, other: dict
                ) -> list[tuple[str, str, str]]:
    """The cells that differ between the view and the view with `entry` set to `other`."""
    one, two = texts(found, view), texts(found, {**view, entry: other})
    return sorted(key for key in one.keys() | two.keys() if one.get(key) != two.get(key))


# ---- what the recipes share ----------------------------------------------------------------


def _now(p: probes.Planter) -> tuple[dict[str, list[dict]], Table, dict[str, dict],
                                     dict[str, Subject]]:
    """The SDTM rows of the study as it stands, its demographics table under the kit's view,
    the view, and the subjects by USUBJID. The identifiers are given again; a subject added
    later can change them, so they are read again after every addition."""
    subjects.assign_identifiers(p.ctx.design, p.people)
    tables = sdtm.build(p.ctx.design, p.people, probes._REFERENCE_DOMAINS)
    view = p.view(FAMILY)
    return tables, table(tables, view, p.ctx.design), view, {s.usubjid: s for s in p.people}


def _note(view: dict[str, dict], *needs: str, row: str | None = None) -> dict:
    """What the kit's table does not show of a probe: the probe is planted for the data."""
    missing = []
    if row is not None and row not in shown_rows(view):
        missing.append(f"the table does not show {row} (tfl.demog.rows)")
    if view["tfl.output.include"]["rule"] != "included":
        missing.append("the kit does not include the table (tfl.output.include)")
    if "quartiles" in needs and view["tfl.demog.stats"]["rule"] != "with_quartiles":
        missing.append("the table shows no quartiles (tfl.demog.stats)")
    if "tests" in needs and view["tfl.tests.include"]["rule"] == "none":
        missing.append("the table shows no p-values (tfl.tests.include)")
    if not missing:
        return {"shown": True}
    return {"shown": False, "note": "; ".join(missing) + "; planted for the data all the same"}


def _decisions(view: dict[str, dict]) -> dict[str, dict]:
    return copy.deepcopy(view)


def _arm_columns(p: probes.Planter, found: Table) -> list[tuple[str, str]]:
    """The arms other than the spared one with the label of their column, smallest column
    first."""
    pairs = [(arm, found.arms[arm]) for arm in p.others if arm in found.arms]
    if not pairs:
        raise RuntimeError("no arm besides the spared one has a column in the demographics "
                           "table")
    return sorted(pairs, key=lambda pair: (len(found.column(pair[1])), pair[0]))


def _quiet_columns(p: probes.Planter, found: Table) -> list[tuple[str, str]]:
    """The arms other than the spared one with their columns, that of the highest dose last
    (plant_socpt adds subjects to it), else smallest first."""
    highest = designs.dose_order(p.ctx.design)[-1]
    return sorted(_arm_columns(p, found), key=lambda pair: pair[0] == highest)


def _decimals(design: dict) -> dict[str, int]:
    return {test["testCode"]: int(test["decimals"]) for test in designs.vital_signs(design)}


def _screening_number(design: dict) -> float:
    return float(designs.encounters(design)[0]["visitNumber"])


def _at_screening(subject: Subject, code: str, design: dict) -> list:
    number = _screening_number(design)
    return [v for v in subject.vitals if v.code == code and v.visit_number == number]


def _on_day_1(subject: Subject, code: str) -> list:
    return [v for v in subject.vitals if v.code == code and v.date == subject.first_dose]


def _recompute_bmi(design: dict, subject: Subject) -> None:
    """The collected body mass index of every visit of a subject from its weight and height
    at that visit, as the base process derives it (`subjects.body_mass_index`)."""
    places = _decimals(design).get("BMI", 1)
    for vital in subject.vitals:
        if vital.code != "BMI":
            continue
        at = {v.code: v.value for v in subject.vitals
              if v.date == vital.date and v.visit_number == vital.visit_number}
        if at.get("WEIGHT") and at.get("HEIGHT"):
            vital.value = round(at["WEIGHT"] / (at["HEIGHT"] / 100.0) ** 2, places)


def _body(design: dict, subject: Subject, weight: float, height: float,
          screening_weight: float | None = None) -> None:
    """Give a subject a weight on its first dose date (and at screening, the same unless
    given), its other weights moved by as much, and one height at every record."""
    places = _decimals(design)
    day_1 = _on_day_1(subject, "WEIGHT")
    if not day_1:
        raise RuntimeError(f"subject {subject.key}: no weight on the first dose date")
    shift = weight - day_1[-1].value
    for vital in subject.vitals:
        if vital.code == "WEIGHT":
            vital.value = round(vital.value + shift, places["WEIGHT"])
        elif vital.code == "HEIGHT":
            vital.value = float(height)
    for vital in day_1:
        vital.value = weight
    for vital in _at_screening(subject, "WEIGHT", design):
        vital.value = weight if screening_weight is None else screening_weight
    _recompute_bmi(design, subject)


def _top_bmi(people: list[Subject]) -> float:
    """A bound above every baseline body mass index of the data under any decision: of
    the records up to the first dose date, each subject's largest weight over the square
    of its smallest height, and every collected value."""
    top = 0.0
    for subject in people:
        early = [v for v in subject.vitals
                 if subject.first_dose is None or v.date <= subject.first_dose]
        weights = [v.value for v in early if v.code == "WEIGHT"]
        heights = [v.value for v in early if v.code == "HEIGHT" and v.value > 0]
        if weights and heights:
            top = max(top, max(weights) / (min(heights) / 100.0) ** 2)
        top = max([top, *(v.value for v in early if v.code == "BMI")])
    return top


def _weight_cap(p: probes.Planter) -> float:
    """The largest weight the recipes of the body mass index give: 3 kg below the screening
    weight of weight_at_screening_and_day_1, which so stays the heaviest; without that
    probe, the largest weight of a subject that carries no probe of this module."""
    heavy = [v.value for subject in p.people if "weight_at_screening_and_day_1" in subject.probes
             for v in _at_screening(subject, "WEIGHT", p.ctx.design)]
    if heavy:
        return min(heavy) - 3.0
    return max(v.value for subject in p.people if not set(subject.probes) & set(RECIPES)
               for v in subject.vitals if v.code == "WEIGHT")


def _fit(intervals: list[tuple[float, float]], cap: float, heights: range = range(140, 201)
         ) -> tuple[float, int, float]:
    """A weight (one decimal, at most `cap`) and a height (whole centimetres) whose body mass
    index lies in one of the intervals [low, high), the shortest height first."""
    for low, high in intervals:
        for height in heights:
            square = (height / 100.0) ** 2
            for tenths in range(math.floor(low * square * 10) - 1,
                                math.ceil(high * square * 10) + 2):
                weight = tenths / 10.0
                found = weight / square
                if low <= found < high and weight <= cap:
                    return weight, height, found
    raise errors.PlantLimit(f"no weight up to {cap} kg and height give a body mass index "
                            f"in {intervals[:3]}")


# ---- age_at_cut_points ---------------------------------------------------------------------


def _age_at_cuts(p: probes.Planter) -> probes.Planted:
    """Subjects aged exactly at each cut point of the kit's age groups, a year below it and
    a year above it.

    A cut point is an age at which a group starts: 65 for lt65_ge65; 65 and 81 for
    lt65_65to80_gt80 (the group 65-80 holds 80); the stated cuts. An age outside the
    planned ages of the design (18 to 80 in a PG-FIX design) is left out and named in the
    detail: no subject is older than 80. Every pair of alternatives separates on these
    subjects: the groups are named differently ("<65", ">=65", "65-80", "<40", "40-<65",
    ...), whatever the other decisions."""
    probe = "age_at_cut_points"
    view = p.view(FAMILY)
    groups = view["demo.age.groups"]
    cuts = cut_points(groups)
    limits = p.ctx.design["studyDesign"]["population"]["plannedAge"]
    wanted = sorted({age for cut in cuts for age in (cut - 1, cut, cut + 1)})
    ages = [age for age in wanted if limits["minValue"] <= age <= limits["maxValue"]]
    keys, per_key = [], {}
    for number, age in enumerate(ages, start=1):
        subject = p.fresh(probe, number)
        subject.age = age
        keys.append(subject.key)
        per_key[subject.key] = {"age": age}
    detail = {"groups": copy.deepcopy(groups), "cut_points": cuts, "ages": ages,
              "left_out": [age for age in wanted if age not in ages], **_note(view)}
    return probes.Planted(probe, "planted", keys, detail, per_key)


def _find_ages(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]

    def check(subject: str) -> str | None:
        row = data.dm.get(subject)
        if row is None:
            return "not in DM"
        wanted = record["by_subject"][subject]["age"]
        if row["AGE"] != wanted:
            return f"AGE is {row['AGE']}, not {wanted}"
        if not row["ARMCD"] or not data.dosed(subject):
            return "not randomized and dosed"
        return None

    problems = present._each(record, check)
    ages = {data.dm[s]["AGE"] for s in record["subjects"] if s in data.dm}
    problems += [f"no subject aged {age}" for age in detail["ages"] if age not in ages]
    for cut in detail["cut_points"]:
        if cut - 1 in ages and cut in ages and \
                age_group(cut - 1, detail["groups"]) == age_group(cut, detail["groups"]):
            problems.append(f"the ages {cut - 1} and {cut} fall in one group")
    return problems


# ---- race_value_the_map_regroups -----------------------------------------------------------

# A race every map of a study names, one only the second names, one no map names
# (decisions.RACE_MAPS).
_RACES = ("WHITE", "BLACK OR AFRICAN AMERICAN", "ASIAN")


def _race_regroups(p: probes.Planter) -> probes.Planted:
    """Subjects whose races are a value the map names and a value it does not name.

    The map is the kit's, or under not_pooled the first one a study may state (the one
    P4 changes the decision to). WHITE is named by every map, BLACK OR AFRICAN AMERICAN by
    the second only, ASIAN by none: under not_pooled the race is the group (WHITE), under
    fixed_groups the map's group (White) or the other group (Other, Non-white), so every
    pair of alternatives names one of these subjects' groups differently."""
    probe = "race_value_the_map_regroups"
    view = p.view(FAMILY)
    pooling = view["demo.race.pooling"]
    mapping = pooling["map"] if pooling["rule"] == "fixed_groups" else decisions.RACE_MAPS[0]
    keys, per_key = [], {}
    for number, race in enumerate(_RACES, start=1):
        subject = p.fresh(probe, number)
        subject.race = race
        keys.append(subject.key)
        per_key[subject.key] = {"race": race}
    named = {pair["race"] for pair in mapping}
    detail = {"pooling": copy.deepcopy(pooling), "map": copy.deepcopy(mapping),
              "named": [race for race in _RACES if race in named],
              "not_named": [race for race in _RACES if race not in named], **_note(view)}
    return probes.Planted(probe, "planted", keys, detail, per_key)


def _find_races(record: dict, data: present.Data, design: dict) -> list[str]:
    def check(subject: str) -> str | None:
        row = data.dm.get(subject)
        if row is None:
            return "not in DM"
        wanted = record["by_subject"][subject]["race"]
        return None if row["RACE"] == wanted else f"RACE is {row['RACE']}, not {wanted}"

    problems = present._each(record, check)
    named = {pair["race"] for pair in record["detail"]["map"]}
    races = {data.dm[s]["RACE"] for s in record["subjects"] if s in data.dm} - {None, ""}
    if not races & named:
        problems.append("no planted race that the map names")
    if not races - named:
        problems.append("no planted race that the map does not name")
    return problems


# ---- missing_characteristic_value ----------------------------------------------------------


def _missing_value(p: probes.Planter) -> probes.Planted:
    """Subjects of the analysis set without a race, in the smallest column other than the
    spared arm's (not that of the highest dose, when there is another).

    RACE is an Expected variable of DM in SDTMIG v3.4: it may be null, and RACEGR1, a row of
    every table a study states, is then null under both rules of demo.race.pooling. The
    race is left null rather than given as NOT REPORTED or UNKNOWN (per recommendation,
    pending SME review). The percentages of the column are over its size or over its
    subjects with a race (tfl.denominator): subjects are added until, for some race group
    of the column, the two differ by three units of the last decimal shown, so that they
    still differ after later recipes add subjects to the column."""
    probe = "missing_characteristic_value"
    _, found, view, _ = _now(p)
    arm, label = _quiet_columns(p, found)[0]
    records = found.column(label)
    pooling = view["demo.race.pooling"]
    groups = Counter(g for r in records if (g := race_group(r["RACE"], pooling)) is not None)
    size, missing = len(records), len(records) - sum(groups.values())
    places = int(view["tfl.percent.format"].get("decimals", 1))
    keys, gap = [], 0.0
    for number in range(1, 7):
        subject = p.fresh(probe, number, arm=arm)
        subject.race = None   # per recommendation, pending SME review
        keys.append(subject.key)
        size, missing = size + 1, missing + 1
        gap = max((100.0 * n / (size - missing) - 100.0 * n / size for n in groups.values()),
                  default=0.0)
        if gap >= 3 * 10.0 ** -places:
            break
    detail = {"characteristic": "RACE", "row": "RACEGR1", "column": label, "arm": arm,
              "missing": len(keys), "gap": round(gap, 4), "decisions": _decisions(view),
              **_note(view)}
    return probes.Planted(probe, "planted", keys, detail)


def _find_missing(record: dict, data: present.Data, design: dict) -> list[str]:
    view = record["detail"]["decisions"]
    found = table(data.tables, view, design)
    members = {r["USUBJID"] for _, records in found.columns for r in records}

    def check(subject: str) -> str | None:
        row = data.dm.get(subject)
        if row is None:
            return "not in DM"
        if row["RACE"]:
            return f"RACE is {row['RACE']}"
        return None if subject in members else "not in a column of the analysis set"

    problems = present._each(record, check)
    other = "subjects_with_data" if view["tfl.denominator"]["rule"] == \
        "analysis_set_per_column" else "analysis_set_per_column"
    if not [key for key in differences(found, view, "tfl.denominator", {"rule": other})
            if key[0] == "RACEGR1"]:
        problems.append("the percentages of RACEGR1 are the same over the column and over "
                        "the subjects with a race")
    return problems


# ---- weight_at_screening_and_day_1 ---------------------------------------------------------


def _weight_two_records(p: probes.Planter) -> probes.Planted:
    """A subject with different weights at the screening visit and on the first dose date,
    and likewise for height.

    Its weight on the first dose date is 13 kg above the largest weight of the study so
    far, at screening 10 kg above it: it is the heaviest subject under both rules of
    demo.baseline.record, so the largest baseline weight of its column and of the total
    differs by 3 kg between them, at any decimals. Its height is 192 cm at screening
    and 194 cm on the first dose date (a height of that visit added to its records). A
    gain of 3 kg between screening and the first dose and a difference of 2 cm between
    two measurements of height are within what a study records (per recommendation,
    pending SME review). Its other weights move with the one of the first dose date; its
    collected body mass index is that of its screening weight and height."""
    probe = "weight_at_screening_and_day_1"
    view = p.view(FAMILY)
    design = p.ctx.design
    top = max(v.value for subject in p.people for v in subject.vitals if v.code == "WEIGHT")
    subject = p.fresh(probe)
    screening, day_1 = round(top + 10.0, 1), round(top + 13.0, 1)
    heights = (192.0, 194.0)
    _body(design, subject, day_1, heights[0], screening_weight=screening)
    measured = _at_screening(subject, "HEIGHT", design)
    visit = next((v for v in subject.visits if v.date == subject.first_dose), None)
    if not measured or visit is None:
        raise RuntimeError(f"probe {probe}: no height at screening or no visit on the first "
                           "dose date")
    if _on_day_1(subject, "HEIGHT"):
        for vital in _on_day_1(subject, "HEIGHT"):
            vital.value = heights[1]
    else:
        subject.vitals.append(replace(measured[-1], value=heights[1], date=visit.date,
                                      visit_number=visit.number, visit_name=visit.name,
                                      planned_day=visit.planned_day))
    detail = {"weight": {"screening": screening, "first_dose_date": day_1},
              "height": {"screening": heights[0], "first_dose_date": heights[1]},
              "screening_visit": designs.encounters(design)[0]["label"], **_note(view)}
    p.on_fresh.append(_Lighter(design, screening - 3.0).keep)
    return probes.Planted(probe, "planted", [subject.key], detail)


@dataclass
class _Lighter:
    """Keeps the subject of weight_at_screening_and_day_1 the heaviest: every subject a
    later recipe adds (`probes.Planter.on_fresh`; plant_vitals, the count probes of the
    slice and plant_socpt add them, more where the columns they size grow) has its weights
    moved down by as much, so that the largest is at most `cap`, 3 kg below the probe's
    screening weight as `_weight_cap` keeps the recipes of the body mass index, and its
    collected body mass index derived again. No such recipe reads a weight."""
    design: dict
    cap: float

    def keep(self, people: list[Subject], subject: Subject) -> None:
        weights = [v.value for v in subject.vitals if v.code == "WEIGHT" and v.value]
        if not weights or max(weights) <= self.cap:
            return
        places = _decimals(self.design).get("WEIGHT", 1)
        unit = 10.0 ** -places
        shift = math.ceil(round((max(weights) - self.cap) / unit, 6)) * unit
        for vital in subject.vitals:
            if vital.code == "WEIGHT" and vital.value:
                vital.value = round(vital.value - shift, places)
        _recompute_bmi(self.design, subject)


def _find_weight(record: dict, data: present.Data, design: dict) -> list[str]:
    visit = designs.encounters(design)[0]["label"]

    def check(subject: str) -> str | None:
        first = data.first_dose(subject)
        for test in ("WEIGHT", "HEIGHT"):
            rows = data.vitals(subject, test)
            at_screening = [r["VSSTRESN"] for r in rows if r["VISIT"] == visit]
            on_day_1 = [r["VSSTRESN"] for r in rows if present._date(r["VSDTC"]) == first]
            if not at_screening or not on_day_1 or first is None:
                return f"no {test} at screening and on the first dose date"
            if at_screening[-1] == on_day_1[-1]:
                return f"the same {test} at screening and on the first dose date"
        return None

    return present._each(record, check)


# ---- derived_bmi_with_more_decimals --------------------------------------------------------


def _bmi_values(view: dict[str, dict]) -> tuple[dict, dict]:
    """The two values of demo.bmi.rule the probe separates: derived, and derived_rounded with
    the kit's decimals (or the first a study may state)."""
    rule = view["demo.bmi.rule"]
    places = int(rule["decimals"]) if rule["rule"] == "derived_rounded" else 1
    return {"rule": "derived"}, {"rule": "derived_rounded", "decimals": places}


def _bmi_gap(found: Table, view: dict[str, dict]) -> float:
    """The largest difference between the statistics of the body mass index derived and
    rounded, in units of the last decimal the table shows of the statistic (stated
    decimals), over every column."""
    derived, rounded = _bmi_values(view)
    one = summaries(found, "BMIBL", {**view, "demo.bmi.rule": derived})
    two = summaries(found, "BMIBL", {**view, "demo.bmi.rule": rounded})
    quartiles = view["tfl.demog.stats"]["rule"] == "with_quartiles"
    gap = 0.0
    for label in one:
        for name in ("mean", "sd", "median", "q1", "q3", "min", "max"):
            first, second = one[label][name], two[label][name]
            if first is None or second is None or (name in ("q1", "q3") and not quartiles):
                continue
            gap = max(gap, abs(first - second) * 10 ** decimals_of(view, _PART[name], 0))
    return gap


def _bmi_decimals(p: probes.Planter) -> probes.Planted:
    """A subject whose baseline weight and height give a body mass index with more decimals
    than stated, the first dropped digit 5 or more.

    The body mass index is derived, or derived and rounded to `decimals` (1 or 2; the kit's,
    else 1, the value P4 sets). Relative to the data (tfl.decimals.rule) the two show
    different decimals on any data. With stated decimals the subject is the largest body
    mass index of the study by at least a unit (weight equal at screening and on the first
    dose date, so under both baseline records), and its value rounds twice to another
    largest value than once: x.4955 to x.4995 with x odd shows x as the largest value at no
    decimals and x+1 once rounded to 1 or 2 decimals (x.5 is a half; x odd rounds up under
    both rounding rules); x.y455 to x.y495 with y odd shows x.y at one decimal and x.y+0.1
    once rounded to 2 decimals. At one decimal shown and one stated no rounding of the
    largest value differs; subjects of a large body mass index are then added to a column,
    each rounded by almost half a unit in one direction, until the standard deviation (or
    another statistic) of the column differs by one and a half units of the last decimal
    shown. Weights stay below those of weight_at_screening_and_day_1, which so stays the
    heaviest subject (`_weight_cap`); a body mass index above 40 at a height of 140 cm or
    more is one a study can record (per recommendation, pending SME review).

    The subject is the largest body mass index when it is planted; a subject a later recipe
    adds may have a larger one (the planter does not keep it), and the check holds only the
    first dropped digit of the planted value (finding J6 of the first review of gen-1b)."""
    probe = "derived_bmi_with_more_decimals"
    view = p.view(FAMILY)
    design = p.ctx.design
    _, rounded = _bmi_values(view)
    places = rounded["decimals"]
    decimals = view["tfl.decimals.rule"]
    largest = None if decimals["rule"] == "relative_to_data" else int(decimals["range"])
    top, cap = _top_bmi(p.people), _weight_cap(p)
    start = math.ceil(top + 1.0)
    if largest is not None and largest >= places:
        intervals = [(q / 10 + 0.055, q / 10 + 0.095) for q in range(start * 10, start * 10 + 60)]
        pattern = "first dropped digit 5 or more"
    elif largest == 1:
        intervals = [(q / 10 + 0.0455, q / 10 + 0.0495)
                     for q in range(start * 10 + 1, start * 10 + 60, 2)]
        pattern = "x.y455 to x.y495, y odd"
    else:
        intervals = [(a + 0.4955, a + 0.4995) for a in range(start | 1, start + 20, 2)]
        pattern = "x.4955 to x.4995, x odd"
    weight, height, found_bmi = _fit(intervals, cap)
    subject = p.fresh(probe)
    _body(design, subject, weight, height)
    keys = [subject.key]
    per_key = {subject.key: {"role": "largest", "weight": weight, "height": height,
                             "bmi": round(found_bmi, 6)}}
    gap = None
    if largest is not None and largest >= places:
        for number in range(2, 14):
            _, found, _, _ = _now(p)
            gap = _bmi_gap(found, view)
            if gap >= 1.5:
                break
            sign, arm = _push_direction(p, found, view)
            low = 38.0 + 0.7 * number + (0.051 if sign > 0 else 0.041)
            weight, height, bmi = _fit([(low, low + 0.008)], cap)
            extra = p.fresh(probe, number, arm=arm)
            _body(design, extra, weight, height)
            keys.append(extra.key)
            per_key[extra.key] = {"role": "spread", "weight": weight, "height": height,
                                  "bmi": round(bmi, 6)}
        else:
            _, found, _, _ = _now(p)
            gap = _bmi_gap(found, view)
    detail = {"decimals": places, "shown_decimals_of_largest": largest, "pattern": pattern,
              "spread_subjects": len(keys) - 1, "gap": None if gap is None else round(gap, 3),
              "decisions": _decisions(view), **_note(view)}
    return probes.Planted(probe, "planted", keys, detail, per_key)


def _push_direction(p: probes.Planter, found: Table, view: dict[str, dict]) -> tuple[int, str]:
    """The arm whose column the standard deviation differs most in between the derived and
    the rounded body mass index, and the sign of that difference (+1 when none)."""
    derived, rounded = _bmi_values(view)
    one = summaries(found, "BMIBL", {**view, "demo.bmi.rule": derived})
    two = summaries(found, "BMIBL", {**view, "demo.bmi.rule": rounded})
    best = None
    for arm, label in _arm_columns(p, found):
        if one[label]["sd"] is None or two[label]["sd"] is None:
            continue
        difference = two[label]["sd"] - one[label]["sd"]
        if best is None or abs(difference) > abs(best[0]):
            best = (difference, arm)
    if best is None:
        return 1, _arm_columns(p, found)[0][0]
    return (1 if best[0] >= 0 else -1), best[1]


def _dropped_digit(number: float, places: int) -> int:
    return int(Decimal(repr(float(number))).scaleb(places + 1)) % 10


def _find_bmi_decimals(record: dict, data: present.Data, design: dict) -> list[str]:
    view = record["detail"]["decisions"]
    places = record["detail"]["decimals"]
    found = table(data.tables, view, design)
    members = {r["USUBJID"]: r for _, records in found.columns for r in records}
    record_rule = view["demo.baseline.record"]

    def check(subject: str) -> str | None:
        if record["by_subject"][subject]["role"] != "largest":
            return None
        if subject not in members:
            return "not in a column of the analysis set"
        weight = baseline(members[subject], "WEIGHT", record_rule)
        height = baseline(members[subject], "HEIGHT", record_rule)
        if weight is None or not height:
            return "no baseline weight and height"
        bmi = weight / (height / 100) ** 2
        if rounded_away(bmi, places) == bmi or _dropped_digit(bmi, places) < 5:
            return f"the body mass index {bmi!r} has no dropped digit of 5 or more at " \
                   f"{places} decimals"
        return None

    problems = present._each(record, check)
    derived, rounded = _bmi_values(view)
    if not [key for key in differences(found, {**view, "demo.bmi.rule": derived},
                                       "demo.bmi.rule", rounded) if key[0] == "BMIBL"]:
        problems.append(f"the body mass index derived and rounded to {places} decimals "
                        "shows the same cells")
    return problems


# ---- collected_bmi_differs_from_derived ----------------------------------------------------


def _collected_bmi(p: probes.Planter) -> probes.Planted:
    """A subject whose collected body mass index differs from the one derived from weight
    and height.

    Its collected value at screening is 3.5 above the largest baseline body mass index
    the study has under any rule (`_top_bmi`), rounded down to a whole number first; its
    weight and height give an ordinary one. Under as_collected the largest value of its
    column and of the total is that value; derived, rounded or not, it is at least 3
    lower, at any decimals: both pairs with as_collected separate. A collected value that
    disagrees with the weight and height of its visit is a recording error a study can
    have (per recommendation, pending SME review)."""
    probe = "collected_bmi_differs_from_derived"
    view = p.view(FAMILY)
    design = p.ctx.design
    collected = round(math.floor(_top_bmi(p.people)) + 3.5, 1)
    subject = p.fresh(probe)
    values = _at_screening(subject, "BMI", design)
    if not values:
        raise RuntimeError(f"probe {probe}: the design collects no body mass index at "
                           "screening")
    weight = _at_screening(subject, "WEIGHT", design)[-1].value
    height = _at_screening(subject, "HEIGHT", design)[-1].value
    for vital in values:
        vital.value = collected
    detail = {"collected": collected, "derived": round(weight / (height / 100) ** 2, 4),
              "decisions": _decisions(view), **_note(view)}
    return probes.Planted(probe, "planted", [subject.key], detail)


def _find_collected(record: dict, data: present.Data, design: dict) -> list[str]:
    view = record["detail"]["decisions"]
    visit = designs.encounters(design)[0]["label"]

    def check(subject: str) -> str | None:
        at = {}
        for test in ("WEIGHT", "HEIGHT", "BMI"):
            rows = [r["VSSTRESN"] for r in data.vitals(subject, test) if r["VISIT"] == visit]
            if not rows:
                return f"no {test} at screening"
            at[test] = rows[-1]
        derived = at["WEIGHT"] / (at["HEIGHT"] / 100) ** 2
        if abs(at["BMI"] - derived) < 1.0:
            return f"the collected body mass index {at['BMI']} is the derived one"
        return None

    problems = present._each(record, check)
    found = table(data.tables, view, design)
    collected = {"rule": "as_collected"}
    for other in _bmi_values(view):
        if not [key for key in differences(found, {**view, "demo.bmi.rule": collected},
                                           "demo.bmi.rule", other) if key[0] == "BMIBL"]:
            problems.append(f"the body mass index as collected and {other['rule']} show the "
                            "same cells")
    return problems


# ---- sparse_categorical_row ----------------------------------------------------------------


def _sparse_good(chisq: float | None, fisher: float | None) -> bool:
    return chisq is not None and fisher is not None and \
        min(chisq, fisher) >= _SPARSE_FLOOR and abs(chisq - fisher) >= _SPARSE_GAP


def _sparse_rows(view: dict[str, dict]) -> list[str]:
    """The rows the probe may use, the first that works taken: ETHNIC when the table shows
    it; RACEGR1 when the table shows the races unpooled; else ETHNIC, not shown."""
    rows = shown_rows(view)
    found = [row for row in ("ETHNIC",) if row in rows]
    if "RACEGR1" in rows and view["demo.race.pooling"]["rule"] == "not_pooled":
        found.append("RACEGR1")
    return found if "ETHNIC" in found else [*found, "ETHNIC"]


def _with_added(found: Table, label: str, row: str, planted: str, number: int,
                view: dict[str, dict]) -> list[list[int]]:
    """The table of the test of a row with `number` subjects of a value added to a column."""
    variable = "ETHNIC" if row == "ETHNIC" else "RACE"
    column = found.column(label)
    column.extend({"USUBJID": "", "AGE": None, "SEX": None, "RACE": None, "ETHNIC": None,
                   "start": None, "vitals": [], variable: planted} for _ in range(number))
    try:
        return counts(found, row, view)
    finally:
        del column[len(column) - number:]


def _sparse_row(p: probes.Planter) -> probes.Planted:
    """A categorical characteristic with small counts, for which the two tests give
    different p-values.

    The row is ETHNIC when the table shows it, else RACEGR1 when the table shows the races
    unpooled (under fixed_groups every group is a large one), else ETHNIC, which the
    table then does not show (the detail says so); a row whose Fisher test is too large
    for an exact sum, or near it (`_SPARSE_WALK`), is passed over. The age group and the
    sex are the rows of pvalue_below_display_limit, whose p-values are below what three
    decimals show. The
    category is a value the base process never draws, NOT REPORTED (ETHNIC; a term of
    CDISC CT), or the race it draws least, NATIVE HAWAIIAN OR OTHER PACIFIC ISLANDER
    (half a percent). Two to six subjects of it are added to one column other than the
    spared arm's (the smallest, not that of the highest dose when there is another), the
    fewest for which the chi-square and the Fisher p-value of the row over the treatment
    columns differ by 0.01 and are both at least 0.005; else the number for which they
    differ most. A category this small in one column only is where the chi-square
    approximation fails, and the gap between the tests rests mostly on its cells, which the
    subjects later recipes add do not reach (`_Hold`), so the texts of the two p-values
    still differ on the data that are written. NOT REPORTED as an ethnicity and a race
    in one arm only are per recommendation, pending SME review."""
    probe = "sparse_categorical_row"
    _, found, view, _ = _now(p)
    arm, label = _quiet_columns(p, found)[0]
    plan, fallback = None, None
    for row in _sparse_rows(view):
        variable = "ETHNIC" if row == "ETHNIC" else "RACE"
        planted = _SPARSE_VALUES[variable]
        for number in range(2, 7):
            table_of = _with_added(found, label, row, planted, number, view)
            if exact.walk_size(table_of) > _SPARSE_WALK:
                break
            try:
                tests = (methods.chisq_p(table_of), exact.fisher_p(table_of))
            except exact.TableTooLarge:
                break
            if _sparse_good(*tests):
                plan = (row, planted, number, tests)
                break
            if all(tests) and min(tests) >= _SPARSE_FLOOR and (
                    fallback is None or abs(tests[0] - tests[1]) > fallback[0]):
                fallback = (abs(tests[0] - tests[1]), (row, planted, number, tests))
        if plan:
            break
    separated = plan is not None
    plan = plan or (fallback[1] if fallback else ("ETHNIC", _SPARSE_VALUES["ETHNIC"], 2,
                                                  (None, None)))
    row, planted, number, tests = plan
    variable = "ETHNIC" if row == "ETHNIC" else "RACE"
    keys, per_key = [], {}
    for count in range(1, number + 1):
        subject = p.fresh(probe, count, arm=arm)
        setattr(subject, variable.lower(), planted)
        keys.append(subject.key)
        per_key[subject.key] = {"variable": variable, "value": planted}
    _hold(p, view).sparse = (variable.lower(), planted, _SPARSE_OTHER[variable])
    detail = {"row": row, "category": planted, "value": planted, "added": number,
              "column": label, "separated": separated,
              "p_values": {"anova_chisq": tests[0], "anova_fisher": tests[1]},
              "decisions": _decisions(view), **_note(view, "tests", row=row)}
    return probes.Planted(probe, "planted", keys, detail, per_key)


def _find_sparse(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    view = detail["decisions"]

    def check(subject: str) -> str | None:
        row = data.dm.get(subject)
        wanted = record["by_subject"][subject]
        if row is None:
            return "not in DM"
        found_value = row[wanted["variable"]]
        return None if found_value == wanted["value"] else \
            f"{wanted['variable']} is {found_value}, not {wanted['value']}"

    problems = present._each(record, check)
    found = table(data.tables, view, design)
    try:
        chisq = pvalue(found, detail["row"], view, "anova_chisq")
        fisher = pvalue(found, detail["row"], view, "anova_fisher")
    except exact.TableTooLarge:
        # Planted without p-values: every row's Fisher test was too large for an exact sum
        # (`_sparse_row`); the line says so, and the subjects are all there is to find.
        if not detail["separated"] and detail["p_values"]["anova_fisher"] is None:
            return problems
        return [*problems, f"the Fisher test of {detail['row']} is too large for an exact sum"]
    if pvalue_text(chisq, view) == pvalue_text(fisher, view):
        problems.append(f"the chi-square and the Fisher p-value of {detail['row']} show the "
                        f"same text ({chisq!r}, {fisher!r})")
    return problems


# ---- pvalue_below_display_limit ------------------------------------------------------------


def _used_tests(view: dict[str, dict]) -> tuple[str, ...]:
    """The tests of a categorical row the probe holds: the kit's, or both."""
    rule = view["tfl.tests.include"]["rule"]
    return (rule,) if rule != "none" else ("anova_chisq", "anova_fisher")


def _sex_tests(table_of: list[list[int]], used: tuple[str, ...]) -> tuple[float | None, ...]:
    return tuple(exact.fisher_p(table_of) if test == "anova_fisher" else
                 methods.chisq_p(table_of) for test in used)


def _inside(tests: tuple[float | None, ...], low: float, high: float) -> bool:
    return all(t is not None and low <= t < high for t in tests)


def _distance(tests: tuple[float | None, ...]) -> float:
    """How far the p-value of SEX farthest from the centre of the margins lies from it, on
    a log scale."""
    if not all(tests):
        return math.inf
    return max(abs(math.log(test / _CENTRE)) for test in tests)


def _pvalue_limit(p: probes.Planter) -> probes.Planted:
    """A characteristic whose p-value is below 0.001 and one whose p-value is below 0.0001.

    This recipe changes base subjects: the age and the sex of the subjects of the base
    process in the column of one arm other than the spared arm, and of the subjects of
    this module's probes in it whose age or sex the probe leaves free; both are shown in
    every table a study states (decisions.DEMOG_ROWS) and are of DM, as the probe's
    domains say; nothing else changes. The arm is one whose column no later recipe pads
    (not the highest dose, which plant_socpt pads), when the design has one, with the
    most such subjects. Their ages move towards the oldest or the youngest planned age
    (e - (e - age) * f, f from 1 down by 0.05), whichever reaches the target with fewer
    changes, and subjects of that age are added when that is not enough, until the F test
    of AGE over the treatment columns is below 0.0000001; then the sex that is the less
    frequent in the other columns is given to them one at a time, and subjects of that
    sex and age are added when every one has it, until the p-value of SEX by the kit's
    test (the chi-square and the Fisher p-value when the table shows none) is between
    0.00015 and 0.00065, else as near the middle of 0.0001 to 0.001 as the states reach.
    AGE then shows <0.001 or <0.0001, SEX <0.001 or 0.0001 to 0.0009; the margins leave
    room for subjects that later recipes add, and the planter keeps both from here on
    (`_Hold`).
    A study whose arms differ this much in age and sex is a stress test of the display,
    not a likely trial (per recommendation, pending SME review). It runs after the
    recipes whose subjects it may change."""
    probe = "pvalue_below_display_limit"
    _, found, view, by_id = _now(p)
    limits = p.ctx.design["studyDesign"]["population"]["plannedAge"]
    highest = designs.dose_order(p.ctx.design)[-1]

    def free(record: dict, which: frozenset) -> bool:
        return set(by_id[record["USUBJID"]].probes) <= which

    def changeable(label: str) -> list[dict]:
        return [r for r in found.column(label) if free(r, _FREE_SEX)]

    arm, label = min(_arm_columns(p, found), key=lambda pair: (
        pair[0] == highest, -len(changeable(pair[1])), pair[0]))
    own = sorted(changeable(label), key=lambda r: r["USUBJID"])
    aged = [r for r in own if free(r, _FREE_AGE)]
    original = {r["USUBJID"]: (r["AGE"], r["SEX"]) for r in own}
    groups = found.groups()
    column = found.column(label)

    def p_age() -> float | None:
        return methods.anova_oneway_p([[r["AGE"] for r in records if r["AGE"] is not None]
                                       for _, records in groups])

    def towards(extreme: int, factor: float) -> float | None:
        for r in aged:
            age = original[r["USUBJID"]][0]
            if age is not None:
                r["AGE"] = extreme - round((extreme - age) * factor)
        return p_age()

    def reach(extreme: int) -> tuple[bool, float, float, int]:
        """Whether the ages reach the target towards an extreme, the factor, the p-value."""
        for step in range(21):
            tested = towards(extreme, 1.0 - step / 20)
            if tested is not None and tested < _BELOW:
                return True, 1.0 - step / 20, tested, extreme
        return False, 0.0, 1.0 if tested is None else tested, extreme

    _, factor, tested, extreme = min(
        (reach(int(limits["maxValue"])), reach(int(limits["minValue"]))),
        key=lambda found: (not found[0], -found[1], found[2]))
    tested = towards(extreme, factor)
    extra: list[dict] = []
    while (tested is None or tested >= _BELOW) and len(extra) < 60:
        extra.append({"USUBJID": None, "AGE": extreme, "SEX": "FM"[len(extra) % 2]})
        column.append(extra[-1])
        tested = p_age()
    others = [r for name, records in groups if name != label for r in records]
    females = sum(1 for r in others if r["SEX"] == "F")
    target = "F" if females <= len(others) - females else "M"
    other_sex = "M" if target == "F" else "F"
    flips = [r for r in own + extra if r["SEX"] != target]
    index = [name for name, _ in groups].index(label)

    used = _used_tests(view)

    def state(flipped: int, more: int) -> tuple[float | None, ...]:
        for position, r in enumerate(flips):
            before = original[r["USUBJID"]][1] if r["USUBJID"] else other_sex
            r["SEX"] = target if position < flipped else before
        table_of = [[sum(1 for r in records if r["SEX"] == sex) for sex in ("F", "M")]
                    for _, records in groups]
        table_of[index][0 if target == "F" else 1] += more
        return _sex_tests(table_of, used)

    # Change one subject at a time, then add subjects of that sex; keep the first state
    # inside the margins, else the one nearest the centre.
    states = [(flipped, 0) for flipped in range(len(flips) + 1)] + \
        [(len(flips), more) for more in range(1, 61)]
    picked, best = None, None
    for flipped, more in states:
        tests = state(flipped, more)
        if _inside(tests, *_INSIDE):
            picked = (flipped, more)
            break
        if all(tests):
            score = _distance(tests)
            if best is None or score < best[0]:
                best = (score, (flipped, more))
        if all(t is not None and t < 1e-4 for t in tests):
            break
    chosen, more = picked or (best[1] if best else states[-1])
    tests = state(chosen, more)
    extra += [{"USUBJID": None, "AGE": extreme, "SEX": target} for _ in range(more)]
    keys, per_key = [], {}
    for r in own:
        subject = by_id[r["USUBJID"]]
        change = {}
        if r["AGE"] != original[r["USUBJID"]][0]:
            change.update(age=r["AGE"], age_was=subject.age)
            subject.age = r["AGE"]
        if r["SEX"] != original[r["USUBJID"]][1]:
            change.update(sex=r["SEX"], sex_was=subject.sex)
            subject.sex = r["SEX"]
        if change:
            keys.append(subject.key)
            per_key[subject.key] = change
    changed = len(keys)
    for number, r in enumerate(extra, start=1):
        subject = p.fresh(probe, number, arm=arm)
        subject.age, subject.sex = r["AGE"], r["SEX"]
        keys.append(subject.key)
        per_key[subject.key] = {"age": r["AGE"], "sex": r["SEX"]}
    held = _hold(p, view)
    held.sex, held.age_column, held.extreme = used, label, extreme
    detail = {"arm": arm, "column": label,
              "age": {"towards": extreme, "factor": factor, "p_value": p_age()},
              "sex": {"to": target, "p_values": dict(zip(used, tests, strict=True))},
              "subjects_changed": changed, "subjects_added": len(extra),
              "decisions": _decisions(view), **_note(view, "tests")}
    return probes.Planted(probe, "planted", keys, detail, per_key)


def _find_pvalue(record: dict, data: present.Data, design: dict) -> list[str]:
    view = record["detail"]["decisions"]

    def check(subject: str) -> str | None:
        row = data.dm.get(subject)
        if row is None:
            return "not in DM"
        wanted = record["by_subject"][subject]
        for name, variable in (("age", "AGE"), ("sex", "SEX")):
            if name in wanted and row[variable] != wanted[name]:
                return f"{variable} is {row[variable]}, not {wanted[name]}"
        return None

    problems = present._each(record, check)
    found = table(data.tables, view, design)
    age = pvalue(found, "AGE", view)
    if age is None or age >= 1e-4:
        problems.append(f"the p-value of AGE is {age!r}, not below 0.0001")
    used = view["tfl.tests.include"]["rule"]
    for test in [used] if used != "none" else ["anova_chisq", "anova_fisher"]:
        sex = pvalue(found, "SEX", view, test)
        if sex is None or not 1e-4 <= sex < 1e-3:
            problems.append(f"the p-value of SEX by {test} is {sex!r}, not between 0.0001 "
                            "and 0.001")
    return problems


# ---- group_size_separating_quantiles -------------------------------------------------------


def _quartile_texts(ages: list[float], places: int, rule: str) -> tuple[bool, bool]:
    """Whether Q1 and Q3 of these values show differently by the two quantile definitions."""
    ordered = sorted(ages)
    return tuple(shown(methods.quantile(ordered, quarters, "sas5"), places, rule) !=
                 shown(methods.quantile(ordered, quarters, "r7"), places, rule)
                 for quarters in (1, 3))


def _quartile_fill(ages: list[float], places: int, rule: str, low: int, high: int,
                   least: int) -> tuple[int, int] | None:
    """How many subjects of which age to add so that both quartiles of a column differ by
    the two definitions (or one, when no choice makes both differ): the fewest, at an age
    near a quartile."""
    ordered = sorted(ages)
    near = [methods.quantile(ordered, q, "sas5") or 50.0 for q in (1, 3)] if ordered else [50.0]
    candidates = sorted(range(low, high + 1), key=lambda g: (min(abs(g - q) for q in near), g))
    fallback = None
    for count in range(least, 4):
        if (len(ages) + count) % 4 == 1:
            continue
        for age in candidates:
            both = _quartile_texts(ages + [age] * count, places, rule)
            if all(both):
                return count, age
            if any(both) and fallback is None:
                fallback = (count, age)
    return fallback


def _quantile_groups(p: probes.Planter) -> probes.Planted:
    """A treatment group whose number of non-missing values makes the two quantile
    definitions differ, with unequal neighbouring values.

    The row is AGE: whole years, so two unequal neighbours differ by a year at least and
    the two definitions by a quarter of it at least, which every number of decimals of the
    median shows (one at least). The two definitions agree when the number of values is 1
    more than a multiple of 4. In every column of an arm other than the spared one where
    Q1 or Q3 does not differ already, and always in the smallest of them, one to three
    subjects of one age are added, the fewest and the age nearest a quartile for which
    both quartiles differ. The planter keeps a column whose quartiles differ while later
    recipes add subjects (`_Hold`)."""
    probe = "group_size_separating_quantiles"
    _, found, view, _ = _now(p)
    limits = p.ctx.design["studyDesign"]["population"]["plannedAge"]
    places = decimals_of(view, "median", 0)
    rule = view["tfl.rounding.rule"]["rule"]
    keys, per_key, columns = [], {}, {}
    number = 0
    seen: set[str] = set()
    for arm, label in _arm_columns(p, found):
        if label in seen:
            continue
        seen.add(label)
        ages = [r["AGE"] for r in found.column(label) if r["AGE"] is not None]
        first = not keys
        before = _quartile_texts(ages, places, rule)
        if not first and all(before):
            columns[label] = {"n": len(ages), "added": 0}
            continue
        choice = _quartile_fill(ages, places, rule, limits["minValue"], limits["maxValue"],
                                1)
        if choice is None:
            columns[label] = {"n": len(ages), "added": 0}
            continue
        count, age = choice
        for _ in range(count):
            number += 1
            subject = p.fresh(probe, number, arm=arm)
            subject.age = age
            keys.append(subject.key)
            per_key[subject.key] = {"age": age}
        after = _quartile_texts(ages + [age] * count, places, rule)
        columns[label] = {"n": len(ages) + count, "added": count, "age": age,
                          "q1_differs": after[0], "q3_differs": after[1]}
    _hold(p, view).quartiles = (places, rule)
    detail = {"row": "AGE", "columns": columns, "decisions": _decisions(view),
              **_note(view, "quartiles")}
    return probes.Planted(probe, "planted", keys, detail, per_key)


def _find_quantiles(record: dict, data: present.Data, design: dict) -> list[str]:
    view = {**record["detail"]["decisions"], "tfl.demog.stats": {"rule": "with_quartiles"}}

    def check(subject: str) -> str | None:
        row = data.dm.get(subject)
        if row is None:
            return "not in DM"
        wanted = record["by_subject"][subject]["age"]
        return None if row["AGE"] == wanted else f"AGE is {row['AGE']}, not {wanted}"

    problems = present._each(record, check)
    found = table(data.tables, view, design)
    other = "r7" if view["tfl.quantile.definition"]["rule"] == "sas5" else "sas5"
    if not [key for key in differences(found, view, "tfl.quantile.definition", {"rule": other})
            if key[0] == "AGE" and key[1] == "Q1, Q3"]:
        problems.append("no column of AGE shows Q1 or Q3 differently by the two definitions")
    return problems


# ---- the parts of decision 4 of ADR-048 ------------------------------------------------------
#
# The recipes that serve the adverse event summary serve every table, each for the table's own
# analysis set, grouping, rounding rule and decimals. These are the parts of three probes for
# the demographics table, logged as lines "<probe>@tfl-demographics" (`present.part_name`).


def _more_decimals(p: probes.Planter) -> probes.Planted:
    """The part of data_decimals_differ_from_stated for this table: a subject whose weight
    at every visit up to the first dose (screening, the first dose date) is collected with
    one decimal more than its test is, its last decimal not zero; its height when the table
    shows the height and not the weight, or both and the weight is the parameter of the
    probe's recipe for the vital signs table (`plant_vitals._more_decimals`), which so keeps
    the only value of its parameter with more decimals; the detail says which. When the
    table shows the weight alone and that recipe takes it as well (the third list of
    decisions.DEMOG_ROWS), the Baseline row of the weight in the vital signs table has one
    decimal more too.

    tfl.decimals.rule relative_to_data takes the decimals of the data per row ("the values
    summarized in the row"): the row of the baseline weight then has the test's decimals
    and one more, more than any decimals a study may state show for its range
    (`decisions.STATED_DECIMALS`), so the two alternatives print that row apart; every
    table a study states shows AGE (whole years) as well, which no stated decimals give
    the same as the row planted here. Its collected body mass index follows the weight.
    Per recommendation, pending SME review: a weight read with one decimal more (another
    scale at screening) is plausible data, as for the vital signs table
    (`plant_vitals._more_decimals`)."""
    probe = "data_decimals_differ_from_stated"
    from specfirst.gen import plant_vitals

    view = p.view(FAMILY)
    design = p.ctx.design
    rows = shown_rows(view)
    # The test of the probe's own recipe for the vital signs table (its first parameter):
    # left to it when the table shows the other row.
    parameters, _ = plant_vitals._scope(p)
    owned = next((code for code in parameters if code in _decimals(design)), None)
    row = min(("WEIGHTBL", "HEIGHTBL"), key=lambda name: (name not in rows, name[:-2] == owned))
    test = row[:-2]
    collected = _decimals(design)[test]
    decimals = collected + 1
    rule = view.get("tfl.decimals.rule") or {}
    stated = {name: rule[name] for name in decisions.STATED_DECIMALS} \
        if rule.get("rule") == "stated_decimals" else \
        {name: options[0] for name, options in decisions.STATED_DECIMALS.items()}
    subject = p.fresh(f"{probe}-demog")
    changed = [v for v in subject.vitals if v.code == test and subject.first_dose is not None
               and v.date <= subject.first_dose]
    if not changed:
        raise RuntimeError(f"probe {probe}: the subject has no {test} up to the first dose")
    for vital in changed:
        vital.value = round(round(vital.value, collected) + _LAST_DECIMAL * 10.0 ** -decimals,
                            decimals)
        vital.decimals = decimals
    _recompute_bmi(design, subject)
    detail = {"family": FAMILY, "row": row, "test": test, "decimals": decimals,
              "stated": stated, "beyond_stated": decimals > stated["range"],
              "decisions": _decisions(view), **_note(view, row=row)}
    return probes.Planted(probe, "planted", [subject.key], detail,
                          {subject.key: {"test": test, "decimals": decimals}})


def _find_more_decimals(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    view = detail["decisions"]
    test = detail["test"]

    def check(subject: str) -> str | None:
        first = data.first_dose(subject)
        if first is None:
            return "no first dose"
        places = [_places(r["VSSTRESC"]) for r in data.vitals(subject, test)
                  if (day := present._date(r["VSDTC"])) is not None and day <= first]
        if not places or any(found != detail["decimals"] for found in places):
            return f"the values of {test} up to the first dose have {places} decimals, not " \
                f"{detail['decimals']}"
        return None

    problems = present._each(record, check)
    if detail["shown"]:
        rule = view["tfl.decimals.rule"]
        other = {"rule": "relative_to_data"} if rule["rule"] == "stated_decimals" else \
            {"rule": "stated_decimals", **detail["stated"]}
        found = table(data.tables, view, design)
        if not [key for key in differences(found, view, "tfl.decimals.rule", other)
                if key[0] == detail["row"]]:
            problems.append(f"the row {detail['row']} shows the same under both rules of "
                            "tfl.decimals.rule")
    return problems


def _places(text: str | None) -> int:
    """The decimals of a written number."""
    if not text or "." not in text:
        return 0
    return len(text.split(".")[1])


def _zero_count(p: probes.Planter) -> probes.Planted:
    """The part of category_with_zero_count for this table: a subject whose ethnicity is
    UNKNOWN (CDISC CT, Ethnic Group), a term the base process never draws, in one column
    other than the spared arm's (the smallest, not that of the highest dose when there is
    another), so that the row of ETHNIC shows a count of zero in every other treatment
    column, with or without its percentage (tfl.percent.format). When the table shows the
    races unpooled and not the ethnicity, its race is UNKNOWN (Race) instead, in the row
    RACEGR1; else ETHNIC, which the table then does not show (the detail says so).

    No later recipe gives a subject that value: the base process draws neither, and the
    planter changes only the category of the sparse row (`_Hold.keep`). Planted before
    sparse_categorical_row, which tunes its tests on the rows as they then stand. Per
    recommendation, pending SME review: a subject who does not know an ethnicity or a race
    is recorded as UNKNOWN, a term of the codelist; a race left null stays the missing value
    of missing_characteristic_value."""
    probe = "category_with_zero_count"
    _, found, view, _ = _now(p)
    rows = shown_rows(view)
    races = "RACEGR1" in rows and view["demo.race.pooling"]["rule"] == "not_pooled"
    row, variable = ("RACEGR1", "RACE") if "ETHNIC" not in rows and races else \
        ("ETHNIC", "ETHNIC")
    arm, label = _quiet_columns(p, found)[0]
    subject = p.fresh(f"{probe}-demog", arm=arm)
    setattr(subject, variable.lower(), _ZERO_VALUE)
    detail = {"family": FAMILY, "row": row, "variable": variable, "category": _ZERO_VALUE,
              "column": label, "decisions": _decisions(view), **_note(view, row=row)}
    return probes.Planted(probe, "planted", [subject.key], detail,
                          {subject.key: {"variable": variable, "value": _ZERO_VALUE}})


def _find_zero_count(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    view = detail["decisions"]

    def check(subject: str) -> str | None:
        row = data.dm.get(subject)
        wanted = record["by_subject"][subject]
        if row is None:
            return "not in DM"
        return None if row[wanted["variable"]] == wanted["value"] else \
            f"{wanted['variable']} is {row[wanted['variable']]}, not {wanted['value']}"

    problems = present._each(record, check)
    found = table(data.tables, view, design)
    by_column = [sum(1 for r in records if value(r, detail["row"], view) == detail["category"])
                 for _, records in found.groups()]
    if not any(by_column) or all(by_column):
        problems.append(f"{detail['category']} of {detail['row']} is not in one treatment "
                        f"column and absent from another: {by_column}")
    elif detail["shown"]:
        rule = view["tfl.percent.format"]
        other = {**rule, "rule": "one_decimal_always" if rule["rule"] ==
                 "one_decimal_zero_blank" else "one_decimal_zero_blank"}
        if not [key for key in differences(found, view, "tfl.percent.format", other)
                if key[:2] == (detail["row"], detail["category"])]:
            problems.append(f"the count of zero of {detail['category']} shows the same under "
                            "both rules of tfl.percent.format")
    return problems


def _rounding_half(p: probes.Planter) -> probes.Planted:
    """The part of statistic_at_rounding_half for this table: the mean age of a column at a
    rounding half, exact in binary, at the decimals of the mean (a mean of an integer
    measurement, decision 4 of ADR-048), so that the two rounding rules print it apart.

    Planted last (`LATE`): every subject is there, so the columns are final. A mean of
    whole years lies at such a half at d decimals only when the number of ages is a
    multiple of 2**(d+1) (`probes.at_half`); the count probes made the column of the spared
    arm a multiple of 8, 16 or 32 in their own table, which is mostly the same column here.
    Of the columns (the treatment columns and the total) whose number of ages allows it,
    the one whose sum of ages lies nearest a half (then the next nearest, four sums a
    column at most): subjects in it that no line names (`probes.Planter.taken`), then
    those named only by lines that hold no age (`_ages_kept`: the probes of the other
    tables, which hold events, values and dates), then those whose ages
    pvalue_below_display_limit moved (that probe takes the column whose arm has the most
    subjects, which may be the only one of a fitting size; its line then takes their new
    ages and p-value), none added by a recipe of this table, take a year more or less in
    turn, two at most each, inside their age group (demo.age.groups) and the planned ages,
    until the sum lies there (a sum there already: one a year up, another a year down, so
    that the line names the subjects that hold it). A choice that moves what the planter
    keeps (the p-value of AGE, a column whose quartiles differ: `_Hold.ages_hold`), or that
    makes a line planted before lose what it planted (`probes.lines_hold`), is passed
    over.

    When the table's analysis set is not the one the other tables count in, no column may
    have a fitting size; then a column is given one (`_resize`): subjects who withdraw
    before any visit after day 1 (in the safety set, the randomized set but under
    randomized_with_postbaseline, and not the efficacy-evaluable set, as
    dosed_without_postbaseline_value) are added to a column of the safety or randomized
    set, or free subjects of a column of the efficacy-evaluable
    set lose what makes them evaluable (their values of the rule's test after day 1, or
    the rule's visit). A size is kept only when every line planted so far is still found
    in the data (`probes.lines_hold`). Raises RuntimeError when no column allows it. Per
    recommendation, pending SME review: an age a year or two from the drawn one is as
    plausible as it, and so are such withdrawals and missing values."""
    probe = "statistic_at_rounding_half"
    why: dict[str, str] = {}
    before = set(probes.lines_hold(p))
    planted = _half_in_columns(p, why, before)
    if planted is not None:
        return planted
    _, found, view, _ = _now(p)
    for lever in _LEVERS:
        for label, _ in found.columns:
            for arm in _arms_of(p, found, label):
                changed = _resize(p, lever, label, arm)
                if changed is None:
                    continue
                keys, per_key, undo = changed
                problems = sorted(set(probes.lines_hold(p)) - before)
                planted = None if problems else _half_in_columns(p, why, before,
                                                                 only=label)
                if planted is not None:
                    planted.keys[:0] = [key for key in keys if key not in planted.keys]
                    for key, own in per_key.items():
                        planted.per_key.setdefault(key, {}).update(own)
                    planted.detail["resized"] = {"lever": lever, "subjects": len(keys)}
                    return planted
                why[f"{label} ({lever})"] = problems[0] if problems else why.get(label, "")
                undo()
    ae = p.view("tfl-ae-summary")
    sets = (f"{view['tfl.population']['rule']} set by "
            f"{(view.get('pop.safety.grouping') or {}).get('rule')}; the summary of adverse "
            f"events: {ae['tfl.population']['rule']} by "
            f"{(ae.get('pop.safety.grouping') or {}).get('rule')}")
    raise errors.PlantLimit(f"probe {probe}: no column of the demographics table ({sets}) can "
                            "carry a mean age at a rounding half: "
                            + "; ".join(f"{label}: {text}" for label, text in why.items()))


def _half_in_columns(p: probes.Planter, why: dict[str, str], before: set[str],
                     only: str | None = None) -> probes.Planted | None:
    """`_rounding_half` on the columns as they are (`only`: one of them): the line, or None
    with the reason of each column in `why`. A move is kept only when no line planted so
    far has a problem it did not have before it (`before`, `probes.lines_hold`)."""
    probe = "statistic_at_rounding_half"
    _, found, view, by_id = _now(p)
    places = decimals_of(view, "mean", data_decimals(found, "AGE", view))
    step = 2 ** (places + 1)
    other = {"rule": _OTHER_ROUNDING[view["tfl.rounding.rule"]["rule"]]}
    limits = p.ctx.design["studyDesign"]["population"]["plannedAge"]
    low, high = int(limits["minValue"]), int(limits["maxValue"])
    groups = view["demo.age.groups"]
    held = p.__dict__.get("demog_hold")
    pvalue = next((line for line in p.results if line.probe == "pvalue_below_display_limit"),
                  None)
    kept = _ages_kept(p, pvalue)
    plans = []
    for order, (label, records) in enumerate(found.columns):
        if only is not None and label != only:
            continue
        ages = [r["AGE"] for r in records if r["AGE"] is not None]
        why[label] = f"{len(ages)} ages, not a multiple of {step}"
        if not ages or len(ages) % step:
            continue
        total = sum(ages)
        # The shifts that put the sum at a half, the smallest first: up to the four nearest,
        # as far as the ages can move (two years each).
        shifts = sorted((delta for delta in range(-_AGE_STEP * len(ages),
                                                  _AGE_STEP * len(ages) + 1)
                         if probes.at_half(Fraction(total + delta, len(ages)), places)),
                        key=lambda delta: (abs(delta), delta))[:_SHIFTS]
        why[label] = f"{len(ages)} ages, no sum at a half"
        if not shifts:
            continue
        # Subjects no line names first, then those named by lines that hold no age, then
        # those whose ages the p-value probe moved (its line takes their new ages, below).
        free = sorted((by_id[r["USUBJID"]] for r in records
                       if r["AGE"] is not None and by_id[r["USUBJID"]].key not in kept
                       and not _of_this_table(by_id[r["USUBJID"]])),
                      key=lambda s: (s.key in p.taken, pvalue is not None
                                     and s.key in pvalue.per_key, s.usubjid))
        plans += [(abs(shift), order, label, shift, free, len(ages)) for shift in shifts]
    for _, _, label, shift, free, size in sorted(plans, key=lambda plan: plan[:2]):
        moved = _move_ages(free, shift, groups, low, high)
        why[label] = f"{size} ages, {len(free)} free subjects cannot move the sum by {shift}"
        if moved is None:
            continue
        _, after, _, _ = _now(p)
        apart = ("AGE", "Mean (SD)", label) in differences(after, view, "tfl.rounding.rule",
                                                           other)
        why[label] = f"{size} ages, sum moved by {shift}: " + (
            "the ages no longer keep what the planter keeps" if apart
            else "the two rules print the mean alike")
        if apart and (held is None or held.ages_hold(p.people)):
            ages = [r["AGE"] for r in after.column(label) if r["AGE"] is not None]
            kept_line = None
            if pvalue is not None:
                kept_line = (pvalue.detail["age"]["p_value"],
                             {s.key: pvalue.per_key[s.key]["age"] for s, _ in moved
                              if "age" in pvalue.per_key.get(s.key, {})})
                for key in kept_line[1]:
                    pvalue.per_key[key]["age"] = next(s.age for s, _ in moved if s.key == key)
                pvalue.detail["age"]["p_value"] = methods.anova_oneway_p(
                    [[r["AGE"] for r in rows if r["AGE"] is not None]
                     for _, rows in after.groups()])
            lost = sorted(set(probes.lines_hold(p)) - before)
            if lost:
                why[label] = f"{size} ages, sum moved by {shift}: a line planted before " \
                    f"is lost ({lost[0][:120]})"
                if kept_line is not None:
                    pvalue.detail["age"]["p_value"] = kept_line[0]
                    for key, age in kept_line[1].items():
                        pvalue.per_key[key]["age"] = age
                for subject, age in moved:
                    subject.age = age
                continue
            detail = {"family": FAMILY, "row": "AGE", "column": label, "n": size,
                      "sum": sum(ages), "mean": str(Fraction(sum(ages), size)),
                      "decimals": places, "decisions": _decisions(view), **_note(view)}
            return probes.Planted(probe, "planted", [s.key for s, _ in moved], detail,
                                  {s.key: {"age": s.age, "drawn": age} for s, age in moved})
        for subject, age in moved:
            subject.age = age
    return None


def _arms_of(p: probes.Planter, found: Table, label: str) -> list[str]:
    """The arms whose subjects stand in a column: its own, or for the total every arm, the
    arms other than the spared one first."""
    own = [arm for arm, name in found.arms.items() if name == label]
    return own or [*[arm for arm in p.others if arm in found.arms],
                   *[arm for arm in found.arms if arm not in p.others]]


def _resize(p: probes.Planter, lever: str, label: str, arm: str
            ) -> tuple[list[str], dict[str, dict], Callable[[], None]] | None:
    """Give a column of the demographics table a number of ages that a mean at a half needs
    (`_rounding_half`), by `lever` through the subjects of `arm`: the keys of the subjects
    it adds or changes, what each line says of them, and how to undo it; None when the
    lever does not apply to the table's analysis set or cannot give the size.

    "withdrawn": subjects of the arm who withdraw on day 3 to 5, before any visit after
    day 1 (stage `p.fresh` with `stop_day`), in the safety and the randomized set and not
    in the efficacy-evaluable set; for a table of the safety or the randomized set.
    "not_evaluable": free subjects of the column (no line names them) lose their values of
    the test of pop.efficacy.rule after day 1 (baseline_and_postbaseline) or the visit
    the rule names (attended_visit); for a table of the efficacy-evaluable set."""
    probe = "statistic_at_rounding_half"
    _, found, view, by_id = _now(p)
    places = decimals_of(view, "mean", data_decimals(found, "AGE", view))
    step = 2 ** (places + 1)
    size = sum(1 for r in found.column(label) if r["AGE"] is not None)
    population = view["tfl.population"]["rule"]
    if lever == "withdrawn":
        count = -size % step
        # Under randomized_with_postbaseline a subject without a value after day 1 is not
        # in the randomized set.
        if population not in ("safety", "randomized") or not count or \
                population == "randomized" and (view.get("pop.randomized.rule") or {}).get(
                    "rule") == "randomized_with_postbaseline":
            return None
        stop = p.rng.child(probe, "withdrawn").between(3, 5)
        added = [p.fresh(f"{probe}-withdrawn", number, arm=arm, stop_day=stop,
                         reason="WITHDRAWAL BY SUBJECT") for number in range(1, count + 1)]

        def undo_added() -> None:
            for subject in added:
                p.people.remove(subject)

        return ([s.key for s in added],
                {s.key: {"added": "withdrawn", "stop_day": stop} for s in added}, undo_added)
    rule = view.get("pop.efficacy.rule") or {}
    count = size % step
    if population != "efficacy" or not count or \
            rule.get("rule") not in ("baseline_and_postbaseline", "attended_visit"):
        return None
    taken: list[tuple[Subject, list, list]] = []   # subject, its vitals and visits before
    for r in sorted(found.column(label), key=lambda r: r["USUBJID"]):
        subject = by_id[r["USUBJID"]]
        if len(taken) == count:
            break
        if subject.probes or subject.key in p.taken or subject.planned_arm != arm and \
                subject.actual_arm != arm or subject.first_dose is None:
            continue
        if rule["rule"] == "baseline_and_postbaseline":
            gone = [v for v in subject.vitals
                    if v.code == rule["test"] and v.date > subject.first_dose]
            visits: list = []
        else:
            visits = [v for v in subject.visits if v.name == rule["visit"]]
            gone = [v for v in subject.vitals if v.visit_name == rule["visit"]]
        if not gone and not visits:
            continue
        taken.append((subject, subject.vitals, subject.visits))
        subject.vitals = [v for v in subject.vitals if all(v is not g for g in gone)]
        subject.visits = [v for v in subject.visits if all(v is not g for g in visits)]
    said = {"left": "efficacy", **({"test": rule["test"]}
                                   if rule["rule"] == "baseline_and_postbaseline"
                                   else {"visit": rule["visit"]})}

    def undo_taken() -> None:
        for subject, vitals, visits in taken:
            subject.vitals, subject.visits = vitals, visits

    if len(taken) < count:
        undo_taken()
        return None
    return [s.key for s, _, _ in taken], {s.key: dict(said) for s, _, _ in taken}, undo_taken


def _part_name(line: probes.Planted) -> str:
    family = line.detail.get("family")
    return f"{line.probe}@{family}" if family else line.probe


def _of_this_table(subject: Subject) -> bool:
    """Whether a recipe of this table (a probe or a part) added the subject."""
    names = {name.split("@")[0] for name in FINDERS}
    return any(probe.removesuffix("-demog") in names for probe in subject.probes)


def _ages_kept(p: probes.Planter, pvalue: probes.Planted | None) -> set[str]:
    """The subjects whose ages a line planted so far holds: those a line of this table names
    (but pvalue_below_display_limit, whose line `_rounding_half` updates), and those whose
    own detail in any line names an age. The lines of the other tables hold events, values
    of vital signs and dates, not ages."""
    return {key for line in p.results if line is not pvalue for key in line.keys
            if _part_name(line) in FINDERS or "age" in line.per_key.get(key, {})}


def _move_ages(free: list[Subject], shift: int, groups: dict, low: int, high: int
               ) -> list[tuple[Subject, int]] | None:
    """Move the ages of the subjects by `shift` years in all, a year each in turn and
    `_AGE_STEP` at most each, inside their age group and [low, high]: the subjects moved,
    each with its former age, or None (nothing moved) when they cannot take it all. A shift
    of zero moves two subjects, one a year up and one a year down, so that the line names
    subjects whose ages hold the half."""
    former = {subject.key: subject.age for subject in free}
    moved: list[tuple[Subject, int]] = []

    def fits(subject: Subject, age: int) -> bool:
        return low <= age <= high and \
            age_group(age, groups) == age_group(former[subject.key], groups)

    def move(subject: Subject, sign: int) -> None:
        if subject.age == former[subject.key]:
            moved.append((subject, former[subject.key]))
        subject.age += sign

    if shift == 0:
        up = next((s for s in free if fits(s, s.age + 1)), None)
        down = next((s for s in free if s is not up and fits(s, s.age - 1)), None)
        if up is None or down is None:
            return None
        move(up, 1)
        move(down, -1)
        return moved
    sign = 1 if shift > 0 else -1
    left = abs(shift)
    for _ in range(_AGE_STEP):
        for subject in free:
            if left and fits(subject, subject.age + sign):
                move(subject, sign)
                left -= 1
    if left:
        for subject, age in moved:
            subject.age = age
        return None
    return moved


def _find_rounding_half(record: dict, data: present.Data, design: dict) -> list[str]:
    detail = record["detail"]
    view = detail["decisions"]

    def check(subject: str) -> str | None:
        row = data.dm.get(subject)
        if row is None:
            return "not in DM"
        own = record["by_subject"][subject]
        if "age" in own and row["AGE"] != own["age"]:
            return f"AGE is {row['AGE']}, not {own['age']}"
        first = data.first_dose(subject)
        if own.get("added") == "withdrawn" and (first is None or any(
                (d := present._date(r["VSDTC"])) and d > first for r in data.vitals(subject))):
            return "a value of the vital signs after the first dose, or no first dose"
        if own.get("left") == "efficacy" and "test" in own and any(
                (d := present._date(r["VSDTC"])) and first and d > first
                for r in data.vitals(subject, own["test"])):
            return f"a value of {own['test']} after the first dose"
        if own.get("left") == "efficacy" and "visit" in own and any(
                r["VISIT"] == own["visit"] for r in data.rows("SV", subject)):
            return f"a visit {own['visit']}"
        return None

    problems = present._each(record, check)
    found = table(data.tables, view, design)
    ages = [r["AGE"] for r in found.column(detail["column"]) if r["AGE"] is not None]
    if not ages or not probes.at_half(Fraction(sum(ages), len(ages)), detail["decimals"]):
        problems.append(f"the mean age of {detail['column']} ({sum(ages)} / {len(ages)}) is "
                        f"not at a rounding half at {detail['decimals']} decimals")
    other = {"rule": _OTHER_ROUNDING[view["tfl.rounding.rule"]["rule"]]}
    if ("AGE", "Mean (SD)", detail["column"]) not in differences(found, view,
                                                                 "tfl.rounding.rule", other):
        problems.append(f"the mean age of {detail['column']} shows the same under both rules "
                        "of tfl.rounding.rule")
    return problems


# ---- what the planter keeps ----------------------------------------------------------------


@dataclass
class _Hold:
    """What the planter of a study keeps of the probes of this module while the recipes
    after them add subjects (`_hold`): the p-values of AGE and SEX of
    pvalue_below_display_limit, a column whose quartiles differ by the two definitions
    (group_size_separating_quantiles), and the planted category of sparse_categorical_row.

    A subject counts in the column of its arm (actual or planned, as the table groups it);
    the subjects of the study when the planter began to keep count where the table put
    them then."""

    labels: list[str]                   # the treatment columns
    column_of: dict[str, str | None]    # subject key -> its column (None: not in the table)
    arms: dict[str, str]                # arm code -> the label of its column
    actual: bool                        # the table groups by actual treatment
    youngest: int
    oldest: int
    sex: tuple[str, ...] = ()           # keep these p-values of SEX inside _INSIDE
    age_column: str | None = None       # keep the p-value of AGE below _HELD_AGE
    extreme: int = 0                    # the age the subjects of that column were moved to
    quartiles: tuple[int, str] | None = None    # keep a column's quartiles differing
    sparse: tuple[str, str, str] | None = None  # (attribute, planted value, other value)

    def label_of(self, subject: Subject) -> str | None:
        if subject.key in self.column_of:
            return self.column_of[subject.key]
        return self.arms.get(subject.actual_arm if self.actual else subject.planned_arm)

    def keep(self, people: list[Subject], subject: Subject) -> None:
        """Give a subject a later recipe adds another value where its drawn one would
        move a kept property: another race or ethnicity than the planted sparse category,
        the age the p-value of AGE and a differing quartile need, the sex that keeps the
        p-values of SEX inside their margins."""
        label = self.label_of(subject)
        if label not in self.labels:
            return
        if self.sparse and getattr(subject, self.sparse[0]) == self.sparse[1]:
            setattr(subject, self.sparse[0], self.sparse[2])
        columns: dict[str, list[Subject]] = {name: [] for name in self.labels}
        for person in people:
            where = self.label_of(person)
            if person is not subject and where in columns:
                columns[where].append(person)
        if self.age_column or self.quartiles:
            subject.age = self._age(columns, label, subject.age)
        if self.sex and subject.sex in ("F", "M"):
            subject.sex = self._sex(columns, label, subject.sex)

    def ages_hold(self, people: list[Subject]) -> bool:
        """Whether the ages of the study keep what the planter keeps of them: the p-value of
        AGE below `_HELD_AGE`, a column whose quartiles differ by the two definitions."""
        ages: dict[str, list[int]] = {name: [] for name in self.labels}
        for person in people:
            where = self.label_of(person)
            if where in ages and person.age is not None:
                ages[where].append(person.age)
        if self.age_column:
            found = methods.anova_oneway_p(list(ages.values()))
            if found is None or found >= _HELD_AGE:
                return False
        return not self.quartiles or any(
            any(_quartile_texts(values, *self.quartiles)) for values in ages.values())

    def _age(self, columns: dict[str, list[Subject]], label: str, drawn: int | None
             ) -> int | None:
        ages = {name: [s.age for s in people if s.age is not None]
                for name, people in columns.items()}

        def good(age: int) -> bool:
            ages[label].append(age)
            try:
                if self.age_column:
                    found = methods.anova_oneway_p(list(ages.values()))
                    if found is None or found >= _HELD_AGE:
                        return False
                return not self.quartiles or any(
                    any(_quartile_texts(values, *self.quartiles)) for values in ages.values())
            finally:
                ages[label].pop()

        if drawn is not None and good(drawn):
            return drawn
        first = self.extreme if self.age_column else self.oldest
        near = drawn if drawn is not None else first
        order = [first, *sorted(range(self.youngest, self.oldest + 1),
                                key=lambda age: (abs(age - near), age))]
        return next((age for age in order if good(age)), drawn)

    def _sex(self, columns: dict[str, list[Subject]], label: str, drawn: str) -> str:
        table_of = [[sum(1 for s in columns[name] if s.sex == sex) for sex in "FM"]
                    for name in self.labels]
        tests = {}
        for sex in "FM":
            table_of[self.labels.index(label)]["FM".index(sex)] += 1
            tests[sex] = _sex_tests(table_of, self.sex)
            table_of[self.labels.index(label)]["FM".index(sex)] -= 1
        if _inside(tests[drawn], *_INSIDE):
            return drawn
        return min("FM", key=lambda sex: (_distance(tests[sex]), sex != drawn))


def _hold(p: probes.Planter, view: dict[str, dict]) -> _Hold:
    """What the planter keeps; the first call makes every later subject of the study pass
    through `_Hold.keep` (`probes.Planter.on_fresh`).

    The recipes planted after this module (plant_vitals, the count probes of the slice,
    plant_socpt: `probes.all_recipes`) add subjects by `Planter.fresh`, tens of them in one
    column in some studies, whose ages, sexes, races and ethnicities are drawn: they would
    move the p-values and quartiles that the recipes of this module tune on whole columns.
    After the first call the planter lets `_Hold.keep` change, of every subject it adds,
    what would move a kept property. No recipe of the
    slice, of plant_vitals or of plant_socpt reads the age, the sex, the race or the
    ethnicity of its subjects. This reaches into the subjects of other families; planting
    these probes after every recipe that adds subjects would not, but plant_socpt sizes
    the column of the highest dose for its own probes, and these recipes add subjects to
    that column when the design has no other besides the spared arm's."""
    held = p.__dict__.get("demog_hold")
    if held is not None:
        return held
    _, found, _, by_id = _now(p)
    limits = p.ctx.design["studyDesign"]["population"]["plannedAge"]
    column_of: dict[str, str | None] = {subject.key: None for subject in p.people}
    column_of.update({by_id[r["USUBJID"]].key: label for label, records in found.groups()
                      for r in records})
    actual = view["tfl.population"]["rule"] == "safety" and \
        (view.get("pop.safety.grouping") or {}).get("rule") == "actual"
    held = _Hold([label for label, _ in found.groups()], column_of, dict(found.arms), actual,
                 int(limits["minValue"]), int(limits["maxValue"]))
    p.on_fresh.append(held.keep)
    p.__dict__["demog_hold"] = held
    return held


RECIPES: dict[str, Callable[[probes.Planter], probes.Planted | None]] = {
    "age_at_cut_points": _age_at_cuts,
    "race_value_the_map_regroups": _race_regroups,
    "missing_characteristic_value": _missing_value,
    "weight_at_screening_and_day_1": _weight_two_records,
    "derived_bmi_with_more_decimals": _bmi_decimals,
    "collected_bmi_differs_from_derived": _collected_bmi,
    "data_decimals_differ_from_stated@tfl-demographics": _more_decimals,
    "category_with_zero_count@tfl-demographics": _zero_count,
    "sparse_categorical_row": _sparse_row,
    "pvalue_below_display_limit": _pvalue_limit,
    "group_size_separating_quantiles": _quantile_groups,
}
FINDERS: dict[str, Callable] = {
    "age_at_cut_points": _find_ages,
    "race_value_the_map_regroups": _find_races,
    "missing_characteristic_value": _find_missing,
    "weight_at_screening_and_day_1": _find_weight,
    "derived_bmi_with_more_decimals": _find_bmi_decimals,
    "collected_bmi_differs_from_derived": _find_collected,
    "sparse_categorical_row": _find_sparse,
    "pvalue_below_display_limit": _find_pvalue,
    "group_size_separating_quantiles": _find_quantiles,
    "data_decimals_differ_from_stated@tfl-demographics": _find_more_decimals,
    "category_with_zero_count@tfl-demographics": _find_zero_count,
    "statistic_at_rounding_half@tfl-demographics": _find_rounding_half,
}
# The parts planted after every recipe that adds subjects (`probes.all_recipes`).
LATE: dict[str, Callable[[probes.Planter], probes.Planted | None]] = {
    "statistic_at_rounding_half@tfl-demographics": _rounding_half,
}
# The probes whose property rests on whole columns: tuned on the data as they stand when
# they run, and kept by the planter from then on (`_Hold`). Planted after every recipe that
# adds subjects they would need no keeping (see the module's docstring).
LAST = ("missing_characteristic_value", "sparse_categorical_row", "pvalue_below_display_limit",
        "group_size_separating_quantiles")
