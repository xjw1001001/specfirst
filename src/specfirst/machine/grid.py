"""The grid builder (PLAN.md section 7.4): a layout and an ARD in, grid.json out.

A grid (standard/schemas/grid.schema.json, version 0) is the canonical
display of one output: every cell has its text and the IDs of the ARD rows
behind it. Renderers project it; scoring and tracing read it. The builder
computes no number: it looks results up in the ARD and shows each one by
its pattern (the registry's display.pattern, which rounds once).

A mock shell is the same grid without an ARD: every result is shown as the
mask of its pattern. Its cells still name the ARD rows they will show.

`plan` is the one place that says which results a cell shows. The builder
fills the plan; `compare_reference` walks the same plan to compare every
cell with the formatted values a reference embeds (P2 for grid text,
section 4.6), so a grid file that was changed after it was built does not
pass as built.

A header row. Schema version 0 gives a column an ID, a label and a
spanner, and no place for a result. A count under a column header ("(N=86)")
is a printed number and needs its ARD row, so it is a cell: of a row with
the section `@header`, which a renderer shows in the table header (ADR-003).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from fractions import Fraction
from itertools import product
from pathlib import Path
from urllib.parse import quote

from specfirst import schemas
from specfirst.compile import unconfirmed
from specfirst.machine import ars, methods, results
from specfirst.machine import layout as layouts

SCHEMA = "specfirst/grid@0"
Rows = results.Rows
# ARD row ID -> the decimals of the data of its cell (ard.Engine.data_decimals)
Decimals = Mapping[str, int]


class GridError(ValueError):
    """The grid cannot be built from this layout and these results."""


def ard_id(event: ars.Event, analysis: dict, operation_id: str,
           groups: dict[str, results.Group]) -> str:
    """The ID of the ARD row of an analysis and operation in the given groups (rule I14)."""
    parts = [quote(analysis["id"], safe=""), quote(operation_id, safe="")]
    for entry in event.groupings_of(analysis):
        kind, key = groups.get(entry["groupingId"], ("all", None))
        parts.append(quote(key, safe="") if kind == "id"
                     else "=" + quote(key, safe="") if kind == "value" else "*")
    return "ard:" + "/".join(parts)


@dataclass(frozen=True)
class Shown:
    """One result in a cell: the part of the template, its ARD row, its pattern."""

    name: str
    ard: str
    pattern: str
    analysis: str
    relative: int | None = None  # the decimals of the data plus this (amendment of std-2c)
    below: str | None = None  # the text of a value below the smallest the pattern shows
    pvalue: layouts.Part | None = None  # a part shown by display.pvalue (real-4)


def _shown(event: ars.Event, part: layouts.Part, ard: str, analysis_id: str) -> Shown:
    return Shown(part.name, ard, layouts.pattern_of(event, part), analysis_id, part.relative,
                 part.below, part if part.pvalue else None)


@dataclass(frozen=True)
class PlannedCell:
    column: str  # c1, c2, ...
    shown: tuple[Shown, ...]
    template: str | None = None  # None: the row's; an extra cell has its own (real-5b)
    # the cell of a count of zero of a cell with its own template (real-4, K2); a cell
    # without one takes its row's
    zero: layouts.Zero | None = None
    # In a column without subjects, a cell with a part that has no value: the names of the
    # parts that have one, which alone it shows; with none it shows the missing text (ADR-003,
    # amendment of catalog-5a). None: any other cell.
    valued: tuple[str, ...] | None = None


@dataclass(frozen=True)
class PlannedRow:
    label: str
    template: str
    cells: tuple[PlannedCell, ...]
    section: str | None = None
    indent: int = 0
    zero: layouts.Zero | None = None  # the cell of a count of zero (amendment of std-2c)
    # A row of a terms block: the key its block's sort ranks it by before A to Z (real-4,
    # S2: rows of the same rank may stand in the CSR's order). None for other rows.
    rank: tuple | None = field(default=None, compare=False)


@dataclass(frozen=True)
class Plan:
    output: str
    titles: tuple[str, ...]
    footnotes: tuple[str, ...]
    columns: tuple[tuple[str, results.Group, str], ...]  # (column ID, group, label)
    rows: tuple[PlannedRow, ...]
    missing: str
    spanners: tuple[tuple[str, str], ...] = ()  # (column ID, spanner), issue #31
    rounding: str = "half_away_from_zero"  # amendment of std-2c


EXTRA = "extra"  # the kind of the group of an extra column: it is no group (real-5b)
STATISTIC = "statistic"  # the kind of the group of a column of statistics (real-4, K1)


def a_to_z(text: str) -> tuple[str, str]:
    """The key of "A to Z": the upper-cased text, then the text itself, as the catalog
    defines alphabetical order (tfl.ae.socpt.sort; review of std-2c1, F3). Code points
    alone would put "Fatigue" before "eGFR decreased"."""
    return (text.upper(), text)


def template_of(row: PlannedRow, cell: PlannedCell, rows: Rows | None = None) -> str:
    """The template a cell is filled by: its own, else its row's; the cell of a count of zero
    when the result of its part is 0: the row's (amendment of std-2c), or the cell's own for
    a cell with its own template (real-4, K2)."""
    template, zero = ((cell.template, cell.zero) if cell.template is not None
                      else (row.template, row.zero))
    if zero is not None and rows is not None:
        item = next((shown for shown in cell.shown if shown.name == zero.part), None)
        if item is not None and item.ard in rows and rows[item.ard].get("raw_value") == 0:
            return zero.cell
    return template


def _without_subjects(columns: tuple[tuple[str, results.Group, str], ...],
                      header: tuple[PlannedCell, ...], part: str, rows: Rows) -> set[str]:
    """The columns whose subjects, the header's result `part`, are 0 (ADR-003, amendment of
    catalog-5a). A column without a count of its own is held to the first column of its group,
    where the count of a group stands under columns.within; an extra column has none."""
    own = {cell.column: rows[item.ard]["raw_value"] for cell in header for item in cell.shown
           if item.name == part and item.ard in rows}
    of_group: dict[results.Group, float | int | None] = {}
    for column, group, _ in columns:
        if column in own:
            of_group.setdefault(group, own[column])
    return {column for column, group, _ in columns
            if own.get(column, of_group.get(group)) == 0}


def _of_no_subjects(row: PlannedRow, cell: PlannedCell, rows: Rows, missing: str) -> PlannedCell:
    """A cell of a column without subjects: shown by the parts of its template that have a
    value, one blank between two, or by the missing text alone (ADR-003, amendment of
    catalog-5a). A cell whose parts all have a value stays as it is, and so does one with a
    result the ARD lacks, which `fill` names."""
    if any(item.ard not in rows for item in cell.shown):
        return cell
    value = {item.name: rows[item.ard]["raw_value"] for item in cell.shown}
    names = layouts.template_names(template_of(row, cell, rows)) if cell.shown else []
    valued = tuple(name for name in names if value[name] is not None)
    if len(valued) == len(names):
        return cell
    template = " ".join(f"{{{name}}}" for name in valued) if valued else (
        missing.replace("{", "{{").replace("}", "}}"))
    return replace(cell, template=template, zero=None, valued=valued)


def _columns(event: ars.Event, layout: layouts.Layout, rows: Rows | None,
             analyses: set[str]) -> list[tuple[results.Group, str]]:
    """The groups of the column grouping, in order, each with its label."""
    grouping = event.groupings[layout.grouping]
    labels = dict(layout.labels)
    if not grouping.get("dataDriven"):
        ordered = sorted(enumerate(grouping["groups"]),
                         key=lambda item: (item[1].get("order", 0), item[0]))
        return [(("id", group["id"]), labels.get(group["id"], str(group.get("name") or "")))
                for _, group in ordered]
    if layout.values is not None:
        values = list(layout.values)
    elif rows is not None:
        values = sorted({key for row in rows.values() if row["analysis_id"] in analyses
                         for name, (kind, key) in results.row_groups(row).items()
                         if name == layout.grouping and kind == "value"})
    else:
        raise GridError(f"the column grouping {layout.grouping} is data-driven: without "
                        "results, the layout must list its values (columns.values)")
    return [(("value", value), labels.get(value, value)) for value in values]


def plan(event: ars.Event, layout: layouts.Layout, rows: Rows | None = None) -> Plan:
    """Which results every cell of the output shows. `rows` is read for the groups of
    a data-driven column grouping that the layout does not list, for the values of a
    terms block and of a groups block on a data-driven grouping, and for the order and
    the threshold of terms (amendment of std-2c); without it a mock shell is planned."""
    found = layouts.problems(layout, event)
    if found:
        raise GridError("the layout does not fit the reporting event: " + "; ".join(found))
    sections = ars.display_sections(event, layout.output)
    used = {part.analysis or analysis_id for block in layout.blocks
            for analysis_id, _ in (block.analyses or ((None, None),)) for part in block.parts}
    used |= {block.analysis for block in layout.blocks
             if block.kind in ("statistics", "groups", "terms") and block.analysis}
    used |= {item.analysis for block in layout.blocks for item in block.shown}
    used |= {cell.analysis for block in layout.blocks  # real-4, K2
             for _, cell in (*block.items, *(block.lead_row.cells if block.lead_row else ()))}
    used |= {part.analysis for block in layout.blocks if block.lead is not None
             for part in block.lead.parts}  # real-4, K5
    used |= {item.analysis for block in layout.blocks if block.total_row is not None
             for item in block.total_row.shown}  # real-4, K6
    within: dict[str, str] = {}  # column ID -> the item of columns.within it is (real-3)
    first: set[str] = set()  # the first column of each group, with `within`
    suffix_of: dict[str, str] = {}  # column ID -> the suffix of its column set (real-4, K3)
    if layout.statistics:  # one column per statistic, no column grouping (real-4, K1)
        columns = [(f"c{number}", (STATISTIC, name), label)
                   for number, (name, label) in enumerate(layout.statistics, start=1)]
        spanned = dict(layout.spanners)
        spanners = tuple((column, spanned[group[1]]) for column, group, _ in columns
                         if group[1] in spanned)
    else:
        found_columns = _columns(event, layout, rows, used)
        if not found_columns:
            raise GridError(f"the column grouping {layout.grouping} has no group")
        if layout.total is not None:  # one more group, the last (amendment of std-2c)
            group = event.groupings[layout.total.grouping]["groups"][0]
            found_columns.append(((layouts.TOTAL, group["id"]), layout.total.label))
        spanners_of_groups: list[tuple[str, str]] = []
        if layout.within:
            columns = []
            for group, label in found_columns:
                for number, (name, item_label) in enumerate(layout.within):
                    column = f"c{len(columns) + 1}"
                    columns.append((column, group, item_label))
                    within[column] = name
                    spanners_of_groups.append((column, label))
                    if number == 0:
                        first.add(column)
            # the extra columns after those of every group, the total's too (real-4, K10)
            columns += [(f"c{len(columns) + 1}", (EXTRA, name), label)
                        for name, label in layout.extra]
        elif layout.sets:  # set by set, every group, the set's label the spanner (K3)
            columns = []
            for _, set_label, suffix in layout.sets:
                for group, label in found_columns:
                    column = f"c{len(columns) + 1}"
                    columns.append((column, group, label))
                    suffix_of[column] = suffix
                    spanners_of_groups.append((column, set_label))
        else:
            found_columns += [((EXTRA, name), label) for name, label in layout.extra]
            columns = [(f"c{number}", group, label) for number, (group, label)
                       in enumerate(found_columns, start=1)]
        spanned = dict(layout.spanners)
        spanners = tuple(spanners_of_groups) + tuple(
            (column, spanned[group[1]]) for column, group, _ in columns
            if group[0] == EXTRA and group[1] in spanned)

    def placed(analysis_id: str, group: results.Group, column: str = ""
               ) -> tuple[dict, dict[str, results.Group]]:
        """The analysis a column shows for a block's analysis, and the group it is split by:
        in the total column the twin with the suffix, by the total grouping (std-2c); in a
        column set the twin with the set's suffix (real-4, K3)."""
        if group[0] == layouts.TOTAL:
            return (event.analyses[analysis_id + layout.total.suffix],
                    {layout.total.grouping: ("id", group[1])})
        return event.analyses[analysis_id + suffix_of.get(column, "")], {layout.grouping: group}

    def extra_cell(column: str, cell: layouts.ExtraCell | None,
                   groups: dict[str, results.Group], optional: bool = False,
                   placeholder: bool = False) -> PlannedCell:
        """The cell of an extra column. `optional`: a result the ARD does not have leaves it
        empty (a terms block: a comparison has no result for a value it has no record of).
        `placeholder`: the placeholder row of a data-driven grouping in a mock shell, which
        names no ARD row."""
        if cell is None:
            return PlannedCell(column, ())
        shown = tuple(_shown(event, part, "" if placeholder else ard_id(
            event, event.analyses[part.analysis], part.operation, groups), part.analysis)
                      for part in cell.parts)
        if optional and (rows is None or any(item.ard not in rows for item in shown)):
            return PlannedCell(column, ())
        return PlannedCell(column, shown, cell.cell)

    def cells(block: layouts.Block, analysis_id: str | None) -> tuple[PlannedCell, ...]:
        made = []
        extra = {cell.column: cell for cell in dict(block.extra_rows).get(analysis_id, ())}
        for column, group, _ in columns:
            if group[0] == EXTRA:  # an analysis's own extra cells (real-4, K5), else empty
                made.append(extra_cell(column, extra.get(group[1]), {}))
                continue
            if within and column not in first:
                # With columns.within the count of a group stands in its first column.
                made.append(PlannedCell(column, ()))
                continue
            shown = []
            for part in block.parts:
                analysis, groups = placed(part.analysis or analysis_id, group, column)
                shown.append(_shown(event, part, ard_id(event, analysis, part.operation, groups),
                                    analysis["id"]))
            made.append(PlannedCell(column, tuple(shown)))
        return tuple(made)

    def statistics(block: layouts.Block) -> list[PlannedRow]:
        """One row per statistic. A compared grouping has one result, in its listed column;
        a column the block does not list has an empty cell."""
        analysis = event.analyses[block.analysis]
        split = bool(event.groupings_of(analysis)[0].get("resultsByGroup"))
        made = []
        for row in block.statistics:
            row_cells = []
            extra = {cell.column: cell for cell in row.extra}
            for column, group, _ in columns:
                if group[0] == EXTRA:
                    row_cells.append(extra_cell(column, extra.get(group[1]), {}))
                    continue
                if block.columns is not None and group[1] not in block.columns or (
                        group[0] == layouts.TOTAL and not split):
                    row_cells.append(PlannedCell(column, ()))
                    continue
                shows, groups = placed(analysis["id"], group, column) if split else (
                    event.analyses[analysis["id"] + suffix_of.get(column, "")], {})
                row_cells.append(PlannedCell(column, tuple(
                    _shown(event, part, ard_id(event, shows, part.operation, groups), shows["id"])
                    for part in row.parts)))
            made.append(PlannedRow(row.label, row.cell, tuple(row_cells), block.section,
                                   row.indent))
        return made

    def by_group(block: layouts.Block) -> list[PlannedRow]:
        """One row per group of the row grouping, in its order (a groups block); of a
        data-driven one, one row per value the results have, A to Z, and in a mock shell one
        placeholder row (amendment of std-2c). Under columns.within the column of each item
        shows the item's analysis, and a total row may follow (real-4, K6)."""
        of_item = {item.column: item.analysis for item in block.shown}
        names = [item.analysis for item in block.shown] or [block.analysis]
        grouping = event.groupings[block.grouping]
        labels = dict(block.labels)
        members: list[tuple[results.Group, str]]
        if not grouping.get("dataDriven"):
            members = [(("id", group["id"]), labels.get(group["id"], str(group.get("name") or "")))
                       for _, group in sorted(enumerate(grouping["groups"]),
                                              key=lambda item: (item[1].get("order", 0), item[0]))]
        elif rows is None:
            members = [(("value", ""), f"<{grouping.get('name') or block.grouping}>")]
        else:
            # The values any of the block's analyses has results for (real-4, K6).
            members = [(("value", value), labels.get(value, value))
                       for value in sorted({value for name in names
                                            for (value,) in values_of(name, [block.grouping])},
                                           key=a_to_z)]
        made = []
        extra = {cell.column: cell for cell in block.extra}
        named = {group: {cell.column: cell for cell in cells}
                 for group, cells in block.extra_rows}  # real-4, K5
        if block.lead is not None:
            # The lead row above the groups' rows (real-4, K5) is the block's first row: it
            # holds the extra cells of `extra`.
            lead_cells = []
            for column, column_group, _ in columns:
                if column_group[0] == EXTRA:
                    lead_cells.append(extra_cell(column, extra.get(column_group[1]), {}))
                    continue
                lead_shown = []
                for part in block.lead.parts:
                    shows, groups = placed(part.analysis, column_group)
                    lead_shown.append(_shown(event, part, ard_id(event, shows, part.operation,
                                                                 groups), shows["id"]))
                lead_cells.append(PlannedCell(column, tuple(lead_shown)))
            made.append(PlannedRow(block.lead.label, block.lead.cell, tuple(lead_cells),
                                   block.section, block.indent))
        for number, (member, label) in enumerate(members):
            row_cells = []
            own = named.get(member[1], {}) if member[0] == "id" else {}
            for column, column_group, _ in columns:
                if column_group[0] == EXTRA and of_item:
                    # Under columns.within the extra cells stand in every row, split by the row
                    # grouping (real-4, K10).
                    row_cells.append(extra_cell(
                        column, extra.get(column_group[1]), {block.grouping: member},
                        placeholder=rows is None and member[0] != "id"))
                    continue
                if column_group[0] == EXTRA:
                    # The extra cells of a groups block stand in its first row (issue #31),
                    # unless it has a lead row; a named row has its own (real-4, K5).
                    first = extra.get(column_group[1]) if (
                        number == 0 and block.lead is None) else None
                    row_cells.append(extra_cell(column, own.get(column_group[1]) or first, {}))
                    continue
                shows, groups = placed(of_item[within[column]] if of_item else block.analysis,
                                       column_group)
                groups[block.grouping] = member
                row_cells.append(PlannedCell(column, tuple(
                    _shown(event, part, ard_id(event, shows, part.operation, groups)
                           if rows is not None or member[0] == "id" else "", shows["id"])
                    for part in block.parts)))
            made.append(PlannedRow(label, block.cell, tuple(row_cells), block.section,
                                   block.indent, block.zero))
        if block.total_row is not None:  # after the groups' rows (real-4, K6)
            of_total = {item.column: item.analysis for item in block.total_row.shown}
            total_cells = []
            for column, column_group, _ in columns:
                if column_group[0] == EXTRA:  # empty in the total row (real-4, K10)
                    total_cells.append(PlannedCell(column, ()))
                    continue
                shows, groups = placed(of_total[within[column]], column_group)
                total_cells.append(PlannedCell(column, tuple(
                    _shown(event, part, ard_id(event, shows, part.operation, groups),
                           shows["id"]) for part in block.parts)))
            made.append(PlannedRow(block.total_row.label, block.cell, tuple(total_cells),
                                   block.section, block.indent, block.zero))
        return made

    def values_of(analysis_id: str, names: list[str]) -> list[tuple[str, ...]]:
        """The combinations of values of data-driven groupings that the results of an
        analysis have, sorted A to Z level by level (the sort `alphabetical`)."""
        found = set()
        for row in (rows or {}).values():
            if row["analysis_id"] != analysis_id:
                continue
            groups = results.row_groups(row)
            picked = [groups.get(name) for name in names]
            if all(item is not None and item[0] == "value" for item in picked):
                found.add(tuple(str(item[1]) for item in picked))
        return sorted(found, key=lambda values: tuple(a_to_z(value) for value in values))

    def part_analysis(block: layouts.Block, part: layouts.Part, nested: bool) -> str:
        """The analysis of a part of a terms row: the row's, or the one the part names (in
        a nested row, the one nested.parts gives it; amendment of std-2c)."""
        if nested:
            return dict(block.nested.parts).get(part.name, block.nested.analysis) \
                if part.analysis else block.nested.analysis
        return part.analysis or block.analysis

    def term_row(block: layouts.Block, nested: bool, cells_extra: tuple,
                 values: dict[str, results.Group], label: str, indent: int) -> PlannedRow:
        extra = {cell.column: cell for cell in cells_extra}
        row_cells = []
        for column, column_group, _ in columns:
            if column_group[0] == EXTRA:
                row_cells.append(extra_cell(column, extra.get(column_group[1]), dict(values),
                                            optional=True))
                continue
            shown = []
            for part in block.parts:
                analysis, groups = placed(part_analysis(block, part, nested), column_group)
                groups.update(values)
                shown.append(_shown(event, part, ard_id(event, analysis, part.operation, groups),
                                    analysis["id"]))
            row_cells.append(PlannedCell(column, tuple(shown)))
        return PlannedRow(label, block.cell, tuple(row_cells), block.section, indent,
                          block.zero)

    def result(block: layouts.Block, name: str, nested: bool, group: results.Group,
               values: dict[str, results.Group]) -> float:
        """The result of a part of a terms row in one column, 0 when the ARD has none."""
        part = next(item for item in block.parts if item.name == name)
        analysis, groups = placed(part_analysis(block, part, nested), group)
        found = (rows or {}).get(ard_id(event, analysis, part.operation, {**groups, **values}))
        value = found.get("raw_value") if found else None
        return float(value) if isinstance(value, int | float) else 0.0

    def rank(block: layouts.Block, nested: bool, item: tuple[str, dict], level: int) -> tuple:
        """The key a terms block's sort ranks a row of one level by, before A to Z breaks
        a tie (std-2c): its count summed over the groups' columns (`descending`), its count
        in one column (`descending_in_column`, the nested rows), or its label."""
        groups = [group for _, group, _ in columns if group[0] not in (EXTRA, layouts.TOTAL)]
        if block.sort == "descending":
            return (-sum(result(block, block.sort_by, nested, group, item[1])
                         for group in groups),)
        if block.sort == "descending_in_column" and level == 1:
            chosen = [group for _, group, label in columns if label == block.sort_column]
            if len(chosen) != 1:
                raise GridError(f"the sort descending_in_column names the column "
                                f"'{block.sort_column}', which the grid has "
                                f"{len(chosen)} times")
            return (-result(block, block.sort_by, nested, chosen[0], item[1]),)
        return a_to_z(item[0])

    def ordered(block: layouts.Block, nested: bool, keyed: list[tuple[str, dict]],
                level: int) -> list[tuple[str, dict, tuple]]:
        """The rows of one level of a terms block in the order of its sort (std-2c), each
        with its rank."""
        ranked = [(*item, rank(block, nested, item, level)) for item in keyed]
        return sorted(ranked, key=lambda item: (item[2], a_to_z(item[0])))

    def kept(block: layouts.Block, nested: bool, values: dict[str, results.Group]) -> bool:
        """A row of the last level is shown when it meets the threshold in one column of a
        group (std-2c); with a pooled threshold, when the part's counts summed over the
        columns of the groups are at least that percentage of the subjects of those columns
        (catalog-4). The pooled comparison is exact: counts are whole numbers and the
        threshold is read as the decimal number it is written as."""
        if block.threshold is None:
            return True
        groups = [group for _, group, _ in columns if group[0] not in (EXTRA, layouts.TOTAL)]
        if block.threshold.pooled is None:
            return any(result(block, block.threshold.part, nested, group, values)
                       >= block.threshold.at_least for group in groups)
        name, operation = block.threshold.pooled
        have = subjects = Fraction(0)
        for group in groups:
            have += Fraction(repr(float(
                result(block, block.threshold.part, nested, group, values))))
            analysis, placed_groups = placed(name, group)
            found = (rows or {}).get(ard_id(event, analysis, operation, placed_groups))
            value = found.get("raw_value") if found else None
            subjects += Fraction(repr(float(value))) if isinstance(value, int | float) else 0
        return subjects > 0 and 100 * have >= Fraction(repr(block.threshold.at_least)) * subjects

    def terms(block: layouts.Block) -> list[PlannedRow]:
        """One row per value of a data-driven row grouping, each followed by the rows of the
        values of the nested grouping that occur with it (a terms block, issue #31). A mock
        shell has no results: one placeholder row per level, naming no ARD row."""
        nested = block.nested
        if rows is None:
            made = []
            for name, indent in [(block.grouping, block.indent),
                                 *([(nested.grouping, nested.indent)] if nested else [])]:
                label = f"<{event.groupings[name].get('name') or name}>"
                made.append(PlannedRow(label, block.cell, tuple(
                    PlannedCell(column, () if group[0] == EXTRA else tuple(
                        _shown(event, part, "",
                              block.analysis or "") for part in block.parts))
                    for column, group, _ in columns), block.section, indent))
            return made
        outer = ordered(block, False, [
            (value, {block.grouping: ("value", value)})
            for (value,) in values_of(block.analysis, [block.grouping])], 0)
        pairs = values_of(nested.analysis, [block.grouping, nested.grouping]) if nested else []
        made = []
        for value, values, ranked in outer:
            inner = ordered(block, True, [
                (second, {**values, nested.grouping: ("value", second)})
                for first, second in pairs if first == value], 1) if nested else []
            if nested is None and not kept(block, False, values):
                continue
            inner = [item for item in inner if kept(block, True, item[1])]
            if nested is not None and block.threshold is not None and not inner:
                continue
            made.append(replace(term_row(block, False, block.extra, values,
                                         cut(value, block.truncate), block.indent),
                                rank=ranked))
            made += [replace(term_row(block, True, nested.extra, item_values,
                                      cut(second, nested.truncate), nested.indent),
                             rank=item_rank)
                     for second, item_values, item_rank in inner]
        return made

    def cut(label: str, characters: int | None) -> str:
        """A label of a level of a terms block, cut by display.truncate (real-4); the rows
        are ordered by the whole value."""
        return label if characters is None else methods.truncate_text(label, characters)

    def ordered_groups(name: str) -> list[dict]:
        return [group for _, group in sorted(
            enumerate(event.groupings[name]["groups"]),
            key=lambda item: (item[1].get("order", 0), item[0]))]

    def group_rows(block: layouts.Block) -> list[PlannedRow]:
        """One row per group of the last row grouping under each group of those above it.
        Without a section of the block's own and with two groupings or more, a group of the
        first is the section of its rows; every other grouping above the last gives a
        heading row before the rows under each of its groups (real-4, K4), which holds the
        cells of the columns placed at it (`at`, the CSR's N in the stub). Each other column
        shows its statistic of its analysis for the row's groups, and is empty where the
        analysis skips one of them (real-4, K1).

        Under columns.within (real-4, K2) each column of a group shows the cell of its item:
        the item's analysis for the column's group and the row's groups, by the item's
        template, or by the block's cell of a count of zero (`zero`); the total column the
        twin of each analysis. The lead row stands above the rows of the last grouping under
        each group of those above it, its analyses split by those. With `occurring` (K7) a
        row of the last grouping is shown only where the result of that part is above 0 in
        some column; a heading row only above a row shown or a lead row. A mock shell shows
        every row."""
        labels = dict(block.labels)
        cell_of = dict(block.cells)
        placed_at = dict(block.placed)
        item_of = dict(block.items)
        lead_of = dict(block.lead_row.cells) if block.lead_row is not None else {}
        extra_of = {cell.column: cell for cell in block.extra}  # real-4, K10
        lead_extra = {cell.column: cell for cell in  # real-5
                      (block.lead_row.extra if block.lead_row is not None else ())}
        extra_columns = {column for column, group, _ in columns if group[0] == EXTRA}
        skipped = {name: set(groups) for name, groups in block.skips}
        listed = dict(block.only)
        own = block.section is not None or len(block.by) == 1
        headed = block.by[:-1] if own else block.by[1:-1]

        def label(group: dict) -> str:
            return labels.get(group["id"], str(group.get("name") or ""))

        def cell(column: str, name: str, groups: dict, ids: set[str]) -> PlannedCell:
            part = cell_of[name]
            if skipped.get(part.analysis or "", set()) & ids:
                return PlannedCell(column, ())
            analysis = event.analyses[part.analysis]
            return PlannedCell(column, (_shown(
                event, part, ard_id(event, analysis, part.operation, groups),
                analysis["id"]),), "{" + part.name + "}")

        def item_cell(column: str, group: results.Group, given: layouts.ItemCell | None,
                      groups: dict, ids: set[str], zero: layouts.Zero | None = None
                      ) -> PlannedCell:
            """The cell of an item of columns.within (K2) in the column of a group."""
            if given is None or skipped.get(given.analysis, set()) & ids:
                return PlannedCell(column, ())
            analysis, every = placed(given.analysis, group, column)
            every.update(groups)
            return PlannedCell(column, tuple(
                _shown(event, part, ard_id(event, analysis, part.operation, every),
                       analysis["id"])
                for part in given.parts), given.cell, zero)

        def row(combination: tuple, level: str | None) -> PlannedRow:
            """The row of the last grouping (level None), or the heading row of a level."""
            depth = len(combination) if level is None else block.by.index(level) + 1
            groups = {name: ("id", group["id"])
                      for name, group in zip(block.by, combination[:depth], strict=False)}
            ids = {group["id"] for group in combination[:depth]}
            if item_of:  # real-4, K2: no cell on a heading row
                # the extra columns: the row's cell of each, split by the row groupings (K10)
                cells = tuple(PlannedCell(column, ()) if level is not None
                              else extra_cell(column, extra_of.get(group[1]), dict(groups))
                              if group[0] == EXTRA
                              else item_cell(column, group, item_of.get(within.get(column, "")),
                                             groups, ids, block.zero)
                              for column, group, _ in columns)
            else:
                cells = tuple(cell(column, group[1], groups, ids)
                              if placed_at.get(group[1]) == level else PlannedCell(column, ())
                              for column, group, _ in columns)
            section = block.section if own else label(combination[0])
            indent = block.indent + (headed.index(level) if level is not None else len(headed))
            return PlannedRow(label(combination[depth - 1]), "", cells, section, indent)

        def lead(combination: tuple) -> PlannedRow:
            """The lead row under the groups above the last (K2); its extra columns by the
            lead's own cells, else empty (real-5)."""
            above = combination[:-1]
            groups = {name: ("id", group["id"]) for name, group in zip(block.by, above,
                                                                        strict=False)}
            ids = {group["id"] for group in above}
            cells = tuple(extra_cell(column, lead_extra.get(group[1]), dict(groups))
                          if group[0] == EXTRA
                          else item_cell(column, group, lead_of.get(within.get(column, "")),
                                         groups, ids) for column, group, _ in columns)
            section = block.section if own else label(combination[0])
            return PlannedRow(block.lead_row.label, "", cells, section,
                              block.indent + len(headed))

        def occurs(planned_row: PlannedRow) -> bool:
            """Whether a row of the last grouping is shown (K7)."""
            if block.occurring is None or rows is None:
                return True
            for planned_cell in planned_row.cells:
                if planned_cell.column in extra_columns:  # a test is no count (K10)
                    continue
                for item in planned_cell.shown:
                    if item.name != block.occurring:
                        continue
                    if item.ard not in rows:
                        return True  # fill names the result the ARD does not have
                    value = rows[item.ard].get("raw_value")
                    if value is not None and value > 0:
                        return True
            return False

        made: list[PlannedRow] = []
        previous: tuple = ()
        lead_at: tuple | None = None
        for combination in product(*([group for group in ordered_groups(name)
                                      if name not in listed or group["id"] in listed[name]]
                                     for name in block.by)):
            last = row(combination, None)
            shown = occurs(last)
            starts = block.lead_row is not None and combination[:-1] != lead_at
            if not shown and not starts:
                continue
            for level in headed:
                depth = block.by.index(level) + 1
                if previous[:depth] != combination[:depth]:  # its group starts here
                    made.append(row(combination, level))
            if starts:
                made.append(lead(combination))
                lead_at = combination[:-1]
            if shown:
                made.append(last)
            previous = combination
        return made

    def by_groups(block: layouts.Block) -> list[PlannedRow]:
        """The statistic rows of the block's analyses for every pair of row groups (real-3):
        a group of the first grouping is the section, one of the second a row without cells
        above them; with columns.within the analyses stand side by side in their columns,
        without it one after the other, each under its own heading."""
        outer, inner = block.by
        labels = dict(block.labels)
        empty = tuple(PlannedCell(column, ()) for column, _, _ in columns)

        def label(group: dict) -> str:
            return labels.get(group["id"], str(group.get("name") or ""))

        def stat_cells(row: layouts.StatisticRow, groups: dict[str, results.Group],
                       showing: dict[str, layouts.Shown]) -> tuple[PlannedCell, ...]:
            """The cells of a statistic row: in each column, the analysis it shows."""
            made = []
            for column, group, _ in columns:
                item = showing.get(within.get(column, ""))
                if item is None:
                    made.append(PlannedCell(column, ()))
                    continue
                analysis, every = placed(item.analysis, group)
                every.update(groups)
                made.append(PlannedCell(column, tuple(
                    _shown(event, part, ard_id(event, analysis, part.operation, every),
                           analysis["id"])
                    for part in row.parts)))
            return tuple(made)

        made = []
        for first_group in ordered_groups(outer):
            section = label(first_group)
            for second_group in ordered_groups(inner):
                groups = {outer: ("id", first_group["id"]), inner: ("id", second_group["id"])}
                present = [item for item in block.shown if first_group["id"] not in item.skip
                           and second_group["id"] not in item.skip]
                if not present:
                    continue
                if within:
                    made.append(PlannedRow(label(second_group), "", empty, section))
                    showing = {item.column or "": item for item in present}
                    made += [PlannedRow(row.label, row.cell, stat_cells(row, groups, showing),
                                        section, row.indent) for row in block.statistics]
                    continue
                for item in present:
                    made.append(PlannedRow(item.heading.format(group=label(second_group)), "",
                                           empty, section))
                    made += [PlannedRow(row.label, row.cell,
                                        stat_cells(row, groups, {"": item}), section, row.indent)
                             for row in block.statistics]
        return made

    planned = []
    for block in layout.blocks:
        if block.kind == "statistics":
            planned += statistics(block)
            continue
        if block.kind == "by_groups":
            planned += by_groups(block)
            continue
        if block.kind == "group_rows":  # real-4, K1
            planned += group_rows(block)
            continue
        if block.kind == "groups":
            planned += by_group(block)
            continue
        if block.kind == "terms":
            planned += terms(block)
            continue
        if block.kind == "header":
            label = block.label if block.label is not None else " ".join(
                sections.get("Rowlabel Header", []))
            planned.append(PlannedRow(label, block.cell, cells(block, None),
                                      layouts.HEADER_SECTION))
            continue
        for analysis_id, label in block.analyses:
            planned.append(PlannedRow(layouts.analysis_label(event, analysis_id, label),
                                      block.cell, cells(block, analysis_id), block.section,
                                      block.indent, block.zero))
    if layout.subjects is not None and rows is not None:  # amendment of catalog-5a
        header = next(block for block in layout.blocks if block.kind == "header")
        empty = _without_subjects(tuple(columns), cells(header, None), layout.subjects, rows)
        planned = [replace(row, cells=tuple(
            _of_no_subjects(row, cell, rows, layout.missing) if cell.column in empty else cell
            for cell in row.cells)) for row in planned] if empty else planned
    titles = layout.titles if layout.titles is not None else tuple(sections.get("Title", []))
    footnotes = layout.footnotes if layout.footnotes is not None else tuple(
        [*sections.get("Abbreviation", []), *sections.get("Footnote", [])])
    return Plan(layout.output, titles, footnotes, tuple(columns), tuple(planned), layout.missing,
                spanners, layout.rounding)


