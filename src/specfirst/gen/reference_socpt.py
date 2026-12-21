"""The hand calculation of the table of adverse events by organ class and term (P2).

The reference of a kit of the scope m1 for the family tfl-ae-soc-pt
(docs/decisions/ADR-048.md, decision 5): SDTM rows and the view of the
decision vector in, the texts of the table out, with no part of the machine
in between. The analysis set, the columns and the emergence of an event come
from specfirst.gen.reference, as for the adverse event summary.

The table, as the house standard open-default@3 lays it out
(layout/ae-soc-pt.yaml) and the catalog states it:

    header    (N=n) per column
    Any       the subjects with a treatment-emergent event
    a class   per primary organ class (AESOC) of the emergent events of the members,
              the subjects with an emergent event of that class, then
    a term    per preferred term (AEDECOD) of that class, the subjects with an
              emergent event of that term

A cell is a count and its percentage of the column (tfl.percent.format,
tfl.rounding.rule); with tfl.ae.socpt.counts subjects_and_events, the
number of emergent events follows. Sorts (tfl.ae.socpt.sort): A to Z (the
upper-cased text, then the text); by the sum of the counts over the
treatment columns, largest first, A to Z on a tie; or the classes A to Z and
the terms by their count in the named column, largest first, A to Z on a
tie. A threshold (tfl.ae.socpt.threshold) shows a term when its percentage
is at least the threshold in one treatment column (not the total;
min_percent_any_arm) or, from catalog@4, over all treatment columns together
(min_percent_overall: the subjects with the term in those columns over the
subjects of those columns, at full precision), and a class when one of its
terms is shown (`shown`).
"""

from __future__ import annotations

from fractions import Fraction

from specfirst.gen import reference
from specfirst.gen.reference import CannotCalculate, Table, Tables, Values

ANY = "Any treatment-emergent adverse event"


def a_to_z(text: str) -> tuple[str, str]:
    return (text.upper(), text)


def table(tables: Tables, values: Values, arms: list[reference.Arm],
          version: int | None = None) -> Table | None:
    """The table of a study under the view of a vector; None when it is not planned.
    `version`: the catalog's (None: the default pair's)."""
    if values["tfl.output.include"]["rule"] == "not_included":
        return None
    members, groups, sizes = reference.columns(tables, values, arms, version)
    named = {(row["USUBJID"], row["AESEQ"]): (row["AESOC"], row["AEDECOD"])
             for row in tables.get("AE", [])}
    # Per member: its column group and the (class, term) of each emergent event.
    events = [(group, [named[(person.usubjid, event["seq"])] for event in person.events
                       if event["emergent"]]) for person, group in members]
    counts_rule = values["tfl.ae.socpt.counts"]["rule"]
    if counts_rule not in ("subjects", "subjects_and_events"):
        raise CannotCalculate(f"tfl.ae.socpt.counts: {counts_rule}")
    with_events = counts_rule == "subjects_and_events"
    treatment = [(label, pool) for label, pool in groups if label != reference.TOTAL_LABEL]

    def count(pool: set[str], match) -> tuple[int, int]:
        """Subjects of the pool with a matching emergent event, and the matching events."""
        found = [sum(1 for item in items if match(item)) for group, items in events
                 if group in pool]
        return sum(1 for number in found if number), sum(found)

    def texts(match) -> list[str]:
        made = []
        for (_, pool), size in zip(groups, sizes, strict=True):
            subjects, records = count(pool, match)
            text = reference.count_text(subjects, size, size, values, version)
            made.append(f"{text} {records}" if with_events else text)
        return made

    def summed(match) -> int:
        return sum(count(pool, match)[0] for _, pool in treatment)

    rule = threshold(values)
    percent = None if rule is None else rule[1]

    def kept(match) -> bool:
        return shown(rule, [(count(pool, match)[0], size)
                            for (label, pool), size in zip(groups, sizes, strict=True)
                            if label != reference.TOTAL_LABEL])

    pairs = sorted({item for _, items in events for item in items})
    classes = sorted({organ_class for organ_class, _ in pairs})
    sort = values["tfl.ae.socpt.sort"]

    def of_class(organ_class: str):
        return lambda item: item[0] == organ_class

    def of_term(term: tuple[str, str]):
        return lambda item: item == term

    if sort["rule"] == "alphabetical":
        class_key = a_to_z
        term_key = lambda term: a_to_z(term[1])   # noqa: E731
    elif sort["rule"] == "descending_frequency_total":
        class_key = lambda name: (-summed(of_class(name)), a_to_z(name))   # noqa: E731
        term_key = lambda term: (-summed(of_term(term)), a_to_z(term[1]))   # noqa: E731
    elif sort["rule"] == "soc_alpha_pt_descending_in_column":
        chosen = [index for index, (label, _) in enumerate(groups) if label == sort["column"]]
        if len(chosen) != 1:
            raise CannotCalculate(f"tfl.ae.socpt.sort: the column {sort['column']!r} is "
                                  f"{len(chosen)} columns of the table")
        pool = groups[chosen[0]][1]
        class_key = a_to_z
        term_key = lambda term: (-count(pool, of_term(term))[0], a_to_z(term[1]))   # noqa: E731
    else:
        raise CannotCalculate(f"tfl.ae.socpt.sort: {sort['rule']}")

    rows = [(ANY, texts(lambda item: True))]
    for organ_class in sorted(classes, key=class_key):
        terms = sorted([term for term in pairs if term[0] == organ_class], key=term_key)
        listed = [term for term in terms if kept(of_term(term))]
        if percent is not None and not listed:
            continue
        rows.append((organ_class, texts(of_class(organ_class))))
        rows += [(term[1], texts(of_term(term))) for term in listed]
    labels = [label for label, _ in groups]
    return Table(labels, [reference.header_text(size) for size in sizes], rows,
                 {"N": dict(zip(labels, sizes, strict=True))})


def threshold(values: Values) -> tuple[str, Fraction] | None:
    """The rule of tfl.ae.socpt.threshold and its percentage; None without a threshold."""
    value = values["tfl.ae.socpt.threshold"]
    if value["rule"] == "none":
        return None
    if value["rule"] in ("min_percent_any_arm", "min_percent_overall"):
        return value["rule"], Fraction(str(value["percent"]))
    raise CannotCalculate(f"tfl.ae.socpt.threshold: {value['rule']}")


def shown(rule: tuple[str, Fraction] | None, columns: list[tuple[int, int]]) -> bool:
    """Whether a threshold shows a term with these (subjects, column size) in the
    treatment columns."""
    if rule is None:
        return True
    name, percent = rule
    if name == "min_percent_overall":
        # catalog@4: "the subjects with the term in all treatment columns together over the
        # subjects of those columns, at full precision"; a subject stands in one column.
        size = sum(size for _, size in columns)
        return bool(size) and Fraction(100 * sum(n for n, _ in columns), size) >= percent
    return any(size and Fraction(100 * n, size) >= percent for n, size in columns)
