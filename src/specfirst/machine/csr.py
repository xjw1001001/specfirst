"""Reference grids from the tables of a CSR, and P2 for a grid against one.

PLAN.md sections 4.8 and 13.3, ADR-012 (decision 3) and ADR-015. A table of
the clinical study report is a reference: what the study really printed. Its
page is turned into text by poppler's pdftotext with -layout, as evidence
E24 and E25 did, and that text is parsed into a reference grid: the titles,
the column labels with the count under each, and the lines of the body,
each a label with one cell per column (a line without cells is a section
heading). Footnotes are kept as lines of text. Since real-5b a page may have
a column without a count to the right of the counted ones (CSR Table 14-3.13:
"p-value [1]"), a text left of the counts on their line (the header of the
row labels, "Assessment"), and a line with two labels, the section heading
and the row label ("Week 8" and "n"), read as a heading line and a row.

CSR content is CDISC material (rule 4 of section 2.1). A reference grid is
written into an ignored folder of the checkout (build/csr/<kit>/), never
into the fetch cache, whose check fails on any added file, and never into
git. It is parsed again from the pinned PDF on every run of the check.

The comparison (`compare`) holds a built grid against a reference grid:

- the column labels and the counts under them (the cells of the header row);
  on a page the wide reader read (format 2), its spanners too: the label of
  each against the grid's spanner over the same columns, as a column label
  is, and a count the CSR prints in a spanner (an arm's "(N=..)" over the
  columns of the arm) as the count of the spanner's first column, where a
  layout with columns.within puts it (real-4, layout kind K8); a spanner
  printed as a rule with words ("---Change from baseline---"), which the
  reader keeps as its rule and no label, has the rule's words as its label
  (real-4, layout kind K1);
- the lines of the body in their order: a section heading of the grid (its
  rows' `section`) against a line without cells, a row against a line with
  cells. Labels are compared without their blanks: pdftotext writes the
  label "p-value(Xan High - Xan Low)[1][3]" of one page with a blank before
  "[1]" and that of another without. A section heading and the first row of
  its section stand against one line with cells where the CSR prints the
  heading on that row's line, left of its label (real-4, layout kind K4:
  the wide reader reads the text left of the first column as the label,
  heading included); the line's label is then the heading, one blank and
  the row's label, and the comparison counts such lines (`joined`). Where
  the CSR prints more levels of its stub on the line of a row (14-7.01: a
  measure, a position, an arm with its N and a time), the grid's section
  heading and its heading rows above the row stand against that line, and
  a label too long for its stub column goes on to lines without cells after
  it: the line and those lines hold each text in order, each broken over
  them at any place (a label that wraps), and the comparison counts the
  grid's lines read so (`stacked`) and the CSR's lines that go on
  (`continued`). It reads as few such lines as the texts need, so a line
  without cells after a whole row stands for itself. On a page of the wide
  reader, a grid with more columns than the CSR whose first columns are
  named in the CSR's stub header (the N of 14-7.01) prints the cells of
  those columns in the stub, after the label of their row; such a cell is
  held to the number printed there (real-4, layout kind K4). Under a
  section heading on a line of its own the CSR may print a rule, a line
  without cells of three dashes or more or three underscores or more,
  which is read with its heading and counted (`rules`); a heading row of
  the grid, whose cells are all empty, stands against a line of the CSR
  without cells (14-6.01 prints its parameters so) (real-4, layout kind
  K2);
- every cell: its text without blanks, against the reference cell the same
  way. Blanks carry no number: a pattern pads with them, pdftotext places
  them, and SAP template 5 writes "xx.x(x.xx)" where the CSR prints
  "-0.5 (0.82)". An empty cell of the grid stands for no text there.

A cell whose text differs is a difference. Section 4.8 asks for exactly one
class and a proof per difference: the `cells` section of the kit's
exceptions file (`load_exceptions`), one entry per cell, checked by `judge`.
Two proof kinds, both for the class `rule_choice` (section 4.8: a build with
the other alternative, in which the cell equals the reference).
`other_pattern`: the cell's own results, shown by other patterns, give the
CSR's text. It is the first real case of a difference of display (ADR-003,
decision 5): SAP template 5 shows the limits of a confidence interval with 2
decimals, the CSR with 1 (ADR-015). `other_build` (real-5b): the cell built
again with any of the results of other analyses of the same event, other
patterns, another cell template and another display rule gives the CSR's
text. It is held to "a build with that alternative" (review of real-5b, F1):
an other analysis is the cell's analysis but for the options its decision
records set (`decisions.PARAMETERS`; its ARD rows are those of the cell with
the analysis's ID replaced), and never in an option whose values are columns
(the model terms and strata: K1); another template is a cell template of the
layout (each part written {name}, no format spec, no conversion: H1), shows
parts of the cell and adds no text the cell's template has not; an other
pattern, in either proof,
changes only the mask of the part's pattern and keeps the text before and
after it (G1); and with the kit's records at hand
every decision an entry names binds an analysis of the cell or its method.

A third proof kind, for a fourth class (issue #39, item 4; ADR-032, decision
8). `method_not_in_registry`: the reference is made by a method, or a release
of one, that the registry has no option for; it is counted apart from the
three classes of section 4.8. `printed_counts` is its proof, the test section
4.8 asks for before a method is blamed: a test of the registry on a table of
counts (`test.chisq`, `test.fisher.exact`), run on the CSR's own printed
counts, gives the grid's text and not the CSR's, while the grid's counts are
the printed ones. When it gives the CSR's text the proof fails: the method is
in the registry.

A fourth proof kind, for the class `reference_error` (ADR-032, amendment of
2026-12-13 by real-4). `as_printed`: a count on the line of counts under the
column labels, which the CSR prints with a typing error (a doubled bracket).
It holds for a cell of that line only, when the CSR's text reads the same
numbers, marks and words as ours in the same order (`accepted.marks_of`) and
is the same text without blanks and the punctuation that carries no value; a
cell so classified is counted apart in the comparison's lines.

A fifth proof kind, for the class `rule_choice` (ADR-032, amendment of
2026-12-16 by real-4, S-lab2). `half_in_floating_error`: a result that is a
half at its pattern's decimals only up to floating error, which binary
floating point holds a hair nearer zero, so that display.pattern rounds it
the other way from the CSR (a mean of the laboratory data; SME-26). It is
built on real-3's proof of the same name in the results section: every part
of the cell is shown by display.pattern; the cell built again by real-3's
other rule (`grid.other_rule_text`: each value rounded first to 12
significant digits) gives the CSR's text and differs from ours; and every
part whose text the other rule changes passes real-3's check
(`grid.half_problem`), with the value so written as the reference's raw
value.

A sixth proof kind, for the class `rule_choice` (ADR-053, decision 3; real-5).
`other_records`: the CSR's program read other records than gold does. The pair
of records is in code (`decisions.RECORD_PAIRS`), never in the entry: the whole
table is built again with every analysis of gold's side replaced by its twin
(`specfirst.machine.recordpairs`, `build.other_records`), and every cell of that
table equals the CSR's or has an entry of another decision whose proof holds
in it. The entry names gold's own text by its hash (`ours_sha256`): that table
says nothing about it.

The texts (issue #43, ADR-032). The titles, the column labels, the population
line and the footnotes each get a verdict under the catalogue of accepted
text differences (`specfirst.machine.accepted`, `standard/accepted@<n>/`):
identical (equal without blanks), accepted (the entries of the catalogue are
named and counted) or differs (with the fact that differs: an arm, a dose, an
N, an analysis set, a method, a number). The population of a grid is the name
of the analysis set of the analyses its cells show (`population_of`): grid
schema version 0 has no population line. A text that differs is a difference
of section 4.8 like a cell: one entry in the `texts` section of the
exceptions file (`load_text_exceptions`), checked by `judge_texts`. Four proof
kinds: `cells_reproduced` (class `reference_error`), a footnote of the CSR
names another method than the decision record the entry names, and every
cell of the analyses that record binds equals the CSR's or differs from it
by its display only; `quoted` (class `rule_choice`), a footnote without a
fact that gold words as a document of the kit does (real-4, S4 and S5), or a
title of the document's in which the CSR abbreviates a word (`SHORTENED`; real-5);
`display_flag` (class `rule_choice`), the CSR's footnote is ours and one
sentence on the flag of its p-values, which a cell entry's proof gives
(real-4, S6), or a cell entry of another output when the flag marks no p-value
of this one (real-4, S7); `in_no_document` (class `rule_choice`), a footnote of the
CSR's, or one sentence of it, that gold has not, since no document of the kit
states it (`specfirst.machine.nodocument`; ADR-053, decision 5; real-5). The
layouts state the methods in words of their own and the CSR's footnotes are
not copied into git: an entry names the CSR's text by its SHA-256, and a
report names a part ("footnote 1") and never its CSR text.
The stamp of unconfirmed decisions, the last footnote a build over a catalog
of record version 2 may add, is not compared (ADR-030, decision 1).
The header of the row labels, the row labels and the section headings stay
equal without blanks. The parser is `specfirst.machine.csrparse`, which also
holds that the parsed grid is all the page prints.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from specfirst.compile import unconfirmed
from specfirst.machine import accepted, nodocument
from specfirst.machine import layout as layouts

# The parser lives in a module of its own, whose bytes a reference record names
# (ADR-032, decision 5); its names stay reachable here.
from specfirst.machine.csrparse import (  # noqa: F401
    FORMAT,
    CsrError,
    completeness,
    page_text,
    parse,
    read_table,
    squeeze,
)
from specfirst.machine.layout import HEADER_SECTION

# ---- P2 for a grid against a reference grid --------------------------------------------


@dataclass(frozen=True)
class Text:
    """One text of an output against the reference's: a title, a column label, the
    population line or a footnote (ADR-032, decision 3)."""

    part: str  # "title 2", "column 1", "population", "footnote 3"
    kind: str  # a kind of the catalogue of accepted differences
    ours: str
    theirs: str
    verdict: accepted.Verdict


@dataclass
class Comparison:
    output: str
    table: str
    cells: int = 0  # cells of the grid compared, the header's included
    printed: int = 0  # of them, cells the reference prints a text in
    equal: int = 0  # cells whose text is the reference's
    differing: dict[str, tuple[str, str]] = field(default_factory=dict)  # cell -> (ours, theirs)
    # Every compared cell -> (ours, theirs): a proof reads the CSR's own printed counts.
    seen: dict[str, tuple[str, str]] = field(default_factory=dict)
    classified: dict[str, str] = field(default_factory=dict)  # cell -> class, proof holds
    problems: list[str] = field(default_factory=list)
    # The cells of the line of counts under the column labels (the grid's header row), which
    # the proof as_printed is for; and the proof kind of each classified cell.
    header: set[str] = field(default_factory=set)
    proofs: dict[str, str] = field(default_factory=dict)
    # The texts of the output (ADR-032): the titles, the column labels, the population
    # line and the footnotes, each with its verdict under the catalogue of accepted
    # differences; and of those that differ, the ones with one class and a proof.
    texts: list[Text] = field(default_factory=list)
    texts_classified: dict[str, str] = field(default_factory=dict)  # part -> class
    # The CSR's footnotes an entry says gold has not (in_no_document, ADR-053): part -> text.
    absent: dict[str, str] = field(default_factory=dict)
    footnotes: tuple[str, ...] = ()  # every footnote of the grid, the paired and the others
    # Lines where the CSR prints a section heading on the line of its first row (real-4,
    # K4): the grid's heading and row against that one line.
    joined: int = 0
    # The grid's headings and heading rows on the line of a row below them, and the CSR's
    # lines that go on with a label of the stub (real-4, K4).
    stacked: int = 0
    continued: int = 0
    # The rules the CSR prints under a section heading, each read with its heading (real-4,
    # K2: 14-6.02, 14-6.04).
    rules: int = 0
    # The rows that stand elsewhere than in the build's grid, compared in the order of an
    # other_order proof that holds, and of them the runs of equal rank in the CSR's order
    # (real-4, S2).
    reordered: int = 0
    ties: int = 0

    def by_status(self) -> dict[str, int]:
        found = dict.fromkeys(accepted.STATUSES, 0)
        for text in self.texts:
            found[text.verdict.status] += 1
        return found

    def by_entry(self) -> dict[str, int]:
        """The accepted texts, counted by the entry of the catalogue that accepts them."""
        return accepted.counts(text.verdict for text in self.texts)

    def lines(self) -> list[str]:
        said = [f"grid {self.output} against CSR Table {self.table}: {self.cells} cells, "
                f"{self.printed} of them printed in the CSR; {self.equal} equal the CSR, "
                f"{len(self.differing)} differ, {len(self.classified)} of them with one class "
                "and a proof that holds"]
        said += [f"  {cell}: ours {ours!r}, CSR {theirs!r}"
                 + (f" ({self.classified[cell]})" if cell in self.classified else "")
                 for cell, (ours, theirs) in sorted(self.differing.items())]
        other = sum(1 for name in self.classified.values() if name == OTHER_METHOD)
        if other:
            said.append(f"  counted apart: {other} cells of a reference made by a method the "
                        f"registry has no option for ({OTHER_METHOD}): no miss of a reader "
                        "and no difference of data")
        if self.joined:
            said.append(f"  {self.joined} section headings stand on the line of their first "
                        "row in the CSR, each read as the heading and the row")
        if self.stacked or self.continued:
            said.append(f"  {self.stacked} headings and heading rows stand on the line of a "
                        f"row below them in the CSR, and {self.continued} lines of the CSR go "
                        "on with a label of its stub")
        if self.rules:
            said.append(f"  {self.rules} rules under section headings in the CSR, each read "
                        "with its heading")
        if self.reordered:
            said.append(f"  rows in another order: {self.reordered}, by {OTHER_ORDER}; ties in "
                        f"the CSR's order: {self.ties}")
        printed = sum(1 for kind in self.proofs.values() if kind == AS_PRINTED)
        if printed:
            said.append(f"  counted apart: {printed} cells of the line of counts as the CSR "
                        f"printed them ({AS_PRINTED}): the count is ours, its text a typing "
                        "error of the CSR")
        halves = sum(1 for kind in self.proofs.values() if kind == HALF)
        if halves:
            said.append(f"  counted apart: {halves} cells at a half in floating error ({HALF}): "
                        "the value is ours, the CSR's text that of the value at 12 significant "
                        "digits")
        others = sum(1 for kind in self.proofs.values() if kind == OTHER_RECORDS)
        if others:
            said.append(f"  counted apart: cells by {OTHER_RECORDS}: {others}: the table built "
                        "again from the records of the decision's other alternative holds "
                        "against the CSR as a whole")
        if self.texts:
            status = self.by_status()
            entries = ", ".join(f"{entry} {number}" for entry, number in self.by_entry().items())
            said.append(f"grid {self.output}: {len(self.texts)} texts (titles, column labels, "
                        f"population line, footnotes): {status[accepted.IDENTICAL]} identical, "
                        f"{status[accepted.ACCEPTED]} accepted"
                        + (f" ({entries})" if entries else "")
                        + f", {status[accepted.DIFFERS]} differ, "
                        f"{len(set(self.texts_classified) - set(self.absent))} of them with "
                        "one class and a proof "
                        "that holds")
            # The verdicts, never the CSR's text of a footnote (rule 4): a part by its name.
            said += [f"  {text.part}: accepted, {', '.join(text.verdict.entries)}"
                     for text in self.texts if text.verdict.status == accepted.ACCEPTED]
            said += [f"  {text.part}: differs ({text.verdict.reason})"
                     + (f" ({self.texts_classified[text.part]})"
                        if text.part in self.texts_classified else "")
                     for text in self.texts if text.verdict.status == accepted.DIFFERS]
        said += [f"  {part}: printed by the CSR alone"
                 + (f", in no document of the kit ({self.texts_classified[part]})"
                    if part in self.texts_classified else "") for part in sorted(self.absent)]
        return said


# ---- the classified differences of cells (section 4.8) ---------------------------------

CLASSES = ("rule_choice", "reference_error", "data_difference", "method_not_in_registry")
# as_printed (ADR-032, amendment of 2026-12-13 by real-4): a count of the line of counts
# that the CSR prints with a typing error, read as `_as_printed` says.
AS_PRINTED = "as_printed"
# half_in_floating_error (ADR-032, amendment of 2026-12-16 by real-4, S-lab2): a result at a
# half of its pattern only up to floating error, shown as the CSR does by real-3's other rule.
HALF = "half_in_floating_error"
# other_records (ADR-053, decision 3): the whole table built again from the records of the
# decision's other alternative (`decisions.RECORD_PAIRS`).
OTHER_RECORDS = "other_records"
PROOFS = ("other_pattern", "other_build", "printed_counts", AS_PRINTED, HALF, OTHER_RECORDS)
# The proof of an entry of the `rows` section (ADR-032, amendment of 2026-12-14 by real-4,
# S2): the rows stand in the order of another sort of the layout's terms blocks, whose
# keys it gives.
OTHER_ORDER = "other_order"
ORDER_KEYS = ("sort", "by", "column")
# The class of issue #39, item 4 (ADR-032, decision 8): the reference is made by a
# method, or a release of one, that the registry has no option for. Counted apart: not
# a miss of the reader, not a difference of data.
OTHER_METHOD = "method_not_in_registry"
# Its proof, printed_counts, runs a test on a table of counts under every value of every
# option the registry lists for it: these, each with one value (tests/unit/test_csr_method
# holds them against the registry, so a new value fails until the proof runs it).
TABLE_TESTS = {"test.chisq": {"correction": ("none",)},
               "test.fisher.exact": {"alternative": ("two_sided",)}}
_COUNT = re.compile(r"\s*([0-9]+)(?![0-9.])")
# The keys of an other_build proof besides its kind; at least one is given.
BUILD_KEYS = ("analyses", "patterns", "template", "display", "pvalue")
# The keys of display.pvalue a part of an other_build may be shown with (`pvalue`, real-4).
PVALUE_KEYS = ("below", "above", "flag", "trailing_zeros", "rounding_steps")
# The display rules an other_build may show a cell by: the registry entry and what
# methods.pattern_text needs for it.
DISPLAYS = {"display.pattern": {}, "display.pattern.signed": {"zero_sign": "kept"}}
# What an other analysis may differ in besides the options its decisions set.
_NAMING = ("id", "name", "reason", "purpose")


def load_exceptions(path: Path) -> dict[str, list[dict]]:
    """The `cells` section of a kit's exceptions file: output -> entries.

    An entry: `cell` (its ID), `csr` (the CSR's text of the cell), `class`,
    `decision` (the decision record whose other alternative the CSR follows,
    for a rule_choice) and `proof`. Every problem of the shape is reported.
    """
    import yaml

    with open(path, encoding="ascii") as handle:
        data = yaml.safe_load(handle)
    sets = (data or {}).get("cells") or {}
    if not isinstance(sets, dict):
        raise CsrError(f"{path.name}: 'cells' must map an output to its entries")
    problems = []
    for output, entries in sets.items():
        if not isinstance(entries, list):
            problems.append(f"cells of {output}: expected a list of entries")
            continue
        seen = set()
        for number, entry in enumerate(entries):
            where = f"cells of {output}[{number}]"
            if not isinstance(entry, dict) or set(entry) != {"cell", "csr", "class", "decision",
                                                              "proof"}:
                problems.append(f"{where}: an entry has exactly cell, csr, class, decision and "
                                "proof")
                continue
            named = entry["decision"]
            if not (isinstance(named, str) or (isinstance(named, list) and named and all(
                    isinstance(item, str) for item in named))):
                problems.append(f"{where}: 'decision' is a record's ID or a list of them")
            if not isinstance(entry["cell"], str) or not entry["cell"].startswith(
                    f"cell:{output}/"):
                problems.append(f"{where}: 'cell' must be the ID of a cell of {output}")
            elif entry["cell"] in seen:
                problems.append(f"{where}: {entry['cell']} is listed twice")
            seen.add(entry["cell"])
            if entry["class"] not in CLASSES:
                problems.append(f"{where}: 'class' must be one of {', '.join(CLASSES)}")
            proof = entry["proof"]
            if not isinstance(proof, dict) or proof.get("kind") not in PROOFS:
                problems.append(f"{where}: 'proof' needs a 'kind' out of {', '.join(PROOFS)}")
            elif (proof["kind"] == "printed_counts") != (entry["class"] == OTHER_METHOD):
                problems.append(f"{where}: printed_counts is the proof of a {OTHER_METHOD}, "
                                "and its only one")
            elif proof["kind"] == AS_PRINTED and (proof != {"kind": AS_PRINTED}
                                                  or entry["class"] != "reference_error"):
                problems.append(f"{where}: {AS_PRINTED} proves a reference_error and takes "
                                "no key besides its kind")
            elif proof["kind"] == HALF and (proof != {"kind": HALF}
                                            or entry["class"] != "rule_choice"):
                problems.append(f"{where}: {HALF} proves a rule_choice and takes no key "
                                "besides its kind")
            elif proof["kind"] == OTHER_RECORDS:
                problems += [f"{where}: {reason}" for reason in _other_records_form(entry)]
    if problems:
        raise CsrError(f"{path.name}: " + "; ".join(problems))
    return {str(output): list(entries) for output, entries in sets.items()}


def names_of(entry: dict) -> list[str]:
    """The decision records an entry names: one ID or a list of them (real-5b)."""
    named = entry["decision"]
    return [named] if isinstance(named, str) else list(named)


def _other_records_form(entry: dict) -> list[str]:
    """What an entry with the proof other_records must be (ADR-053, decision 3)."""
    reasons = []
    if entry["class"] != "rule_choice":
        reasons.append(f"{OTHER_RECORDS} proves a rule_choice")
    if set(entry["proof"]) != {"kind", "ours_sha256"} or not re.fullmatch(
            "[0-9a-f]{64}", str(entry["proof"]["ours_sha256"])):
        reasons.append(f"{OTHER_RECORDS} names gold's text by its hash, ours_sha256, and no "
                       "other key")
    if not isinstance(entry["decision"], str):
        reasons.append(f"{OTHER_RECORDS} is for one record")
    return reasons


def _other_records(entry: dict, cell_id: str, ours: str, theirs: str,
                   rebuilt: Callable[[str], tuple[list[str], dict[str, str]]] | None
                   ) -> list[str]:
    """Why an other_records proof does not hold; nothing when it does: the table of the
    record's other records holds as a whole, and in it the cell has the CSR's text; and the
    cell of gold has the text the entry names, since that table says nothing about it."""
    reasons = _other_records_form(entry)
    if reasons:
        return reasons
    if entry["proof"]["ours_sha256"] != text_sha256(ours):
        return [f"the entry is for another text of ours (ours_sha256) than {ours!r}"]
    if rebuilt is None:
        return [f"{OTHER_RECORDS} reads the table built again, which the check was not given"]
    reasons, texts = rebuilt(entry["decision"])
    if not reasons and squeeze(texts.get(cell_id, "")) != squeeze(theirs):
        reasons = [f"in the table of the other records the cell is {texts.get(cell_id)!r}"]
    return list(reasons)


def judge(found: Comparison, entries: list[dict], planned: dict[str, tuple[str, tuple]],
          ours: dict[str, float | int | None], decisions: set[str] | dict[str, dict],
          analyses: dict[str, dict] | None = None,
          ars_methods: dict[str, dict] | None = None,
          signed: set[tuple[str, str]] | None = None,
          rebuilt: Callable[[str], tuple[list[str], dict[str, str]]] | None = None) -> None:
    """Hold every differing cell of a comparison against its one entry; record the classes.

    `planned`: cell ID -> (template, shown parts), from the plan of the grid;
    `ours`: ARD row ID -> raw value; `decisions`: the IDs of the kit's
    decision records, or the records by ID; `analyses`: the analyses of the
    event by ID; `ars_methods`: its methods by ID, which a printed_counts proof
    ties its method to; `signed`: the cells the owner or a clinical SME signed off,
    each with the CSR's text by its hash (`references.cell_signoffs`), which a
    printed_counts proof needs; `rebuilt`: for a decision record, why the table built again
    from its other records does not hold, and the text of each of its cells, which an
    other_records proof reads (`build.other_records`). With records and analyses, every
    decision an entry names must bind an analysis of the cell or its method, and an
    other_build may name other analyses. A differing cell without an entry, an entry whose proof
    does not hold, and an entry for a cell that does not differ are problems.
    """
    from specfirst.machine import methods

    by_cell = {entry["cell"]: entry for entry in entries}
    for cell_id in sorted(set(by_cell) - set(found.differing)):
        found.problems.append(f"{cell_id}: an exception for a cell that does not differ from "
                              "the CSR")
    for cell_id, (text, theirs) in sorted(found.differing.items()):
        entry = by_cell.get(cell_id)
        where = f"{cell_id}: ours {text!r}, CSR {theirs!r}"
        if entry is None:
            found.problems.append(f"{where}: a difference with no class")
            continue
        reasons = []
        if squeeze(str(entry["csr"])) != squeeze(theirs):
            reasons.append(f"the entry says the CSR prints {entry['csr']!r}")
        proof = entry["proof"]
        template, shown = planned.get(cell_id, ("", ()))
        for name in names_of(entry):
            if name not in decisions:
                reasons.append(f"no decision record {name}")
            elif isinstance(decisions, dict) and analyses is not None:
                bound = set(decisions[name].get("binds") or [])
                own = {f"ars:{item.analysis}" for item in shown} | {
                    f"ars:{analyses[item.analysis].get('methodId')}" for item in shown
                    if item.analysis in analyses}
                if not bound & own:
                    reasons.append(f"{name} binds no analysis of the cell nor its method")
        if proof["kind"] == "other_pattern":
            patterns = proof.get("patterns")
            names = {item.name for item in shown}
            if entry["class"] != "rule_choice":
                reasons.append("other_pattern proves a rule_choice")
            if not isinstance(patterns, dict) or not patterns or set(patterns) - names:
                reasons.append("'patterns' must give parts of the cell "
                               f"({', '.join(sorted(names))})")
            elif masked := _pattern_problems(patterns, shown):
                reasons += masked
            else:
                try:
                    texts = {item.name: methods.pattern_text(
                        ours.get(item.ard), patterns.get(item.name, item.pattern)) or ""
                        for item in shown}
                    other = template.format(**texts)
                except (methods.MethodError, KeyError, ValueError) as error:
                    reasons.append(f"the other patterns cannot be applied: {error}")
                else:
                    if squeeze(other) != squeeze(theirs):
                        reasons.append(f"with the other patterns the cell is {other!r}")
                    if squeeze(other) == squeeze(text):
                        reasons.append("the other patterns change nothing")
        elif proof["kind"] == "other_build":
            reasons += _other_build(entry, proof, template, shown, ours, text, theirs,
                                    decisions if isinstance(decisions, dict) else None,
                                    analyses)
        elif proof["kind"] == "printed_counts":
            reasons += _printed_counts(entry, proof, shown, found, text, theirs, ours,
                                       analyses, ars_methods, signed or set())
        elif proof["kind"] == AS_PRINTED:
            reasons += _as_printed(entry, cell_id in found.header, text, theirs)
        elif proof["kind"] == HALF:
            reasons += _half(entry, proof, template, shown, ours, text, theirs)
        elif proof["kind"] == OTHER_RECORDS:
            reasons += _other_records(entry, cell_id, text, theirs, rebuilt)
        if proof.get("kind") not in PROOFS:  # load_exceptions refuses it too
            reasons.append(f"no proof of a cell is called {proof.get('kind')}")
        if (entry["class"] == OTHER_METHOD) != (proof["kind"] == "printed_counts"):
            reasons.append(f"printed_counts is the proof of a {OTHER_METHOD}, and its only one")
        if reasons:
            found.problems.append(f"{where}: the proof does not hold: " + "; ".join(reasons))
        else:
            found.classified[cell_id] = entry["class"]
            found.proofs[cell_id] = proof["kind"]


def _as_printed(entry: dict, of_counts: bool, text: str, theirs: str) -> list[str]:
    """Why an as_printed proof does not hold (ADR-032, amendment of 2026-12-13 by real-4):
    it is for a cell of the line of counts, class reference_error, whose CSR text reads
    the same numbers, marks and words as ours in the same order (`accepted.marks_of`) and
    is the same text without blanks and the punctuation that carries no value
    (`accepted.without_neutral`). That the texts differ is the comparison's."""
    reasons = []
    if entry["class"] != "reference_error":
        reasons.append(f"{AS_PRINTED} proves a reference_error")
    if not of_counts:
        return reasons + [f"{AS_PRINTED} is the proof of a cell of the line of counts only"]
    catalogue = accepted.load()
    if accepted.marks_of(catalogue, text) != accepted.marks_of(catalogue, theirs):
        reasons.append(f"{AS_PRINTED}: the CSR's text reads other numbers, marks or words "
                       "than ours, or in another order")
    elif accepted.without_neutral(text) != accepted.without_neutral(theirs):
        reasons.append(f"{AS_PRINTED}: the texts differ by more than blanks and punctuation "
                       "that carries no value")
    return reasons


def _half(entry: dict, proof: dict, template: str, shown: tuple,
          ours: dict[str, float | int | None], text: str, theirs: str) -> list[str]:
    """Why a half_in_floating_error proof does not hold; nothing when it does (S-lab2).

    Built on real-3's proof: its other rule (`grid.other_rule_text`) and its check
    (`grid.half_problem`), which also holds the class. The CSR prints no raw value, so a
    part's value written to 12 significant digits, as the reference writes its raw values,
    stands for it, and the other rule's text for its formatted value; real-3's check then
    asks that it lie on a half at the pattern's decimals and ours within the relative 1e-9
    of R11 on the other side of it. A part of more than 12 significant digits changes under
    the other rule without a half, and fails it.
    """
    import math

    from specfirst.machine import grid, methods, results

    if proof != {"kind": HALF}:
        return [f"{HALF} takes no key besides its kind"]
    other = [item.name for item in shown if item.pvalue is not None
             or item.relative is not None or item.below is not None]
    if other or not shown:
        return ["a part shown otherwise than by display.pattern: "
                f"{', '.join(other) or 'none shown'}"]
    reasons, texts = [], {}
    for item in shown:
        value = ours.get(item.ard)
        try:
            texts[item.name] = methods.pattern_text(value, item.pattern) or ""
            if not isinstance(value, float) or not math.isfinite(value):
                continue
            again = grid.other_rule_text(value, item.pattern) or ""
        except methods.MethodError as error:
            return reasons + [f"part '{item.name}' cannot be shown: {error}"]
        if again == texts[item.name]:
            continue
        written = results.Embedded(f"{value:.12g}", 0, item.analysis, "", frozenset(), again)
        problem = grid.half_problem(written, value, item.pattern, entry["class"])
        if problem is not None:
            reasons.append(f"part '{item.name}' written to 12 significant digits: {problem}")
        texts[item.name] = again
    try:
        rebuilt = template.format(**texts)
    except (KeyError, IndexError, ValueError) as error:
        return reasons + [f"the cell cannot be built again: {error}"]
    if squeeze(rebuilt) != squeeze(theirs):
        reasons.append(f"with each value at 12 significant digits the cell is {rebuilt!r}")
    if squeeze(rebuilt) == squeeze(text):
        reasons.append("the values at 12 significant digits change nothing")
    return reasons


def _printed_counts(entry: dict, proof: dict, shown: tuple, found: Comparison, text: str,
                    theirs: str, ours: dict, analyses: dict | None,
                    ars_methods: dict | None, signed: set[tuple[str, str]]) -> list[str]:
    """Why a printed_counts proof does not hold (ADR-032, decision 8; section 4.8: before
    blaming a method, test it on the reference's own printed counts).

    The proof names a test of the registry on a table of counts (`method`) and the cells
    of the table it reads (`rows` and `columns`, as the IDs of cells write them: "r3",
    "c1"). It holds when all of these hold (review of issue #39, F1, F8 to F11):

    - the method is the registry method of the cell's own analysis (its ARS method's
      description "Method registry: <id>", binding B2);
    - the grid's count in every one of those cells is the CSR's;
    - every test of TABLE_TESTS runs on those counts (one that cannot is not ruled out);
    - the method on those counts is our raw value of the cell, to 1e-9: the counts are
      the ones the analysis reads;
    - the method on those counts, shown by the cell's pattern, is the grid's text;
    - the CSR's text is one p-value, and no test of TABLE_TESTS on those counts, nor on
      any table of two or more of their rows by two or more of their columns, is that
      value at the CSR's own decimals: neither the same method printed with fewer
      decimals, nor the other test of TABLE_TESTS, nor a test of two arms or without a
      category gives the CSR's text;
    - a line of the kit's sign-offs by the owner or a clinical SME names the cell and the
      CSR's text by its hash, the SHA-256 of the text without its blanks (`text_sha256`;
      `signed`): what the computation does not try, a person states. It does not try
      test.cmh (with strata or without, under any statistic or scores), a model, a
      printed row or column the named cells leave out, rows or arms pooled, another
      population or visit (review of issue #39, pass 3, F14).

    Each test runs once on each table: the registry lists one value for each of its
    options.
    """
    import math

    from specfirst.machine import methods

    def cells(value: object) -> bool:
        return isinstance(value, list) and len(value) >= 2 and len(set(value)) == len(
            value) and all(isinstance(item, str) for item in value)

    if set(proof) != {"kind", "method", "rows", "columns"} or proof[
            "method"] not in TABLE_TESTS or not cells(proof["rows"]) or not cells(
            proof["columns"]):
        return ["printed_counts needs 'method' (one of " + ", ".join(TABLE_TESTS)
                + "), 'rows' and 'columns': two or more of each, the cells of the counts "
                "the test reads"]
    if len(shown) != 1:
        return [f"the cell shows {len(shown)} results; printed_counts is the proof of a cell "
                "with one p-value"]
    name = proof["method"]
    reasons = []
    bound = _registry_method(shown[0].analysis, analyses, ars_methods)
    if bound != name:
        reasons.append(f"the cell's analysis {shown[0].analysis} is made by "
                       f"{bound or 'no method the registry names (B2)'}, not {name}")
    table = []
    for row in proof["rows"]:
        counts = []
        for column in proof["columns"]:
            cell_id = f"cell:{found.output}/{row}/{column}"
            if cell_id not in found.seen:
                reasons.append(f"{cell_id} is no cell of the grid compared with the CSR")
                continue
            mine, yours = (_COUNT.match(part) for part in found.seen[cell_id])
            if yours is None:
                reasons.append(f"the CSR prints no count in {cell_id}")
            elif mine is None or int(mine.group(1)) != int(yours.group(1)):
                reasons.append(f"{cell_id}: the grid's count is not the CSR's "
                               f"({found.seen[cell_id][0]!r} against "
                               f"{found.seen[cell_id][1]!r}): the inputs differ, which is no "
                               "difference of method")
            else:
                counts.append(int(yours.group(1)))
        table.append(counts)
    if reasons:
        return reasons
    tests = {"test.chisq": methods.chisq_p, "test.fisher.exact": methods.fisher_exact_p}
    values = {}
    for other, test in tests.items():
        try:
            values[other] = test(table)
        except methods.MethodError as error:
            # A test that cannot be run cannot be ruled out (review of issue #39, F9).
            return [f"{other} cannot be run on the CSR's printed counts, so the proof cannot "
                    f"rule it out: {error}"]
    if values[name] is None:  # a row or a column of zeros, once the empty ones go (F11)
        return [f"the counts of rows {', '.join(proof['rows'])} and columns "
                f"{', '.join(proof['columns'])} are no table {name} reads"]
    raw = ours.get(shown[0].ard)
    if not isinstance(raw, (int, float)) or not math.isclose(values[name], raw, rel_tol=1e-9,
                                                             abs_tol=1e-12):
        reasons.append(f"{name} on the counts of rows {', '.join(proof['rows'])} and columns "
                       f"{', '.join(proof['columns'])} gives {values[name]!r}, the cell's "
                       f"result {raw!r}: those are not the counts the analysis reads")
    made = methods.pattern_text(values[name], shown[0].pattern) or ""
    if squeeze(made) != squeeze(text):
        reasons.append(f"{name} on the CSR's own printed counts gives {made!r}, the grid "
                       f"{text!r}: the cell is not that method on those counts")
    printed = _printed_value(theirs)
    if printed is None:
        reasons.append(f"the CSR's text {theirs!r} holds no p-value: one number, with a "
                       "bound before it or not, and nothing else (F10)")
        return reasons
    # Every table of two or more of the named rows by two or more of the named columns: a
    # comparison of two arms, a category left out (review of issue #39, F8). Counted before
    # they are listed (pass 3, F16).
    many = _sub_table_count(len(table), len(table[0]))
    if many > MAX_SUB_TABLES:
        return reasons + [f"the named counts make {many} tables of two or more rows "
                          f"and columns; the proof tries at most {MAX_SUB_TABLES}"]
    for row_set, column_set in _sub_tables(len(table), len(table[0])):
        whole = len(row_set) == len(table) and len(column_set) == len(table[0])
        where = "the CSR's own printed counts" if whole else (
            f"rows {', '.join(proof['rows'][at] for at in row_set)} and columns "
            f"{', '.join(proof['columns'][at] for at in column_set)} of the CSR's own "
            "printed counts")
        part = [[table[row][column] for column in column_set] for row in row_set]
        hits = []
        for other, test in tests.items():
            try:
                value = values[other] if whole else test(part)
            except methods.MethodError as error:
                return reasons + [f"{other} cannot be run on {where}, so the proof cannot "
                                  f"rule it out: {error}"]
            if value is not None and _prints(printed, value):
                # What is shown is that a test of the registry gives the CSR's text, not
                # that the CSR was made by it: printed with few decimals, it may agree by
                # rounding alone (review of issue #39, pass 3, F16).
                hits.append(f"{other} on {where} gives {value!r}, which the CSR prints as "
                            f"{theirs!r}: a test of the registry on these counts gives the "
                            "CSR's text, so the proof cannot rule it out")
        if hits:
            return reasons + hits
    if not reasons and (entry["cell"], text_sha256(theirs)) not in signed:
        # What the computation does not try, a person states (review of issue #39, F1, pass
        # 3, F14).
        reasons.append("no sign-off of the cell by the owner or a clinical SME: the proof "
                       f"ran {' and '.join(TABLE_TESTS)} on the named counts and on every "
                       "table of two or more of their rows by two or more of their columns, "
                       "and did not try test.cmh (with strata or without), a model, a "
                       "printed row or column the named cells leave out, rows or arms "
                       "pooled, or another population or visit; a line in the sign-offs "
                       "with the cell, the class, the CSR's text by its hash (csr_sha256: "
                       "the SHA-256 of the text without its blanks, "
                       f"{text_sha256(theirs)}), the role and what was read")
    return reasons


# How many tables of the named counts printed_counts tries at most: each runs two tests.
MAX_SUB_TABLES = 256


def _sub_table_count(rows: int, columns: int) -> int:
    """How many tables `_sub_tables` lists, without listing them."""
    return (2 ** rows - 1 - rows) * (2 ** columns - 1 - columns)


def _sub_tables(rows: int, columns: int) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """The tables of two or more of the rows by two or more of the columns, by position,
    the whole table first."""
    from itertools import combinations

    row_sets = [chosen for size in range(rows, 1, -1)
                for chosen in combinations(range(rows), size)]
    column_sets = [chosen for size in range(columns, 1, -1)
                   for chosen in combinations(range(columns), size)]
    return [(row_set, column_set) for row_set in row_sets for column_set in column_sets]


_PRINTED = re.compile(r"(<|>)?(\d*\.\d+|\d+)")


def _printed_value(text: str) -> tuple[str, str] | None:
    """The value a CSR's p-value text prints, and its bound: ("", "0.013"), ("<", ".001").
    None unless the text is that and nothing else: a statistic or a mark before the value
    would be read in its place (review of issue #39, F10)."""
    found = _PRINTED.fullmatch(squeeze(text))
    return None if found is None else (found.group(1) or "", found.group(2))


def _prints(printed: tuple[str, str], value: float) -> bool:
    """Whether the CSR's text is `value` printed at the CSR's own decimals (lesson 23:
    compare with specfirst.machine.results, never by the text)."""
    from specfirst.machine import results

    bound, number = printed
    if bound == "<":
        return value < float(number)
    if bound == ">":
        return value > float(number)
    return results.state(number, value) != "differ"


def _registry_method(analysis: str, analyses: dict | None,
                     ars_methods: dict | None) -> str | None:
    """The registry method an analysis's ARS method names (binding B2), or None."""
    from specfirst.machine import ars

    method = (ars_methods or {}).get(((analyses or {}).get(analysis) or {}).get("methodId"))
    description = str((method or {}).get("description") or "")
    if not description.startswith(ars.DESCRIPTION_PREFIX):
        return None
    return description[len(ars.DESCRIPTION_PREFIX):].strip() or None


def _pattern_problems(patterns: dict, shown: tuple) -> list[str]:
    """Why the other patterns of a proof are no patterns of the cell's parts.

    An other pattern changes only the mask: the text before and after it is
    the cell's own (review of real-5b, G1); otherwise a pattern could carry the
    CSR's text itself and prove nothing.
    """
    from specfirst.machine import methods

    reasons = []
    own = {item.name: item.pattern for item in shown}
    for name, pattern in sorted(patterns.items()):
        try:
            before, _, after = methods.pattern_mask(pattern)
            mine_before, _, mine_after = methods.pattern_mask(own[name])
        except methods.MethodError as error:
            reasons.append(f"the other pattern of {name} is no pattern: {error}")
            continue
        if (before, after) != (mine_before, mine_after):
            reasons.append(f"the other pattern {pattern!r} of {name} changes more than the mask "
                           f"of {own[name]!r}")
    return reasons


def _stripped(analysis: dict, options: set[str]) -> dict:
    """An analysis without its naming and without the parameters `options` names."""
    kept = {key: value for key, value in analysis.items() if key not in _NAMING}
    code = kept.get("programmingCode")
    if isinstance(code, dict):
        kept["programmingCode"] = dict(code, parameters=[
            parameter for parameter in code.get("parameters") or []
            if parameter.get("name") not in options])
    return kept


def _literal(template: str) -> str:
    """The text of a cell template without its parts."""
    from string import Formatter

    return "".join(text for text, _, _, _ in Formatter().parse(template))


def _subsequence(short: str, long: str) -> bool:
    left = iter(long)
    return all(character in left for character in short)


def _other_build(entry: dict, proof: dict, template: str, shown: tuple,
                 ours: dict[str, float | int | None], text: str, theirs: str,
                 records: dict[str, dict] | None = None,
                 events: dict[str, dict] | None = None) -> list[str]:
    """Why an other_build proof does not hold; nothing when it does."""
    from specfirst.machine import ars, methods
    from specfirst.machine import decisions as records_module

    reasons = []
    if entry["class"] != "rule_choice":
        reasons.append("other_build proves a rule_choice")
    unknown = set(proof) - {"kind", *BUILD_KEYS}
    if unknown or not set(proof) & set(BUILD_KEYS):
        return reasons + [f"other_build takes {', '.join(BUILD_KEYS)}, at least one"]
    analyses = proof.get("analyses") or {}
    patterns = proof.get("patterns") or {}
    display = proof.get("display", "display.pattern")
    names = {item.name for item in shown}
    if not isinstance(analyses, dict) or set(analyses) - {item.analysis for item in shown}:
        reasons.append("'analyses' must map analyses of the cell to other analyses")
    if not isinstance(patterns, dict) or set(patterns) - names:
        reasons.append(f"'patterns' must give parts of the cell ({', '.join(sorted(names))})")
    else:
        reasons += _pattern_problems(patterns, shown)
    if display not in DISPLAYS:
        reasons.append(f"'display' must be a display rule of the registry: "
                       f"{', '.join(sorted(DISPLAYS))}")
    shown_by, problems = _pvalue_parts(proof.get("pvalue", {}), names)
    reasons += problems
    if "template" in proof:
        other_template = proof["template"]
        # A cell template of the layout: parts as {name}, no format spec and no conversion,
        # which could carry text of their own (review of real-5b, H1).
        try:
            other_names = set(layouts.template_names(str(other_template)))
            literal = _literal(str(other_template))
        except (layouts.LayoutError, ValueError) as error:
            return reasons + [f"the other template is no cell template: {error}"]
        if not other_names or other_names - names or not _subsequence(literal,
                                                                     _literal(template)):
            reasons.append("the other template must show parts of the cell and add no text "
                           "the cell's template has not")
    if reasons:
        return reasons
    reasons = _pvalue_text_problems(shown_by, shown, patterns)
    if reasons:
        return reasons
    # "A build with that alternative": an other analysis differs from the cell's only in
    # the options the entry's decisions set (review of real-5b, F1).
    if analyses:
        if records is None or events is None:
            return ["an other analysis is held against the event and the decision records, "
                    "which the check was not given"]
        options = {option for name in names_of(entry)
                   for option in records_module.PARAMETERS.get(name, {}).values()}
        if not options:
            return [f"{', '.join(names_of(entry))} set no option of an analysis, so no other "
                    "analysis follows their other alternative"]
        # An option whose values are columns (the model terms and strata, ars.MODEL_TERMS)
        # may not differ: a proof takes the other alternative of a record, not any other
        # columns (review of real-5b, K1; the owner's answer of 2026-11-20).
        columns = options & set(ars.MODEL_TERMS)
        free = options - columns
        for mine, other in analyses.items():
            if other not in events or mine not in events:
                return [f"no analysis {other} in the event"]
            if _stripped(events[mine], free) == _stripped(events[other], free):
                continue
            if _stripped(events[mine], options) == _stripped(events[other], options):
                return [f"{other} differs from {mine} in an option whose values are columns "
                        f"({', '.join(sorted(columns))}): an other analysis may differ only in "
                        f"the options of {', '.join(names_of(entry))} that take no columns"]
            return [f"{other} differs from {mine} in more than the options "
                    f"{', '.join(sorted(free))} of {', '.join(names_of(entry))}"]
    texts = {}
    for item in shown:
        ard = item.ard
        if item.analysis in analyses:
            head = "ard:" + item.analysis + "/"
            ard = "ard:" + str(analyses[item.analysis]) + "/" + ard[len(head):]
            if ard not in ours:
                return [f"no result {ard} of the other analysis"]
        pattern = patterns.get(item.name, item.pattern)
        try:
            if item.name in shown_by:  # display.pvalue with the keys given (real-4, S3)
                texts[item.name] = methods.pvalue_text(ours.get(ard), pattern,
                                                       **shown_by[item.name]) or ""
            else:
                texts[item.name] = methods.pattern_text(ours.get(ard), pattern,
                                                        **DISPLAYS[display]) or ""
        except (methods.MethodError, TypeError) as error:
            return [f"the other build cannot be shown: {error}"]
    try:
        other = str(proof.get("template", template)).format(**texts)
    except (KeyError, ValueError, IndexError) as error:
        return [f"the other template cannot be filled: {error}"]
    if squeeze(other) != squeeze(theirs):
        reasons.append(f"with the other build the cell is {other!r}")
    if squeeze(other) == squeeze(text):
        reasons.append("the other build changes nothing")
    return reasons


def _pvalue_parts(given: object, names: set[str]) -> tuple[dict[str, dict], list[str]]:
    """The parts an other_build shows by display.pvalue (`pvalue`: a part's name to the keys
    of display.pvalue, as a part of a layout gives them and checked as the layout checks
    them), and why the keys are not those."""
    if not isinstance(given, dict) or set(given) - names or not all(
            isinstance(keys, dict) and set(keys) <= set(PVALUE_KEYS) for keys in given.values()):
        return {}, [f"'pvalue' must give parts of the cell ({', '.join(sorted(names))}) the "
                    f"keys of display.pvalue ({', '.join(PVALUE_KEYS)})"]
    shown, problems = {}, []
    for name, keys in sorted(given.items()):
        where = f"pvalue, {name}"
        problems += [f"{where}: '{key}' is a text" for key in ("below", "above")
                     if key in keys and not isinstance(keys[key], str)]
        shown[name] = layouts.pvalue_keys(keys, where, problems)
        if isinstance(keys.get("below"), str):
            shown[name]["below"] = keys["below"]
    return shown, problems


_ONE_NUMBER = re.compile(r"[0-9]+(?:\.[0-9]+)?|\.[0-9]+")


def _pvalue_text_problems(shown_by: dict[str, dict], shown: tuple,
                          patterns: dict[str, str]) -> list[str]:
    """Why the texts the keys of display.pvalue add are not what display.pvalue means by
    them, under the part's pattern (the final review of real-4, C1; ADR-032, amendment of
    2026-12-20): a `below` is "<" before the smallest number the pattern shows (one unit of
    its last decimal, its zero before the point written or not); an `above` is ">" before
    its one number; around either stands only the pattern's own text before and after its
    mask; a flag's `text` holds no digit. The rule goes by the pattern, not by the
    operation."""
    from specfirst.machine import methods

    problems = []
    for item in shown:
        keys = shown_by.get(item.name)
        if keys is None:
            continue
        where = f"pvalue, {item.name}"
        try:
            before, mask, after = methods.pattern_mask(patterns.get(item.name, item.pattern))
        except methods.MethodError as error:
            problems.append(f"{where}: {error}")
            continue
        decimals = len(mask.partition(".")[2])
        smallest = "0." + "0" * (decimals - 1) + "1" if decimals else "1"
        cores = {smallest, smallest[1:]} if decimals else {smallest}
        below = keys.get("below")
        if below is not None and below not in {before + "<" + core + after for core in cores}:
            problems.append(f"{where}: a 'below' is '<' before the smallest number its pattern "
                            f"shows ({smallest}), with the pattern's own text around it")
        above = keys.get("above")
        if above is not None and not (
                above.startswith(before + ">") and above.endswith(after)
                and len(above) > len(before) + 1 + len(after)
                and _ONE_NUMBER.fullmatch(above[len(before) + 1:len(above) - len(after)])):
            problems.append(f"{where}: an 'above' is '>' before its one number, with the "
                            "pattern's own text around it")
        flag = keys.get("flag")  # (its number, its text), as pvalue_keys gives it
        if flag is not None and any(char.isdigit() for char in str(flag[1])):
            problems.append(f"{where}: a flag's text holds no digit")
    return problems


def _body(grid: dict) -> list[tuple[str, object]]:
    """The lines of a grid's body: ("heading", section) before a new section, ("row", row)."""
    found: list[tuple[str, object]] = []
    current = None
    for row in grid["rows"]:
        if row.get("section") == HEADER_SECTION:
            continue
        if row.get("section") != current:
            current = row.get("section")
            if current is not None:
                found.append(("heading", current))
        found.append(("row", row))
    return found


NUMBER = re.compile(r"[-+]?[0-9]+(?:[.,][0-9]+)*%?")  # a count printed in the stub
# The rule the CSR prints under a section heading (real-4, K2): three dashes or more, or
# three underscores or more, nothing else; and the kind of the pair it is read in.
RULE = re.compile(r"-{3,}|_{3,}")
RULED = "ruled"


def _woven(lines: list[str], fields: list[str | None]) -> tuple[str, ...] | None:
    """Whether the lines of the CSR's stub hold the texts of `fields` in their order, each
    broken over the lines at any place (a label that wraps): every line is the next part
    of each field in turn, and every text begins on the first line, the line of the cells
    (ADR-003, item 11: a level stands on the line of the first row under it; only a label
    too long for its column goes on below; the final review of real-4, C4). A field None
    is a cell printed in the stub, a number read whole on one line. The texts the cells
    read, or None. Blanks are not compared."""
    texts = [squeeze(line) for line in lines]
    wanted = [None if text is None else squeeze(text) for text in fields]
    failed: set[tuple] = set()

    def go(line: int, field: int, at: int, done: tuple) -> tuple[str, ...] | None:
        key = (line, field, at, done)
        if key in failed:
            return None
        text = texts[line]
        if field == len(wanted):
            if at == len(text):
                if line + 1 < len(texts):
                    found = go(line + 1, 0, 0, done)
                    if found is not None:
                        return found
                elif all(part is not None if whole is None else part == len(whole)
                         for whole, part in zip(wanted, done, strict=True)):
                    return tuple(part for whole, part in zip(wanted, done, strict=True)
                                 if whole is None)
            failed.add(key)
            return None
        whole, part = wanted[field], done[field]
        if whole is None:  # a cell: nothing of it here, or all of it
            options: list[str | None] = [None]
            if part is None:
                options += [text[at:end] for end in range(len(text), at, -1)
                            if NUMBER.fullmatch(text[at:end])]
            for option in options:
                found = (go(line, field + 1, at, done) if option is None else
                         go(line, field + 1, at + len(option),
                            (*done[:field], option, *done[field + 1:])))
                if found is not None:
                    return found
        else:
            rest = whole[part:]
            # a text that has not begun begins on the line of the cells, or not at all
            sizes = [0] if line and not part else range(len(rest), -1, -1)
            for size in sizes:
                if text.startswith(rest[:size], at):
                    found = go(line, field + 1, at + size,
                               (*done[:field], part + size, *done[field + 1:]))
                    if found is not None:
                        return found
        failed.add(key)
        return None

    return go(0, 0, 0, tuple(None if text is None else 0 for text in wanted))


def _stacked(ours: list[tuple[str, object]], mine: int, theirs: list[dict], they: int,
             stub: int) -> tuple[list, list[dict], dict[str, str]] | None:
    """The grid's lines from `mine` up to the first row with a result outside the stub
    columns, against the CSR's line `they` and as few lines without cells after it as the
    texts need (real-4, K4): each heading, each row's label and the texts of its cells in
    the stub columns, in order. Where the line `they` has no cells, it and the lines after it
    down to the first with cells, when their texts in order are exactly those (real-5; CSR
    Table 14-6.06, a label that begins above the line of its cells). The lines, and the text
    the CSR prints for each such cell."""
    above = theirs[they]["cells"] is None  # real-5: the label begins above its cells
    items = []
    for kind, item in ours[mine:]:
        items.append((kind, item))
        if kind == "row" and any(squeeze(cell["text"]) for cell in item["cells"][stub:]):
            break
    else:
        return None
    fields: list[str] = []
    cells: list[dict] = []
    for kind, item in items:
        fields.append(str(item) if kind == "heading" else item["label"])
        if kind == "row":
            for cell in item["cells"][:stub]:
                if squeeze(cell["text"]):
                    fields.append(cell)
                    cells.append(cell)
    literal = [field if isinstance(field, str) else field["text"] for field in fields]
    if above:
        end = next((number for number in range(they, len(theirs))
                    if theirs[number]["cells"] is not None), None)
        if end is None or "".join(squeeze(line["label"]) for line in theirs[they:end + 1]
                                  ) != "".join(squeeze(text) for text in literal):
            return None
        return items, theirs[they:end + 1], {cell["id"]: cell["text"] for cell in cells}
    unread = [field if isinstance(field, str) else None for field in fields]
    end = they + 1
    while True:
        texts = [line["label"] for line in theirs[they:end]]
        if _woven(texts, literal) is not None:
            return items, theirs[they:end], {cell["id"]: cell["text"] for cell in cells}
        read = _woven(texts, unread) if cells else None
        if read is not None:
            return items, theirs[they:end], {cell["id"]: text
                                             for cell, text in zip(cells, read, strict=True)}
        if end >= len(theirs) or theirs[end]["cells"] is not None:
            return None
        end += 1


def _paired(ours: list[tuple[str, object]], theirs: list[dict], stub: int = 0
            ) -> list[tuple[str, list, list[dict], dict[str, str]]]:
    """The lines of a grid's body against the CSR's, in order, up to the shorter: one to
    one ("one"); but a section heading and the first row of its section against one line of
    the CSR with cells whose label is the heading, one blank and the row's label (real-4,
    K4; "joined"); and, where neither fits, the grid's headings and heading rows above a row
    against the row's line and the lines that go on with its stub, or that begin it above
    (`_stacked`, real-4, K4, and real-5; "stacked"). A section heading on a line of its own
    and the rule the CSR prints under it, a line without cells of dashes or underscores
    alone, are one pair (real-4, K2; "ruled"). Each pair: its kind, the grid's lines, the
    CSR's lines, and the texts the CSR prints in its stub for the cells of the stub
    columns."""
    found: list[tuple[str, list, list[dict], dict[str, str]]] = []
    mine = they = 0
    while mine < len(ours) and they < len(theirs):
        line = theirs[they]
        kind, item = ours[mine]
        if kind == "heading" and line["cells"] is None and squeeze(str(item)) == squeeze(
                line["label"]) and they + 1 < len(theirs) and theirs[they + 1][
                    "cells"] is None and RULE.fullmatch(squeeze(theirs[they + 1]["label"])):
            found.append((RULED, [ours[mine]], [line, theirs[they + 1]], {}))
            mine, they = mine + 1, they + 2
            continue
        if (kind == "heading" and line["cells"] is None and squeeze(str(item)) == squeeze(
                line["label"])) or (kind == "row" and squeeze(item["label"]) == squeeze(
                line["label"])):
            found.append(("one", [ours[mine]], [line], {}))
            mine, they = mine + 1, they + 1
            continue
        if (kind == "heading" and line["cells"] is not None and mine + 1 < len(ours)
                and ours[mine + 1][0] == "row"
                and squeeze(f"{item} {ours[mine + 1][1]['label']}") == squeeze(line["label"])):
            found.append(("joined", [ours[mine], ours[mine + 1]], [line], {}))
            mine, they = mine + 2, they + 1
            continue
        stacked = _stacked(ours, mine, theirs, they, stub)
        if stacked is not None:
            items, lines, read = stacked
            found.append(("stacked", items, lines, read))
            mine, they = mine + len(items), they + len(lines)
            continue
        found.append(("one", [ours[mine]], [line], {}))
        mine, they = mine + 1, they + 1
    return found


def _stub_columns(grid: dict, reference: dict) -> int:
    """How many of the grid's first columns the CSR prints in its stub: on a page of the
    wide reader, the columns the grid has beyond the CSR's, each named in the CSR's stub
    header (the N of 14-7.01; real-4, K4). 0 otherwise."""
    extra = len(grid["columns"]) - len(reference["columns"])
    if "spanners" not in reference or extra <= 0:
        return 0
    words = (reference.get("stub") or "").split()

    def named(label: str) -> bool:
        wanted = label.split()
        return bool(wanted) and any(words[at:at + len(wanted)] == wanted
                                    for at in range(len(words)))

    return extra if all(named(column["label"]) for column in grid["columns"][:extra]) else 0


def population_of(event_sets: dict[str, dict], analyses: dict[str, dict],
                  shown: set[str]) -> str | None:
    """The population of a grid: the name of the analysis set of the analyses its cells
    show. Grid schema version 0 has no population line (ADR-032, decision 3). The names
    of two sets, joined, when the cells show analyses of two: that equals no line."""
    names = sorted({str((event_sets.get(analyses[name].get("analysisSetId")) or {}).get(
        "name") or analyses[name].get("analysisSetId") or "") for name in shown
        if name in analyses})
    return "; ".join(name for name in names if name) or None


def compare(grid: dict, reference: dict, catalogue: accepted.Catalogue | None = None,
            population: str | None = None, arms: tuple = (),
            absent: frozenset[int] = frozenset()) -> Comparison:
    """Every cell and every text of a grid against the reference grid of a CSR table
    (module docstring).

    `catalogue`: the catalogue of accepted text differences (the default version when
    none is given); `population`: the population of the grid (`population_of`); with
    None the population line is not compared, which only a caller without a reporting
    event may ask for; `arms`: the arm map of the study for the column labels; `absent`:
    the numbers of the CSR's footnotes an entry says gold has not (`absent_footnotes`),
    taken out before the others pair; every part keeps the CSR's number.
    """
    found = Comparison(grid["output_id"], reference["table"])
    found.footnotes = tuple(unconfirmed.without_stamp(grid.get("footnotes")))
    catalogue = catalogue or accepted.load()
    columns = [column["label"] for column in grid["columns"]]
    theirs_columns = [column["label"] for column in reference["columns"]]
    stub = _stub_columns(grid, reference)  # the columns printed in the stub (real-4, K4)
    if len(columns) - stub != len(theirs_columns):
        found.problems.append(f"the grid has {len(columns)} columns, the CSR "
                              f"{len(theirs_columns)}: {columns} against {theirs_columns}")
        return found

    def text(part: str, kind: str, ours: str, theirs: str) -> None:
        found.texts.append(Text(part, kind, ours, theirs, accepted.verdict(
            catalogue, kind, theirs, ours, arms)))

    # The stamp of unconfirmed decisions is the build's last footnote, not the table's: no
    # comparison reads it (ADR-030, decision 1).
    for kind, name, mine, yours in (("title", "titles", grid["titles"], reference["titles"]),
                                    ("footnote", "footnotes",
                                     found.footnotes,
                                     reference.get("footnotes") or [])):
        numbered = list(enumerate(yours, start=1))
        if kind == "footnote" and absent:
            found.absent = {f"{kind} {number}": theirs for number, theirs in numbered
                            if number in absent}
            numbered = [item for item in numbered if item[0] not in absent]
        if len(mine) != len(numbered):
            found.problems.append(f"the grid has {len(mine)} {name}, the CSR {len(numbered)}"
                                  + (f" besides {len(found.absent)} it has alone"
                                     if kind == "footnote" and found.absent else ""))
        for ours, (number, theirs) in zip(mine, numbered, strict=False):
            text(f"{kind} {number}", kind, ours, theirs)
    for number, (ours, theirs) in enumerate(zip(columns[stub:], theirs_columns, strict=True),
                                            start=1):
        text(f"column {number}", "column", ours, theirs)
    counted: dict[int, str] = {}  # column index -> the count its spanner prints (real-4, K8)
    if "spanners" in reference:  # a grid of the wide reader (format 2)
        over_ours = [column.get("spanner") for column in grid["columns"][stub:]]
        covered: set[int] = set()
        for number, spanner in enumerate(reference["spanners"], start=1):
            first, last = spanner["columns"]
            covered |= set(range(first - 1, last))
            over = set(over_ours[first - 1:last])
            if len(over) != 1 or None in over:
                found.problems.append(
                    f"spanner {number}: the CSR's spans the columns {first} to {last}, where the "
                    f"grid has the spanners {sorted(str(name) for name in over)}")
            else:
                label = spanner["label"]
                if label is None and spanner.get("rule"):  # its words in its rule (real-4, K1)
                    label = spanner["rule"].strip("-").strip()
                text(f"spanner {number}", "column", str(next(iter(over))), label)
            if spanner.get("count") is not None:
                if reference["columns"][first - 1]["count"] is not None:
                    found.problems.append(
                        f"spanner {number}: the CSR prints a count in the spanner and under its "
                        "first column; the grid has one line of counts")
                counted[first - 1] = spanner["count"]
        found.problems += [f"column {index + 1}: the grid has the spanner {name!r}, the CSR none"
                           for index, name in enumerate(over_ours)
                           if name is not None and index not in covered]
    printed = reference.get("population")
    if population is not None:  # None: the caller has no population to compare
        if printed is None:
            found.problems.append(f"the grid's analyses are on {population!r}, the CSR "
                                  "prints no population line")
        else:
            text("population", "population", population, printed)

    def cell(ours: dict, theirs: str | None) -> None:
        found.cells += 1
        found.seen[ours["id"]] = (ours["text"], theirs or "")
        if theirs is not None:
            found.printed += 1
        if squeeze(ours["text"]) == squeeze(theirs or ""):
            found.equal += 1
        else:
            found.differing[ours["id"]] = (ours["text"], theirs or "")

    header = [row for row in grid["rows"] if row.get("section") == HEADER_SECTION]
    if len(header) != 1:
        found.problems.append(f"the grid has {len(header)} header rows; the CSR has one line "
                              "of counts under the column labels")
    else:
        if squeeze(header[0].get("label") or "") != squeeze(reference.get("stub") or ""):
            found.problems.append(f"the header of the row labels is {header[0].get('label')!r}, "
                                  f"the CSR's {reference.get('stub')!r}")
        for ours in header[0]["cells"][:stub]:  # no count under a column of the stub
            found.header.add(ours["id"])
            cell(ours, None)
        for index, (ours, column) in enumerate(zip(header[0]["cells"][stub:],
                                                   reference["columns"], strict=True)):
            found.header.add(ours["id"])
            cell(ours, column["count"] if column["count"] is not None else counted.get(index))
    ours_lines = _body(grid)
    theirs_lines = reference["lines"]
    pairs = _paired(ours_lines, theirs_lines, stub)
    found.joined = sum(1 for mode, _, _, _ in pairs if mode == "joined")
    found.stacked = sum(len(items) - 1 for mode, items, _, _ in pairs if mode == "stacked")
    found.continued = sum(len(lines) - 1 for mode, _, lines, _ in pairs if mode != RULED)
    found.rules = sum(1 for mode, _, _, _ in pairs if mode == RULED)
    mine = len(ours_lines) - found.joined - found.stacked
    if mine != len(theirs_lines) - found.continued - found.rules:
        found.problems.append(f"the grid has {mine} lines under the header, the CSR "
                              f"{len(theirs_lines) - found.continued - found.rules}")
    for number, (mode, items, lines, read) in enumerate(pairs, start=1):
        where = f"line {number}"
        kind, item = items[-1]
        # the line with the cells: the first, but where a label begins above it (real-5)
        line = next((given for given in lines if given["cells"] is not None), lines[0])
        if kind == "heading":
            if line["cells"] is not None or squeeze(str(item)) != squeeze(line["label"]):
                found.problems.append(f"{where}: the grid has the heading {item!r}, the CSR "
                                      f"{line['label']!r} with cells {line['cells']}")
            continue
        if mode == "one" and squeeze(item["label"]) != squeeze(line["label"]):
            found.problems.append(f"{where}: the grid has the row {item['label']!r}, the CSR "
                                  f"{line['label']!r}")
            continue
        if line["cells"] is None:
            if mode == "one" and not any(squeeze(ours["text"]) for ours in item["cells"]):
                # a heading row on a line of its own, without cells (real-4, K2: 14-6.01)
                for ours in item["cells"]:
                    cell(ours, None)
                continue
            found.problems.append(f"{where}: the CSR's {line['label']!r} is a heading, the "
                                  "grid's a row")
            continue
        for row_kind, row in items:  # a heading row's cells: in the stub or empty (K4)
            if row_kind != "row":
                continue
            for ours in row["cells"][:stub]:
                cell(ours, read.get(ours["id"]))
            if row is item:
                for ours, theirs in zip(row["cells"][stub:], line["cells"], strict=True):
                    cell(ours, theirs)
            else:
                for ours in row["cells"][stub:]:
                    cell(ours, None)
    return found


# ---- the classified differences of texts (ADR-032, decision 3) -------------------------

# Two proof kinds. cells_reproduced (class reference_error): a footnote of the CSR names
# another method than the decision record the entry names, and every cell of the analyses
# that record binds equals the CSR's, or differs from it by its display only. The CSR's
# own numbers then are those of gold's method, and its footnote says otherwise.
# quoted (class rule_choice, a custom decision of the kit; real-4, S4, ruled by the base
# session on 2026-12-14): neither footnote holds a fact (QUOTED_FACTS) and they differ in
# their words alone, or by relation words one of them has and the other lacks (S5), and
# ours, without its marker and its blanks, stands on the page of a document of the kit the
# proof names (`doc`, `page`), read by poppler from the build's file at the kit's pin, both
# folded as the catalogue folds a PDF's quotes and dashes. A footnote with a fact keeps
# the catalogue's rules.
# display_flag (class rule_choice; real-4, S6, ruled by the base session on 2026-12-14):
# the CSR's footnote without its last sentence is ours under the catalogue, and that
# sentence states a flag of display.pvalue that a cell entry of the output gives, of the
# same decision and with a proof that holds: no fact but one number, the flag's `below`,
# with a relation of below before it (FLAG_RELATIONS), and the flag's text or, for one
# character, its name in the Unicode standard ("asterisk").
# A footnote whose flag marks nothing on its page (real-4, S7, approved by the base session
# on 2026-12-15): with no such cell entry of the output, display_flag holds when the
# entry's decision binds the output, a cell entry of another output of the kit, of the
# same decision, gives the flag in an other_build proof, every p-value of the output that
# the decision binds, under a part the flag is given to, is at or above the flag's number
# (the number itself, as display.pvalue's statement 6 compares it by its statement 4), every
# such cell equals ours with no cell entry, no cell the CSR prints carries the flag's text,
# and the sentence holds as above (`_Unmarked`).
# in_no_document (ADR-053, decision 5): a footnote, or one sentence of one, that the CSR
# prints and gold does not, since no document of the kit states it (`nodocument`).
IN_NO_DOCUMENT = "in_no_document"
TEXT_PROOFS = ("cells_reproduced", "quoted", "display_flag", IN_NO_DOCUMENT)
# The words of ours a title of the CSR's may shorten under the proof `quoted` (ADR-053,
# decision 4): abbreviation -> word, a closed table. A rule for a shortening would take
# "mean" for "median"; another abbreviation is a line here.
SHORTENED = {"wk": "week"}
# What states a flag's relation to its number: the value is flagged below it
# (display.pvalue, statement 6), so a word of the catalogue's relation_words that says so,
# or the sign.
FLAG_RELATIONS = ("less", "below", "under", "lower", "smaller", "fewer", "<")
# The facts of a footnote (`accepted.facts`) a quoted proof finds in neither: the marker,
# the marks and the negations are no facts, and the verdict holds them equal.
QUOTED_FACTS = ("analysis_set", "method", "arm", "dose", "n", "number")


def text_sha256(text: str) -> str:
    """The SHA-256 of a text without its blanks: how an entry names the CSR's text of a
    part without holding it (rule 4: the CSR's footnotes are not copied into git)."""
    from specfirst.machine.canonical import sha256_bytes

    return sha256_bytes(squeeze(text).encode("utf-8"))


def load_row_exceptions(path: Path) -> dict[str, dict]:
    """The `rows` section of a kit's exceptions file: output -> its one entry (ADR-032,
    amendment of 2026-12-14 by real-4, S2).

    An entry: `class` (rule_choice), `decision` (the record whose other alternative the
    CSR's order follows, or a list of them) and `proof`, of the kind other_order with the
    keys of a terms block's sort (`sort`, `by`, `column`). Every problem of the shape is
    reported.
    """
    import yaml

    with open(path, encoding="ascii") as handle:
        data = yaml.safe_load(handle)
    sets = (data or {}).get("rows") or {}
    if not isinstance(sets, dict):
        raise CsrError(f"{path.name}: 'rows' must map an output to its entry")
    problems = []
    for output, entry in sets.items():
        where = f"rows of {output}"
        if not isinstance(entry, dict) or set(entry) != {"class", "decision", "proof"}:
            problems.append(f"{where}: an entry has exactly class, decision and proof")
            continue
        named = entry["decision"]
        if not (isinstance(named, str) or (isinstance(named, list) and named and all(
                isinstance(item, str) for item in named))):
            problems.append(f"{where}: 'decision' is a record's ID or a list of them")
        if entry["class"] != "rule_choice":
            problems.append(f"{where}: {OTHER_ORDER} proves a rule_choice")
        proof = entry["proof"]
        if (not isinstance(proof, dict) or proof.get("kind") != OTHER_ORDER
                or not set(proof) - {"kind"} or set(proof) - {"kind", *ORDER_KEYS}):
            problems.append(f"{where}: 'proof' is of the kind {OTHER_ORDER} with the keys of a "
                            f"terms block's sort ({', '.join(ORDER_KEYS)})")
    if problems:
        raise CsrError(f"{path.name}: " + "; ".join(problems))
    return {str(output): dict(entry) for output, entry in sets.items()}


def load_text_exceptions(path: Path) -> dict[str, list[dict]]:
    """The `texts` section of a kit's exceptions file: output -> entries.

    An entry: `part` (the text of the output: "footnote 1", "title 2", "column
    3", "population"), `csr_sha256` and `ours_sha256` (the SHA-256 of the CSR's
    text of the part and of ours, without blanks: the entry is for that pair of
    texts and no other; review of issue #43, F1), `class`, `decision` and
    `proof`: a `kind` of TEXT_PROOFS, and for `quoted` the `doc` (the ID of a document
    of the kit) and the `page` (its number, from 1). An `in_no_document` for a whole
    footnote has no `ours_sha256`: gold has no such text; for one sentence of a footnote
    the proof has `sentence`, its number from 1. Every problem of the shape is reported.
    """
    import yaml

    with open(path, encoding="ascii") as handle:
        data = yaml.safe_load(handle)
    sets = (data or {}).get("texts") or {}
    if not isinstance(sets, dict):
        raise CsrError(f"{path.name}: 'texts' must map an output to its entries")
    problems = []
    for output, entries in sets.items():
        if not isinstance(entries, list):
            problems.append(f"texts of {output}: expected a list of entries")
            continue
        seen = set()
        for number, entry in enumerate(entries):
            where = f"texts of {output}[{number}]"
            alone = isinstance(entry, dict) and entry.get("proof") == {"kind": IN_NO_DOCUMENT}
            if alone and "ours_sha256" in entry:
                problems.append(f"{where}: {IN_NO_DOCUMENT} for a whole footnote has no "
                                "ours_sha256: gold has no such text")
                continue
            if not isinstance(entry, dict) or set(entry) != {
                    "part", "csr_sha256", "class", "decision", "proof",
                    *(() if alone else ("ours_sha256",))}:
                problems.append(f"{where}: an entry has exactly part, csr_sha256, ours_sha256, "
                                "class, decision and proof")
                continue
            if not isinstance(entry["part"], str) or not re.fullmatch(
                    r"population|(title|column|footnote) [1-9][0-9]*", entry["part"]):
                problems.append(f"{where}: 'part' is population, or title, column or footnote "
                                "with its number")
            elif entry["part"] in seen:
                problems.append(f"{where}: {entry['part']} is listed twice")
            seen.add(entry["part"])
            for key in ("csr_sha256", *(() if alone else ("ours_sha256",))):
                if not isinstance(entry[key], str) or not re.fullmatch(r"[0-9a-f]{64}",
                                                                       entry[key]):
                    problems.append(f"{where}: '{key}' is a SHA-256, 64 lower-case hex digits")
            if not isinstance(entry["decision"], str) or not entry["decision"]:
                problems.append(f"{where}: 'decision' is a record's ID")
            if entry["class"] not in CLASSES:
                problems.append(f"{where}: 'class' must be one of {', '.join(CLASSES)}")
            proof = entry["proof"]
            if isinstance(proof, dict) and proof.get("kind") == "quoted":
                if set(proof) != {"kind", "doc", "page"} or not isinstance(
                        proof["doc"], str) or not proof["doc"] or isinstance(
                        proof["page"], bool) or not isinstance(proof["page"], int) or \
                        proof["page"] < 1:
                    problems.append(f"{where}: a 'quoted' proof is kind, doc and page: the ID "
                                    "of a document of the kit and the number of a page of it")
            elif isinstance(proof, dict) and proof.get("kind") == IN_NO_DOCUMENT:
                if not str(entry["part"]).startswith("footnote "):
                    problems.append(f"{where}: {IN_NO_DOCUMENT} is the proof for a footnote")
                if not alone and (set(proof) != {"kind", "sentence"} or isinstance(
                        proof["sentence"], bool) or not isinstance(proof["sentence"], int)
                        or proof["sentence"] < 1):
                    problems.append(f"{where}: {IN_NO_DOCUMENT} takes 'sentence', the number of "
                                    "one sentence from 1, or no key besides its kind")
            elif not isinstance(proof, dict) or proof != {"kind": proof.get("kind")} or \
                    proof["kind"] not in TEXT_PROOFS:
                problems.append(f"{where}: 'proof' is a 'kind' out of {', '.join(TEXT_PROOFS)}")
    if problems:
        raise CsrError(f"{path.name}: " + "; ".join(problems))
    return {str(output): list(entries) for output, entries in sets.items()}


def _display_only(entry: dict | None) -> bool:
    """Whether the proof of a cell's entry changes its display only: other patterns, another
    template, another display rule, and no other analysis."""
    if entry is None:
        return False
    proof = entry["proof"]
    return proof["kind"] == "other_pattern" or (
        proof["kind"] == "other_build" and not proof.get("analyses"))


# The relation words one quoted footnote may have and the other lack (the final review of
# real-4, C3; ADR-032, amendment of 2026-12-20): the words the pilot's quoted footnotes
# need, none of which states a sign, a direction or a comparison there. "within" is the
# one word of footnote 5 of Out14-5-01 and of Out14-5-02, where it states membership. The
# list is the proof's own, since accepted@1 is frozen; a kit that needs another adds it
# with an ADR.
S5_RELATION_WORDS = ("within",)


def _relation_words_apart(catalogue: accepted.Catalogue, text: Text) -> bool:
    """Whether the marks of two footnotes differ only by relation words that one footnote
    has and the other lacks (real-4, S5), each of S5's own list (S5_RELATION_WORDS, the
    final review, C3): the marks of one, in their order, are those of the other without
    them. A relation word in the place of another is another claim, and a word of a number
    or a sign is no relation word. A quoted proof also finds no number in either footnote,
    so no such word relates one. Asked only when the verdict names the marks as
    differing."""
    one, other = sorted((accepted.marks_of(catalogue, accepted.footnote_body(words))
                         for words in (text.theirs, text.ours)), key=len)
    extra, at = [], 0
    for mark in other:
        if at < len(one) and one[at] == mark:
            at += 1
        else:
            extra.append(mark)
    return at == len(one) and all(mark in catalogue.relation_words
                                  and mark in S5_RELATION_WORDS for mark in extra)


def _quoted(entry: dict, text: Text, catalogue: accepted.Catalogue | None,
            pages: Callable[[str, int], str] | None) -> list[str]:
    """Why a quoted proof does not hold for a text that differs ([] when it holds): the
    entry is a rule_choice of a custom decision; the text is a footnote; the two differ in
    their words alone and neither holds a fact; ours, without its marker and its blanks,
    stands on the page the proof names. Or the text is a title, no fact of the verdict
    differs, and the two have the same words and signs in the same order but for an
    abbreviation of SHORTENED in the CSR's (ADR-053, decision 4). The reasons name the
    part, never its words."""
    proof, reasons = entry["proof"], []
    if entry["class"] != "rule_choice":
        reasons.append("quoted proves a rule_choice")
    if not entry["decision"].startswith("custom:"):
        reasons.append("quoted cites a custom decision of the kit, that gold's footnotes "
                       "follow its documents")
    if text.kind not in ("footnote", "title"):
        return reasons + ["quoted is the proof for a footnote or a title"]
    if text.kind == "title":
        if text.verdict.facts:
            return reasons + ["the titles differ in " + ", ".join(text.verdict.facts)]
        # Each word and each sign, blanks and case aside: a sign may carry the title's sense
        # (the review of real-5, F5).
        theirs, ours = (re.findall(r"[^\W_]+|[^\w\s]|_", accepted.typeset_folded(words).casefold())
                        for words in (text.theirs, text.ours))
        if len(theirs) != len(ours) or any(
                word != own and SHORTENED.get(word) != own
                for word, own in zip(theirs, ours, strict=True)):
            return reasons + ["the titles do not have the same words and signs, an "
                              "abbreviation of the proof's table read as its word"]
        return reasons + _stands_on_page(proof, text, pages)
    catalogue = catalogue or accepted.load()
    differing = [fact for fact in text.verdict.facts
                 if fact != "mark" or not _relation_words_apart(catalogue, text)]
    if differing:
        return reasons + [f"the footnotes differ in {', '.join(differing)}, which keeps the "
                          "catalogue's rules: quoted is the proof for footnotes that differ "
                          "in their words alone"]
    held = [key for key in QUOTED_FACTS if any(
        accepted.facts(catalogue, "footnote", words)[key] for words in (text.theirs, text.ours))]
    if held:
        return reasons + ["a footnote that holds a fact keeps the catalogue's rules ("
                          + ", ".join(held) + ")"]
    return reasons + _stands_on_page(proof, text, pages)


def _stands_on_page(proof: dict, text: Text, pages: Callable[[str, int], str] | None
                    ) -> list[str]:
    """Why our text, a footnote without its marker, does not stand on the page a quoted
    proof names, blanks aside; nothing when it does."""
    if pages is None:
        return ["the proof reads a page of a document of the kit, which the check "
                "was not given"]
    try:
        page = pages(proof["doc"], proof["page"])
    except CsrError as error:
        return [str(error)]
    ours = accepted.footnote_body(text.ours) if text.kind == "footnote" else text.ours
    words = squeeze(accepted.typeset_folded(ours))
    if not words:
        return [f"our {text.kind} holds no words besides its marker"]
    if words not in squeeze(accepted.typeset_folded(page)):
        return [f"our {text.kind} does not stand on page {proof['page']} of {proof['doc']}"]
    return []


def absent_footnotes(entries: list[dict]) -> frozenset[int]:
    """The numbers of the CSR's footnotes that the entries of an output's texts say gold has
    not: those of an in_no_document proof for a whole footnote."""
    return frozenset(int(entry["part"].split()[1]) for entry in entries
                     if entry["proof"] == {"kind": IN_NO_DOCUMENT})


def _in_no_document(entry: dict, theirs: str, ours: list[str],
                    catalogue: accepted.Catalogue | None,
                    documents: Callable[[], dict[str, list[str]]] | None) -> list[str]:
    """Why an in_no_document proof does not hold; nothing when it does (ADR-053, decision
    5): the CSR's footnote, or its sentence of the proof's number, stands in no document of
    the kit. `ours`: gold's footnote of the part, for a sentence; every footnote of gold,
    for a whole footnote. The reasons name the part and the document, never the words."""
    catalogue = catalogue or accepted.load()
    reasons, searched = [], accepted.footnote_body(theirs)
    if entry["class"] != "rule_choice":
        reasons.append(f"{IN_NO_DOCUMENT} proves a rule_choice")
    if not entry["decision"].startswith("custom:"):
        reasons.append(f"{IN_NO_DOCUMENT} cites a custom decision of the kit, that gold's "
                       "footnotes follow its documents")
    number = entry["proof"].get("sentence")
    if number is None:
        if any(accepted.verdict(catalogue, "footnote", theirs, text).status != accepted.DIFFERS
               for text in ours):
            return reasons + ["gold prints it"]
    else:
        sentences = re.split(r"(?<=[.!?])\s+", theirs.strip())
        if len(sentences) < 2:
            return reasons + ["the CSR's footnote has no sentence besides the one"]
        if number > len(sentences):
            return reasons + [f"the CSR's footnote has no sentence {number}"]
        rest = " ".join(sentences[:number - 1] + sentences[number:])
        searched = accepted.footnote_body(sentences[number - 1])
        if any(accepted.verdict(catalogue, "footnote", rest, text).status == accepted.DIFFERS
               for text in ours):
            return reasons + ["the CSR's footnote without the sentence is not ours"]
    if documents is None:
        return reasons + ["the proof reads the documents of the kit, which the check was not "
                          "given"]
    try:
        stating, unread = nodocument.stating(searched, documents())
    except CsrError as error:
        return reasons + [str(error)]
    if stating:
        reasons.append(f"{', '.join(stating)} states it: {nodocument.WORDS_IN_A_ROW} words in "
                       "a row, or the whole text, stand there")
    return reasons + unread


def _names(sentence: str, char: str) -> bool:
    """Whether a sentence names a character by its name in the Unicode standard
    (`unicodedata`), in whole words, case folded, and not as a part of the name of another
    character: "double dagger" does not name the dagger (real-4, S6)."""
    name = unicodedata.name(char, "").casefold().split()
    words = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", sentence.casefold())
    for at in range(len(words) - len(name) + 1 if name else 0):
        end = at + len(name)
        if words[at:end] == name and not any(
                _is_name(words[start:stop]) for start in range(at + 1)
                for stop in range(end, len(words) + 1) if (start, stop) != (at, end)):
            return True
    return False


def _is_name(words: list[str]) -> bool:
    """Whether words are the name of a character in the Unicode standard."""
    try:
        unicodedata.lookup(" ".join(words).upper())
    except KeyError:
        return False
    return True


@dataclass(frozen=True)
class _Unmarked:
    """What S7 holds a footnote against: the comparison of the output, the plan of its
    grid, the decision records and analyses, the ARD's raw values and the cell entries of
    every output of the kit (None where the check gave none)."""

    found: Comparison
    planned: dict[str, tuple[str, tuple]]
    decisions: set[str] | dict[str, dict]
    analyses: dict[str, dict] | None
    values: dict[str, float | int | None] | None
    kit_cells: dict[str, list[dict]] | None
    by_cell: dict[str, dict]

    def flags(self, name: str) -> tuple[list[tuple[str, dict]], list[str]]:
        """The flags (each with the name of the part it is given to) that cell entries of
        the kit's other outputs give for the decision `name`, and why S7 does not hold: its
        points 1, 2 and 5 but the flag's text, which need no flag's number."""
        if (not isinstance(self.decisions, dict) or self.analyses is None
                or self.values is None or self.kit_cells is None):
            return [], ["it is held against the event, the decision records, the results "
                        "and the cell entries of the kit, which the check was not given"]
        reasons = []
        if f"ars:{self.found.output}" not in set(self.decisions[name].get("binds") or []):
            reasons.append(f"{name} does not bind the output {self.found.output}")
        flags = [(part, keys["flag"]) for output, cells in sorted(self.kit_cells.items())
                 if output != self.found.output for cell in cells
                 if cell["decision"] == name and cell["proof"]["kind"] == "other_build"
                 and isinstance(cell["proof"].get("pvalue"), dict)
                 for part, keys in sorted(cell["proof"]["pvalue"].items())
                 if isinstance(keys, dict) and isinstance(keys.get("flag"), dict)]
        if not flags:
            reasons.append(f"no cell entry of another output of the kit cites {name} with a "
                           "flag of display.pvalue")
        for cell_id in sorted(self.bound(name, {part for part, _ in flags})):
            if cell_id in self.by_cell:
                reasons.append(f"{cell_id}: a cell entry stands over a p-value the decision "
                               "binds")
            elif cell_id in self.found.differing:
                reasons.append(f"{cell_id}: a p-value the decision binds differs from the CSR")
        return flags, reasons

    def fires(self, cell: dict, part: str, flag: dict) -> bool:
        """Whether a cell entry's flag fires in its own cell (the final review of real-4,
        C6): the part's number, of the proof's other analysis where it names one, is below
        the flag's number, and the CSR prints the cell with the flag's text at its end."""
        cell_id = cell["cell"]
        if self.values is None or cell_id not in self.found.seen or cell_id not in self.planned:
            return False
        mark = flag.get("text")
        if not isinstance(mark, str) or not mark or not self.found.seen[cell_id][1].rstrip(
                ).endswith(mark):
            return False
        others = cell["proof"].get("analyses") or {}
        numbers = []
        for item in self.planned[cell_id][1]:
            if item.name != part:
                continue
            ard = item.ard
            if item.analysis in others:
                head = "ard:" + item.analysis + "/"
                ard = "ard:" + str(others[item.analysis]) + "/" + ard[len(head):]
            numbers.append(self.values.get(ard))
        try:
            return bool(numbers) and all(
                isinstance(number, (int, float)) and not isinstance(number, bool)
                and float(number) < float(flag["below"]) for number in numbers)
        except (TypeError, ValueError):
            return False

    def bound(self, name: str, parts: set[str]) -> dict[str, list]:
        """The cells of the grid with parts of these names that the decision record binds
        (an analysis of the record or its method), each with those parts."""
        binds = set(self.decisions[name].get("binds") or [])
        found = {}
        for cell_id, (_, shown) in self.planned.items():
            items = [item for item in shown if item.name in parts and (
                f"ars:{item.analysis}" in binds or (item.analysis in self.analyses and (
                    f"ars:{self.analyses[item.analysis].get('methodId')}" in binds)))]
            if items:
                found[cell_id] = items
        return found

    def marks(self, name: str, flags: list[tuple[str, dict]]) -> list[str]:
        """Why the flags mark something on the page (S7, points 3 and 5): a p-value of a
        part a flag is given to below its number, the number itself compared (statement 6
        of display.pvalue by its statement 4, never the shown text), or a cell the CSR
        prints with a flag's text."""
        reasons = []
        parts = sorted({part for part, _ in flags})
        tested = self.bound(name, set(parts))
        if not tested:
            return [f"no p-value of the output that {name} binds is shown by a part the flag "
                    f"is given to ({', '.join(parts)})"]
        numbers = 0
        for cell_id, items in sorted(tested.items()):
            for item in items:
                value = self.values.get(item.ard)
                if value is None or isinstance(value, str):
                    continue
                numbers += 1
                below = [flag["below"] for part, flag in flags
                         if part == item.name and float(value) < float(flag["below"])]
                if below:
                    reasons.append(f"{cell_id}: its p-value is below the flag's number "
                                   f"{below[0]}, so the flag marks it")
        if not numbers:
            reasons.append(f"no p-value of the output that {name} binds has a number")
        texts = sorted({flag["text"] for _, flag in flags})
        reasons += [f"{cell_id}: the CSR prints the flag's text in a cell"
                    for cell_id, (_, theirs) in sorted(self.found.seen.items())
                    if any(mark in theirs for mark in texts)]
        return reasons


def _display_flag(entry: dict, text: Text, catalogue: accepted.Catalogue | None,
                  cell_entries: list[dict], classified: dict[str, str],
                  unmarked: _Unmarked | None = None) -> list[str]:
    """Why a display_flag proof does not hold for a footnote that differs ([] when it
    holds; TEXT_PROOFS): S6's way, by the cell entries of the output whose flag fires in its
    own cell, or with no cell entry of the output that gives the decision a flag at all,
    S7's (`unmarked`). The reasons name the part, never its words (rule 4)."""
    reasons = []
    if entry["class"] != "rule_choice":
        reasons.append("display_flag proves a rule_choice")
    if text.kind != "footnote":
        return reasons + ["display_flag is the proof for a footnote"]
    catalogue = catalogue or accepted.load()
    sentences = re.split(r"(?<=[.!?])\s+", text.theirs.strip())
    if len(sentences) < 2:
        return reasons + ["the CSR's footnote has no sentence after ours"]
    last = sentences[-1]
    if accepted.verdict(catalogue, "footnote", " ".join(sentences[:-1]),
                        text.ours).status == accepted.DIFFERS:
        return reasons + ["the CSR's footnote without its last sentence is not ours"]
    # the sentence read as the body of a footnote of its own: a mark that begins it is
    # its own, not a footnote's marker
    found = accepted.facts(catalogue, "footnote", "Note: " + last)
    held = [key for key in QUOTED_FACTS if key != "number" and found[key]]
    if held:
        return reasons + ["the CSR's last sentence holds a fact besides its number ("
                          + ", ".join(held) + ")"]
    if len(found["number"]) != 1:
        return reasons + [f"a flag's sentence holds one number, not {len(found['number'])}"]
    # a negation states another flag, or none, by either way (the final review, C2)
    if found["negation"]:
        return reasons + ["the CSR's last sentence holds a negation"]
    # S6's way counts only a cell entry whose flag fires in its own cell (the final review,
    # C6); otherwise S7's way, with all its points
    named = [(part, keys["flag"]) for cell in cell_entries
             if cell["decision"] == entry["decision"] and cell["cell"] in classified
             and cell["proof"]["kind"] == "other_build"
             and isinstance(cell["proof"].get("pvalue"), dict)
             for part, keys in cell["proof"]["pvalue"].items()
             if isinstance(keys, dict) and isinstance(keys.get("flag"), dict)
             and unmarked is not None and unmarked.fires(cell, part, keys["flag"])]
    other = False
    given = (f"no cell entry of the output cites {entry['decision']} with a flag of "
             "display.pvalue that fires in its own cell, in a proof that holds")
    # a flag of the output's own that fires nowhere bars S7's way too (the final review,
    # C2-1): S7 is for an output whose cell entries give the decision no flag
    barred = sorted({cell["cell"] for cell in cell_entries
                     if cell["decision"] == entry["decision"]
                     and cell["proof"]["kind"] == "other_build"
                     and isinstance(cell["proof"].get("pvalue"), dict)
                     and any(isinstance(keys, dict) and isinstance(keys.get("flag"), dict)
                             for keys in cell["proof"]["pvalue"].values())})
    if not named and barred:
        return reasons + [given + ", and a flag of the output's own that fires nowhere bars "
                          "S7's way too: " + ", ".join(barred)]
    if not named:
        why = ["the check gave no results"] if unmarked is None else []
        if unmarked is not None:
            named, why = unmarked.flags(entry["decision"])
        if why:
            return reasons + [given + ", and a flag that marks nothing on its page (S7) does "
                              "not hold: " + "; ".join(why)]
        other = True
    flags = [flag for _, flag in named]
    marks = [mark for mark in found["mark"] if mark not in {flag["text"] for flag in flags}]
    try:
        value = float(marks[1]) if len(marks) == 2 and marks[0] in FLAG_RELATIONS else None
    except ValueError:
        value = None
    if value is None:
        return reasons + ["the CSR's last sentence states no relation of below before its "
                          "number and nothing else"]
    flags = [flag for flag in flags if float(flag["below"]) == value]
    if not flags:
        return reasons + ["the number of the CSR's last sentence is no flag of a cell entry "
                          "(its `below`)"]
    if not any(flag["text"] in last or (len(flag["text"]) == 1 and _names(last, flag["text"]))
               for flag in flags):
        reasons.append("the CSR's last sentence names no flag's text (the text, or the "
                       "name of its one character)")
    if other and not reasons:
        why = unmarked.marks(entry["decision"], [(part, flag) for part, flag in named
                                                 if flag in flags])
        if why:
            reasons.append(given + ", and a flag that marks nothing on its page (S7) does "
                           "not hold: " + "; ".join(why))
    return reasons


def judge_texts(found: Comparison, entries: list[dict], planned: dict[str, tuple[str, tuple]],
                cell_entries: list[dict], decisions: set[str] | dict[str, dict],
                analyses: dict[str, dict] | None = None,
                catalogue: accepted.Catalogue | None = None,
                pages: Callable[[str, int], str] | None = None,
                values: dict[str, float | int | None] | None = None,
                kit_cells: dict[str, list[dict]] | None = None,
                documents: Callable[[], dict[str, list[str]]] | None = None) -> None:
    """Hold every text of a comparison that differs against its one entry; record the classes.

    Call it after `judge`: a proof reads which cells are classified. `planned`,
    `decisions` and `analyses` as for `judge`; `cell_entries`: the entries of the
    output's cells; `catalogue` as for `compare`; `pages`: the text of a page of a
    document of the kit by its ID and number, which a quoted proof reads (it raises a
    CsrError for a document or a page it cannot give; `build.document_pages`);
    `values`: ARD row ID -> raw value, which a display_flag proof reads by both ways (S6
    counts a flag only where it fires in its own cell: without values, none does), and
    `kit_cells`: output -> the entries of its cells, for every output of the kit, which a
    display_flag proof of S7 reads; `documents`: every document of the kit read whole,
    which an in_no_document proof reads (`nodocument.whole_documents`). A
    differing text without an entry, an entry whose proof does not hold, and an entry
    for a text that does not differ are problems.
    """
    by_part = {entry["part"]: entry for entry in entries}
    by_cell = {entry["cell"]: entry for entry in cell_entries}
    differing = {text.part: text for text in found.texts
                 if text.verdict.status == accepted.DIFFERS}
    alone = {part: by_part.pop(part) for part, entry in list(by_part.items())
             if entry["proof"] == {"kind": IN_NO_DOCUMENT}}
    for part, entry in sorted(alone.items()):
        if part not in found.absent:
            found.problems.append(f"{part}: an exception for a footnote the CSR has not: the "
                                  f"CSR has no {part}")
            continue
        reasons = []
        if entry["csr_sha256"] != text_sha256(found.absent[part]):
            reasons.append("the entry is for another text of the CSR (csr_sha256)")
        if entry["decision"] not in decisions:
            reasons.append(f"no decision record {entry['decision']}")
        reasons = reasons or _in_no_document(
            entry, found.absent[part], list(found.footnotes), catalogue, documents)
        if reasons:
            found.problems.append(f"{part}: printed by the CSR alone: the proof does not hold: "
                                  + "; ".join(reasons))
        else:
            found.texts_classified[part] = entry["class"]
    for part in sorted(set(by_part) - set(differing)):
        found.problems.append(f"{part}: an exception for a text that does not differ from the "
                              "CSR by more than the catalogue of accepted differences accepts")
    for part, text in sorted(differing.items()):
        entry = by_part.get(part)
        # The reason, never the CSR's text of a footnote (rule 4).
        where = f"{part}: differs from the CSR ({text.verdict.reason})"
        if entry is None:
            found.problems.append(f"{where}: a difference with no class")
            continue
        reasons = []
        if entry["csr_sha256"] != text_sha256(text.theirs):
            reasons.append("the entry is for another text of the CSR (csr_sha256)")
        if entry["ours_sha256"] != text_sha256(text.ours):
            reasons.append("the entry is for another text of ours (ours_sha256): our text "
                           "changed, and the entry is made again for the new one")
        name = entry["decision"]
        if name not in decisions:
            reasons.append(f"no decision record {name}")
        elif entry["proof"]["kind"] == "cells_reproduced":
            if entry["class"] != "reference_error":
                reasons.append("cells_reproduced proves a reference_error")
            if text.kind != "footnote" or text.verdict.reason != "method":
                reasons.append("cells_reproduced is the proof for a footnote that names "
                               "another method")
            elif text.verdict.facts != ("method",):
                # review of issue #43, pass 2, F15: the proof is about a method only
                reasons.append("the footnotes differ in more than their method ("
                               + ", ".join(text.verdict.facts[1:]) + "), which "
                               "cells_reproduced does not prove")
            if not isinstance(decisions, dict) or analyses is None:
                reasons.append("the proof is held against the event and the decision "
                               "records, which the check was not given")
            else:
                bound = set(decisions[name].get("binds") or [])
                cells = sorted(
                    cell_id for cell_id, (_, shown) in planned.items()
                    if bound & ({f"ars:{item.analysis}" for item in shown} | {
                        f"ars:{analyses[item.analysis].get('methodId')}" for item in shown
                        if item.analysis in analyses}))
                if not cells:
                    reasons.append(f"{name} binds no analysis of a cell of the grid nor its "
                                   "method")
                reasons += [f"{cell_id} differs from the CSR by more than its display"
                            for cell_id in cells if cell_id in found.differing and not (
                                cell_id in found.classified and _display_only(
                                    by_cell.get(cell_id)))]
        elif entry["proof"]["kind"] == "quoted":
            reasons += _quoted(entry, text, catalogue, pages)
        elif entry["proof"]["kind"] == IN_NO_DOCUMENT:
            reasons += _in_no_document(entry, text.theirs, [text.ours], catalogue, documents)
        elif entry["proof"]["kind"] == "display_flag":
            reasons += _display_flag(entry, text, catalogue, cell_entries, found.classified,
                                     _Unmarked(found, planned, decisions, analyses, values,
                                               kit_cells, by_cell))
        else:  # the loader refuses it too
            reasons.append(f"no proof of a text is called {entry['proof']['kind']}")
        if reasons:
            found.problems.append(f"{where}: the proof does not hold: " + "; ".join(reasons))
        else:
            found.texts_classified[part] = entry["class"]
