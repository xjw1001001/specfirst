"""The pilot over catalog@4 (catalog-4d, part 4d2; ADR-030, decision 7).

Its records take the review state where docs/state/sme-review.md names them: `proposed`, by
`clinical-sme`, with the point of the heading; the others carry none, so they count as
proposed too (decided by the base session for the owner on 2026-12-14 and 2026-12-16,
option A). No line goes to reviews.log.jsonl: writing the starting state is no review.

The pilot states its own rule of which subjects ADSL holds (the base session for the owner,
2026-12-16; Recommended, pending SME review): its delivered ADSL holds 254 of the 306
subjects of DM, the screen failures left out, as Pilot 7's specification of ADSL does; the
house default of open-default@4, all_dm, would hold all 306. The record makes that visible;
the build that shows it reads the pilot's SDTM from the fetch cache, so it is a test of
tests/separation (the gate std-2d), not of this folder.
"""

from __future__ import annotations

import json

from specfirst.compile import house as houses
from specfirst.compile import reviewlist
from specfirst.edit import rebuild
from specfirst.kit import load_kit
from specfirst.paths import repo_root
from specfirst.score import pilot as scorepilot
from specfirst.score.candidate import Machine

KEY = ("pop.adsl.subjects", "mod-populations")
# The rule of the 28 (review of 4d2, P5-2): a record of the pilot carries the point of the
# heading written about that record of the pilot, its decision and, for a decision a table
# makes, the table the heading names in parentheses; SME-01 to SME-20, SME-35 to SME-38 and
# SME-40 to SME-42 (tracks real and std on the pilot's own records; SME-39 names no
# decision), and SME-60 for its new record by ruling (b). A heading that names the decision
# about a catalog entry, a house default, a generated kit or another kit gives the pilot's
# record no point (NAMED_OTHERWISE).
POINTS = {
    ("trt.start.source", "mod-treatment"): "SME-01",
    ("trt.end.source", "mod-treatment"): "SME-35",
    ("trt.date.imputation", "mod-treatment"): "SME-18",
    ("demo.bmi.rule", "mod-demographics"): "SME-38",
    ("ae.start.imputation", "mod-ae-emergence"): "SME-02",
    ("ae.teae.start", "mod-ae-emergence"): "SME-03",
    ("ae.teae.no_start", "mod-ae-emergence"): "SME-41",
    ("ae.related.values", "mod-ae-emergence"): "SME-19",
    ("custom:advs-baseline-visit", "mod-bds-visits"): "SME-36",
    ("custom:advs-nominal-visits", "mod-bds-visits"): "SME-42",
    ("custom:advs-eot-last-visit", "mod-bds-visits"): "SME-37",
    ("tfl.population", "tfl-demographics"): "SME-05",
    ("tfl.columns.total", "tfl-demographics"): "SME-06",
    ("tfl.percent.format", "tfl-demographics"): "SME-07",
    ("tfl.pvalue.format", "tfl-demographics"): "SME-08",
    ("tfl.demog.rows", "tfl-demographics"): "SME-09",
    ("tfl.demog.stats", "tfl-demographics"): "SME-10",
    ("tfl.output.include", "tfl-ae-summary"): "SME-13",
    ("tfl.ae.summary.rows", "tfl-ae-summary"): "SME-14",
    ("tfl.percent.format", "tfl-ae-soc-pt"): "SME-15",
    ("tfl.ae.socpt.counts", "tfl-ae-soc-pt"): "SME-16",
    ("custom:demog-age-display", "tfl-demographics"): "SME-11",
    ("custom:demog-baseline-visits", "mod-demographics"): "SME-04",
    ("custom:demog-decimals", "tfl-demographics"): "SME-12",
    ("custom:socpt-pvalue-format", "tfl-ae-soc-pt"): "SME-17",
    ("bds.timepoint.handling", "mod-bds-visits"): "SME-40",
    ("pop.adsl.subjects", "mod-populations"): "SME-60",
    ("custom:eff-baseline-rows", "tfl-efficacy-ancova"): "SME-20",
}
# The other headings that name a decision of the pilot: about the catalog's entry or its
# value (SME-30, SME-61 to SME-63, SME-66 to SME-68, SME-72, SME-130), the house's default
# (SME-64, SME-74), a generated kit (SME-131) or another kit (SME-76, SME-86, SME-89).
NAMED_OTHERWISE = {
    "ae.related.values": {"SME-30"}, "ae.start.imputation": {"SME-76"},
    "bds.timepoint.handling": {"SME-86"},
    "pop.adsl.subjects": {"SME-61", "SME-62", "SME-63", "SME-64", "SME-131"},
    "pop.safety.rule": {"SME-74"}, "tfl.ae.summary.rows": {"SME-74"},
    "tfl.ae.socpt.threshold": {"SME-66", "SME-67", "SME-68"}, "tfl.columns.arms": {"SME-72"},
    "trt.end.source": {"SME-89", "SME-130"}, "trt.start.source": {"SME-130"},
}
DECISIONS = repo_root() / "kits" / rebuild.PILOT / "gold" / "decisions"


