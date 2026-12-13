"""std-2b: the parts of `specfirst rebuild --diff` that need no build (ADR-026)."""

from __future__ import annotations

from types import SimpleNamespace

import pyarrow as pa
import pytest

from specfirst.compile import compiler
from specfirst.edit import rebuild
from specfirst.machine import ars
from specfirst.score.candidate import Build, CellPath


def compiled(files=None, ars_data=None, datasets=()) -> compiler.Compiled:
    return compiler.Compiled(files=dict(files or {}), ars=ars_data, datasets=list(datasets))


SPEC = ("yamaa: '0.7.0'\ntype: spec\nparent: ../../house/adam/adsl.yaml\ninclude: []\n"
        "input: {}\noutput:\n  path: ../../adam/adsl.parquet\n  columns: [{columns}]\n")


def spec(*columns: str) -> str:
    return SPEC.replace("{columns}", ", ".join(columns))


# ---- extra_elements ----------------------------------------------------------------------


def test_extra_elements_fragment_outside_its_parts_changes_the_dataset():
    one = compiled({"adam/fragments/adae/x.yaml": "columns: [{name: A}]\nfilter: B = 1\n"})
    two = compiled({"adam/fragments/adae/x.yaml": "columns: [{name: A}]\nfilter: B = 2\n"})
    assert rebuild.extra_elements(one, two) == {"adam:ADAE.*"}


def test_extra_elements_fragment_parts_alone_are_left_to_element_changes():
    one = compiled({"adam/fragments/adae/x.yaml": "columns: [{name: A, expr: '1'}]\n"})
    two = compiled({"adam/fragments/adae/x.yaml": "columns: [{name: A, expr: '2'}]\n"})
    assert rebuild.extra_elements(one, two) == set()


def test_extra_elements_dataset_spec_names_columns_added_and_taken_out():
    one = compiled({"adam/adsl.yaml": spec("A", "B", "C")})
    two = compiled({"adam/adsl.yaml": spec("A", "C", "D")})
    assert rebuild.extra_elements(one, two) == {"adam:ADSL.B", "adam:ADSL.D"}


def test_extra_elements_dataset_spec_columns_in_another_order_change_the_dataset():
    one = compiled({"adam/adsl.yaml": spec("A", "B")})
    two = compiled({"adam/adsl.yaml": spec("B", "A")})
    assert rebuild.extra_elements(one, two) == {"adam:ADSL.*"}


def test_extra_elements_dataset_spec_other_part_changes_the_dataset():
    one = compiled({"adam/adsl.yaml": spec("A")})
    two = compiled({"adam/adsl.yaml": spec("A").replace("input: {}", "input: {DM: dm}")})
    assert rebuild.extra_elements(one, two) == {"adam:ADSL.*"}


def test_extra_elements_rendered_files_are_left_to_element_changes():
    one = compiled({"ars/reporting-event.json": "{}", "layout/t.json": "{}"})
    two = compiled({"ars/reporting-event.json": "{\"a\": 1}", "layout/t.json": "[]"})
    assert rebuild.extra_elements(one, two) == set()


def test_extra_elements_another_file_changes_everything():
    assert rebuild.extra_elements(compiled({"adam/other/x.yaml": "a"}),
                                  compiled({"adam/other/x.yaml": "b"})) == {rebuild.EVERY}


def test_extra_elements_datasets_built_by_one_compile():
    assert rebuild.extra_elements(compiled(datasets=["ADSL"]),
                                  compiled(datasets=["ADSL", "ADVS"])) == {"adam:ADVS.*"}


def contents(output: str, *analyses: str) -> dict:
    return {"contentsList": {"listItems": [{"outputId": output, "sublist": {"listItems": [
        {"analysisId": name} for name in analyses]}}]}}


def event(**extra) -> dict:
    return {"outputs": [{"id": "O1"}, {"id": "O2"}], "analyses": [], **extra}


def test_extra_elements_contents_name_the_output_whose_analyses_differ():
    one = compiled(ars_data=event(mainListOfContents=contents("O1", "A1")))
    two = compiled(ars_data=event(mainListOfContents=contents("O1", "A1", "A2")))
    assert rebuild.extra_elements(one, two) == {"ars:O1"}


