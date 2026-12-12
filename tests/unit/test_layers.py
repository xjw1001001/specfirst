"""ADaM in three layers (PLAN.md 9.3; issue #52; docs/decisions/ADR-046.md, decisions 1 to 3).

No kit and no build: a gold build written by hand, with a reporting event of two analyses
(one behind a printed cell, one that no cell shows), the `derives_from` edges between its
columns and the columns a decision sets. Each layer is planted first (rule R5): a column of
each kind, and a value changed in a column of each layer.
"""

from __future__ import annotations

import pyarrow as pa
import pytest

from specfirst.score import layers
from specfirst.score.candidate import Build, CellPath

EVENT = {
    "analysisSets": [{"id": "AS_SAF", "condition": {
        "dataset": "ADSL", "variable": "SAFFL", "comparator": "EQ", "value": ["Y"]}}],
    "dataSubsets": [{"id": "DS_TEAE", "condition": {
        "dataset": "ADAE", "variable": "TRTEMFL", "comparator": "EQ", "value": ["Y"]}}],
    "analysisGroupings": [{"id": "G_TRT", "groupingDataset": "ADSL",
                           "groupingVariable": "TRT01A", "dataDriven": True}],
    "methods": [{"id": "M_COUNT", "operations": [{"id": "M_COUNT_n"}]}],
    "analyses": [
        # Behind the printed cell: the terms of treatment-emergent events, by arm.
        {"id": "A1", "dataset": "ADAE", "variable": "AEDECOD", "methodId": "M_COUNT",
         "analysisSetId": "AS_SAF", "dataSubsetId": "DS_TEAE",
         "orderedGroupings": [{"order": 1, "groupingId": "G_TRT"}]},
        # An analysis no cell shows.
        {"id": "A2", "dataset": "ADSL", "variable": "AGE", "methodId": "M_COUNT",
         "analysisSetId": "AS_SAF"},
    ],
}

ADSL = {
    "USUBJID": ["S1", "S2", "S3"],
    "STUDYID": ["X1", "X1", "X1"],          # conformance: copied, nothing reads it
    "SITEID": ["01", "01", "02"],           # conformance
    "SAFFL": ["Y", "Y", "N"],               # printed: the analysis set of A1
    "TRT01A": ["A", "B", "A"],              # printed: the grouping of A1
    "ARM": ["A", "B", "A"],                 # printed: TRT01A derives from it
    "AGE": [40, 51, 62],                    # used: A2 reads it, no cell shows A2
    "WEIGHTBL": [70.5, 81.0, 66.2],         # used: a decision sets it (the baseline record)
    "HEIGHTBL": [170.0, 182.0, 165.0],      # used: BMIBL derives from it
    "BMIBL": [24.4, 24.5, 24.3],            # used: derives from WEIGHTBL, which a decision sets
    "RACEFL": ["Y", "N", "Y"],              # used: a decision sets its working column
}
ADAE = {
    "USUBJID": ["S1", "S1", "S2"],
    "AESEQ": [1, 2, 1],
    "AEDECOD": ["HEADACHE", "NAUSEA", "HEADACHE"],  # printed: the variable of A1
    "TRTEMFL": ["Y", "Y", "N"],             # printed: the data subset of A1
    "ASTDT": [10, 12, 3],                   # printed: TRTEMFL derives from it
    "AESEV": ["MILD", "MILD", "SEVERE"],    # conformance
}

PRINTED = {"adam:ADSL.USUBJID", "adam:ADSL.SAFFL", "adam:ADSL.TRT01A", "adam:ADSL.ARM",
           "adam:ADAE.USUBJID", "adam:ADAE.AEDECOD", "adam:ADAE.TRTEMFL", "adam:ADAE.ASTDT"}
USED = {"adam:ADSL.AGE", "adam:ADSL.WEIGHTBL", "adam:ADSL.HEIGHTBL", "adam:ADSL.BMIBL",
        "adam:ADSL.RACEFL"}
