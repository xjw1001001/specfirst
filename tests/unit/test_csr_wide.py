"""The wide reader of CSR tables (ADR-044, decisions 2 and 3, and the amendment of
2026-12-13): a page from its words' boxes, its header with spanners, its cells cut at the
columns' places, the readings, and a table over pages.

Every page here is made up: a few lines of text set in one fixed pitch, turned into the
word boxes pdftotext -bbox gives (6 points a character, 12 points a line). No word of
the CSR is in git (rule 4); the CSR's own pages are read in test_csr_wide_pages.py, from
the fetch cache.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from specfirst.machine import csrparse

PITCH, STEP, LEFT, TOP = 6.0, 12.0, 72.0, 70.0


def at(*parts: tuple[int, str]) -> str:
    """A line with each text at its column."""
    line = ""
    for column, text in parts:
        assert column >= len(line) + (1 if line else 0), (column, text)
        line = line.ljust(column) + text
    return line


def boxes(lines: list[str], widths: dict[str, float] | None = None,
          lower: dict[int, float] | None = None) -> str:
    """The word boxes of a page of fixed-pitch lines, as pdftotext -bbox writes them;
    `widths`: a word's width per character other than the pitch; `lower`: points added
    above a line, which move it and the lines under it down."""
    import re

    words = []
    for row, line in enumerate(lines):
        for match in re.finditer(r"\S+", line):
            word = match.group()
            x0 = LEFT + PITCH * match.start()
            x1 = x0 + (widths or {}).get(word, PITCH) * len(word)
            y0 = TOP + STEP * row + sum(points for above, points in (lower or {}).items()
                                        if above <= row)
            text = word.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            words.append(f'<word xMin="{x0:.6f}" yMin="{y0:.6f}" xMax="{x1:.6f}" '
                         f'yMax="{y0 + 8:.6f}">{text}</word>')
    return ("<html><body><doc><page width=\"612\" height=\"792\">\n"
            + "\n".join(words) + "\n</page></doc></body></html>\n")


RULE = "_" * 16


def page(number: int = 1, total: int = 2, title: str = "Summary of Toy Values",
         count: str = "(N=10)", rows: list[str] | None = None,
         notes: list[str] | None = None) -> list[str]:
    return [
        at((0, "Study: TOY01"), (60, f"Page {number} of {total}")),
        at((0, "Population: Everyone")),
        at((30, "Table 99-1.01")),
        at((25, title)),
        "",
        at((20, f"Arm A {count}"), (42, "Arm B (N=12)")),
        at((17, RULE), (39, RULE)),
        at((2, "Visit"), (17, "N"), (21, "Mean (SD)"), (39, "N"), (43, "Mean (SD)")),
        *(rows if rows is not None else [
            at((2, "Day 1"), (16, "10 5.1 ( 1.20)"), (38, "12"), (43, "6.3 ( 2.01)")),
            at((2, "Day 8"), (17, "9 5.4 ( 1.31)"), (38, "11"), (43, "6.0 (     1.95)")),
            at((2, "Group X")),
        ]),
        "",
        *(notes if notes is not None else ["[1] A note of ours."]),
        at((0, "Source: toy.sas")),
    ]


def text(lines: list[str]) -> str:
    return csrparse.printed_text(boxes(lines))


# ---- the page from its boxes ------------------------------------------------------------


def test_the_printed_text_keeps_every_word_in_its_place():
    lines = page()
    assert csrparse.printed_text(boxes(lines)) == "\n".join(lines) + "\n"


@pytest.mark.parametrize(("before", "after"), [
    # a box left of the page's edge: a sign the reader's pattern does not take
    ('<word xMin="72.000000" yMin="70.000000"', '<word xMin="-0.500000" yMin="70.000000"'),
    # a box without its lower edge
    (' yMax="78.000000">Study:', ">Study:"),
    # a number in another form
    ('yMin="70.000000" xMax="108.000000" yMax="78.000000">Study:',
     'yMin="7e1" xMax="108.000000" yMax="78.000000">Study:'),
])
def test_a_word_of_poppler_whose_box_the_reader_cannot_read_refuses_the_page(before, after):
    """The final review of real-4, R1 (ADR-044, amendment (2), item 2): completeness counts
    every word poppler gives, so a word the reader drops is a problem of the page, not a
    word less in the CSR's cells."""
    made = boxes(page())
    assert made.count(before) == 1 and made.count("<word ") == 58
    with pytest.raises(csrparse.CsrError, match="of poppler's 58 words on the page the "
                                                "reader reads 57"):
        csrparse.printed_text(made.replace(before, after))


