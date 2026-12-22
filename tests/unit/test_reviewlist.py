"""The review list from the data (ADR-030, decision 3; issue #35, item 5): what the list
holds, how it is written, and the check that holds its points to docs/state/sme-review.md.

Each check is shown on the repository as it stands and then on a planted defect (rule R5),
in a copy of standard/ with a kit of its own.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import yaml

from specfirst import progress
from specfirst.compile import house as houses
from specfirst.compile import reviewlist, versions
from specfirst.paths import repo_root

# The newest catalog and house of standard/versions.yaml, a draft too: the list is what the
# freeze will be asked about (reviewlist.newest_houses). Taken from the file, never by its
# number (lesson 173): from catalog-5a the newest is the draft pair of version 5.
KNOWN = versions.load(repo_root(Path(__file__).resolve().parent))
PAIR = (progress._newest(KNOWN, "catalog"), progress._newest(KNOWN, "house", "open-default"))
DECISIONS = "gold/decisions/safety.jsonl"


@pytest.fixture
def copy(root, tmp_path):
    """A repository of its own: the standard, no kit, no review file. The points of the
    repository's house name headings of its review file, which the copy does not have: the
    copy's house names none, and each test plants its own."""
    shutil.copytree(root / "standard", tmp_path / "standard")
    (tmp_path / "kits").mkdir()
    for name in ("defaults.yaml", "house.yaml"):
        path = tmp_path / "standard" / "houses" / PAIR[1] / name
        raw = yaml.safe_load(path.read_text(encoding="ascii"))
        path.write_text(yaml.safe_dump(without_points(raw), sort_keys=False, width=1000),
                        encoding="ascii")
    return tmp_path


def without_points(node: object) -> object:
    if isinstance(node, dict):
        return {key: without_points(value) for key, value in node.items() if key != "point"}
    if isinstance(node, list):
        return [without_points(value) for value in node]
    return node


def change_defaults(copy, change) -> None:
    path = copy / "standard" / "houses" / PAIR[1] / "defaults.yaml"
    raw = yaml.safe_load(path.read_text(encoding="ascii"))
    change(raw["defaults"])
    path.write_text(yaml.safe_dump(raw, sort_keys=False, width=1000), encoding="ascii")


def review_file(copy, *headings: str) -> None:
    path = copy / reviewlist.FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# SME review\n\n" + "".join(f"#### {line}\n\n- Question: ...\n\n"
                                                for line in headings), encoding="ascii")


def kit(copy, name: str, catalog: str, records: list[dict]) -> None:
    folder = copy / "kits" / name
    (folder / "gold" / "decisions").mkdir(parents=True)
    (folder / "kit.yaml").write_text(yaml.safe_dump({
        "id": name, "build": {"decisions": [DECISIONS]},
        "standard": {"catalog": catalog, "house": catalog.replace("catalog", "open-default")},
    }), encoding="ascii")
    (folder / DECISIONS).write_text("".join(json.dumps(r) + "\n" for r in records),
                                    encoding="ascii")


def record(entry_id: str, unit: str, review: dict | None = None) -> dict:
    found = {"id": entry_id, "unit": unit, "value": {"rule": "x"}, "status": "stated",
             "source": "document_rule", "scoring": "scored", "statement": f"About {entry_id}.",
             "citations": [{"doc": "sap", "anchor": "9.2", "quote": "..."}]}
    return {**found, "review": review} if review is not None else found


# The pilot's records over catalog@4 (catalog-4d, part 4d2): 28 a heading of
# docs/state/sme-review.md names, proposed by the clinical SME with their point; the other 47
# carry no review (ruling (a) of the base session for the owner, 2026-12-16, option A). Of
# real-4's 50 (csr-real-4a.jsonl to csr-real-4d.jsonl: 15, 13, 9 and 13) a heading names 32
# (8, 10, 6 and 8; ADR-030, the amendment of 2026-12-22). Of real-5's 8 in csr-real-5c.jsonl 5
# name a point (SME-150, 151, 155, 158, 159), of its 8 in csr-real-5d.jsonl 7 (SME-152 to 157;
# two records name SME-157).
PILOT_NAMED, PILOT_UNNAMED = 28 + 32 + 5 + 7, 47 + 18 + 3 + 1


