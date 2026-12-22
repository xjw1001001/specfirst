"""The wide reader on the CSR's own pages (ADR-044, decisions 2 and 3): thirteen tables of
real-4, each from its pages and its reading. Since the amendment of 2026-12-14 the wide
reader reads all 16; the other three (14-1.01, 14-1.02, 14-4.01) are read from the CSR in
test_real4_real-4a.py. TABLES is not held to kit.yaml's pages and readings; the kit's own
check reads those (the final review of real-4, R7).

Each table is read from the pinned CSR in the fetch cache, every page whole
(completeness), the pages joined; the test holds how many columns, spanners and lines
each table has, and that every cell is one value: a count, a percent, a mean with its
spread in brackets, a p-value. Numbers only: no word of the CSR is in git (rule 4).
Without the fetch cache or poppler's pdftotext the test is skipped; under
SPECFIRST_STRICT=1 (a gate) it fails.
"""

from __future__ import annotations

import os
import re
import shutil

import pytest

from specfirst import gates
from specfirst import kit as kits
from specfirst.machine import csrparse
from specfirst.machine.canonical import sha256_file
from specfirst.paths import cache_dir

AE = {"words": [2, 2, 2, 2, 2]}
# table: first page, last page, reading, columns, spanners, lines
TABLES = {
    "14-1.03": (45, 45, {"words": [1] * 12}, 12, 4, 18),
    "14-2.01": (46, 48, {"stub": 0}, 5, 0, 58),
    "14-3.10": (58, 58, {"stub": 0, "words": [1] * 13}, 13, 1, 21),
    "14-5.01": (63, 78, AE, 5, 1, 295),
    "14-5.02": (79, 79, AE, 5, 1, 5),
    "14-6.01": (80, 94, None, 9, 3, 362),
    "14-6.02": (95, 96, None, 10, 3, 43),
    "14-6.03": (97, 98, None, 10, 3, 43),
    "14-6.04": (99, 131, None, 6, 3, 611),
    "14-7.01": (139, 143, {"stub": 5, "footnotes": 2}, 6, 0, 90),
    "14-7.02": (144, 147, {"stub": 5, "footnotes": 2}, 6, 0, 63),
    "14-7.03": (148, 148, {"stub": 4, "footnotes": 1}, 6, 0, 16),
    "14-7.04": (149, 150, None, 3, 0, 45),
}
_NUMBER = r"-?\d+(?:\.\d+)?"
_PERCENT = r"\d+ ?\( *<?\d+(?:\.\d)?%\)"
CELL = re.compile("^(?:" + "|".join([
    _NUMBER + r"\*?", r"[<>]" + _NUMBER + r"\*?", r"\[\d+\]", _PERCENT, _PERCENT + r" \[\d+\]",
    _NUMBER + r" \( *" + _NUMBER + r"\)"]) + ")$")


def _missing(why: str) -> None:
    if os.environ.get("SPECFIRST_STRICT") == "1":
        pytest.fail(why)
    pytest.skip(why)


@pytest.fixture(scope="module")
def csr(root):
    kit = kits.load_kit(root, gates.PILOT)
    entry = next(entry for entry in kit.files if entry.path.endswith("/CSR.pdf"))
    if shutil.which("pdftotext") is None:
        _missing("pdftotext (poppler) is not installed")
    pdf = cache_dir(root) / entry.source / entry.origin
    if not pdf.is_file():
        _missing(f"not in the fetch cache: {entry.source}:{entry.origin}")
    assert sha256_file(pdf) == entry.sha256
    return pdf


@pytest.mark.parametrize("table", sorted(TABLES))
def test_a_table_of_real_4_reads_whole_with_one_value_a_cell(csr, table):
    first, last, reading, columns, spanners, lines = TABLES[table]
    grid = csrparse.read_reference(csr, table, first, last, reading)
    assert (grid["reference"], grid["pages"], grid["reading"]) == (2, [first, last],
                                                                   reading or {})
    assert (len(grid["columns"]), len(grid["spanners"]), len(grid["lines"])) == (
        columns, spanners, lines)
    assert len(grid["headers"]) == last - first + 1
    odd = [number for number, line in enumerate(grid["lines"], 1)
           for cell in line["cells"] or [] if cell is not None and not CELL.match(cell)]
    assert odd == [], f"{table}: lines with a cell that is not one value: {odd[:5]}"
