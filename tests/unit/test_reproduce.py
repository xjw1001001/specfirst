"""real-6 (ADR-042): the comparison and the proofs of a reproduction kit, on small tables.

Each check is first shown to fail on a planted defect (rule R5): a cell that differs, a
row or a variable one side lacks, an entry that explains nothing, a selection that is
not exact, a relabel that merges two values, an input that does not give the reference's
value, a quote outside its lines. The kit tests on the pinned pharmaverse data are in
tests/reproduce.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import re
from pathlib import Path

import pyarrow as pa
import pytest
import yaml

from specfirst import kit as kits
from specfirst import rda
from specfirst import reproduce as rp


def table(**columns) -> pa.Table:
    return pa.table(columns)


def adsl(**extra) -> pa.Table:
    base = {"USUBJID": ["01", "02", "03"], "AGE": [30.0, 70.0, 50.0],
            "AGEGR1": ["18-64", ">64", "18-64"], "SAFFL": ["Y", "Y", "N"]}
    base.update(extra)
    return table(**base)


def write_exceptions(tmp_path: Path, adam: dict) -> list[rp.Entry]:
    path = tmp_path / "exceptions.yaml"
    path.write_text(yaml.safe_dump({"exceptions": 0, "adam": adam}), encoding="ascii")
    return rp.load_exceptions(path)


def explain(diffs, entries, inputs=None) -> rp.Explanation:
    """The check with our values pinned as they are (`rp.pinned`): the tests of the
    proofs. The pins have tests of their own, with `rp.explain`."""
    return rp.explain(diffs, rp.pinned(diffs, entries, inputs), inputs)


# ---- compare -----------------------------------------------------------------------------


def test_equal_tables_have_no_difference():
    diff = rp.compare("ADSL", adsl(), adsl())
    assert diff.only_reference == diff.only_built == []
    assert diff.equal_variables() == ["AGE", "AGEGR1", "SAFFL"]
    assert explain({"ADSL": diff}, []).ok


def test_a_planted_cell_is_a_difference_no_entry_explains():
    built = adsl(SAFFL=["Y", "N", "N"])
    diff = rp.compare("ADSL", adsl(), built)
    assert diff.variables["SAFFL"].differ == [("02",)]
    made = explain({"ADSL": diff}, [])
    assert not made.ok
    assert made.unexplained == ["ADSL.SAFFL: 1 of 3 cells differ: ('02',)"]


def test_numbers_are_equal_within_the_tolerance_and_nan_equals_nan():
    ref = adsl(AGE=[30.0, math.nan, 50.0])
    assert not rp.compare("ADSL", ref, adsl(AGE=[30.0 + 1e-12, math.nan, 50.0]))\
        .variables["AGE"].differ
    assert rp.compare("ADSL", ref, adsl(AGE=[30.0 + 1e-8, math.nan, 50.0]))\
        .variables["AGE"].differ == [("01",)]
    assert rp.compare("ADSL", ref, adsl(AGE=[30.0, 70.0, 50.0])).variables["AGE"].differ \
        == [("02",)]


def test_an_empty_text_and_a_missing_value_are_apart():
    diff = rp.compare("ADSL", adsl(SAFFL=["Y", "", "N"]), adsl(SAFFL=["Y", None, "N"]))
    assert diff.variables["SAFFL"].differ == [("02",)]


def test_a_datetime_in_utc_is_the_same_wall_time_as_ours_without_a_zone():
    moment = dt.datetime(2020, 1, 2, 3, 4)
    ref = adsl(TRTSDTM=pa.array([moment] * 3, pa.timestamp("us", tz="UTC")))
    same = adsl(TRTSDTM=pa.array([moment] * 3, pa.timestamp("us")))
    later = adsl(TRTSDTM=pa.array([moment, moment, moment + dt.timedelta(minutes=1)],
                                  pa.timestamp("us")))
    assert not rp.compare("ADSL", ref, same).variables["TRTSDTM"].differ
    assert rp.compare("ADSL", ref, later).variables["TRTSDTM"].differ == [("03",)]


def test_a_date_and_a_text_are_kinds_apart():
    ref = adsl(TRTSDT=pa.array([dt.date(2020, 1, 1)] * 3, pa.date32()))
    ours = adsl(TRTSDT=["2020-01-01"] * 3)
    found = rp.compare("ADSL", ref, ours).variables["TRTSDT"]
    assert found.kinds == ("date", "text") and len(found.differ) == 3


def test_rows_and_variables_of_one_side_and_working_columns():
    ref = adsl(DTHFL=[None, "Y", None])
    ours = table(USUBJID=["01", "02", "04"], AGE=[30.0, 70.0, 20.0],
                 AGEGR1=["18-64", ">64", "18-64"], SAFFL=["Y", "Y", "Y"],
                 RANDFL=["Y", "Y", "Y"], _WORK=[1, 2, 3])
    diff = rp.compare("ADSL", ref, ours)
    assert diff.only_reference == [("03",)] and diff.only_built == [("04",)]
    assert diff.variables["DTHFL"].side == "reference"
    assert diff.variables["RANDFL"].side == "built"
    assert "_WORK" not in diff.variables
    made = explain({"ADSL": diff}, [])
    assert sorted(made.unexplained) == [
        "ADSL.DTHFL: only the reference has it", "ADSL.RANDFL: only our build has it",
        "ADSL: 1 rows only our build has: ('04',)",
        "ADSL: 1 rows only the reference has: ('03',)"]


def test_a_key_twice_is_refused():
    with pytest.raises(rp.ReproduceError, match="twice"):
        rp.compare("ADSL", adsl(USUBJID=["01", "01", "03"]), adsl())


def advs(vsseq, adt, visitnum, aval, **extra) -> pa.Table:
    base = {"USUBJID": ["01"] * 3, "PARAMCD": ["DIABP"] * 3, "DTYPE": [None, None, "LOV"],
            "ATPTN": [None] * 3, "VSSEQ": vsseq, "ADT": adt, "VISITNUM": visitnum,
            "AVAL": aval}
    base.update(extra)
    return table(**base)


def test_an_end_of_treatment_record_is_matched_whichever_record_it_repeats():
    days = [dt.date(2014, 1, 2), dt.date(2014, 3, 2)]
    # The reference's EOT repeats the first visit, ours the second: one row each, matched.
    ref = advs([1.0, 2.0, 1.0], [*days, days[0]], [8.0, 13.0, 8.0], [70.0, 80.0, 70.0])
    ours = advs([1.0, 2.0, 2.0], [*days, days[1]], [8.0, 13.0, 13.0], [70.0, 80.0, 80.0],
                _ROWKIND=["", "", "EOT"])
    diff = rp.compare("ADVS", ref, ours)
    assert diff.keys == ("USUBJID", "PARAMCD", "DTYPE", "ATPTN", "_RECORD")
    assert diff.only_reference == diff.only_built == []
    eot = ("01", "DIABP", "LOV", None, None)
    for name in ("VSSEQ", "ADT", "VISITNUM", "AVAL"):
        assert diff.variables[name].differ == [eot], name
    # A collected record is its VSSEQ, ADT and VISITNUM: another VSSEQ is another row.
    other = advs([1.0, 3.0, 1.0], [*days, days[0]], [8.0, 13.0, 8.0], [70.0, 80.0, 70.0])
    diff = rp.compare("ADVS", ref, other)
    assert [key[4] for key in diff.only_reference] == ["2.0|2014-03-02|13.0"]
    assert [key[4] for key in diff.only_built] == ["3.0|2014-03-02|13.0"]
    assert diff.variables["AVAL"].differ == []


def test_two_averages_on_one_date_are_two_rows_by_their_analysis_visit():
    day = dt.date(2013, 5, 23)
    ref = table(USUBJID=["01", "01"], PARAMCD=["DIABP", "DIABP"],
                DTYPE=["AVERAGE", "AVERAGE"], ATPTN=[None, None], VSSEQ=[None, None],
                ADT=[day, day], VISITNUM=[None, None], AVISIT=["Week 2", None],
                AVAL=[70.0, 72.0])
    diff = rp.compare("ADVS", ref, ref.slice(0, 1))
    assert [key[4] for key in diff.only_reference] == ["None|2013-05-23|None|None"]
    with pytest.raises(rp.ReproduceError, match="twice"):
        rp.compare("ADVS", ref.set_column(7, "AVISIT", pa.array(["Week 2"] * 2)), ref)


# ---- the exceptions ------------------------------------------------------------------------


def test_the_exceptions_file_is_held_to_its_form(tmp_path):
    with pytest.raises(rp.ReproduceError, match="class must be"):
        write_exceptions(tmp_path, {"ADSL": [{"variable": "X", "class": "nice",
                                              "proof": {"kind": "not_built"}}]})
    with pytest.raises(rp.ReproduceError, match="backlog"):
        write_exceptions(tmp_path, {"ADSL": [{"variable": "X", "class": "catalog_gap",
                                              "proof": {"kind": "not_built"}}]})
    with pytest.raises(rp.ReproduceError, match="unknown key"):
        write_exceptions(tmp_path, {"ADSL": [{"variable": "X", "class": "form", "why": 1,
                                              "proof": {"kind": "not_built"}}]})
    with pytest.raises(rp.ReproduceError, match="names a 'variable'"):
        write_exceptions(tmp_path, {"ADSL": [{"class": "form", "proof": {"kind": "cells"}}]})
    with pytest.raises(rp.ReproduceError, match="exactly one of"):
        write_exceptions(tmp_path, {"ADSL": [{"variable": "X", "class": "form", "proof": {
            "kind": "cells", "where": [{"column": "A", "equals": 1, "missing": True}]}}]})


def test_variables_of_one_side_are_explained_and_an_entry_without_a_difference_fails(tmp_path):
    ref, ours = adsl(DTHFL=[None, "Y", None]), adsl(RANDFL=["Y", "Y", "Y"])
    entries = write_exceptions(tmp_path, {"ADSL": [
        {"variable": "DTHFL", "class": "catalog_gap", "backlog": "i60.death",
         "proof": {"kind": "not_built"}},
        {"variable": "RANDFL", "class": "not_in_reference", "proof": {"kind": "not_reference"}},
    ]})
    assert explain({"ADSL": rp.compare("ADSL", ref, ours)}, entries).ok
    made = explain({"ADSL": rp.compare("ADSL", adsl(), adsl())}, entries)
    assert made.problems == ["adam.ADSL[0]: ADSL has no variable DTHFL",
                             "adam.ADSL[1]: ADSL has no variable RANDFL"]


def test_a_gap_names_a_record_the_backlog_holds(tmp_path):
    root = Path(__file__).resolve().parents[2]
    entries = write_exceptions(tmp_path, {"ADSL": [
        {"variable": "DTHFL", "class": "catalog_gap", "backlog": "i60.death",
         "proof": {"kind": "not_built"}},
        {"variable": "RANDFL", "class": "catalog_gap", "backlog": "pv.oncology",
         "proof": {"kind": "not_reference"}}]})
    assert rp.backlog_problems(root, entries) == [
        "adam.ADSL[0]: the backlog record i60.death is not in standard/BACKLOG.yaml"]
    outcome = rp.Outcome("pv", backlog_problems=rp.backlog_problems(root, entries))
    assert not outcome.ok
    assert "BACKLOG adam.ADSL[0]: the backlog record i60.death is not in " \
        "standard/BACKLOG.yaml" in rp.report_lines(outcome)
    assert rp.backlog_problems(root, entries[1:]) == []


def test_a_cells_proof_selects_exactly_the_cells_that_differ(tmp_path):
    ref = adsl(AGEGR1=["18-64", "Missing", "18-64"])
    ours = adsl(AGEGR1=["18-64", None, "18-64"])
    diff = {"ADSL": rp.compare("ADSL", ref, ours)}
    good = write_exceptions(tmp_path, {"ADSL": [{"variable": "AGEGR1", "class": "template_rule",
                                                 "proof": {"kind": "cells", "where": [
                                                     {"column": "AGEGR1",
                                                      "equals": "Missing"}]}}]})
    assert explain(diff, good).ok
    wide = write_exceptions(tmp_path, {"ADSL": [{"variable": "AGEGR1", "class": "template_rule",
                                                 "proof": {"kind": "cells", "where": [
                                                     {"column": "SAFFL", "equals": "Y"}]}}]})
    assert explain(diff, wide).problems == \
        ["adam.ADSL[0]: 1 selected cells are equal: ('01',)"]
    narrow = write_exceptions(tmp_path, {"ADSL": [{"variable": "AGEGR1", "class": "template_rule",
                                                   "proof": {"kind": "cells", "where": [
                                                       {"column": "USUBJID", "equals": "03"}]}}]})
    assert explain(diff, narrow).problems == [
        "adam.ADSL[0]: 1 differing cells not selected: ('02',)",
        "adam.ADSL[0]: 1 selected cells are equal: ('03',)"]


def test_a_blank_proof_holds_only_for_an_empty_text_against_a_missing_value(tmp_path):
    entries = write_exceptions(tmp_path, {"ADSL": [{"variable": "SAFFL", "class": "form",
                                                    "proof": {"kind": "blank"}}]})
    ok = {"ADSL": rp.compare("ADSL", adsl(SAFFL=["Y", "", "N"]), adsl(SAFFL=["Y", None, "N"]))}
    assert explain(ok, entries).ok
    bad = {"ADSL": rp.compare("ADSL", adsl(SAFFL=["Y", "", "N"]), adsl(SAFFL=["Y", "N", "N"]))}
    assert explain(bad, entries).problems == [
        "adam.ADSL[0]: 1 cells differ by more than an empty text: ('02',)"]


def test_a_relabel_is_one_to_one_and_names_only_values_that_differ(tmp_path):
    ref, ours = adsl(), adsl(AGEGR1=["18-<65", ">=65", "18-<65"])
    diff = {"ADSL": rp.compare("ADSL", ref, ours)}

    def entry(mapping):
        return write_exceptions(tmp_path, {"ADSL": [{"variable": "AGEGR1", "class": "form",
                                                     "proof": {"kind": "relabel",
                                                               "map": mapping}}]})

    assert explain(diff, entry({"18-64": "18-<65", ">64": ">=65"})).ok
    merged = explain(diff, entry({"18-64": "18-<65", ">64": "18-<65"})).problems
    assert "adam.ADSL[0]: the map gives two values one label: it is not a relabel" in merged
    unused = explain(diff, entry({"18-64": "18-<65", ">64": ">=65", "<18": "<18"})).problems
    assert unused == ["adam.ADSL[0]: the map names values no differing cell has: ['<18']"]
    # A map that gives another value than ours (review F4).
    assert explain(diff, entry({"18-64": "18-<65", ">64": ">65"})).problems == [
        "adam.ADSL[0]: 1 cells differ under the map, selected or of a value it names: "
        "('02',)"]


def test_a_relabel_holds_its_map_on_equal_cells_and_compares_values(tmp_path):
    # Review F2: a code that is a key and a value of the map (2 -> 4, 4 -> 5). Our third
    # cell keeps 4 where the map gives 5: it is equal, and the map does not hold there.
    ref = adsl(VISN=[2.0, 4.0, 4.0])
    diff = {"ADSL": rp.compare("ADSL", ref, adsl(VISN=[4.0, 5.0, 4.0]))}

    def entry(mapping):
        return write_exceptions(tmp_path, {"ADSL": [{"variable": "VISN", "class": "form",
                                                     "proof": {"kind": "relabel",
                                                               "map": mapping}}]})

    assert explain(diff, entry({2: 4, 4: 5})).problems == [
        "adam.ADSL[0]: 1 cells differ under the map, selected or of a value it names: "
        "('03',)"]
    good = {"ADSL": rp.compare("ADSL", ref, adsl(VISN=[4.0, 5.0, 5.0]))}
    assert explain(good, entry({2: 4, 4: 5})).ok
    # Values as the comparison sees them: 4 and 4.0 are one label.
    merged = {"ADSL": rp.compare("ADSL", adsl(VISN=[2.0, 3.0, 4.0]),
                                 adsl(VISN=[4.0, 4.0, 5.0]))}
    assert "adam.ADSL[0]: the map gives two values one label: it is not a relabel" in \
        explain(merged, entry({2: 4, 3: 4.0, 4: 5})).problems
    # A value the map leaves as it is counts: A -> B beside a cell that keeps B.
    kept = {"ADSL": rp.compare("ADSL", adsl(VISN=["A", "B", "A"]),
                               adsl(VISN=["B", "B", "B"]))}
    assert explain(kept, entry({"A": "B"})).problems == [
        "adam.ADSL[0]: the map gives two values one label: it is not a relabel"]


def test_a_relabel_holds_its_map_on_every_row_of_a_value_it_names(tmp_path):
    # Review N9: the selection leaves out the row of a value the map names, where ours
    # keeps the reference's value; a relabel that reads our side.
    diff = {"ADSL": rp.compare("ADSL", adsl(VISN=[2.0, 2.0, 3.0]),
                               adsl(VISN=[4.0, 2.0, 3.0]))}
    relabel = {"variable": "VISN", "class": "form", "proof": {
        "kind": "relabel", "map": {2: 4}, "where": [{"column": "USUBJID", "equals": "01"}]}}
    made = explain(diff, write_exceptions(tmp_path, {"ADSL": [relabel]}))
    assert made.problems == ["adam.ADSL[0]: 1 cells differ under the map, selected or of a "
                             "value it names: ('02',)"]
    with pytest.raises(rp.ReproduceError, match="its side is the reference"):
        write_exceptions(tmp_path, {"ADSL": [{**relabel, "proof": {**relabel["proof"],
                                                                   "side": "built"}}]})


def test_our_values_where_a_proof_leaves_them_open_are_pinned(tmp_path):
    ref = adsl(AGEGR1=["18-64", "Missing", "18-64"])
    diff = {"ADSL": rp.compare("ADSL", ref, adsl(AGEGR1=["18-64", None, "18-64"]))}
    item = {"variable": "AGEGR1", "class": "template_rule",
            "proof": {"kind": "cells", "where": [{"column": "AGEGR1", "equals": "Missing"}]}}
    unpinned = rp.explain(diff, write_exceptions(tmp_path, {"ADSL": [item]}))
    pin = unpinned.explained[0].ours
    assert unpinned.problems == [
        f"adam.ADSL[0]: our values in its 1 cells are not pinned (ours: {pin})"]
    good = write_exceptions(tmp_path, {"ADSL": [{**item, "ours": pin}]})
    assert rp.explain(diff, good).ok
    # Review F3: our value in an explained cell changes, and the pin fails.
    moved = {"ADSL": rp.compare("ADSL", ref, adsl(AGEGR1=["18-64", "Other", "18-64"]))}
    made = rp.explain(moved, good)
    assert made.problems == [
        f"adam.ADSL[0]: our values in its 1 cells are not those pinned: "
        f"{made.explained[0].ours}, pinned {pin}"]
    # A list of variables maps its names to their pins.
    listed = write_exceptions(tmp_path, {"ADSL": [{**item, "variable": None,
                                                   "variables": ["AGEGR1"],
                                                   "ours": {"AGEGR1": pin}}]})
    assert rp.explain(diff, listed).ok
    with pytest.raises(rp.ReproduceError, match="maps some of them"):
        write_exceptions(tmp_path, {"ADSL": [{**item, "variable": None, "variables": ["AGEGR1"],
                                              "ours": {"SEX": pin}}]})
    with pytest.raises(rp.ReproduceError, match="16 hex"):
        write_exceptions(tmp_path, {"ADSL": [{**item, "ours": "sha256:abc"}]})
    # A relabel fixes ours by the reference's value: it takes no pin.
    with pytest.raises(rp.ReproduceError, match="leaves them open"):
        write_exceptions(tmp_path, {"ADSL": [{"variable": "AGEGR1", "class": "form", "ours": pin,
                                              "proof": {"kind": "relabel", "map": {"a": "b"}}}]})
    # A variable only we have, and the rows only we have, are pinned.
    only = {"ADSL": rp.compare("ADSL", adsl(), adsl(RANDFL=["Y", "Y", "N"]))}
    rand = rp.pinned(only, write_exceptions(tmp_path, {"ADSL": [
        {"variable": "RANDFL", "class": "not_in_reference", "proof": {"kind": "not_reference"}}]}))
    assert rp.explain(only, rand).ok
    changed = {"ADSL": rp.compare("ADSL", adsl(), adsl(RANDFL=["Y", "N", "N"]))}
    assert rp.explain(changed, rand).problems[0].startswith(
        "adam.ADSL[0]: our values in its 3 cells are not those pinned: ")
    extra = adsl(USUBJID=["01", "02", "04"])
    rows = {"ADSL": rp.compare("ADSL", adsl().slice(0, 2), extra)}
    ours_only = rp.pinned(rows, write_exceptions(tmp_path, {"ADSL": [
        {"rows": "built", "class": "not_in_reference",
         "proof": {"kind": "rows", "where": [{"column": "USUBJID", "equals": "04"}]}}]}))
    assert rp.explain(rows, ours_only).ok
    other = {"ADSL": rp.compare("ADSL", adsl().slice(0, 2),
                                adsl(USUBJID=["01", "02", "04"], AGE=[30.0, 70.0, 51.0]))}
    assert rp.explain(other, ours_only).problems[0].startswith(
        "adam.ADSL[0]: our values in its 1 rows are not those pinned: ")
    # The report holds the digest of each dataset we built: P1 compares it.
    assert rows["ADSL"].built_sha256 != other["ADSL"].built_sha256


def test_a_condition_names_a_column_of_the_side_it_reads(tmp_path):
    ref = adsl(AGEGR1=["18-64", "Missing", "18-64"])
    diff = {"ADSL": rp.compare("ADSL", ref, adsl(AGEGR1=["18-64", None, "18-64"],
                                                 RANDFL=["Y", "Y", "Y"]))}
    item = {"variable": "AGEGR1", "class": "template_rule",
            "proof": {"kind": "cells", "where": [{"column": "AGEGRP", "missing": True}]}}
    made = explain(diff, write_exceptions(tmp_path, {"ADSL": [item]}))
    assert made.problems == [
        "ADSL.RANDFL: only our build has it",
        "adam.ADSL[0]: a condition names AGEGRP, no column of the reference"]
    ours = {**item, "proof": {"kind": "cells", "side": "built", "where": [
        {"column": "RANDFL", "equals": "Y"}], "absent": {"by": ["RANDFL"], "where": []}}}
    assert explain(diff, write_exceptions(tmp_path, {"ADSL": [ours]})).problems == [
        "ADSL.RANDFL: only our build has it",
        "adam.ADSL[0]: absent's 'by' names RANDFL, not a column of both sides"]
    with pytest.raises(rp.ReproduceError, match="proof.side"):
        write_exceptions(tmp_path, {"ADSL": [{**item, "proof": {"kind": "cells",
                                                                "side": "ours"}}]})
    with pytest.raises(rp.ReproduceError, match="proof.side"):
        write_exceptions(tmp_path, {"ADSL": [{"rows": "built", "class": "not_in_reference",
                                              "proof": {"kind": "rows", "side": "reference"}}]})


def test_proofs_that_explain_nothing_or_read_ours_as_the_input(tmp_path):
    # Review N5: a cause only one side has; a rows proof where the side has no row of its
    # own; an input that ours has too.
    diff = {"ADSL": rp.compare("ADSL", adsl(AGEGR1=["18-64", "Missing", "18-64"]),
                               adsl(AGEGR1=["18-64", None, "18-64"]))}
    follows = {"variable": "AGEGR1", "class": "template_rule",
               "proof": {"kind": "follows", "cause": "AGEGRP",
                         "of": {"by": ["USUBJID"], "where": []}}}
    assert explain(diff, write_exceptions(tmp_path, {"ADSL": [follows]})).problems == [
        "adam.ADSL[0]: the cause AGEGRP is not a variable of both sides"]
    rows = {"rows": "built", "class": "not_in_reference", "proof": {"kind": "rows"}}
    assert "adam.ADSL[0]: no row only the built has: the entry explains nothing" in \
        explain(diff, write_exceptions(tmp_path, {"ADSL": [rows]})).problems
    ref = table(USUBJID=["01", "02"], AESEQ=[1.0, 1.0], TRTSDT=["2020-01-02", "2020-02-01"])
    ours = table(USUBJID=["01", "02"], AESEQ=[1.0, 1.0], TRTSDT=["2020-01-01", "2020-02-01"])
    both = table(USUBJID=["01", "02"], TRTSDT=["2020-01-01", "2020-02-01"])
    entries = write_exceptions(tmp_path, {"ADAE": [{"variable": "TRTSDT", "class": "input",
                                                    "proof": {"kind": "input",
                                                              "from": "admiral_adsl.TRTSDT",
                                                              "by": ["USUBJID"]}}]})
    made = explain({"ADAE": rp.compare("ADAE", ref, ours)}, entries, {"admiral_adsl": both})
    assert made.problems == [
        "adam.ADAE[0]: 1 cells of the reference are not admiral_adsl.TRTSDT: ('01', 1.0)",
        "adam.ADAE[0]: 1 of our cells are admiral_adsl.TRTSDT too: ('01', 1.0)"]
    # A kit of another tier is not a reproduction kit.
    with pytest.raises(rp.ReproduceError, match="not a reproduction kit"):
        rp.load(Path(__file__).resolve().parents[2], "cdiscpilot01")


def test_the_record_check_holds_each_citation_and_each_decision_once(tmp_path):
    # Review F4: a record of the kit's gold against a copy of the line it cites.
    root = Path(__file__).resolve().parents[2]
    kit = kits.load_kit(root, "pharmaverse-generic")
    gold = root / "kits" / "pharmaverse-generic" / "gold" / "decisions" / "generic.jsonl"
    record = json.loads(gold.read_text(encoding="ascii").splitlines()[0])
    assert record["citations"] == [{"doc": "ad-adsl", "anchor": "L102",
                                    "quote": "TRT01P = ARM"}]
    program = tmp_path / "gold" / "reference" / "programs" / "ad_adsl.R"
    program.parent.mkdir(parents=True)
    program.write_text("\n" * 101 + "  mutate(TRT01P = ARM, TRT01A = ACTARM) %>%\n",
                       encoding="ascii")
    name = "trt.planned.source (mod-treatment)"
    pinned = next(f.sha256 for f in kit.files if f.path.endswith("programs/ad_adsl.R"))

    def problems(*found):
        return rp.record_problems(root, kit, list(found), tmp_path)

    def cited(**change):
        return {**record, "citations": [{**record["citations"][0], **change}]}

    assert problems(record) == []
    assert problems(record, record) == [f"{name}: answered twice"]
    assert problems(cited(sha256=pinned)) == []
    assert problems(cited(sha256="0" * 64)) == [
        f"{name}: the citation of ad-adsl has a SHA-256 that is not the pinned one"]
    assert problems(cited(doc="ad-adxx")) == [
        f"{name}: the citation names 'ad-adxx', no document of the kit",
        f"{name}: stated, and cites no program of the kit"]
    house = {**record, "citations": [{"doc": "house", "anchor": "Treatment",
                                      "quote": "no such words stand in the house"}]}
    assert problems(house) == [
        f"{name}: the quote 'no such words stand in the house' is not in the house's "
        "STANDARD.md",
        f"{name}: stated, and cites no program of the kit"]


def test_an_input_proof_reads_the_other_input_by_its_keys(tmp_path):
    ref = table(USUBJID=["01", "02"], AESEQ=[1.0, 1.0], TRTSDT=["2020-01-02", "2020-02-01"])
    ours = table(USUBJID=["01", "02"], AESEQ=[1.0, 1.0], TRTSDT=["2020-01-01", "2020-02-01"])
    other = table(USUBJID=["01", "02"], TRTSDT=["2020-01-02", "2020-02-01"])
    diff = {"ADAE": rp.compare("ADAE", ref, ours)}
    entries = write_exceptions(tmp_path, {"ADAE": [{"variable": "TRTSDT", "class": "input",
                                                    "proof": {"kind": "input",
                                                              "from": "admiral_adsl.TRTSDT",
                                                              "by": ["USUBJID"]}}]})
    assert explain(diff, entries, {"admiral_adsl": other}).ok
    wrong = table(USUBJID=["01", "02"], TRTSDT=["2020-01-03", "2020-02-01"])
    assert explain(diff, entries, {"admiral_adsl": wrong}).problems == [
        "adam.ADAE[0]: 1 cells of the reference are not admiral_adsl.TRTSDT: ('01', 1.0)"]
    assert explain(diff, entries, {}).problems == [
        "adam.ADAE[0]: no input column admiral_adsl.TRTSDT"]


def test_a_rows_proof_selects_exactly_the_rows_one_side_has(tmp_path):
    ref = table(USUBJID=["01", "01", "02"], VSSEQ=[1.0, None, 1.0], DTYPE=[None, "AVERAGE", None],
                PARAMCD=["SYSBP", "SYSBP", "SYSBP"])
    ours = table(USUBJID=["01", "02"], VSSEQ=[1.0, 1.0], DTYPE=[None, None],
                 PARAMCD=["SYSBP", "SYSBP"])
    diff = {"ADVS": rp.compare("ADVS", ref, ours, ("USUBJID", "VSSEQ", "DTYPE"))}
    good = write_exceptions(tmp_path, {"ADVS": [{"rows": "reference", "class": "catalog_gap",
                                                 "backlog": "i60.average",
                                                 "proof": {"kind": "rows", "where": [
                                                     {"column": "DTYPE", "equals": "AVERAGE"}]}}]})
    assert explain(diff, good).ok
    wide = write_exceptions(tmp_path, {"ADVS": [{"rows": "reference", "class": "catalog_gap",
                                                 "backlog": "i60.average",
                                                 "proof": {"kind": "rows", "where": [
                                                     {"column": "PARAMCD", "equals": "SYSBP"}]}}]})
    assert explain(diff, wide).problems == [
        "adam.ADVS[0]: 2 rows selected are matched rows: ('01', 1.0, None), ('02', 1.0, None)"]


def test_two_entries_for_one_place_and_an_unknown_dataset_are_problems(tmp_path):
    one = {"variable": "DTHFL", "class": "catalog_gap", "backlog": "i60.death",
           "proof": {"kind": "not_built"}}
    entries = write_exceptions(tmp_path, {"ADSL": [one, one], "ADXX": [one]})
    made = explain({"ADSL": rp.compare("ADSL", adsl(DTHFL=["Y"] * 3), adsl())}, entries)
    assert "ADSL.DTHFL: 2 entries, one is allowed" in made.unexplained
    assert "ADXX: entries for a dataset that is not compared" in made.unexplained


def test_entries_of_one_variable_share_its_differing_cells_each_cell_once(tmp_path):
    ref = adsl(AGEGR1=["18-64", ">64", "Missing"])
    ours = adsl(AGEGR1=["18-<65", ">=65", None])
    diff = {"ADSL": rp.compare("ADSL", ref, ours)}
    relabel = {"variable": "AGEGR1", "class": "form", "proof": {
        "kind": "relabel", "map": {"18-64": "18-<65", ">64": ">=65"},
        "where": [{"column": "AGEGR1", "in": ["18-64", ">64"]}]}}
    missing = {"variable": "AGEGR1", "class": "template_rule", "proof": {
        "kind": "cells", "where": [{"column": "AGEGR1", "equals": "Missing"}]}}
    assert explain(diff, write_exceptions(tmp_path, {"ADSL": [relabel, missing]})).ok
    # A cell no entry selects, a cell two entries select, an entry that selects none.
    made = explain(diff, write_exceptions(tmp_path, {"ADSL": [relabel]}))
    assert made.problems == ["adam.ADSL[0]: 1 differing cells not selected: ('03',)"]
    wide = {**missing, "proof": {"kind": "cells", "where": [{"column": "AGEGR1",
                                                             "present": True}]}}
    made = explain(diff, write_exceptions(tmp_path, {"ADSL": [relabel, wide]}))
    assert made.problems == ["ADSL.AGEGR1: 2 differing cells two entries select: "
                             "('01',), ('02',)"]
    none = {**missing, "proof": {"kind": "cells", "where": [{"column": "AGEGR1",
                                                             "equals": "<18"}]}}
    made = explain(diff, write_exceptions(tmp_path, {"ADSL": [relabel, none]}))
    assert made.problems == [
        "ADSL.AGEGR1: 1 differing cells no entry selects: ('03',)",
        "adam.ADSL[1]: it selects none of the 3 differing cells: the entry explains nothing"]


def test_entries_share_the_rows_one_side_has(tmp_path):
    ref = table(USUBJID=["01", "01", "01", "02"], PARAMCD=["SYSBP", "SYSBP", "MAP", "SYSBP"],
                DTYPE=[None, "AVERAGE", None, None], VSSEQ=[1.0, None, None, 1.0])
    ours = table(USUBJID=["01", "02"], PARAMCD=["SYSBP", "SYSBP"], DTYPE=[None, None],
                 VSSEQ=[1.0, 1.0])
    diff = {"ADVS": rp.compare("ADVS", ref, ours, ("USUBJID", "PARAMCD", "DTYPE", "VSSEQ"))}

    def rows(where):
        return {"rows": "reference", "class": "catalog_gap", "backlog": "pv.x",
                "proof": {"kind": "rows", "where": where}}

    average = rows([{"column": "DTYPE", "equals": "AVERAGE"}])
    derived = rows([{"column": "PARAMCD", "equals": "MAP"}])
    assert explain(diff, write_exceptions(tmp_path, {"ADVS": [average, derived]})).ok
    made = explain(diff, write_exceptions(tmp_path, {"ADVS": [
        average, rows([{"column": "VSSEQ", "missing": True}])]}))
    assert made.problems == ["ADVS: 1 rows only the reference has two entries select: "
                             "('01', 'SYSBP', 'AVERAGE', None)"]


def test_a_list_of_variables_is_one_entry_for_each(tmp_path):
    ref, ours = adsl(DTHFL=[None, "Y", None], DTHDT=[None, "2014-01-02", None]), adsl()
    entries = write_exceptions(tmp_path, {"ADSL": [
        {"variables": ["DTHFL", "DTHDT"], "class": "catalog_gap", "backlog": "pv.x",
         "proof": {"kind": "not_built"}}]})
    assert [(e.variable, e.where) for e in entries] == [
        ("DTHFL", "adam.ADSL[0].DTHFL"), ("DTHDT", "adam.ADSL[0].DTHDT")]
    assert explain({"ADSL": rp.compare("ADSL", ref, ours)}, entries).ok
    for bad in ({"variables": []}, {"variables": "DTHFL"},
                {"variables": ["DTHFL"], "variable": "DTHDT"}):
        with pytest.raises(rp.ReproduceError, match="names a 'variable'"):
            write_exceptions(tmp_path, {"ADSL": [{**bad, "class": "form",
                                                  "proof": {"kind": "not_built"}}]})


OF = {"by": ["USUBJID", "PARAMCD", "ATPTN"], "where": [{"column": "DTYPE", "missing": True}]}
EOT = "('01', 'DIABP', 'LOV', None, None)"


def eot_diff(ref_aval=(70.0, 80.0, 70.0), our_aval=(70.0, 80.0, 80.0)) -> dict:
    """The end-of-treatment row repeats another record than the reference's: its VSSEQ,
    VISITNUM, AVAL and CHG are those of the record it repeats, on each side."""
    ref = advs([1.0, 2.0, 1.0], [None] * 3, [8.0, 13.0, 8.0], list(ref_aval),
               CHG=[-5.0, 5.0, -5.0])
    ours = advs([1.0, 2.0, 2.0], [None] * 3, [8.0, 13.0, 13.0], list(our_aval),
                CHG=[-5.0, 5.0, 5.0])
    return {"ADVS": rp.compare("ADVS", ref, ours)}


def gap(variable, proof, **extra) -> dict:
    return {"variable": variable, "class": "catalog_gap", "backlog": "pv.x", "proof": proof,
            **extra}


CAUSE = gap("VSSEQ", {"kind": "cells", "where": [{"column": "DTYPE", "equals": "LOV"}]})


def follows(variable, cause="VSSEQ", of=None, **proof) -> dict:
    return gap(variable, {"kind": "follows", "cause": cause, "of": of or OF, **proof})


# CHG and VISITNUM, which follow VSSEQ: the entries the tests below set beside their own.
REST = [follows("CHG"), {**follows("VISITNUM"), "variable": None, "variables": ["VISITNUM"]}]


def test_a_follows_is_the_value_of_the_record_its_cause_names_on_each_side(tmp_path):
    # Review F5: the end-of-treatment row's AVAL, CHG and VISITNUM are those of the record
    # its VSSEQ names, on each side.
    def entries(aval):
        return write_exceptions(tmp_path, {"ADVS": [CAUSE, aval, *REST]})

    assert explain(eot_diff(), entries(follows("AVAL"))).ok
    # A value that is not the record's, ours or the reference's.
    made = explain(eot_diff(our_aval=(70.0, 80.0, 81.0)), entries(follows("AVAL")))
    assert made.problems == [
        f"adam.ADVS[1]: 1 cells of our build are not the AVAL of the record their VSSEQ "
        f"names: {EOT}"]
    made = explain(eot_diff(ref_aval=(70.0, 80.0, 71.0)), entries(follows("AVAL")))
    assert made.problems == [
        f"adam.ADVS[1]: 1 cells of the reference are not the AVAL of the record their VSSEQ "
        f"names: {EOT}"]
    # No record meets the conditions, on either side.
    none = follows("AVAL", of={"by": ["USUBJID"], "where": [{"column": "DTYPE",
                                                             "equals": "AVERAGE"}]})
    assert explain(eot_diff(), entries(none)).problems == [
        f"adam.ADVS[1]: 1 cells of {who} {what}: {EOT}" for who in ("the reference", "our build")
        for what in ("find their record by 'of' alone, not by VSSEQ",
                     "name no other record by VSSEQ and USUBJID")]
    # A cause that differs on every row names the row itself, which is no other record
    # (review F5, D1 and D2): SAFFL follows AGE.
    ref, ours = adsl(), adsl(AGE=[31.0, 70.0, 50.0], SAFFL=["N", "Y", "N"])
    age = {"ADSL": rp.compare("ADSL", ref, ours)}
    flagged = write_exceptions(tmp_path, {"ADSL": [
        gap("AGE", {"kind": "cells", "where": [{"column": "USUBJID", "equals": "01"}]}),
        gap("SAFFL", {"kind": "follows", "cause": "AGE",
                      "of": {"by": ["USUBJID"], "where": []}})]})
    assert explain(age, flagged).problems == [
        f"adam.ADSL[1]: 1 cells of {who} {what}: ('01',)" for who in ("the reference", "our build")
        for what in ("find their record by 'of' alone, not by AGE",
                     "name no other record by AGE and USUBJID")]
    # Several records with the row's values: VSSEQ is the same in another parameter.
    two = {"USUBJID": ["01"] * 6, "PARAMCD": ["DIABP"] * 3 + ["SYSBP"] * 3,
           "DTYPE": [None, None, "LOV"] * 2, "ATPTN": [None] * 6, "ADT": [None] * 6}
    ref2 = table(**two, VSSEQ=[1.0, 2.0, 1.0, 1.0, 2.0, 1.0],
                 VISITNUM=[8.0, 13.0, 8.0] * 2, AVAL=[70.0, 80.0, 70.0, 120.0, 130.0, 120.0])
    ours2 = table(**two, VSSEQ=[1.0, 2.0, 2.0, 1.0, 2.0, 1.0],
                  VISITNUM=[8.0, 13.0, 13.0, 8.0, 13.0, 8.0],
                  AVAL=[70.0, 80.0, 80.0, 120.0, 130.0, 120.0])
    diabp = gap("VSSEQ", {"kind": "cells", "where": [
        {"column": "PARAMCD", "equals": "DIABP"}, {"column": "DTYPE", "equals": "LOV"}]})
    wide = follows("AVAL", of={"by": ["USUBJID"], "where": [{"column": "DTYPE",
                                                             "missing": True}]})
    assert explain({"ADVS": rp.compare("ADVS", ref2, ours2)}, write_exceptions(
        tmp_path, {"ADVS": [diabp, wide, REST[1]]})).problems == [
        f"adam.ADVS[1]: 1 cells of {who} name several records by VSSEQ and USUBJID: {EOT}"
        for who in ("the reference", "our build")]
    # The record is not found by the variable itself, and 'of' names columns of both sides.
    itself = follows("AVAL", of={"by": ["USUBJID", "AVAL"], "where": []})
    with pytest.raises(rp.ReproduceError,
                       match=re.escape("adam.ADVS[1]: the record of a follows is found by AVAL "
                                       "itself")):
        entries(itself)
    lost = follows("AVAL", of={"by": ["USUBJID", "_RECORD"], "where": []})
    assert explain(eot_diff(), entries(lost)).problems == [
        "adam.ADVS[1]: 'of' names _RECORD, not a column of both sides"]
    for proof in ({"kind": "follows"}, {"kind": "follows", "cause": "VSSEQ"},
                  {"kind": "follows", "cause": "VSSEQ", "of": {"by": []}},
                  {"kind": "follows", "cause": "VSSEQ", "of": {"by": ["USUBJID"], "x": 1}}):
        with pytest.raises(rp.ReproduceError, match="follows names"):
            write_exceptions(tmp_path, {"ADVS": [gap("AVAL", proof)]})


def test_a_follows_holds_where_its_cause_has_a_proof_of_its_class_and_backlog(tmp_path):
    # A cause that does not differ on the row is no cause.
    made = explain(eot_diff(), write_exceptions(tmp_path, {"ADVS": [
        CAUSE, follows("AVAL"), follows("CHG", cause="VISITNUM"),
        follows("VISITNUM", cause="ADT")]}))
    assert f"adam.ADVS[3]: 1 cells differ where ADT does not: {EOT}" in made.problems
    # The cause's proof of another class or backlog grounds nothing (review F5).
    for other in ({**CAUSE, "class": "template_rule", "backlog": None},
                  {**CAUSE, "backlog": "pv.y"}):
        made = explain(eot_diff(), write_exceptions(tmp_path, {"ADVS": [
            other, follows("AVAL"), *REST]}))
        assert made.problems == [
            f"adam.ADVS{i}: 1 cells follow VSSEQ where no entry of its class and backlog but "
            f"a follows explains its cell (a loop, or none): {EOT}"
            for i in ("[1]", "[2]", "[3].VISITNUM")]
    # Two variables that follow each other ground nothing (review F1): VSSEQ is the VSSEQ
    # of the record with the row's AVAL, AVAL that of the record with its VSSEQ.
    loop = explain(eot_diff(), write_exceptions(tmp_path, {"ADVS": [
        follows("VSSEQ", cause="AVAL"), follows("AVAL"), *REST]}))
    assert loop.problems == [
        f"adam.ADVS{i}: 1 cells follow {cause} where no entry of its class and backlog "
        f"but a follows explains its cell (a loop, or none): {EOT}"
        for i, cause in (("[0]", "AVAL"), ("[1]", "VSSEQ"), ("[2]", "VSSEQ"),
                         ("[3].VISITNUM", "VSSEQ"))]
    # A chain whose root misses a row: on SYSBP, VSSEQ follows AVAL and AVAL follows
    # VSSEQ; on DIABP a cells proof grounds them.
    two = {"USUBJID": ["01"] * 6, "PARAMCD": ["DIABP"] * 3 + ["SYSBP"] * 3,
           "DTYPE": [None, None, "LOV"] * 2, "ATPTN": [None] * 6, "ADT": [None] * 6}
    ref2 = table(**two, VSSEQ=[1.0, 2.0, 1.0, 3.0, 4.0, 3.0],
                 VISITNUM=[8.0, 13.0, 8.0, 8.0, 13.0, 8.0],
                 AVAL=[70.0, 80.0, 70.0, 120.0, 130.0, 120.0])
    ours2 = table(**two, VSSEQ=[1.0, 2.0, 2.0, 3.0, 4.0, 4.0],
                  VISITNUM=[8.0, 13.0, 13.0, 8.0, 13.0, 13.0],
                  AVAL=[70.0, 80.0, 80.0, 120.0, 130.0, 130.0])
    diff2 = {"ADVS": rp.compare("ADVS", ref2, ours2)}
    diabp = gap("VSSEQ", {"kind": "cells", "where": [
        {"column": "PARAMCD", "equals": "DIABP"}, {"column": "DTYPE", "equals": "LOV"}]})
    sysbp = gap("VSSEQ", {"kind": "cells", "where": [
        {"column": "PARAMCD", "equals": "SYSBP"}, {"column": "DTYPE", "equals": "LOV"}]})
    assert explain(diff2, write_exceptions(tmp_path, {"ADVS": [
        diabp, sysbp, follows("AVAL"), REST[1]]})).ok
    chained = explain(diff2, write_exceptions(tmp_path, {"ADVS": [
        diabp, follows("VSSEQ", cause="AVAL", where=[{"column": "PARAMCD", "equals": "SYSBP"}]),
        follows("AVAL"), REST[1]]}))
    row = "('01', 'SYSBP', 'LOV', None, None)"
    assert chained.problems == [
        f"adam.ADVS{i}: 1 cells follow {cause_of} where no entry of its class and backlog but "
        f"a follows explains its cell (a loop, or none): {row}"
        for i, cause_of in (("[1]", "AVAL"), ("[2]", "VSSEQ"), ("[3].VISITNUM", "VSSEQ"))]


def test_a_follows_copies_only_a_cell_that_is_equal_or_explained_otherwise(tmp_path):
    # Review F6: two time points of a visit copy each other's ADY, both changed in ours;
    # AVISITN, relabelled, picks the record among the subject's four.
    keys = ("USUBJID", "PARAMCD", "ATPTN")
    points = {"USUBJID": ["01"] * 4, "PARAMCD": ["DIABP"] * 4, "ATPTN": [1.0, 2.0, 3.0, 4.0]}
    diff = {"ADVS": rp.compare(
        "ADVS", table(**points, AVISITN=[2.0, 2.0, 6.0, 6.0], ADY=[10.0, 10.0, 40.0, 40.0]),
        table(**points, AVISITN=[4.0, 4.0, 8.0, 8.0], ADY=[11.0, 11.0, 40.0, 40.0]), keys)}
    relabel = {"variable": "AVISITN", "class": "form",
               "proof": {"kind": "relabel", "map": {2: 4, 6: 8}}}

    def ring(where=(), of_where=()):
        return {"variable": "ADY", "class": "form", "proof": {
            "kind": "follows", "cause": "AVISITN", "where": list(where),
            "of": {"by": ["USUBJID", "PARAMCD"], "where": list(of_where)}}}

    made = explain(diff, write_exceptions(tmp_path, {"ADVS": [relabel, ring()]}))
    assert made.problems == [
        f"adam.ADVS[1]: 2 cells of {who} copy a record whose ADY differs and is explained "
        "by no entry but a follows: ('01', 'DIABP', 1.0), ('01', 'DIABP', 2.0)"
        for who in ("the reference", "our build")]
    # The record copied has an entry of its own (a cells, pinned): the copy holds.
    first = [{"column": "ATPTN", "equals": 1.0}]
    cells = {"variable": "ADY", "class": "form", "proof": {
        "kind": "cells", "where": [{"column": "ATPTN", "equals": 2.0}]}}
    assert explain(diff, write_exceptions(tmp_path, {"ADVS": [relabel, ring(first),
                                                              cells]})).ok
    # Review F8: a record that `of` finds alone is not picked by the cause.
    alone = ring(first, [{"column": "ATPTN", "equals": 2.0}])
    made = explain(diff, write_exceptions(tmp_path, {"ADVS": [relabel, alone, cells]}))
    assert made.problems == [
        f"adam.ADVS[1]: 1 cells of {who} find their record by 'of' alone, not by AVISITN: "
        "('01', 'DIABP', 1.0)" for who in ("the reference", "our build")]
    # Review F7: the record copied is one of the row's own subject, by the dataset's first
    # key; F8: `of` reads keys only, never a value that may differ between the sides.
    for of, refused in (({"by": ["PARAMCD"], "where": []},
                         "'of.by' leaves out USUBJID: a follows copies a record of the "
                         "row's own subject"),
                        ({"by": ["USUBJID", "PARAMCD"],
                          "where": [{"column": "AVISITN", "equals": 2.0},
                                    {"column": "ANL01FL", "equals": "Y"}]},
                         "'of' reads AVISITN, ANL01FL, not a key of ADVS: the record copied "
                         "is picked by keys and the cause")):
        wrong = {**ring(first), "proof": {**ring(first)["proof"], "of": of}}
        with pytest.raises(rp.ReproduceError, match=re.escape(f"adam.ADVS[1]: {refused}")):
            write_exceptions(tmp_path, {"ADVS": [relabel, wrong, cells]})


def test_absent_selects_rows_the_other_side_has_no_match_for(tmp_path):
    # Our end-of-treatment rows: the reference has one only where it has a record of the
    # visits it takes (VISITNUM 8 here).
    ours = table(USUBJID=["01", "01", "02", "02"], PARAMCD=["DIABP"] * 4,
                 DTYPE=[None, "LOV", None, "LOV"], VSSEQ=[1.0, 1.0, 1.0, 1.0],
                 VISITNUM=[8.0, 8.0, 13.0, 13.0])
    ref = ours.filter(pa.array([True, True, True, False]))
    diff = {"ADVS": rp.compare("ADVS", ref, ours, ("USUBJID", "PARAMCD", "DTYPE"))}

    def entry(where):
        return {"rows": "built", "class": "catalog_gap", "backlog": "pv.x",
                "proof": {"kind": "rows", "where": [{"column": "DTYPE", "equals": "LOV"}],
                          "absent": {"by": ["USUBJID", "PARAMCD"], "where": where}}}

    taken = [{"column": "VISITNUM", "equals": 8.0}, {"column": "DTYPE", "missing": True}]
    assert explain(diff, write_exceptions(tmp_path, {"ADVS": [entry(taken)]})).ok
    made = explain(diff, write_exceptions(tmp_path, {"ADVS": [
        entry([{"column": "DTYPE", "missing": True}])]}))
    assert made.problems == [
        "adam.ADVS[0]: 1 rows only the built has are not selected: ('02', 'DIABP', 'LOV')"]
    with pytest.raises(rp.ReproduceError, match="absent"):
        write_exceptions(tmp_path, {"ADVS": [{**entry(taken), "proof": {
            "kind": "rows", "absent": {"by": [], "where": taken}}}]})


# ---- the gold vector -----------------------------------------------------------------------


def test_an_anchor_names_lines_and_a_quote_must_stand_in_them():
    text = "a <- 1\nfilter_add = (EXDOSE > 0 |\n  EXDOSE == 0)\nb <- 2\n"
    lines = rp.cited_lines(text, "L2-L3")
    assert rp._squeeze("filter_add = (EXDOSE > 0 | EXDOSE == 0)") in rp._squeeze(lines)
    assert rp._squeeze("b <- 2") not in rp._squeeze(lines)
    assert rp.cited_lines(text, "L4") == "b <- 2"
    assert rp.cited_lines(text, "L3-L2") is None
    assert rp.cited_lines(text, "L9") is None
    assert rp.cited_lines(text, "line 2") is None


def test_an_element_left_out_must_wait_for_a_record_that_does_not_apply():
    found = [{"id": "pop.efficacy.rule", "unit": "mod-populations", "status": "not_applicable"}]
    assert rp.pending_problems(found, {
        "adam:ADSL.EFFFL": (("pop.efficacy.rule", "mod-populations"),)}) == []
    assert rp.pending_problems(found, {
        "adam:ADAE.RELGR1": (("ae.related.values", "mod-ae-emergence"),)}) == [
        "adam:ADAE.RELGR1 is left out: it waits for ae.related.values (mod-ae-emergence)"]


# ---- the kit format ------------------------------------------------------------------------


def manifest(**build) -> dict:
    return {"kit": 0, "id": "pv", "title": "t", "tier": "D",
            "pins": {"engines": {"yamaa": "0.7.0"}, "sources": {"s": "a" * 40}},
            "build": {"sdtm": "inputs/sdtm", "reference": "gold/reference/adam",
                      "decisions": "gold/decisions/d.jsonl", **build},
            "standard": {"catalog": "catalog@3", "house": "open-default@3"},
            "files": [{"path": "inputs/sdtm/dm.rda", "source": "s", "from": "dm.rda",
                       "sha256": "b" * 64},
                      {"path": "gold/reference/adam/adsl.rda", "source": "s", "from": "adsl.rda",
                       "sha256": "c" * 64}]}


def test_a_reproduction_kit_names_the_datasets_it_compiles():
    made = kits.parse_kit(manifest(compile={"datasets": ["ADSL", "ADAE"]}))
    assert made.tier == "D" and made.compile == ("ADSL", "ADAE") and made.project == ""
    with pytest.raises(kits.KitError, match="either a 'project' or 'compile'"):
        kits.parse_kit(manifest(compile={"datasets": ["ADSL"]}, project="x.yaml"))
    with pytest.raises(kits.KitError, match="each once"):
        kits.parse_kit(manifest(compile={"datasets": ["ADSL", "ADSL"]}))
    with pytest.raises(kits.KitError, match="each once"):
        kits.parse_kit(manifest(compile={"datasets": ["adsl"]}))
    without = manifest(compile={"datasets": ["ADSL"]})
    del without["standard"]
    with pytest.raises(kits.KitError, match="names both"):
        kits.parse_kit(without)


def test_the_kit_of_the_repository_parses_and_holds_no_data():
    root = Path(__file__).resolve().parents[2]
    made = kits.load_kit(root, "pharmaverse-generic")
    assert made.tier == "D" and made.compile == ("ADSL", "ADAE", "ADVS")
    assert made.standard == ("catalog@3", "open-default@3")
    names = sorted(p.relative_to(root).as_posix()
                   for p in (root / "kits" / "pharmaverse-generic").rglob("*") if p.is_file())
    assert kits.tracked_data_problems(root, names) == []


# ---- the export of base R, read without R ------------------------------------------------


def test_an_export_becomes_arrow_tables_with_types_labels_and_missing_values():
    text = json.dumps({"file": "x.rda", "objects": [{"name": "dm", "class": "data.frame",
                                                     "label": "Demographics", "rows": 3,
                                                     "columns": [
        {"name": "USUBJID", "type": "character", "label": "Subject", "values": ["a", "", None]},
        {"name": "AGE", "type": "double", "label": None,
         "values": [(63.5).hex(), "NaN", None]},
        {"name": "N", "type": "integer", "label": None, "values": [1, None, 3]},
        {"name": "D", "type": "Date", "label": None, "values": [(18262.0).hex(), None, None]},
        {"name": "T", "type": "POSIXct", "tz": "UTC", "label": None,
         "values": [(1577923200.0).hex(), None, None]},
        {"name": "F", "type": "factor", "label": None, "levels": ["x"],
         "values": ["x", None, "x"]},
        {"name": "L", "type": "logical", "label": None, "values": [True, None, False]}]}]})
    made = rda.tables(text)["dm"]
    assert made.schema.metadata == {b"label": b"Demographics"}
    assert made.schema.field("USUBJID").metadata == {b"label": b"Subject"}
    assert made.column("USUBJID").to_pylist() == ["a", "", None]
    ages = made.column("AGE").to_pylist()
    assert ages[0] == 63.5 and math.isnan(ages[1]) and ages[2] is None
    assert made.column("N").type == pa.int64()
    assert made.column("D").to_pylist() == [dt.date(2020, 1, 1), None, None]
    assert made.column("T").type == pa.timestamp("us", tz="UTC")
    assert made.column("T").to_pylist()[0].replace(tzinfo=None) == dt.datetime(2020, 1, 2)
    assert made.column("L").to_pylist() == [True, None, False]


def test_an_export_refuses_a_part_day_date_and_an_unknown_type():
    def one(column):
        return json.dumps({"file": "x.rda", "objects": [{"name": "d", "class": "data.frame",
                                                         "label": None, "rows": 1,
                                                         "columns": [column]}]})

    with pytest.raises(rda.RdaError, match="whole day"):
        rda.tables(one({"name": "D", "type": "Date", "values": [(1.5).hex()]}))
    with pytest.raises(rda.RdaError, match="is not read"):
        rda.tables(one({"name": "C", "type": "complex", "values": [None]}))


def test_an_export_reads_the_infinities_and_refuses_a_part_microsecond():
    # Review N12: the refusals and values of rda.py that no test planted.
    def one(column):
        return json.dumps({"file": "x.rda", "objects": [{"name": "d", "class": "data.frame",
                                                         "label": None, "rows": 3,
                                                         "columns": [column]}]})

    made = rda.tables(one({"name": "X", "type": "double", "values": ["Inf", "-Inf", "NaN"]}))
    values = made["d"].column("X").to_pylist()
    assert values[:2] == [math.inf, -math.inf] and math.isnan(values[2])
    with pytest.raises(rda.RdaError, match="no whole microsecond"):
        rda.tables(one({"name": "T", "type": "POSIXct", "tz": "UTC",
                        "values": [(1.0000005).hex(), None, None]}))
    with pytest.raises(rda.RdaError, match="no whole microsecond"):
        rda.tables(one({"name": "T", "type": "POSIXct", "tz": "UTC",
                        "values": ["Inf", None, None]}))


def test_the_r_export_stops_on_a_class_it_does_not_export(tmp_path):
    # Review N12: r/rda_export.R names the column and the class it does not export.
    import os
    import subprocess

    from specfirst.machine import rengine

    if not rengine.available() or not os.environ.get("SPECFIRST_R_LIBS"):
        pytest.skip("Rscript and the project's R library (scripts/env.sh) are needed")
    root = Path(__file__).resolve().parents[2]
    made = tmp_path / "d.rda"
    subprocess.run(["Rscript", "--vanilla", "-e",
                    "d <- data.frame(Z = complex(real = 1, imaginary = 2), X = Inf); "
                    f"save(d, file = '{made.as_posix()}')"], check=True, capture_output=True)
    with pytest.raises(rda.RdaError, match="column Z: class complex is not exported"):
        rda.export(root, made, tmp_path / "d.json")


def test_a_digest_holds_the_kind_of_each_value_and_of_its_column():
    # Review N10: a number and a text of the same digits, a column of another kind.
    assert rp.digest([rp._canon(170.2)]) != rp.digest([rp._canon("170.2")])
    assert rp.digest([rp._canon(math.nan)]) != rp.digest([rp._canon("nan")])
    assert rp._canon(True) != rp._canon(1.0) and rp._canon(4) == rp._canon(4.0)
    texted = adsl(AGE=["30", "70", "50"])
    assert rp.compare("ADSL", adsl(), texted).built_sha256 != \
        rp.compare("ADSL", adsl(), adsl()).built_sha256
    empty = {"ADSL": rp.compare("ADSL", adsl(), adsl(AGE=pa.array([None] * 3, pa.float64())))}
    null = {"ADSL": rp.compare("ADSL", adsl(), adsl(AGE=pa.array([None] * 3, pa.string())))}
    rows = empty["ADSL"].built_rows
    assert rp.cells_digest(rows, rows, "AGE", empty["ADSL"].built_kinds["AGE"]) != \
        rp.cells_digest(rows, rows, "AGE", null["ADSL"].built_kinds["AGE"])
    # A value of a type the digest does not know is refused by name, not a traceback.
    import decimal

    with pytest.raises(rp.ReproduceError, match="Decimal has no digest"):
        rp.compare("ADSL", adsl(), adsl(AGE=pa.array([decimal.Decimal("30.0")] * 3,
                                                     pa.decimal128(5, 1))))


# ---- the gate ------------------------------------------------------------------------------


def test_real6_gate_has_the_checks_of_adr_042():
    from specfirst import gates

    names = [check.name for check in gates.GATES["real-6"]]
    assert names[0] == "environment" and names[-1] == "ASCII"
    for needed in ("pins", "unit tests", "kit", "reproduce", "P1 determinism",
                   "planted defects", "cache untouched"):
        assert needed in names
    assert names.index("kit") < names.index("reproduce") < names.index("P1 determinism")
    assert gates.REPRODUCTION_KIT == "pharmaverse-generic"
    assert len(set(gates.REPRODUCE_DEFECTS)) == len(gates.REPRODUCE_DEFECTS) == 13
    assert gates.REPRODUCE_TESTS == (*gates.REPRODUCE_DEFECTS, "ours-stated")


def test_the_p1_check_fails_on_a_second_report_that_differs(tmp_path, monkeypatch):
    from specfirst import gates

    report = rp.work_dir(tmp_path, gates.REPRODUCTION_KIT) / "report.json"

    def planted(text):
        def run(root, kit_id, out=print):
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(text, encoding="ascii")
            return 0
        return run

    said: list[str] = []
    ctx = gates.Context(tmp_path, "demo", said.append)
    try:
        monkeypatch.setattr(rp, "run", planted('{"a": 1}\n'))
        assert gates._reproduce(ctx) is True
        assert gates._reproduce_again(ctx) is True
        monkeypatch.setattr(rp, "run", planted('{"a": 2}\n'))
        assert gates._reproduce_again(ctx) is False
    finally:
        ctx.close()
    assert any("NOT the same as" in line for line in said)


# ---- the backlog records of the gaps -------------------------------------------------------


def test_a_backlog_record_of_a_gap_has_no_issue_and_names_its_public_source(monkeypatch):
    from specfirst.compile import backlog, versions

    good = {"id": "pv.eot-upper-bound", "layer": "catalog",
            "target": "bds.eot.record/last_analysis_visit", "kind": "add a slot",
            "status": "open", "adr": "ADR-042",
            "reason": "admiral v1.5.0 inst/templates/ad_advs.R L254: AVISITN <= 13"}
    planted = [
        {**good, "id": "pv.with-issue", "issue": 3},
        {**{k: v for k, v in good.items() if k != "reason"}, "id": "pv.no-source"},
        {**good, "id": "pv.vague-source", "reason": "admiral's template does it otherwise"},
        {**good, "id": "pv.Bad_Slug"},
        {**{k: v for k, v in good.items() if k != "target"}, "id": "pv.no-target"},
    ]
    monkeypatch.setattr(versions, "load", lambda root: {})
    monkeypatch.setattr(backlog, "load", lambda root: [good])
    assert backlog.problems(Path("."), issues=()) == []
    assert "  pv.eot-upper-bound (pv) bds.eot.record/last_analysis_visit" in \
        backlog.summary(Path("."))
    monkeypatch.setattr(backlog, "load", lambda root: [good, *planted])
    assert backlog.problems(Path("."), issues=()) == [
        "pv.with-issue: a record pv.<slug> has no issue",
        "pv.no-source: a record pv.<slug> names its public source in its reason (a file and "
        "a line, or an address)",
        "pv.vague-source: a record pv.<slug> names its public source in its reason (a file "
        "and a line, or an address)",
        # an ID that is not pv.<slug> is held to the rules of i<issue>.<slug>
        "pv.Bad_Slug: an ID is i<issue>.<slug> or pv.<slug>", "pv.Bad_Slug: no issue",
        "pv.Bad_Slug: the issue is a number", "pv.no-target: no target"]