def house_items(found: list) -> list:
    return [item for item in found if item.kind != "record"]


def test_the_list_of_the_repository_holds_the_provisional_defaults_and_rules(root):
    everything, unread = reviewlist.items(root)
    assert unread == []
    found = house_items(everything)
    assert [(item.kind, item.name, item.decides) for item in found] == [
        ("default", "pop.adsl.subjects", "study-statistician"),
        ("default", "pop.safety.rule", "study-statistician"),
        ("default", "pop.safety.rule", "study-statistician"),
        ("default", "tfl.ae.summary.rows", "safety-physician"),
        ("rule", "adae.population-flags", "study-statistician"),
    ]
    assert all(item.where == PAIR[1] and item.state == "proposed" and item.reason
               for item in found)
    subjects, randomized, other, rows, rule = found
    assert subjects.text == "ADSL holds every subject in DM." and subjects.unit == "mod-populations"
    assert "admiral" in subjects.sources and "the choice of this house, " in subjects.sources
    assert randomized.text.startswith("when design.randomized: ")
    assert not other.text.startswith("when ")
    assert rows.unit == "tfl-ae-summary" and rule.unit == "" and rule.sources == ""
    assert rule.text.startswith("ADAE carries the safety flag")
    # The pilot's records are of version 2 (catalog@4): every one is listed, after the
    # house's items, those named by their point and the clinical SME, the others with none.
    records, unread = reviewlist.kit_items(root)
    assert unread == [] and everything == [*found, *records]
    assert all(item.kind == "record" and item.state == "proposed"
               and item.where.startswith("kits/cdiscpilot01/gold/decisions/")
               for item in records)
    named = [item for item in records if item.point]
    assert len(named) == PILOT_NAMED and {item.decides for item in named} == {"clinical-sme"}
    assert len(records) - len(named) == PILOT_UNNAMED
    assert not any(item.decides for item in records if not item.point)
    assert ("pop.adsl.subjects", "SME-60") in {(item.name, item.point) for item in named}


def test_the_newest_version_of_a_house_is_the_one_listed(root, copy):
    (catalog, house), = reviewlist.newest_houses(root)
    assert (catalog.label, house.label) == PAIR
    # Planted: without version 4 (the first whose house marks its defaults, ADR-029) and
    # every version after it, the newest house marks nothing provisional, and the list is
    # empty.
    path = copy / "standard" / "versions.yaml"
    raw = yaml.safe_load(path.read_text(encoding="ascii"))
    for kind in ("catalogs", "houses"):
        raw[kind] = {label: entry for label, entry in raw[kind].items()
                     if int(label.rsplit("@", 1)[1]) < 4}
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="ascii")
    assert reviewlist.newest_houses(copy) == []
    assert reviewlist.items(copy) == ([], [])


def test_the_list_is_written_as_markdown(root):
    found, _ = reviewlist.items(root)
    text = reviewlist.render(found)
    assert text.isascii() and text.endswith("\n") and "\n\n\n" not in text
    assert "Items: 146; provisional defaults: 4; provisional rules of the parent specs: 1; " \
           "decision records nobody confirmed: 141." in text
    assert "## Provisional defaults\n" in text
    assert "## Decision records nobody confirmed\n" in text
    assert reviewlist.render(house_items(found)).count("## Decision records") == 0
    assert "### SME-64: `pop.adsl.subjects` (mod-populations)\n" in text
    assert "- Decides: study statistician\n" in text
    assert "- Stated: ADSL holds every subject in DM.\n" in text
    assert "### SME-74: `adae.population-flags`\n" in text
    assert reviewlist.render([]).count("\n## ") == 0


