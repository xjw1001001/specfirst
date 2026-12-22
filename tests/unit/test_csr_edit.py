"""scripts/csr_edit.py, the edit on the CSR tables, on the made-up output of toy_displays.py.
The run on the pilot is by hand (docs/reports/std-3.md). Planted (rule R5): a graph without
TRTEMFL; a column, a result, a cell and a title that changed and nobody predicted."""

from __future__ import annotations

import copy
import importlib.util
import json
import sys
from types import SimpleNamespace

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ars, graph, grid, layout

FLAG, START = "adam:ADAE.TRTEMFL", "adam:ADAE.ASTDT"
CELLS = {"cell:Out_AE/r3/c1", "cell:Out_AE/r3/c2", "cell:Out_AE/r3/c3"}  # the row A_TEAE


@pytest.fixture(scope="module")
def script(root):
    spec = importlib.util.spec_from_file_location("csr_edit", root / "scripts" / "csr_edit.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # a dataclass looks its module up
    spec.loader.exec_module(module)
    return module


def made(script, root, flags: list, rule: str):
    """The toy table on these flags, TRTEMFL defined by `rule` and derived from ASTDT."""
    data = displays.event_data()
    rows = toy.run(root, data, given=toy.tables(adae={**toy.ADAE, "TRTEMFL": flags}))
    event = ars.index(data)
    shown = graph.Display(grid=grid.build(event, layout.parse(displays.layout_data()), rows),
                          grid_file="", event=event, ars_file="", ard_file="",
                          rows=list(rows.values()), subject_key="USUBJID")
    nodes = [{"id": FLAG, "hash": rule}, {"id": START, "hash": "start"},
             {"id": "sdtm:AE.AESTDTC", "hash": rule}]  # no element of the specifications
    edges = [{"type": "derives_from", "from": FLAG, "to": START}]
    return script.Side([shown], graph.Graph(nodes, edges, {}),
                       {"ADSL": set(toy.ADSL), "ADAE": {*toy.ADAE, "ASTDT"}})


@pytest.fixture(scope="module")
def sides(script, root):
    """The window's end moved: S2's one event is no longer treatment-emergent."""
    flags = list(toy.ADAE["TRTEMFL"])
    return made(script, root, flags, "30"), made(script, root, [*flags[:3], "N", *flags[4:]], "7")


def missed(script, old, new, elements=frozenset({FLAG}), without="") -> dict:
    return script.hold(old, new, {"ADAE": {"TRTEMFL": 1}}, set(elements), without)[2]


def test_the_flag_reaches_what_reads_it_and_planted_a_graph_without_it(script, sides):
    old, new = sides
    assert script.changed_columns(old.trace, new.trace) == {FLAG}
    assert script.changed_columns(old.trace, graph.Graph()) == {FLAG, START}
    analyses = {"A_TEAE", "A_SOC", "A_SOC_P"}
    assert script.predict(old, new, {FLAG}) == ({FLAG}, analyses, CELLS)
    bare = script.Side(new.displays, graph.Graph(), new.columns)
    for one, two in ((old, bare), (bare, old)):  # the edge from ASTDT stands in one build only
        assert script.predict(one, two, {START}) == ({FLAG, START}, analyses, CELLS)
    lines, moved, none = script.hold(old, new, {"ADAE": {"TRTEMFL": 1}}, {FLAG})
    assert (moved, none) == (1, {})
    assert lines[2] == ("  Out_AE: rows 3 and 3; cells: predicted 3, changed 1, predicted and "
                        "unchanged 2, changed and NOT predicted 0")
    lost = missed(script, old, new, {START}, FLAG)
    assert (lost["columns"], lost["cells"]) == (1, 1) and lost["results"] > 1


def test_planted_cells_without_a_result(script, sides):
    """Empty in both builds: predicted with its row, which goes, and with no other. A result
    of an analysis nothing reaches that one build shows and the other does not: missed."""
    old, new = copy.deepcopy(sides)
    rows, after = old.grids["Out_AE"]["rows"], new.grids["Out_AE"]["rows"]
    for row in (rows[1], rows[2], after[1]):
        row["cells"][2].update(ard=[], text="")
    gone = after.pop()
    for one, two in ((old, new), (new, old)):
        assert script.predict(one, two, {FLAG})[2] == CELLS
        assert missed(script, one, two) == {}
    after.append(gone)
    gone["cells"][2].update(ard=[], text="")
    rows[2]["cells"][2].update(ard=rows[1]["cells"][1]["ard"], text="1")
    assert missed(script, old, new) == {"cells": 1}


def test_planted_a_result_alone_a_column_alone_and_a_title(script, sides):
    old, new = copy.deepcopy(sides)
    next(row for row in new.displays[0].rows if row["analysis_id"] == "A_N")["raw_value"] = "9"
    assert missed(script, old, new) == {"results": 1}
    other = copy.deepcopy(sides[0])
    other.grids["Out_AE"]["titles"][0] = "Another title"
    assert missed(script, sides[0], other) == {}
    assert missed(script, sides[0], other, ()) == {"columns": 1, "other parts": 1}
    assert missed(script, sides[0], sides[0], ()) == {"columns": 1}
    none = script.Side([], sides[0].trace, sides[0].columns)  # a build without the output
    assert missed(script, sides[0], none, ())["other parts"] == 4


def test_the_datasets_built_again(script, monkeypatch, tmp_path):
    """ADTTE reads ADAE and is built again; ADSL is given; one that changed must be stale."""
    def plan(name: str, *reads: str) -> SimpleNamespace:
        return SimpleNamespace(name=name, table=name, inputs=[
            SimpleNamespace(layer="adam", dataset=read) for read in reads])

    first, own = [plan("ADSL"), plan("ADAE", "ADSL"), plan("ADTTE", "ADAE")], [plan("ADCM", "ADSL")]
    ref = SimpleNamespace(project="p/project.yaml", folder=tmp_path, sdtm="sdtm")
    given: list = []
    monkeypatch.setattr(script.runner, "run_project", lambda *_, **more: given.append(more) or [])
    for changed in ({"ADAE": {"X": 1}}, {"ADSL": {"X": 1}}):
        monkeypatch.setattr(script.byresult, "spliced", lambda *_, changed=changed:
                            SimpleNamespace(level="changed", changed=changed))
        if "ADAE" in changed:
            assert script.after(ref, first, own, {"ADAE": {}}) == (own, changed)
            continue
        with pytest.raises(SystemExit, match="reads no changed one"):
            script.after(ref, first, own, {"ADAE": {}})
    assert given == [{"given": {"ADSL": "ADSL"}}]
    with pytest.raises(SystemExit, match="own project"):
        script.after(ref, first, [plan("ADCM", "ADAE")], {"ADAE": {}})


@pytest.mark.parametrize("case, says", [
    ("the edit", []),
    ("recorded", ["the recorded value changes a cell of ADaM"]),
    ("no cell", ["no window changes a cell: the run shows nothing"]),
    ("not named", ["7 days: changed and not predicted: {'columns': 1, 'results': 5, 'cells': 1}"]),
    ("no plant", ["7 days: the planted defect is not found"]),
    ("another build", ["a grid before the edit is not the finished build's"]),
    ("a cell alone", ["7 days: changed and not predicted: {'cells': 1}"]),
    ("a column alone", ["7 days: changed and not predicted: {'columns': 1}"]),
    ("half a plant", ["7 days: the planted defect is not found"]),
])
def test_a_whole_window(script, sides, monkeypatch, tmp_path, case, says):
    """`run` and `main` on stand-ins for the kit and its builds: what is refused."""
    old, new = sides
    built = copy.deepcopy(old.grids["Out_AE"])
    if case == "not named":
        new = script.Side(new.displays, old.trace, new.columns)
    if case == "no plant":
        monkeypatch.setattr(script, "FLAG", "adam:ADAE.OTHER")
    if case == "another build":
        built["rows"][0]["cells"][0]["text"] = "another"
    if case in ("a cell alone", "a column alone", "half a plant"):
        plain = {"a cell alone": {"cells": 1}, "a column alone": {"columns": 1}}.get(case, {})
        planted = {"columns": 1} if case == "half a plant" else {
            "columns": 1, "results": 1, "cells": 1}
        monkeypatch.setattr(script, "hold", lambda *_, without="": (
            [""], 1, planted if without else plain))
    (tmp_path / "gold" / "grid").mkdir(parents=True)
    (tmp_path / "gold" / "grid" / "Out_AE.json").write_text(json.dumps(built), encoding="utf-8")
    flag = {"ADAE": {"TRTEMFL": 1}}
    answers = iter([old, old if case == "no cell" else new])
    changes = iter([flag if case == "recorded" else {}, {} if case == "no cell" else flag])
    ref = SimpleNamespace(plans={}, order=[], folder=tmp_path)
    for place, name, value in ((script.kits, "load_kit", None), (script, "window", {}),
                               (script.byresult, "reference", ref),
                               (script.build, "run_own_project", [])):
        monkeypatch.setattr(place, name, lambda *_, value=value: value)
    monkeypatch.setattr(script, "side", lambda *_: next(answers))
    monkeypatch.setattr(script, "after", lambda *_: ([], next(changes)))
    found: list[str] = []
    whole = script.run
    monkeypatch.setattr(script, "run", lambda *given: found.extend(whole(*given)) or found)
    assert script.main(["--days", "7", "--build", str(tmp_path)]) == (1 if says else 0)
    assert found == says
