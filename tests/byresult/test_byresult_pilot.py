"""std-2a on CDISCPILOT01 (ADR-025): the check by result fails on planted defects (rule R5).

The gate std-2a runs the check itself (`specfirst check cdiscpilot01 --by-result --others`):
every catalog record whose fragment writes into ADaM leaves every cell of the pilot's ADaM
unchanged. Here each defect is planted in the records or in the sockets of the kit, and the
check must name it, by a problem (before any build) or by the cells that change:

- B1-value: a record with another value whose fragment the data separate (ae.teae.end, 7
  days after the last dose where the pilot has none): TRTEMFL changes. Its control, the
  record's own value, changes nothing.
- B2-catalog-gap: the treatment end date as catalog@2 had it (trt.end.source,
  ds_date_when_ex_missing), where std-2a found that no alternative gave Pilot 7's rule:
  ADSL.TRTEDT changes for 4 subjects. A socket that gives the end date text in Pilot 7's
  own terms, as std-2a's sockets did, is refused before any build: a given column would
  hide what a fragment writes.
- B3-untaken: the sockets without the one of TRTEMFL: the fragments of the treatment
  emergence would be added and read by nothing, so the check would hold for any value; it
  is refused.
- B4-hiding: a socket that takes TRTEMFL by a rule of its own, reading no fragment column:
  it would hide any value; it is refused, and the fragments it no longer reads are named.
- B5-missing: the sockets without the empty text of ASTDTF: the fragment's null differs
  from Pilot 7's '' in every cell without an imputation, and the check counts them.
- B6-inert: a socket of TRTEMFL that names the window's columns in dead branches only and
  takes the flag by a rule of its own (review of std-2a, F2), for a custom record that
  binds the flag: no problem names it, but the probes of ae.teae.start, ae.teae.end and
  ae.teae.no_start change no cell, and no other value of ae.teae.no_start changes one
  either, so none is covered (std-2c2: a probe that changes nothing is held by an other
  value that changes a cell, and only by one).
- B7-outside: ae.teae.end, then trt.date.imputation, listed as taken outside ADaM (review
  F3): a socket or a checked fragment reads what each writes, or it reads what a checked
  fragment writes; the data subset named does not read what the fragment reads. Refused.
- B8-end-to-end: the kit's records with ae.teae.end at 7 days, through `byresult.check`
  itself (review F5): the report does not pass and counts records of ADaM not covered.
- B9-held: the control of B6 with the kit's own sockets (std-2c2): the probe of
  ae.teae.no_start (not_emergent, what a missing value means) changes no cell, its other
  value (emergent) changes TRTEMFL, so the record is held by that value and the report
  passes.
- B10-rows: the section `rows` of the sockets (catalog-4d, part 4d2) is closed. The kit's
  own entry (pop.adsl.subjects, Pilot 7's row template treated-subjects) has no problem,
  is never checked, and is counted apart, never covered. Planted: an entry whose record is
  not among the kit's records, one whose row template the reference lacks, one whose
  fragment writes no rows (demo.age.groups), and one with an empty reason: each refused.

These tests need `specfirst fetch` and carry the marker `evidence`. Without the cache they
are skipped, except under SPECFIRST_STRICT=1 (a gate), where they fail.
"""

from __future__ import annotations

import copy
import dataclasses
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
    ars: list[dict]  # the kit's ARS files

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
        found = byresult.vector_problems(self.catalog, self.records, list(vector.values()),
                                         sockets, self.ref, self.house, self.ars)
        for problem in found:
            print(f"  problem: {problem}")
        return found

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
    return Pilot(root, catalog, house, sockets, records, ref, byresult.ars_files(kit, ref))


def emergence(pilot: Pilot, end: dict | None = None) -> list[byresult.Decision]:
    """The records the house's TRTEMFL reads (open-default@3): the window and the event
    without an analysis start date."""
    return [pilot.decision("ae.start.imputation"), pilot.decision("ae.teae.start"),
            pilot.decision("ae.teae.end", end), pilot.decision("ae.teae.no_start")]


EMERGENCE = ("ae.teae.start", "ae.teae.end", "ae.teae.no_start")


def b1_value(pilot: Pilot) -> None:
    sockets = pilot.sockets_of()
    assert pilot.problems(emergence(pilot), sockets) == []
    assert pilot.build(emergence(pilot), sockets).level == byresult.SAME
    planted = emergence(pilot, {"rule": "last_dose_plus_days", "days": 7})
    assert pilot.problems(planted, sockets) == []
    outcome = pilot.build(planted, sockets)
    assert outcome.level == byresult.CHANGED and outcome.changed["ADAE"]["TRTEMFL"] > 0


# std-2a's given end date text, in Pilot 7's own terms (its intermediates LAST_EX, DS_DISP).
GIVEN_END = {"_TRTEDTCM": {
    "type": "str", "record": "custom:advs-eot-last-visit", "why": "planted",
    "derivation": {"case": [{"when": "LAST_EX.EXENDTC IS NULL OR LAST_EX.EXENDTC = ''",
                             "then": "DS_DISP.DSSTDTC"},
                            {"otherwise": "LAST_EX.EXENDTC"}]}}}


