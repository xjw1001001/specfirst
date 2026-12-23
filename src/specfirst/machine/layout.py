"""Layout spec v0 (PLAN.md section 7.4, ADR-003): what a display needs and ARS does not hold.

A layout belongs to one output of an ARS reporting event. It names the
column axis, the row axis and, for every cell, the results it shows and
the pattern each result is shown by. It holds rules, no numbers (rule R6).

    layout: 0
    output: <ARS output ID>
    titles: [text, ...]       optional; default: the Title section of the output's display
    footnotes: [text, ...]    optional; default: its Abbreviation and Footnote sections
    missing: ""               optional; the text of a result that has no value
    subjects: <part>          optional (amendment of catalog-5a): the part of the header
                              block that holds the subjects of a column. Where it is 0
                              a cell shows the parts that have a value, one blank between
                              two, or the missing text alone
    columns:
      grouping: <ARS grouping ID>    one column per group
      values: [text, ...]            a data-driven grouping only: its values, in
                                     the order of the columns; default: the values
                                     the results have, sorted
      labels: {<group>: text}        optional; default: the name of a defined
                                     group, the value of a data-driven one
      extra:                         optional (amendment of real-5b): columns after
        - {id: <name>, label: text}  those of the groups, which are no group; their
                                     cells are empty unless a row fills them; an
                                     extra column may have a `spanner` (issue #31),
                                     a header over it and its neighbours with the
                                     same spanner
      within:                        optional (real-3): one column per group and
        - {id: <name>, label: text}  item, in this order: the item's label is the
                                     column's, the group's label its spanner. A
                                     layout with `within` has header, groups (real-4,
                                     K6), by_groups and group_rows (real-4, K2)
                                     blocks only; its extra columns stand after the
                                     columns of every group, the total's too, filled
                                     in each row of a groups or group_rows block
                                     (real-4, K10); its header block may have a
                                     label only (its cells empty)
      total:                         optional (amendment of std-2c): one more group
        grouping: <ARS grouping ID>  after those of the column grouping, the one
        label: text                  group of this grouping. Its cells show the
        suffix: text                 analysis the cell shows in the other columns
                                     with the suffix appended to its ID ("_Tot"),
                                     split by this grouping in place of the column
                                     grouping; a comparison (a statistics block whose
                                     analysis has no results by group) leaves it empty
      sets:                          optional (real-4, K3): the columns of the groups
        - {id: <name>, label: text,  set by set, every group once in each set, the
           suffix: text}             set's label their spanner. A column of a set shows
                                     the analysis its cell names with the set's suffix
                                     appended to its ID (a twin of the same groupings,
                                     on the set's records; "" the analysis itself),
                                     its count included. A layout with `sets` has
                                     header and statistics blocks only, and no total,
                                     extra, within or statistics columns
      statistics:                    optional (real-4, K1), in place of `grouping`: one
        - {id: <name>, label: text}  column per item, left to right, each showing one
                                     statistic of the rows' groups; an item may have a
                                     `spanner`. A layout with `statistics` has a header
                                     block with a label only (its cells are empty) and
                                     group_rows blocks, and no total, extra or within
      order: <rule>                  optional (amendment of std-2c): the rule that
                                     orders the values of a data-driven column
                                     grouping before the engines run
                                     (specfirst.gen.gold.resolve_groupings); the grid
                                     does not read it
    rounding: half_away_from_zero   optional (amendment of std-2c): the rounding rule of
                              every pattern, one of the registry's (methods.ROUNDING_RULES)
    rows:                     blocks, from the top
      - kind: header          one row, shown in the table header under the column labels
        label: text           optional; default: the Rowlabel Header section of the display
        cell: "{N}"
        parts:
          N: {analysis: <analysis ID>, operation: <operation ID>, pattern: "(N=XX)"}
      - kind: analyses        one row per listed analysis
        section: text         optional; a name the rows of the block share
        indent: 0             optional
        cell: "{n} {pct}"
        parts:
          n: {operation: <operation ID>}
          pct: {operation: <operation ID>, pattern: "( XX.X)"}
        analyses:
          - <analysis ID>                    label: the analysis's label, else its name
          - {id: <analysis ID>, label: text}
          - {id: <analysis ID>, extra: {<name>: {cell, parts}}}   optional (real-4, K5):
                              the cells of extra columns in the analysis's row; each part
                              names an analysis that compares the column grouping alone

      - kind: statistics      one row per statistic of one analysis (ADR-003, amendment
                              of real-5a)
        analysis: <analysis ID>
        section: text         optional
        indent: 0             optional; the indent of every row that gives none
        columns: [<group>, ...]   optional; the groups of the column grouping whose
                              columns show results. The cells of the other columns are
                              empty. Default: every column.
        rows:
          - label: text
            indent: 1         optional
            cell: "{mean} ({sd})"
            parts:
              mean: {operation: <operation ID>, pattern: "X.X"}
              sd: {operation: <operation ID>, pattern: "X.XX"}
            extra:            optional: the cells of extra columns in this row
              <name>: {cell: "{p}", parts: {p: {analysis: <ID>, operation: <ID>}}}

      - kind: groups          one row per group of a row grouping (amendment of real-5b)
        analysis: <analysis ID>   its groupings: the column grouping and the row
                              grouping, both with results by group
        analyses:             with columns.within (real-4, K6), in place of
          - {analysis: <ID>, column: <name>}   `analysis`: one analysis for each item,
                              split as `analysis` is; its cells stand in the item's
                              column of every group
        grouping: <ARS grouping ID>   the row grouping, with defined groups; or
                              data-driven (amendment of std-2c): one row per value
                              the results have, A to Z, and in a mock shell one
                              placeholder row (the categories of a house template,
                              which specfirst.gen.gold may list as groups)
        section: text         optional
        indent: 0             optional
        labels: {<group>: text}   optional; default: the name of the group (of a
                              data-driven grouping: {<value>: text}, default the value)
        cell: "{n} ({pct})"
        parts:
          n: {operation: <operation ID>, pattern: "XX"}
        extra:                optional (issue #31): the cells of extra columns in the
          <name>: {cell: "{p}", parts: {p: {analysis: <ID>, operation: <ID>}}}
                              first row of the block (its lead row when it has one);
                              the analysis compares the column grouping and the row
                              grouping (a test of the table of the two). Under
                              columns.within (real-4, K10): the cells of extra
                              columns in every row of a group; the analysis compares
                              the column grouping, is split by the row grouping and
                              by nothing else, and may compare one grouping more
                              (the categories of the table its test reads)
        lead:                 optional (real-4, K5): a row above the rows of the groups,
          label: n            such as the count of the subjects the block counts; each
          cell: "{n}"         part names its analysis, of the dataset and analysis set
          parts:              of the block's analysis, whose only grouping is the column
            n: {analysis: <ID>, operation: <ID>, pattern: "XX"}   grouping, by group
        extra_rows:           optional (real-4, K5): the cells of extra columns in the
          <group>:            row of a named group of a row grouping that lists its
            <name>: {cell: "{p}", parts: {p: {analysis: <ID>, operation: <ID>}}}
                              groups; each part's analysis compares the column grouping
                              and is split by no grouping (a test of the table its
                              analysis defines, such as one group against the rest)
        total_row:            optional, with columns.within (real-4, K6): a row after
          label: TOTAL        the rows of the groups, shown by the block's cell and
          analyses:           parts; for each item, an analysis of the records of the
            - {analysis: <ID>, column: <name>}   block's analysis of that item whose
                              only grouping is the column grouping, by group

      - kind: terms           one row per value of a data-driven row grouping (issue #31)
        analysis: <analysis ID>   split by the column grouping and the row grouping
        grouping: <ARS grouping ID>   the row grouping, data-driven: its rows are the
                              values the results have
        sort: alphabetical    the order of the rows: alphabetical (A to Z, level by
                              level); descending (amendment of std-2c: every level by
                              the sum over the columns of the groups of the result
                              of the part `by`, largest first, A to Z on a tie); or
                              descending_in_column (the first level A to Z, the
                              nested one by the result of the part `by` in the
                              column whose label is `column`, largest first, A to Z
                              on a tie)
        by: n                 descending, descending_in_column: the part that orders
        column: text          descending_in_column: the label of the column
        threshold: {part: pct, at_least: 5}   optional (amendment of std-2c): a row of
                              the last level is shown only when the result of the part
                              is at least this in one column of a group (not the
                              total); with `nested`, a row of the first level only when
                              one of its nested rows is. With `pooled: {analysis: <ID>,
                              operation: <ID>}` (amendment of catalog-4, ADR-029,
                              decision 6) the part is a count and the columns of the
                              groups are taken together: the row is shown only when
                              100 times the sum of the part's results over those
                              columns, divided by the sum over them of the named
                              result (the subjects of each column), is at least this
        zero: {part: n, cell: "{n}"}   optional (amendment of std-2c), also in an
                              analyses and a groups block: when the result of the part
                              is 0, the cell shows this template, whose parts are some
                              of the block's
        section: text         optional
        indent: 0             optional
        truncate: 40          optional (real-4): the labels of the rows of this level are
                              cut after this many characters (display.truncate); the rows
                              are ordered and filled by the whole value
        cell: "{n} {pct}"
        parts: {...}          as in a groups block
        extra:                optional: the cells of extra columns in every row; the
          <name>: {cell, parts}   analysis compares the column grouping and is split
                              by the row grouping; a value it has no result for has
                              an empty cell there
        nested:               optional: under each row, one row per value of a second
          analysis: <ID>      data-driven grouping that occurs with it; the analysis is
          grouping: <ID>      split by the column grouping, the row grouping and this
          indent: 1           one, and its rows take the cell and parts of the block
          extra: {...}        as above, split by both row groupings
          parts: {e: <ID>}    optional (amendment of std-2c): the analysis of a part
                              that names one in the block (the events of a term)
          truncate: 38        optional (real-4): as for the first level

      - kind: by_groups       the statistic rows of one or more analyses for every pair of
                              groups of two row groupings (real-3: the vital signs by
                              parameter and visit)
        by: [<ID>, <ID>]      two row groupings with defined groups: a group of the first
                              is the section of its rows, a group of the second a row
                              without cells above them
        labels: {<group>: text}   optional; default: the name of the group
        indent: 1             optional: the indent of the statistic rows
        analyses:             each split by the column grouping and the two row groupings,
          - analysis: <ID>    all of one method
            column: <name>    with columns.within: the item whose column it fills
            heading: "{group}"    without columns.within: the row above its rows;
                              {group} is the group of the second grouping
            skip: [<group>, ...]  optional: the groups of the row groupings it has no
                              rows for (its data subset leaves them without records; the
                              reference holds this, as every result it formats is shown)
        rows:                 the statistic rows, as in a statistics block; their parts
          - label: text       name operations of the analyses' method
            cell: "{n}"
            parts: {n: {operation: <ID>}}
      - kind: group_rows      under columns.statistics (real-4, K1) or columns.within
                              (real-4, K2): one row per group of the last row grouping
                              under each group of those above it
        by: [<ID>, ...]       one to four row groupings with defined groups; without
                              `section` and with two or more, a group of the first is the
                              section of its rows; every other grouping above the last
                              gives a heading row (the group's label) before the rows
                              under each of its groups (real-4, K4)
        labels: {<group>: text}   optional; default: the name of the group
        section: text         optional: the section of all the rows
        only: {<grouping>: [<group>, ...]}   optional: the groups of a row grouping the
                              block lists, in the grouping's order (real-4, K4)
        indent: 0             optional; a heading row one more than the level above it
        cells:                for each column of columns.statistics, the statistic it shows
          <column>: {analysis: <ID>, operation: <ID>, pattern: "XX.X"}   an analysis split
                              by the row groupings, nothing else
          <column>: {analysis: <ID>, operation: <ID>, at: <grouping>}   the cell stands on
                              the heading rows of that grouping (the CSR prints it in the
                              stub, as the arm's N); the analysis is split by it and by none,
                              some or all of the row groupings above it; such columns come
                              first (real-4, K4)
        skip: {<analysis>: [<group>, ...]}   optional: the groups an analysis has no rows
                              for; its cells in the rows of these groups are empty
        Under columns.within (real-4, K2), in place of the cells above:
        cells:                for each item of columns.within, its cell in the column of
                              every group (the total column: the twin of its analysis)
          <item>: {analysis: <ID>, cell: "{mean} ({sd})", parts: {mean: {operation: <ID>,
                              pattern: "XX.X"}, ...}}   an analysis split by the column
                              grouping and the row groupings, nothing else; every part a
                              result of it; no cell on a heading row
        lead:                 optional: a row above the rows of the last grouping under
          label: text         each group of those above it (the "n" of a shift table)
          cells: {<item>: {analysis, cell, parts}}   an analysis split by the column
                              grouping and the row groupings above the last, of the
                              dataset and analysis set of the rows' analysis of its item
          extra: {<column>: {cell, parts}}   optional (real-5): the cells of extra
                              columns on this row; the analysis of a part compares the
                              column grouping and at most one grouping more, and is split
                              by the row groupings above the last, nothing else
        zero: {part: n, cell: "{n}"}   optional: the cell of a count of zero of a row of
                              the last grouping; the part and the parts the cell names are
                              parts of every cell of the rows
        occurring: n          optional (real-4, K7): a row of the last grouping is shown
                              only where the result of this part, a part of every cell of
                              the rows, is above 0 in some column; a heading row only above
                              a row shown or a lead row; a mock shell shows every row
        extra:                optional (real-4, K10): the cells of extra columns in each
          <name>: {cell, parts}   row of the last grouping; the analysis compares the
                              column grouping, is split by the row groupings of the block
                              and by nothing else, and may compare one grouping more; a
                              heading row and a lead row leave them empty

A cell template is text with `{name}` where the part of that name goes. A
part is one result: an ARS operation of the row's analysis (in a header
block the part names its analysis). Its pattern is a pattern of the
registry's display.pattern; when the layout gives none, the `resultPattern`
of the ARS operation is taken, and a part with neither is an error. Two keys
of a part come with the amendment of std-2c: `below: "<0.001"`, the text of
a result below the smallest number its pattern shows (a p-value,
tfl.pvalue.format); and `relative: 1` in place of a pattern, the decimals of
the data plus this number (tfl.decimals.rule, relative_to_data). The data
are not in the ARD: the grid builder is given the decimals of the data of
each result of a continuous summary beside it (the engine's `data_decimals`,
backlog i23.relative-decimals), takes for a row the largest among the
results it shows (the review of std-2c2, F2), and refuses such a part
without them; its mock shell shows the mask of data without decimals.

real-4 (ADR-044, decision 7) adds the other keys of display.pvalue to a part
with a pattern: `above: ">0.99"`, a text that names one number, shown for a
result above it; `flag: {below: 0.15, text: "*"}`, a text appended to a
result below the number; and the entry's options `trailing_zeros: kept |
dropped` and `rounding_steps: once | twice`. A part with any of them, or with
`below`, is shown by display.pvalue; `rounding` stays the layout's.

A statistic row (of a statistics or a by_groups block) names its statistics
in its label: every label of an ARS operation of its method that stands in
the row label as a word is a part of the row, in that order ("Q1, Q3"). A
label the layout gives a group is not the name of another group of its
grouping. The analyses of a by_groups block stand in the order the
reference lists them (the review of real-3, F2).

A part of an analyses block that names an analysis shows a result the
row's results are computed from (the denominator of a percent, "{n}/{N}"),
or one of an analysis of the same records split the same way (amendment of
std-2c: the number of events beside the number of subjects);
the result of another row is refused. An analysis stands in one block of the
body of a layout; the count under the column headers may stand in the body
again (the review of real-3a, F3).

In a header block and an analyses block, an analysis has the column
grouping as its only grouping, with results by group. In a statistics block
it may also compare the column grouping (results by group false, as a test
does): its one result per operation is then shown in the one column its
`columns` lists. Columns that compare two arms are statistics blocks of
this kind: a comparison of each arm with a reference arm stands in the
columns of the arms that are compared (`columns`), and the reference's
column stays empty.

A terms block (issue #31) is the table by organ class and term: its rows are
known only from the results, so a mock shell shows one placeholder row per
level, `<name of the grouping>`, whose cells show masks and name no ARD row.

A by_groups block (real-3) is a table of observed values and changes by
parameter and visit. With `columns.within` (the horizontal layout) every
group of the column grouping has one column per analysis, and a pair of row
groups has one row without cells and the statistic rows, whose cells show
each analysis in its column; a column of an analysis that skips the pair is
empty. Without it (the vertical layout) each analysis that does not skip
the pair has its own row without cells, its `heading`, and its statistic
rows. The count under the column headers stands in the first column of
each group when the layout has `within`.

An extra column (real-5b) holds what belongs to no group, such as the
p-value of a test that compares all the groups (CSR Table 14-3.13). A row
of a statistics block fills it with a part of another analysis that
compares the column grouping, with its own cell template. A groups block
has one row per group of a row grouping, in the grouping's order, for an
analysis split by both groupings.

The amendment of std-2c (ADR-024, decision 4) adds what the house's layout
templates of draft 0 held and version 0 did not: the total column, the rule
of the column order (read before the engines run), the rounding rule, the
cell of a count of zero, the sorts of a terms block by frequency and its
threshold, a part of a terms block that shows another analysis with the
same groupings (the number of events beside the number of subjects), the
text of a p-value below the smallest shown, and decimals relative to the
data. A layout without these keys is built as before.

The amendment of catalog-4 (ADR-029, decision 6) adds one optional key to
the threshold of a terms block, `pooled`: the percentage of all columns of
the groups together (tfl.ae.socpt.threshold `min_percent_overall`). A
threshold without it is read as before.

The amendment under ADR-051 (part catalog-5a) adds one optional key of the
layout, `subjects`: the cells of a column without subjects show no brackets
and commas around results that have no value (specfirst.machine.grid). A
layout without it is built as before.

real-4's amendment (ADR-044, decision 7) adds the keys of display.pvalue on
a part (`above`, `flag`, `trailing_zeros`, `rounding_steps`) and
`truncate` on a level of a terms block. A layout without them is built as
before.

real-4's layout kinds (ADR-003, the amendment of real-4) add, to a groups
block, the lead row above its groups' rows (`lead`), which then holds the
first row's extra cells, and the extra cells of named rows (`extra_rows`),
and to an analysis of an analyses block the extra cells of its row
(`extra`) (K5); and, under columns.within, a groups block whose analyses stand in the
columns of the items (`analyses`), with a total row after the rows of its
groups (`total_row`) (K6); statistics as columns (`columns.statistics`, a
header block with a label only and `group_rows` blocks) (K1), with heading
rows for the levels of the stub between the section and the row, the
cells of a count printed in the stub on them (`at`), and the groups a
block lists (`only`) (K4); column sets, the groups once for each set of
records, a twin of each analysis by its suffix (`columns.sets`) (K3); and
group_rows blocks under columns.within, the cell of each item by its own
template, a lead row above the rows of the last grouping (`lead`) and the
cell of a count of zero (`zero`) (K2), with rows shown only where their
category occurs (`occurring`) (K7); and, beside columns.within, extra columns
after those of every group, filled in each row of a groups or group_rows block
by its `extra` (K10: the p-value of the table of arm and category of each
parameter, CSR Tables 14-6.02 and 14-6.03), and on the lead row of a group_rows
block by the `extra` of its `lead` (real-5: the p-value of each parameter, CSR
Tables 14-6.05 and 14-6.06). A layout without them is built as before.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from string import Formatter

import yaml

from specfirst.machine import ars, methods

FORMAT = 0
KINDS = ("header", "analyses", "statistics", "groups", "terms", "by_groups", "group_rows")
# The orders of the rows of a terms block: by value, A to Z (issue #31); by frequency
# (amendment of std-2c).
SORTS = ("alphabetical", "descending", "descending_in_column")
# The section of a grid row that is shown in the table header (ADR-003, decision 4).
HEADER_SECTION = "@header"
# The group of the total column in a plan (amendment of std-2c).
TOTAL = "total"
_KEYS = {"layout", "output", "titles", "footnotes", "missing", "columns", "rows", "rounding",
         "subjects"}
_COLUMN_KEYS = {"grouping", "values", "labels", "extra", "within", "total", "sets", "order",
                "statistics"}
_BLOCK_KEYS = {"header": {"kind", "label", "cell", "parts"},
               "analyses": {"kind", "section", "indent", "cell", "parts", "analyses", "zero"},
               "statistics": {"kind", "analysis", "section", "indent", "columns", "rows"},
               "groups": {"kind", "analysis", "grouping", "section", "indent", "labels", "cell",
                          "parts", "extra", "zero", "lead", "extra_rows", "analyses",
                          "total_row"},
               "terms": {"kind", "analysis", "grouping", "sort", "by", "column", "threshold",
                         "section", "indent", "cell", "parts", "extra", "nested", "zero",
                         "truncate"},
               "by_groups": {"kind", "by", "labels", "indent", "analyses", "rows"},
               "group_rows": {"kind", "by", "labels", "section", "indent", "cells", "skip",
                              "only", "lead", "zero", "occurring", "extra"}}
_NESTED_KEYS = {"analysis", "grouping", "indent", "extra", "parts", "truncate"}
_SHOWN_KEYS = {"analysis", "column", "heading", "skip"}
_ROW_KEYS = {"label", "indent", "cell", "parts", "extra"}
# The keys of display.pvalue (real-4, ADR-044, decision 7); `below` came with std-2c.
_PVALUE_KEYS = ("below", "above", "flag", "trailing_zeros", "rounding_steps")
_PART_KEYS = {"analysis", "operation", "pattern", "relative", *_PVALUE_KEYS}


class LayoutError(ValueError):
    """The layout cannot be used."""


@dataclass(frozen=True)
class Part:
    name: str
    operation: str
    analysis: str | None  # None: the analysis of the row
    pattern: str | None  # None: the resultPattern of the ARS operation
    relative: int | None = None  # the decimals of the data plus this (amendment of std-2c)
    below: str | None = None  # the text of a result below the smallest shown (std-2c)
    # display.pvalue (real-4): the text above the number it names, a flag (a number and its
    # text), and the entry's options
    above: str | None = None
    flag: tuple[float, str] | None = None
    trailing_zeros: str = "kept"
    rounding_steps: str = "once"

    @property
    def pvalue(self) -> bool:
        """Whether the part is shown by display.pvalue, not by display.pattern alone."""
        return (self.below is not None or self.above is not None or self.flag is not None
                or self.trailing_zeros != "kept" or self.rounding_steps != "once")


@dataclass(frozen=True)
class ExtraCell:
    """The cell of an extra column in a row: its column, template and parts."""

    column: str
    cell: str
    parts: tuple[Part, ...]


@dataclass(frozen=True)
class Lead:
    """The row above the rows of a groups block (real-4, K5): its label, cell template and
    parts, each part naming its analysis."""

    label: str
    cell: str
    parts: tuple[Part, ...]


@dataclass(frozen=True)
class TotalRow:
    """The row after the rows of a groups block under columns.within (real-4, K6): its
    label and, for each item, the analysis its column shows."""

    label: str
    shown: tuple[Shown, ...]


@dataclass(frozen=True)
class ItemCell:
    """The cell of an item of columns.within in a row of a group_rows block (real-4, K2): its
    analysis, its template and its parts, each part a result of that analysis."""

    analysis: str
    cell: str
    parts: tuple[Part, ...]


@dataclass(frozen=True)
class LeadRow:
    """The row above the rows of the last row grouping of a group_rows block under
    columns.within, under each group of the groupings above it (real-4, K2: the "n" of a
    shift table): its label, the cell of each item and those of extra columns (real-5)."""

    label: str
    cells: tuple[tuple[str, ItemCell], ...]
    extra: tuple[ExtraCell, ...] = ()


@dataclass(frozen=True)
class StatisticRow:
    """One row of a statistics block: its label, its cell template and its parts."""

    label: str
    cell: str
    parts: tuple[Part, ...]
    indent: int
    extra: tuple[ExtraCell, ...] = ()


@dataclass(frozen=True)
class Nested:
    """The rows of a second data-driven grouping under each row of a terms block."""

    analysis: str
    grouping: str
    indent: int
    extra: tuple[ExtraCell, ...] = ()
    parts: tuple[tuple[str, str], ...] = ()  # (part, analysis): a part naming one in the block
    truncate: int | None = None  # display.truncate: the characters of a label (real-4)


@dataclass(frozen=True)
class Zero:
    """The cell of a count of zero (amendment of std-2c): when the result of `part` is 0."""

    part: str
    cell: str


@dataclass(frozen=True)
class Total:
    """The total column (amendment of std-2c): the one group of `grouping`; its analyses are
    those of the other columns with `suffix`."""

    grouping: str
    label: str
    suffix: str


@dataclass(frozen=True)
class Threshold:
    """The rows of a terms block that are shown (amendment of std-2c). With `pooled`, the
    (analysis, operation) of the subjects of a column, the part's counts are summed over
    the columns of the groups and compared as a percentage of those subjects (amendment of
    catalog-4)."""

    part: str
    at_least: float
    pooled: tuple[str, str] | None = None


@dataclass(frozen=True)
class Shown:
    """An analysis of a by_groups block: its column (with `within`), the text of the row
    above its rows (without), and the groups it has no rows for (real-3)."""

    analysis: str
    column: str | None = None
    heading: str = "{group}"
    skip: tuple[str, ...] = ()


@dataclass(frozen=True)
class Block:
    kind: str
    cell: str  # the template; "" in a statistics block, whose rows have their own
    parts: tuple[Part, ...]  # in the order the template names them
    label: str | None = None  # header
    section: str | None = None  # analyses, statistics
    indent: int = 0
    analyses: tuple[tuple[str, str | None], ...] = ()  # (analysis ID, label or None)
    analysis: str | None = None  # statistics
    statistics: tuple[StatisticRow, ...] = ()  # statistics
    columns: tuple[str, ...] | None = None  # statistics: the groups whose columns show results
    grouping: str | None = None  # groups, terms: the row grouping
    labels: tuple[tuple[str, str], ...] = ()  # groups: row labels by group
    extra: tuple[ExtraCell, ...] = ()  # groups: the first row's; terms: every row's
    sort: str | None = None  # terms
    nested: Nested | None = None  # terms
    by: tuple[str, ...] = ()  # by_groups: the two row groupings
    shown: tuple[Shown, ...] = ()  # by_groups: its analyses; groups: by item (real-4, K6)
    zero: Zero | None = None  # analyses, groups, terms (amendment of std-2c)
    sort_by: str | None = None  # terms: the part a sort by frequency reads
    sort_column: str | None = None  # terms: the label of the column of descending_in_column
    threshold: Threshold | None = None  # terms
    truncate: int | None = None  # terms: display.truncate, the characters of a label (real-4)
    lead: Lead | None = None  # groups: the row above the groups' rows (real-4, K5)
    # the cells of extra columns in named rows (real-4, K5): groups: by group; analyses: by
    # analysis
    extra_rows: tuple[tuple[str, tuple[ExtraCell, ...]], ...] = ()
    total_row: TotalRow | None = None  # groups under columns.within (real-4, K6)
    # group_rows (real-4, K1): the statistic of each column, and the groups an analysis skips
    cells: tuple[tuple[str, Part], ...] = ()
    skips: tuple[tuple[str, tuple[str, ...]], ...] = ()
    # group_rows (real-4, K4): the row grouping whose heading rows hold a column's cell, and
    # the groups of a row grouping the block lists
    placed: tuple[tuple[str, str], ...] = ()
    only: tuple[tuple[str, tuple[str, ...]], ...] = ()
    # group_rows under columns.within (real-4, K2): the cell of each item, the row above the
    # rows of the last grouping; and the part whose result must be above 0 in some column
    # for a row of the last grouping to be shown (K7)
    items: tuple[tuple[str, ItemCell], ...] = ()
    lead_row: LeadRow | None = None
    occurring: str | None = None


@dataclass(frozen=True)
class Layout:
    output: str
    grouping: str
    blocks: tuple[Block, ...]
    values: tuple[str, ...] | None = None
    labels: tuple[tuple[str, str], ...] = ()
    titles: tuple[str, ...] | None = None
    footnotes: tuple[str, ...] | None = None
    missing: str = ""
    extra: tuple[tuple[str, str], ...] = ()  # extra columns: (name, label)
    # extra columns (issue #31) and columns of statistics (real-4, K1): (name, spanner)
    spanners: tuple[tuple[str, str], ...] = ()
    within: tuple[tuple[str, str], ...] = ()  # columns per group: (name, label), real-3
    total: Total | None = None  # amendment of std-2c
    order: str | None = None  # amendment of std-2c: read by specfirst.gen.gold only
    statistics: tuple[tuple[str, str], ...] = ()  # columns of statistics (real-4, K1)
    sets: tuple[tuple[str, str, str], ...] = ()  # column sets: (name, label, suffix), real-4 K3
    rounding: str = "half_away_from_zero"  # amendment of std-2c
    subjects: str | None = None  # amendment of catalog-5a: a part of the header block


def template_names(template: str) -> list[str]:
    """The part names of a cell template, in the order they stand in it."""
    try:
        fields = list(Formatter().parse(template))
    except ValueError as error:
        raise LayoutError(f"cell template {template!r}: {error}") from error
    names = []
    for _, name, spec, conversion in fields:
        if name is None:
            continue
        if not name.isidentifier() or spec or conversion:
            raise LayoutError(f"cell template {template!r}: write a part as {{name}}")
        names.append(name)
    return names


def _texts(value: object, where: str, problems: list[str]) -> tuple[str, ...] | None:
    if value is None:
        return None
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        problems.append(f"{where}: must be a list of texts")
        return None
    return tuple(value)


def _indent(value: object, where: str, problems: list[str]) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        problems.append(f"{where}: 'indent' must be a whole number from 0")
        return 0
    return value


def _statistics(data: dict, where: str, problems: list[str]) -> Block | None:
    """A statistics block: one row per statistic of one analysis."""
    analysis, section = data.get("analysis"), data.get("section")
    if not isinstance(analysis, str) or not analysis:
        problems.append(f"{where}: a statistics block names its 'analysis'")
        return None
    if section is not None and not isinstance(section, str):
        problems.append(f"{where}: 'section' must be text")
    if section == HEADER_SECTION:
        problems.append(f"{where}: the section name {HEADER_SECTION} is that of a header block")
    indent = _indent(data.get("indent", 0), where, problems)
    columns = _texts(data.get("columns"), f"{where}: columns", problems)
    if columns is not None and (not columns or len(set(columns)) != len(columns)):
        problems.append(f"{where}: 'columns' lists each group once, at least one")
    listed = data.get("rows")
    if not isinstance(listed, list) or not listed:
        problems.append(f"{where}: a statistics block lists its 'rows'")
        return None
    rows = []
    for number, item in enumerate(listed):
        at = f"{where}, rows[{number}]"
        if not isinstance(item, dict) or not isinstance(item.get("label"), str):
            problems.append(f"{at}: a row has a 'label', a 'cell' and its 'parts'")
            continue
        problems += [f"{at}: unknown key '{key}'" for key in sorted(set(item) - _ROW_KEYS)]
        parts = _parts(item.get("cell"), item.get("parts"), "statistics", at, problems)
        if parts is None:
            continue
        if any(part.analysis not in (None, analysis) for part in parts):
            problems.append(f"{at}: a part of a statistics block shows a result of the "
                            "block's analysis")
        rows.append(StatisticRow(item["label"], item["cell"], parts,
                                 _indent(item.get("indent", indent), at, problems),
                                 _extra_cells(item.get("extra"), at, problems)))
    return Block("statistics", "", (), section=section, indent=indent, analysis=analysis,
                 statistics=tuple(rows), columns=columns)


def _extra_cells(given: object, at: str, problems: list[str]) -> tuple[ExtraCell, ...]:
    """The cells of extra columns: each its template and parts, every part naming its analysis."""
    extra = []
    given = given or {}
    if not isinstance(given, dict):
        problems.append(f"{at}: 'extra' maps an extra column to its cell")
        given = {}
    for column, cell in given.items():
        here = f"{at}, extra '{column}'"
        if not isinstance(cell, dict) or set(cell) != {"cell", "parts"}:
            problems.append(f"{here}: needs a 'cell' template and its 'parts'")
            continue
        cell_parts = _parts(cell["cell"], cell["parts"], "header", here, problems)
        if cell_parts is not None:
            extra.append(ExtraCell(str(column), cell["cell"], cell_parts))
    return tuple(extra)


def _parts(template: object, given: object, kind: str, where: str,
           problems: list[str]) -> tuple[Part, ...] | None:
    """The parts of a cell template, in the order the template names them."""
    if not isinstance(template, str) or not isinstance(given, dict) or not given:
        problems.append(f"{where}: needs a 'cell' template and its 'parts'")
        return None
    try:
        names = template_names(template)
    except LayoutError as error:
        problems.append(f"{where}: {error}")
        return None
    if sorted(names) != sorted(given) or len(set(names)) != len(names):
        problems.append(f"{where}: the template names {', '.join(names) or 'no part'}, the "
                        f"parts are {', '.join(sorted(map(str, given)))}; each part stands "
                        "once in the template")
        return None
    parts = []
    for name in names:
        part = given[name]
        if not isinstance(part, dict) or set(part) - _PART_KEYS or not isinstance(
                part.get("operation"), str):
            problems.append(f"{where}, part '{name}': needs an 'operation', and may have an "
                            "'analysis', a 'pattern' or 'relative', and the keys of "
                            f"display.pvalue ({', '.join(_PVALUE_KEYS)})")
            continue
        for key in ("analysis", "pattern", "below", "above"):
            if part.get(key) is not None and not isinstance(part[key], str):
                problems.append(f"{where}, part '{name}': '{key}' must be text")
        relative = part.get("relative")
        if relative is not None and (type(relative) is not int or not 0 <= relative <= 6
                                     or part.get("pattern") is not None):
            problems.append(f"{where}, part '{name}': 'relative' is a number of decimals from "
                            "0 to 6, in place of a pattern")
            relative = None
        if relative is not None:
            problems += [f"{where}, part '{name}': '{key}' needs a pattern"
                         for key in _PVALUE_KEYS if part.get(key) is not None]
        pvalue = pvalue_keys(part, f"{where}, part '{name}'", problems)
        if kind == "header" and not part.get("analysis"):
            problems.append(f"{where}, part '{name}': a part of a header names its analysis")
        if part.get("pattern") is not None:
            try:
                methods.pattern_mask(part["pattern"])
            except methods.MethodError as error:
                problems.append(f"{where}, part '{name}': {error}")
        parts.append(Part(name, part["operation"], part.get("analysis"), part.get("pattern"),
                          relative, part.get("below"), **pvalue))
    return tuple(parts)


def pvalue_keys(part: dict, where: str, problems: list[str]) -> dict:
    """The keys of display.pvalue a part gives besides `below` (real-4, ADR-044): `above`,
    a text that names one number; `flag`, a number and a text; and the entry's options."""
    found: dict = {}
    above = part.get("above")
    if isinstance(above, str):
        try:
            methods.bound_of(above)
            found["above"] = above
        except methods.MethodError as error:
            problems.append(f"{where}: above: {error}")
    flag = part.get("flag")
    if flag is not None:
        if (not isinstance(flag, dict) or set(flag) != {"below", "text"}
                or isinstance(flag["below"], bool) or not isinstance(flag["below"], int | float)
                or not isinstance(flag["text"], str) or not flag["text"]):
            problems.append(f"{where}: 'flag' gives the number it is 'below' and its 'text'")
        else:
            found["flag"] = (float(flag["below"]), flag["text"])
    for key, allowed in (("trailing_zeros", methods.TRAILING_ZEROS),
                         ("rounding_steps", methods.ROUNDING_STEPS)):
        if key in part:
            if part[key] in allowed:
                found[key] = part[key]
            else:
                problems.append(f"{where}: '{key}' must be one of {', '.join(allowed)}")
    return found


