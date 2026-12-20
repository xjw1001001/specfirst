"""The exceptions of a kit in several files, one per part (ADR-044, decision 6).

`build.exceptions` may be a list of files, as `build.decisions` is. Every section
(`results`, `formats`, `cells`, `rows`, `texts`) is read from every file, and an entry for
the same thing in two files fails the check (`rows` planted after the final review of
real-4, R3).
"""

from __future__ import annotations

import pytest
import yaml
from test_kit import manifest

from specfirst import kit as kits
from specfirst.machine import csr, kitexceptions, results

RESULT = "ard:An_X/Mth_X_n/AnlsGrouping_01_Trt_1"
OTHER = "ard:An_X/Mth_X_n/AnlsGrouping_01_Trt_2"


def result_entry(result: str) -> dict:
    return {"result": result, "embedded": "1", "class": "reference_error",
            "proof": {"kind": "no_alternative", "method": "summary.continuous",
                      "option": "quantile_definition"}}


def format_entry(result: str) -> dict:
    return {"result": result, "formatted": "1", "class": "reference_error",
            "proof": {"kind": "not_its_own_pattern"}}


def cell_entry(cell: str) -> dict:
    return {"cell": cell, "csr": "1.0", "class": "rule_choice", "decision": "custom:x",
            "proof": {"kind": "other_pattern", "patterns": {"mean": "X.X"}}}


def text_entry(part: str) -> dict:
    return {"part": part, "csr_sha256": "a" * 64, "ours_sha256": "b" * 64,
            "class": "reference_error", "decision": "custom:x",
            "proof": {"kind": "cells_reproduced"}}


def write(folder, name: str, **sections) -> str:
    path = folder / "gold" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"exceptions": 0, **sections}, sort_keys=False),
                    encoding="ascii")
    return f"gold/{name}"


def build_with(exceptions) -> dict:
    return manifest(build={**manifest()["build"], "exceptions": exceptions})


def test_the_exceptions_of_a_kit_are_a_file_or_a_list_of_files():
    assert kits.parse_kit(manifest()).exceptions == ()
    assert kits.parse_kit(build_with("gold/exceptions.yaml")).exceptions == (
        "gold/exceptions.yaml",)
    assert kits.parse_kit(build_with(
        ["gold/exceptions.yaml", "gold/exceptions/csr-real-4a.yaml"])).exceptions == (
        "gold/exceptions.yaml", "gold/exceptions/csr-real-4a.yaml")
    decided = {**manifest()["build"], "exceptions": ["gold/exceptions.yaml", "gold/d.jsonl"],
               "decisions": "gold/d.jsonl"}
    for data, message in (
        (build_with(["gold/exceptions.yaml", "gold/exceptions.yaml"]), "each once"),
        (build_with([]), "each once"),
        (build_with(["gold/exceptions.yaml", "gold/spec/x.yaml"]), "of our own under gold/"),
        (build_with(["gold/exceptions.yaml", 3]), "of our own under gold/"),
        (manifest(build=decided), "build.decisions"),
    ):
        with pytest.raises(kits.KitError, match=message):
            kits.parse_kit(data)


def test_the_own_files_name_every_exceptions_file():
    kit = kits.parse_kit(build_with(["gold/exceptions.yaml", "gold/exceptions/csr-real-4b.yaml"]))
    assert {"gold/exceptions.yaml", "gold/exceptions/csr-real-4b.yaml"} <= set(kit.own_files())


def test_every_section_is_read_from_every_file(tmp_path):
    files = [
        write(tmp_path, "exceptions.yaml", results={"set": [result_entry(RESULT)]},
              formats={"set": [format_entry(RESULT)]},
              cells={"Out1": [cell_entry("cell:Out1/r1/c1")]},
              texts={"Out1": [text_entry("title 1")]}),
        write(tmp_path, "exceptions/csr-real-4a.yaml", results={"set": [result_entry(OTHER)]},
              formats={"other": [format_entry(OTHER)]},
              cells={"Out1": [cell_entry("cell:Out1/r2/c1")],
                     "Out2": [cell_entry("cell:Out2/r1/c1")]},
              texts={"Out1": [text_entry("column 2")], "Out2": [text_entry("population")]}),
    ]
    listed = kitexceptions.results_entries(tmp_path, files)
    assert {name: [entry["result"] for entry in entries] for name, entries in listed.items()} == {
        "set": [RESULT, OTHER]}
    formats = kitexceptions.formats(tmp_path, files)
    assert {name: sorted(rows) for name, rows in formats.items()} == {
        "set": [RESULT], "other": [OTHER]}
    cells = kitexceptions.cells(tmp_path, files)
    assert {output: [entry["cell"] for entry in entries] for output, entries in cells.items()} == {
        "Out1": ["cell:Out1/r1/c1", "cell:Out1/r2/c1"], "Out2": ["cell:Out2/r1/c1"]}
    texts = kitexceptions.texts(tmp_path, files)
    assert {output: [entry["part"] for entry in entries] for output, entries in texts.items()} == {
        "Out1": ["title 1", "column 2"], "Out2": ["population"]}
    # One file reads as the loaders of one file read it.
    one = files[:1]
    assert kitexceptions.cells(tmp_path, one) == csr.load_exceptions(tmp_path / files[0])
    assert kitexceptions.results_entries(tmp_path, one) == results.load_exceptions(
        tmp_path / files[0])
    assert kitexceptions.results_entries(tmp_path, ()) == {}
    assert kitexceptions.texts(tmp_path, ()) == {}


# An entry of the section `rows`: the order of an output's rows (ADR-032, S2).
ROWS_ENTRY = {"class": "rule_choice", "decision": "custom:d",
              "proof": {"kind": "other_order", "sort": "alphabetical"}}


def test_the_rows_of_two_outputs_in_two_files_are_read(tmp_path):
    files = [write(tmp_path, "exceptions.yaml", rows={"Out1": ROWS_ENTRY}),
             write(tmp_path, "exceptions/csr-real-4a.yaml", rows={"Out2": ROWS_ENTRY})]
    assert kitexceptions.rows(tmp_path, files) == {"Out1": ROWS_ENTRY, "Out2": ROWS_ENTRY}


@pytest.mark.parametrize("section, first, second, error", [
    ("results", {"set": [result_entry(RESULT)]}, {"set": [result_entry(RESULT)]},
     results.ResultsError),
    ("formats", {"set": [format_entry(RESULT)]}, {"set": [format_entry(RESULT)]},
     results.ResultsError),
    ("cells", {"Out1": [cell_entry("cell:Out1/r1/c1")]}, {"Out1": [cell_entry("cell:Out1/r1/c1")]},
     csr.CsrError),
    ("texts", {"Out1": [text_entry("title 1")]}, {"Out1": [text_entry("title 1")]}, csr.CsrError),
    ("rows", {"Out1": ROWS_ENTRY}, {"Out1": ROWS_ENTRY}, csr.CsrError),
])
def test_an_entry_for_the_same_thing_in_two_files_fails(tmp_path, section, first, second, error):
    files = [write(tmp_path, "exceptions.yaml", **{section: first}),
             write(tmp_path, "exceptions/csr-real-4a.yaml", **{section: second})]
    reader = {"results": kitexceptions.results_entries, "formats": kitexceptions.formats,
              "cells": kitexceptions.cells, "rows": kitexceptions.rows,
              "texts": kitexceptions.texts}[section]
    with pytest.raises(error, match="exceptions/csr-real-4a.yaml.*also in gold/exceptions.yaml"):
        reader(tmp_path, files)
