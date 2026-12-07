"""The parts of an output, each scored apart (issue #50, ADR-033).

Every test plants one difference in a candidate grid and asks for the numbers
a person would count on the two tables: which part differs, and that no other
part does. The three cases of the issue come first.
"""

from __future__ import annotations

from specfirst.score import attribute
from specfirst.score import parts as partsmod
from specfirst.score.build import WrongCell, _in_order, compare_output, score
from specfirst.score.candidate import Build

COLUMNS = ["Placebo", "Drug", "Total"]
ANY = "Any treatment-emergent adverse event"
ROWS = {"": ["(N=2)", "(N=3)", "(N=5)"], ANY: ["1 ( 50.0)", "2 ( 66.7)", "3 ( 60.0)"],
        "Serious event": ["0", "1 ( 33.3)", "1 ( 20.0)"]}
TITLES = ["Table 14-3.1", "Summary of adverse events", "Safety population"]
FOOTNOTES = ["TEAE = treatment-emergent adverse event.",
             "Percentages are of the subjects of the safety population."]


def grid(rows=None, columns=None, titles=None, footnotes=None, output="Out_A", indents=None,
         sections=None, spanners=None):
    columns = COLUMNS if columns is None else columns
    rows = ROWS if rows is None else rows
    made = []
    for number, (label, texts) in enumerate(rows.items(), start=1):
        record = {"id": f"r{number}", "label": label.rstrip("#"), "cells": [
            {"id": f"cell:{output}/r{number}/c{n}", "column": f"c{n}", "text": text, "ard": []}
            for n, text in enumerate(texts, start=1)]}
        if label == "":
            record["section"] = "@header"
        elif sections and label in sections:
            record["section"] = sections[label]
        if indents and label in indents:
            record["indent"] = indents[label]
        made.append(record)
    return {"schema": "specfirst/grid@0", "output_id": output,
            "titles": list(TITLES if titles is None else titles),
            "footnotes": list(FOOTNOTES if footnotes is None else footnotes),
            "columns": [{"id": f"c{n}", "label": label,
                         **({"spanner": spanners[label]} if spanners and label in spanners
                            else {})} for n, label in enumerate(columns, 1)],
            "rows": made}


def verdicts(found) -> dict[str, str]:
    return {name: part.verdict for name, part in found.parts.items()}


ALL_IDENTICAL = dict.fromkeys(partsmod.PARTS, "identical")


def test_the_same_grid_is_identical_in_every_part():
    found = compare_output("Out_A", grid(), grid())
    assert verdicts(found) == ALL_IDENTICAL and found.verdict == "identical"
    assert {name: (part.gold, part.identical) for name, part in found.parts.items()} == {
        "titles": (3, 3), "column_headers": (3, 3), "row_labels": (3, 3), "cells": (9, 9),
        "footnotes": (2, 2)}
    assert found.strict and found.relabelled_rows == []


# ---- the three cases of the issue --------------------------------------------------------


def test_a_changed_footnote_fails_the_footnote_part_only():
    changed = [FOOTNOTES[0], "Percentages are of the subjects of the full analysis set."]
    found = compare_output("Out_A", grid(), grid(footnotes=changed))
    assert verdicts(found) == {**ALL_IDENTICAL, "footnotes": "differs"}
    assert found.verdict == "differs" and found.differing == ["footnotes"]
    part = found.parts["footnotes"]
    assert (part.gold, part.identical, part.differs, part.extra) == (2, 1, 1, 0)
    # Every number is right, and the two axes are those of gold: the four scores of
    # ADR-005 do not see a footnote.
    assert (found.correct, found.gold_cells, found.strict) == (9, 9, True)