def _zero(data: dict, parts: tuple[Part, ...], where: str, problems: list[str]) -> Zero | None:
    """The cell of a count of zero (amendment of std-2c): a part of the block, and a template
    that names some of the block's parts."""
    given = data.get("zero")
    if given is None:
        return None
    names = [part.name for part in parts]
    if not isinstance(given, dict) or set(given) != {"part", "cell"} or not isinstance(
            given["part"], str) or not isinstance(given["cell"], str):
        problems.append(f"{where}: 'zero' gives a 'part' and a 'cell'")
        return None
    if given["part"] not in names:
        problems.append(f"{where}: zero: '{given['part']}' is not a part of the block")
    try:
        shown = template_names(given["cell"])
    except LayoutError as error:
        problems.append(f"{where}: zero: {error}")
        return None
    if not shown or set(shown) - set(names) or len(set(shown)) != len(shown):
        problems.append(f"{where}: zero: the cell names some of the block's parts, each once")
    return Zero(given["part"], given["cell"])


def _lead(given: object, where: str, problems: list[str]) -> Lead | None:
    """The row above the rows of a groups block (real-4, K5): a label, a cell template and
    its parts, each part naming its analysis."""
    if given is None:
        return None
    here = f"{where}, lead"
    if not isinstance(given, dict) or set(given) != {"label", "cell", "parts"} or not isinstance(
            given["label"], str):
        problems.append(f"{here}: gives a 'label', a 'cell' template and its 'parts'")
        return None
    parts = _parts(given["cell"], given["parts"], "header", here, problems)
    return None if parts is None else Lead(given["label"], given["cell"], parts)


