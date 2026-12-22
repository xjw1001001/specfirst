"""The hand calculation of the demographics table (P2).

The reference of a kit of the scope m1 for the family tfl-demographics
(docs/decisions/ADR-048.md, decision 5): SDTM rows and the view of the
decision vector in, the texts of the table out, with no part of the machine
in between. The analysis set and the columns come from
specfirst.gen.reference, as for the adverse event summary; the treatment
start date of a subject too (`reference.people`).

The subject-level values, by the words of the entries of mod-demographics:

    AGE       DM.AGE
    AGEGR1    the age group of demo.age.groups
    SEX       DM.SEX
    RACEGR1   DM.RACE, or its group of demo.race.pooling
    ETHNIC    DM.ETHNIC
    WEIGHTBL  the baseline record of demo.baseline.record, VSTESTCD WEIGHT
    HEIGHTBL  the same, VSTESTCD HEIGHT
    BMIBL     demo.bmi.rule: weight / (height / 100) ** 2, at full precision or
              rounded; or the collected BMI by the baseline record

The table, as the house standard open-default@3 lays it out
(layout/demographics.yaml, ars/demographics.yaml) and the catalog states it:

    header      (N=n) per column; with tests an empty cell under "p-value"
    continuous  n; Mean (SD); Median; Q1, Q3 (tfl.demog.stats with_quartiles);
                Min, Max. Decimals by tfl.decimals.rule
    categorical one row per category that a member has, A to Z: the count and
                its percentage (tfl.percent.format) of the column
                (tfl.denominator: the analysis set, or the subjects with a value)

The characteristics follow tfl.demog.rows. With tests (tfl.tests.include),
one p-value per characteristic stands in its first row: one-way analysis of
variance for a continuous one, chi-square or Fisher's exact test for a
categorical one, over the treatment columns (not the total), printed by
tfl.pvalue.format.

Everything is exact (Fraction) up to the tails of the F and chi-square
distributions, which scipy gives; Fisher's exact test is
`specfirst.gen.exact`, held to R and scipy on its own (ADR-048, decision 5).
A standard deviation is rounded by comparing squares, without a float.

Readings where the words leave a choice are marked READING; each is per
recommendation, pending SME review.
"""

from __future__ import annotations

import math
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from fractions import Fraction

from specfirst.gen import exact, reference
from specfirst.gen.reference import CannotCalculate, Person, Table, Tables, Values

LABELS = {"AGE": "Age (years)", "AGEGR1": "Age group", "SEX": "Sex", "RACEGR1": "Race",
          "ETHNIC": "Ethnicity", "HEIGHTBL": "Height (cm)", "WEIGHTBL": "Weight (kg)",
          "BMIBL": "Body mass index (kg/m2)"}   # copied from ars/demographics.yaml
CONTINUOUS = ("AGE", "HEIGHTBL", "WEIGHTBL", "BMIBL")
PVALUE = "p-value"
# READING: the decimals of a value that is not a decimal of at most this many places
# (a body mass index at full precision) are those of the value rounded to it. The
# catalog does not say; it is the machine's convention (DATA_DECIMALS of the result
# engine), written again here.
DATA_DECIMALS = 9
# tfl.decimals.rule relative_to_data: "the mean and the median have one more decimal
# than the data, the standard deviation has two more, and the minimum and the maximum
# have as many as the data". Quartiles are shown as the median is.
RELATIVE = {"mean": 1, "sd": 2, "median": 1, "range": 0}

Number = Fraction | None


# ---- numbers ---------------------------------------------------------------------------


def number(value: object) -> Number:
    """A number of the data as the exact decimal it is written as; None when missing."""
    if value is None or value == "" or isinstance(value, bool):
        return None
    if isinstance(value, float):
        return None if math.isnan(value) else Fraction(repr(value))
    if isinstance(value, int):
        return Fraction(value)
    raise CannotCalculate(f"a number is expected, not {value!r}")