def test_a_renamed_row_label_is_one_label_error_and_no_cell_error():
    # Gold prints "Any treatment-emergent adverse event", the candidate "Any TEAE", with
    # every cell of the row right.
    rows = {("Any TEAE" if label == ANY else label): texts for label, texts in ROWS.items()}
    found = compare_output("Out_A", grid(), grid(rows))
    assert verdicts(found) == {**ALL_IDENTICAL, "row_labels": "differs"}
    assert found.verdict == "differs" and found.differing == ["row_labels"]
    part = found.parts["row_labels"]
    assert (part.gold, part.identical, part.differs, part.extra) == (3, 2, 1, 0)
    # One label error, not a missing row plus an extra row with three wrong cells.
    assert (found.correct, found.gold_cells, found.shared_row_cells) == (9, 9, 9)
    assert found.wrong == [] and found.extra_rows == []
    assert found.relabelled_rows == [(("", ANY, 1), ("", "Any TEAE", 1))]
    assert found.lenient and not found.strict and not found.rows_equal


def test_before_the_second_pass_a_renamed_label_read_as_wrong_numbers():
    """What the first pass alone says of the same candidate (the scorer of read-1a): the
    row is missing and extra, and its cells are wrong. Kept as the planted scorer: the
    test above fails on it."""
    rows = {("Any TEAE" if label == ANY else label): texts for label, texts in ROWS.items()}
    found = compare_output("Out_A", grid(), grid(rows), pair_again=False)
    assert (found.correct, found.gold_cells, found.shared_row_cells) == (6, 9, 6)
    assert [cell.reason for cell in found.wrong] == ["no_row"] * 3
    assert found.extra_rows == [("", "Any TEAE", 1)] and found.relabelled_rows == []
    assert found.parts["row_labels"].differs == 1 and found.parts["row_labels"].extra == 1
    assert found.parts["cells"].differs == 3


def test_two_swapped_numbers_are_cell_errors_with_the_labels_right():
    rows = {**ROWS, ANY: ["2 ( 66.7)", "1 ( 50.0)", "3 ( 60.0)"]}
    found = compare_output("Out_A", grid(), grid(rows))
    assert verdicts(found) == {**ALL_IDENTICAL, "cells": "differs"}
    assert found.verdict == "differs" and found.differing == ["cells"]
    assert (found.parts["cells"].identical, found.parts["cells"].differs) == (7, 2)
    assert found.parts["row_labels"].identical == 3 and found.relabelled_rows == []
    assert [cell.reason for cell in found.wrong] == ["differs", "differs"]


# ---- the second pass of the row pairing --------------------------------------------------


def test_a_renamed_label_with_a_wrong_number_stays_a_missing_and_an_extra_row():
    rows = {("Any TEAE" if label == ANY else label): texts for label, texts in ROWS.items()}
    rows["Any TEAE"] = ["1 ( 50.0)", "2 ( 66.7)", "4 ( 80.0)"]
    found = compare_output("Out_A", grid(), grid(rows))
    assert found.relabelled_rows == [] and found.extra_rows == [("", "Any TEAE", 1)]
    assert [cell.reason for cell in found.wrong] == ["no_row"] * 3
    assert found.parts["row_labels"].differs == 1 and found.parts["row_labels"].extra == 1


def test_rows_left_over_pair_in_their_order_and_inside_their_section():
    gold = {"": ROWS[""], "A": ["1", "1", "2"], "B": ["0", "1", "1"], "C": ["2", "2", "4"]}
    # Two labels reworded, in the order of gold: both pair.
    both = {"": ROWS[""], "A2": gold["A"], "B": gold["B"], "C2": gold["C"]}
    found = compare_output("Out_A", grid(gold), grid(both))
    assert found.relabelled_rows == [(("", "A", 1), ("", "A2", 1)), (("", "C", 1), ("", "C2", 1))]
    assert found.correct == 12 and found.parts["row_labels"].differs == 2
    # The same cells under another label in another section do not pair: a section is
    # part of what a row is.
    moved = compare_output("Out_A", grid(gold), grid(both, sections={"A2": "Other"}))
    assert moved.relabelled_rows == [(("", "C", 1), ("", "C2", 1))]
    assert [cell.reason for cell in moved.wrong] == ["no_row"] * 3
    # Two rows left over that would pair crosswise only: position counts, one pairs.
    crossed = {"": ROWS[""], "C2": gold["C"], "B": gold["B"], "A2": gold["A"]}
    found = compare_output("Out_A", grid(gold), grid(crossed))
    assert len(found.relabelled_rows) == 1 and len(found.wrong) == 3