def _extra_rows(given: object, where: str,
                problems: list[str]) -> tuple[tuple[str, tuple[ExtraCell, ...]], ...]:
    """The cells of extra columns in the rows of named groups (real-4, K5)."""
    if given is None:
        return ()
    if not isinstance(given, dict) or not given or not all(
            isinstance(group, str) and isinstance(cells, dict) and cells
            for group, cells in given.items()):
        problems.append(f"{where}: 'extra_rows' maps a group to the cells of extra columns in "
                        "its row, at least one")
        return ()
    return tuple(sorted((group, _extra_cells(cells, f"{where}, extra_rows '{group}'", problems))
                        for group, cells in given.items()))


def _by_item(given: object, at: str, problems: list[str]) -> tuple[Shown, ...]:
    """The analyses of a groups block under columns.within, or of its total row, each with
    the item whose column it fills (real-4, K6)."""
    if not isinstance(given, list) or not given or not all(
            isinstance(item, dict) and set(item) == {"analysis", "column"}
            and all(isinstance(value, str) and value for value in item.values())
            for item in given):
        problems.append(f"{at}: lists, for each item of columns.within, an 'analysis' and the "
                        "item, its 'column'")
        return ()
    shown = tuple(Shown(item["analysis"], item["column"]) for item in given)
    names = [item.analysis for item in shown]
    problems += [f"{at}: the analysis '{name}' is listed twice"
                 for name in sorted({name for name in names if names.count(name) > 1})]
    return shown


def _total_row(given: object, where: str, problems: list[str]) -> TotalRow | None:
    """The row after the rows of a groups block under columns.within (real-4, K6)."""
    if given is None:
        return None
    here = f"{where}, total_row"
    if not isinstance(given, dict) or set(given) != {"label", "analyses"} or not isinstance(
            given["label"], str):
        problems.append(f"{here}: gives its 'label' and its 'analyses'")
        return None
    shown = _by_item(given["analyses"], f"{here}, analyses", problems)
    return TotalRow(given["label"], shown) if shown else None


def _groups(data: dict, where: str, problems: list[str]) -> Block | None:
    """A groups block: one row per group of a row grouping (amendment of real-5b)."""
    analysis, grouping, section = data.get("analysis"), data.get("grouping"), data.get("section")
    shown: tuple[Shown, ...] = ()
    if "analyses" in data:  # under columns.within (real-4, K6)
        if analysis is not None or not isinstance(grouping, str):
            problems.append(f"{where}: a groups block under columns.within names its "
                            "'analyses', in place of an 'analysis', and its row 'grouping'")
            return None
        shown = _by_item(data["analyses"], f"{where}, analyses", problems)
        if not shown:
            return None
    elif not isinstance(analysis, str) or not analysis or not isinstance(grouping, str):
        problems.append(f"{where}: a groups block names its 'analysis' and its row 'grouping'")
        return None
    if section is not None and not isinstance(section, str):
        problems.append(f"{where}: 'section' must be text")
    if section == HEADER_SECTION:
        problems.append(f"{where}: the section name {HEADER_SECTION} is that of a header block")
    labels = data.get("labels") or {}
    if not isinstance(labels, dict) or not all(
            isinstance(key, str) and isinstance(text, str) for key, text in labels.items()):
        problems.append(f"{where}: 'labels' must map a group to its text")
        labels = {}
    parts = _parts(data.get("cell"), data.get("parts"), "groups", where, problems)
    if parts is None:
        return None
    if any(part.analysis not in (None, analysis) for part in parts):
        problems.append(f"{where}: a part of a groups block shows a result of the block's "
                        "analysis")
    return Block("groups", data["cell"], parts, section=section,
                 indent=_indent(data.get("indent", 0), where, problems), analysis=analysis,
                 grouping=grouping, labels=tuple(sorted(labels.items())),
                 extra=_extra_cells(data.get("extra"), where, problems),
                 zero=_zero(data, parts, where, problems),
                 lead=_lead(data.get("lead"), where, problems),
                 extra_rows=_extra_rows(data.get("extra_rows"), where, problems),
                 shown=shown, total_row=_total_row(data.get("total_row"), where, problems))