CONFORMANCE = {"adam:ADSL.STUDYID", "adam:ADSL.SITEID", "adam:ADAE.AESEQ", "adam:ADAE.AESEV"}

EDGES = [
    {"type": "derives_from", "from": "adam:ADSL.TRT01A", "to": "adam:ADSL.ARM"},
    {"type": "derives_from", "from": "adam:ADSL.ARM", "to": "sdtm:DM.ARM"},
    {"type": "derives_from", "from": "adam:ADAE.TRTEMFL", "to": "adam:ADAE.ASTDT"},
    {"type": "derives_from", "from": "adam:ADAE.TRTEMFL", "to": "adam:ADSL.TRTSDT"},
    {"type": "derives_from", "from": "adam:ADSL.BMIBL", "to": "adam:ADSL.WEIGHTBL"},
    {"type": "derives_from", "from": "adam:ADSL.BMIBL", "to": "adam:ADSL.HEIGHTBL"},
    {"type": "derives_from", "from": "adam:ADSL.SITEID", "to": "sdtm:DM.SITEID"},
]
# What the decisions of the gold vector set (the compile's binds): the baseline record of
# weight sets WEIGHTBL; a race flag is set through a working column of RACEFL.
BINDS = {("adam.baseline.record", "adam-adsl"): ["adam:ADSL.WEIGHTBL"],
         ("adam.race.flag", "adam-adsl"): ["adam:ADSL._race_any"],
         ("ars.set.safety", "tfl-ae-soc-pt"): ["ars:AS_SAF"]}
THROUGH = {"adam:ADSL.RACEFL": ["_race_any"]}


def _tables(adsl: dict | None = None, adae: dict | None = None) -> dict:
    return {"ADSL": pa.table(adsl or ADSL), "ADAE": pa.table(adae or ADAE)}


def _gold(paths: dict | None = None) -> Build:
    return Build("visible", [], ars=EVENT, adam=_tables(),
                 ard={"ard:A1/1": {"raw_value": 2}, "ard:A1/2": {"raw_value": 1},
                      "ard:A2/1": {"raw_value": 51.0}},
                 paths=paths if paths is not None else {
                     "cell-1": CellPath(("ard:A1/1",), ("A1",)),
                     "cell-2": CellPath(("ard:A1/2",), ("A1",))},
                 edges=EDGES, through=THROUGH)


def _changed(table: dict, column: str, at: int, value: object) -> dict:
    found = {name: list(values) for name, values in table.items()}
    found[column][at] = value
    return found


def _candidate(adam: dict | None = None, ard: dict | None = None,
               pending: dict | None = None) -> Build:
    gold = _gold()
    return Build("visible", [], ars=EVENT, adam=adam if adam is not None else _tables(),
                 ard=ard if ard is not None else dict(gold.ard), pending=pending or {})


def _marked() -> dict[str, str]:
    return layers.mark(_gold(), BINDS)


# ---- decision 1: the layer of a column -------------------------------------------------


def test_every_column_of_gold_has_one_layer():
    marked = _marked()
    every = {f"adam:{name}.{column}" for name, table in _tables().items()
             for column in table.column_names}
    assert set(marked) == every
    assert set(marked.values()) <= set(layers.LAYERS)


def test_a_column_an_analysis_behind_a_printed_cell_reads_is_printed_in_any_role():
    marked = _marked()
    # variable, analysis set, data subset, grouping, and the subject key of each dataset
    for column in ("adam:ADAE.AEDECOD", "adam:ADSL.SAFFL", "adam:ADAE.TRTEMFL",
                   "adam:ADSL.TRT01A", "adam:ADSL.USUBJID", "adam:ADAE.USUBJID"):
        assert marked[column] == "printed", column


def test_a_column_a_printed_column_derives_from_is_printed():
    marked = _marked()
    assert marked["adam:ADSL.ARM"] == "printed"
    assert marked["adam:ADAE.ASTDT"] == "printed"