Texts = dict[tuple[str, str], str]  # (ARD row, pattern) -> the text it is shown as


def cell_text(template: str, shown: tuple[Shown, ...], texts: Texts) -> str:
    """A cell template filled with the text of every part; an empty cell shows nothing."""
    if not shown:
        return ""
    return template.format(**{item.name: texts[(item.ard, item.pattern)] for item in shown})


def cell_rows(shown: tuple[Shown, ...], template: str | None = None) -> list[str]:
    """The ARD rows of a cell, each once, in the order of its parts; with a template, those
    of the parts it names (a cell of a count of zero may show the count alone). A
    placeholder of a mock shell (its ARD row is "") names none."""
    names = None if template is None else set(layouts.template_names(template))
    return list(dict.fromkeys(item.ard for item in shown
                              if item.ard and (names is None or item.name in names)))


def _ard_of(cell: PlannedCell, template: str) -> list[str]:
    """The ARD rows a cell names: those of the parts its template names, and of all its parts
    when it shows the missing text alone (`valued` empty; amendment of catalog-5a)."""
    return cell_rows(cell.shown, None if cell.valued == () else template)


def _row_decimals(row: PlannedRow, decimals: Decimals | None) -> int | None:
    """The decimals of the data a row summarizes: the largest among the results it shows
    with `relative` (tfl.decimals.rule, relative_to_data: "the largest number of decimals
    among the values summarized in the row"; the review of std-2c2, F2); None when the
    grid builder was given none of them."""
    if decimals is None:
        return None
    return max((decimals[item.ard] for cell in row.cells for item in cell.shown
                if item.relative is not None and item.ard in decimals), default=None)


