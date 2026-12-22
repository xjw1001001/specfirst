"""Issue #43, item 5 (ADR-032, decision 5): the parsed reference is the whole page.

The pages are invented here (no CSR text is in git, rule 4). The check is held
both ways (R5): a page read in full passes, and a column, a footnote or a word
that a parser drops fails the parse before anything is compared.
"""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path

import pytest

from specfirst.machine import csrparse

CENTRES = (40, 60, 80)


def line(label: str, cells=(), indent: int = 4) -> str:
    text = " " * indent + label
    for centre, cell in zip(CENTRES, cells, strict=False):
        if cell is not None:
            text = text.ljust(centre - len(cell) // 2) + cell
    return text


# The page of the issue's example: Placebo, Drug X and Total, 12 numbers in each column.
BODY = [("Baseline", [("n", "10", "11", "21"), ("Mean", "5.1", "5.3", "5.2"),
                      ("SD", "1.20", "1.10", "1.15"), ("Median", "5.0", "5.5", "5.4"),
                      ("Minimum", "2", "3", "2"), ("Maximum", "9", "8", "9")]),
        ("Week 4", [("n", "9", "11", "20"), ("Mean", "4.1", "4.3", "4.2"),
                    ("SD", "1.30", "1.40", "1.35"), ("Median", "4.0", "4.5", "4.4"),
                    ("Minimum", "1", "2", "1"), ("Maximum", "7", "8", "8")])]
PAGE = "\n".join([
    "Protocol: DEMO" + " " * 60 + "Page 1 of 1",
    "Population: Safety",
    " " * 35 + "Table 9-2.01",
    " " * 30 + "Summary of the Score",
    "",
    line("", ("Placebo", "Drug X", "Total"), 0),
    line("", ("(N=10)", "(N=11)", "(N=21)"), 0),
    *[text for section, rows in BODY
      for text in [line(section), *[line(label, cells, 6) for label, *cells in rows]]],
    "",
    "[1] Invented for a test,",
    "continued on the next line.",
    "Source: nowhere.sas  10:00 Monday",
])
TABLE = "9-2.01"


def test_every_line_of_the_page_has_a_field():
    grid = csrparse.parse(PAGE, TABLE)
    assert grid["reference"] == csrparse.FORMAT == 1
    assert grid["header"] == ["Protocol: DEMO Page 1 of 1"]
    assert grid["population"] == "Safety"
    assert grid["source"] == "nowhere.sas 10:00 Monday"
    assert [column["label"] for column in grid["columns"]] == ["Placebo", "Drug X", "Total"]
    assert sum(1 for row in grid["lines"] if row["cells"]) == 12
    assert csrparse.completeness(PAGE, grid) == []
    # A page without a population line and without a source line is a table all the same.
    bare = "\n".join(text for text in PAGE.splitlines()
                     if not text.startswith(("Population:", "Source:")))
    read = csrparse.parse(bare, TABLE)
    assert (read["population"], read["source"]) == (None, None)


def test_a_total_column_that_the_parser_drops_fails_on_its_numbers():
    """The example of the issue: three columns on the page, two in the parsed grid."""
    dropped = copy.deepcopy(csrparse.parse(PAGE, TABLE))
    dropped["columns"].pop()
    for row in dropped["lines"]:
        if row["cells"]:
            row["cells"].pop()
    problems = csrparse.completeness(PAGE, dropped)
    assert len(problems) == 1
    # The label, the count and the 12 numbers of the column.
    assert "14 words of the page (13 with a digit) are in no field" in problems[0]
    assert "(N=21)" in problems[0] and "1.15" in problems[0]


@pytest.mark.parametrize(("change", "message"), [
    (lambda grid: grid["footnotes"].clear(), "10 words of the page"),
    (lambda grid: grid["lines"].pop(), "words of the page"),
    (lambda grid: grid.update(titles=grid["titles"][:1]), "4 words of the page (0 with a digit)"),
    (lambda grid: grid.update(population=None), "2 words of the page"),
    (lambda grid: grid.update(source=None), "4 words of the page"),
    (lambda grid: grid.update(header=[]), "6 words of the page"),
    # a word that stands in two fields, and a word the page does not have
    (lambda grid: grid["lines"][1]["cells"].__setitem__(0, "10 10"), "stand in two fields: 10"),
    (lambda grid: grid["footnotes"].append("[2] Added."), "not on the page"),
])
def test_what_a_parser_drops_or_adds_is_found(change, message):
    grid = copy.deepcopy(csrparse.parse(PAGE, TABLE))
    change(grid)
    problems = csrparse.completeness(PAGE, grid)
    assert problems and message in " ".join(problems)


def test_a_parse_that_loses_a_word_is_refused(monkeypatch):
    """Planted in the parser itself: it drops the last word of a title and of a footnote."""
    monkeypatch.setattr(csrparse, "_joined", lambda text: " ".join(text.split()[:-1]))
    with pytest.raises(csrparse.CsrError, match="the parsed grid is not the whole page"):
        csrparse.parse(PAGE, TABLE)


def test_text_after_the_source_line_is_refused():
    with pytest.raises(csrparse.CsrError, match="after the table's source line"):
        csrparse.parse(PAGE + "\n" + " " * 35 + "Table 9-2.02\n" + line("n", ("1", "2", "3")),
                       TABLE)


def test_the_hashes_a_reference_record_names():
    grid = csrparse.parse(PAGE, TABLE)
    same = dict(reversed(list(copy.deepcopy(grid).items())))  # another order of the keys
    assert csrparse.grid_sha256(grid) == csrparse.grid_sha256(same)
    other = copy.deepcopy(grid)
    other["lines"][1]["cells"][2] = "22"
    assert csrparse.grid_sha256(other) != csrparse.grid_sha256(grid)
    source = Path(csrparse.__file__).read_bytes().replace(b"\r\n", b"\n")
    assert csrparse.parser_sha256() == hashlib.sha256(source).hexdigest()


def test_a_message_never_shows_a_word_of_a_footnote():
    """Review of issue #43, F7: a message of the check names the words with a digit, and
    only counts the others (rule 4: a footnote's words stay out of every log)."""
    grid = copy.deepcopy(csrparse.parse(PAGE, TABLE))
    dropped = list(grid["footnotes"])
    grid["footnotes"].clear()
    [problem] = csrparse.completeness(PAGE, grid)
    listed, _, others = problem.partition(": ")[2].partition("; ")
    words = {word for text in dropped for word in text.split()
             if not any(c.isdigit() for c in word)}
    assert words and not words & set(listed.replace(",", " ").split())
    assert others.endswith("other words, not shown")


@pytest.mark.parametrize(("line_", "own"), [
    ("Note that every number here is made up.", True),
    ("Note: every number here is made up.", True),
    ("Notes of others are not ours.", False),  # a word that only begins with it
    ("and Note that this line goes on.", False),
])
def test_a_line_that_begins_with_the_word_note_is_a_footnote_of_its_own(line_, own):
    """real-5 (ADR-053): with or without a colon; any other line goes on with the note
    before it, as before."""
    page = PAGE.replace("Source: nowhere.sas", line_ + "\nSource: nowhere.sas")
    first = "[1] Invented for a test, continued on the next line."
    assert csrparse.parse(page, TABLE)["footnotes"] == (
        [first, line_] if own else [f"{first} {line_}"])