def _terms(data: dict, where: str, problems: list[str]) -> Block | None:
    """A terms block: one row per value of a data-driven row grouping (issue #31)."""
    analysis, grouping, section = data.get("analysis"), data.get("grouping"), data.get("section")
    if not isinstance(analysis, str) or not analysis or not isinstance(grouping, str):
        problems.append(f"{where}: a terms block names its 'analysis' and its row 'grouping'")
        return None
    if section is not None and not isinstance(section, str):
        problems.append(f"{where}: 'section' must be text")
    if section == HEADER_SECTION:
        problems.append(f"{where}: the section name {HEADER_SECTION} is that of a header block")
    sort = data.get("sort")
    if sort not in SORTS:
        problems.append(f"{where}: 'sort' must be one of {', '.join(SORTS)}")
    parts = _parts(data.get("cell"), data.get("parts"), "groups", where, problems)
    if parts is None:
        return None
    names = [part.name for part in parts]
    sort_by, sort_column = data.get("by"), data.get("column")
    problems += _sort_problems(sort, sort_by, sort_column, names, where)
    threshold = None
    given_threshold = data.get("threshold")
    if given_threshold is not None:
        pooled = given_threshold.get("pooled") if isinstance(given_threshold, dict) else None
        if (not isinstance(given_threshold, dict)
                or not {"part", "at_least"} <= set(given_threshold) <= {"part", "at_least",
                                                                       "pooled"}
                or given_threshold["part"] not in names
                or isinstance(given_threshold["at_least"], bool)
                or not isinstance(given_threshold["at_least"], int | float)):
            problems.append(f"{where}: 'threshold' gives a 'part' of the block and the number "
                            "it is 'at_least'")
        elif "pooled" in given_threshold and (
                not isinstance(pooled, dict) or set(pooled) != {"analysis", "operation"}
                or not all(isinstance(value, str) and value for value in pooled.values())):
            problems.append(f"{where}: 'threshold.pooled' names the 'analysis' and the "
                            "'operation' of the subjects of a column")
        else:
            threshold = Threshold(given_threshold["part"], float(given_threshold["at_least"]),
                                  (pooled["analysis"], pooled["operation"]) if pooled else None)
    nested = None
    given = data.get("nested")
    if given is not None:
        at = f"{where}, nested"
        if (not isinstance(given, dict) or not isinstance(given.get("analysis"), str)
                or not isinstance(given.get("grouping"), str)):
            problems.append(f"{at}: names its 'analysis' and its 'grouping'")
        else:
            problems += [f"{at}: unknown key '{key}'" for key in sorted(set(given) - _NESTED_KEYS)]
            own = given.get("parts") or {}
            if not isinstance(own, dict) or not all(
                    isinstance(name, str) and isinstance(other, str)
                    for name, other in own.items()):
                problems.append(f"{at}: 'parts' maps a part to the analysis it shows")
                own = {}
            for name in sorted(set(own) - {part.name for part in parts if part.analysis}):
                problems.append(f"{at}: parts: '{name}' is not a part of the block that names "
                                "an analysis")
            nested = Nested(given["analysis"], given["grouping"],
                            _indent(given.get("indent", 1), at, problems),
                            _extra_cells(given.get("extra"), at, problems),
                            tuple(sorted(own.items())),
                            _truncate(given.get("truncate"), at, problems))
    if sort == "descending_in_column" and nested is None:
        problems.append(f"{where}: descending_in_column orders the nested rows; the block has "
                        "no 'nested'")
    return Block("terms", data["cell"], parts, section=section,
                 indent=_indent(data.get("indent", 0), where, problems), analysis=analysis,
                 grouping=grouping, extra=_extra_cells(data.get("extra"), where, problems),
                 sort=sort, nested=nested, zero=_zero(data, parts, where, problems),
                 sort_by=sort_by if isinstance(sort_by, str) else None,
                 sort_column=sort_column if isinstance(sort_column, str) else None,
                 threshold=threshold, truncate=_truncate(data.get("truncate"), where, problems))


def _sort_problems(sort: object, sort_by: object, sort_column: object, names: list[str],
                   where: str) -> list[str]:
    """Why the keys `by` and `column` of a terms block do not fit its sort."""
    problems = []
    if sort in ("descending", "descending_in_column") and sort_by not in names:
        problems.append(f"{where}: the sort {sort} names the part it reads in 'by'")
    if sort != "descending_in_column" and sort_column is not None or sort not in (
            "descending", "descending_in_column") and sort_by is not None:
        problems.append(f"{where}: 'by' is for a sort by frequency, 'column' for "
                        "descending_in_column")
    if sort == "descending_in_column" and not isinstance(sort_column, str):
        problems.append(f"{where}: descending_in_column names the label of its 'column'")
    return problems


def resorted(layout: Layout, keys: dict) -> tuple[Layout, list[str]]:
    """The layout with every terms block sorted by `keys` (`sort`, `by`, `column`, the keys
    of a terms block, checked as there), for the rows of an other order (real-4, S2;
    ADR-032, amendment of 2026-12-14); and why the keys do not fit."""
    sort, sort_by, sort_column = keys.get("sort"), keys.get("by"), keys.get("column")
    terms = [number for number, block in enumerate(layout.blocks) if block.kind == "terms"]
    problems = [] if terms else [f"{layout.output}: the layout has no terms block"]
    if sort not in SORTS:
        problems.append(f"the other order: 'sort' must be one of {', '.join(SORTS)}")
    blocks = list(layout.blocks)
    for number in terms:
        block, where = blocks[number], f"the other order, rows[{number}]"
        problems += _sort_problems(sort, sort_by, sort_column,
                                   [part.name for part in block.parts], where)
        if sort == "descending_in_column" and block.nested is None:
            problems.append(f"{where}: descending_in_column orders the nested rows; the block "
                            "has no 'nested'")
        blocks[number] = replace(block, sort=sort, sort_by=sort_by, sort_column=sort_column)
    return replace(layout, blocks=tuple(blocks)), problems


def _truncate(given: object, where: str, problems: list[str]) -> int | None:
    """The characters of a label of a level of a terms block (display.truncate, real-4)."""
    if given is None:
        return None
    if isinstance(given, bool) or not isinstance(given, int) or given < 1:
        problems.append(f"{where}: 'truncate' is a number of characters, a whole number from 1")
        return None
    return given


def _group_rows(data: dict, where: str, problems: list[str]) -> Block | None:
    """A group_rows block: one row per group of its row groupings, a statistic in each column
    of columns.statistics (real-4, K1)."""
    by = _texts(data.get("by"), f"{where}: by", problems)
    if by is None or not 1 <= len(by) <= 4 or len(set(by)) != len(by):
        problems.append(f"{where}: names one to four row groupings ('by')")
        return None
    labels = data.get("labels") or {}
    if not isinstance(labels, dict) or not all(
            isinstance(key, str) and isinstance(text, str) for key, text in labels.items()):
        problems.append(f"{where}: 'labels' must map a group to its text")
        labels = {}
    section = data.get("section")
    if section is not None and not isinstance(section, str):
        problems.append(f"{where}: 'section' is text")
        section = None
    # The groupings that give heading rows: those above the last, but the first where it
    # gives the section (real-4, K4).
    headed = by[:-1] if section is not None or len(by) == 1 else by[1:-1]
    indent = _indent(data.get("indent", 0), where, problems)
    given = data.get("cells")
    if not isinstance(given, dict) or not given:
        problems.append(f"{where}: 'cells' gives the statistic of each column")
        given = {}
    cells, placed, items = [], [], []
    for column, spec in given.items():
        at = f"{where}, cell '{column}'"
        if isinstance(spec, dict) and ("cell" in spec or "parts" in spec):  # real-4, K2
            item = _item_cell(column, spec, at, problems)
            if item is not None:
                items.append((column, item))
            continue
        if (not isinstance(column, str) or not column.isidentifier()
                or not isinstance(spec, dict) or not {"analysis", "operation"} <= set(spec)):
            problems.append(f"{at}: names its 'analysis' and 'operation', and may have a "
                            "'pattern' and a row grouping 'at'")
            continue
        if "at" in spec:  # real-4, K4: the cell stands on the heading rows of a grouping
            if not isinstance(spec["at"], str) or spec["at"] not in headed:
                problems.append(f"{at}: 'at' names a row grouping of the block that gives "
                                "heading rows: one above the last, and not the one that gives "
                                "the section")
                continue
            placed.append((column, spec["at"]))
            spec = {key: value for key, value in spec.items() if key != "at"}
        parts = _parts("{" + column + "}", {column: spec}, "header", at, problems)
        if parts is not None:
            cells.append((column, parts[0]))
    skip = data.get("skip") or {}
    if not isinstance(skip, dict) or not all(
            isinstance(name, str) and isinstance(groups, list) and groups
            and all(isinstance(group, str) for group in groups)
            for name, groups in skip.items()):
        problems.append(f"{where}: 'skip' maps an analysis of the block to the groups it has "
                        "no rows for")
        skip = {}
    only = data.get("only") or {}
    if not isinstance(only, dict) or not all(
            name in by and isinstance(groups, list) and groups
            and all(isinstance(group, str) for group in groups)
            for name, groups in only.items()):
        problems.append(f"{where}: 'only' maps a row grouping of the block to the groups it "
                        "lists")
        only = {}
    lead = None  # real-4, K2: the row above the rows of the last grouping
    if "lead" in data:
        given_lead = data["lead"]
        if (not isinstance(given_lead, dict)
                or set(given_lead) - {"extra"} != {"label", "cells"}
                or not isinstance(given_lead["label"], str)
                or not isinstance(given_lead["cells"], dict)):
            problems.append(f"{where}: 'lead' has a 'label' and, for each item of "
                            "columns.within, its cell; it may have 'extra'")
        else:
            lead_cells = []
            for column, spec in given_lead["cells"].items():
                item = _item_cell(column, spec, f"{where}, lead, cell '{column}'", problems)
                if item is not None:
                    lead_cells.append((column, item))
            lead = LeadRow(given_lead["label"], tuple(lead_cells),
                           _lead_extra(given_lead, where, problems))
    # The part a count of zero is told by (`zero`) and the part that must be above 0 for a
    # row to be shown (`occurring`, K7): a part of every cell of the rows.
    every = [{part.name for part in item.parts} for _, item in items]
    zero = None
    if "zero" in data:
        given_zero = data["zero"]
        if (not isinstance(given_zero, dict) or set(given_zero) != {"part", "cell"}
                or not isinstance(given_zero["part"], str)
                or not isinstance(given_zero["cell"], str)):
            problems.append(f"{where}: 'zero' gives a 'part' and a 'cell'")
        else:
            try:
                shown = template_names(given_zero["cell"])
            except LayoutError as error:
                problems.append(f"{where}: zero: {error}")
                shown = None
            if not all(given_zero["part"] in names for names in every):
                problems.append(f"{where}: 'zero' names a part of every cell of the rows: "
                                f"{given_zero['part']}")
            elif shown is not None:
                lacking = sorted({name for name in shown for names in every if name not in names})
                if not shown or lacking or len(set(shown)) != len(shown):
                    problems.append(f"{where}: zero: the cell names parts of every cell of the "
                                    f"rows, each once: {', '.join(lacking) or 'none'}")
                else:
                    zero = Zero(given_zero["part"], given_zero["cell"])
    occurring = data.get("occurring")
    if occurring is not None and (not isinstance(occurring, str)
                                  or not all(occurring in names for names in every)):
        problems.append(f"{where}: 'occurring' names a part of every cell of the rows: "
                        f"{occurring}")
        occurring = None
    # Under columns.within (real-4, K10): the cells of the extra columns in each row of the
    # last grouping.
    extra = _extra_cells(data.get("extra"), where, problems) if "extra" in data else ()
    return Block("group_rows", "", (), section=section, indent=indent, by=tuple(by),
                 labels=tuple(sorted(labels.items())), cells=tuple(cells),
                 skips=tuple(sorted((name, tuple(groups)) for name, groups in skip.items())),
                 placed=tuple(placed),
                 only=tuple(sorted((name, tuple(groups)) for name, groups in only.items())),
                 items=tuple(items), lead_row=lead, zero=zero, occurring=occurring, extra=extra)


def _lead_extra(lead: dict, where: str, problems: list[str]) -> tuple[ExtraCell, ...]:
    """The cells of extra columns on the lead row of a group_rows block (real-5)."""
    return _extra_cells(lead["extra"], f"{where}, lead", problems) if "extra" in lead else ()


def _item_cell(column: object, spec: object, at: str, problems: list[str]) -> ItemCell | None:
    """The cell of an item of columns.within in a group_rows block (real-4, K2): an analysis,
    a template and its parts, each part a result of that analysis."""
    if (not isinstance(column, str) or not column.isidentifier() or not isinstance(spec, dict)
            or set(spec) != {"analysis", "cell", "parts"}
            or not isinstance(spec["analysis"], str)):
        problems.append(f"{at}: under columns.within a cell names its 'analysis', a 'cell' "
                        "template and its 'parts', nothing else")
        return None
    parts = _parts(spec["cell"], spec["parts"], "item", at, problems)
    if parts is None:
        return None
    own = []
    for part in parts:
        if part.analysis is not None and part.analysis != spec["analysis"]:
            problems.append(f"{at}, part '{part.name}': the part of a cell under columns.within "
                            "shows the cell's analysis")
        own.append(replace(part, analysis=spec["analysis"]))
    return ItemCell(spec["analysis"], spec["cell"], tuple(own))


def _within_rows_problems(block: Block, within: list[tuple[str, str]], where: str) -> list[str]:
    """A group_rows block under columns.within (real-4, K2): every item has its cell in the
    rows and in the lead row, and no cell names a statistic alone."""
    items = [name for name, _ in within]
    found = [f"{where}, cell '{column}': under columns.within a cell names its 'analysis', a "
             "'cell' template and its 'parts', nothing else" for column, _ in block.cells]
    for key, cells in (("", block.items),
                       (", lead", block.lead_row.cells if block.lead_row else None)):
        if cells is None:
            continue
        given = [column for column, _ in cells]
        uncovered = [name for name in items if name not in given]
        if uncovered:
            found.append(f"{where}{key}: under columns.within every item has its cell: "
                         f"{', '.join(uncovered)}")
        found += [f"{where}{key}, cell '{column}': not an item of columns.within"
                  for column in given if column not in items]
    return found


