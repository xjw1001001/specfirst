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
# A footnote, or a note: a line that begins with the word, with a colon (CSR Table
# 14-3.11, in the place of footnotes) or without (14-3.07; ADR-053).
_FOOTNOTE = re.compile(r"^(\[\d+\]|Note\b)")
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
    for spanner in grid.get("spanners", []):  # format 2
        texts += [spanner["label"] or "", spanner["count"] or "", spanner["rule"] or ""]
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


_HYPHENED = re.compile(r"(?<=[A-Za-z]-)(?=[A-Za-z])")  # where a word goes on after a hyphen


def completeness(text: str, grid: dict) -> list[str]:
    """Why a parsed grid is not the whole page; nothing when it is (module docstring).

    The words of the page are counted from its text alone, by blanks, and the
    words of the grid from its fields: each word of the page must stand in the
    grid as often as on the page."""
    page = Counter(piece for line in text.splitlines() for word in line.split()
                   for piece in _HYPHENED.split(word))
    parsed: Counter = Counter()
    for word, count in grid_words(grid).items():  # a word joined at its hyphen (real-4a)
        for piece in _HYPHENED.split(word):
            parsed[piece] += count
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


# ---- format 2: a table over pages, or a page read with a reading (ADR-044) ------------

WIDE = 2  # the format of a grid of the wide reader
# The readings (ADR-044, decision 3): what the text alone does not settle, each a
# number or numbers, never the CSR's words. `words`: the number of words of each
# column label of the lowest header line, left to right (a label of two words that
# stand one blank apart, as two labels do); `stub`: how many labels of the lowest header
# line stand over the row labels (0: none; the row labels are then the text left of
# the first column, a number in it included); `footnotes`: how many lines above the
# source line are a footnote without a marker.
READINGS = ("footnotes", "stub", "words")
# A count as the CSR printed it: a doubled bracket is read, never corrected (ADR-044,
# decision 3; compared under ADR-032's proof `as_printed`).
_PRINTED_COUNT = re.compile(r"\(+N=\s*\d+\)+")
# A rule of a header: underscores or hyphens, or a text framed by hyphens.
_RULE = re.compile(r"^(?:_+|-+|-{2,}.*-{2,})$")
_NUMBER = re.compile(r"^[<>]?[-+]?\d")
# A word that starts a value: a sign or a bound, a bracket, then a digit or a point.
_VALUE = re.compile(r"^[-+<>]?[(\[]?[.\d]")
_NOTE = re.compile(r"^(?:\[\d+\]|Note:|NOTE:|NOTES:)")
_BOX = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="[\d.]+">'
                  r"([^<]*)</word>")
_PAGE_OF = re.compile(r"\bPage\s+(\d+)\s+of\s+(\d+)\b")
# What every page of a table repeats, and the joined grid holds once.
_SAME = ("titles", "population", "stub", "columns", "spanners", "footnotes", "source")
# The tolerances of a page's boxes, fixed (ADR-044, second amendment of 2026-12-13,
# item 2). A word whose width per character stands more than 2% from the page's pitch
# refuses the page (on the CSR's 86 pages of the wide reader: 0.2% at most). Words less
# than a point apart in height stand on one line (the CSR's: 0.06 points at most). A step
# between two lines of at most 1.25 times the page's smallest is the next line, of 1.75
# times or more one empty line, and a step between refuses the page (the CSR's: 1.10 at
# most, 2.01 at least); how many lines a gap would hold is not read.
_PITCH_SLACK = 0.02
_ONE_HEIGHT = 1.0
_NEXT_LINE = 1.25
_GAP = 1.75