def test_a_page_of_two_pitches_is_refused():
    with pytest.raises(csrparse.CsrError, match="not set in one pitch: 1 words"):
        csrparse.printed_text(boxes(page(), widths={"Everyone": 7.0}))


@pytest.mark.parametrize("times", [0.979, 1.021])
def test_a_word_just_outside_the_pitch_tolerance_refuses_the_page(times):
    assert csrparse._PITCH_SLACK == 0.02
    with pytest.raises(csrparse.CsrError, match="not set in one pitch: 1 words"):
        csrparse.printed_text(boxes(page(), widths={"Everyone": PITCH * times}))


@pytest.mark.parametrize("times", [0.981, 1.019])
def test_a_word_just_inside_the_pitch_tolerance_keeps_its_place(times):
    lines = page()
    assert csrparse.printed_text(boxes(lines, widths={"Everyone": PITCH * times})) == (
        "\n".join(lines) + "\n")


@pytest.mark.parametrize("times, printed", [
    (1.0, "a\nb\nc\n"),
    (1.24, "a\nb\nc\n"),     # just inside: the next line
    (1.76, "a\n\nb\nc\n"),   # just inside: one empty line
    (2.0, "a\n\nb\nc\n"),
    (4.0, "a\n\nb\nc\n"),    # a wider gap is one empty line too
])
def test_a_step_between_lines_is_the_next_line_or_one_empty_line(times, printed):
    assert (csrparse._NEXT_LINE, csrparse._GAP) == (1.25, 1.75)
    made = boxes(["a", "b", "c"], lower={1: STEP * (times - 1)})
    assert csrparse.printed_text(made) == printed


@pytest.mark.parametrize("times", [1.26, 1.5, 1.74])
def test_a_step_just_outside_both_tolerances_refuses_the_page(times):
    made = boxes(["a", "b", "c"], lower={1: STEP * (times - 1)})
    with pytest.raises(csrparse.CsrError, match=f"the step above line 2 is {times:.2f} times "
                                                "the page's smallest: neither the next line"):
        csrparse.printed_text(made)


def test_words_less_than_a_point_apart_in_height_stand_on_one_line():
    b_at = 'xMin="108.000000" yMin="70.000000"'  # the box of "b"
    made = boxes(["a     b", "c"])
    assert made.count(b_at) == 1
    assert csrparse.printed_text(made.replace(b_at, b_at.replace("70.0", "70.9"))) == (
        "a     b\nc\n")
    apart = csrparse.printed_text(made.replace(b_at, b_at.replace("70.0", "71.1")))
    assert apart.splitlines()[:2] == ["a", "      b"]


def test_two_words_whose_boxes_meet_stand_one_blank_apart():
    made = boxes(["abc"]).replace("</page>", '<word xMin="84.000000" yMin="70.000000" '
                                  'xMax="96.000000" yMax="78.000000">de</word>\n</page>')
    assert csrparse.printed_text(made) == "abc de\n"


def test_the_printed_text_reads_entities_and_an_empty_page():
    assert csrparse.printed_text(boxes(["A&B <1"])) == "A&B <1\n"
    assert csrparse.printed_text("<html></html>") == ""