def _by_groups(data: dict, where: str, problems: list[str]) -> Block | None:
    """A by_groups block: statistic rows for every pair of groups of two row groupings (real-3)."""
    by = _texts(data.get("by"), f"{where}: by", problems)
    if by is None or len(by) != 2 or by[0] == by[1]:
        problems.append(f"{where}: a by_groups block names two row groupings in 'by'")
        return None
    labels = data.get("labels") or {}
    if not isinstance(labels, dict) or not all(
            isinstance(key, str) and isinstance(text, str) for key, text in labels.items()):
        problems.append(f"{where}: 'labels' must map a group to its text")
        labels = {}
    indent = _indent(data.get("indent", 1), where, problems)
    shown = []
    for number, item in enumerate(data.get("analyses") or []):
        at = f"{where}, analyses[{number}]"
        if not isinstance(item, dict) or not isinstance(item.get("analysis"), str) or set(
                item) - _SHOWN_KEYS:
            problems.append(f"{at}: names its 'analysis', and may give its 'column', its "
                            "'heading' and the groups it skips ('skip')")
            continue
        column, heading = item.get("column"), item.get("heading", "{group}")
        skip = _texts(item.get("skip"), f"{at}: skip", problems) or ()
        if column is not None and not isinstance(column, str):
            problems.append(f"{at}: 'column' must be the name of an item of columns.within")
        if not isinstance(heading, str):
            problems.append(f"{at}: 'heading' must be text")
            heading = "{group}"
        else:
            try:
                if set(template_names(heading)) - {"group"}:
                    problems.append(f"{at}: a heading names no part but {{group}}")
            except LayoutError as error:
                problems.append(f"{at}: {error}")
        shown.append(Shown(item["analysis"], column, heading, tuple(skip)))
    if not shown:
        problems.append(f"{where}: a by_groups block lists its 'analyses'")
    names = [item.analysis for item in shown]
    problems += [f"{where}: the analysis '{name}' is listed twice"
                 for name in sorted({name for name in names if names.count(name) > 1})]
    listed = data.get("rows")
    if not isinstance(listed, list) or not listed:
        problems.append(f"{where}: a by_groups block lists its statistic 'rows'")
        return None
    rows = []
    for number, item in enumerate(listed):
        at = f"{where}, rows[{number}]"
        if not isinstance(item, dict) or not isinstance(item.get("label"), str):
            problems.append(f"{at}: a row has a 'label', a 'cell' and its 'parts'")
            continue
        problems += [f"{at}: unknown key '{key}'"
                     for key in sorted(set(item) - (_ROW_KEYS - {"extra"}))]
        parts = _parts(item.get("cell"), item.get("parts"), "by_groups", at, problems)
        if parts is None:
            continue
        if any(part.analysis is not None for part in parts):
            problems.append(f"{at}: a part of a by_groups block names an operation of the "
                            "block's analyses, no analysis")
        rows.append(StatisticRow(item["label"], item["cell"], parts,
                                 _indent(item.get("indent", indent), at, problems)))
    return Block("by_groups", "", (), indent=indent, statistics=tuple(rows),
                 labels=tuple(sorted(labels.items())), by=tuple(by), shown=tuple(shown))


def _block(data: object, where: str, problems: list[str]) -> Block | None:
    if not isinstance(data, dict) or data.get("kind") not in KINDS:
        problems.append(f"{where}: needs a 'kind' out of {', '.join(KINDS)}")
        return None
    kind = data["kind"]
    problems += [f"{where}: unknown key '{key}'" for key in sorted(set(data) - _BLOCK_KEYS[kind])]
    if kind == "statistics":
        return _statistics(data, where, problems)
    if kind == "groups":
        return _groups(data, where, problems)
    if kind == "terms":
        return _terms(data, where, problems)
    if kind == "by_groups":
        return _by_groups(data, where, problems)
    if kind == "group_rows":
        return _group_rows(data, where, problems)
    if kind == "header" and "cell" not in data and "parts" not in data:
        # a header with a label only: its cells are empty (columns.statistics, real-4, K1)
        label = data.get("label")
        if label is not None and not isinstance(label, str):
            problems.append(f"{where}: 'label' must be text")
            label = None
        return Block("header", "", (), label)
    template = data.get("cell")
    parts = _parts(template, data.get("parts"), kind, where, problems)
    if parts is None:
        return None
    label, section, indent = data.get("label"), data.get("section"), data.get("indent", 0)
    for key, value in (("label", label), ("section", section)):
        if value is not None and not isinstance(value, str):
            problems.append(f"{where}: '{key}' must be text")
    if section == HEADER_SECTION:
        problems.append(f"{where}: the section name {HEADER_SECTION} is that of a header block")
    if isinstance(indent, bool) or not isinstance(indent, int) or indent < 0:
        problems.append(f"{where}: 'indent' must be a whole number from 0")
        indent = 0
    analyses: list[tuple[str, str | None]] = []
    named: list[tuple[str, tuple[ExtraCell, ...]]] = []  # real-4, K5
    if kind == "analyses":
        listed = data.get("analyses")
        if not isinstance(listed, list) or not listed:
            problems.append(f"{where}: lists no analysis")
            listed = []
        for item in listed:
            if isinstance(item, str):
                analyses.append((item, None))
            elif (isinstance(item, dict) and set(item) <= {"id", "label", "extra"}
                  and isinstance(item.get("id"), str)
                  and isinstance(item.get("label"), str | None)):
                analyses.append((item["id"], item.get("label")))
                if "extra" in item:  # real-4, K5
                    named.append((item["id"], _extra_cells(
                        item["extra"], f"{where}, analysis '{item['id']}'", problems)))
            else:
                problems.append(f"{where}: an analysis is its ID, or its 'id' with a 'label' "
                                "and the cells of extra columns in its row, its 'extra'")
        repeated = sorted({name for name, _ in analyses
                           if sum(1 for other, _ in analyses if other == name) > 1})
        problems += [f"{where}: the analysis '{name}' is listed twice" for name in repeated]
    return Block(kind, template, tuple(parts), label, section, indent, tuple(analyses),
                 zero=_zero(data, tuple(parts), where, problems) if kind == "analyses"
                 else None, extra_rows=tuple(named))


def parse(data: object, where: str = "layout") -> Layout:
    """Read a layout. Every problem of its form is reported at once."""
    if not isinstance(data, dict) or data.get("layout") != FORMAT:
        raise LayoutError(f"{where}: expected `layout: {FORMAT}`")
    problems = [f"unknown key '{key}'" for key in sorted(set(data) - _KEYS)]
    output = data.get("output")
    if not isinstance(output, str) or not output:
        problems.append("'output' must name the ARS output")
    columns = data.get("columns")
    statistics, spanners = [], []
    if isinstance(columns, dict) and "statistics" in columns:  # real-4, K1
        if "grouping" in columns:
            problems.append("'columns' names its 'grouping' or its 'statistics', not both")
        if not isinstance(columns["statistics"], list) or not columns["statistics"]:
            problems.append("columns.statistics: lists no column")
        for number, item in enumerate(columns["statistics"] or []):
            if (not isinstance(item, dict) or not {"id", "label"} <= set(item) <= {
                    "id", "label", "spanner"}
                    or not isinstance(item["id"], str) or not item["id"].isidentifier()
                    or not isinstance(item["label"], str)
                    or not isinstance(item.get("spanner", ""), str)):
                problems.append(f"columns.statistics[{number}]: a column of statistics has an "
                                "'id' (a name) and a 'label', and may have a 'spanner'")
                continue
            statistics.append((item["id"], item["label"]))
            if item.get("spanner"):
                spanners.append((item["id"], item["spanner"]))
        if len({name for name, _ in statistics}) != len(statistics):
            problems.append("columns.statistics: an id is listed twice")
        if {"total", "extra", "within"} & set(columns):
            problems.append("columns: a layout with 'statistics' has no total, extra or within "
                            "columns")
        if {"labels", "values", "order"} & set(columns):  # the final review of real-4, L2
            problems.append("columns: a layout with 'statistics' has no labels, values or "
                            "order, the keys of a column grouping")
    elif not isinstance(columns, dict) or not isinstance(columns.get("grouping"), str):
        problems.append("'columns' must name its 'grouping'")
        columns = {}
    problems += [f"columns: unknown key '{key}'" for key in sorted(set(columns) - _COLUMN_KEYS)]
    values = _texts(columns.get("values"), "columns.values", problems)
    if values is not None and len(set(values)) != len(values):
        problems.append("columns.values: a value is listed twice")
    labels = columns.get("labels") or {}
    if not isinstance(labels, dict) or not all(
            isinstance(key, str) and isinstance(text, str) for key, text in labels.items()):
        problems.append("columns.labels: must map a group to its text")
        labels = {}
    extra = []
    for number, item in enumerate(columns.get("extra") or []):
        if (not isinstance(item, dict) or not {"id", "label"} <= set(item) <= {
                "id", "label", "spanner"}
                or not isinstance(item["id"], str) or not item["id"].isidentifier()
                or not isinstance(item["label"], str)
                or not isinstance(item.get("spanner", ""), str)):
            problems.append(f"columns.extra[{number}]: an extra column has an 'id' (a name) "
                            "and a 'label', and may have a 'spanner'")
            continue
        extra.append((item["id"], item["label"]))
        if item.get("spanner"):
            spanners.append((item["id"], item["spanner"]))
    if len({name for name, _ in extra}) != len(extra):
        problems.append("columns.extra: an id is listed twice")
    within = []
    for number, item in enumerate(columns.get("within") or []):
        if (not isinstance(item, dict) or set(item) != {"id", "label"}
                or not isinstance(item["id"], str) or not item["id"].isidentifier()
                or not isinstance(item["label"], str)):
            problems.append(f"columns.within[{number}]: an item has an 'id' (a name) and a "
                            "'label'")
            continue
        within.append((item["id"], item["label"]))
    if len({name for name, _ in within}) != len(within):
        problems.append("columns.within: an id is listed twice")
    # With columns.within the extra columns stand after the columns of every group, filled
    # in each row by the `extra` of a groups or group_rows block (real-4, K10).
    sets = []  # real-4, K3
    if "sets" in columns:
        if not isinstance(columns["sets"], list) or not columns["sets"]:
            problems.append("columns.sets: lists no set")
        for number, item in enumerate(columns["sets"] or []):
            if (not isinstance(item, dict) or set(item) != {"id", "label", "suffix"}
                    or not isinstance(item["id"], str) or not item["id"].isidentifier()
                    or not isinstance(item["label"], str)
                    or not isinstance(item["suffix"], str)):
                problems.append(f"columns.sets[{number}]: a set has an 'id' (a name), a 'label' "
                                "and a 'suffix' (text)")
                continue
            sets.append((item["id"], item["label"], item["suffix"]))
        if len({name for name, _, _ in sets}) != len(sets):
            problems.append("columns.sets: an id is listed twice")
        if len({suffix for _, _, suffix in sets}) != len(sets):
            problems.append("columns.sets: a suffix is listed twice")
        if {"total", "extra", "within", "statistics"} & set(columns):
            problems.append("columns: a layout with 'sets' has no total, extra, within or "
                            "statistics columns")
    total = None
    given_total = columns.get("total")
    if given_total is not None:
        if (not isinstance(given_total, dict) or set(given_total) != {"grouping", "label", "suffix"}
                or not all(isinstance(value, str) and value for value in given_total.values())):
            problems.append("columns.total: names its 'grouping', its 'label' and the 'suffix' "
                            "of its analyses")
        elif given_total["grouping"] == columns.get("grouping"):
            problems.append("columns.total: its grouping is not the column grouping")
        else:
            total = Total(given_total["grouping"], given_total["label"], given_total["suffix"])
    order = columns.get("order")
    if order is not None and not isinstance(order, str):
        problems.append("columns.order: must name a rule")
        order = None
    rounding = data.get("rounding", "half_away_from_zero")
    if rounding not in methods.ROUNDING_RULES:
        problems.append(f"'rounding' must be one of {', '.join(methods.ROUNDING_RULES)}")
        rounding = "half_away_from_zero"
    missing = data.get("missing", "")
    if not isinstance(missing, str):
        problems.append("'missing' must be text")
        missing = ""
    subjects = data.get("subjects")
    if "subjects" in data and (not isinstance(subjects, str) or not subjects):
        problems.append("'subjects' must name a part of the header block")
        subjects = None
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        problems.append("'rows' must list at least one block")
        rows = []
    blocks = [_block(item, f"rows[{number}]", problems) for number, item in enumerate(rows)]
    names = [name for name, _ in statistics]
    for number, block in enumerate(blocks):  # real-4, K1
        if block is None:
            continue
        where_block = f"rows[{number}]"
        if not statistics:
            if block.kind == "group_rows" and not within:
                problems.append(f"{where_block}: a group_rows block stands under "
                                "columns.statistics or columns.within only (real-4, K1, K2)")
            elif block.kind == "group_rows":
                problems += _within_rows_problems(block, within, where_block)
            elif block.kind == "header" and not block.parts and not within:
                # a header with a label only: under columns.statistics or columns.within
                problems.append(f"{where_block}: needs a 'cell' template and its 'parts'")
            continue
        if block.kind not in ("header", "group_rows"):
            problems.append(f"{where_block}: a layout with 'statistics' columns has header and "
                            "group_rows blocks only")
        elif block.kind == "header" and block.parts:
            problems.append(f"{where_block}: under columns.statistics a header block has a "
                            "label only, its cells empty")
        elif block.kind == "group_rows":
            given = [column for column, _ in block.cells]
            uncovered = [name for name in names if name not in given]
            if uncovered:
                problems.append(f"{where_block}: every column of columns.statistics has its "
                                f"cell: {', '.join(uncovered)}")
            problems += [f"{where_block}, cell '{column}': not a column of columns.statistics"
                         for column in given if column not in names]
            problems += [f"{where_block}, cell '{column}': under columns.statistics a cell names "
                         "its 'analysis' and 'operation', and may have a 'pattern' and a row "
                         "grouping 'at'" for column, _ in block.items]  # real-4, K2
            problems += [f"{where_block}: '{key}' stands in a group_rows block under "
                         "columns.within only" for key, value in (
                             ("lead", block.lead_row), ("zero", block.zero),
                             ("occurring", block.occurring), ("extra", block.extra or None))
                         if value is not None]
            stub = {column for column, _ in block.placed}  # real-4, K4
            late = [name for number, name in enumerate(names)
                    if name in stub and any(other not in stub for other in names[:number])]
            if late:
                problems.append(f"{where_block}: a column whose cell stands on heading rows "
                                f"('at') comes before the others in columns.statistics: "
                                f"{', '.join(late)}")
    if sets:  # real-4, K3
        problems += [f"rows[{number}]: a layout with columns.sets has header and statistics "
                     "blocks only" for number, block in enumerate(blocks)
                     if block is not None and block.kind not in ("header", "statistics")]
    if within:
        problems += [f"rows[{number}]: a layout with columns.within has header, groups, "
                     "by_groups and group_rows blocks only" for number, block in enumerate(blocks)
                     if block is not None
                     and block.kind not in ("header", "groups", "by_groups", "group_rows")]
    items = sorted(name for name, _ in within)
    for number, block in enumerate(blocks):
        if block is None or block.kind != "groups":
            continue
        if not within:
            if block.shown or block.total_row is not None:
                problems.append(f"rows[{number}]: a groups block names 'analyses' and a "
                                "'total_row' under columns.within only (real-4, K6)")
            continue
        if not block.shown:
            problems.append(f"rows[{number}]: under columns.within a groups block names its "
                            "'analyses', one for each item (real-4, K6)")
        for key, shown in (("analyses", block.shown),
                           ("total_row", block.total_row.shown if block.total_row else ())):
            if shown and sorted(item.column for item in shown) != items:
                problems.append(f"rows[{number}]: {key}: every item of columns.within is the "
                                "'column' of one analysis")
        if block.lead is not None or block.extra_rows:  # its `extra`: every row's (K10)
            problems.append(f"rows[{number}]: a groups block under columns.within has no lead "
                            "row and no extra_rows")
    for number, block in enumerate(blocks):
        if block is None or block.kind != "by_groups":
            continue
        columns_of = [item.column for item in block.shown]
        if within and sorted(columns_of, key=str) != sorted(name for name, _ in within):
            problems.append(f"rows[{number}]: with columns.within every item is the 'column' of "
                            "one analysis of the block")
        if not within and any(name is not None for name in columns_of):
            problems.append(f"rows[{number}]: an analysis names a 'column', and the layout has no "
                            "columns.within")
    titles = _texts(data.get("titles"), "titles", problems)
    footnotes = _texts(data.get("footnotes"), "footnotes", problems)
    if problems:
        raise LayoutError(f"{where}: " + "; ".join(problems))
    return Layout(output=output, grouping=columns.get("grouping", ""),
                  blocks=tuple(block for block in blocks if block is not None), values=values,
                  labels=tuple(sorted(labels.items())), titles=titles, footnotes=footnotes,
                  missing=missing, extra=tuple(extra), spanners=tuple(spanners),
                  within=tuple(within), total=total, order=order, rounding=rounding,
                  statistics=tuple(statistics), sets=tuple(sets), subjects=subjects)