def reading_problems(reading: object) -> list[str]:
    """Why `reading` is not a reading of ADR-044's closed set; nothing when it is."""
    if not isinstance(reading, dict):
        return ["a reading is a mapping of 'footnotes', 'stub' and 'words'"]

    def count(value: object, least: int) -> bool:
        return isinstance(value, int) and not isinstance(value, bool) and value >= least

    problems = [f"the reading has no option '{key}'" for key in sorted(map(str, reading))
                if key not in READINGS]
    if "footnotes" in reading and not count(reading["footnotes"], 1):
        problems.append("the reading's 'footnotes' is a number of lines, 1 or more")
    if "stub" in reading and not count(reading["stub"], 0):
        problems.append("the reading's 'stub' is a number of labels, 0 or more")
    if "words" in reading and (not isinstance(reading["words"], list) or not reading["words"]
                               or not all(count(value, 1) for value in reading["words"])):
        problems.append("the reading's 'words' lists the number of words of each column "
                        "label, each 1 or more")
    return problems


def page_boxes(pdf: Path, page: int) -> str:
    """The words of one page of a PDF with their boxes, by poppler's pdftotext -bbox."""
    if shutil.which("pdftotext") is None:
        raise CsrError("pdftotext is not installed; it comes with poppler")
    done = subprocess.run(["pdftotext", "-bbox", "-f", str(page), "-l", str(page), str(pdf),
                           "-"], capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    if done.returncode != 0:
        raise CsrError(f"pdftotext exited {done.returncode}: {done.stderr.strip()}")
    return done.stdout


def printed_text(boxes: str) -> str:
    """A page as the CSR printed it, from its words' boxes (`page_boxes`).

    The CSR is set in one fixed-pitch font, and pdftotext -layout places its
    columns by guesswork: it joins cells by one blank and sets rules and labels
    at other widths. Here every word keeps its own place: the pitch is the width
    of a character (the same in every word within `_PITCH_SLACK`, or the page is
    refused), a line holds the words that stand at one height, one empty line
    stands where the step between two lines is `_GAP` times the page's smallest or
    more (a step between `_NEXT_LINE` and `_GAP` times refuses the page), and a word
    starts at its distance from the page's left edge in characters, one blank after
    the word before it at least. The words are poppler's own; completeness counts
    them, so a word whose box the reader cannot read refuses the page (the final review of
    real-4, R1; ADR-044, amendment (2), item 2)."""
    import html
    import statistics

    read = _BOX.findall(boxes)
    given = boxes.count("<word ")
    if len(read) != given:
        raise CsrError(f"of poppler's {given} words on the page the reader reads {len(read)}: "
                       "a word whose box it cannot read is a problem of the page")
    words = [(float(x0), float(y0), float(x1), html.unescape(word))
             for x0, y0, x1, word in read]
    words = [word for word in words if word[3]]
    if not words:
        return ""
    widths = [(x1 - x0) / len(word) for x0, _, x1, word in words]
    pitch = statistics.median(widths)
    odd = sum(abs(width - pitch) > _PITCH_SLACK * pitch for width in widths)
    if odd:
        raise CsrError(f"the page is not set in one pitch: {odd} words of another width")
    rows: list[tuple[float, list[tuple[float, str]]]] = []
    for x0, y0, _, word in sorted(words, key=lambda item: (item[1], item[0])):
        if rows and abs(y0 - rows[-1][0]) < _ONE_HEIGHT:
            rows[-1][1].append((x0, word))
        else:
            rows.append((y0, [(x0, word)]))
    step = min((later[0] - row[0] for row, later in zip(rows, rows[1:], strict=False)),
               default=1.0)
    left = min(x0 for x0, *_ in words)
    lines: list[str] = []
    for number, (y0, row) in enumerate(rows):
        if number:
            times = (y0 - rows[number - 1][0]) / step
            if _NEXT_LINE < times < _GAP:
                raise CsrError(f"the step above line {len(lines) + 1} is {times:.2f} times the "
                               f"page's smallest: neither the next line (at most {_NEXT_LINE}) "
                               f"nor a gap (at least {_GAP})")
            if times >= _GAP:
                lines.append("")
        line = ""
        for x0, word in sorted(row):
            place = max(round((x0 - left) / pitch), len(line) + 1 if line else 0)
            line = line.ljust(place) + word
        lines.append(line)
    return "\n".join(lines) + "\n"


def _words(line: str, start: int, end: int) -> list[tuple[int, int, str]]:
    return [(match.start() + start, match.end() + start, match.group())
            for match in re.finditer(r"\S+", line[start:end])]


def _wide_tokens(line: str) -> list[tuple[int, int, str]]:
    """The texts of a line that stand apart by two blanks; rules one blank apart are each
    a text of their own."""
    found = []
    for start, end, text in _tokens(line):
        parts = _words(line, start, end)
        whole = len(parts) > 1 and all(_RULE.match(word) for _, _, word in parts)
        found += parts if whole else [(start, end, text)]
    return found


def _header_tokens(line: str, first: int) -> list[tuple[int, int, str]]:
    """The texts of a header line: the words over the row labels apart from those over the
    columns (`first`: where the first column's place starts), and a count apart from the
    label it is joined to."""
    split = []
    for start, end, text in _wide_tokens(line):
        parts = _words(line, start, end)
        left = [word for word in parts if word[1] < first]
        if left and len(left) < len(parts):
            split += [(left[0][0], left[-1][1], " ".join(word for *_, word in left)),
                      (parts[len(left)][0], end,
                       " ".join(word for *_, word in parts[len(left):]))]
        else:
            split.append((start, end, text))
    found = []
    for start, end, text in split:
        match = _PRINTED_COUNT.search(text)
        if not match or match.group() == text:
            found.append((start, end, text))
            continue
        for a, b in ((0, match.start()), (match.start(), match.end()), (match.end(), len(text))):
            piece = text[a:b]
            if piece.strip():
                lead = len(piece) - len(piece.lstrip())
                found.append((start + a + lead, start + a + lead + len(piece.strip()),
                              piece.strip()))
    return found


def _overlaps(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def _distance(place: tuple[int, int], start: int, end: int) -> float:
    middle = (start + end) / 2
    if place[0] <= middle < place[1]:
        return 0.0
    return min(abs(middle - place[0]), abs(middle - place[1]))


def _depth(word: str) -> int:
    return sum(word.count(opening) - word.count(closing) for opening, closing in ("()", "[]"))


def _columns_of(places: list[tuple[int, int]], items: list[tuple[int, int, str, int]],
                heading: str, number: int) -> list[int]:
    """The column of each word of a line's cells, left to right, the nearest to the
    columns' places in all (a word's distance to its column's place, 0 inside it): the
    words of a text in one column or in neighbouring ones (a cut costs one character),
    two texts never in one column but inside an open bracket (pdftotext gives
    "( 8.18)" as two texts at times), no cut inside an open bracket.
    `items`: (start, end, word, the start of its text)."""
    inf = float("inf")
    cost = [[_distance(place, *items[0][:2]) for place in places]]
    back: list[list[int]] = []
    depth = max(0, _depth(items[0][2]))
    for at in range(1, len(items)):
        same = items[at][3] == items[at - 1][3]
        row, came = [], []
        for column, place in enumerate(places):
            if depth > 0:
                options = [(cost[-1][column], column)]
            elif same:
                options = [(cost[-1][before] + (1.0 if before != column else 0.0), before)
                           for before in range(column + 1)]
            else:
                options = [(cost[-1][before], before) for before in range(column)]
            best = min(options, key=lambda option: (option[0], -option[1])) if options \
                else (inf, 0)
            row.append(best[0] + _distance(place, *items[at][:2]))
            came.append(best[1])
        cost.append(row)
        back.append(came)
        depth = max(0, depth + _depth(items[at][2]))
    column = min(range(len(places)), key=lambda column: (cost[-1][column], column))
    if cost[-1][column] == inf:
        raise CsrError(f"{heading}, line {number}: more cells than the header has columns")
    found = [column]
    for came in reversed(back):
        column = came[column]
        found.append(column)
    return found[::-1]


def parse_wide(text: str, table: str, reading: dict | None = None) -> dict:
    """The grid of the table `table` on one page of text, as `printed_text` gives it
    (ADR-044, decision 3): format 2, with the spanners of the header.

    The header runs from the first line under the titles to an empty line, or to
    the line before the first that has a number after its first text. Its lowest
    line that is not a rule gives the columns, by the places of its labels (a
    label of two words one blank apart is one label, unless the reading's
    `words` says otherwise); its labels left of the first count or rule, or over
    a label of the lines above that stands there, are the fields of the row
    labels (the reading's `stub` names how many). A rule groups the columns under
    most of it; a text over a rule is the label of the rule's spanner; a text under
    the last rule over two columns or more whose words each stand over a column of
    their own is the labels of those columns, a word each (14-4.01: the first word
    of two arms' labels under their analysis set's rule; real-4, K3); a count is
    a count wherever it stands, the column's or the spanner's. A line of the body
    is its row label (the texts that start left of the first column, up to the
    first word that starts a value and stands over no field of the row labels)
    and its cells, each word in the column `_columns_of` gives it. Raises
    CsrError when a word of the page has no field (`completeness`)."""
    reading = {} if reading is None else reading
    problems = reading_problems(reading)
    if problems:
        raise CsrError("; ".join(problems))
    lines = text.splitlines()
    heading = f"Table {table}"
    at = next((n for n, line in enumerate(lines) if line.strip() == heading), None)
    if at is None:
        raise CsrError(f"the page has no line '{heading}'")
    first_label = next((n for n in range(at + 1, len(lines)) if not lines[n].strip()), None)
    top = None if first_label is None else next(
        (n for n in range(first_label, len(lines)) if lines[n].strip()), None)
    if top is None:
        raise CsrError(f"{heading}: no header under the titles")
    titles = [heading] + [_joined(lines[n]) for n in range(at + 1, first_label)]
    end = top + 1
    while end < len(lines) and lines[end].strip() and not any(
            _NUMBER.match(token) for _, _, token in _wide_tokens(lines[end])[1:]):
        end += 1
    head = [n for n in range(top, end) if lines[n].strip()]
    ruled = {n for n in head if all(_RULE.match(token) for _, _, token in _wide_tokens(lines[n]))}
    low = max((n for n in head if n not in ruled), default=None)
    if low is None:
        raise CsrError(f"{heading}: the header has no line of labels")
    above = [n for n in head if n != low]
    low_tokens = _wide_tokens(lines[low])
    # The fields of the row labels, and the columns' places.
    if "stub" in reading:
        if reading["stub"] >= len(low_tokens):
            raise CsrError(f"{heading}: the reading names {reading['stub']} labels over the "
                           f"row labels; the lowest header line has {len(low_tokens)}")
        edge = low_tokens[reading["stub"]][0]
        stub = low_tokens[:reading["stub"]]
        rest = low_tokens[reading["stub"]:]
    else:
        edge = min([start for n in head for start, _, token in _wide_tokens(lines[n])
                    if _PRINTED_COUNT.search(token) or _RULE.match(token)] or [len(lines[low])])
    stub_head = [(start, end_) for n in above for start, end_, _ in _wide_tokens(lines[n])
                 if end_ <= edge]
    if "stub" not in reading:
        stub = [token for token in low_tokens if token[1] <= edge or any(
            _overlaps(token[:2], over) for over in stub_head)]
        rest = [token for token in low_tokens if token not in stub]
    places = [(start, end_, _words(lines[low], start, end_)) for start, end_, _ in rest]
    if "words" in reading:
        found = [word for _, _, words in places for word in words]
        if sum(reading["words"]) != len(found):
            raise CsrError(f"{heading}: the reading names {sum(reading['words'])} words of "
                           f"column labels; the lowest header line has {len(found)}")
        places, taken = [], 0
        for count in reading["words"]:
            part = found[taken:taken + count]
            places.append((part[0][0], part[-1][1], part))
            taken += count
    if not places:
        raise CsrError(f"{heading}, line {low + 1}: the lowest header line has no column label")
    first = places[0][0]
    k = len(places)
    labels: list[list[str]] = [[] for _ in places]  # the labels above the lowest line
    lowest, counts = [], [None] * k
    for number, (_, _, words) in enumerate(places):
        label = " ".join(word for *_, word in words)
        match = _PRINTED_COUNT.search(label)
        if match:
            counts[number] = match.group()
            label = " ".join((label[:match.start()] + " " + label[match.end():]).split())
        lowest.append(label)
    stub_labels: list[list[str]] = [[] for _ in stub]
    rules = sorted({(start, end_) for n in above for start, end_, token in _wide_tokens(lines[n])
                    if _RULE.match(token)})
    last_rule = max((n for n in above if any(_RULE.match(token) for *_, token in
                                             _wide_tokens(lines[n]))), default=-1)
    # A column's group: its own number, or k + the number of the rule over most of it; a
    # text over two columns or more of no group, a spanner of its own (first, last).
    group: list[int | tuple[int, int]] = list(range(k))
    for number, (start, end_, _) in enumerate(places):
        cover = max(((min(e, end_) - max(s, start), -rule) for rule, (s, e) in enumerate(rules)),
                    default=(0, 0))
        if cover[0] > 0:
            group[number] = k - cover[1]
    members: dict[int | tuple[int, int], list[int]] = {}
    for number, owner in enumerate(group):
        members.setdefault(owner, []).append(number)
    spans: dict[int | tuple[int, int], dict] = {}

    def spanner(owner: int | tuple[int, int]) -> dict:
        return spans.setdefault(owner, {"label": [], "count": None, "rule": []})

    for n in above:
        for start, end_, token in _header_tokens(lines[n], first):
            centre = (start + end_) / 2
            if _RULE.match(token):
                owner = k + rules.index((start, end_))
                if owner not in members:
                    raise CsrError(f"{heading}, line {n + 1}: a rule over no column")
                spanner(owner)["rule"].append(token)
                continue
            hit = [number for number, place in enumerate(places)
                   if _overlaps((start, end_), place[:2])]
            if n > last_rule and len(hit) >= 2 and not _PRINTED_COUNT.search(token):
                # under the last rule (or with none), a word over each of its columns
                # (real-4, K3)
                words = _words(lines[n], start, end_)
                over = [[number for number in hit if _overlaps(word[:2], places[number][:2])]
                        for word in words]
                if len(words) == len(hit) and all(len(one) == 1 for one in over) and len(
                        {one[0] for one in over}) == len(words):
                    for (*_, word), (column,) in zip(words, over, strict=True):
                        labels[column].append(word)
                    continue
            if n < last_rule:  # a text over a rule labels the rule's spanner
                owner = next((k + rule for rule, (s, e) in enumerate(rules)
                              if s - 2 <= centre < e + 2), None)
                if owner in members:
                    hit = members[owner] * 2
            if not hit and end_ <= first:
                if not stub:
                    raise CsrError(f"{heading}, line {n + 1}: a text over no column and no "
                                   "field of the row labels")
                near = min(range(len(stub)),
                           key=lambda field: abs((stub[field][0] + stub[field][1]) / 2 - centre))
                stub_labels[near].append(token)
                continue
            inside = [number for number in hit if places[number][0] <= centre < places[number][1]]
            if len(hit) < 2 and inside and not _PRINTED_COUNT.fullmatch(token):
                kind, where = "column", inside[0]
            else:
                owner = group[hit[0]] if hit else group[min(
                    range(k), key=lambda number: abs((places[number][0] + places[number][1]) / 2
                                                     - centre))]
                if len(members[owner]) < 2 and len(set(hit)) >= 2:  # a spanner of its own
                    owner = (min(hit), max(hit))
                    members.setdefault(owner, list(range(min(hit), max(hit) + 1)))
                kind, where = ("spanner", owner) if len(members[owner]) >= 2 else (
                    "column", members[owner][0])
            if _PRINTED_COUNT.fullmatch(token):
                if kind == "column":
                    if counts[where] is not None:
                        raise CsrError(f"{heading}, line {n + 1}: two counts over column "
                                       f"{where + 1}")
                    counts[where] = token
                else:
                    if spanner(where)["count"] is not None:
                        raise CsrError(f"{heading}, line {n + 1}: two counts over one spanner")
                    spanner(where)["count"] = token
            elif kind == "column":
                labels[where].append(token)
            else:
                spanner(where)["label"].append(token)
    spanners = [{"label": " ".join(made["label"]) or None, "count": made["count"],
                 "rule": " ".join(made["rule"]) or None,
                 "columns": [members[owner][0] + 1, members[owner][-1] + 1]}
                for owner, made in sorted(spans.items(), key=lambda item: members[item[0]][0])]
    # The body.
    margin = first - 1
    fields = [(start - 1, end_ + 1) for start, end_, _ in stub] + [
        (start - 1, end_ + 1) for start, end_ in stub_head]
    left_only = not fields and "stub" in reading

    def in_row_labels(word: tuple[int, int, str]) -> bool:
        """Under a header text over the row labels, or left of one (a number in a label
        longer than that text: CSR Table 14-6.06; ADR-053)."""
        if left_only:
            return word[1] <= margin
        return any(_overlaps(word[:2], field) or word[1] <= field[0] for field in fields)

    source_at = next((n for n in range(end, len(lines))
                      if lines[n].strip().startswith(_SOURCE)), len(lines))
    noted = None
    if "footnotes" in reading:
        filled = [n for n in range(end, source_at) if lines[n].strip()]
        if reading["footnotes"] > len(filled):
            raise CsrError(f"{heading}: the reading names {reading['footnotes']} lines of "
                           f"footnote; the body has {len(filled)}")
        noted = filled[-reading["footnotes"]]
    body, footnotes = [], []
    source, after = None, []
    for n in range(end, len(lines)):
        line = lines[n]
        if not line.strip():
            continue
        if source is not None:
            after.append(n)
            continue
        if line.strip().startswith(_SOURCE):
            source = " ".join(line.split()[1:])
            continue
        if _NOTE.match(line.strip()) or n == noted or footnotes:
            if _NOTE.match(line.strip()) or n == noted:
                footnotes.append(_joined(line))
            else:  # a word broken at its hyphen goes on without a blank (real-4a)
                footnotes[-1] += ("" if re.search(r"[A-Za-z]-$", footnotes[-1]) else " ") + (
                    _joined(line))
            continue
        if line.rstrip().endswith(":"):  # a heading, which no value ends (real-4a)
            body.append({"label": " ".join(line.split()), "cells": None})
            continue
        named, items = [], []
        for start, end_, _ in _wide_tokens(line):
            parts = _words(line, start, end_)
            if start < margin and not items:
                cut = next((number for number, word in enumerate(parts)
                            if _VALUE.match(word[2]) and not in_row_labels(word)), len(parts))
                if cut:
                    named.append(" ".join(word for *_, word in parts[:cut]))
                parts = parts[cut:]
            items += [(word_start, word_end, word, start) for word_start, word_end, word in parts]
        if not named:
            raise CsrError(f"{heading}, line {n + 1}: no row label")
        cells: list[list[str]] = [[] for _ in places]
        if items:
            for (*_, word, _), column in zip(items, _columns_of([p[:2] for p in places], items,
                                                                heading, n + 1),
                                             strict=True):
                cells[column].append(word)
        texts = [" ".join(cell) or None for cell in cells]
        body.append({"label": " ".join(named),
                     "cells": None if all(cell is None for cell in texts) else texts})
    if not body:
        raise CsrError(f"{heading}: no line under the header")
    if after:
        raise CsrError(f"{heading}: the page has text after the table's source line (line "
                       f"{after[0] + 1}): it holds more than the table")
    population, header = None, []
    for line in lines[:at]:
        if not line.strip():
            continue
        if population is None and line.strip().startswith(_POPULATION):
            population = " ".join(line.split()[1:])
        else:
            header.append(_joined(line))
    grid = {"reference": WIDE, "table": table, "header": header, "titles": titles,
            "population": population,
            "stub": " ".join(" ".join([*above_, field[2]]) for above_, field in
                             zip(stub_labels, stub, strict=True)) or None,
            "columns": [{"label": " ".join(part for part in [*above_, label] if part),
                         "count": count}
                        for above_, label, count in zip(labels, lowest, counts, strict=True)],
            "spanners": spanners, "lines": body, "footnotes": footnotes, "source": source}
    problems = completeness(text, grid)
    if problems:
        raise CsrError(f"{heading}: the parsed grid is not the whole page: "
                       + "; ".join(problems))
    return grid


def _page_of(header: list[str]) -> tuple[int, int] | None:
    found = [match for line in header for match in _PAGE_OF.finditer(line)]
    return (int(found[0].group(1)), int(found[0].group(2))) if len(found) == 1 else None


def join(grids: list[dict], first: int, reading: dict) -> dict:
    """The grid of a table over the pages first, first + 1, ...: each page's grid of
    `parse_wide`, complete on its own, in page order. The header of each page is kept
    per page; the titles, the population line, the row labels' header, the columns and
    spanners, the footnotes and the source line must be the same on every page and are
    held once; the lines of the body follow each other. The pages read must be the whole
    table, in order: over two pages or more, every page's header numbers it ("Page 2 of
    16"), or the table is refused; the numbers run from 1, and the last page's total is
    the number of pages read (a page of its own may name no number)."""
    one = grids[0]
    problems = [f"page {first + number}: {key} differ from page {first}'s"
                for number, grid in enumerate(grids[1:], start=1)
                for key in _SAME if grid.get(key) != one.get(key)]
    numbered = [_page_of(grid["header"]) for grid in grids]
    if len(grids) > 1 and not all(numbered):
        problems.append("a table over pages is read only where every page's header numbers "
                        "it; " + ", ".join(f"page {first + number}" for number, seen
                                           in enumerate(numbered) if not seen)
                        + " has no page number")
    elif all(numbered):  # the totals of other pages may be misprinted (14-6.02)
        problems += [f"page {first + number}: its header numbers it {seen[0]}, not "
                     f"{number + 1}" for number, seen in enumerate(numbered)
                     if seen[0] != number + 1]
        if numbered[-1][1] != len(grids):
            problems.append(f"the last page read says the table has {numbered[-1][1]} pages; "
                            f"{len(grids)} are read")
    if problems:
        raise CsrError(f"Table {one['table']}: " + "; ".join(problems))
    return {"reference": WIDE, "table": one["table"], "pages": [first, first + len(grids) - 1],
            "reading": reading, "headers": [grid["header"] for grid in grids],
            "titles": one["titles"], "population": one["population"], "stub": one["stub"],
            "columns": one["columns"], "spanners": one["spanners"],
            "lines": [line for grid in grids for line in grid["lines"]],
            "footnotes": one["footnotes"], "source": one["source"]}


def read_reference(pdf: Path, table: str, first: int, last: int | None = None,
                   reading: dict | None = None) -> dict:
    """The reference grid of a table of a CSR: on one page without a reading (None), as
    `read_table` reads it (format 1, byte for byte, ADR-044's amendment); on the pages
    first to last, or with a reading, {} included, by the wide reader (format 2)."""
    if last is None and reading is None:
        return read_table(pdf, first, table)
    last = first if last is None else last
    if last < first:
        raise CsrError(f"Table {table}: pages {first} to {last}: the last page is before the "
                       "first")
    grids = []
    for page in range(first, last + 1):
        try:
            grids.append(parse_wide(printed_text(page_boxes(pdf, page)), table, reading))
        except CsrError as error:
            raise CsrError(f"page {page}: {error}") from error
    return join(grids, first, dict(reading or {}))