def b2_catalog_gap(pilot: Pilot) -> None:
    gap = pilot.decision("trt.end.source", {"rule": "ds_date_when_ex_missing"})
    group = [pilot.decision("trt.start.source"), gap, pilot.decision("trt.date.imputation"),
             pilot.decision("disp.status.record")]
    sockets = pilot.sockets_of()
    assert pilot.problems(group, sockets) == []
    outcome = pilot.build(group, sockets)
    assert outcome.level == byresult.CHANGED and outcome.changed["ADSL"]["TRTEDT"] == 4
    given = pilot.sockets_of(lambda d: d["datasets"]["ADSL"].update(give=GIVEN_END))
    found = pilot.problems(group, given)
    assert any("give ADSL._TRTEDTCM: a fragment of the vector writes it" in p for p in found)


def b3_untaken(pilot: Pilot) -> None:
    sockets = pilot.sockets_of(lambda d: d["datasets"]["ADAE"]["take"].pop("TRTEMFL"))
    found = pilot.problems(emergence(pilot), sockets)
    for entry in EMERGENCE:
        assert any(p.startswith(f"{entry} (mod-ae-emergence): its fragment writes into ADaM, "
                                "and no variable of the reference takes it") for p in found)


def own_rule(derivation: dict):
    """The socket of TRTEMFL by a rule of its own, for a custom record that binds the flag."""
    def change(data: dict) -> None:
        data["datasets"]["ADAE"]["take"]["TRTEMFL"] = {
            "derivation": derivation, "record": "custom:toy-flag", "why": "planted"}
    return change


TOY_FLAG = {"id": "custom:toy-flag", "unit": "mod-ae-emergence", "value": {"rule": "own"},
            "status": "stated", "source": "document_rule", "scoring": "scored",
            "statement": "A planted rule of the flag.", "binds": ["adam:ADAE.TRTEMFL"]}


def b4_hiding(pilot: Pilot) -> None:
    sockets = pilot.sockets_of(own_rule({"case": [
        {"when": "AE.AESTDTC >= ADSL.TRTSDTC", "then": "'Y'"}, {"otherwise": "'N'"}]}))
    found = dataclasses.replace(pilot, records=[*pilot.records, TOY_FLAG]).problems(
        emergence(pilot), sockets)
    assert "socket ADAE.TRTEMFL: reads nothing a fragment of the vector writes" in found
    # And the fragments of the window and of the event without a start date are left
    # untaken.
    assert sum("no variable of the reference takes it" in p for p in found) == 3


def b5_missing(pilot: Pilot) -> None:
    sockets = pilot.sockets_of(lambda d: d["datasets"]["ADAE"]["take"].pop("ASTDTF"))
    assert pilot.problems(emergence(pilot), sockets) == []
    outcome = pilot.build(emergence(pilot), sockets)
    assert outcome.level == byresult.CHANGED and outcome.changed["ADAE"]["ASTDTF"] > 0


# The fragments' columns in dead branches: the socket names them, and they decide nothing.
DEAD = {"case": [{"when": "_TESTART = 'never'", "then": "'N'"},
                 {"when": "_TEEND = 'never'", "then": "'N'"},
                 {"when": "_TENOSTART = 'never'", "then": "'N'"},
                 {"when": "ASTDT >= TRTSDT AND TRTSDT IS NOT NULL", "then": "'Y'"},
                 {"otherwise": "'N'"}]}


def b6_inert(pilot: Pilot) -> None:
    sockets = pilot.sockets_of(own_rule(DEAD))
    toy = dataclasses.replace(pilot, records=[*pilot.records, TOY_FLAG])
    group = emergence(pilot)
    assert toy.problems(group, sockets) == []
    report = byresult.Report(KIT, ("catalog@3", "open-default@3"), group)
    covered = byresult.judge(report, group, sockets, pilot.ref, pilot.house,
                             lambda children: byresult.spliced(children, pilot.ref), print)
    probes = next(g for g in report.groups
                  if ["ae.teae.end", "mod-ae-emergence"] in g["decisions"])["probes"]
    assert all(probes[entry]["level"] == byresult.SAME for entry in EMERGENCE)
    # The other value of the event without a start date changes no cell either, so it does
    # not hold the record.
    report.others = [emergent(pilot, group, sockets)]
    assert report.others[0]["level"] == byresult.SAME
    covered = byresult.held_by_others(report, covered, print)
    assert not any(covered[(entry, "mod-ae-emergence")] for entry in EMERGENCE)
    assert report.held_by_others == [] and not report.passed


def emergent(pilot: Pilot, group: list, sockets) -> dict:
    """The other value of ae.teae.no_start swapped into the group, as other_values reports
    it."""
    value = {"rule": "emergent"}
    other = pilot.decision("ae.teae.no_start", value)
    outcome = pilot.build([other if d.key == other.key else d for d in group], sockets)
    return {"id": other.key[0], "unit": other.key[1], "value": value, **outcome.as_dict(),
            "cells": outcome.cells}


