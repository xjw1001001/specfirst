"""scripts/csr_edit.py, the edit on the CSR tables, on the made-up output of toy_displays.py.
The run on the pilot is by hand (docs/reports/std-3.md). Planted (rule R5): a graph without
TRTEMFL, a changed column nobody named, an empty cell of a row that goes."""

from __future__ import annotations

import copy
import importlib.util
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


def test_the_flag_reaches_the_rows_that_read_it_and_planted_a_graph_without_it(script, sides):
    old, new = sides
    assert script.changed_columns(old.trace, new.trace) == {FLAG}
    assert script.predict(old, new, {FLAG}) == ({FLAG}, CELLS)
    assert script.predict(old, new, {START}) == ({FLAG, START}, CELLS)
    good = {"output": "Out_AE", "rows": [3, 3], "results": 1, "predicted": 3, "changed": 1,
            "surplus": 2, "missed": 0}
    assert script.judge(old.grids, new.grids, CELLS) == [good]
    lost = script.predict(old, new, {START}, without=FLAG)
    assert lost == ({START}, set())
    assert script.judge(old.grids, new.grids, lost[1])[0]["missed"] == 1


def test_planted_an_empty_cell_of_a_row_that_goes(script, sides):
    """The empty cell has no result, so no path: it is predicted with its row, no other."""
    old, new = copy.deepcopy(sides)
    old.grids["Out_AE"]["rows"][2]["cells"][2].update(ard=[], text="")
    old.grids["Out_AE"]["rows"][1]["cells"][2].update(ard=[], text="")
    del new.grids["Out_AE"]["rows"][2]
    assert script.predict(old, new, {FLAG})[1] == CELLS
    lost = script.judge(old.grids, new.grids, CELLS - {"cell:Out_AE/r3/c3"})[0]
    assert (lost["missed"], lost["results"]) == (2, 3)


@pytest.mark.parametrize("case, says", [
    ("the edit", []),
    ("recorded", ["the recorded value changes a cell of ADaM"]),
    ("no cell", ["no window changes a cell: the run shows nothing"]),
    ("not named", ["7 days: not predicted: 1 cells; columns: ['ADAE.TRTEMFL']"]),
])
def test_a_whole_window(script, sides, monkeypatch, tmp_path, case, says):
    """`run` on stand-ins for the kit and its builds: what it prints and what it refuses."""
    old, new = sides
    if case == "not named":
        new = script.Side(new.displays, old.trace, new.columns)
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
    printed: list[str] = []
    assert script.run(tmp_path, [7], None, tmp_path, printed.append) == says
    if case == "the edit":
        assert printed[1].endswith("changed 1, predicted and unchanged 2, changed and NOT "
                                   "predicted 0")
        assert printed[2].endswith(f"without {FLAG}: 1 changed and NOT predicted")