def _pattern(item: Shown, value: float | int | None, known: int | None) -> str:
    """The pattern a result is shown by: its part's; for a part with `relative`, the
    decimals of the data of its row (`known`) plus the part's number
    (i23.relative-decimals)."""
    if item.relative is None or value is None:
        return item.pattern
    if known is None:
        raise GridError(
            f"{item.ard}: the layout shows it with the decimals of the data plus "
            f"{item.relative} (tfl.decimals.rule, relative_to_data), and the grid builder "
            f"was not given the decimals of the data of {item.analysis} (backlog "
            "i23.relative-decimals)")
    return layouts.relative_pattern(known + item.relative)


def _our_texts(planned: Plan, rows: Rows | None,
               decimals: Decimals | None = None) -> tuple[Texts, list[str]]:
    """The text of every result of the plan by our display rule; and what is missing."""
    texts: Texts = {}
    absent = []
    for row in planned.rows:
        known = None if rows is None else _row_decimals(row, decimals)
        for cell in row.cells:
            for item in cell.shown:
                key = (item.ard, item.pattern)
                if rows is None:
                    texts[key] = methods.pattern_text(None, item.pattern, mock=True)
                elif item.ard not in rows:
                    absent.append(item.ard)
                else:
                    value = rows[item.ard]["raw_value"]
                    pattern = _pattern(item, value, known)
                    try:
                        if item.pvalue is not None:  # display.pvalue (real-4)
                            p = item.pvalue
                            text = methods.pvalue_text(
                                value, pattern, rounding=planned.rounding, below=p.below,
                                above=p.above, flag=p.flag, trailing_zeros=p.trailing_zeros,
                                rounding_steps=p.rounding_steps)
                        else:
                            text = methods.pattern_text(value, pattern, rounding=planned.rounding)
                    except methods.MethodError as error:
                        # Refused, not raised past the grid (the review of std-2c2, F2).
                        raise GridError(f"{item.ard}: the pattern {pattern}: {error}") from error
                    text = planned.missing if text is None else text
                    if texts.get(key, text) != text:
                        raise GridError(f"{item.ard} stands in two rows whose data have other "
                                        "decimals; its text would differ")
                    texts[key] = text
    return texts, sorted(set(absent))