def b9_held(pilot: Pilot) -> None:
    """The kit's own sockets: the record's value of ae.teae.no_start (not_emergent) means
    what a missing value means, so its probe changes nothing; its other value (emergent)
    changes TRTEMFL, which shows that the fragment reaches a compared cell, so the record
    is held (std-2c2). B6 is the defect: an other value that changes nothing holds
    nothing."""
    sockets = pilot.sockets_of()
    group = emergence(pilot)
    assert pilot.problems(group, sockets) == []
    report = byresult.Report(KIT, ("catalog@3", "open-default@3"), group)
    covered = byresult.judge(report, group, sockets, pilot.ref, pilot.house,
                             lambda children: byresult.spliced(children, pilot.ref), print)
    key = ("ae.teae.no_start", "mod-ae-emergence")
    probes = next(g for g in report.groups if list(key) in g["decisions"])["probes"]
    assert probes["ae.teae.no_start"]["level"] == byresult.SAME and not covered[key]
    report.others = [emergent(pilot, group, sockets)]
    assert report.others[0]["level"] == byresult.CHANGED
    assert report.others[0]["changed"]["ADAE"]["TRTEMFL"] > 0
    covered = byresult.held_by_others(report, covered, print)
    assert covered[key] and report.held_by_others == [list(key)] and report.passed


def b7_outside(pilot: Pilot) -> None:
    # (a) A record of the window, taken "outside" by the data subset of the emergent events.
    sockets = pilot.sockets_of(lambda d: d["outside"].update(
        {"ae.teae.end": {"ars": ["Dss01_TEAE"], "why": "the data subset of the TEAEs"}}))
    found = pilot.problems(emergence(pilot), sockets)
    assert any(p.startswith("outside ae.teae.end: a checked fragment or a socket reads ADAE ")
               for p in found)
    assert any(p.startswith("outside ae.teae.end: Dss01_TEAE ") for p in found)
    # (b) The imputation of the treatment dates: it reads what the start of treatment writes.
    sockets = pilot.sockets_of(lambda d: d["outside"].update(
        {"trt.date.imputation": {"ars": ["Dss01_TEAE"], "why": "w"}}))
    found = pilot.problems([], sockets)
    assert any(p.startswith("outside trt.date.imputation: it reads ADSL ") for p in found)
    assert any(p.startswith("outside trt.date.imputation: its fragment writes ADSL ")
               for p in found)


def b10_rows(pilot: Pilot) -> None:
    sockets = pilot.sockets_of()
    assert sorted(sockets.rows) == ["pop.adsl.subjects"]
    assert pilot.problems([], sockets) == []
    vector = [byresult.decision_of(pilot.catalog, r)
              for r in byresult.module_records(pilot.records)]
    entries, counts = byresult.classify(pilot.records, vector, sockets, pilot.ref, {})
    entry = next(e for e in entries if e["id"] == "pop.adsl.subjects")
    assert entry["kind"] == "rows" and entry["row"] == "ADSL treated-subjects"
    assert "covered" not in entry and counts["rows"] == 1

    def rows(entry: str, **spec) -> byresult.Sockets:
        body = {"dataset": "ADSL", "row": "treated-subjects", "why": "w", **spec}
        return pilot.sockets_of(lambda d: d.setdefault("rows", {}).update({entry: body}))

    found = pilot.problems([], rows("pop.adsl.nobody"))
    assert "rows pop.adsl.nobody: not a record of the kit" in found
    found = pilot.problems([], rows("pop.adsl.subjects", row="all-subjects"))
    assert ("rows pop.adsl.subjects: the reference's specification of ADSL has no row "
            "template 'all-subjects'") in found
    found = pilot.problems([], rows("demo.age.groups"))
    assert "rows demo.age.groups: its fragment writes no rows of ADSL" in found
    found = pilot.problems([], rows("pop.adsl.subjects", why=" "))
    assert found == ["rows pop.adsl.subjects: an entry gives its reason (`why`)"]


def b8_end_to_end(pilot: Pilot) -> None:
    records = copy.deepcopy(pilot.records)
    record = next(r for r in records if r["id"] == "ae.teae.end")
    record["value"] = {"rule": "last_dose_plus_days", "days": 7}
    report = byresult.check(pilot.root, KIT, others=False, out=print, records=records)
    for line in byresult.lines(report):
        print(line)
    assert report.problems == []
    assert not report.passed and report.counts["adam_not_covered"] > 0
    emergent = next(group for group in report.groups
                    if ["ae.teae.end", "mod-ae-emergence"] in group["decisions"])
    assert emergent["outcome"]["changed"]["ADAE"]["TRTEMFL"] > 0
    assert report.joint.level == byresult.CHANGED


CASES = {"B1-value": b1_value, "B2-catalog-gap": b2_catalog_gap, "B3-untaken": b3_untaken,
         "B4-hiding": b4_hiding, "B5-missing": b5_missing, "B6-inert": b6_inert,
         "B7-outside": b7_outside, "B8-end-to-end": b8_end_to_end, "B9-held": b9_held,
         "B10-rows": b10_rows}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_byresult_defects(case, pilot):
    print(f"\n--- {case}")
    CASES[case](pilot)