def test_extra_elements_other_event_parts_reach_every_output():
    one = compiled(ars_data=event(globalDisplaySections=[]))
    two = compiled(ars_data=event(globalDisplaySections=[{"sectionType": "Footnote"}]))
    assert rebuild.extra_elements(one, two) == {rebuild.EVENT}
    assert rebuild.extra_elements(compiled(ars_data=event()), compiled()) == {rebuild.EVENT}


# ---- reach_columns -----------------------------------------------------------------------


COLUMNS = {"ADSL": {"TRTSDT", "AGE", "SAFFL"}, "ADAE": {"TRTSDT", "TRTEMFL", "AOCCFL", "AESEQ"}}
EDGES = [  # derives_from: from the derived column to its source
    {"type": "derives_from", "from": "adam:ADAE.TRTSDT", "to": "adam:ADSL.TRTSDT"},
    {"type": "derives_from", "from": "adam:ADAE.TRTEMFL", "to": "adam:ADAE.TRTSDT"},
    {"type": "derives_from", "from": "adam:ADAE.AOCCFL", "to": "adam:ADAE.TRTEMFL"},
    {"type": "derives_from", "from": "adam:ADSL.TRTSDT", "to": "sdtm:EX.EXSTDTC"},
]


def test_reach_columns_follows_the_edges_with_the_shortest_path():
    found = rebuild.reach_columns({"adam:ADSL.TRTSDT"}, COLUMNS, EDGES, [])
    assert found == {
        "adam:ADSL.TRTSDT": ["adam:ADSL.TRTSDT"],
        "adam:ADAE.TRTSDT": ["adam:ADSL.TRTSDT", "adam:ADAE.TRTSDT"],
        "adam:ADAE.TRTEMFL": ["adam:ADSL.TRTSDT", "adam:ADAE.TRTSDT", "adam:ADAE.TRTEMFL"],
        "adam:ADAE.AOCCFL": ["adam:ADSL.TRTSDT", "adam:ADAE.TRTSDT", "adam:ADAE.TRTEMFL",
                             "adam:ADAE.AOCCFL"]}


def test_reach_columns_working_column_reaches_the_columns_passing_through_it():
    through = {"adam:ADAE.TRTEMFL": ["_TEEND", "@window"]}
    found = rebuild.reach_columns({"adam:ADAE._TEEND"}, COLUMNS, EDGES, [{}, through])
    assert found == {"adam:ADAE.TRTEMFL": ["adam:ADAE._TEEND", "adam:ADAE.TRTEMFL"],
                     "adam:ADAE.AOCCFL": ["adam:ADAE._TEEND", "adam:ADAE.TRTEMFL",
                                          "adam:ADAE.AOCCFL"]}
    assert set(rebuild.reach_columns({"adam:ADAE.@window"}, COLUMNS, EDGES, [through])) == {
        "adam:ADAE.TRTEMFL", "adam:ADAE.AOCCFL"}


def test_reach_columns_a_working_column_nothing_passes_through_reaches_nothing():
    assert rebuild.reach_columns({"adam:ADAE._DEAD", "ars:An1", "layout:u/rows"}, COLUMNS,
                                 EDGES, [{}]) == {}


def test_reach_columns_star_and_every():
    assert set(rebuild.reach_columns({"adam:ADSL.*"}, COLUMNS, [], [])) == {
        "adam:ADSL.TRTSDT", "adam:ADSL.AGE", "adam:ADSL.SAFFL"}
    assert len(rebuild.reach_columns({rebuild.EVERY}, COLUMNS, [], [])) == 7


# ---- analyses ----------------------------------------------------------------------------


def reporting_event() -> ars.Event:
    data = {
        "analysisSets": [{"id": "Saf", "condition": {"dataset": "ADSL", "variable": "SAFFL",
                                                     "comparator": "EQ", "value": ["Y"]}}],
        "dataSubsets": [],
        "analysisGroupings": [{"id": "Trt", "groupingDataset": "ADSL",
                               "groupingVariable": "TRT01A", "dataDriven": True}],
        "methods": [{"id": "M", "operations": [{"id": "M_n"}]}],
        "analyses": [
            {"id": "N", "dataset": "ADSL", "variable": "USUBJID", "analysisSetId": "Saf",
             "methodId": "M", "orderedGroupings": [{"groupingId": "Trt", "order": 1}]},
            {"id": "Any", "dataset": "ADAE", "variable": "USUBJID", "analysisSetId": "Saf",
             "methodId": "M", "dataSubsetId": None,
             "orderedGroupings": [{"groupingId": "Trt", "order": 1}],
             "referencedAnalysisOperations": [{"analysisId": "N",
                                               "referencedOperationRelationshipId": "r"}]},
            {"id": "Age", "dataset": "ADSL", "variable": "AGE", "methodId": "M"},
        ],
        "outputs": [],
    }
    return ars.index(data)