def data_decimals(value: Fraction) -> int:
    """The decimals of one value of the data (tfl.decimals.rule, relative_to_data)."""
    for decimals in range(DATA_DECIMALS + 1):
        if (value * 10 ** decimals).denominator == 1:
            return decimals
    text = reference.rounded(abs(value), DATA_DECIMALS, "half_even").rstrip("0")
    return len(text.partition(".")[2])


# P2 at an exact half (ADR-048, amendment of gen-2c): within `other_side_of_halves`, a
# value that lies exactly on a half at its shown decimals is shown as the other neighbour.
_OTHER_SIDE: ContextVar[bool] = ContextVar("other_side_of_halves", default=False)


@contextmanager
def other_side_of_halves() -> Iterator[None]:
    """Within it, `shown` and `sqrt_shown` give a value that lies exactly on a half at the
    shown decimals the other neighbour of that half than the rounding rule gives: what the
    engines print for a double just across the half. Only the exact fraction decides
    whether a value is on a half; every other value is shown as always."""
    token = _OTHER_SIDE.set(True)
    try:
        yield
    finally:
        _OTHER_SIDE.reset(token)


def on_half(value: Fraction, decimals: int) -> bool:
    """Whether an exact fraction lies on a half at `decimals` decimals (0.125 at two)."""
    return (abs(value) * 10 ** decimals).denominator == 2


def _digits(whole: int, decimals: int) -> str:
    text = str(whole).rjust(decimals + 1, "0")
    return text if decimals == 0 else f"{text[:-decimals]}.{text[-decimals:]}"


def shown(value: Number, decimals: int, rule: str) -> str:
    """display.pattern for the mask of `decimals` decimals ("XX.XX", "XX"): rounded by
    tfl.rounding.rule, padded on the left to the mask when it has a point; the empty text
    when missing (the layout's `missing`)."""
    if value is None:
        return ""
    digits = reference.rounded(abs(value), decimals, rule)
    if _OTHER_SIDE.get() and on_half(value, decimals):
        low = math.floor(abs(value) * 10 ** decimals)
        chosen = int(digits.replace(".", ""))
        digits = _digits(low if chosen == low + 1 else low + 1, decimals)
    sign = "-" if value < 0 and digits.strip("0.") else ""   # a zero has no sign
    return sign + (digits.rjust(decimals + 3) if decimals else digits)


def sqrt_shown(square: Number, decimals: int, rule: str) -> str:
    """`shown` of the square root of an exact fraction >= 0, rounded without a float: the
    integer m nearest to sqrt(square) * 10 ** decimals satisfies (2m - 1)^2 <= 4s <
    (2m + 1)^2 for s = square * 10 ** (2 * decimals); 4s == (2m - 1)^2 is a tie."""
    if square is None:
        return ""
    if square < 0:
        raise CannotCalculate(f"the square root of {square}")
    if rule not in ("half_away_from_zero", "half_even"):
        raise CannotCalculate(f"tfl.rounding.rule: {rule}")
    four = 4 * square * 10 ** (2 * decimals)
    upper = (math.isqrt(math.floor(four)) + 1) // 2
    whole = upper
    tie = bool(upper) and four == (2 * upper - 1) ** 2
    if tie and rule == "half_even" and upper % 2 == 1:
        whole -= 1   # a tie, to the even neighbour
    if tie and _OTHER_SIDE.get():   # the other neighbour of the tie (`other_side_of_halves`)
        whole = upper - 1 if whole == upper else upper
    text = str(whole).rjust(decimals + 1, "0")
    if decimals:
        text = f"{text[:-decimals]}.{text[-decimals:]}".rjust(decimals + 3)
    return text


def quantile(ordered: list[Fraction], p: Fraction, definition: str) -> Number:
    """The quantile at p of sorted values (summary.continuous: sas5 or r7)."""
    n = len(ordered)
    if n == 0:
        return None
    if definition == "sas5":
        j, g = divmod(n * p, 1)
        j = int(j)
        return ordered[j] if g > 0 else (ordered[j - 1] + ordered[j]) / 2
    if definition == "r7":
        j, g = divmod((n - 1) * p, 1)
        j = int(j)
        return ordered[j] if g == 0 else ordered[j] + g * (ordered[j + 1] - ordered[j])
    raise CannotCalculate(f"tfl.quantile.definition: {definition}")