def test_a_column_only_an_analysis_no_cell_shows_reads_is_used():
    assert _marked()["adam:ADSL.AGE"] == "used"
    # Planted: the cell of A2 printed; AGE then reaches a printed number.
    shown = _gold({"cell-1": CellPath(("ard:A1/1",), ("A1",)),
                   "cell-3": CellPath(("ard:A2/1",), ("A2",))})
    assert layers.mark(shown, BINDS)["adam:ADSL.AGE"] == "printed"


def test_a_column_a_decision_reaches_and_no_printed_number_reads_is_used():
    marked = _marked()
    assert marked["adam:ADSL.WEIGHTBL"] == "used"   # a decision sets it
    assert marked["adam:ADSL.RACEFL"] == "used"     # a decision sets its working column
    assert marked["adam:ADSL.BMIBL"] == "used"      # it derives from a column a decision sets
    assert marked["adam:ADSL.HEIGHTBL"] == "used"   # a used column derives from it
    # Planted: no decision sets WEIGHTBL or RACEFL's working column.
    bare = layers.mark(_gold(), {})
    for column in ("adam:ADSL.WEIGHTBL", "adam:ADSL.RACEFL", "adam:ADSL.BMIBL",
                   "adam:ADSL.HEIGHTBL"):
        assert bare[column] == "conformance", column


def test_every_other_column_is_conformance():
    marked = _marked()
    assert {column for column, layer in marked.items() if layer == "conformance"} == CONFORMANCE
    assert {column for column, layer in marked.items() if layer == "used"} == USED
    assert {column for column, layer in marked.items() if layer == "printed"} == PRINTED


def test_a_gold_build_with_no_printed_cell_prints_no_column():
    marked = layers.mark(_gold({}), BINDS)
    assert "printed" not in marked.values()
    assert marked["adam:ADAE.AEDECOD"] == "used"    # A1 still reads it


# ---- decision 2: the share of equal values per layer -----------------------------------


def _scored(candidate: Build) -> dict:
    return layers.score(_gold(), candidate, BINDS)


def _all_right(found: dict) -> dict[str, bool]:
    return {layer: found["adam"][layer]["right"] == found["adam"][layer]["of"]
            for layer in layers.LAYERS}


def test_the_same_tables_are_right_in_every_value_of_every_layer():
    found = _scored(_candidate())
    adsl, adae = len(ADSL["USUBJID"]), len(ADAE["USUBJID"])
    of = {"printed": 4 * adsl + 4 * adae, "used": 5 * adsl, "conformance": 2 * adsl + 2 * adae}
    assert {layer: found["adam"][layer]["of"] for layer in layers.LAYERS} == of
    assert all(_all_right(found).values())
    assert found["adam"]["waiting"] == 0
    assert found["adam"]["core"] is None
    assert found["ard"] == {"right": 3, "of": 3, "extra": 0}


@pytest.mark.parametrize(("column", "value", "moved"), [
    ("WEIGHTBL", 99.9, "used"),         # the issue's example: baseline weight, no table prints it
    ("AGE", 18, "used"),
    ("SITEID", "09", "conformance"),
    ("SAFFL", "N", "printed"),
    ("TRT01A", "B", "printed"),
])
def test_a_value_changed_in_a_column_of_adsl_moves_its_layer_only(column, value, moved):
    found = _scored(_candidate(adam=_tables(adsl=_changed(ADSL, column, 0, value))))
    assert found["adam"][moved]["of"] - found["adam"][moved]["right"] == 1
    assert {layer for layer, right in _all_right(found).items() if not right} == {moved}


@pytest.mark.parametrize(("column", "value", "moved"), [
    ("AEDECOD", "DIZZINESS", "printed"),
    ("ASTDT", 1, "printed"),
    ("AESEV", "MODERATE", "conformance"),
])
def test_a_value_changed_in_a_column_of_adae_moves_its_layer_only(column, value, moved):
    found = _scored(_candidate(adam=_tables(adae=_changed(ADAE, column, 2, value))))
    assert found["adam"][moved]["of"] - found["adam"][moved]["right"] == 1
    assert {layer for layer, right in _all_right(found).items() if not right} == {moved}