# ---- one page ---------------------------------------------------------------------------


def test_a_page_reads_its_columns_spanners_counts_and_cells():
    grid = csrparse.parse_wide(text(page()), "99-1.01")
    assert grid == {
        "reference": 2, "table": "99-1.01", "header": ["Study: TOY01 Page 1 of 2"],
        "titles": ["Table 99-1.01", "Summary of Toy Values"], "population": "Everyone",
        "stub": "Visit",
        "columns": [{"label": "N", "count": None}, {"label": "Mean (SD)", "count": None}] * 2,
        "spanners": [{"label": "Arm A", "count": "(N=10)", "rule": RULE, "columns": [1, 2]},
                     {"label": "Arm B", "count": "(N=12)", "rule": RULE, "columns": [3, 4]}],
        "lines": [{"label": "Day 1", "cells": ["10", "5.1 ( 1.20)", "12", "6.3 ( 2.01)"]},
                  {"label": "Day 8", "cells": ["9", "5.4 ( 1.31)", "11", "6.0 ( 1.95)"]},
                  {"label": "Group X", "cells": None}],
        "footnotes": ["[1] A note of ours."], "source": "toy.sas"}


def test_a_count_is_read_as_printed():
    grid = csrparse.parse_wide(text(page(count="((N=10)")), "99-1.01")
    assert grid["spanners"][0]["count"] == "((N=10)"


def test_a_line_with_more_cells_than_columns_fails():
    rows = [at((2, "Day 1"), (16, "10 5.1 ( 1.20)"), (32, "7"), (38, "12"), (43, "6.3 ( 2.01)"),
               (56, "4"))]
    with pytest.raises(csrparse.CsrError, match="more cells than the header has columns"):
        csrparse.parse_wide(text(page(rows=rows)), "99-1.01")


def test_a_label_runs_on_into_the_columns_until_a_value():
    # An empty line ends the header, as on the CSR's pages: a line without cells right
    # under the header would be a line of the header.
    rows = ["", at((2, "A HEADING THAT RUNS ON LONG")),
            at((2, "Day 1"), (16, "10 5.1 ( 1.20)"), (38, "12"), (43, "6.3 ( 2.01)"))]
    grid = csrparse.parse_wide(text(page(rows=rows)), "99-1.01")
    assert [line["label"] for line in grid["lines"]] == ["A HEADING THAT RUNS ON LONG", "Day 1"]
    assert grid["lines"][0]["cells"] is None


def test_a_page_without_the_table_or_with_text_after_its_source_fails():
    with pytest.raises(csrparse.CsrError, match="no line 'Table 99-2.01'"):
        csrparse.parse_wide(text(page()), "99-2.01")
    with pytest.raises(csrparse.CsrError, match="text after the table's source line"):
        csrparse.parse_wide(text([*page(), "", at((0, "Table 99-1.02"))]), "99-1.01")


def test_completeness_counts_the_words_of_the_spanners():
    lines = page()
    grid = csrparse.parse_wide(text(lines), "99-1.01")
    assert csrparse.completeness(text(lines), grid) == []
    assert csrparse.grid_words(grid)["Arm"] == 2
    dropped = {**grid, "spanners": grid["spanners"][:1]}
    problems = csrparse.completeness(text(lines), dropped)
    assert problems and "are in no field of the parsed grid" in problems[0]


# ---- the readings -----------------------------------------------------------------------


def plain(lowest: str, rows: list[str], notes: list[str]) -> list[str]:
    """A page with no counts and no rules: the header alone does not tell the row labels'
    fields from the columns."""
    return [at((0, "Study: TOY01"), (60, "Page 1 of 1")), at((0, "Population: Everyone")),
            at((30, "Table 99-1.01")), at((25, "Summary of Toy Values")), "", lowest, *rows,
            "", *notes, at((0, "Source: toy.sas"))]