def summary(found: list[Fraction], definition: str) -> dict[str, Number]:
    """n, mean, the variance (the square of the standard deviation), median, quartiles,
    minimum and maximum of a column's values."""
    n = len(found)
    ordered = sorted(found)
    mean = sum(found, Fraction(0)) / n if n else None
    variance = None
    if n >= 2:
        variance = (Fraction(0) if ordered[0] == ordered[-1] else
                    sum(((x - mean) ** 2 for x in found), Fraction(0)) / (n - 1))
    return {"n": Fraction(n), "mean": mean, "variance": variance,
            "median": quantile(ordered, Fraction(1, 2), definition),
            "q1": quantile(ordered, Fraction(1, 4), definition),
            "q3": quantile(ordered, Fraction(3, 4), definition),
            "min": ordered[0] if n else None, "max": ordered[-1] if n else None}


# ---- tests -----------------------------------------------------------------------------


def anova_p(groups: list[list[Fraction]]) -> float | None:
    """test.anova.oneway: the p-value of the F test over the groups with values."""
    groups = [group for group in groups if group]
    k, total = len(groups), sum(len(group) for group in groups)
    if k < 2 or total - k < 1:
        return None
    if all(min(group) == max(group) for group in groups):
        # No group holds two different values: SSW is 0.
        return None if len({group[0] for group in groups}) == 1 else 0.0
    grand = sum((sum(group, Fraction(0)) for group in groups), Fraction(0)) / total
    means = [sum(group, Fraction(0)) / len(group) for group in groups]
    between = sum((len(group) * (mean - grand) ** 2 for group, mean in zip(
        groups, means, strict=True)), Fraction(0))
    within = sum((sum(((x - mean) ** 2 for x in group), Fraction(0)) for group, mean in zip(
        groups, means, strict=True)), Fraction(0))
    statistic = (between / (k - 1)) / (within / (total - k))
    from scipy import stats
    return float(stats.f.sf(float(statistic), k - 1, total - k))


def chisq_p(table: list[list[int]]) -> float | None:
    """test.chisq: no continuity correction; empty rows and columns left out."""
    rows = exact.without_empty(table)
    if len(rows) < 2 or len(rows[0]) < 2:
        return None
    totals = [sum(row) for row in rows]
    columns = [sum(column) for column in zip(*rows, strict=True)]
    total = sum(totals)
    statistic = Fraction(0)
    for row, row_total in zip(rows, totals, strict=True):
        for count, column_total in zip(row, columns, strict=True):
            expected = Fraction(row_total * column_total, total)
            statistic += (count - expected) ** 2 / expected
    from scipy import stats
    return float(stats.chi2.sf(float(statistic), (len(rows) - 1) * (len(columns) - 1)))


def fisher_p(table: list[list[int]], label: str) -> float | None:
    try:
        return exact.fisher_p(table)
    except exact.TableTooLarge as error:
        raise CannotCalculate(f"{label}: {error}") from error


def pvalue_text(p: float | None, values: Values) -> str:
    """tfl.pvalue.format: three or four decimals, and a value below the smallest shown as
    "<0.001" or "<0.0001". Rounded by tfl.rounding.rule as the number it is written as."""
    rule = values["tfl.pvalue.format"]["rule"]
    decimals = {"three_decimals": 3, "four_decimals": 4}.get(rule)
    if decimals is None:
        raise CannotCalculate(f"tfl.pvalue.format: {rule}")
    if p is None:
        return ""
    if p < 10.0 ** -decimals:
        return "<" + "0." + "0" * (decimals - 1) + "1"
    digits = reference.rounded(Fraction(repr(p)), decimals, values["tfl.rounding.rule"]["rule"])
    return digits.rjust(decimals + 2)


# ---- the subject-level values ----------------------------------------------------------


def _text(value: object) -> str | None:
    return value if isinstance(value, str) and value != "" else None


