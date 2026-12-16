"""The rebuild makes the planned arms' warnings as the full build does (catalog-4d1b).

Over catalog@4 the columns of a treatment grouping are the planned arms
(`gen.gold.planned_values`), and a planned arm with subjects in ADSL and none in the
analysis set is a warning of the build. The scorer's full build keeps it
(`score.candidate`, `Build.warnings`); the rebuild's `_tables` did not pass
`built.warnings` to `resolve_groupings`, so `rebuild --full` and `edit --full` of an
edit whose build has such a warning refused with "the rebuild and the full build:
warnings: differ", and a diff without the full build listed the old build's warning
as gone after any edit (review P3-1 of catalog-4d1). These tests fail on the code
before part 4d1b's fix (R5).

The study is SEP01 (`specfirst.gen.sep01`) over the version-4 pair, with L4 dosed as
randomized and no exposure record for H1 and H2: the planned arm High Dose has its two
subjects in ADSL and none in the safety set.
"""

from __future__ import annotations

import pyarrow as pa
import pyarrow.compute as pc
import pytest

from specfirst.edit import rebuild
from specfirst.gen import sep01
from specfirst.score.candidate import Build, Data, Machine

V4 = ("catalog@4", "open-default@4")
GROUPING = ("pop.safety.grouping", "mod-populations")
TOTAL = ("tfl.columns.total", "tfl-ae-summary")


def warning(grouping: str) -> str:
    return (f"grouping '{grouping}': the planned arm HIGH has subjects in ADSL and none in "
            "the analysis set AnalysisSet_SAF: a column with a count of 0")


@pytest.fixture(scope="module")
def study(root) -> rebuild.Study:
    machine = Machine(root, pair=V4)
    subjects = dict(sep01.SUBJECTS)
    subjects["L4"] = ("Low Dose", "Low Dose", "2024-01-11", "2024-02-09")
    sdtm = sep01.tables(subjects)
    sdtm["ex"] = sdtm["ex"].filter(
        pc.invert(pc.is_in(sdtm["ex"]["USUBJID"], value_set=pa.array(["H1", "H2"]))))
    return rebuild.Study("sep01-undosed", machine, Data("sep01/undosed", sdtm=sdtm),
                         sep01.records(machine.catalog, machine.house),
                         lambda records: sep01.ARMS)


@pytest.fixture(scope="module")
def old(study) -> Build:
    return rebuild.old_build(study)


def test_the_study_has_the_warning(old):
    assert old.warnings == [warning("Grp_TRT01A")]


def test_the_rebuild_is_the_full_build_with_the_warning(study, old):
    made, new, whole = rebuild.edit_builds(study, old, "total-column",
                                           {TOTAL: {"rule": "all_arms"}}, full=True)
    assert whole.warnings == [warning("Grp_TRT01A")]
    assert new.warnings == whole.warnings
    assert made["full"] == []
    assert rebuild.problems(made) == []
    assert made["changed"]["warnings"] == {"before": [], "after": []}


def test_without_the_full_build_no_warning_is_gone(study, old):
    made = rebuild.run_edit(study, old, "total-column", {TOTAL: {"rule": "all_arms"}})
    assert made["referee"] == "rebuild"
    assert made["changed"]["warnings"] == {"before": [], "after": []}


def test_a_warning_that_changes_is_listed_gone_and_new(study, old):
    """By planned arm the grouping is another, and so is its warning's text."""
    made = rebuild.run_edit(study, old, "planned-grouping", {GROUPING: {"rule": "planned"}},
                            full=True)
    assert rebuild.problems(made) == []
    assert made["changed"]["warnings"] == {"before": [warning("Grp_TRT01A")],
                                           "after": [warning("Grp_TRT01P")]}



# Review P4-1 of catalog-4d1b: the order of the warnings. The rebuild keeps the full
# build's: the compile's (what the SDTM lacks) first, then the planned arms'. The same
# study without DM.ETHNIC has one of each.
ETHNIC = "ADSL.ETHNIC is left out: the SDTM DM has no ETHNIC (Permissible in SDTMIG v3.4)"


@pytest.fixture(scope="module")
def without_ethnic(study) -> rebuild.Study:
    sdtm = dict(study.data.sdtm)
    sdtm["dm"] = sdtm["dm"].drop(["ETHNIC"])
    return rebuild.Study("sep01-undosed-ethnic", study.machine,
                         Data("sep01/undosed-ethnic", sdtm=sdtm), study.records, study.arms)


def test_the_compiles_warnings_stand_before_the_planned_arms_as_in_the_full_build(
        without_ethnic):
    old = rebuild.old_build(without_ethnic)
    assert old.warnings == [ETHNIC, warning("Grp_TRT01A")]
    made, new, whole = rebuild.edit_builds(without_ethnic, old, "total-column",
                                           {TOTAL: {"rule": "all_arms"}}, full=True)
    assert whole.warnings == [ETHNIC, warning("Grp_TRT01A")]
    assert new.warnings == whole.warnings
    assert rebuild.problems(made) == []