def test_a_row_without_a_cell_is_never_paired_by_its_cells():
    gold = {"": ROWS[""], "Events": [], "A": ["1", "1", "2"]}
    theirs = {"": ROWS[""], "Adverse events": [], "A": ["1", "1", "2"]}
    found = compare_output("Out_A", grid(gold), grid(theirs))
    assert found.relabelled_rows == []
    assert found.parts["row_labels"].differs == 1 and found.parts["row_labels"].extra == 1
    assert found.correct == found.gold_cells == 6  # it has no cell to be wrong


def test_the_first_pass_comes_first_so_exchanged_labels_are_number_errors():
    # The labels of two rows exchanged: each label is still there, with other numbers.
    rows = {"": ROWS[""], ANY: ROWS["Serious event"], "Serious event": ROWS[ANY]}
    found = compare_output("Out_A", grid(), grid(rows))
    assert found.relabelled_rows == [] and found.parts["row_labels"].differs == 0
    assert found.parts["cells"].differs == 6 and found.rows_equal


# ---- the column headers ------------------------------------------------------------------


def test_a_reworded_column_header_still_takes_its_cells_along():
    """Columns have no second pass (a limit ADR-033 names): a header worded in another
    way is a header that is not shown and one more that gold lacks, and the cells under
    it are wrong with their column."""
    found = compare_output("Out_A", grid(), grid(columns=["PBO", "Drug", "Total"]))
    part = found.parts["column_headers"]
    assert (part.gold, part.identical, part.differs, part.extra) == (3, 2, 1, 1)
    assert [cell.reason for cell in found.wrong] == ["no_column"] * 3
    assert found.extra_columns == [("PBO", 1)] and not found.columns_equal
    assert verdicts(found) == {**ALL_IDENTICAL, "column_headers": "differs", "cells": "differs"}
    assert found.differing == ["column_headers", "cells"]


def test_exchanged_column_headers_are_number_errors():
    # The headers of two columns exchanged: the numbers under "Placebo" are the drug's.
    found = compare_output("Out_A", grid(), grid(columns=["Drug", "Placebo", "Total"]))
    assert found.parts["cells"].differs == 6
    part = found.parts["column_headers"]
    assert (part.identical, part.differs, part.in_order) == (3, 0, False)
    assert part.verdict == "differs"


def test_a_reworded_label_is_found_in_the_columns_both_tables_have():
    rows = {("Any TEAE" if label == ANY else label): texts for label, texts in ROWS.items()}
    found = compare_output("Out_A", grid(), grid(rows, columns=["PBO", "Drug", "Total"]))
    assert found.relabelled_rows == [(("", ANY, 1), ("", "Any TEAE", 1))]
    part = found.parts["row_labels"]
    assert (part.identical, part.differs, part.extra) == (2, 1, 0)
    # The cells under the header that is not shown are wrong with their column, in
    # every row; the others are right.
    assert found.correct == 6 and [cell.reason for cell in found.wrong] == ["no_column"] * 3


def test_rows_in_another_order_differ_in_the_labels_and_in_no_cell():
    rows = {"": ROWS[""], "Serious event": ROWS["Serious event"], ANY: ROWS[ANY]}
    found = compare_output("Out_A", grid(), grid(rows))
    part = found.parts["row_labels"]
    assert (part.identical, part.differs, part.in_order, part.verdict) == (3, 0, False, "differs")
    assert found.differing == ["row_labels"] and found.lenient and not found.strict


