"""The check of the mock shell of a generated kit (`verify.shell_problems`): the shell shows
no number and has the cells of its grid. A table whose rows come from the data (the table
by organ class and term, M1) has one placeholder row per data-driven level in its shell,
which its grid repeats for every value that occurs (ADR-011); the fixed rows and the
columns are the grid's. Under tfl.ae.socpt.counts `subjects_and_events` each cell of a
level's row names the rows of two analyses, the subjects and the events of the level
(open-default@3, layout ae-soc-pt.yaml; gen-2c, kits 3, 6 and 9 of the seed gen-2c). The
check passes that table and still fails on its defects (rule R5)."""

from __future__ import annotations

import copy
import json

import pytest

from specfirst.gen import gold, verify

COLUMNS = [{"id": "c1", "label": "Drug"}, {"id": "c2", "label": "Placebo"}]


def _row(number: int, label: str, texts: list[str], analysis: str | None, indent: int = 0,
         section: str | None = None, values: tuple[str, ...] = (),
         events: str | None = None) -> dict:
    """A row of a grid or shell; each cell names its ARD rows as the grid does (a row of a
    data-driven level names its values, `/=<value>`; a placeholder row names none); with
    `events`, also the count of events of that analysis (`subjects_and_events`)."""
    def ards(n: int) -> list[str]:
        if analysis is None:
            return []
        named = "".join(f"/={value}" for value in values)
        return [f"ard:{analysis}/Mth_n/Grp_TRT_{n}{named}"] + (
            [f"ard:{events}/Mth_EventCount_n/Grp_TRT_{n}{named}"] if events else [])

    row = {"id": f"r{number}", "label": label,
           "cells": [{"id": f"cell:Out_T/r{number}/c{n}", "column": f"c{n}", "text": text,
                      "ard": ards(n)}
                     for n, text in enumerate(texts, start=1)]}
    if indent:
        row["indent"] = indent
    if section:
        row["section"] = section
    return row


def _table(rows: list[dict]) -> dict:
    return {"output_id": "Out_T", "columns": copy.deepcopy(COLUMNS), "titles": [],
            "footnotes": [], "rows": [_row(n, **row) for n, row in enumerate(rows, start=1)]}


def _header(texts):
    return {"label": "", "texts": texts, "analysis": "An_N", "section": "@header"}


def _any(texts):
    return {"label": "Any adverse event", "texts": texts, "analysis": "An_Any"}


def _soc(label, texts):
    return {"label": label, "texts": texts, "analysis": "An_Soc", "values": (label,)}


def _pt(soc, label, texts):
    return {"label": label, "texts": texts, "analysis": "An_Pt", "indent": 1,
            "values": (soc, label)}


MASK = ["xx (xx.x)"] * 2
SHELL = _table([_header(["(N=xx)"] * 2), _any(MASK),
                {"label": "<System organ class>", "texts": MASK, "analysis": None},
                {"label": "<Preferred term>", "texts": MASK, "analysis": None, "indent": 1}])
GI, NS = "Gastrointestinal disorders", "Nervous system disorders"
GRID = _table([_header(["(N=10)", "(N=9)"]), _any(["4 (40.0)", "2 (22.2)"]),
               _soc(GI, ["3 (30.0)", "1 (11.1)"]), _pt(GI, "Nausea", ["2 (20.0)", "1 (11.1)"]),
               _pt(GI, "Vomiting", ["1 (10.0)", "0"]), _soc(NS, ["1 (10.0)", "1 (11.1)"]),
               _pt(NS, "Headache", ["1 (10.0)", "1 (11.1)"])])


def _problems(tmp_path, shell: dict, made: dict) -> list[str]:
    folder = tmp_path / gold.PLACES["twin"][1] / gold.GRID
    folder.mkdir(parents=True, exist_ok=True)
    for name, value in (("Out_T.shell.json", shell), ("Out_T.json", made)):
        (folder / name).write_text(json.dumps(value), encoding="ascii")
    return verify.shell_problems(tmp_path, "twin")