def test_a_dataset_the_candidate_lacks_is_wrong_in_every_value():
    found = _scored(_candidate(adam={"ADSL": pa.table(ADSL)}))
    adae = len(ADAE["USUBJID"])
    assert found["adam"]["printed"]["of"] - found["adam"]["printed"]["right"] == 4 * adae
    assert found["adam"]["conformance"]["of"] - found["adam"]["conformance"]["right"] == 2 * adae
    assert found["adam"]["used"]["right"] == found["adam"]["used"]["of"]


def test_a_column_the_candidate_lacks_is_wrong_in_every_record():
    lacking = {name: values for name, values in ADSL.items() if name != "WEIGHTBL"}
    found = _scored(_candidate(adam=_tables(adsl=lacking)))
    assert found["adam"]["used"]["of"] - found["adam"]["used"]["right"] == len(ADSL["USUBJID"])


def test_tables_of_other_records_are_wrong_in_every_value_of_the_dataset():
    other = _changed(ADAE, "AESEQ", 1, 7)       # a record key: the records are other records
    found = _scored(_candidate(adam=_tables(adae=other)))
    adae = len(ADAE["USUBJID"])
    assert found["adam"]["printed"]["of"] - found["adam"]["printed"]["right"] == 4 * adae
    assert found["adam"]["conformance"]["of"] - found["adam"]["conformance"]["right"] == 2 * adae


def test_a_candidate_whose_build_stopped_is_wrong_in_every_value():
    stopped = Build("visible", [], failure="compile: a planted failure")
    found = _scored(stopped)
    assert all(found["adam"][layer]["right"] == 0 for layer in layers.LAYERS)
    assert found["ard"] == {"right": 0, "of": 3, "extra": 0}


def test_a_column_that_waits_leaves_every_count_and_is_counted_apart():
    found = _scored(_candidate(adam=_tables(adsl=_changed(ADSL, "WEIGHTBL", 0, None)),
                               pending={"adam:ADSL.WEIGHTBL": (("adam.baseline.record",
                                                                 "adam-adsl"),)}))
    assert found["adam"]["waiting"] == len(ADSL["USUBJID"])
    assert found["adam"]["used"]["of"] == 4 * len(ADSL["USUBJID"])
    assert found["adam"]["used"]["right"] == found["adam"]["used"]["of"]


def test_a_dataset_that_waits_as_a_whole_leaves_every_count_and_is_counted_apart():
    """N1 of read-1e's review: for a decision without a value the compiler's pending mode
    may leave out a whole dataset (`adam:<DATASET>`, compiler.py); every value of it waits,
    as each of its columns would, and none is counted wrong."""
    adae = len(ADAE) * len(ADAE["USUBJID"])
    whole = Build("visible", [], ars=EVENT, adam={"ADSL": pa.table(ADSL)},
                  ard=dict(_gold().ard), pending={"adam:ADAE": (("adam.teae.rule", "x"),)})
    found = _scored(whole)
    assert found["adam"]["waiting"] == adae
    assert all(found["adam"][layer]["right"] == found["adam"][layer]["of"]
               for layer in layers.LAYERS)
    assert sum(found["adam"][layer]["of"] for layer in layers.LAYERS) + adae == sum(
        len(table) * len(table["USUBJID"]) for table in (ADSL, ADAE))


def test_the_results_right_of_gold_and_extra_apart():
    gold = _gold()
    ard = {**gold.ard, "ard:A1/2": {"raw_value": 5}, "ard:A9/1": {"raw_value": 1}}
    del ard["ard:A2/1"]
    found = _scored(_candidate(ard=ard))
    assert found["ard"] == {"right": 1, "of": 3, "extra": 1}