def test_a_cell_that_waits_is_left_out_of_the_second_pass():
    """A gold cell that waits for a decision without a value is neither right nor wrong
    (ADR-014): it does not say whether two rows are one."""
    waits = {"cell:Out_A/r2/c3": (("ae.related.values", "mod-ae-emergence"),)}
    rows = {"": ROWS[""], "Any TEAE": ROWS[ANY][:2], "Serious event": ROWS["Serious event"]}
    found = compare_output("Out_A", grid(), grid(rows), pending=waits)
    assert found.relabelled_rows == [(("", ANY, 1), ("", "Any TEAE", 1))]
    assert (found.correct, found.gold_cells) == (8, 8)
    rows["Any TEAE"] = [*ROWS[ANY][:2], "9 ( 99.9)"]
    found = compare_output("Out_A", grid(), grid(rows), pending=waits)
    assert found.relabelled_rows == [(("", ANY, 1), ("", "Any TEAE", 1))] and found.correct == 8
    # Planted: a counted cell with another text, and the rows are two rows again.
    rows["Any TEAE"] = ["1 ( 50.0)", "3 (100.0)"]
    found = compare_output("Out_A", grid(), grid(rows), pending=waits)
    assert found.relabelled_rows == [] and found.correct == 6


def test_a_cell_where_gold_shows_nothing_is_one_cell_more():
    gold = {**ROWS, "Serious event": ["0", "1 ( 33.3)"]}
    found = compare_output("Out_A", grid(gold), grid())
    part = found.parts["cells"]
    assert (part.gold, part.identical, part.extra, part.verdict) == (8, 8, 1, "differs")
    assert found.strict  # the four scores count the cells of gold


def test_a_spanner_and_an_indent_are_part_of_a_header_and_of_a_label():
    spans = {"Placebo": "Arm", "Drug": "Arm"}
    found = compare_output("Out_A", grid(spanners=spans), grid(spanners={"Placebo": "Arm"}))
    assert verdicts(found) == {**ALL_IDENTICAL, "column_headers": "differs"}
    assert found.parts["column_headers"].differs == 1 and found.columns_equal
    found = compare_output("Out_A", grid(indents={"Serious event": 1}), grid())
    assert verdicts(found) == {**ALL_IDENTICAL, "row_labels": "differs"}
    assert found.parts["row_labels"].differs == 1 and found.rows_equal and found.strict


# ---- titles and footnotes ----------------------------------------------------------------


def test_titles_and_footnotes_are_compared_text_by_text():
    found = compare_output("Out_A", grid(), grid(titles=[*TITLES[:2], "Safety Population"]))
    assert verdicts(found) == {**ALL_IDENTICAL, "titles": "differs"}
    found = compare_output("Out_A", grid(), grid(footnotes=FOOTNOTES[:1]))
    part = found.parts["footnotes"]
    assert (part.identical, part.differs, part.extra, part.verdict) == (1, 1, 0, "differs")
    found = compare_output("Out_A", grid(), grid(footnotes=[*FOOTNOTES, "Source: ADAE."]))
    part = found.parts["footnotes"]
    assert (part.identical, part.differs, part.extra, part.verdict) == (2, 0, 1, "differs")
    assert "footnote 3: 'Source: ADAE.' is shown, and gold does not have it" in part.notes


# ---- accepted: the closed catalogue plugs in -----------------------------------------------


def test_the_stamp_of_a_build_is_no_footnote_of_the_table():
    # From catalog version 4 a build ends its footnotes with a line on how it was built.
    stamp = "Unconfirmed decisions (2): pop.safety.rule, tfl.ae.summary.rows"
    other = "Unconfirmed decisions (0): none"
    assert partsmod.without_stamp([*FOOTNOTES, stamp]) == list(FOOTNOTES)
    assert partsmod.without_stamp([stamp]) == [] and partsmod.without_stamp([]) == []
    for gold, shown in (([*FOOTNOTES, stamp], [*FOOTNOTES, other]),
                        ([*FOOTNOTES, stamp], FOOTNOTES), (FOOTNOTES, [*FOOTNOTES, other])):
        found = compare_output("Out_A", grid(footnotes=gold), grid(footnotes=shown))
        part = found.parts["footnotes"]
        assert (part.gold, part.identical, part.extra) == (2, 2, 0), (gold, shown)
        assert found.verdict == "identical"
    # Planted: the same line anywhere but last is a footnote like another, and so is a
    # last line that only speaks of unconfirmed decisions.
    assert partsmod.without_stamp([stamp, *FOOTNOTES]) == [stamp, *FOOTNOTES]
    found = compare_output("Out_A", grid(footnotes=[stamp, *FOOTNOTES]),
                           grid(footnotes=[other, *FOOTNOTES]))
    part = found.parts["footnotes"]
    assert (part.gold, part.identical, part.differs) == (3, 2, 1)
    said = "All unconfirmed decisions (2) took the default."
    found = compare_output("Out_A", grid(footnotes=[*FOOTNOTES, said]), grid())
    part = found.parts["footnotes"]
    assert (part.gold, part.identical, part.differs) == (3, 2, 1)
    assert found.differing == ["footnotes"]