def test_the_reading_words_splits_two_labels_one_blank_apart():
    lowest = at((2, "Name"), (20, "n"), (24, "Min. Max."))
    rows = [at((2, "Alpha"), (20, "5"), (24, "1.0"), (29, "9.0"))]
    page_ = text(plain(lowest, rows, []))
    with pytest.raises(csrparse.CsrError):
        csrparse.parse_wide(page_, "99-1.01", {"stub": 1})
    grid = csrparse.parse_wide(page_, "99-1.01", {"stub": 1, "words": [1, 1, 1]})
    assert [column["label"] for column in grid["columns"]] == ["n", "Min.", "Max."]
    assert grid["lines"] == [{"label": "Alpha", "cells": ["5", "1.0", "9.0"]}]
    with pytest.raises(csrparse.CsrError, match="names 4 words of column labels; the lowest "
                                                "header line has 3"):
        csrparse.parse_wide(page_, "99-1.01", {"stub": 1, "words": [1, 1, 2]})


def test_the_reading_stub_names_the_labels_over_the_row_labels():
    lowest = at((2, "Name"), (12, "Arm"), (20, "n"), (24, "Mean"))
    rows = [at((2, "Alpha"), (12, "A 5"), (20, "4"), (24, "1.5"))]
    page_ = text(plain(lowest, rows, []))
    with pytest.raises(csrparse.CsrError, match="has no column label"):
        csrparse.parse_wide(page_, "99-1.01")
    grid = csrparse.parse_wide(page_, "99-1.01", {"stub": 2})
    assert grid["stub"] == "Name Arm"
    assert [column["label"] for column in grid["columns"]] == ["n", "Mean"]
    assert grid["lines"] == [{"label": "Alpha A 5", "cells": ["4", "1.5"]}]
    with pytest.raises(csrparse.CsrError, match="names 4 labels over the row labels; the "
                                                "lowest header line has 4"):
        csrparse.parse_wide(page_, "99-1.01", {"stub": 4})


def test_a_header_text_one_blank_from_the_first_column_is_split_at_its_edge():
    lowest = at((2, "Visit"), (11, "Value"), (21, "Value"))
    rows = [at((2, "Day 1"), (11, "5.1"), (21, "6.3"))]
    lines = plain(lowest, rows, [])
    lines.insert(5, at((2, "Lab test Start"), (21, "End")))  # "Start" is over column 1
    grid = csrparse.parse_wide(text(lines), "99-1.01", {"stub": 1})
    assert grid["stub"] == "Lab test Visit"
    assert [column["label"] for column in grid["columns"]] == ["Start Value", "End Value"]


def test_the_reading_stub_0_keeps_a_number_in_a_row_label():
    lowest = at((20, "n"), (24, "Mean"))
    rows = [at((2, "Week 8 (x)"), (20, "4"), (24, "1.5")),
            at((2, "Week 16 (x)"), (19, "12"), (24, "2.5"))]
    page_ = text(plain(lowest, rows, []))
    # Without counts or rules in the header, every label of it is over the row labels.
    with pytest.raises(csrparse.CsrError, match="has no column label"):
        csrparse.parse_wide(page_, "99-1.01")
    grid = csrparse.parse_wide(page_, "99-1.01", {"stub": 0})
    assert grid["stub"] is None
    assert grid["lines"] == [{"label": "Week 8 (x)", "cells": ["4", "1.5"]},
                             {"label": "Week 16 (x)", "cells": ["12", "2.5"]}]