def _baseline(person: Person, records: list[dict], test: str, values: Values) -> Number:
    """The baseline value of one vital sign test (demo.baseline.record)."""
    found = [record for record in records if record.get("VSTESTCD") == test
             and number(record.get("VSSTRESN")) is not None]
    rule = values["demo.baseline.record"]
    if rule["rule"] == "at_visit":
        found = [record for record in found if record.get("VISIT") == rule["visit"]]
        best = max(found, key=lambda record: record["VSSEQ"], default=None)
    elif rule["rule"] == "last_on_or_before_first_dose":
        if person.start is None:
            return None
        dated = [(reference.full_date(record.get("VSDTC")), record) for record in found]
        # A value on the treatment start date counts whatever its time; of the values of
        # one day, one without a time comes first, then by time, then by VSSEQ.
        dated = [(day, record) for day, record in dated
                 if day is not None and day <= person.start]
        best = max(dated, key=lambda item: (
            item[0], "T" in str(item[1]["VSDTC"]), reference.seconds_of(item[1]["VSDTC"]),
            item[1]["VSSEQ"]), default=(None, None))[1]
    else:
        raise CannotCalculate(f"demo.baseline.record: {rule['rule']}")
    return None if best is None else number(best["VSSTRESN"])


def _bmi(weight: Number, height: Number, collected: Number, values: Values) -> Number:
    rule = values["demo.bmi.rule"]
    if rule["rule"] == "as_collected":
        return collected
    if rule["rule"] not in ("derived", "derived_rounded"):
        raise CannotCalculate(f"demo.bmi.rule: {rule['rule']}")
    if weight is None or height is None or height == 0:
        return None
    value = weight / (height / 100) ** 2
    if rule["rule"] == "derived":
        return value
    # Rounded once, when stored, half away from zero.
    return Fraction(reference.rounded(value, rule["decimals"], "half_away_from_zero"))


def _age_group(age: Number, values: Values) -> str | None:
    if age is None:
        return None
    rule = values["demo.age.groups"]
    if rule["rule"] == "lt65_65to80_gt80":
        return "<65" if age < 65 else "65-80" if age <= 80 else ">80"
    if rule["rule"] == "lt65_ge65":
        return "<65" if age < 65 else ">=65"
    if rule["rule"] == "stated_cuts":
        cuts = list(rule["cuts"])
        if age < cuts[0]:
            return f"<{cuts[0]}"
        for low, high in zip(cuts, cuts[1:], strict=False):
            if low <= age < high:
                return f"{low}-<{high}"
        return f">={cuts[-1]}"
    raise CannotCalculate(f"demo.age.groups: {rule['rule']}")


def _race_group(race: str | None, values: Values) -> str | None:
    rule = values["demo.race.pooling"]
    if rule["rule"] == "not_pooled":
        return race
    if rule["rule"] == "fixed_groups":
        if race is None:
            return None
        named = {item["race"]: item["group"] for item in rule["map"]}
        return named.get(race, rule["other"])
    raise CannotCalculate(f"demo.race.pooling: {rule['rule']}")


def subject_values(dm: dict, vitals: list[dict], values: Values, person: Person
                   ) -> dict[str, object]:
    """The characteristics of one subject from its DM row and VS rows: a Fraction or None
    for a continuous one, the text of its category or None for a categorical one."""
    age = number(dm.get("AGE"))
    weight = _baseline(person, vitals, "WEIGHT", values)
    height = _baseline(person, vitals, "HEIGHT", values)
    collected = _baseline(person, vitals, "BMI", values)
    return {"AGE": age, "AGEGR1": _age_group(age, values), "SEX": _text(dm.get("SEX")),
            "RACEGR1": _race_group(_text(dm.get("RACE")), values),
            "ETHNIC": _text(dm.get("ETHNIC")), "WEIGHTBL": weight, "HEIGHTBL": height,
            "BMIBL": _bmi(weight, height, collected, values)}


# ---- the table -------------------------------------------------------------------------