def test_affected_analyses_by_reads_elements_groupings_and_references():
    found = rebuild.affected_analyses(reporting_event(), set(), {"adam:ADSL.SAFFL"}, set())
    assert found == {"N", "Any"}
    assert rebuild.affected_analyses(reporting_event(), {"ars:N"}, set(), set()) == {"N", "Any"}
    assert rebuild.affected_analyses(reporting_event(), {"ars:Any"}, set(), set()) == {"Any"}
    assert rebuild.affected_analyses(reporting_event(), {"ars:M"}, set(), set()) == {
        "N", "Any", "Age"}
    assert rebuild.affected_analyses(reporting_event(), set(), set(), {"Trt"}) == {"N", "Any"}
    assert rebuild.affected_analyses(reporting_event(), set(), {"adam:ADSL.AGE"}, set()) == {
        "Age"}
    assert rebuild.affected_analyses(reporting_event(), {rebuild.EVENT}, set(), set()) == {
        "N", "Any", "Age"}
    assert rebuild.affected_analyses(reporting_event(), set(), {"adam:ADAE.AESEQ"}, set()) == set()


def test_layout_analyses_reads_every_name_and_follows_references():
    layout = {"columns": {"header_count": "Any"}, "rows": [{"analysis": "Age", "label": "Count"}]}
    assert rebuild.layout_analyses(reporting_event(), layout) == {"Any", "N", "Age"}
    assert rebuild.layout_analyses(reporting_event(), {"rows": [{"analysis": "Age"}]}) == {"Age"}


# ---- what changed, and the full build ----------------------------------------------------


def table(**columns) -> pa.Table:
    return pa.table({name: pa.array(values) for name, values in columns.items()})


def test_column_changes_counts_cells_and_whole_columns():
    one = {"ADSL": table(A=[1, 2, 3], B=["x", "y", "z"]), "ADAE": table(C=[1])}
    two = {"ADSL": table(A=[1, 5, 3], C=[0, 0, 0]), "ADVS": table(D=[1, 2])}
    assert rebuild.column_changes(one, two) == {
        "adam:ADSL.A": 1, "adam:ADSL.B": 3, "adam:ADSL.C": 3, "adam:ADAE.C": 1,
        "adam:ADVS.D": 2}
    assert rebuild.column_changes(one, dict(one)) == {}
    nan = {"X": table(A=[float("nan"), 1.0])}
    assert rebuild.column_changes(nan, {"X": table(A=[float("nan"), 1.0])}) == {}


def test_result_changes_gives_before_and_after():
    one = {"a": {"id": "a", "analysis_id": "N", "raw_value": 3},
           "b": {"id": "b", "analysis_id": "N", "raw_value": 1}}
    two = {"a": {"id": "a", "analysis_id": "N", "raw_value": 4},
           "c": {"id": "c", "analysis_id": "Any", "raw_value": 2}}
    assert rebuild.result_changes(one, two) == [
        {"id": "a", "analysis": "N", "before": 3, "after": 4},
        {"id": "b", "analysis": "N", "before": 1, "after": None},
        {"id": "c", "analysis": "Any", "before": None, "after": 2}]


def grid(*texts: str, columns=("c1",), title="T") -> dict:
    return {"titles": [title], "footnotes": [],
            "columns": [{"id": c, "label": c.upper()} for c in columns],
            "rows": [{"id": f"r{n}", "label": f"row {n}", "cells": [
                {"id": f"cell:O/r{n}/{c}", "column": c, "text": text} for c in columns]}
                for n, text in enumerate(texts, start=1)]}