def test_a_number_left_of_a_header_over_the_row_labels_is_the_row_labels():
    """real-5 (ADR-053): the header text over the row labels stands at their right end, and
    a row label left of it holds a number. The number is no cell; a number right of the
    header's field still is."""
    lowest = at((14, "Step"), (24, "n"), (30, "Mean"))
    rows = [at((0, "Over 2.5 x Top"), (24, "4"), (30, "1.5")),
            at((0, "Over 25 x"), (15, "High"), (24, "3"), (30, "2.5"))]
    for reading in ({"stub": 1}, {"stub": 1, "words": [1, 1]}):
        grid = csrparse.parse_wide(text(plain(lowest, rows, [])), "99-1.01", reading)
        assert grid["stub"] == "Step"
        assert grid["lines"] == [{"label": "Over 2.5 x Top", "cells": ["4", "1.5"]},
                                 {"label": "Over 25 x High", "cells": ["3", "2.5"]}]
    # Planted: a number that stands right of the header's field is a cell, not a label.
    right = [at((0, "Over x"), (15, "Top"), (20, "9"), (24, "4"), (30, "1.5"))]
    with pytest.raises(csrparse.CsrError, match="more cells than the header has columns"):
        csrparse.parse_wide(text(plain(lowest, right, [])), "99-1.01", {"stub": 1})


def test_the_reading_footnotes_names_a_footnote_without_a_marker():
    lowest = at((2, "Name"), (20, "n"), (24, "Mean"))
    rows = [at((2, "Alpha"), (20, "4"), (24, "1.5"))]
    notes = [at((0, "Every value is made up for this test, and so is"), ), at((0, "this line."))]
    page_ = text(plain(lowest, rows, notes))
    unread = csrparse.parse_wide(page_, "99-1.01", {"stub": 1})
    assert unread["footnotes"] == [] and len(unread["lines"]) == 3
    grid = csrparse.parse_wide(page_, "99-1.01", {"stub": 1, "footnotes": 2})
    assert grid["footnotes"] == ["Every value is made up for this test, and so is this line."]
    assert len(grid["lines"]) == 1
    with pytest.raises(csrparse.CsrError, match="names 4 lines of footnote; the body has 3"):
        csrparse.parse_wide(page_, "99-1.01", {"stub": 1, "footnotes": 4})


@pytest.mark.parametrize("reading, problem", [
    ([], "a reading is a mapping"),
    ({"rows": 1}, "no option 'rows'"),
    ({"footnotes": 0}, "'footnotes' is a number of lines, 1 or more"),
    ({"footnotes": True}, "'footnotes' is a number of lines"),
    ({"stub": -1}, "'stub' is a number of labels, 0 or more"),
    ({"stub": "2"}, "'stub' is a number of labels"),
    ({"words": []}, "'words' lists the number of words"),
    ({"words": [1, 0]}, "'words' lists the number of words"),
    ({"words": 2}, "'words' lists the number of words"),
])
def test_a_reading_outside_the_closed_set_is_refused(reading, problem):
    assert any(problem in found for found in csrparse.reading_problems(reading))
    with pytest.raises(csrparse.CsrError, match=problem.replace("(", r"\(").replace(")", r"\)")):
        csrparse.parse_wide(text(page()), "99-1.01", reading)


def test_the_readings_of_the_closed_set_pass():
    assert csrparse.reading_problems({}) == []
    assert csrparse.reading_problems({"footnotes": 1, "stub": 0, "words": [2, 1]}) == []


# ---- a table over pages -----------------------------------------------------------------


def grids(*made: list[str]) -> list[dict]:
    return [csrparse.parse_wide(text(lines), "99-1.01") for lines in made]


def test_two_pages_join_into_one_grid():
    joined = csrparse.join(grids(page(1, 2), page(2, 2)), 12, {})
    assert joined["reference"] == 2 and joined["pages"] == [12, 13]
    assert joined["reading"] == {}
    assert joined["headers"] == [["Study: TOY01 Page 1 of 2"], ["Study: TOY01 Page 2 of 2"]]
    assert len(joined["lines"]) == 6 and joined["spanners"][1]["columns"] == [3, 4]
    assert "header" not in joined and "page" not in joined