def _records(name: str) -> list[dict]:
    return [json.loads(line) for line in
            (DECISIONS / f"{name}.jsonl").read_text(encoding="ascii").splitlines()]


def test_the_pilot_is_written_over_version_4_and_states_every_feature(root):
    kit = load_kit(root, rebuild.PILOT)
    assert kit.standard[:2] == ("catalog@4", "open-default@4")
    catalog, _ = houses.load_pair(root, *kit.standard[:2])
    stated = scorepilot.features(root)
    assert scorepilot.feature_problems(catalog, stated) == []
    # A randomized, parallel trial of three arms (SAP section 4, the record's first quote).
    assert stated["design.crossover"] is False
    assert stated["design.ascending_dose_cohorts"] is False


def test_a_record_has_a_review_only_where_a_heading_names_it(root):
    points = reviewlist.headings(root)
    named = 0
    for name in ("safety", "efficacy", "csr-real-5c", "csr-real-5d"):
        for record in _records(name):
            review = record.get("review")
            if review is None:
                continue
            named += 1
            assert set(review) == {"state", "by", "point"}, record["id"]
            assert (review["state"], review["by"]) == ("proposed", "clinical-sme")
            assert f"`{record['id']}`" in points[review["point"]], record["id"]
    assert named == 28 + 4 + 7  # real-5: SME-150 to 158, two records of SME-155 and 157 each
    found, unread = reviewlist.kit_items(root)
    pilot = [item for item in found if item.where.startswith(f"kits/{rebuild.PILOT}/")]
    # safety's 57 and efficacy's 18, real-4's 15, 13, 9 and 13 (csr-real-4a to 4d), real-5's
    # 7 and 8 (csr-real-5c and 5d)
    assert unread == [] and len(pilot) == 57 + 18 + 15 + 13 + 9 + 13 + 7 + 8
    assert reviewlist.problems(pilot, points)[0] == []
    assert sum(1 for item in pilot if item.point) == 28 + 4 + 7
    assert not (DECISIONS / "reviews.log.jsonl").exists()


def test_the_28_points_are_the_pilots_and_every_other_heading_names_an_entry(root):
    points = reviewlist.headings(root)
    given = {(r["id"], r["unit"]): r["review"]["point"]
             for name in ("safety", "efficacy") for r in _records(name) if r.get("review")}
    assert given == POINTS
    for (decision, _), point in POINTS.items():
        assert f"`{decision}`" in points[point], point
    records = [r for name in ("safety", "efficacy") for r in _records(name)]
    found = {}
    for point, heading in points.items():
        for decision in sorted({r["id"] for r in records}):
            if f"`{decision}`" in heading and point not in {
                    own for (other, _), own in POINTS.items() if other == decision}:
                found.setdefault(decision, set()).add(point)
    assert found == NAMED_OTHERWISE
    # The records a heading names and that carry no point: 5 (the report's open points).
    without = {(r["id"], r["unit"]) for r in records if r["id"] in NAMED_OTHERWISE
               and r["id"] not in {decision for decision, _ in POINTS}}
    assert sorted(without) == [
        ("pop.safety.rule", "mod-populations"), ("tfl.ae.socpt.threshold", "tfl-ae-soc-pt"),
        ("tfl.columns.arms", "tfl-ae-soc-pt"), ("tfl.columns.arms", "tfl-ae-summary"),
        ("tfl.columns.arms", "tfl-demographics")]


def test_the_pilot_states_its_rule_of_adsl(root):
    """Held by result in tests/separation/test_pilot_adsl.py (the gate std-2d): the compiled
    chain's ADSL holds the reference's 254 subjects by this record, all 306 of DM by the
    house default."""
    record = next(r for r in _records("safety") if (r["id"], r["unit"]) == KEY)
    assert record["value"] == {"rule": "exclude_screen_failures"}
    assert (record["status"], record["source"], record["scoring"]) == (
        "asked", "none", "rule_choice")
    assert record["review"] == {"state": "proposed", "by": "clinical-sme", "point": "SME-60"}
    assert "adsl_v1.yaml" in record["evidence"][0]["shows"]
    # std-2d's matrix: randomized_or_dosed holds the same subjects on the pilot's data.
    assert (record["identifiable"], record["separation"]) == ("unseparated", "unseparated")
    machine = Machine(root, pair=load_kit(root, rebuild.PILOT).standard)
    assert houses.default_value(machine.catalog, machine.house, *KEY) == {"rule": "all_dm"}
    own = next(r for r in rebuild.pilot_vector(machine, root) if (r["id"], r["unit"]) == KEY)
    assert own["value"] == record["value"] and own["review"] == record["review"]
