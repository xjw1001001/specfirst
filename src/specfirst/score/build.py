"""The build score (PLAN.md section 9.2; ADR-005, decision 4): the effect of a reading.

The scorer builds the candidate's decisions on a dataset and compares what
they give with what the gold decisions give on the same dataset: once on the
visible data, once on the twin. This module compares two such builds. It
builds nothing itself (`specfirst.score.candidate` does).

For the outputs of a kit, each score with its denominator named:

    produced    outputs built, of the outputs in gold
    cells       gold cells that the candidate shows with the same text, of
                (a) the gold cells of the rows that gold and the candidate
                    both have, in the outputs produced;
                (b) all gold cells of the outputs produced;
                (c) all gold cells: an output that was not produced counts
                    as wrong
    strict      outputs whose two axes equal those of gold and whose every
                cell is equal, of the outputs in gold
    lenient     outputs in which every gold cell is present and equal;
                more rows or columns are allowed; of the outputs in gold

What a row and a column are. A reader of a table tells its rows apart by
section and label and its columns by their header. So a row of gold and a
row of the candidate are the same row when they have the same section and
the same label (the n-th such row, when a label repeats), and a column is
its header text. Position does not count: a candidate that leaves out the
second row still has the third. Order counts for `strict` only.

The second pass (issue #50, docs/decisions/ADR-033.md, which amends ADR-008,
decision 2). A label that is worded in another way is a wording error, not a
row of wrong numbers. So the rows that the first pass leaves over on both
sides are paired once more, inside their section and in their order: a row of
gold and a row of the candidate are one row with another label when every
cell of the row of gold that is counted has the same text in the candidate's
row, in the columns both tables have, there is at least one such cell, and
the candidate's row shows no cell more in those columns (per recommendation,
pending SME review: SME-56). Of all the ways to
pair them the longest is taken in which no pair crosses another
(`second_pass`). The cells of such a row count as the cells of a row both
have, and they are right; the label is one item of the part `row_labels`
that differs. `rows_equal`, and with it `strict`, stays the equality of the
two axes as printed: the output is not strict, and it is lenient. Columns
have no second pass: a header worded in another way still takes its cells
along (a limit ADR-033 names).

The parts (issue #50; specfirst.score.parts). Beside the four scores every
output that was produced has a count and a verdict for each of its parts:
titles, column headers, row labels, cells, footnotes. A row label is its
text with its indent, a column header its text with its spanner; titles and
footnotes are paired by position. The verdicts are identical, accepted (an
entry of the closed catalogue of accepted text differences, `accept`; none
is accepted without one) and differs; the output takes the strictest of its
parts. An output that was not produced differs; one that waits as a whole
has no verdict. The four scores do not read the parts: a cell is right when
its text is the text of gold, accepted or not, and a changed footnote
leaves an output strict.

The header row of a grid (section `@header`: the counts under the column
headers) is a row like any other: its cells are printed numbers.

Pending cells (docs/decisions/ADR-014.md). A gold cell that waits for a
decision without a value in the candidate's build (`pending`: cell ID ->
the decisions) is neither right nor wrong: it leaves every denominator,
and a row or a column of gold whose every cell waits leaves the axis that
`strict` holds. The cells are counted apart, by decision. An output of gold
whose every cell waits and that the candidate did not build waits as a
whole: it is neither produced nor counted as not produced, so it leaves the
denominator of `produced`, `strict` and `lenient` too (`in_gold`). A build
with a pending cell is not perfect.

The plan (issue #38, docs/decisions/ADR-033.md; section 9.2, "inclusion"). Before
anything is built a candidate has planned outputs: those its decisions ask for.
`planning` holds them against the outputs of gold by variant ID
(specfirst.outputid: the family plus the variant key), as recall and precision,
with what is missing and what is extra listed by variant axis. That is apart
from `produced`: an output that is planned and does not build is not produced;
an output that was never planned is missing. Grids are paired by output ID,
never by the order in which a build or a delivery lists them.

Two scores (ADR-030, decision 2; PLAN.md section 9.3). Where the gold build is of a
catalog of record version 2, a gold cell that an unconfirmed gold decision or a
provisional house rule reaches by the graph (`unconfirmed`: cell ID -> their IDs, from
`specfirst.score.candidate.unconfirmed_cells`) is "unconfirmed", any other "confirmed
only". One line gives the cells correct of all gold cells, then of each group, with the
names of what reaches the second. A cell that an unconfirmed custom record reaches
(`custom:<slug>`, a decision the catalog does not hold) is counted apart, as "unconfirmed
custom". Pending cells are in no group.

For the layers below the grid (section 9.2, "values"), `adam_differences`
and `ard_differences` say which ADaM columns and which results differ;
attribution walks them (`specfirst.score.attribute`).
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field

from specfirst.outputid import Planning
from specfirst.score import parts as partsmod
from specfirst.score.parts import Accept, Part

RowKey = tuple[str, str, int]  # (section, label, n-th row of that section and label)
ColumnKey = tuple[str, int]  # (header text, n-th column of that text)
# The relative tolerance of two of our own values (rule R11; specfirst.machine.results).
RELATIVE = 1e-9
# The columns that say which records of two builds of one dataset belong together.
RECORD_KEYS = ("USUBJID", "PARAMCD", "AESEQ", "VSSEQ", "DTYPE")
# The lines a report gives to the differences of one part of one output, at most.
NOTES = 10


def _numbered(names: list) -> list[tuple]:
    seen: Counter = Counter()
    found = []
    for name in names:
        seen[name] += 1
        found.append((*name, seen[name]) if isinstance(name, tuple) else (name, seen[name]))
    return found


@dataclass(frozen=True)
class Table:
    """A grid as its two axes and its cells."""

    rows: tuple[RowKey, ...]
    columns: tuple[ColumnKey, ...]
    cells: dict[tuple[RowKey, ColumnKey], dict]  # the cell of the grid: id, text, ard
    # What a row label and a column header hold besides their text (issue #50).
    indents: dict[RowKey, int] = field(default_factory=dict)
    spanners: dict[ColumnKey, str] = field(default_factory=dict)


def table_of(grid: dict) -> Table:
    """The axes and the cells of a grid (standard/schemas/grid.schema.json)."""
    columns = _numbered([column.get("label", "") for column in grid["columns"]])
    by_id = {column["id"]: key for column, key in zip(grid["columns"], columns, strict=True)}
    rows = _numbered([(str(row.get("section") or ""), str(row.get("label") or ""))
                      for row in grid["rows"]])
    cells = {}
    for row, key in zip(grid["rows"], rows, strict=True):
        for cell in row["cells"]:
            cells[(key, by_id[cell["column"]])] = cell
    indents = {key: int(row.get("indent") or 0)
               for row, key in zip(grid["rows"], rows, strict=True)}
    spanners = {key: str(column.get("spanner") or "")
                for column, key in zip(grid["columns"], columns, strict=True)}
    return Table(tuple(rows), tuple(columns), cells, indents, spanners)


@dataclass(frozen=True)
class WrongCell:
    """A gold cell the candidate does not show with the same text."""

    output: str
    row: RowKey
    column: ColumnKey
    cell: str  # the ID of the gold cell
    gold: str
    candidate: str | None  # None: the candidate has no such cell
    reason: str  # differs | no_row | no_column | not_produced


@dataclass
class OutputScore:
    output: str
    produced: bool
    why_not: str | None = None  # the failing rule, when the output was not produced
    gold_cells: int = 0
    shared_row_cells: int = 0  # gold cells of the rows both have
    correct: int = 0
    rows_equal: bool = False
    columns_equal: bool = False
    wrong: list[WrongCell] = field(default_factory=list)
    extra_rows: list[RowKey] = field(default_factory=list)
    extra_columns: list[ColumnKey] = field(default_factory=list)
    # Gold cells that wait for a decision without a value: cell ID -> the decisions. They
    # are in none of the counts above.
    pending: dict[str, tuple] = field(default_factory=dict)
    waiting: bool = False  # not built, and every gold cell waits: the output waits
    counted: list[str] = field(default_factory=list)  # the IDs of the gold cells counted
    # The rows the second pass pairs: (the row of gold, the candidate's row), another
    # label on the same cells. Their cells are counted as those of a row both have.
    relabelled_rows: list[tuple[RowKey, RowKey]] = field(default_factory=list)
    # The parts of the output (specfirst.score.parts.PARTS), when it was produced.
    parts: dict[str, Part] = field(default_factory=dict)

    @property
    def verdict(self) -> str | None:
        """The strictest verdict of the parts; `differs` for an output that was not
        produced; None for one that waits as a whole (ADR-014: neither)."""
        if self.waiting:
            return None
        if not self.produced:
            return partsmod.DIFFERS
        return partsmod.strictest(part.verdict for part in self.parts.values())

    @property
    def differing(self) -> list[str]:
        """The parts that give the output its verdict, when that is not `identical`."""
        return partsmod.differing(self.parts)

    @property
    def lenient(self) -> bool:
        return self.produced and self.correct == self.gold_cells

    @property
    def strict(self) -> bool:
        return self.lenient and self.rows_equal and self.columns_equal


def axes_without(table: Table, waiting: set[tuple]) -> tuple[tuple, tuple]:
    """The rows and the columns of a grid without those whose every cell waits."""
    def kept(axis: tuple, at: int) -> tuple:
        return tuple(name for name in axis if not {
            key for key in table.cells if key[at] == name} <= waiting)
    return kept(table.rows, 0), kept(table.columns, 1)


def _in_order(one: list, two: list, agree) -> dict:
    """The longest pairing of the items of two lists that agree, in their order: no pair
    crosses another. Of several of one length, the one found by walking both lists from
    their start and passing over an item of the first list before one of the second."""
    same = [[agree(a, b) for b in two] for a in one]
    best = [[0] * (len(two) + 1) for _ in range(len(one) + 1)]
    for i in range(len(one) - 1, -1, -1):
        for j in range(len(two) - 1, -1, -1):
            best[i][j] = max(best[i + 1][j], best[i][j + 1],
                             best[i + 1][j + 1] + 1 if same[i][j] else 0)
    found, i, j = {}, 0, 0
    while i < len(one) and j < len(two):
        if same[i][j] and best[i][j] == best[i + 1][j + 1] + 1:
            found[one[i]] = two[j]
            i, j = i + 1, j + 1
        elif best[i + 1][j] >= best[i][j + 1]:
            i += 1
        else:
            j += 1
    return found


def second_pass(ours: Table, theirs: Table, rows: tuple, counted: dict) -> dict[RowKey, RowKey]:
    """The rows of gold that the candidate shows under another label (the module text,
    "The second pass"): row of gold -> the candidate's row.

    `rows` is the axis of gold that is held (without the rows whose every cell waits),
    `counted` the gold cells that are counted.
    """
    shown, known = set(theirs.rows), set(ours.rows)
    left = [row for row in rows if row not in shown]
    over = [row for row in theirs.rows if row not in known]
    shared = set(ours.columns) & set(theirs.columns)
    if not left or not over or not shared:
        return {}

    def by_row(cells: dict) -> dict[RowKey, dict[ColumnKey, str]]:
        found: dict[RowKey, dict[ColumnKey, str]] = {}
        for (row, column), cell in cells.items():
            if column in shared:
                found.setdefault(row, {})[column] = cell["text"]
        return found

    wanted, held, made = by_row(counted), by_row(ours.cells), by_row(theirs.cells)

    def agree(one: RowKey, two: RowKey) -> bool:
        texts = wanted.get(one)
        if not texts:
            return False  # no counted cell: nothing says it is the same row
        waits = set(held[one]) - set(texts)
        return {column: text for column, text in made.get(two, {}).items()
                if column not in waits} == texts

    paired: dict[RowKey, RowKey] = {}
    for section in dict.fromkeys(row[0] for row in left):
        paired.update(_in_order([row for row in left if row[0] == section],
                                [row for row in over if row[0] == section], agree))
    return paired


def _same_order(wanted: list, shown: list, part: Part, what: str) -> None:
    if wanted != shown:
        part.out_of_order(what)


def _row_labels(ours: Table, theirs: Table, rows: tuple, paired: dict[RowKey, RowKey],
                accept: Accept | None) -> Part:
    """The labels of the rows: the text of each, with its indent (its section is part of
    what the row is)."""
    part = Part("row_labels")
    shown, back = set(theirs.rows), {other: row for row, other in paired.items()}
    for number, row in enumerate(rows, start=1):
        other = row if row in shown else paired.get(row)
        what = f"row {number}" + (f" of {row[0]}" if row[0] and row[0] != "@header" else "")
        if other is not None and ours.indents.get(row, 0) != theirs.indents.get(other, 0):
            part.unlike(f"{what}: {row[1]!r} is indented by {ours.indents.get(row, 0)} and "
                        f"shown indented by {theirs.indents.get(other, 0)}")
        else:
            part.judge(row[1], None if other is None else other[1], accept, what)
    known = set(ours.rows)
    for number, row in enumerate(theirs.rows, start=1):
        if row not in known and row not in back:
            part.more(row[1], f"row {number} of the candidate")
    held = set(rows)
    _same_order([row for row in rows if row in shown or row in paired],
                [back.get(row, row) for row in theirs.rows if row in back or row in held],
                part, "the rows both tables have")
    return part


def _column_headers(ours: Table, theirs: Table, columns: tuple) -> Part:
    """The headers of the columns: the text of each, with its spanner. A column is its
    header text, so a header that is worded in another way is not shown, and the
    candidate shows one more."""
    part = Part("column_headers")
    shown = set(theirs.columns)
    for number, column in enumerate(columns, start=1):
        what = f"column {number}"
        if column in shown and ours.spanners.get(column, "") != theirs.spanners.get(column, ""):
            part.unlike(f"{what}: {column[0]!r} stands under the spanner "
                        f"{ours.spanners.get(column, '')!r} and is shown under "
                        f"{theirs.spanners.get(column, '')!r}")
        else:
            part.judge(column[0], column[0] if column in shown else None, None, what)
    known = set(ours.columns)
    for number, column in enumerate(theirs.columns, start=1):
        if column not in known:
            part.more(column[0], f"column {number} of the candidate")
    held = set(columns)
    _same_order([column for column in columns if column in shown],
                [column for column in theirs.columns if column in held],
                part, "the columns both tables have")
    return part


def compare_output(output: str, gold: dict, candidate: dict | None,
                   why_not: str | None = None,
                   pending: dict[str, tuple] | None = None,
                   accept: Accept | None = None, pair_again: bool = True) -> OutputScore:
    """Compare the grid of one output with the gold grid of the same output.

    `pending` (gold cell ID -> decisions) names the gold cells that wait for
    a decision without a value: they are taken out of every count. `accept`
    is the closed catalogue of accepted text differences (issue #43); without
    one no difference is accepted. `pair_again=False` leaves out the second
    pass of the row pairing: the scorer as it was, kept so that the pass has
    something to be held against (rule R5).
    """
    ours = table_of(gold)
    waits = {key: pending[cell["id"]] for key, cell in ours.cells.items()
             if pending and cell["id"] in pending}
    counted = {key: cell for key, cell in ours.cells.items() if key not in waits}
    waited = {ours.cells[key]["id"]: keys for key, keys in waits.items()}
    ids = [cell["id"] for cell in counted.values()]
    if candidate is None:
        if ours.cells and not counted:
            return OutputScore(output, False, why_not or "the candidate did not build it",
                               pending=waited, waiting=True)
        found = OutputScore(output, False, why_not or "the candidate did not build it",
                            gold_cells=len(counted), pending=waited, counted=ids)
        found.wrong = [WrongCell(output, row, column, cell["id"], cell["text"], None,
                                 "not_produced") for (row, column), cell in counted.items()]
        return found
    theirs = table_of(candidate)
    rows, columns = (axes_without(ours, set(waits)) if waits else (ours.rows, ours.columns))
    found = OutputScore(output, True, gold_cells=len(counted),
                        rows_equal=rows == theirs.rows,
                        columns_equal=columns == theirs.columns, pending=waited, counted=ids)
    their_rows, their_columns = set(theirs.rows), set(theirs.columns)
    paired = second_pass(ours, theirs, rows, counted) if pair_again else {}
    found.relabelled_rows = [(row, paired[row]) for row in rows if row in paired]
    cells = Part("cells")
    for (row, column), cell in counted.items():
        there = paired.get(row, row)
        if there in their_rows:
            found.shared_row_cells += 1
        other = theirs.cells.get((there, column))
        shown = None if other is None else other["text"]
        # The part may accept a text that differs; the four scores take the text alone.
        cells.judge(cell["text"], shown, accept, f"cell {cell['id']}")
        if shown == cell["text"]:
            found.correct += 1
            continue
        reason = ("no_row" if there not in their_rows else
                  "no_column" if column not in their_columns else "differs")
        found.wrong.append(WrongCell(output, row, column, cell["id"], cell["text"], shown,
                                     reason))
    known_rows, known_columns = set(ours.rows), set(ours.columns)
    renamed = set(paired.values())
    back = {other: row for row, other in paired.items()}
    found.extra_rows = [row for row in theirs.rows
                        if row not in known_rows and row not in renamed]
    found.extra_columns = [column for column in theirs.columns if column not in known_columns]
    for (row, column), cell in theirs.cells.items():
        # A cell where gold has a row and a column and shows nothing.
        if (back.get(row, row) in known_rows and column in known_columns
                and (back.get(row, row), column) not in ours.cells):
            cells.more(cell["text"], f"row {row[1]!r}, column {column[0]!r}")
    found.parts = {
        "titles": partsmod.texts("titles", gold.get("titles") or [],
                                 candidate.get("titles") or [], accept),
        "column_headers": _column_headers(ours, theirs, columns),
        "row_labels": _row_labels(ours, theirs, rows, paired, accept),
        "cells": cells,
        "footnotes": partsmod.texts(
            "footnotes", partsmod.without_stamp(gold.get("footnotes") or []),
            partsmod.without_stamp(candidate.get("footnotes") or []), accept),
    }
    return found


@dataclass
class BuildScore:
    """The build score of one candidate on one dataset (the visible data, or the twin)."""

    dataset: str
    valid: bool  # the decisions compile and build (section 9.2, validity)
    failure: str | None
    outputs: list[OutputScore]
    extra_outputs: list[str] = field(default_factory=list)  # built, and not in gold
    # The outputs the candidate planned against those of gold, by variant ID (issue #38).
    # None: the plan was not read (the decisions do not compile, or the caller gave none).
    planning: Planning | None = None
    # Gold of a catalog of record version 2: gold cell ID -> the unconfirmed decisions and
    # provisional rules that reach it (ADR-030, decision 2); None for an earlier version.
    unconfirmed: dict[str, tuple[str, ...]] | None = None

    @property
    def in_gold(self) -> int:
        """The outputs of gold, but those that wait as a whole (ADR-014, decision 3:
        neither produced nor counted as not produced)."""
        return sum(1 for output in self.outputs if not output.waiting)

    @property
    def produced(self) -> int:
        return sum(1 for output in self.outputs if output.produced)

    @property
    def correct(self) -> int:
        return sum(output.correct for output in self.outputs)

    def denominators(self) -> dict[str, int]:
        """The three denominators of `cells correct` (ADR-005, decision 4)."""
        made = [output for output in self.outputs if output.produced]
        return {
            "shared_rows": sum(output.shared_row_cells for output in made),
            "produced": sum(output.gold_cells for output in made),
            "all": sum(output.gold_cells for output in self.outputs),
        }

    @property
    def strict(self) -> int:
        return sum(1 for output in self.outputs if output.strict)

    @property
    def lenient(self) -> int:
        return sum(1 for output in self.outputs if output.lenient)

    def wrong(self) -> list[WrongCell]:
        return [cell for output in self.outputs for cell in output.wrong]

    def part_counts(self) -> dict[str, Part]:
        """The counts of each part over the outputs produced (issue #50)."""
        return partsmod.total(output.parts for output in self.outputs if output.produced)

    def verdicts(self) -> dict[str, int]:
        """The outputs of gold by their verdict; a verdict that no output has is left
        out, and so is an output that waits as a whole."""
        found = Counter(output.verdict for output in self.outputs)
        return {verdict: found[verdict] for verdict in partsmod.VERDICTS if found[verdict]}

    def part_lines(self) -> list[str]:
        """The parts: their counts over the outputs produced, the verdict of each output
        with the parts that give it, and what differs in a part other than the cells
        (the wrong cells are listed with their owners)."""
        name = self.dataset
        if not self.produced:
            said = [f"{name}: parts: no output was produced"]
        else:
            said = [f"{name}: parts: "
                    + "; ".join(part.line() for part in self.part_counts().values())]
        counts = self.verdicts()
        by_output = []
        for output in self.outputs:
            if output.verdict in (None, partsmod.IDENTICAL):
                continue
            by_output.append(f"{output.output} {output.verdict}" + (
                " by its " + ", ".join(partsmod.WORDS[part] for part in output.differing)
                if output.produced else ": it was not produced"))
        said.append(f"{name}: verdict by output: "
                    + ", ".join(f"{verdict} {counts.get(verdict, 0)}"
                                for verdict in partsmod.VERDICTS)
                    + f", of {self.in_gold} outputs in gold (an output takes the strictest "
                    "verdict of its parts)" + "".join(f"; {one}" for one in by_output))
        for output in self.outputs:
            for part in output.parts.values():
                if part.name == "cells":
                    continue
                notes = [f"{name}: {output.output}, {partsmod.WORDS[part.name]}: {note}"
                         for note in part.notes]
                said += notes[:NOTES]
                if len(notes) > NOTES:
                    said.append(f"{name}: {output.output}, {partsmod.WORDS[part.name]}: and "
                                f"{len(notes) - NOTES} more")
        said.append(f"{name}: parts not compared: a grid has no place for the display "
                    f"sections {', '.join(partsmod.NOT_HELD)} of ARS v1")
        return said

    @property
    def waiting(self) -> int:
        """Outputs of gold that wait as a whole for a decision without a value."""
        return sum(1 for output in self.outputs if output.waiting)

    def pending_by_decision(self) -> dict[tuple, int]:
        """The gold cells that wait, per decision (a cell that waits for two counts
        for each)."""
        found: Counter = Counter()
        for output in self.outputs:
            for keys in output.pending.values():
                found.update(keys)
        return dict(sorted(found.items()))

    def two_scores(self) -> dict[str, object] | None:
        """The cells correct of all gold cells, of those only confirmed decisions reach and
        of the others, with the names of what reaches them (ADR-030, decision 2); None
        when gold has no review."""
        if self.unconfirmed is None:
            return None
        wrong = {cell.cell for cell in self.wrong()}
        counted = [cell for output in self.outputs for cell in output.counted]
        reached = [cell for cell in counted if self.unconfirmed.get(cell)]
        custom = [cell for cell in reached
                  if any(name.startswith("custom:") for name in self.unconfirmed[cell])]
        apart = set(custom)
        catalog = [cell for cell in reached if cell not in apart]

        def right(cells: list[str]) -> int:
            return sum(1 for cell in cells if cell not in wrong)

        def named(cells: list[str], custom_only: bool) -> list[str]:
            return list(dict.fromkeys(name for cell in cells for name in self.unconfirmed[cell]
                                      if name.startswith("custom:") == custom_only))

        confirmed = [cell for cell in counted if cell not in set(reached)]
        return {"cells": [right(counted), len(counted)],
                "confirmed_only": [right(confirmed), len(confirmed)],
                "unconfirmed": [right(catalog), len(catalog)],
                "names": named(catalog, False),
                "custom": [right(custom), len(custom)], "custom_names": named(custom, True)}

    @property
    def perfect(self) -> bool:
        return (self.valid and not self.extra_outputs and self.strict == self.in_gold
                and not any(output.pending for output in self.outputs)
                and (self.planning is None or not self.planning.extra))

    def lines(self) -> list[str]:
        """The four scores, each with its denominator named; the pending cells apart."""
        cells = self.denominators()
        produced = f"{self.dataset}: produced: {self.produced} of {self.in_gold} outputs in gold"
        if self.waiting:
            produced += (f", and {self.waiting} {'waits' if self.waiting == 1 else 'wait'} for "
                         "a decision without a value")
        said = [
            f"{self.dataset}: valid: {'yes' if self.valid else 'no (' + str(self.failure) + ')'}",
            *([f"{self.dataset}: {line}" for line in self.planning.lines()] if self.planning
              else []),
            produced,
            f"{self.dataset}: cells correct: {self.correct} of {cells['shared_rows']} gold cells "
            "of the rows that gold and the candidate both have",
            f"{self.dataset}: cells correct: {self.correct} of {cells['produced']} gold cells of "
            "the outputs produced",
            f"{self.dataset}: cells correct: {self.correct} of {cells['all']} gold cells (an "
            "output that was not produced counts as wrong)",
            f"{self.dataset}: whole output, strict: {self.strict} of {self.in_gold} outputs in "
            "gold (both axes equal and every cell equal)",
            f"{self.dataset}: whole output, lenient: {self.lenient} of {self.in_gold} outputs in "
            "gold (every gold cell present and equal)",
            *self.part_lines(),
        ]
        waiting = self.pending_by_decision()
        if waiting:
            total = sum(len(output.pending) for output in self.outputs)
            whole = (f"; {self.waiting} output {'waits' if self.waiting == 1 else 'wait'} as a "
                     "whole" if self.waiting else "")
            said.append(f"{self.dataset}: pending: {total} gold cells, neither right nor wrong "
                        "and in no denominator above, wait for a decision without a value: "
                        + ", ".join(f"{key[0]} ({count} cells)" for key, count in
                                    waiting.items()) + whole)
        if self.extra_outputs:
            said.append(f"{self.dataset}: outputs built that gold does not have: "
                        + ", ".join(self.extra_outputs))
        two = self.two_scores()
        if two is not None:
            said.append(
                f"{self.dataset}: cells {two['cells'][0]} of {two['cells'][1]}; confirmed only "
                f"{two['confirmed_only'][0]} of {two['confirmed_only'][1]}; unconfirmed "
                f"{two['unconfirmed'][0]} of {two['unconfirmed'][1]}"
                + (f": {', '.join(two['names'])}" if two["names"] else "")
                + (f"; unconfirmed custom {two['custom'][0]} of {two['custom'][1]}: "
                   f"{', '.join(two['custom_names'])}" if two["custom"][1] else ""))
        return said


def score(dataset: str, gold: dict[str, dict], candidate: dict[str, dict], valid: bool = True,
          failure: str | None = None, not_produced: dict[str, str] | None = None,
          pending: dict[str, tuple] | None = None,
          planning: Planning | None = None, accept: Accept | None = None, *,
          unconfirmed: dict[str, tuple[str, ...]] | None = None) -> BuildScore:
    """Compare the grids of a candidate build with the gold grids, by output ID.

    `not_produced` gives, for an output the candidate did not build, the
    rule that failed. `pending` names the gold cells that wait for a
    decision without a value (`specfirst.score.candidate.pending_cells`).
    `planning` is the plan of the candidate against the outputs of gold
    (`specfirst.outputid.plan`). A grid of gold is paired with the grid of
    the candidate that has its output ID, wherever each side lists it.
    `accept` is the closed catalogue of accepted text differences (issue
    #43; `specfirst.score.parts.Accept`). `unconfirmed` maps a gold cell to
    the unconfirmed decisions and provisional rules that reach it, for the
    two scores (ADR-030, decision 2; None for gold of an earlier version).
    """
    reasons = not_produced or {}
    outputs = [compare_output(name, grid, candidate.get(name), reasons.get(name) or failure,
                              pending, accept)
               for name, grid in sorted(gold.items())]
    return BuildScore(dataset, valid, failure, outputs,
                      extra_outputs=sorted(set(candidate) - set(gold)), planning=planning,
                      unconfirmed=unconfirmed)


# ---- the layers below the grid --------------------------------------------------------


def same_number(one: object, two: object) -> bool:
    """Two values of one column or result are the same."""
    if one is None or two is None:
        return one is two
    if isinstance(one, float) or isinstance(two, float):
        try:
            a, b = float(one), float(two)
        except (TypeError, ValueError):
            return False
        if math.isnan(a) or math.isnan(b):
            return math.isnan(a) and math.isnan(b)
        return abs(a - b) <= RELATIVE * max(abs(a), abs(b))
    return one == two


def _records(table, keys: list[str]) -> dict[tuple, dict] | None:
    """The records of an Arrow table by key; None when the key is not one."""
    rows = table.to_pylist()
    found = {tuple(row[key] for key in keys): row for row in rows}
    return found if len(found) == len(rows) else None


def adam_differences(gold: dict, candidate: dict) -> dict[str, int]:
    """The ADaM columns of gold whose values the candidate does not have, each with
    the number of records that differ.

    `gold` and `candidate` map a dataset name to its Arrow table. A column
    is named `adam:<DATASET>.<COLUMN>`. Records are matched by the record
    keys both tables have; a dataset or a column the candidate lacks
    differs in every record, and so does every column when the two tables
    do not hold the same records.
    """
    found: dict[str, int] = {}
    for name, table in sorted(gold.items()):
        other = candidate.get(name)
        every = max(table.num_rows, 1)
        if other is None:
            found.update({f"adam:{name}.{column}": every for column in table.column_names})
            continue
        keys = [key for key in RECORD_KEYS
                if key in table.column_names and key in other.column_names]
        ours, theirs = _records(table, keys), _records(other, keys)
        if ours is None or theirs is None or set(ours) != set(theirs):
            found.update({f"adam:{name}.{column}": every for column in table.column_names})
            continue
        for column in table.column_names:
            if column not in other.column_names:
                found[f"adam:{name}.{column}"] = every
                continue
            differing = sum(1 for key, row in ours.items()
                            if not same_number(row[column], theirs[key][column]))
            if differing:
                found[f"adam:{name}.{column}"] = differing
    return found


def ard_differences(gold: dict[str, dict], candidate: dict[str, dict]) -> dict[str, str]:
    """The results that gold and the candidate do not have in common with the same value.

    Both map the ID of an ARD row to the row. Returns, per ID, `absent` (in
    gold only), `extra` (in the candidate only) or `differs`.
    """
    found = {}
    for key, row in sorted(gold.items()):
        if key not in candidate:
            found[key] = "absent"
        elif not same_number(row.get("raw_value"), candidate[key].get("raw_value")):
            found[key] = "differs"
    found.update({key: "extra" for key in sorted(candidate) if key not in gold})
    return found