def test_the_results_of_an_analysis_that_waits_leave_the_count():
    gold = _gold()
    ard = {key: row for key, row in gold.ard.items() if not key.startswith("ard:A2/")}
    found = _scored(_candidate(ard=ard, pending={"ars:A2": (("ars.set.safety", "x"),)}))
    assert found["ard"] == {"right": 2, "of": 2, "extra": 0}


def test_the_layers_and_the_shares_are_the_same_twice():
    candidate = _candidate(adam=_tables(adsl=_changed(ADSL, "AGE", 1, 30)))
    assert layers.score(_gold(), candidate, BINDS) == layers.score(_gold(), candidate, BINDS)
    assert list(layers.mark(_gold(), BINDS)) == sorted(layers.mark(_gold(), BINDS))


# ---- the decisions on the path of a printed cell (ADR-046, decision 5) ----------------------

# Two outputs: T-AE shows A1 in two cells; T-AGE shows nothing of this event (no cell). The
# layout of each names its output; a decision sets parts of a layout.
GRIDS = {"T-AE": {"rows": [{"cells": [{"id": "cell-1"}, {"id": "cell-2"}]}]},
         "T-AGE": {"rows": []}}
LAYOUTS = {"tfl-ae-soc-pt": {"output": "T-AE"}, "tfl-demographics": {"output": "T-AGE"}}
PATH_BINDS = {
    ("adam.trt.source", "mod-trt"): ["adam:ADSL.ARM"],          # TRT01A derives from ARM
    ("adam.teae.rule", "mod-ae"): ["adam:ADAE._start"],         # a working column of TRTEMFL
    ("ars.set.safety", "tfl-ae-soc-pt"): ["ars:AS_SAF"],        # what A1 names
    ("adam.baseline.record", "adam-adsl"): ["adam:ADSL.WEIGHTBL"],  # used, on no path
    ("ars.age.stats", "tfl-demographics"): ["ars:A2"],          # A2: no cell shows it
}
LAYOUT_BINDS = {("tfl.percent.format", "tfl-ae-soc-pt"): ["layout:tfl-ae-soc-pt/percent"],
                ("tfl.age.format", "tfl-demographics"): ["layout:tfl-demographics/stats"]}


def _shown() -> Build:
    gold = _gold()
    gold.grids, gold.layouts = GRIDS, LAYOUTS
    gold.through = {**THROUGH, "adam:ADAE.TRTEMFL": ["_start"]}
    return gold


def test_the_decisions_on_the_path_of_a_cell_and_none_off_it():
    found = layers.on_path(_shown(), PATH_BINDS, LAYOUT_BINDS, {"T-AE"})
    assert found == {("adam.trt.source", "mod-trt"), ("adam.teae.rule", "mod-ae"),
                     ("ars.set.safety", "tfl-ae-soc-pt"),
                     ("tfl.percent.format", "tfl-ae-soc-pt")}
    # Every output: T-AGE has no cell, so A2 is on no path still; its layout is.
    every = layers.on_path(_shown(), PATH_BINDS, LAYOUT_BINDS)
    assert every == found | {("tfl.age.format", "tfl-demographics")}


@pytest.mark.parametrize(("change", "lost"), [
    # Each element of the path planted away alone: its decision leaves the path.
    ("no derives_from", ("adam.trt.source", "mod-trt")),
    ("no working column", ("adam.teae.rule", "mod-ae")),
    ("no analysis set", ("ars.set.safety", "tfl-ae-soc-pt")),
    ("no layout", ("tfl.percent.format", "tfl-ae-soc-pt")),
])
def test_each_element_of_a_path_is_planted_away_alone(change, lost):
    gold = _shown()
    if change == "no derives_from":
        gold.edges = [edge for edge in EDGES if edge["from"] != "adam:ADSL.TRT01A"]
    elif change == "no working column":
        gold.through = dict(THROUGH)
    elif change == "no analysis set":
        gold.ars = {**EVENT, "analyses": [{key: value for key, value in EVENT["analyses"][0].items()
                                           if key != "analysisSetId"}, EVENT["analyses"][1]]}
    else:
        gold.layouts = {"tfl-demographics": LAYOUTS["tfl-demographics"]}
    whole = layers.on_path(_shown(), PATH_BINDS, LAYOUT_BINDS, {"T-AE"})
    assert layers.on_path(gold, PATH_BINDS, LAYOUT_BINDS, {"T-AE"}) == whole - {lost}