def test_every_point_of_the_repository_is_a_heading_of_its_review_file(root):
    found, _ = reviewlist.items(root)
    assert [(item.name, item.point) for item in house_items(found)] == [
        ("pop.adsl.subjects", "SME-64"), ("pop.safety.rule", "SME-74"),
        ("pop.safety.rule", "SME-74"), ("tfl.ae.summary.rows", "SME-74"),
        ("adae.population-flags", "SME-74")]
    # The pilot's records without a point are listed without a number, as intended (ruling
    # (a)); they are no problem.
    wrong, unnumbered = reviewlist.problems(found, reviewlist.headings(root))
    assert wrong == [] and len(unnumbered) == PILOT_UNNAMED
    lines: list[str] = []
    assert reviewlist.check(root, lines.append)
    assert lines[0] == ("review list: items from the data 146 (provisional defaults 4, "
                        "provisional rules 1, records nobody confirmed 141); "
                        f"with a point of docs/state/sme-review.md: {5 + PILOT_NAMED}")
    assert lines[1:-1] == [f"  no number yet: {said}" for said in unnumbered]
    assert lines[-1] == "review list: 0 problems"


def test_an_item_without_a_number_is_printed_and_is_no_problem(copy):
    found, _ = reviewlist.items(copy)
    wrong, unnumbered = reviewlist.problems(found, reviewlist.headings(copy))
    assert wrong == [] and len(unnumbered) == len(found) == 5
    lines: list[str] = []
    assert reviewlist.check(copy, lines.append)
    assert lines[0] == ("review list: items from the data 5 (provisional defaults 4, "
                        "provisional rules 1, records nobody confirmed 0); "
                        "with a point of docs/state/sme-review.md: 0")
    assert f"  no number yet: {PAIR[1]}: `pop.adsl.subjects` (mod-populations)" in lines
    assert lines[-1] == "review list: 0 problems"
    assert "### no number yet: `adae.population-flags`\n" in reviewlist.render(found)


def test_the_review_file_of_the_repository_has_its_points(root):
    points = reviewlist.headings(root)
    assert len(points) >= 53 and points["SME-01"].startswith("`trt.start.source`")
    assert reviewlist.headings(root / "tests") == {}  # no file: no point


def test_a_point_is_a_heading_that_names_the_same_decision(copy):
    change_defaults(copy, lambda defaults: defaults["pop.adsl.subjects"].update(point="SME-54"))
    review_file(copy, "SME-54 `pop.adsl.subjects`: which subjects ADSL holds",
                "SME-55 `pop.safety.rule`: the safety set")
    found, _ = reviewlist.items(copy)
    assert found[0].point == "SME-54"
    wrong, unnumbered = reviewlist.problems(found, reviewlist.headings(copy))
    assert wrong == [] and len(unnumbered) == 4
    lines: list[str] = []
    assert reviewlist.check(copy, lines.append)
    assert lines[0].endswith("with a point of docs/state/sme-review.md: 1")
    assert "### SME-54: `pop.adsl.subjects` (mod-populations)" in reviewlist.render(found)


@pytest.mark.parametrize(("point", "headings", "words"), [
    ("SME-54", ["SME-53 `pop.adsl.subjects`: which subjects"],
     "the point SME-54 is no heading of docs/state/sme-review.md"),
    ("SME-54", ["SME-54 `pop.safety.rule`: the safety set"],
     "which does not name `pop.adsl.subjects`"),
    ("SME-54", [], "the point SME-54 is no heading"),
    ("54", ["SME-54 `pop.adsl.subjects`: which subjects"], "is not written SME-<n>"),
])
def test_a_planted_point_fails_the_check(copy, point, headings, words):
    # The schema of defaults.yaml refuses a point not written SME-<n>; the list still says so.
    change_defaults(copy, lambda defaults: defaults["pop.adsl.subjects"].update(point=point))
    if headings:
        review_file(copy, *headings)
    lines: list[str] = []
    assert not reviewlist.check(copy, lines.append)
    assert any(words in line for line in lines), lines
    assert lines[-1] == "review list: 1 problems"