def accept(part: str, gold: str, candidate: str) -> str | None:
    """A stand-in for the closed catalogue of issue #43: case and punctuation of titles."""
    def plain(text: str) -> str:
        return "".join(ch for ch in text.lower() if ch.isalnum())
    return "case_and_punctuation" if part == "titles" and plain(gold) == plain(candidate) else None


def test_an_accepted_difference_names_its_entry_and_is_counted_by_it():
    theirs = grid(titles=["TABLE 14-3.1", "Summary of adverse events", "Safety Population"])
    found = compare_output("Out_A", grid(), theirs, accept=accept)
    assert verdicts(found) == {**ALL_IDENTICAL, "titles": "accepted"}
    assert found.verdict == "accepted" and found.differing == ["titles"]
    assert found.parts["titles"].accepted == {"case_and_punctuation": 2}
    # Without the catalogue nothing is accepted.
    assert compare_output("Out_A", grid(), theirs).verdict == "differs"
    # The output takes the strictest verdict of its parts.
    worse = grid(titles=theirs["titles"], footnotes=FOOTNOTES[:1])
    found = compare_output("Out_A", grid(), worse, accept=accept)
    assert found.verdict == "differs" and found.differing == ["footnotes"]
    # Another title is not a difference of case: it stays a difference.
    other = grid(titles=["Table 14-3.1", "Summary of adverse events", "Full analysis set"])
    assert compare_output("Out_A", grid(), other, accept=accept).verdict == "differs"


def test_an_output_that_was_not_produced_differs_and_one_that_waits_has_no_verdict():
    found = compare_output("Out_A", grid(), None)
    assert found.verdict == "differs" and found.parts == {}
    waiting = {cell["id"]: (("x", "u"),) for row in grid()["rows"] for cell in row["cells"]}
    assert compare_output("Out_A", grid(), None, pending=waiting).verdict is None


# ---- the score of a build ------------------------------------------------------------------


def test_the_score_keeps_the_counts_of_every_part_and_the_verdicts():
    rows = {("Any TEAE" if label == ANY else label): texts for label, texts in ROWS.items()}
    found = score("visible", {"Out_A": grid(), "Out_B": grid(output="Out_B")},
                  {"Out_A": grid(rows), "Out_B": grid(output="Out_B", footnotes=[])})
    assert found.verdicts() == {"differs": 2}
    counts = found.part_counts()
    assert {name: (part.gold, part.identical, part.differs) for name, part in counts.items()} == {
        "titles": (6, 6, 0), "column_headers": (6, 6, 0), "row_labels": (6, 5, 1),
        "cells": (18, 18, 0), "footnotes": (4, 2, 2)}
    lines = found.lines()
    assert ("visible: parts: titles: identical (6 of 6 identical); column headers: identical "
            "(6 of 6 identical); row labels: differs (5 of 6 identical, 1 differs); cells: "
            "identical (18 of 18 identical); footnotes: differs (2 of 4 identical, 2 differ)"
            ) in lines
    assert ("visible: verdict by output: identical 0, accepted 0, differs 2, of 2 outputs in "
            "gold (an output takes the strictest verdict of its parts); Out_A differs by its "
            "row labels; Out_B differs by its footnotes") in lines
    assert ("visible: Out_A, row labels: row 2: 'Any treatment-emergent adverse event' is "
            "shown as 'Any TEAE'") in lines
    assert ("visible: parts not compared: a grid has no place for the display sections "
            "Header, Footer, Rowlabel Header, Legend of ARS v1") in lines
    # The four scores of ADR-005 do not read the parts: both outputs have every cell
    # right, and the changed footnotes leave Out_B strict.
    assert (found.correct, found.lenient, found.strict) == (18, 2, 1)
    # An output that was not produced differs, and no part of it is counted.
    none = score("visible", {"Out_A": grid()}, {})
    assert none.verdicts() == {"differs": 1}
    assert none.part_lines()[:2] == [
        "visible: parts: no output was produced",
        "visible: verdict by output: identical 0, accepted 0, differs 1, of 1 outputs in gold "
        "(an output takes the strictest verdict of its parts); Out_A differs: it was not "
        "produced"]