def fill(planned: Plan, rows: Rows | None, decimals: Decimals | None = None) -> dict:
    """The grid of a plan. With `rows` None it is the mock shell. `decimals`: the decimals
    of the data of each result of a continuous summary, for a part with `relative`."""
    texts, absent = _our_texts(planned, rows, decimals)
    if absent:
        message = (f"{len(absent)} results of the layout are not in the ARD, for example "
                   f"{absent[0]}")
        values = {"=" + quote(str(group[1]), safe="") for _, group, _ in planned.columns
                  if group[0] == "value"}
        if any(part in values for key in absent for part in key.split("/")):
            # The review of real-3a, F2: no silent zero and no number without its ARD row.
            message += (". The column grouping is data-driven: a group without a record of an "
                        "analysis has no result there (rules I9, I10). List the groups before "
                        "the engines run (defined groups, as specfirst.gen.gold."
                        "resolve_groupings does, ADR-007), and the engine gives the group its "
                        "count of 0 (rule I11)")
        raise GridError(message)
    made = []
    for number, row in enumerate(planned.rows, start=1):
        record: dict[str, object] = {"id": f"r{number}", "label": row.label}
        if row.indent:
            record["indent"] = row.indent
        if row.section is not None:
            record["section"] = row.section
        record["cells"] = []
        for cell in row.cells:
            template = template_of(row, cell, rows)
            record["cells"].append({
                "id": f"cell:{quote(planned.output, safe='')}/r{number}/{cell.column}",
                "column": cell.column, "text": cell_text(template, cell.shown, texts),
                "ard": _ard_of(cell, template)})
        made.append(record)
    spanners = dict(planned.spanners)
    return {"schema": SCHEMA, "output_id": planned.output, "titles": list(planned.titles),
            "columns": [{"id": column, "label": label,
                         **({"spanner": spanners[column]} if column in spanners else {})}
                        for column, _, label in planned.columns],
            "rows": made, "footnotes": list(planned.footnotes)}