@pytest.mark.parametrize("changed, key", [
    ({"title": "Summary of Other Values"}, "titles"),
    ({"count": "(N=11)"}, "spanners"),
    ({"notes": ["[1] Another note."]}, "footnotes"),
])
def test_a_page_that_differs_fails_the_join_and_names_the_page(changed, key):
    with pytest.raises(csrparse.CsrError, match=f"page 13: {key} differ from page 12's"):
        csrparse.join(grids(page(1, 2), page(2, 2, **changed)), 12, {})


@pytest.mark.parametrize("numbers, problem", [
    ([(2, 3), (3, 3)], "page 12: its header numbers it 2, not 1"),
    ([(1, 3), (3, 3)], "page 13: its header numbers it 3, not 2"),
    ([(1, 3), (2, 3)], "the last page read says the table has 3 pages; 2 are read"),
])
def test_a_page_missing_from_the_table_fails_the_join(numbers, problem):
    with pytest.raises(csrparse.CsrError, match=problem):
        csrparse.join(grids(*(page(n, total) for n, total in numbers)), 12, {})


def test_a_misprinted_total_on_an_earlier_page_is_read_as_printed():
    assert csrparse.join(grids(page(1, 1), page(2, 2)), 12, {})["pages"] == [12, 13]


def test_a_table_over_pages_whose_headers_do_not_number_every_page_is_refused():
    def unnumbered(lines: list[str]) -> list[str]:
        return [at((0, "Study: TOY01")), *lines[1:]]

    with pytest.raises(csrparse.CsrError, match="every page's header numbers it; page 12, "
                                                "page 13 has no page number"):
        csrparse.join(grids(unnumbered(page()), unnumbered(page())), 12, {})
    with pytest.raises(csrparse.CsrError, match="numbers it; page 13 has no page number"):
        csrparse.join(grids(page(1, 2), unnumbered(page())), 12, {})
    assert csrparse.join(grids(unnumbered(page())), 12, {})["pages"] == [12, 12]
    with pytest.raises(csrparse.CsrError, match="says the table has 2 pages; 1 are read"):
        csrparse.join(grids(page(1, 2)), 12, {})


# ---- which reader reads a reference ------------------------------------------------------


@pytest.fixture
def pdf_pages(monkeypatch):
    """The pages a fake PDF holds, by number, and the calls of `read_table`."""
    held: dict[int, list[str]] = {}
    calls: list[tuple] = []
    monkeypatch.setattr(csrparse, "page_boxes", lambda pdf, number: boxes(held[number]))

    def read_table(pdf, number, table):
        calls.append((pdf, number, table))
        return {"reference": 1, "page": number}

    monkeypatch.setattr(csrparse, "read_table", read_table)
    return held, calls


def test_one_page_without_a_reading_is_read_as_format_1(pdf_pages):
    held, calls = pdf_pages
    assert csrparse.read_reference(Path("x.pdf"), "99-1.01", 7) == {"reference": 1, "page": 7}
    assert calls == [(Path("x.pdf"), 7, "99-1.01")]


def test_pages_or_a_reading_are_read_by_the_wide_reader(pdf_pages):
    held, calls = pdf_pages
    held.update({7: page(1, 2), 8: page(2, 2)})
    joined = csrparse.read_reference(Path("x.pdf"), "99-1.01", 7, 8)
    assert (joined["reference"], joined["pages"], joined["reading"]) == (2, [7, 8], {})
    held[9] = plain(at((2, "Name"), (20, "n")), [at((2, "Alpha"), (20, "4"))], [])
    one = csrparse.read_reference(Path("x.pdf"), "99-1.01", 9, reading={"stub": 1})
    assert (one["reference"], one["pages"], one["reading"]) == (2, [9, 9], {"stub": 1})
    held[10] = page(1, 1)  # one page, the wide reader without a reading: `reading: {}`
    empty = csrparse.read_reference(Path("x.pdf"), "99-1.01", 10, reading={})
    assert (empty["reference"], empty["pages"], empty["reading"]) == (2, [10, 10], {})
    assert calls == []


