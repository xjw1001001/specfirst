"""The parser of a CSR table: a page of text into a reference grid, held to be complete.

PLAN.md sections 4.8 and 13.3, ADR-012 (decision 3), ADR-015 and ADR-032
(decision 5). A table of the clinical study report is a reference: what the
study really printed. Its page is turned into text by poppler's pdftotext with
-layout, as evidence E24 and E25 did, and that text is parsed into a reference
grid: the titles, the column labels with the count under each, and the lines
of the body, each a label with one cell per column (a line without cells is a
section heading). Footnotes are kept as lines of text. Since real-5b a page
may have a column without a count to the right of the counted ones (CSR Table
14-3.13: "p-value [1]"), a text left of the counts on their line (the header
of the row labels, "Assessment"), and a line with two labels, the section
heading and the row label ("Week 8" and "n"), read as a heading line and a row.

This module is the parser and nothing else, so that its bytes can be hashed:
a reference record of a kit names the parser that read the page by the SHA-256
of this file (`parser_sha256`) and poppler's version (`poppler_version`), and
the parsed grid by the SHA-256 of its canonical JSON (`grid_sha256`). A change
of this file is a change of the parser: `specfirst check` then asks for a
re-pin (specfirst.machine.references; issue #39).

Completeness (issue #43, item 5). Every line of the page has a place in the
parsed grid: the lines above the table's number are the population line or
the page's header; the lines from the table's number to its source line are
titles, column labels, counts, body lines and footnotes; the source line (the
producing program) is a field of its own; and nothing may follow it.
`completeness` holds that every word of the page stands in exactly one field
of the grid, the same words the same number of times, by counting the words
of the page again without the parser's own reading of them. A column, a row or
a footnote that the parser drops fails the parse (`read_table`, `parse`),
before any comparison.

CSR content is CDISC material (rule 4 of section 2.1). A reference grid is
written into an ignored folder of the checkout (build/csr/<kit>/), never into
the fetch cache, whose check fails on any added file, and never into git. It
is parsed again from the pinned PDF on every run of the check.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path

FORMAT = 1  # 1: the page's header, the source line (ADR-032); 0: before
_COUNT = re.compile(r"\(N=\s*\d+\)")
_TOKEN = re.compile(r"\S+(?: \S+)*")  # words joined by single blanks
# A footnote, or a note in the place of footnotes (CSR Table 14-3.11).
_FOOTNOTE = re.compile(r"^(\[\d+\]|Note:)")
_POPULATION = "Population:"
_SOURCE = "Source:"
# How many words that have no field are shown by name.
_SHOWN = 12


class CsrError(ValueError):
    """The page cannot be read as a table."""


def page_text(pdf: Path, page: int | None) -> str:
    """One page of a PDF as text, or the whole document for page None, by poppler's
    pdftotext with -layout (lesson 3)."""
    if shutil.which("pdftotext") is None:
        raise CsrError("pdftotext is not installed; it comes with poppler")
    pages = [] if page is None else ["-f", str(page), "-l", str(page)]
    done = subprocess.run(["pdftotext", "-layout", *pages, str(pdf), "-"], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0:
        raise CsrError(f"pdftotext exited {done.returncode}: {done.stderr.strip()}")
    return done.stdout


def poppler_version() -> str:
    """The version of the pdftotext that reads the pages ("24.02.0"), "" when not installed."""
    if shutil.which("pdftotext") is None:
        return ""
    done = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    found = re.search(r"pdftotext version (\S+)", done.stderr + done.stdout)
    return found.group(1) if found else ""


def parser_sha256() -> str:
    """The SHA-256 of this file: the parser a reference record names (ADR-032, decision 6).

    Line ends are counted as LF, which .gitattributes keeps in every checkout."""
    import hashlib

    data = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def grid_sha256(grid: dict) -> str:
    """The SHA-256 of the canonical JSON of a parsed grid: what a reference record pins."""
    from specfirst.machine.canonical import content_hash

    return content_hash(grid)


def _tokens(line: str) -> list[tuple[int, int, str]]:
    """The texts of a line that stand apart by two blanks or more, with their place."""
    return [(match.start(), match.end(), match.group()) for match in _TOKEN.finditer(line)]


def _nearest(centres: list[float], start: int, end: int) -> int:
    middle = (start + end) / 2
    return min(range(len(centres)), key=lambda number: abs(centres[number] - middle))


def squeeze(text: str) -> str:
    """A text without blanks: how labels, titles and cells are compared."""
    return "".join(text.split())


def _joined(line: str) -> str:
    return " ".join(line.split())


def parse(text: str, table: str) -> dict:
    """The reference grid of the table `table` ("14-3.01") on a page of text.

    Raises CsrError when the page is no such table, and when a word of the page
    has no field in the grid (`completeness`)."""
    lines = text.splitlines()
    heading = f"Table {table}"
    at = next((n for n, line in enumerate(lines) if line.strip() == heading), None)
    if at is None:
        raise CsrError(f"the page has no line '{heading}'")
    counts_at = next((n for n in range(at + 1, len(lines)) if _COUNT.search(lines[n])), None)
    if counts_at is None:
        raise CsrError(f"{heading}: no line with the counts of the columns, (N=...)")
    counts = [(match.start(), match.end(), match.group()) for match in
              _COUNT.finditer(lines[counts_at])]
    # The other texts of the line of counts: left of the counts, the header of the row
    # labels; right of them, a column without a count, the text its label ends with.
    first_count, last_count = counts[0][0], counts[-1][1]
    stub, extra = [], []
    for start, end, token in _tokens(lines[counts_at]):
        if _COUNT.fullmatch(token):
            continue
        if end <= first_count:
            stub.append(token)
        elif start >= last_count:
            extra.append((start, end, token))
        else:
            raise CsrError(f"{heading}: the line of counts has {token!r} between two counts")
    centres = [(start + end) / 2 for start, end, _ in counts + extra]
    # The titles: the table's own line and the lines under it, up to the first empty
    # line; the column labels: the lines from there to the counts.
    first_label = next((n for n in range(at + 1, counts_at) if not lines[n].strip()), counts_at)
    titles = [heading] + [_joined(lines[n]) for n in range(at + 1, first_label)]
    labels: list[list[str]] = [[] for _ in centres]
    for n in range(first_label, counts_at):
        for start, end, token in _tokens(lines[n]):
            labels[_nearest(centres, start, end)].append(token)
    for number, (_, _, token) in enumerate(extra, start=len(counts)):
        labels[number].append(token)
    columns = [{"label": " ".join(parts), "count": count}
               for parts, count in zip(labels, [count for _, _, count in counts]
                                       + [None] * len(extra), strict=True)]
    body, footnotes = [], []
    source, after = None, []
    margin = first_count - 4
    for n in range(counts_at + 1, len(lines)):
        line = lines[n]
        if not line.strip():
            continue
        if source is not None:  # the source line ends the table
            after.append(_joined(line))
            continue
        if line.strip().startswith(_SOURCE):
            source = " ".join(line.split()[1:])
            continue
        if _FOOTNOTE.match(line.strip()) or footnotes:
            if _FOOTNOTE.match(line.strip()):
                footnotes.append(_joined(line))
            else:
                footnotes[-1] += " " + _joined(line)
            continue
        tokens = _tokens(line)
        cells: list[str | None] = [None] * len(centres)
        named = [token for start, _, token in tokens if start < margin]
        if not named:
            raise CsrError(f"{heading}, line {n + 1}: no row label: {line.strip()!r}")
        if len(named) > 2:
            raise CsrError(f"{heading}, line {n + 1}: more than two labels: {named}")
        if len(named) == 2:  # a section heading on the line of its first row
            body.append({"label": named[0], "cells": None})
        label = named[-1]
        for start, end, token in tokens[len(named):]:
            column = _nearest(centres, start, end)
            if cells[column] is not None:
                raise CsrError(f"{heading}, line {n + 1}: two texts in column {column + 1}")
            cells[column] = token
        # Indentation is not kept: pdftotext places labels a column or two apart.
        body.append({"label": label, "cells": None if all(
            cell is None for cell in cells) else cells})
    if not body:
        raise CsrError(f"{heading}: no line under the column labels")
    if after:
        raise CsrError(f"{heading}: the page has text after the table's source line "
                       f"({after[0]!r}): it holds more than the table")
    # Above the table's number: the population line, and the header of the page.
    population, header = None, []
    for line in lines[:at]:
        if not line.strip():
            continue
        if population is None and line.strip().startswith(_POPULATION):
            population = " ".join(line.split()[1:])
        else:
            header.append(_joined(line))
    grid = {"reference": FORMAT, "table": table, "header": header, "titles": titles,
            "population": population, "stub": " ".join(stub) or None, "columns": columns,
            "lines": body, "footnotes": footnotes, "source": source}
    problems = completeness(text, grid)
    if problems:
        raise CsrError(f"{heading}: the parsed grid is not the whole page: "
                       + "; ".join(problems))
    return grid


def grid_words(grid: dict) -> Counter:
    """Every word of a parsed grid, with the two words the parser reads as names of a
    field ("Population:", "Source:") when the field is there."""
    texts = [*grid.get("header", []), *grid["titles"], grid.get("stub") or ""]
    if grid.get("population") is not None:
        texts += [_POPULATION, grid["population"]]
    if grid.get("source") is not None:
        texts += [_SOURCE, grid["source"]]
    for column in grid["columns"]:
        texts += [column["label"], column["count"] or ""]
    for line in grid["lines"]:
        texts += [line["label"], *(cell or "" for cell in line["cells"] or [])]
    texts += grid["footnotes"]
    return Counter(word for text in texts for word in text.split())


def _said(words: Counter) -> str:
    """The words with a digit, with their number (a dropped column shows as numbers), and
    how many others: a word of the page may be a word of a footnote, which a message never
    shows (rule 4; review of issue #43, F7)."""
    numbers = sorted(word for word in words if any(c.isdigit() for c in word))
    shown = [word if words[word] == 1 else f"{word} (x{words[word]})"
             for word in numbers[:_SHOWN]]
    more = len(numbers) - len(shown)
    others = sum(count for word, count in words.items() if word not in numbers)
    return (", ".join(shown) + (f" and {more} more" if more else "")
            + (f"; {others} other words, not shown" if others else "")).lstrip("; ")


def completeness(text: str, grid: dict) -> list[str]:
    """Why a parsed grid is not the whole page; nothing when it is (module docstring).

    The words of the page are counted from its text alone, by blanks, and the
    words of the grid from its fields: each word of the page must stand in the
    grid as often as on the page."""
    page = Counter(word for line in text.splitlines() for word in line.split())
    parsed = grid_words(grid)
    problems = []
    missing = page - parsed
    if missing:
        numbers = sum(count for word, count in missing.items()
                      if any(c.isdigit() for c in word))
        problems.append(f"{sum(missing.values())} words of the page ({numbers} with a digit) "
                        f"are in no field of the parsed grid: {_said(missing)}")
    added = parsed - page
    if added:
        problems.append(f"{sum(added.values())} words of the parsed grid are not on the page, "
                        f"or stand in two fields: {_said(added)}")
    return problems


def read_table(pdf: Path, page: int, table: str) -> dict:
    """The reference grid of a table, parsed from its page of the PDF."""
    grid = parse(page_text(pdf, page), table)
    grid["page"] = page
    return grid