def build(event: ars.Event, layout: layouts.Layout, rows: Rows,
          decimals: Decimals | None = None) -> dict:
    """The grid of an output from its layout and the ARD rows; `decimals`, the decimals of
    the data of each result of a continuous summary (`ard.Engine.data_decimals`), for a
    part with `relative`, taken by row."""
    return fill(plan(event, layout, rows), rows, decimals)


def shell(event: ars.Event, layout: layouts.Layout) -> dict:
    """The mock shell of an output: the grid without results, masks in place of numbers."""
    return fill(plan(event, layout, None), None)


def grid_problems(grid: object, root: Path) -> list[str]:
    """Why a value is not a grid: the schema, and what the schema cannot say."""
    found = schemas.problems("grid", grid, root=root)
    if found:
        return found
    columns = [column["id"] for column in grid["columns"]]
    if columns != [f"c{number}" for number in range(1, len(columns) + 1)]:
        found.append("the columns are not numbered c1, c2, ... in order")
    output = quote(grid["output_id"], safe="")
    for number, row in enumerate(grid["rows"], start=1):
        if row["id"] != f"r{number}":
            found.append(f"row {row['id']}: the rows are not numbered r1, r2, ... in order")
        if [cell["column"] for cell in row["cells"]] != columns:
            found.append(f"row {row['id']}: its cells are not one per column, in order")
        found += [f"cell {cell['id']}: its ID is not that of its row and column"
                  for cell in row["cells"]
                  if cell["id"] != f"cell:{output}/{row['id']}/{cell['column']}"]
    return found