def test_cell_changes_in_grid_order_with_labels_and_parts():
    cells, parts = rebuild.cell_changes({"O": grid("1", "2", "3")},
                                        {"O": grid("1", "9", "3", title="U")})
    assert cells == [{"output": "O", "cell": "cell:O/r2/c1", "row": "row 2", "column": "C1",
                      "before": "2", "after": "9"}]
    assert parts == {"O": ["titles"]}
    cells, parts = rebuild.cell_changes({}, {"O": grid("1")})
    assert [c["after"] for c in cells] == ["1"] and parts == {"O": list(rebuild.PARTS)}


def built(**changes) -> Build:
    made = Build("d", [{"id": "x", "unit": "u", "value": {"rule": "r"}}])
    made.adam = {"ADSL": table(A=[1, 2])}
    made.ard = {"a": {"id": "a", "analysis_id": "N", "raw_value": 1}}
    made.grids = {"O": grid("1")}
    made.paths = {"cell:O/r1/c1": CellPath(("a",), ("N",))}
    made.groups = {("Trt", "Trt_1"): {"name": "P", "condition": None}}
    for name, value in changes.items():
        setattr(made, name, value)
    return made


def test_same_holds_every_part_and_the_table_bytes():
    assert rebuild.same(built(), built()) == []
    assert rebuild.same(built(adam={"ADSL": table(A=[1, 3])}), built()) == [
        "ADaM ADSL: the tables differ in adam:ADSL.A"]
    chunked = pa.Table.from_batches(table(A=[1, 2]).to_batches(max_chunksize=1))
    assert rebuild.same(built(adam={"ADSL": chunked}), built()) == [
        "ADaM ADSL: the tables differ in their bytes only"]
    assert rebuild.same(built(ard={}), built()) == ["ard: 1 differ, for example a"]
    assert rebuild.same(built(paths={}), built())[0].startswith("paths: 1 differ")
    assert rebuild.same(built(groups={}), built())[0].startswith("groups: 1 differ")
    assert rebuild.same(built(failure="x"), built())[0].startswith("failure:")
    assert rebuild.same(built(edges=[{"type": "derives_from"}]), built()) == ["edges: differ"]


def test_problems_name_what_was_not_predicted_and_the_full_build():
    made = {"not_predicted": {"cells": ["cell:O/r1/c1"], "columns": [], "results": ["a"],
                              "outputs": []},
            "full": ["ard: 1 differ, for example a"]}
    assert rebuild.problems(made) == [
        "not predicted: cells cell:O/r1/c1", "not predicted: results a",
        "the rebuild and the full build: ard: 1 differ, for example a"]
    assert rebuild.problems({"not_predicted": {}, "full": []}) == []


def test_predicted_cells_by_analysis_or_whole_output():
    old, new = built(), built(grids={"O": grid("2", "3")}, paths={
        "cell:O/r1/c1": CellPath(("a",), ("N",)), "cell:O/r2/c1": CellPath(("b",), ("Age",))})
    prediction = rebuild.Prediction(analyses=["N"], outputs=["O"])
    assert rebuild.predicted_cells(old, new, prediction) == {"cell:O/r1/c1"}
    prediction = rebuild.Prediction(analyses=[], outputs=["O"], whole=["O"])
    assert rebuild.predicted_cells(old, new, prediction) == {"cell:O/r1/c1", "cell:O/r2/c1"}
    drop = rebuild.Plants("drop", cells=lambda cells: cells - {"cell:O/r2/c1"})
    assert rebuild.predicted_cells(old, new, prediction, drop) == {"cell:O/r1/c1"}


def test_predicted_cells_of_an_analysis_taken_out():
    """Review F1: the cells of an analysis the edited vector has not are predicted."""
    old, new = built(), built(grids={"O": grid("2")}, paths={})
    prediction = rebuild.Prediction(analyses=[], removed=["N"], outputs=["O"])
    assert rebuild.predicted_cells(old, new, prediction) == {"cell:O/r1/c1"}
    assert rebuild.predicted_cells(old, new, rebuild.Prediction(outputs=["O"])) == set()


def test_result_changes_name_the_groups_before_and_after():
    """Review F4: a group ID is a position; the names say what it was and what it is."""
    row = {"id": "a", "analysis_id": "N", "group1_groupingId": "Age", "group1_groupId": "Age_1",
           "group2_groupingId": "Sex", "group2_groupValue": "F", "raw_value": 42}
    one = {"a": row}
    two = {"a": {**row, "raw_value": 14}}
    old_groups = {("Age", "Age_1"): {"name": "65-80", "condition": None}}
    new_groups = {("Age", "Age_1"): {"name": "<65", "condition": None}}
    assert rebuild.result_changes(one, two, old_groups, new_groups) == [
        {"id": "a", "analysis": "N", "before": 42, "after": 14,
         "groups": [{"grouping": "Age", "group": "Age_1", "before": "65-80", "after": "<65"}]}]
    assert rebuild.result_changes(one, {}, old_groups, new_groups)[0]["groups"] == [
        {"grouping": "Age", "group": "Age_1", "before": "65-80", "after": None}]