def test_a_point_of_a_provisional_rule_is_held_too(copy):
    path = copy / "standard" / "houses" / PAIR[1] / "house.yaml"
    raw = yaml.safe_load(path.read_text(encoding="ascii"))
    raw["provisional_rules"][0]["point"] = "SME-60"
    path.write_text(yaml.safe_dump(raw, sort_keys=False, width=1000), encoding="ascii")
    review_file(copy, "SME-60 `adae.population-flags`: the flags ADAE carries")
    assert reviewlist.check(copy, lambda line: None)
    review_file(copy, "SME-60 ADAE: the flags it carries")
    lines: list[str] = []
    assert not reviewlist.check(copy, lines.append)
    assert any("does not name `adae.population-flags`" in line for line in lines)


def test_the_records_of_a_kit_that_nobody_confirmed_are_listed(copy):
    kit(copy, "demo", "catalog@4", [
        record("trt.start.source", "mod-treatment", {"state": "confirmed", "by": "study-team"}),
        record("pop.safety.rule", "mod-populations"),
        record("custom:visit-windows", "mod-bds-visits",
               {"state": "rejected", "by": "study-statistician", "point": "SME-61"}),
        record("tfl.population", "tfl-demographics",
               {"state": "proposed", "by": "clinical-sme"}),
    ])
    # A kit over a catalog of record version 1 has no review to read.
    kit(copy, "older", "catalog@3", [record("pop.safety.rule", "mod-populations")])
    found, unread = reviewlist.kit_items(copy)
    assert unread == []
    assert [(item.where, item.name, item.state, item.decides, item.point) for item in found] == [
        (f"kits/demo/{DECISIONS}:2", "pop.safety.rule", "proposed", "", ""),
        (f"kits/demo/{DECISIONS}:3", "custom:visit-windows", "rejected", "study-statistician",
         "SME-61"),
        (f"kits/demo/{DECISIONS}:4", "tfl.population", "proposed", "clinical-sme", ""),
    ]
    assert found[0].sources == "sap#9.2" and found[0].text == "About pop.safety.rule."
    text = reviewlist.render(reviewlist.items(copy)[0])
    assert "## Decision records nobody confirmed\n" in text
    assert "### SME-61: `custom:visit-windows` (mod-bds-visits)\n" in text
    assert "- Decides: no role named\n" in text and "- State: rejected\n" in text
    # The point of the record is held like any other.
    lines: list[str] = []
    assert not reviewlist.check(copy, lines.append)
    assert any("the point SME-61 is no heading" in line for line in lines)
    review_file(copy, "SME-61 `custom:visit-windows`: the analysis windows")
    assert reviewlist.check(copy, lambda line: None)


def test_a_decisions_file_that_cannot_be_read_is_a_problem(copy):
    kit(copy, "demo", "catalog@4", [record("pop.safety.rule", "mod-populations")])
    file = copy / "kits" / "demo" / DECISIONS
    file.write_text(file.read_text(encoding="ascii") + "{not json\n", encoding="ascii")
    found, unread = reviewlist.kit_items(copy)
    assert len(found) == 1 and len(unread) == 1 and f"{DECISIONS}:2: not JSON" in unread[0]
    assert not reviewlist.check(copy, lambda line: None)
    file.unlink()
    assert reviewlist.kit_items(copy) == ([], [f"kits/demo/{DECISIONS}: named by kit.yaml "
                                               "and missing"])


def test_the_command_prints_or_writes_the_list(root, tmp_path):
    lines: list[str] = []
    assert reviewlist.run(root, lines.append) == 0
    assert lines[0].startswith("# Review list") and lines[-1] == "review list: 0 problems"
    target = tmp_path / "out" / "review.md"
    assert reviewlist.run(root, lambda line: None, target) == 0
    found, _ = reviewlist.items(root)
    assert target.read_bytes() == reviewlist.render(found).encode("ascii")


def test_the_list_follows_the_house(root):
    catalog, house = houses.load_pair(root, *PAIR)
    assert len(reviewlist.house_items(catalog, house)) == \
        len(houses.provisional(catalog, house)) + len(house.provisional_rules)
    old = houses.load_pair(root, "catalog@3", "open-default@3")
    assert reviewlist.house_items(*old) == []