def test_an_error_of_the_wide_reader_names_the_page(pdf_pages):
    held, _ = pdf_pages
    held.update({7: page(1, 2), 8: page(2, 2, rows=[at((2, "Day 1"), (16, "10 5.1 ( 1.20)"),
                                                       (32, "7"), (38, "12"), (43, "6.3"),
                                                       (56, "4"))])})
    with pytest.raises(csrparse.CsrError, match="^page 8: Table 99-1.01, line 9: more cells"):
        csrparse.read_reference(Path("x.pdf"), "99-1.01", 7, 8)
    with pytest.raises(csrparse.CsrError, match="the last page is before the first"):
        csrparse.read_reference(Path("x.pdf"), "99-1.01", 8, 7)


# ---- real-4, K3: the labels under a set's rule (14-4.01) --------------------------------


def sets_page(under: str, over: str | None = None) -> list[str]:
    """Two sets of three columns, each under its rule and its label; under the rule the
    first word of two columns' labels, one blank apart (14-4.01 prints "Xanomeline" over
    each dose); then the labels and the counts."""
    return [
        at((0, "Study: TOY01"), (60, "Page 1 of 1")), at((0, "Population: Everyone")),
        at((30, "Table 99-1.01")), at((25, "Summary of Toy Values")), "",
        over if over is not None else at((20, "Set One"), (46, "Set Two")),
        at((15, "_" * 21), (41, "_" * 21)),
        under,
        at((15, "Arm"), (23, "Low"), (30, "High"), (41, "Arm"), (49, "Low"), (56, "High")),
        at((15, "(N=4)"), (22, "(N=3)"), (30, "(N=2)"), (41, "(N=9)"), (48, "(N=8)"),
           (56, "(N=7)")),
        "",
        at((2, "Age [1] n"), (17, "4"), (24, "3"), (32, "2"), (43, "9"), (50, "8"), (58, "7")),
        "",
        at((0, "[1] A note of ours.")),
        at((0, "Source: toy.sas")),
    ]


UNDER = at((22, "Xanom Xanom"), (48, "Xanom Xanom"))


def test_words_under_a_rule_each_over_a_column_of_their_own_are_its_labels():
    grid = csrparse.parse_wide(text(sets_page(UNDER)), "99-1.01", {"stub": 0})
    assert [column["label"] for column in grid["columns"]] == [
        "Arm", "Xanom Low", "Xanom High", "Arm", "Xanom Low", "Xanom High"]
    assert [column["count"] for column in grid["columns"]] == [
        "(N=4)", "(N=3)", "(N=2)", "(N=9)", "(N=8)", "(N=7)"]
    assert [(spanner["label"], spanner["columns"]) for spanner in grid["spanners"]] == [
        ("Set One", [1, 3]), ("Set Two", [4, 6])]
    assert grid["lines"] == [{"label": "Age [1] n",
                              "cells": ["4", "3", "2", "9", "8", "7"]}]