def numeric(cell: dict) -> bool:
    """A cell that prints a number: its text holds a digit."""
    return any(character.isdigit() for character in cell["text"])


# ---- P2 for grid text: the formatted values of a reference ---------------------------


@dataclass
class DisplayComparison:
    output: str
    cells: int = 0
    results: int = 0  # results shown, over all cells
    equal: int = 0  # cells whose text is the reference's
    classified: Counter = field(default_factory=Counter)  # class -> cells with a difference
    differing: dict[str, tuple[str, str]] = field(default_factory=dict)  # cell -> (ours, theirs)
    no_reference: list[str] = field(default_factory=list)  # results the reference does not format
    problems: list[str] = field(default_factory=list)
    formats_used: set[str] = field(default_factory=set)  # entries of `formats` that hold
    uncompared: int = 0  # cells with a result the reference does not format (issue #31)
    shell_rows: int = 0  # rows of the mock shell held against the table shell (F1 of real-3a)
    shell_lines: int = 0  # rows of the table shell with cells

    def lines(self) -> list[str]:
        said = [f"grid {self.output}: {self.cells} cells show {self.results} results; "
                f"{self.equal} cells equal the reference's formatted values, "
                f"{len(self.differing)} differ, {sum(self.classified.values())} of them "
                "with one class"]
        said += [f"  {count} cells differ by a result classed {name}"
                 for name, count in sorted(self.classified.items())]
        if self.no_reference:
            said.append(f"  results the reference gives no formatted value for: "
                        f"{len(self.no_reference)} (their cells are not compared)")
        return said