def test_cell_changes_give_the_old_labels_where_they_differ():
    old = grid("1", "2")
    new = grid("1", "9")
    new["rows"][1]["label"] = "row two"
    cells, parts = rebuild.cell_changes({"O": old}, {"O": new})
    assert cells == [{"output": "O", "cell": "cell:O/r2/c1", "row": "row two", "column": "C1",
                      "row_before": "row 2", "column_before": "C1",
                      "before": "2", "after": "9"}]
    assert parts == {"O": ["rows"]}
    cells, _ = rebuild.cell_changes({"O": grid("1")}, {})
    assert cells == [{"output": "O", "cell": "cell:O/r1/c1", "row": "row 1", "column": "C1",
                      "before": "1", "after": None}]


def test_unpath_takes_the_build_folder_out_of_a_failure():
    """Review F5: the temporary folder of a build differs in every run."""
    one = "ADaM: yamaa: /tmp/specfirst-rebuild-ab_12/spec/adam/adsl.yaml: no column X"
    two = "ADaM: yamaa: /tmp/specfirst-score-zz9/spec/adam/adsl.yaml: no column X"
    assert rebuild.unpath(one) == rebuild.unpath(two) == (
        "ADaM: yamaa: <work>/spec/adam/adsl.yaml: no column X")
    assert rebuild.unpath(None) is None
    assert rebuild.same(built(failure=one), built(failure=two)) == []


def test_the_command_fails_without_a_traceback(tmp_path, monkeypatch):
    """Review F7 and F9: an unknown study, a kit folder that is no kit, an edit that fails."""
    said: list[str] = []
    assert rebuild.main(tmp_path, "nothing", ["all"], None, None, False, False, None,
                        out=said.append) == 1
    assert said[-1].startswith("rebuild: FAIL (nothing: neither cdiscpilot01")
    (tmp_path / "kit").mkdir()
    (tmp_path / "kit" / "kit.yaml").write_text("id: x\n", encoding="ascii")
    said.clear()
    assert rebuild.main(tmp_path, str(tmp_path / "kit"), None, [["a", "u", "{}"]], None, False,
                        False, None, out=said.append) == 1
    assert said[-1].startswith("rebuild: FAIL (")

    version3 = SimpleNamespace(catalog=SimpleNamespace(record_schema="decision-record.v1"))
    made = rebuild.Study("s", version3, SimpleNamespace(name="d"), [], lambda records: [])
    monkeypatch.setattr(rebuild, "study", lambda root, name: made)
    monkeypatch.setattr(rebuild, "old_build", lambda study_: None)

    def fails(*args, **kwargs):
        raise rebuild.RebuildError("the old vector does not build")

    monkeypatch.setattr(rebuild, "run_edit", fails)
    said.clear()
    assert rebuild.main(tmp_path, "s", None, [["a", "u", "{}"]], None, False, False, None,
                        out=said.append) == 1
    assert said[-2:] == ["rebuild --diff edit: FAIL (the old vector does not build)",
                         "rebuild: FAIL"]


def test_study_edited_sets_takes_out_and_keeps_catalog_order():
    class Catalog:
        @staticmethod
        def keys():
            return [("a", "u"), ("b", "u"), ("c", "u")]

    class Machine:
        catalog = Catalog()

    made = rebuild.Study("s", Machine(), None, [
        {"id": "a", "unit": "u", "value": {"rule": "1"}},
        {"id": "c", "unit": "u", "value": {"rule": "3"}}], lambda records: [])
    assert made.edited({("b", "u"): {"rule": "2"}, ("a", "u"): None}) == [
        {"id": "b", "unit": "u", "value": {"rule": "2"}},
        {"id": "c", "unit": "u", "value": {"rule": "3"}}]
    with pytest.raises(rebuild.RebuildError):
        made.edit("nothing")
