"""The five efficacy grids under the checkout's parser (ADR-044, amendment of 2026-12-13,
item 2): "byte for byte" as a check.

The parser of real-4 reads tables over several pages; a table of one page stays a grid of
format 1, byte for byte, so the records of the five efficacy outputs (`gates.TEXTS`) keep
their grid hashes and their sign-offs, and only the parser's hash is re-pinned. Each page
is parsed again from the pinned CSR in the fetch cache, and the SHA-256 of the grid's
canonical JSON is held to the record's. The CSR is not in git: without the fetch cache, or
poppler's pdftotext of the record's version, the test is skipped; under SPECFIRST_STRICT=1
(a gate) it fails.
"""

from __future__ import annotations

import os
import shutil

import pytest

from specfirst import gates
from specfirst import kit as kits
from specfirst.machine import csrparse
from specfirst.machine.canonical import sha256_file
from specfirst.paths import cache_dir


def _missing(why: str) -> None:
    if os.environ.get("SPECFIRST_STRICT") == "1":
        pytest.fail(why)
    pytest.skip(why)


def test_the_five_efficacy_grids_are_those_of_their_records(root):
    kit = kits.load_kit(root, gates.PILOT)
    records = {record.output: record for record in kit.references}
    assert set(gates.TEXTS) <= set(records)
    if shutil.which("pdftotext") is None:
        _missing("pdftotext (poppler) is not installed")
    for output in gates.TEXTS:
        record = records[output]
        if csrparse.poppler_version() != record.poppler:
            _missing(f"poppler {csrparse.poppler_version()} reads the pages; the records were "
                     f"made with {record.poppler}")
        entry = next(entry for entry in kit.files if entry.path == record.file)
        pdf = cache_dir(root) / entry.source / entry.origin
        if not pdf.is_file():
            _missing(f"not in the fetch cache: {entry.source}:{entry.origin}")
        assert sha256_file(pdf) == record.sha256, output
        grid = csrparse.read_reference(pdf, record.table, record.page)
        assert (grid["reference"], grid["page"], "pages" in grid) == (1, record.page, False)
        assert csrparse.grid_sha256(grid) == record.grid, output