def read(path: Path) -> Layout:
    """Read a layout file: YAML, or JSON, which is YAML too."""
    try:
        with open(path, encoding="ascii") as handle:
            data = yaml.safe_load(handle)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        raise LayoutError(f"{path.name}: {error}") from error
    return parse(data, path.name)


def pattern_of(event: ars.Event, part: Part) -> str | None:
    """The pattern a part is shown by: the layout's, else that of the ARS operation; with
    `relative`, the mask of data without decimals (amendment of std-2c)."""
    if part.pattern is not None:
        return part.pattern
    if part.relative is not None:
        return relative_pattern(part.relative)
    return event.operations.get(part.operation, ("", {}))[1].get("resultPattern")


def relative_pattern(decimals: int) -> str:
    """The pattern of a number with these decimals, for a part with `relative`: the decimals
    of the data plus the part's number."""
    return "XX" + ("." + "X" * decimals if decimals else "")


def analysis_label(event: ars.Event, analysis_id: str, label: str | None) -> str:
    analysis = event.analyses[analysis_id]
    return label if label is not None else str(analysis.get("label") or analysis.get("name") or "")


def _subjects_problems(layout: Layout) -> list[str]:
    """Why the key `subjects` does not fit the header block (amendment of catalog-5a)."""
    if layout.subjects is None:
        return []
    headers = [block for block in layout.blocks if block.kind == "header"]
    if len(headers) != 1:
        return [f"subjects: the layout has {len(headers)} header blocks, and the subjects of a "
                "column are a part of its one header block"]
    names = [part.name for part in headers[0].parts]
    if layout.subjects not in names:
        return [f"subjects: '{layout.subjects}' is not a part of the header block "
                f"({', '.join(names) or 'none'})"]
    return []


def problems(layout: Layout, event: ars.Event) -> list[str]:
    """Why a layout does not fit its reporting event."""
    found = _subjects_problems(layout)
    if layout.output not in ars.outputs(event):
        found.append(f"the output '{layout.output}' is not in the reporting event")
    if layout.sets:  # real-4, K3: the twin of each analysis shown, in each set
        shown = set()
        for block in layout.blocks:
            shown |= block_analyses(block)
        for name, _, suffix in layout.sets:
            for analysis_id in sorted(shown):
                twin = event.analyses.get(analysis_id + suffix)
                if twin is None:
                    found.append(f"columns.sets: the set '{name}' shows '{analysis_id}{suffix}' "
                                 f"in place of '{analysis_id}', which is not in the reporting "
                                 "event")
                elif analysis_id in event.analyses and [
                        (entry["groupingId"], bool(entry.get("resultsByGroup")))
                        for entry in event.groupings_of(twin)] != [
                        (entry["groupingId"], bool(entry.get("resultsByGroup")))
                        for entry in event.groupings_of(event.analyses[analysis_id])]:
                    found.append(f"columns.sets: the set '{name}' shows '{analysis_id}{suffix}' "
                                 f"in place of '{analysis_id}', which is not split as "
                                 f"'{analysis_id}' is")
                elif analysis_id in event.analyses and twin.get("methodId") != (
                        event.analyses[analysis_id].get("methodId")):
                    # of the analysis's method too, as the total column's twin is (the final
                    # review of real-4, L1; ADR-003, point 12)
                    found.append(f"columns.sets: the set '{name}' shows '{analysis_id}{suffix}' "
                                 f"in place of '{analysis_id}', which is of another method "
                                 f"({twin.get('methodId')}, not "
                                 f"{event.analyses[analysis_id].get('methodId')})")
    if layout.statistics:  # real-4, K1: no column grouping
        for number, block in enumerate(layout.blocks):
            if block.kind == "group_rows":
                found += _group_rows_problems(event, block, f"rows[{number}]")
        return sorted(set(found + _repeated_problems(layout)))
    grouping = event.groupings.get(layout.grouping)
    if grouping is None:
        return [*found, f"the column grouping '{layout.grouping}' is not in the reporting event"]
    driven = bool(grouping.get("dataDriven"))
    if layout.values is not None and not driven:
        found.append("columns.values is for a data-driven grouping; this one lists its groups")
    known = None if driven else {group["id"] for group in grouping["groups"]}
    if known is not None:
        found += [f"columns.labels: '{key}' is not a group of {layout.grouping}"
                  for key, _ in layout.labels if key not in known]
        found += [f"columns.extra: '{name}' is the ID of a group of {layout.grouping}"
                  for name, _ in layout.extra if name in known]
        found += _named_otherwise(grouping, layout.labels, "columns")
    for number, block in enumerate(layout.blocks):
        where = f"rows[{number}]"
        if block.kind == "statistics":
            found += _statistics_problems(layout, event, block, where, known)
            continue
        if block.kind == "groups":
            found += _groups_problems(layout, event, block, where)
            continue
        if block.kind == "terms":
            found += _terms_problems(layout, event, block, where)
            continue
        if block.kind == "group_rows":  # under columns.within (real-4, K2)
            found += _group_rows_problems(event, block, where, layout.grouping)
            found += _row_extra_problems(layout, event, block.extra, where, block.by)  # K10
            found += _lead_extra_problems(layout, event, block, where)  # real-5
            continue
        if block.kind == "by_groups":
            found += _by_groups_problems(layout, event, block, where)
            continue
        rows = block.analyses or ((None, None),)
        for analysis_id, _ in rows:
            for part in block.parts:
                name = part.analysis or analysis_id
                at = f"{where}, part '{part.name}'"
                analysis = event.analyses.get(name)
                if analysis is None:
                    found.append(f"{at}: the analysis '{name}' is not in the reporting event")
                    continue
                if (block.kind == "analyses" and name != analysis_id
                        and analysis_id in event.analyses
                        and name not in _referenced(event.analyses[analysis_id])
                        and not _same_records(event, event.analyses[analysis_id], analysis)):
                    # The review of real-3a, F3: the percent of one row in another row.
                    found.append(f"{at}: the row of '{analysis_id}' shows a result of '{name}', "
                                 "which none of its results is computed from")
                at += f", analysis '{name}'"
                if event.operations.get(part.operation, (None,))[0] != analysis.get("methodId"):
                    found.append(f"{at}: '{part.operation}' is not an operation of its method")
                    continue
                groupings = [(entry["groupingId"], bool(entry.get("resultsByGroup")))
                             for entry in event.groupings_of(analysis)]
                if groupings != [(layout.grouping, True)]:
                    found.append(f"{at}: layout v0 shows an analysis whose only grouping is "
                                 f"the column grouping {layout.grouping}, with results by group")
                pattern = pattern_of(event, part)
                if pattern is None:
                    found.append(f"{at}: neither the layout nor the ARS operation gives a "
                                 "pattern")
                    continue
                try:
                    methods.pattern_mask(pattern)
                except methods.MethodError as error:
                    found.append(f"{at}: {error}")
        for analysis_id, cells in block.extra_rows:  # real-4, K5
            found += _extra_problems(layout, event, cells, f"{where}, analysis '{analysis_id}'",
                                     [(layout.grouping, False)])
    found += _repeated_problems(layout)
    found += _total_problems(layout, event)
    return sorted(set(found))


def in_group_columns(block: Block, event: ars.Event) -> set[str]:
    """The analyses whose results a block shows in the columns of the groups (amendment of
    std-2c): the total column shows each of them with the suffix of columns.total. A
    statistics block that lists its columns, or whose analysis compares the groups, shows
    nothing there."""
    if block.kind == "statistics":
        analysis = event.analyses.get(block.analysis or "")
        if analysis is None or block.columns is not None:
            return set()
        first = (event.groupings_of(analysis) or [{}])[0]
        return {analysis["id"]} if first.get("resultsByGroup") else set()
    found = {name for name, _ in block.analyses}
    found |= {block.analysis} if block.analysis else set()
    found |= {part.analysis for part in block.parts if part.analysis}
    found |= {item.analysis for item in block.shown}
    if block.nested is not None:
        found |= {block.nested.analysis} | {name for _, name in block.nested.parts}
    if block.lead is not None:  # real-4, K5
        found |= {part.analysis for part in block.lead.parts if part.analysis}
    if block.total_row is not None:  # real-4, K6
        found |= {item.analysis for item in block.total_row.shown}
    found |= _item_analyses(block)  # real-4, K2
    return found


def _item_analyses(block: Block) -> set[str]:
    """The analyses of the cells of the items of a group_rows block under columns.within and
    of its lead row (real-4, K2)."""
    cells = [*block.items, *(block.lead_row.cells if block.lead_row else ())]
    return {cell.analysis for _, cell in cells}


def _total_problems(layout: Layout, event: ars.Event) -> list[str]:
    """The total column (amendment of std-2c): the one group of a grouping that lists its
    groups; every analysis the columns of the groups show has its twin with the suffix, of
    the same method, split by the total grouping in place of the column grouping."""
    total = layout.total
    if total is None:
        return []
    grouping = event.groupings.get(total.grouping)
    if grouping is None:
        return [f"columns.total: the grouping '{total.grouping}' is not in the reporting event"]
    if grouping.get("dataDriven") or len(grouping.get("groups") or []) != 1:
        return [f"columns.total: the grouping '{total.grouping}' lists exactly one group"]

    def splits(analysis: dict, swap: bool) -> list:
        return sorted((total.grouping if swap and entry["groupingId"] == layout.grouping
                       else entry["groupingId"], bool(entry.get("resultsByGroup")))
                      for entry in event.groupings_of(analysis))

    found = []
    for number, block in enumerate(layout.blocks):
        for name in sorted(in_group_columns(block, event)):
            analysis = event.analyses.get(name)
            if analysis is None:
                continue  # reported with the block
            twin = event.analyses.get(name + total.suffix)
            at = f"rows[{number}], the total column"
            if twin is None:
                found.append(f"{at}: the analysis '{name}{total.suffix}' is not in the "
                             "reporting event")
            elif twin.get("methodId") != analysis.get("methodId") or \
                    splits(twin, False) != splits(analysis, True):
                found.append(f"{at}: '{twin['id']}' is not '{name}' split by "
                             f"{total.grouping} in place of {layout.grouping}")
    return found


def _label_problems(event: ars.Event, row: StatisticRow, at: str) -> list[str]:
    """A statistic row names its statistics in its label (the review of real-3, F2): every
    label of an ARS operation of the row's method that stands in the row label as a word is
    a part of the row, and the parts it names stand in the cell in the order the label names
    them. "Q1, Q3" shows the first quartile, then the third. A label that names no
    operation's label holds nothing ("LS Means (SE)" when no operation is labelled so)."""
    import re

    operations = {part.operation for part in row.parts}
    method = event.operations.get(next(iter(operations), ""), ("", {}))[0]
    named = []
    for operation_id, (method_id, operation) in event.operations.items():
        label = operation.get("label")
        if method_id != method or not isinstance(label, str) or not label.strip():
            continue
        found = re.search(rf"(?<![A-Za-z0-9]){re.escape(label)}(?![A-Za-z0-9])", row.label)
        if found:
            named.append((found.start(), operation_id, label))
    named.sort()
    problems = [f"{at}: the label names {label!r}, and the row does not show "
                f"'{operation_id}'" for _, operation_id, label in named
                if operation_id not in operations]
    wanted = [operation_id for _, operation_id, _ in named]
    shown = [part.operation for part in row.parts if part.operation in wanted]
    if not problems and shown != wanted:
        problems.append(f"{at}: the parts stand in the cell in another order than the label "
                        f"names them ({', '.join(label for _, _, label in named)})")
    return problems