def reference_text(item: results.Embedded, pattern: str) -> str | None:
    """The reference's own raw value, shown by our display rule under the same pattern."""
    if item.printed == "":
        return None
    try:
        return methods.pattern_text(float(item.printed), pattern)
    except (ValueError, methods.MethodError):
        return None


def other_rule_text(ours: float, pattern: str) -> str | None:
    """real-3's other rule: the value rounded first to 12 significant digits, as the
    reference writes its raw values, then shown by the pattern (half_problem; the cell proof
    of the same name of the CSR comparison, real-4's S-lab2)."""
    return methods.pattern_text(float(f"{ours:.12g}"), pattern)


def half_problem(item: results.Embedded, ours: object, pattern: str, cls: str) -> str | None:
    """Why the proof `half_in_floating_error` does not hold; None when it does (real-3).

    What it shows, and no cause beyond it: the reference's raw value, as it is written,
    lies exactly on a half at the decimals of the pattern, and its formatted value is that
    value under the pattern; our value is the same number within the relative 1e-9 of
    rule R11, on the other side of the half, so our display rule rounds it the other way;
    and the other rule, which first rounds the value to 12 significant digits (as the
    reference writes its raw values) and then applies the pattern, gives the reference's
    formatted value from our value. That is the build of the alternative that PLAN.md
    section 4.8 asks of a `rule_choice`, for one result. On the pilot the value is a change
    of 0.05 (such as 36.94 - 36.89) that binary floating point holds as
    0.04999999999999716, in the public reference ADaM as in ours.
    """
    from decimal import Decimal, InvalidOperation

    if cls != "rule_choice":
        return "a value at a half in floating error proves a rule_choice only"
    decimals = len(methods.pattern_mask(pattern)[1].partition(".")[2])
    try:
        exact = Decimal(item.printed)
    except InvalidOperation:
        return f"the reference's raw value {item.printed!r} is no number"
    if not isinstance(ours, float) or not exact.is_finite() or (
            abs(exact.scaleb(decimals)) % 1 != Decimal("0.5")):
        return (f"the reference's raw value {item.printed} is not on a half at {decimals} "
                "decimals")
    if not results.same(float(exact), ours):
        return f"our value {ours!r} is not the reference's {item.printed} within a relative 1e-9"
    if (Decimal(repr(ours)) - exact) * (1 if exact > 0 else -1) >= 0:
        return f"our value {ours!r} is not on the other side of the half {item.printed}"
    if reference_text(item, pattern) != item.formatted:
        return (f"the reference's formatted value {item.formatted!r} is not its raw value "
                f"{item.printed} under the pattern {pattern!r}")
    other = other_rule_text(ours, pattern)
    if other != item.formatted:
        return (f"our value rounded to 12 significant digits under the pattern is {other!r}, "
                f"not the reference's {item.formatted!r}")
    return None


