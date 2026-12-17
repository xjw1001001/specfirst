"""catalog-4d (part 4d2): the pilot's own rule of which subjects ADSL holds, held by result.

The pilot's record pop.adsl.subjects = exclude_screen_failures (SME-60; the base session for
the owner, 2026-12-16; Recommended, pending SME review) states the rule of Pilot 7's
specification of ADSL, whose row template keeps DM.ACTARM <> 'Screen Failure'. The check by
result of std-2a cannot swap its fragment into that specification: the fragment writes the
house's row template `subjects`, and Pilot 7 selects its rows in a row template of its own
(BACKLOG i36.byresult-rows). The check sets it aside (the section `rows` of the kit's
sockets, decided by the base session for the owner on 2026-12-16), and it is held here on
the compiled chain of the pilot's own vector (`edit.rebuild.study`), by subject sets
(USUBJID), not counts only:

- A1-adsl: by the record, the chain's ADSL holds exactly the subjects of the reference
  ADSL, 254 of the 306 of DM; planted, the record taken back to the house default of
  open-default@4 (all_dm), it holds all 306, and the check fails.

It reads the pilot's SDTM and its reference ADSL from the fetch cache, so it carries the
marker `evidence`: a missing cache skips it, except under SPECFIRST_STRICT=1, which the gate
std-2d sets.
"""

from __future__ import annotations

import os

import pyarrow.parquet as pq
import pytest

from specfirst import kit as kits
from specfirst.compile import house as houses
from specfirst.edit import rebuild
from specfirst.gen import separate
from specfirst.paths import repo_root

pytestmark = pytest.mark.evidence

KEY = ("pop.adsl.subjects", "mod-populations")
REFERENCE = "gold/reference/adam/adsl.parquet"


@pytest.fixture(scope="module")
def pilot():
    root = repo_root()
    try:
        study = rebuild.study(root, rebuild.PILOT)
        kit = kits.load_kit(root, rebuild.PILOT)
        reference = pq.read_table(separate._pinned(root, kit, REFERENCE))
    except separate.SeparationError as error:
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail(str(error))
        pytest.skip(str(error))
    return study, set(reference.column("USUBJID").to_pylist())


def _subjects(study, records) -> set[str]:
    built = study.machine.build(records, study.data, study.arms(records))
    assert built.ok, built.failure
    return set(built.adam["ADSL"].column("USUBJID").to_pylist())


def a1_adsl(pilot) -> None:
    study, reference = pilot
    own = next(r for r in study.records if (r["id"], r["unit"]) == KEY)
    assert own["value"] == {"rule": "exclude_screen_failures"}
    dm = set(study.data.sdtm["dm"].column("USUBJID").to_pylist())
    assert (len(reference), len(dm)) == (254, 306) and reference < dm
    assert _subjects(study, study.records) == reference
    # Planted: the house default in its place.
    default = houses.default_value(study.machine.catalog, study.machine.house, *KEY)
    assert default == {"rule": "all_dm"}
    held = _subjects(study, study.edited({KEY: default}))
    assert held == dm and held != reference


CASES = {"A1-adsl": a1_adsl}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_the_pilots_adsl_rule(case, pilot):
    CASES[case](pilot)