def _named_otherwise(grouping: dict, labels: tuple[tuple[str, str], ...], at: str) -> list[str]:
    """A label the layout gives a group may not be the name of another group of the same
    grouping: two groups would show each other's results (the review of real-3, F2)."""
    names = {str(group.get("name") or ""): group["id"] for group in grouping.get("groups") or []}
    return [f"{at}: labels: '{key}' is labelled {text!r}, the name of the group '{names[text]}'"
            for key, text in labels if text in names and names[text] != key]


def _same_records(event: ars.Event, first: dict, second: dict) -> bool:
    """Two analyses of the same records, split the same way (amendment of std-2c: the number
    of events of the subjects a row counts): dataset, data subset, analysis set, groupings."""
    keys = ("dataset", "dataSubsetId", "analysisSetId")
    return all(first.get(key) == second.get(key) for key in keys) and [
        (entry["groupingId"], bool(entry.get("resultsByGroup")))
        for entry in event.groupings_of(first)] == [
        (entry["groupingId"], bool(entry.get("resultsByGroup")))
        for entry in event.groupings_of(second)]


def _referenced(analysis: dict) -> set[str]:
    """The analyses whose results the operations of an analysis are computed from (rule I15)."""
    return {str(reference.get("analysisId"))
            for reference in analysis.get("referencedAnalysisOperations") or []}


def block_analyses(block: Block) -> set[str]:
    """The analyses a block stands for: those of its rows, of a header's parts and of its
    extra cells. A part of a body row that names the analysis of a denominator (a cell
    "{n}/{N}") is not counted: it shows a result its row is computed from."""
    found = {name for name, _ in block.analyses}
    found |= {block.analysis} if block.analysis else set()
    found |= {block.nested.analysis} if block.nested else set()
    found |= {item.analysis for item in block.shown}
    found |= {part.analysis for part in block.parts if block.kind == "header" and part.analysis}
    if block.kind == "terms":  # a part that shows another analysis (amendment of std-2c)
        found |= {part.analysis for part in block.parts if part.analysis}
        found |= {name for _, name in (block.nested.parts if block.nested else ())}
    cells = [*block.extra, *(block.nested.extra if block.nested else ()),
             *(cell for row in block.statistics for cell in row.extra),
             *(cell for _, row in block.extra_rows for cell in row),
             *(block.lead_row.extra if block.lead_row else ())]  # real-5
    found |= {part.analysis for cell in cells for part in cell.parts if part.analysis}
    if block.lead is not None:  # real-4, K5
        found |= {part.analysis for part in block.lead.parts if part.analysis}
    if block.total_row is not None:  # real-4, K6
        found |= {item.analysis for item in block.total_row.shown}
    found |= {part.analysis for _, part in block.cells if part.analysis}  # real-4, K1
    found |= _item_analyses(block)  # real-4, K2
    return found


def set_twins(layout: Layout, shown: set[str]) -> set[str]:
    """The analyses shown, with the twin of each in every column set (real-4, K3)."""
    return shown | {name + suffix for name in shown for _, _, suffix in layout.sets}


def _repeated_problems(layout: Layout) -> list[str]:
    """An analysis stands in one block of the body of a layout (the review of real-3a, F3:
    the same rows twice would show its results twice, and the comparison would not see it).
    The count under a column header may be shown again in the body ("n")."""
    seen: dict[str, int] = {}
    found = []
    for number, block in enumerate(layout.blocks):
        if block.kind == "header":
            continue
        for name in sorted(block_analyses(block)):
            if name in seen and seen[name] != number:
                found.append(f"rows[{number}]: the analysis '{name}' stands in rows[{seen[name]}] "
                             "already; an analysis stands in one block")
            seen.setdefault(name, number)
    return found


def _part_problems(event: ars.Event, analysis: dict, part: Part, at: str) -> list[str]:
    """Why a part cannot show a result of the analysis: its operation, its pattern."""
    if event.operations.get(part.operation, (None,))[0] != analysis.get("methodId"):
        return [f"{at}: '{part.operation}' is not an operation of its method"]
    pattern = pattern_of(event, part)
    if pattern is None:
        return [f"{at}: neither the layout nor the ARS operation gives a pattern"]
    try:
        methods.pattern_mask(pattern)
    except methods.MethodError as error:
        return [f"{at}: {error}"]
    return []


def _statistics_problems(layout: Layout, event: ars.Event, block: Block, where: str,
                         known: set[str] | None) -> list[str]:
    """Why a statistics block does not fit its reporting event."""
    analysis = event.analyses.get(block.analysis or "")
    if analysis is None:
        return [f"{where}: the analysis '{block.analysis}' is not in the reporting event"]
    at = f"{where}, analysis '{block.analysis}'"
    found = []
    groupings = [(entry["groupingId"], bool(entry.get("resultsByGroup")))
                 for entry in event.groupings_of(analysis)]
    if groupings not in ([(layout.grouping, True)], [(layout.grouping, False)]):
        found.append(f"{at}: a statistics block shows an analysis whose only grouping is the "
                     f"column grouping {layout.grouping}, by group or compared")
    elif not groupings[0][1] and (block.columns is None or len(block.columns) != 1):
        found.append(f"{at}: the analysis compares the column grouping, so its one result per "
                     "operation stands in one column: 'columns' lists one group")
    allowed = known if known is not None else (
        set(layout.values) if layout.values is not None else None)
    if block.columns is not None and allowed is not None:
        found += [f"{at}: columns: '{key}' is not a group of {layout.grouping}"
                  for key in block.columns if key not in allowed]
    extra = {name for name, _ in layout.extra}
    for row in block.statistics:
        for part in row.parts:
            found += _part_problems(event, analysis, part,
                                    f"{at}, row '{row.label}', part '{part.name}'")
        found += _label_problems(event, row, f"{at}, row '{row.label}'")
        for cell in row.extra:
            here = f"{at}, row '{row.label}', extra '{cell.column}'"
            if cell.column not in extra:
                found.append(f"{here}: not an extra column of the layout")
            for part in cell.parts:
                other = event.analyses.get(part.analysis or "")
                if other is None:
                    found.append(f"{here}, part '{part.name}': the analysis '{part.analysis}' "
                                 "is not in the reporting event")
                    continue
                compared = [(entry["groupingId"], bool(entry.get("resultsByGroup")))
                            for entry in event.groupings_of(other)]
                if compared != [(layout.grouping, False)]:
                    found.append(f"{here}, part '{part.name}': an extra cell shows an analysis "
                                 f"that compares the column grouping {layout.grouping} alone")
                found += _part_problems(event, other, part, f"{here}, part '{part.name}'")
    return found


def _groups_problems(layout: Layout, event: ars.Event, block: Block, where: str) -> list[str]:
    """Why a groups block does not fit its reporting event."""
    if block.shown:  # under columns.within (real-4, K6)
        return _groups_within_problems(layout, event, block, where)
    analysis = event.analyses.get(block.analysis or "")
    if analysis is None:
        return [f"{where}: the analysis '{block.analysis}' is not in the reporting event"]
    at = f"{where}, analysis '{block.analysis}'"
    found = []
    rows = event.groupings.get(block.grouping or "")
    if rows is None:
        return [f"{at}: the row grouping '{block.grouping}' is not a grouping of the event"]
    groupings = sorted((entry["groupingId"], bool(entry.get("resultsByGroup")))
                       for entry in event.groupings_of(analysis))
    if groupings != sorted([(layout.grouping, True), (block.grouping, True)]):
        found.append(f"{at}: a groups block shows an analysis split by the column grouping "
                     f"{layout.grouping} and the row grouping {block.grouping}, nothing else")
    if not rows.get("dataDriven"):  # a data-driven one: labels by value (std-2c)
        known = {group["id"] for group in rows.get("groups") or []}
        found += [f"{at}: labels: '{key}' is not a group of {block.grouping}"
                  for key, _ in block.labels if key not in known]
        found += _named_otherwise(rows, block.labels, at)
    for part in block.parts:
        found += _part_problems(event, analysis, part, f"{at}, part '{part.name}'")
    found += _extra_problems(layout, event, block.extra, at, [
        (layout.grouping, False), (block.grouping or "", False)])
    found += _lead_problems(layout, event, block, analysis, at)
    found += _extra_rows_problems(layout, event, block, rows, at)
    return found


def _groups_within_problems(layout: Layout, event: ars.Event, block: Block,
                            where: str) -> list[str]:
    """Why a groups block under columns.within does not fit its reporting event (real-4, K6):
    each analysis is split as that of a groups block; the analysis of the total row in the
    column of an item is of the records of the block's analysis of that item, and its only
    grouping is the column grouping, by group."""
    rows = event.groupings.get(block.grouping or "")
    if rows is None:
        return [f"{where}: the row grouping '{block.grouping}' is not a grouping of the event"]
    found = []
    if not rows.get("dataDriven"):
        known = {group["id"] for group in rows.get("groups") or []}
        found += [f"{where}: labels: '{key}' is not a group of {block.grouping}"
                  for key, _ in block.labels if key not in known]
        found += _named_otherwise(rows, block.labels, where)
    wanted = sorted([(layout.grouping, True), (block.grouping, True)])
    of_item: dict[str, dict] = {}
    for item in block.shown:
        at = f"{where}, analysis '{item.analysis}'"
        analysis = event.analyses.get(item.analysis)
        if analysis is None:
            found.append(f"{at}: not in the reporting event")
            continue
        of_item[item.column or ""] = analysis
        if sorted((entry["groupingId"], bool(entry.get("resultsByGroup")))
                  for entry in event.groupings_of(analysis)) != wanted:
            found.append(f"{at}: a groups block shows an analysis split by the column grouping "
                         f"{layout.grouping} and the row grouping {block.grouping}, nothing "
                         "else")
        for part in block.parts:
            found += _part_problems(event, analysis, part, f"{at}, part '{part.name}'")
    for item in block.total_row.shown if block.total_row else ():
        at = f"{where}, total_row, analysis '{item.analysis}'"
        analysis = event.analyses.get(item.analysis)
        if analysis is None:
            found.append(f"{at}: not in the reporting event")
            continue
        if [(entry["groupingId"], bool(entry.get("resultsByGroup")))
                for entry in event.groupings_of(analysis)] != [(layout.grouping, True)]:
            found.append(f"{at}: the total row shows an analysis whose only grouping is the "
                         f"column grouping {layout.grouping}, with results by group")
        mine = of_item.get(item.column or "")
        if mine is not None and any(analysis.get(key) != mine.get(key) for key in (
                "dataset", "dataSubsetId", "analysisSetId")):
            found.append(f"{at}: not of the records of the block's analysis in the column "
                         f"'{item.column}' ({mine['id']})")
        for part in block.parts:
            found += _part_problems(event, analysis, part, f"{at}, part '{part.name}'")
    found += _row_extra_problems(layout, event, block.extra, where, (block.grouping or "",))
    return found


def _row_extra_problems(layout: Layout, event: ars.Event, cells: tuple[ExtraCell, ...],
                        at: str, rows: tuple[str, ...],
                        which: str = "of its block") -> list[str]:
    """The cells of the extra columns in each row of a groups or group_rows block under
    columns.within (real-4, K10): each part's analysis compares the column grouping, is split
    by the row groupings of its block and by nothing else, and compares at most one grouping
    more (the categories of the table its test reads: arm by category, 14-6.02)."""
    found = []
    extra = {name for name, _ in layout.extra}
    named = " and ".join(rows) or "none"
    for cell in cells:
        here = f"{at}, extra '{cell.column}'"
        if cell.column not in extra:
            found.append(f"{here}: not an extra column of the layout")
        for part in cell.parts:
            where = f"{here}, part '{part.name}'"
            other = event.analyses.get(part.analysis or "")
            if other is None:
                found.append(f"{where}: the analysis '{part.analysis}' is not in the reporting "
                             "event")
                continue
            has = [(entry["groupingId"], bool(entry.get("resultsByGroup")))
                   for entry in event.groupings_of(other)]
            if (layout.grouping, False) not in has:
                found.append(f"{where}: the analysis '{part.analysis}' must compare the column "
                             f"grouping {layout.grouping}")
            if sorted(name for name, split in has if split) != sorted(rows) or any(
                    name in rows for name, split in has if not split):
                found.append(f"{where}: the analysis '{part.analysis}' must be split by the row "
                             f"groupings {which}, {named}, and by nothing else")
            more = [name for name, split in has
                    if not split and name != layout.grouping and name not in rows]
            if len(more) > 1:
                found.append(f"{where}: the analysis '{part.analysis}' compares at most one "
                             f"grouping beside the column grouping {layout.grouping}: "
                             f"{', '.join(more)}")
            found += _part_problems(event, other, part, where)
    return found


def _lead_extra_problems(layout: Layout, event: ars.Event, block: Block, where: str
                         ) -> list[str]:
    """The cells of extra columns on the lead row of a group_rows block under columns.within
    (real-5; ADR-003, amendment of real-5): as in a row, each part's analysis compares the
    column grouping and at most one grouping more; it is split by the row groupings above the
    last, which the lead row stands under, and by nothing else."""
    if block.lead_row is None:
        return []
    return _row_extra_problems(layout, event, block.lead_row.extra, f"{where}, lead",
                               block.by[:-1], "above the last")


def _lead_problems(layout: Layout, event: ars.Event, block: Block, analysis: dict,
                   at: str) -> list[str]:
    """The lead row of a groups block (real-4, K5): each part shows an analysis of the
    block's dataset and analysis set whose only grouping is the column grouping, by group."""
    if block.lead is None:
        return []
    found = []
    for part in block.lead.parts:
        here = f"{at}, lead, part '{part.name}'"
        other = event.analyses.get(part.analysis or "")
        if other is None:
            found.append(f"{here}: the analysis '{part.analysis}' is not in the reporting event")
            continue
        if [(entry["groupingId"], bool(entry.get("resultsByGroup")))
                for entry in event.groupings_of(other)] != [(layout.grouping, True)]:
            found.append(f"{here}: the lead row shows an analysis whose only grouping is the "
                         f"column grouping {layout.grouping}, with results by group")
        if any(other.get(key) != analysis.get(key) for key in ("dataset", "analysisSetId")):
            found.append(f"{here}: the analysis '{part.analysis}' is not of the dataset and "
                         "analysis set of the block's analysis")
        found += _part_problems(event, other, part, here)
    return found