def _decimals(values: Values, data: int) -> dict[str, int]:
    rule = values["tfl.decimals.rule"]
    if rule["rule"] == "relative_to_data":
        return {name: data + more for name, more in RELATIVE.items()}
    if rule["rule"] == "stated_decimals":
        return {name: rule[name] for name in RELATIVE}
    raise CannotCalculate(f"tfl.decimals.rule: {rule['rule']}")


def _continuous(name: str, of: dict[str, object], members, groups, values: Values,
                tests: bool, sizes: list[int] | None = None,
                version: int | None = None) -> list[tuple[str, list[str]]]:
    stats_rule = values["tfl.demog.stats"]["rule"]
    if stats_rule not in ("n_mean_sd_median_min_max", "with_quartiles"):
        raise CannotCalculate(f"tfl.demog.stats: {stats_rule}")
    definition = values["tfl.quantile.definition"]["rule"]
    rounding = values["tfl.rounding.rule"]["rule"]
    found = [[of[person.usubjid] for person, group in members
              if group in pool and of[person.usubjid] is not None] for _, pool in groups]
    # The decimals of the data: the largest among the values the row summarizes, in all
    # its columns.
    data = max((data_decimals(value) for column in found for value in column), default=0)
    decimals = _decimals(values, data)
    made = [summary(column, definition) for column in found]
    rows = [("n", [str(int(cell["n"])) for cell in made]),
            ("Mean (SD)", [f"{shown(cell['mean'], decimals['mean'], rounding)} "
                           f"({sqrt_shown(cell['variance'], decimals['sd'], rounding)})"
                           for cell in made]),
            ("Median", [shown(cell["median"], decimals["median"], rounding) for cell in made])]
    if stats_rule == "with_quartiles":
        rows.append(("Q1, Q3", [f"{shown(cell['q1'], decimals['median'], rounding)}, "
                                f"{shown(cell['q3'], decimals['median'], rounding)}"
                                for cell in made]))
    rows.append(("Min, Max", [f"{shown(cell['min'], decimals['range'], rounding)}, "
                              f"{shown(cell['max'], decimals['range'], rounding)}"
                              for cell in made]))
    # A column without subjects (version 5): n shows 0, a statistic the missing text.
    empty = [reference.without_subjects(size, version) for size in sizes or ()]
    if any(empty):
        rows = [(label, ["" if label != "n" and empty[n] else text
                         for n, text in enumerate(texts)]) for label, texts in rows]
    if tests:
        treatment = [column for (label, _), column in zip(groups, found, strict=True)
                     if label != reference.TOTAL_LABEL]
        p = pvalue_text(anova_p(treatment), values)
        rows = [(label, [*texts, p if place == 0 else ""])
                for place, (label, texts) in enumerate(rows)]
    return rows


def _counts(of: dict[str, object], members, groups) -> tuple[list, list[list[int]]]:
    """The categories of a categorical row and the subjects of each in each column."""
    # READING: the categories are those a member of the table has (a subject of the
    # analysis set in a column), A to Z by the code points of the text, as the
    # machine's data-driven grouping lists its groups.
    categories = sorted({of[person.usubjid] for person, _ in members} - {None})
    return categories, [[sum(1 for person, group in members
                             if group in pool and of[person.usubjid] == category)
                         for _, pool in groups] for category in categories]


def _treatment_columns(counts: list[list[int]], groups) -> list[list[int]]:
    """The counts of the treatment columns, the Total column left out: the table a test
    compares."""
    treatment = [n for n, (label, _) in enumerate(groups) if label != reference.TOTAL_LABEL]
    return [[row[n] for n in treatment] for row in counts]