@pytest.mark.parametrize("under", [
    at((22, "Xanomelinexan"), (48, "Xanomelinexan")),  # one word over two columns
    at((21, "Xanom of Xanom"), (47, "Xanom of Xanom")),  # three words over two columns
])
def test_a_text_under_a_rule_not_a_word_over_each_column_stays_the_spanners(under):
    grid = csrparse.parse_wide(text(sets_page(under)), "99-1.01", {"stub": 0})
    words = under.split()
    assert [spanner["label"] for spanner in grid["spanners"]] == [
        "Set One " + " ".join(words[:len(words) // 2]),
        "Set Two " + " ".join(words[len(words) // 2:])]
    assert [column["label"] for column in grid["columns"]] == ["Arm", "Low", "High"] * 2


def test_a_text_over_the_rule_with_a_word_over_each_column_stays_its_spanner():
    over = at((15, "Setting Ones"), (41, "Setting Twos"))
    grid = csrparse.parse_wide(text(sets_page(UNDER, over)), "99-1.01", {"stub": 0})
    assert [spanner["label"] for spanner in grid["spanners"]] == ["Setting Ones",
                                                                  "Setting Twos"]
    assert [column["label"] for column in grid["columns"]] == ["Arm", "Xanom Low",
                                                               "Xanom High"] * 2


def test_the_marker_of_a_row_label_is_its_label_with_the_reading_stub_0():
    page_ = text(sets_page(UNDER))
    with pytest.raises(csrparse.CsrError, match="more cells than the header has columns"):
        csrparse.parse_wide(page_, "99-1.01")


# ---- real-4a: a header without rules, a heading that ends in a colon, a broken word ---------


def test_words_over_a_column_each_are_its_labels_on_a_header_without_rules():
    """14-1.02 prints the first word of two arms' labels once over each, with no rule."""
    lines = [at((0, "Study: TOY01"), (60, "Page 1 of 1")), at((0, "Population: Everyone")),
             at((30, "Table 99-1.01")), at((25, "Summary of Toy Values")), "",
             at((22, "Xanom Xanom")),
             at((15, "Arm"), (23, "Low"), (30, "High")),
             at((15, "(N=4)"), (22, "(N=3)"), (30, "(N=2)")), "",
             at((2, "Visits n"), (17, "4"), (24, "3"), (32, "2")), "",
             at((0, "Source: toy.sas"))]
    grid = csrparse.parse_wide(text(lines), "99-1.01", {"stub": 0})
    assert [column["label"] for column in grid["columns"]] == ["Arm", "Xanom Low", "Xanom High"]
    assert grid["spanners"] == []


def test_a_line_that_ends_in_a_colon_is_a_heading_without_cells():
    """14-1.02: a heading runs on into the first column and ends in a number and a colon."""
    rows = [at((2, "Day 1"), (16, "10 5.1 ( 1.20)"), (38, "12"), (43, "6.3 ( 2.01)")),
            at((2, "Reasons to stop (before Day 8):")),
            at((2, "Day 8"), (17, "9 5.4 ( 1.31)"), (38, "11"), (43, "6.0 ( 1.95)"))]
    grid = csrparse.parse_wide(text(page(rows=rows)), "99-1.01")
    assert grid["lines"] == [
        {"label": "Day 1", "cells": ["10", "5.1 ( 1.20)", "12", "6.3 ( 2.01)"]},
        {"label": "Reasons to stop (before Day 8):", "cells": None},
        {"label": "Day 8", "cells": ["9", "5.4 ( 1.31)", "11", "6.0 ( 1.95)"]}]


@pytest.mark.parametrize(("notes", "joined"), [
    (["[1] Tests by the chi-", "square test."], "[1] Tests by the chi-square test."),
    (["[1] Ranges 1 -", "5 days."], "[1] Ranges 1 - 5 days."),
])
def test_a_footnote_broken_at_a_hyphen_goes_on_without_a_blank(notes, joined):
    grid = csrparse.parse_wide(text(page(notes=notes)), "99-1.01")
    assert grid["footnotes"] == [joined]


def test_completeness_counts_a_word_joined_at_its_hyphen_as_its_pieces():
    page_ = text(page(notes=["[1] A follow-up by the chi-", "square test."]))
    grid = csrparse.parse_wide(page_, "99-1.01")
    assert csrparse.completeness(page_, grid) == []
    assert grid["footnotes"] == ["[1] A follow-up by the chi-square test."]
    dropped = {**grid, "footnotes": ["[1] A follow-up by the chi- test."]}
    assert csrparse.completeness(page_, dropped) == [
        "1 words of the page (0 with a digit) are in no field of the parsed grid: 1 other "
        "words, not shown"]