def _extra_rows_problems(layout: Layout, event: ars.Event, block: Block, rows: dict,
                         at: str) -> list[str]:
    """The cells of extra columns in the rows of named groups (real-4, K5): groups of a row
    grouping that lists them; each part's analysis compares the column grouping and is split
    by no grouping; no cell given twice (the first row's cells of `extra`)."""
    if not block.extra_rows:
        return []
    if rows.get("dataDriven"):
        return [f"{at}: extra_rows names groups of a grouping that lists them; "
                f"{block.grouping} is data-driven"]
    ordered = [group["id"] for _, group in sorted(
        enumerate(rows.get("groups") or []), key=lambda item: (item[1].get("order", 0), item[0]))]
    found = [f"{at}: extra_rows: '{group}' is not a group of {block.grouping}"
             for group, _ in block.extra_rows if group not in ordered]
    first = {cell.column for cell in block.extra} if block.lead is None else set()
    extra = {name for name, _ in layout.extra}
    for group, cells in block.extra_rows:
        here = f"{at}, extra_rows '{group}'"
        if ordered and group == ordered[0]:
            found += [f"{here}, extra '{cell.column}': the first row's cell is given by "
                      "'extra' already" for cell in cells if cell.column in first]
        for cell in cells:
            column = f"{here}, extra '{cell.column}'"
            if cell.column not in extra:
                found.append(f"{column}: not an extra column of the layout")
            for part in cell.parts:
                other = event.analyses.get(part.analysis or "")
                if other is None:
                    found.append(f"{column}, part '{part.name}': the analysis "
                                 f"'{part.analysis}' is not in the reporting event")
                    continue
                has = [(entry["groupingId"], bool(entry.get("resultsByGroup")))
                       for entry in event.groupings_of(other)]
                if (layout.grouping, False) not in has or any(split for _, split in has):
                    found.append(f"{column}, part '{part.name}': the analysis '{part.analysis}' "
                                 f"compares the column grouping {layout.grouping} and is split "
                                 "by no grouping")
                found += _part_problems(event, other, part, f"{column}, part '{part.name}'")
    return found


def _extra_problems(layout: Layout, event: ars.Event, cells: tuple[ExtraCell, ...], at: str,
                    groupings: list[tuple[str, bool]]) -> list[str]:
    """Why the extra cells of a block do not fit: their columns, and the groupings of their
    analyses, which must be `groupings` (in any order)."""
    found = []
    extra = {name for name, _ in layout.extra}
    for cell in cells:
        here = f"{at}, extra '{cell.column}'"
        if cell.column not in extra:
            found.append(f"{here}: not an extra column of the layout")
        for part in cell.parts:
            other = event.analyses.get(part.analysis or "")
            if other is None:
                found.append(f"{here}, part '{part.name}': the analysis '{part.analysis}' is "
                             "not in the reporting event")
                continue
            has = sorted((entry["groupingId"], bool(entry.get("resultsByGroup")))
                         for entry in event.groupings_of(other))
            if has != sorted(groupings):
                found.append(f"{here}, part '{part.name}': the analysis '{part.analysis}' must "
                             "have the groupings " + ", ".join(
                                 f"{name} ({'by group' if split else 'compared'})"
                                 for name, split in groupings))
            found += _part_problems(event, other, part, f"{here}, part '{part.name}'")
    return found


def _item_problems(event: ars.Event, block: Block, where: str, column_grouping: str,
                   shown: set[str]) -> list[str]:
    """The cells of the items of a group_rows block under columns.within (real-4, K2): the
    analysis of a row's cell is split by the column grouping and the row groupings, that of
    a cell of the lead row by the column grouping and the row groupings above the last, of
    the dataset and analysis set of the rows' analysis of its item. Adds the analyses to
    `shown`."""
    found = []
    of_item: dict[str, dict] = {}
    for key, cells, by in (("", block.items, block.by),
                           (", lead", block.lead_row.cells if block.lead_row else (),
                            block.by[:-1])):
        wanted = sorted([(column_grouping, True), *((name, True) for name in by)])
        rows_text = "" if not by else (f" and the row grouping{'s' if len(by) > 1 else ''} "
                                       f"{' and '.join(by)}")
        for column, item in cells:
            at = f"{where}{key}, cell '{column}'"
            analysis = event.analyses.get(item.analysis)
            if analysis is None:
                found.append(f"{at}: the analysis '{item.analysis}' is not in the reporting "
                             "event")
                continue
            shown.add(analysis["id"])
            if sorted((entry["groupingId"], bool(entry.get("resultsByGroup")))
                      for entry in event.groupings_of(analysis)) != wanted:
                found.append(f"{at}: the analysis '{item.analysis}' must be split by the column "
                             f"grouping {column_grouping}{rows_text}, and nothing else")
            if not key:
                of_item[column] = analysis
            elif column in of_item and any(analysis.get(name) != of_item[column].get(name)
                                           for name in ("dataset", "analysisSetId")):
                found.append(f"{at}: the analysis '{item.analysis}' is not of the dataset and "
                             f"analysis set of '{of_item[column]['id']}'")
            for part in item.parts:
                found += _part_problems(event, analysis, part,
                                        f"{at}, analysis '{item.analysis}', part '{part.name}'")
    return found


def _group_rows_problems(event: ars.Event, block: Block, where: str,
                         column_grouping: str | None = None) -> list[str]:
    """Why a group_rows block does not fit its reporting event (real-4, K1): row groupings
    with defined groups, and each column's statistic of an analysis split by them alone;
    under columns.within (`column_grouping`, K2), the cells of the items."""
    found = []
    groups: set[str] = set()
    for name in block.by:
        grouping = event.groupings.get(name)
        if grouping is None:
            found.append(f"{where}: the row grouping '{name}' is not a grouping of the event")
        elif grouping.get("dataDriven"):
            found.append(f"{where}: the row grouping '{name}' is data-driven; group_rows lists "
                         "the groups of its row groupings")
        else:
            groups |= {group["id"] for group in grouping["groups"]}
    if found:
        return found
    named = " or ".join(block.by)
    found += [f"{where}: labels: '{key}' is not a group of {named}"
              for key, _ in block.labels if key not in groups]
    for name in block.by:
        found += _named_otherwise(event.groupings[name], block.labels, where)
    wanted = sorted((name, True) for name in block.by)
    placed = dict(block.placed)
    shown = set()
    for column, part in block.cells:
        at = f"{where}, cell '{column}'"
        analysis = event.analyses.get(part.analysis or "")
        if analysis is None:
            found.append(f"{at}: the analysis '{part.analysis}' is not in the reporting event")
            continue
        shown.add(analysis["id"])
        split = sorted((entry["groupingId"], bool(entry.get("resultsByGroup")))
                       for entry in event.groupings_of(analysis))
        if column in placed:  # real-4, K4: by its level and none, some or all above it
            level = placed[column]
            above = set(block.by[:block.by.index(level)])
            if (level, True) not in split or not all(
                    grouped and name in above | {level} for name, grouped in split):
                found.append(f"{at}: the analysis '{part.analysis}' must be split by {level}, "
                             "and by none, some or all of the row groupings above it, and "
                             "nothing else")
        elif split != wanted:
            found.append(f"{at}: the analysis '{part.analysis}' must be split by the row "
                         f"groupings {' and '.join(block.by)} and nothing else")
        found += _part_problems(event, analysis, part, f"{at}, analysis '{part.analysis}'")
    if column_grouping is not None:  # under columns.within (real-4, K2)
        found += _item_problems(event, block, where, column_grouping, shown)
    for name, skipped in block.skips:
        if name not in shown:
            found.append(f"{where}: skip: '{name}' is not an analysis of the block")
        found += [f"{where}: skip: '{key}' is not a group of {named}"
                  for key in skipped if key not in groups]
    for name, listed in block.only:  # real-4, K4
        known = {group["id"] for group in event.groupings[name]["groups"]}
        found += [f"{where}: only: '{key}' is not a group of {name}"
                  for key in listed if key not in known]
    return found


def _by_groups_problems(layout: Layout, event: ars.Event, block: Block,
                        where: str) -> list[str]:
    """Why a by_groups block does not fit its reporting event (real-3)."""
    found = []
    groups: set[str] = set()
    for name in block.by:
        grouping = event.groupings.get(name)
        if grouping is None or grouping.get("dataDriven") or name == layout.grouping:
            found.append(f"{where}: the row grouping '{name}' is not a grouping of the event "
                         "with defined groups other than the column grouping")
            continue
        groups |= {group["id"] for group in grouping["groups"]}
    if found:
        return found
    found += [f"{where}: labels: '{key}' is not a group of {' or '.join(block.by)}"
              for key, _ in block.labels if key not in groups]
    for name in block.by:
        found += _named_otherwise(event.groupings[name], block.labels, where)
    listed = ars.listed_analyses(event, layout.output)
    order = [item.analysis for item in block.shown if item.analysis in listed]
    if order != sorted(order, key=listed.index):
        found.append(f"{where}: the analyses stand in another order than the reference lists "
                     f"them ({', '.join(name for name in listed if name in order)})")
    for row in block.statistics:
        found += _label_problems(event, row, f"{where}, row '{row.label}'")
    wanted = sorted([(layout.grouping, True), *((name, True) for name in block.by)])
    methods_of = set()
    for item in block.shown:
        at = f"{where}, analysis '{item.analysis}'"
        analysis = event.analyses.get(item.analysis)
        if analysis is None:
            found.append(f"{at}: not in the reporting event")
            continue
        methods_of.add(analysis.get("methodId"))
        has = sorted((entry["groupingId"], bool(entry.get("resultsByGroup")))
                     for entry in event.groupings_of(analysis))
        if has != wanted:
            found.append(f"{at}: a by_groups block shows an analysis split by the column "
                         f"grouping {layout.grouping} and the row groupings "
                         f"{', '.join(block.by)}, nothing else")
        found += [f"{at}: skip: '{key}' is not a group of {' or '.join(block.by)}"
                  for key in item.skip if key not in groups]
        for row in block.statistics:
            for part in row.parts:
                found += _part_problems(event, analysis, part,
                                        f"{at}, row '{row.label}', part '{part.name}'")
    if len(methods_of) > 1:
        found.append(f"{where}: its analyses have the methods {', '.join(sorted(methods_of))}; "
                     "the rows name the operations of one")
    return found


def _terms_problems(layout: Layout, event: ars.Event, block: Block, where: str) -> list[str]:
    """Why a terms block does not fit its reporting event (issue #31)."""
    analysis = event.analyses.get(block.analysis or "")
    if analysis is None:
        return [f"{where}: the analysis '{block.analysis}' is not in the reporting event"]
    at = f"{where}, analysis '{block.analysis}'"
    found = []
    levels = [block.grouping or ""] + ([block.nested.grouping] if block.nested else [])
    for name in levels:
        grouping = event.groupings.get(name)
        if grouping is None or not grouping.get("dataDriven"):
            found.append(f"{at}: the row grouping '{name}' is not a data-driven grouping of "
                         "the event")
    if found:
        return found
    wanted = [(layout.grouping, True), (block.grouping, True)]
    has = sorted((entry["groupingId"], bool(entry.get("resultsByGroup")))
                 for entry in event.groupings_of(analysis))
    if has != sorted(wanted):
        found.append(f"{at}: a terms block shows an analysis split by the column grouping "
                     f"{layout.grouping} and the row grouping {block.grouping}, nothing else")
    def splits(other: dict) -> list:
        return sorted((entry["groupingId"], bool(entry.get("resultsByGroup")))
                      for entry in event.groupings_of(other))

    for part in block.parts:
        # A part may show another analysis split as the block's is (amendment of std-2c:
        # the number of events beside the number of subjects).
        shown = event.analyses.get(part.analysis or block.analysis or "")
        if shown is None:
            found.append(f"{at}, part '{part.name}': the analysis '{part.analysis}' is not in "
                         "the reporting event")
            continue
        if shown is not analysis and splits(shown) != splits(analysis):
            found.append(f"{at}, part '{part.name}': '{part.analysis}' is not split as the "
                         "block's analysis is")
        found += _part_problems(event, shown, part, f"{at}, part '{part.name}'")
    found += _extra_problems(layout, event, block.extra, at,
                             [(layout.grouping, False), (block.grouping or "", True)])
    if block.threshold is not None and block.threshold.pooled is not None:
        # The subjects of a column: an analysis split by the column grouping alone
        # (amendment of catalog-4).
        name, operation = block.threshold.pooled
        subjects = event.analyses.get(name)
        if subjects is None:
            found.append(f"{at}: the threshold is pooled over '{name}', which is not in the "
                         "reporting event")
        else:
            if event.operations.get(operation, (None,))[0] != subjects.get("methodId"):
                found.append(f"{at}: the threshold is pooled over '{name}', and '{operation}' "
                             "is not an operation of its method")
            if splits(subjects) != [(layout.grouping, True)]:
                found.append(f"{at}: the threshold is pooled over '{name}', which is not split "
                             f"by the column grouping {layout.grouping} alone")
    if block.nested is None:
        return found
    inner = event.analyses.get(block.nested.analysis)
    here = f"{where}, nested analysis '{block.nested.analysis}'"
    if inner is None:
        return [*found, f"{here}: not in the reporting event"]
    if inner.get("methodId") != analysis.get("methodId"):
        found.append(f"{here}: its rows take the parts of the block, so it has the block's "
                     "method")
    has = splits(inner)
    if has != sorted([*wanted, (block.nested.grouping, True)]):
        found.append(f"{here}: split by the column grouping and both row groupings, nothing "
                     "else")
    own = dict(block.nested.parts)
    for part in block.parts:
        if part.analysis is None:
            continue
        other = event.analyses.get(own.get(part.name, ""))
        if other is None:
            found.append(f"{here}: the part '{part.name}' names an analysis; nested.parts "
                         "names the one of the nested rows")
        elif splits(other) != has or other.get("methodId") != event.analyses.get(
                part.analysis, {}).get("methodId"):
            found.append(f"{here}: the analysis '{other['id']}' of the part '{part.name}' is "
                         "not split as the nested analysis is, or has another method than the "
                         "block's part")
    found += _extra_problems(layout, event, block.nested.extra, here, [
        (layout.grouping, False), (block.grouping or "", True), (block.nested.grouping, True)])
    return found