def _categorical(name: str, of: dict[str, object], members, groups, sizes,
                 values: Values, tests: str | None,
                 version: int | None = None) -> list[tuple[str, list[str]]]:
    categories, counts = _counts(of, members, groups)
    denominator = values["tfl.denominator"]["rule"]
    if denominator == "analysis_set_per_column":
        totals = list(sizes)
    elif denominator == "subjects_with_data":
        totals = [sum(1 for person, group in members
                      if group in pool and of[person.usubjid] is not None)
                  for _, pool in groups]
    else:
        raise CannotCalculate(f"tfl.denominator: {denominator}")
    rows = [(category, [reference.count_text(count, total, size, values, version)
                        for count, total, size in zip(row, totals, sizes, strict=True)])
            for category, row in zip(categories, counts, strict=True)]
    if tests is not None and rows:
        table_ = _treatment_columns(counts, groups)
        p = pvalue_text(chisq_p(table_) if tests == "anova_chisq"
                        else fisher_p(table_, LABELS[name]), values)
        rows = [(label, [*texts, p if place == 0 else ""])
                for place, (label, texts) in enumerate(rows)]
    return rows


def _subjects(tables: Tables, values: Values, arms: list[reference.Arm],
              version: int | None = None):
    """The members of the table's columns, the columns, their sizes, and the
    characteristics of each member (`subject_values`)."""
    members, groups, sizes = reference.columns(tables, values, arms, version)
    demography = {row["USUBJID"]: row for row in tables["DM"]}
    vitals: dict[str, list[dict]] = {}
    for row in tables.get("VS", []):
        vitals.setdefault(row["USUBJID"], []).append(row)
    characteristics = {person.usubjid: subject_values(
        demography[person.usubjid], vitals.get(person.usubjid, []), values, person)
        for person, _ in members}
    return members, groups, sizes, characteristics


def fisher_tables(tables: Tables, values: Values, arms: list[reference.Arm],
                  version: int | None = None) -> list[tuple[str, list[list[int]]]]:
    """The tables of counts the demographics table compares with Fisher's exact test, by
    the label of their row, as `table` forms them; none when the study does not plan the
    table or it shows no test of anova_fisher. The kit writer holds them to the bounds of
    the exact sum (`kits.fisher_walk`; ADR-048, the amendment of gen-2c). `version`: the
    catalog's (None: the default pair's)."""
    if values["tfl.output.include"]["rule"] == "not_included" or \
            values["tfl.tests.include"]["rule"] != "anova_fisher":
        return []
    members, groups, _, characteristics = _subjects(tables, values, arms, version)
    found = []
    for name in values["tfl.demog.rows"]["rows"]:
        if name in LABELS and name not in CONTINUOUS:
            of = {subject: values_of[name] for subject, values_of in characteristics.items()}
            found.append((LABELS[name], _treatment_columns(_counts(of, members, groups)[1],
                                                           groups)))
    return found


def table(tables: Tables, values: Values, arms: list[reference.Arm],
          version: int | None = None) -> Table | None:
    """The demographics table of a study under the view of a vector; None when it is not
    planned. `version`: the catalog's (None: the default pair's)."""
    if values["tfl.output.include"]["rule"] == "not_included":
        return None
    shown_rows = values["tfl.demog.rows"]
    if shown_rows["rule"] != "stated_list":
        raise CannotCalculate(f"tfl.demog.rows: {shown_rows['rule']}")
    tests = values["tfl.tests.include"]["rule"]
    if tests not in ("none", "anova_chisq", "anova_fisher"):
        raise CannotCalculate(f"tfl.tests.include: {tests}")
    members, groups, sizes, characteristics = _subjects(tables, values, arms, version)
    rows: list[tuple[str, list[str]]] = []
    for name in shown_rows["rows"]:
        if name not in LABELS:
            raise CannotCalculate(f"tfl.demog.rows: the row {name}")
        of = {subject: found[name] for subject, found in characteristics.items()}
        if name in CONTINUOUS:
            rows += _continuous(name, of, members, groups, values, tests != "none",
                                sizes, version)
        else:
            rows += _categorical(name, of, members, groups, sizes, values,
                                 None if tests == "none" else tests, version)
    labels = [label for label, _ in groups]
    header = [reference.header_text(size) for size in sizes]
    if tests != "none":
        labels, header = [*labels, PVALUE], [*header, ""]
    return Table(labels, header, rows, {"N": dict(zip([label for label, _ in groups], sizes,
                                                      strict=True))})