@pytest.mark.parametrize(("element", "on"), [
    # On the path of the cells of T-AE: the output; A1, behind them, with its analysis set,
    # data subset, method and grouping; a column A1 reads; one that column derives from
    # (TRT01A from ARM); a working column of a column it reads (TRTEMFL's _start).
    ("ars:T-AE", True), ("ars:A1", True), ("ars:AS_SAF", True), ("ars:DS_TEAE", True),
    ("ars:M_COUNT", True), ("ars:G_TRT", True), ("adam:ADAE.AEDECOD", True),
    ("adam:ADSL.ARM", True), ("adam:ADAE._start", True),
    # On no path: an output no cell of T-AE is of, an analysis no cell shows, a column only
    # it reads, a working column of a column no analysis behind a cell reads.
    ("ars:T-AGE", False), ("ars:A2", False), ("adam:ADSL.AGE", False),
    ("adam:ADSL._race_any", False),
])
def test_a_decision_that_binds_one_element_alone_is_on_the_path_exactly_when_it_is(element, on):
    """N7 of read-1e's review: each kind of element on the path of a cell (ADR-046, amendment
    after score-parts, point 4) puts a decision that binds it and nothing else on the path;
    an element on no path does not."""
    key = ("planted.decision", "planted-unit")
    found = layers.on_path(_shown(), {key: [element]}, {}, {"T-AE"})
    assert found == ({key} if on else set()), element


# ---- the gold of stage T (F1 of read-1e's review) -----------------------------------------


class _Machine:
    """Builds as `Machine._build` does: from SDTM it runs ADaM, which gives the
    `derives_from` edges and the working columns; ADaM given (stage T) is taken as it is,
    and the build has neither."""

    def build(self, records, data, arms):
        gold = _shown()
        if data.adam is None:
            return gold
        return Build(data.name, [], ars=gold.ars, adam=dict(data.adam), ard=dict(gold.ard),
                     paths=gold.paths, grids=gold.grids, layouts=gold.layouts)


def test_the_gold_of_stage_t_is_marked_and_walked_as_the_gold_of_stage_c():
    """At stage T the gold is built again on the ADaM of the stage-C gold. `scorer.staged`
    gives it the stage-C gold's edges and working columns, so every column is in one layer
    and every decision on one path at both stages (ADR-046, decisions 1 and 5). Without
    them, ASTDT and ARM went from printed and BMIBL, HEIGHTBL and RACEFL from used to
    conformance, and a decision bound to ARM or to a working column left the path."""
    from types import SimpleNamespace

    from specfirst.score import scorer
    from specfirst.score.candidate import Data

    staged = {}
    for stage in ("C", "T"):
        case = SimpleNamespace(id="case", stage=stage, data={"visible": Data("visible")},
                               gold_vector=lambda: [], arms=lambda records: None)
        staged[stage] = scorer.staged(_Machine(), case, "visible")[1]
    assert staged["T"].data.startswith("visible/T/")
    assert layers.mark(staged["T"], BINDS) == layers.mark(staged["C"], BINDS) == _marked()
    path = {stage: layers.on_path(built, PATH_BINDS, LAYOUT_BINDS, {"T-AE"})
            for stage, built in staged.items()}
    assert path["T"] == path["C"] == layers.on_path(_shown(), PATH_BINDS, LAYOUT_BINDS,
                                                    {"T-AE"})
