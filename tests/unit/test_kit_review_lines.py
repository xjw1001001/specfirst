"""The review lines of a kit's records as a kit's file (BACKLOG i35.kit-review-lines; ADR-030,
"What does not change"; ADR-051, decision 2).

- The manifest names the log, `build.reviews`: a file of our own named reviews.log.jsonl in
  the folder of the kit's decision records, so that the kit folder may hold it, `assemble`
  copies it and `kit lock`, which parses the manifest again, refuses another place.
- One log a kit. Its first line follows the SHA-256 of the kit's records files in the order
  of their sorted paths (`loop.records_sha`): with one file, that file's SHA-256, as
  tests/unit/test_review_log.py writes it.
- The check of the kit (`loop.kit_review_problems`, which `specfirst check` runs with the
  decision records) reads the log with `loop.log_problems` over the kit's records and the
  roles of its catalog, which must be of record version 2.

Each check holds on a log written by appending, then fails on a planted defect (rule R5).
"""

from __future__ import annotations

import dataclasses
import hashlib

import pytest
import yaml

from specfirst import kit as kits
from specfirst.edit import loop
from specfirst.paths import repo_root

ROOT = repo_root()
PILOT = "cdiscpilot01"
FOLDER = "gold/decisions"
LOG = f"{FOLDER}/reviews.log.jsonl"
SAFETY = [
    {"id": "pop.safety.rule", "unit": "mod-populations", "value": {"rule": "treated"},
     "review": {"state": "proposed", "by": "clinical-sme", "point": "SME-74"}},
    {"id": "ae.teae.end", "unit": "mod-ae-emergence", "value": {"rule": "no_end"}},
]
EFFICACY = [
    {"id": "pop.efficacy.rule", "unit": "mod-populations", "value": {"rule": "itt_with_post"}},
]


def manifest() -> dict:
    return yaml.safe_load(kits.manifest_path(ROOT, PILOT).read_text(encoding="ascii"))


def parsed(**build) -> kits.Kit:
    data = manifest()
    data["build"].update(build)
    return kits.parse_kit(data)


# ---- the manifest ------------------------------------------------------------------------


def test_the_kit_and_the_edit_loop_name_one_file():
    assert kits.REVIEW_LOG == loop.REVIEW_LOG == "reviews.log.jsonl"


def test_the_manifest_names_the_log_beside_the_records():
    kit = parsed(reviews=LOG)
    assert kit.reviews == LOG
    assert LOG in kit.own_files()


def test_a_kit_without_the_key_has_no_log():
    kit = parsed()
    assert kit.reviews is None
    assert LOG not in kit.own_files()


@pytest.mark.parametrize("given, why", [
    ("gold/reviews.log.jsonl", "another folder than the records"),
    (f"{FOLDER}/reviews.jsonl", "another name"),
    (f"{FOLDER}/safety.jsonl", "a records file"),
    ("inputs/reviews.log.jsonl", "not a file of our own"),
])
def test_a_log_elsewhere_is_refused(given, why):
    with pytest.raises(kits.KitError, match=r"build\.reviews"):
        parsed(reviews=given)


def test_a_log_without_records_is_refused():
    data = manifest()
    data["build"].pop("decisions")
    data["build"]["reviews"] = LOG
    with pytest.raises(kits.KitError, match=r"build\.reviews"):
        kits.parse_kit(data)


# ---- the first line follows the records files --------------------------------------------


def write_records(folder, files: dict[str, list[dict]]) -> None:
    (folder / FOLDER).mkdir(parents=True, exist_ok=True)
    for name, records in files.items():
        (folder / FOLDER / name).write_text("".join(loop._line(r) + "\n" for r in records),
                                            encoding="ascii", newline="\n")


def test_one_records_file_gives_its_own_sha(tmp_path):
    write_records(tmp_path, {"safety.jsonl": SAFETY})
    data = (tmp_path / FOLDER / "safety.jsonl").read_bytes()
    assert loop.records_sha(tmp_path, [f"{FOLDER}/safety.jsonl"]) == hashlib.sha256(
        data).hexdigest()


def test_two_records_files_in_the_order_of_their_sorted_paths(tmp_path):
    write_records(tmp_path, {"safety.jsonl": SAFETY, "efficacy.jsonl": EFFICACY})
    joined = b"".join((tmp_path / FOLDER / name).read_bytes()
                      for name in ("efficacy.jsonl", "safety.jsonl"))
    want = hashlib.sha256(joined).hexdigest()
    assert loop.records_sha(tmp_path, [f"{FOLDER}/safety.jsonl", f"{FOLDER}/efficacy.jsonl"]) \
        == want
    assert loop.records_sha(tmp_path, [f"{FOLDER}/efficacy.jsonl", f"{FOLDER}/safety.jsonl"]) \
        == want


# ---- the check of the kit ----------------------------------------------------------------


