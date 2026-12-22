"""The pilot's tables of one reporting event of the kit cdiscpilot01, built by both engines on
its ADaM from the fetch cache and held against their CSR pages as `specfirst check` does
(real-5): what tests/unit/test_real5_5c.py and test_real5_5d.py share. Without R, poppler or
the cache the tests that need it are skipped; under SPECFIRST_STRICT=1, a gate, they fail.
"""

from __future__ import annotations

import json
import os
import shutil
from types import SimpleNamespace

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst import gates
from specfirst import kit as kits
from specfirst.machine import (
    accepted,
    ard,
    ars,
    build,
    csrparse,
    decisions,
    grid,
    kitexceptions,
    nodocument,
    references,
    rengine,
    runner,
)
from specfirst.machine import layout as layouts
from specfirst.machine import registry as registries
from specfirst.paths import cache_dir
from tests import r_engine

KIT = "kits/cdiscpilot01"


def missing(why: str) -> None:
    if os.environ.get("SPECFIRST_STRICT") == "1":
        pytest.fail(why)
    pytest.skip(why)


def cached(root, kit, path: str):
    """A pinned public file of the kit in the fetch cache; the test is skipped without it."""
    entry = next(entry for entry in kit.files if entry.path == path)
    found = cache_dir(root) / entry.source / entry.origin
    if not found.is_file():
        missing(f"not in the fetch cache: {entry.source}:{entry.origin}")
    return found


def rows_of(root, work, data: dict, tables: dict, subject_key: str) -> tuple[ars.Event, dict]:
    """The event of `data` and its gold rows, as the build makes them: the Python engine's,
    and the R engine's of the model-based methods."""
    event, known = ars.index(data), registries.load(root)
    assert event.problems == [], event.problems
    binding = ars.bind(event, known, {})
    work.mkdir(parents=True, exist_ok=True)
    path = work / "event.json"
    path.write_text(json.dumps(data), encoding="ascii")
    python = ard.run(event, known, binding, tables, subject_key)
    other, meta, _ = rengine.run(root, work / "r", path, registries.json_path(root), binding,
                                 tables, subject_key)
    assert rengine.data_problems(meta, tables) == []
    return event, {row["id"]: row for row in build.gold_rows(python, other, known)}


def own_dataset(root, folder, name: str, inputs: dict[str, pa.Table]) -> pa.Table:
    """A dataset of our own (ADR-044, decision 5), built by its spec from built datasets."""
    spec = f"{name.lower()}.yaml"
    place = folder / "own" / "gold" / "adam"
    place.mkdir(parents=True)
    (folder / "own" / "sdtm").mkdir()
    shutil.copy(root / KIT / "gold" / "adam" / spec, place / spec)
    (place / "project.yaml").write_text(
        f'yamaa: "1.0"\ntype: project\nadam:\n  specs:\n    - {spec}\n', encoding="ascii")
    plans = runner.run_project(folder / "own", "gold/adam/project.yaml", "sdtm", upstream=[
        runner.SpecPlan(key, key.lower(), {}, {}, {}, (), table)
        for key, table in inputs.items()])
    return plans[0].table


def pilot(root, folder, event_set: str, event_data: dict, datasets: tuple[str, ...],
          own: dict[str, tuple[str, ...]]) -> dict:
    """The gold rows of the event of `event_set` (an ID under `results` of the kit), and what
    `compared` holds its grids against. `datasets`: the reference ADaM it needs; `own`: each
    dataset of our own and the datasets its spec reads."""
    kit = kits.load_kit(root, gates.PILOT)
    if shutil.which("pdftotext") is None:
        missing("pdftotext (poppler) is not installed")
    # The kit's pinned public files, read from the fetch cache.
    found = {**{name: cached(root, kit, f"gold/reference/adam/{name.lower()}.parquet")
                for name in datasets},
             "CSR": cached(root, kit, "gold/reference/csr/CSR.pdf"),
             "SAP": cached(root, kit, "inputs/docs/sap.pdf")}
    documents = {item.id: cached(root, kit, item.file) for item in kit.documents}
    r_engine.need()
    adam = folder / "adam"
    adam.mkdir()
    for name in datasets:
        shutil.copy(found[name], adam / f"{name.lower()}.parquet")
    for name, needs in own.items():
        pq.write_table(own_dataset(root, folder / name, name, {
            key: pq.read_table(adam / f"{key.lower()}.parquet") for key in needs}),
            adam / f"{name.lower()}.parquet")
    exceptions = [f"gold/exceptions/{event_set}.yaml"]
    spec = next(spec for spec in kit.results if spec.id == event_set)
    tables = ard.load_tables(adam, ars.columns(ars.index(event_data), spec.subject_key))
    event, rows = rows_of(root, folder / "gold", event_data, tables, spec.subject_key)
    held = {}
    for name in kit.decisions:
        held.update({record["id"]: record for record in decisions.load(root / KIT / name)})
    return {"spec": spec, "folder": folder, "event": event, "rows": rows,
            "records": held, "catalogue": accepted.load(root, kit.accepted or accepted.DEFAULT),
            "tables": {display.output: references.read(found["CSR"], display.reference)
                       for display in spec.displays},
            "cells": kitexceptions.cells(root / KIT, exceptions),
            "texts": kitexceptions.texts(root / KIT, exceptions),
            "documents": nodocument.whole_documents(SimpleNamespace(documents=[
                SimpleNamespace(id=key, file=path) for key, path in documents.items()]), folder),
            "pages": lambda doc, number: csrparse.page_text(found[doc.upper()], number)}


def compared(pilot: dict, layout: dict, output: str, event: ars.Event | None = None,
             rows: dict | None = None, cells: dict | None = None) -> tuple:
    """The problems of the event's list of contents against the grid's order, and the
    comparison of the grid with the CSR."""
    event, rows = event or pilot["event"], rows or pilot["rows"]
    cells = pilot["cells"] if cells is None else cells
    parsed = layouts.parse(layout, output)
    made = grid.build(event, parsed, rows)
    listed = grid.compare_reference(event, parsed, made, rows, {}).problems
    against = build.csr_against(
        made, pilot["tables"][output], event, parsed, rows, cells.get(output, []),
        pilot["records"], pilot["texts"].get(output, []), pilot["catalogue"], set(), None,
        pilot["pages"], kit_cells=cells, documents=pilot["documents"])
    return listed, against