def test_a_shell_with_the_rows_of_its_grid_passes(tmp_path):
    fixed = _table([_header(["(N=xx)"] * 2), _any(MASK)])
    made = _table([_header(["(N=10)", "(N=9)"]), _any(["4 (40.0)", "2 (22.2)"])])
    assert _problems(tmp_path, fixed, made) == []


def test_placeholder_rows_stand_for_the_rows_the_data_give(tmp_path):
    """The defect of the first build of an m1 kit (2026-12-11): the check wanted the cells
    of the 22 rows of the grid by organ class and term in its shell of 4 rows."""
    assert _problems(tmp_path, SHELL, GRID) == []
    # No adverse event at all: the levels give no row.
    assert _problems(tmp_path, SHELL, _table([_header(["(N=10)", "(N=9)"]),
                                              _any(["0", "0"])])) == []


@pytest.mark.parametrize("plant, wanted", [
    ("number", "the mock shell shows a number"),
    ("fixed_row_missing", "the mock shell has other cells than the grid"),
    ("indent_of_no_level", "the mock shell has other cells than the grid"),
    ("other_columns", "the mock shell has other cells than the grid"),
    ("row_after_the_levels", "the mock shell has other cells than the grid"),
    ("level_of_two_analyses", "the mock shell has other cells than the grid"),
])
def test_the_defects_of_a_shell_are_seen(tmp_path, plant, wanted):
    shell, made = copy.deepcopy(SHELL), copy.deepcopy(GRID)
    if plant == "number":
        shell["rows"][1]["cells"][0]["text"] = "12 (xx.x)"
    elif plant == "fixed_row_missing":
        del shell["rows"][1]
    elif plant == "indent_of_no_level":
        made["rows"][4]["indent"] = 2
    elif plant == "other_columns":
        shell["columns"][1]["label"] = "Total"
    elif plant == "level_of_two_analyses":
        made["rows"][5] = _row(6, NS, ["1 (10.0)", "1 (11.1)"], "An_Hlt", values=(NS,))
    else:
        made["rows"].append(_row(8, "Any serious adverse event", ["0", "0"], "An_Ser"))
    found = _problems(tmp_path, shell, made)
    assert any(wanted in problem for problem in found), found


def _with_events(table: dict, text: str) -> dict:
    """The table by organ class and term under `subjects_and_events`: every cell of a row
    of an analysis (not the header) also names the events of that analysis and shows
    `text` more."""
    made = copy.deepcopy(table)
    for row in made["rows"]:
        if row.get("section") == "@header":
            continue
        for cell in row["cells"]:
            cell["ard"] += [ard.replace(":An_", ":Ev_", 1).replace("/Mth_n/", "/Mth_EventCount_n/")
                            for ard in cell["ard"]]
            cell["text"] += text
    return made


def test_the_rows_of_a_level_with_its_events_pass(tmp_path):
    """Kits 3, 6 and 9 of the seed gen-2c (2026-12-12): under `subjects_and_events` a row
    of organ class names the subjects and the events of its level, two analyses."""
    assert _problems(tmp_path, _with_events(SHELL, " xx"), _with_events(GRID, " 1")) == []


@pytest.mark.parametrize("plant", ["events_on_one_row_only", "events_of_no_value",
                                   "events_of_the_other_level"])
def test_the_defects_of_a_level_with_its_events_are_seen(tmp_path, plant):
    shell, made = _with_events(SHELL, " xx"), _with_events(GRID, " 1")
    soc = made["rows"][5]   # Nervous system disorders, the second row of organ class
    if plant == "events_on_one_row_only":
        for cell in soc["cells"]:
            cell["ard"] = cell["ard"][:1]
    elif plant == "events_of_no_value":
        for cell in soc["cells"]:
            cell["ard"][1] = cell["ard"][1].split("/=", 1)[0]
    else:
        for cell in soc["cells"]:
            cell["ard"][1] = cell["ard"][1].replace("Ev_Soc", "Ev_Pt")
    found = _problems(tmp_path, shell, made)
    assert any("the mock shell has other cells than the grid" in problem
               for problem in found), found