def line(n: int, **more) -> dict:
    return {"n": n, "kind": "review", "id": "pop.safety.rule", "unit": "mod-populations",
            "from": "proposed", "to": "confirmed", "by": "study-statistician",
            "time": "2026-12-21T10:00:00Z", "reason": "the plan names the set", **more}


def write_log(folder, lines: list[dict], start: str) -> None:
    previous, texts = start, []
    for entry in lines:
        entry = {"previous": previous, **entry}
        texts.append(loop._line(entry))
        previous = loop._sha(texts[-1])
    (folder / LOG).write_text("".join(t + "\n" for t in texts), encoding="ascii", newline="\n")


@pytest.fixture
def two_files(tmp_path):
    """A kit of the pilot's form with two records files, its manifest listing the safety
    records first, and the review log named."""
    write_records(tmp_path, {"safety.jsonl": SAFETY, "efficacy.jsonl": EFFICACY})
    kit = dataclasses.replace(parsed(reviews=LOG),
                              decisions=(f"{FOLDER}/safety.jsonl", f"{FOLDER}/efficacy.jsonl"))
    return tmp_path, kit


def sorted_start(folder) -> str:
    return hashlib.sha256(b"".join((folder / FOLDER / name).read_bytes()
                                   for name in ("efficacy.jsonl", "safety.jsonl"))).hexdigest()


def test_a_log_over_both_files_holds(two_files):
    folder, kit = two_files
    write_log(folder, [line(1), line(2, **{"from": "confirmed", "to": "rejected"})],
              sorted_start(folder))
    lines, problems = loop.kit_review_problems(ROOT, kit, folder)
    assert problems == []
    assert lines == [f"reviews: 2 lines in {LOG}, the first following the 2 records files "
                     "in the order of their sorted paths"]


def test_planted_a_first_line_that_follows_one_file_only(two_files):
    folder, kit = two_files
    write_log(folder, [line(1)], hashlib.sha256(
        (folder / FOLDER / "safety.jsonl").read_bytes()).hexdigest())
    _, problems = loop.kit_review_problems(ROOT, kit, folder)
    assert problems == [f"{loop.REVIEW_LOG} line 1: does not follow the line before it (a "
                        "line was changed, removed or put in, or the vector is another)"]


def test_planted_a_first_line_that_follows_the_files_in_the_manifests_order(two_files):
    folder, kit = two_files
    write_log(folder, [line(1)], hashlib.sha256(b"".join(
        (folder / FOLDER / name).read_bytes()
        for name in ("safety.jsonl", "efficacy.jsonl"))).hexdigest())
    _, problems = loop.kit_review_problems(ROOT, kit, folder)
    assert len(problems) == 1 and "does not follow the line before it" in problems[0]


def test_planted_a_role_the_catalog_lacks(two_files):
    folder, kit = two_files
    write_log(folder, [line(1, by="medical-monitor")], sorted_start(folder))
    _, problems = loop.kit_review_problems(ROOT, kit, folder)
    assert problems == [f"{loop.REVIEW_LOG} line 1: `by` is 'medical-monitor', no role of "
                        "the catalog"]


def test_planted_a_record_of_neither_file(two_files):
    folder, kit = two_files
    write_log(folder, [line(1, id="tfl.planted.decision", unit="tfl-ae-summary")],
              sorted_start(folder))
    _, problems = loop.kit_review_problems(ROOT, kit, folder)
    assert problems == [f"{loop.REVIEW_LOG} line 1: tfl.planted.decision (tfl-ae-summary) "
                        "is no record of the vector"]


def test_a_review_of_a_record_of_the_other_file_holds(two_files):
    folder, kit = two_files
    write_log(folder, [line(1, id="pop.efficacy.rule")], sorted_start(folder))
    assert loop.kit_review_problems(ROOT, kit, folder)[1] == []


def test_planted_the_log_named_and_missing(two_files):
    folder, kit = two_files
    _, problems = loop.kit_review_problems(ROOT, kit, folder)
    assert problems == [f"{loop.REVIEW_LOG}: not written"]


def test_planted_a_log_over_a_catalog_without_reviews(two_files):
    folder, kit = two_files
    kit = dataclasses.replace(kit, standard=("catalog@3", "open-default@3"))
    write_log(folder, [line(1)], sorted_start(folder))
    _, problems = loop.kit_review_problems(ROOT, kit, folder)
    assert problems == [f"{LOG}: a review log goes with a catalog of record version 2; "
                        "catalog@3 is not"]


def test_a_kit_without_a_log_says_so(tmp_path):
    write_records(tmp_path, {"safety.jsonl": SAFETY})
    kit = dataclasses.replace(parsed(), decisions=(f"{FOLDER}/safety.jsonl",))
    assert loop.kit_review_problems(ROOT, kit, tmp_path) == (
        ["reviews: the kit names no review log (build.reviews)"], [])


def test_the_pilot_names_no_log_yet():
    kit = kits.load_kit(ROOT, PILOT)
    assert kit.reviews is None
    assert not (kits.manifest_path(ROOT, PILOT).parent / LOG).exists()