def compare_reference(event: ars.Event, layout: layouts.Layout, grid: dict, rows: Rows,
                      explained: dict[str, str],
                      formats: dict[str, dict] | None = None) -> DisplayComparison:
    """Compare every cell text of a grid with the formatted values the event embeds.

    The expected text of a cell is its template filled with the reference's
    `formattedValue` of every result it shows. A cell that differs is
    classified when every part that differs shows a result whose own
    difference from the reference has a class and a proof that holds
    (`explained`: ARD row -> class), the reference's formatted value is its
    own raw value under the same pattern, and all such parts have the same
    class. A part may differ by display only (`formats`, issue #31: ARD row ->
    entry of the exceptions file): the reference's raw value under the
    pattern is our text, and its formatted value, the entry's, is not; the
    part then has the entry's class. Any other difference is a difference
    with no class.

    The grid is also held against the plan: its cells must show the results
    the layout asks for, with the text our display rule gives; every result
    the reference formats for an analysis of the output must be shown by a
    cell; no cell shows an analysis the reference does not list for the
    output (when it embeds results; the review of real-3a, F3); and the rows
    must show the analyses in the order in which the reference lists them.
    In a column without subjects (the layout's `subjects`, amendment of
    catalog-5a) a cell leaves out its parts without a value: the reference may
    have no text for such a part or the missing text, and any other text is a
    problem; where the cell shows the missing text alone, a value the reference
    shows for one of its parts is a difference, whatever it has for the others.
    A cell of a count of zero with a template of its own (`zero`) is held as in
    any column: a text of the reference for a part that template leaves out,
    the missing text too, is a result no cell shows.

    What this cannot see: formatted values are of results, not of cells.
    Which results share a cell, in which order, and with what text between
    them is held against the example's table shell where the kit pins one
    (specfirst.machine.shells, F1), as are the row labels and the sections;
    two parts with the same mask ("XX.X, XX.X") are told apart only by the
    label of a statistic row, which the layout holds against the labels of
    the ARS operations it shows ("Q1, Q3"; the review of real-3, F2);
    a part of a body row that names another analysis than its row's is
    refused by the layout unless the row's results are computed from it
    (F3). Held against nothing here: the titles, the footnotes and the
    indents, which the layout or the ARS display gives. A cell whose result
    the reference gives no formatted value for is counted as not compared
    and does not fail this comparison (`uncompared`); a gate that asks for
    none says so by its counts (the review of real-3a, F9).
    """
    found = DisplayComparison(layout.output)
    try:
        planned = plan(event, layout, rows)
    except GridError as error:
        found.problems.append(str(error))
        return found
    ours, absent = _our_texts(planned, rows)
    found.problems += [f"{key}: the layout shows it, the ARD does not have it" for key in absent]
    embedded = results.embedded(event)
    by_id = {row["id"]: row for row in grid.get("rows", [])}
    if [column["label"] for column in grid.get("columns", [])] != [
            label for _, _, label in planned.columns]:
        found.problems.append("the columns of the grid are not those of the layout")
    if len(by_id) != len(planned.rows):
        found.problems.append(f"the grid has {len(by_id)} rows, the layout gives "
                              f"{len(planned.rows)}")
    # The stamp of unconfirmed decisions is the build's, not the layout's (ADR-030).
    if (grid.get("titles"), unconfirmed.without_stamp(grid.get("footnotes"))) != (
            list(planned.titles), list(planned.footnotes)):
        found.problems.append("the titles or the footnotes of the grid are not those of the "
                              "layout")
    shown: set[str] = set()
    for number, row in enumerate(planned.rows, start=1):
        record = by_id.get(f"r{number}")
        cells = {cell["column"]: cell for cell in (record or {}).get("cells", [])}
        if record is not None and record["label"] != row.label:
            found.problems.append(f"row r{number}: the label is not that of the layout")
        for cell in row.cells:
            there = cells.get(cell.column)
            where = f"cell r{number}/{cell.column}"
            if there is None:
                found.problems.append(f"{where}: the layout has it, the grid does not")
                continue
            found.cells += 1
            found.results += len(cell.shown)
            wanted = _ard_of(cell, template_of(row, cell, rows))
            shown.update(wanted)
            parts = cell.shown
            if cell.valued:  # amendment of catalog-5a: some parts have no value and are left out
                parts = tuple(item for item in cell.shown if item.name in cell.valued)
                shown.update(item.ard for item in cell.shown if item.ard in embedded
                             and embedded[item.ard].formatted == planned.missing)
            if there["ard"] != wanted:
                found.problems.append(f"{there['id']}: its ARD rows are not those the layout "
                                      "shows there")
                continue
            if any(key in absent for key in wanted):
                continue  # reported above
            if there["text"] != cell_text(template_of(row, cell, rows), cell.shown, ours):
                found.problems.append(f"{there['id']}: the text {there['text']!r} is not what "
                                      "the layout and the ARD give")
                continue
            without = [key for key in wanted
                       if key not in embedded or embedded[key].formatted is None]
            given = []
            if cell.valued == ():  # the missing text alone: a value the reference has shows here
                parts = tuple(item for item in parts if item.ard not in without)
                given = [embedded[item.ard].formatted for item in parts
                         if embedded[item.ard].formatted != planned.missing]
            if without:
                found.no_reference += without
                if not given:
                    found.uncompared += 1
                    continue
            theirs = " ".join(given) if given else cell_text(template_of(row, cell, rows), parts, {
                (item.ard, item.pattern): embedded[item.ard].formatted for item in parts})
            if there["text"] == theirs:
                found.equal += 1
                continue
            found.differing[there["id"]] = (there["text"], theirs)
            classes, reasons = set(), []
            for item in parts:
                text = ours[(item.ard, item.pattern)]
                if text == embedded[item.ard].formatted:
                    continue
                if item.ard in (formats or {}):
                    entry = formats[item.ard]
                    raw = reference_text(embedded[item.ard], item.pattern)
                    half = entry["proof"].get("kind") == "half_in_floating_error"
                    if entry["formatted"] != embedded[item.ard].formatted:
                        reasons.append(f"{item.ard}: the exceptions give the formatted value "
                                       f"{entry['formatted']!r}, the reference has "
                                       f"{embedded[item.ard].formatted!r}")
                    elif half:
                        problem = half_problem(embedded[item.ard], rows[item.ard]["raw_value"],
                                               item.pattern, entry["class"])
                        if problem:
                            reasons.append(f"{item.ard}: {problem}")
                        else:
                            classes.add(entry["class"])
                            found.formats_used.add(item.ard)
                    elif raw != text:
                        reasons.append(f"{item.ard}: the reference's raw value "
                                       f"{embedded[item.ard].printed} under the pattern "
                                       f"{item.pattern!r} is {raw!r}, ours is {text!r}: the "
                                       "values differ, not their display")
                    else:
                        classes.add(entry["class"])
                        found.formats_used.add(item.ard)
                    continue
                if item.ard not in explained:
                    reasons.append(f"{item.ard} is shown as {text!r}, the reference "
                                   f"has {embedded[item.ard].formatted!r}, and the result has "
                                   "no classified difference")
                elif reference_text(embedded[item.ard], item.pattern) != embedded[
                        item.ard].formatted:
                    reasons.append(f"{item.ard}: the reference's formatted value "
                                   f"{embedded[item.ard].formatted!r} is not its raw value "
                                   f"{embedded[item.ard].printed} under the pattern "
                                   f"{item.pattern!r}")
                else:
                    classes.add(explained[item.ard])
            if reasons or len(classes) != 1:
                reasons = reasons or [f"its parts have the classes {', '.join(sorted(classes))}"]
                found.problems.append(f"{there['id']}: text {there['text']!r}, reference "
                                      f"{theirs!r}: a difference with no class: "
                                      + "; ".join(reasons))
            else:
                found.classified[classes.pop()] += 1
    listed = ars.listed_analyses(event, layout.output)
    for key, item in sorted(embedded.items()):
        if item.analysis_id in listed and item.formatted is not None and key not in shown:
            found.problems.append(f"{key}: the reference formats this result of the output "
                                  f"({item.formatted!r}), and no cell shows it")
    if embedded:
        # The review of real-3a, F3: a row of another output. A reference that embeds results
        # lists the analyses of each output; a cell shows those analyses only.
        others = sorted({item.analysis for row in planned.rows for cell in row.cells
                         for item in cell.shown if item.analysis not in listed})
        found.problems += [f"the grid shows results of {name}, which the reference does not list "
                           "for the output" for name in others]
    # The formatted values cannot say in which order the parts of a cell stand (the table
    # shell does, specfirst.machine.shells). The list does say in which order the analyses
    # of the output stand.
    ours_in_order = list(dict.fromkeys(item.analysis for row in planned.rows
                                       for cell in row.cells for item in cell.shown
                                       if item.analysis in listed))
    theirs_in_order = [name for name in listed if name in ours_in_order]
    if ours_in_order != theirs_in_order:
        found.problems.append("the rows show the analyses in the order "
                              f"{', '.join(ours_in_order)}; the reference lists them as "
                              f"{', '.join(theirs_in_order)}")
    return found
