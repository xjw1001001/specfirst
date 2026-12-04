"""std-2a on CDISCPILOT01 (ADR-025): the check by result fails on planted defects (rule R5).

The gate std-2a runs the check itself (`specfirst check cdiscpilot01 --by-result --others`):
every catalog record whose fragment writes into ADaM leaves every cell of the pilot's ADaM
unchanged. Here each defect is planted in the records or in the sockets of the kit, and the
check must name it, by a problem (before any build) or by the cells that change:

- B1-value: a record with another value whose fragment the data separate (ae.teae.end, 7
  days after the last dose where the pilot has none): TRTEMFL changes. Its control, the
  record's own value, changes nothing.
- B2-catalog-gap: the treatment end date as catalog@2 has it (trt.end.source,
  ds_date_when_ex_missing), where std-2a found that no alternative gives Pilot 7's rule:
  ADSL.TRTEDT changes for 4 subjects. With the sockets that give Pilot 7's own end date to
  the imputation, the plant is refused before any build (a given column would hide what a
  fragment writes).
- B3-untaken: the sockets without the one of TRTEMFL: the fragments of the treatment
  emergence would be added and read by nothing, so the check would hold for any value; it
  is refused.
- B4-hiding: a socket that takes TRTEMFL by a rule of its own, reading no fragment column:
  it would hide any value; it is refused, and the fragments it no longer reads are named.
- B5-missing: the sockets without the empty text of ASTDTF: the fragment's null differs
  from Pilot 7's '' in every cell without an imputation, and the check counts them.

These tests need `specfirst fetch` and carry the marker `evidence`. Without the cache they
are skipped, except under SPECFIRST_STRICT=1 (a gate), where they fail.
"""

from __future__ import annotations

import copy
import os
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

from specfirst import kit as kits
from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.machine import byresult
from specfirst.paths import cache_dir, repo_root

pytestmark = pytest.mark.evidence
KIT = "cdiscpilot01"


@dataclass
class Pilot:
    root: Path
    catalog: catalogs.Catalog
    house: houses.House
    sockets: dict  # the kit's sockets file, as data
    records: list[dict]
    ref: byresult.Reference

    def sockets_of(self, change=None) -> byresult.Sockets:
        data = copy.deepcopy(self.sockets)
        if change:
            change(data)
        sockets, problems = byresult.parse_sockets(data, "sockets.yaml")
        assert problems == []
        return sockets

    def decision(self, entry: str, value: dict | None = None,
                 unit: str | None = None) -> byresult.Decision:
        record = next((r for r in self.records if r["id"] == entry), None) or {
            "id": entry, "unit": unit, "value": value}
        return byresult.decision_of(self.catalog, record, value)

    def problems(self, group, sockets) -> list[str]:
        """The problems of the kit's whole vector, the decisions of the group in place of
        theirs (the sockets of one dataset are held against all the records)."""
        vector = {d.key: d for d in (byresult.decision_of(self.catalog, r) for r in
                                     byresult.module_records(self.records)) if d.adam}
        vector.update({d.key: d for d in group})
        return byresult.vector_problems(self.catalog, self.records, list(vector.values()),
                                        sockets, self.ref, self.house)

    def build(self, decisions, sockets) -> byresult.Outcome:
        outcome = byresult.spliced(byresult.child_specs(decisions, sockets, self.ref,
                                                        self.house), self.ref)
        print(f"  {[d.key[0] for d in decisions]}: {outcome.as_dict()}")
        return outcome


@pytest.fixture(scope="session")
def pilot(tmp_path_factory) -> Pilot:
    root = repo_root()
    if not (cache_dir(root) / "p7" / ".git").exists():
        message = "not in the fetch cache: p7; run `specfirst fetch`"
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail(message)
        pytest.skip(message)
    kit = kits.load_kit(root, KIT)
    catalog, house = houses.load_pair(root, *kit.standard)
    with open(root / "kits" / KIT / kit.sockets, encoding="ascii") as handle:
        sockets = yaml.safe_load(handle)
    records = [r for name in kit.decisions
               for r in byresult.records_of.load(root / "kits" / KIT / name)]
    ref = byresult.reference(root, kit, tmp_path_factory.mktemp("byresult") / "kit")
    return Pilot(root, catalog, house, sockets, records, ref)


def emergence(pilot: Pilot, end: dict | None = None) -> list[byresult.Decision]:
    return [pilot.decision("ae.start.imputation"), pilot.decision("ae.teae.start"),
            pilot.decision("ae.teae.end", end)]


def b1_value(pilot: Pilot) -> None:
    sockets = pilot.sockets_of()
    assert pilot.problems(emergence(pilot), sockets) == []
    assert pilot.build(emergence(pilot), sockets).level == byresult.SAME
    planted = emergence(pilot, {"rule": "last_dose_plus_days", "days": 7})
    assert pilot.problems(planted, sockets) == []
    outcome = pilot.build(planted, sockets)
    assert outcome.level == byresult.CHANGED and outcome.changed["ADAE"]["TRTEMFL"] > 0


def b2_catalog_gap(pilot: Pilot) -> None:
    gap = pilot.decision("trt.end.source", {"rule": "ds_date_when_ex_missing"},
                         "mod-treatment")
    group = [pilot.decision("trt.start.source"), gap, pilot.decision("trt.date.imputation"),
             pilot.decision("disp.status.record")]
    found = pilot.problems(group, pilot.sockets_of())
    assert any("give ADSL._TRTEDTCM: a fragment of the vector writes it" in p for p in found)
    sockets = pilot.sockets_of(lambda d: d["datasets"]["ADSL"].pop("give"))
    assert pilot.problems(group, sockets) == []
    outcome = pilot.build(group, sockets)
    assert outcome.level == byresult.CHANGED and outcome.changed["ADSL"]["TRTEDT"] == 4


def b3_untaken(pilot: Pilot) -> None:
    sockets = pilot.sockets_of(lambda d: d["datasets"]["ADAE"]["take"].pop("TRTEMFL"))
    found = pilot.problems(emergence(pilot), sockets)
    for entry in ("ae.teae.start", "ae.teae.end"):
        assert any(p.startswith(f"{entry} (mod-ae-emergence): its fragment writes into ADaM, "
                                "and no variable of the reference takes it") for p in found)


def b4_hiding(pilot: Pilot) -> None:
    sockets = pilot.sockets_of(lambda d: d["datasets"]["ADAE"]["take"]["TRTEMFL"].update(
        derivation={"case": [{"when": "AE.AESTDTC >= ADSL.TRTSDTC", "then": "'Y'"},
                             {"otherwise": "'N'"}]}))
    found = pilot.problems(emergence(pilot), sockets)
    assert "socket ADAE.TRTEMFL: reads nothing a fragment of the vector writes" in found
    # And the fragments of the window are left untaken.
    assert sum("no variable of the reference takes it" in p for p in found) == 2


def b5_missing(pilot: Pilot) -> None:
    sockets = pilot.sockets_of(lambda d: d["datasets"]["ADAE"]["take"].pop("ASTDTF"))
    assert pilot.problems(emergence(pilot), sockets) == []
    outcome = pilot.build(emergence(pilot), sockets)
    assert outcome.level == byresult.CHANGED and outcome.changed["ADAE"]["ASTDTF"] > 0


CASES = {"B1-value": b1_value, "B2-catalog-gap": b2_catalog_gap, "B3-untaken": b3_untaken,
         "B4-hiding": b4_hiding, "B5-missing": b5_missing}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_byresult_defects(case, pilot):
    print(f"\n--- {case}")
    CASES[case](pilot)