def test_outputs_are_paired_by_their_id_never_by_their_order():
    """Issue #38, item 5: a build that lists its outputs in another order than gold is
    the same build. Planted: outputs paired by their order read two false differences."""
    serious = {label: texts for label, texts in ROWS.items() if label != ANY}
    gold = {"Out_A": grid(), "Out_B": grid(serious, output="Out_B")}
    shown = {"Out_B": grid(serious, output="Out_B"), "Out_A": grid()}
    found = score("visible", gold, shown)
    assert found.verdicts() == {"identical": 2} and found.strict == 2
    by_order = dict(zip(gold, shown.values(), strict=True))
    planted = score("visible", gold, by_order)
    assert planted.verdicts() == {"differs": 2} and planted.strict == 0


def test_the_longest_pairing_is_taken_not_the_first_match():
    """Review of read-1c, F4: of the rows left over, gold A, B, C against the candidate's
    b, c, a, two pairs do not cross (B-b, C-c); walking the lists and taking the first row
    that agrees pairs A-a and nothing more."""
    def agree(one: str, two: str) -> bool:
        return one.lower() == two

    assert _in_order(["A", "B", "C"], ["b", "c", "a"], agree) == {"B": "b", "C": "c"}
    rows = {"": ROWS[""], "Alpha": ["1", "2", "3"], "Beta": ["4", "5", "6"],
            "Gamma": ["7", "8", "9"]}
    shown = {"": ROWS[""], "beta": ["4", "5", "6"], "gamma": ["7", "8", "9"],
             "alpha": ["1", "2", "3"]}
    found = compare_output("Out_A", grid(rows), grid(shown))
    assert found.relabelled_rows == [(("", "Beta", 1), ("", "beta", 1)),
                                     (("", "Gamma", 1), ("", "gamma", 1))]
    assert [cell.reason for cell in found.wrong] == ["no_row"] * 3
    assert found.extra_rows == [("", "alpha", 1)]


def test_a_claim_of_the_attribution_holds_where_the_scorer_pairs_the_row():
    """Review of read-1c, F2: the attribution proves a claim by building the candidate
    again with the claimed decisions at gold. Where that build shows a row of gold under
    another label with the same cells, the scorer calls its cells right, and so does the
    claim; a key lookup alone said they were still wrong."""
    rows = {("Any TEAE" if label == ANY else label): texts for label, texts in ROWS.items()}
    gold = Build("visible", [], grids={"Out_A": grid()})
    built = {"relabelled": grid(rows),
             "one number wrong": grid({**rows, "Any TEAE": ["1 ( 50.0)", "9", "3 ( 60.0)"]})}
    wrong = WrongCell("Out_A", ("", ANY, 1), ("Drug", 1), "cell:Out_A/r2/c2", "2 ( 66.7)",
                      None, "no_row")
    for name, expected in (("relabelled", True), ("one number wrong", False)):
        runs = attribute._Runs(gold, Build("visible", []),
                               lambda records, name=name: Build("visible", records,
                                                                grids={"Out_A": built[name]}))
        assert runs.cell((("x", "y"),), wrong) is expected, name
        assert runs.axis((("x", "y"),), "Out_A", "rows") is False
