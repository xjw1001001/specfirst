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
    for name in ("safety", "efficacy"):
        for record in _records(name):
            review = record.get("review")
            if review is None:
                continue
            named += 1
            assert set(review) == {"state", "by", "point"}, record["id"]
            assert (review["state"], review["by"]) == ("proposed", "clinical-sme")
            assert f"`{record['id']}`" in points[review["point"]], record["id"]
    assert named == 28
    found, unread = reviewlist.kit_items(root)
    pilot = [item for item in found if item.where.startswith(f"kits/{rebuild.PILOT}/")]
    assert unread == [] and len(pilot) == 57 + 18
    assert reviewlist.problems(pilot, points)[0] == []
    assert sum(1 for item in pilot if item.point) == 28
    assert not (DECISIONS / "reviews.log.jsonl").exists()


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
