"""The provenance of the reading notes (issue #37; docs/decisions/ADR-041.md).

Each rule of specfirst.harness.provenance is held against a planted defect on a
made-up standard of two versions (rule R5), and the committed standard is held to
all of them: a bullet without evidence, or a new bullet of a draft learned from a
held-out kit alone, fails here and so in CI.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from specfirst.compile import versions
from specfirst.gen import kits
from specfirst.harness import provenance
from specfirst.paths import repo_root

DEV = "d" * 64
TRAIN = "a" * 64

NOTE = """# Is it so? (`e.one`)

The answer decides a thing.

## Words to look for

- `yes`: "it is so".
- `no`: "it is not so",
  "never so".
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")


def standard(root: Path, notes: dict[str, dict[str, str]],
             status: dict[str, str] | None = None, same_entries: bool = False) -> Path:
    """A made-up standard: versions.yaml, and per version its notes, two entries (one
    citing a public source, one only a study's documents), sources.yaml, catalog.yaml.
    Each version changes its entries (a comment line names the version), unless
    `same_entries`."""
    status = status or {}
    body = {"catalogs": {label: {"status": status.get(label, "draft"), "tree": "",
                                 "record": "decision-record.v1"} for label in notes}}
    _write(root / "standard/versions.yaml", yaml.safe_dump(body))
    for label, files in notes.items():
        folder = root / "standard" / label
        for entry, text in files.items():
            _write(folder / "knowledge" / f"{entry}.md", text)
        mark = "" if same_entries else f"# {label}\n"
        _write(folder / "entries/e.one.yaml",
               mark + "id: e.one\nsources:\n  - ref: pub\n    where: x\n")
        _write(folder / "entries/e.pilot.yaml", mark + "id: e.pilot\nsources:\n  - ref: p6\n"
               "    where: SAP\n")
        _write(folder / "sources.yaml", "sources:\n  pub: {kind: document}\n"
               "  p6: {kind: pinned}\n  ars: {kind: pinned}\n")
        _write(folder / "catalog.yaml", "units:\n  u-one: {kind: module}\n")
    _write(root / "kits/seen.yaml", "format: 1\nseen: []\n")
    return root


def records_for(root: Path, label: str, evidence: dict | None = None,
                default: list | None = None) -> dict:
    items, problems = provenance.note_items(root / "standard" / label)
    assert not problems
    evidence = evidence or {}
    return {key: {"text": item.text[:provenance.TEXT],
                  "evidence": evidence.get(item.text, default or [{"entry": "e.one"}])}
            for key, item in items.items()}


def check(root: Path) -> provenance.Findings:
    """The rules on a made-up standard, whose versions are none of the reconstructed."""
    return provenance.check(root, reconstructed=())


def test_items_are_paragraphs_and_bullets_by_the_hash_of_their_text() -> None:
    items = provenance.items_of(NOTE, "e.one")
    assert [item.text for item in items] == [
        "The answer decides a thing.", '`yes`: "it is so".',
        '`no`: "it is not so", "never so".']
    assert [item.line for item in items] == [3, 7, 8]
    assert items[2].anchor == provenance.anchor_of('`no`:   "it is not so", "never so".')
    edited = provenance.items_of(NOTE.replace("never so", "never, ever so"), "e.one")
    assert edited[2].anchor != items[2].anchor and edited[1].anchor == items[1].anchor


def test_a_version_whose_items_all_have_public_evidence_passes(tmp_path: Path) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}})
    provenance.write(root, "catalog@1", records_for(root, "catalog@1"))
    found = check(root)
    assert found.problems == [] and found.to_prune == []
    assert found.counts["catalog@1"]["items"] == 3


def test_an_item_without_a_record_and_a_record_without_an_item_fail(tmp_path: Path) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}})
    records = records_for(root, "catalog@1")
    key = sorted(records)[0]
    stray = ("e.one", "0123456789ab")
    records[stray] = records.pop(key)
    provenance.write(root, "catalog@1", records)
    text = "\n".join(check(root).problems)
    assert f"{key[1]} (line" in text and "no record of evidence" in text
    assert "0123456789ab: a record of no item" in text


def test_no_provenance_file_fails(tmp_path: Path) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}})
    assert any("no provenance file" in p for p in check(root).problems)


@pytest.mark.parametrize("evidence", [
    [{"kit": "dev", "sha256": DEV}],
    [{"kit": "test", "sha256": DEV}],
    [{"kit": "sealed", "sha256": DEV}],
    [{"study": "cdiscpilot01"}],
    [{"study": "kn189"}],
    [{"source": "p6", "where": "the SAP, section 9"}],
    [{"source": "ars", "where": "Common Safety Displays"}],
    [{"kit": "dev", "seed": "gate", "number": 5}],
    [{"kit": "dev", "sha256": DEV}, {"study": "kn564"}],
    [{"study": "mrna-1273-p201"}],
    [{"study": "mrna-1273-p301"}],
    [{"study": "bnt162-01"}],
    [{"study": "c4591001"}],
], ids=["dev", "test", "sealed", "tier-C", "tier-B", "study-source", "study-example",
        "gate-dev", "two-held-out", "phmpt-p201", "phmpt-p301", "phmpt-bnt162-01",
        "phmpt-c4591001"])
def test_a_new_item_of_a_draft_learned_only_from_held_out_fails(tmp_path: Path,
                                                                 evidence: list) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE},
                               "catalog@2": {"e.one": NOTE + "- `no`: \"not at all\".\n"}},
                    {"catalog@1": "frozen"})
    provenance.write(root, "catalog@1", records_for(root, "catalog@1"))
    provenance.write(root, "catalog@2", records_for(
        root, "catalog@2", {'`no`: "not at all".': evidence}))
    found = check(root)
    assert len(found.problems) == 1 and found.to_prune == []
    assert "a new item whose only evidence is held out" in found.problems[0]
    assert found.problems[0].startswith("catalog@2: e.one ")


@pytest.mark.parametrize("evidence", [
    [{"kit": "train", "seed": "gate", "number": 1}],
    [{"kit": "train", "sha256": TRAIN}],
    [{"source": "pub", "where": "section 2"}],
    [{"entry": "e.one"}],
    [{"kit": "dev", "sha256": DEV}, {"kit": "train", "seed": "gate", "number": 3}],
], ids=["gate-train", "train-hash", "source", "entry", "held-out-and-train"])
def test_a_new_item_with_train_or_public_evidence_passes(tmp_path: Path,
                                                         evidence: list) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE},
                               "catalog@2": {"e.one": NOTE + "- `no`: \"not at all\".\n"}})
    provenance.write(root, "catalog@1", records_for(root, "catalog@1"))
    provenance.write(root, "catalog@2", records_for(
        root, "catalog@2", {'`no`: "not at all".': evidence}))
    found = check(root)
    assert found.problems == [], found.problems
    assert found.counts["catalog@2"]["new"] == 1


@pytest.mark.parametrize(("evidence", "why"), [
    ([{"kit": "train", "seed": "gate", "number": 5}], "kit 5 of the gate seed is dev"),
    ([{"kit": "train", "seed": "gate", "number": 99}], "the gate seed has no kit 99"),
    ([{"kit": "dev", "seed": "secret", "number": 2}], "a kit by its seed is a kit of the gate"),
    ([{"kit": "dev", "sha256": DEV, "id": "pgx001"}], "by its split and the seed_sha256"),
    ([{"kit": "train", "sha256": "abc"}], "by its split and the seed_sha256"),
    ([{"kit": "holdout", "sha256": DEV}], "is not one of train"),
    ([{"source": "nowhere", "where": "x"}], "not in the catalog's sources.yaml"),
    ([{"source": "pub"}], "needs `where`"),
    ([{"entry": "e.none"}], "not in the catalog"),
    ([{"study": "mystudy"}], "is not one of bnt162-01, c4591001, cdiscpilot01"),
    ([{"entry": "e.one", "study": "kn189"}], "not exactly one of"),
    ([], "no evidence"),
], ids=["gate-split-lie", "gate-number", "secret-seed", "kit-id", "short-hash", "split",
        "source", "where", "entry", "study", "two-kinds", "empty"])
def test_evidence_that_names_nothing_known_fails(tmp_path: Path, evidence: list,
                                                 why: str) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}})
    provenance.write(root, "catalog@1", records_for(
        root, "catalog@1", {"The answer decides a thing.": evidence}))
    found = check(root)
    assert any(why in problem for problem in found.problems), found.problems


def test_a_train_kit_that_the_seen_list_has_as_held_out_fails(tmp_path: Path) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}})
    _write(root / "kits/seen.yaml", yaml.safe_dump({"format": 1, "seen": [
        {"kit": DEV, "split": "dev", "unit": "u-one", "by": "person", "read": "transcript",
         "date": "2026-12-08"}]}, sort_keys=False))
    provenance.write(root, "catalog@1", records_for(
        root, "catalog@1", {"The answer decides a thing.": [{"kit": "train", "sha256": DEV}]}))
    assert any("the seen list has the kit dddddddddddd as dev" in p
               for p in check(root).problems)


def test_an_entry_counts_for_its_own_items_and_for_a_new_one_only_when_it_changed(
        tmp_path: Path) -> None:
    second = {"e.one": NOTE + "- `no`: \"not at all\".\n",
              "e.pilot": "# Pilot? (`e.pilot`)\n\n- A rule of the pilot.\n"}
    new = '`no`: "not at all".'

    def problems(folder: Path, evidence: dict, same: bool = False) -> list[str]:
        root = standard(folder, {"catalog@1": {"e.one": NOTE}, "catalog@2": second},
                        same_entries=same)
        provenance.write(root, "catalog@1", records_for(root, "catalog@1"))
        records = records_for(root, "catalog@2", evidence)
        provenance.write(root, "catalog@2", records)
        return check(root).problems

    pilot = {"A rule of the pilot.": [{"entry": "e.pilot"}]}
    # An entry that cites only a study's documents is that study.
    assert [p for p in problems(tmp_path / "a", pilot)
            if "a new item whose only evidence is held out" in p and " e.pilot " in p]
    # Another item's entry is no evidence.
    said = problems(tmp_path / "b", {new: [{"entry": "e.pilot"}],
                                     "A rule of the pilot.": [{"entry": "e.one"}]})
    assert sum("is not the item's own entry" in p for p in said) == 2, said
    # A new item whose entry did not change: the entry is no evidence for it, also beside a
    # dev kit; once the entry changed it is.
    said = problems(tmp_path / "c", {new: [{"entry": "e.one"}, {"kit": "dev", "sha256": DEV}],
                                     **pilot}, same=True)
    assert [p for p in said if "did not change since catalog@1" in p and " e.one " in p], said
    assert not [p for p in problems(tmp_path / "d", {new: [{"entry": "e.one"}], **pilot})
                if " e.one " in p]


def test_a_removal_on_an_unchanged_entry_and_a_dev_kit_fails(tmp_path: Path) -> None:
    second = NOTE.replace("- `yes`: \"it is so\".\n", "")
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}, "catalog@2": {"e.one": second}},
                    same_entries=True)
    provenance.write(root, "catalog@1", records_for(root, "catalog@1"))
    gone = ("e.one", provenance.anchor_of('`yes`: "it is so".'))
    provenance.write(root, "catalog@2", records_for(root, "catalog@2"), {gone: {"evidence": [
        {"entry": "e.one"}, {"kit": "dev", "sha256": DEV}]}})
    assert any("or on its entry, which did not change" in p for p in check(root).problems)


def test_a_reconstructed_version_lists_its_held_out_items_to_prune(tmp_path: Path) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}}, {"catalog@1": "frozen"})
    provenance.write(root, "catalog@1", records_for(
        root, "catalog@1", {"The answer decides a thing.": [{"study": "cdiscpilot01"}]}))
    found = provenance.check(root, reconstructed=("catalog@1",))
    assert found.problems == []
    assert len(found.to_prune) == 1 and "catalog@1: e.one" in found.to_prune[0]
    assert check(root).to_prune == [] and len(check(root).problems) == 1


def test_any_other_version_fails_on_them_frozen_or_not(tmp_path: Path) -> None:
    assert "catalog@4" not in provenance.RECONSTRUCTED
    root = standard(tmp_path, {"catalog@4": {"e.one": NOTE}}, {"catalog@4": "frozen"})
    provenance.write(root, "catalog@4", records_for(
        root, "catalog@4", {"The answer decides a thing.": [{"study": "cdiscpilot01"}]}))
    found = provenance.check(root)
    assert found.to_prune == [] and len(found.problems) == 1
    assert "a new item whose only evidence is held out" in found.problems[0]


def _two_versions(tmp_path: Path, before_evidence: list, removed: dict | None) -> list[str]:
    second = NOTE.replace("- `yes`: \"it is so\".\n", "")
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}, "catalog@2": {"e.one": second}},
                    {"catalog@1": "frozen"})
    provenance.write(root, "catalog@1", records_for(
        root, "catalog@1", {'`yes`: "it is so".': before_evidence}))
    gone = ("e.one", provenance.anchor_of('`yes`: "it is so".'))
    provenance.write(root, "catalog@2", records_for(root, "catalog@2"),
                     {gone: removed} if removed is not None else None)
    # catalog@1 is as the reconstructed versions are: a held-out bullet of it is listed.
    return provenance.check(root, reconstructed=("catalog@1",)).problems


def test_pruning_is_one_way(tmp_path: Path) -> None:
    held_out = [{"kit": "dev", "sha256": DEV}]
    # A bullet with public evidence removed without a record, or on held-out
    # evidence alone, fails; with train or public evidence for its removal it passes.
    assert any("removed without a record under `removed`" in p
               for p in _two_versions(tmp_path / "a", [{"entry": "e.one"}], None))
    assert any("removed on held-out evidence alone" in p
               for p in _two_versions(tmp_path / "b", [{"entry": "e.one"}],
                                      {"evidence": held_out}))
    assert _two_versions(tmp_path / "c", [{"entry": "e.one"}], {"evidence": [
        {"kit": "train", "seed": "gate", "number": 2}]}) == []
    # A bullet whose only evidence was held out may go without a word.
    assert _two_versions(tmp_path / "d", held_out, None) == []
    # A bullet with held-out and train evidence is not held-out only: it stays.
    assert any("removed without a record" in p for p in _two_versions(
        tmp_path / "e", [*held_out, {"kit": "train", "sha256": TRAIN}], None))


def test_a_carried_item_keeps_its_evidence(tmp_path: Path) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}, "catalog@2": {"e.one": NOTE}})
    provenance.write(root, "catalog@1", records_for(
        root, "catalog@1", default=[{"entry": "e.one"}, {"kit": "dev", "sha256": DEV}]))
    provenance.write(root, "catalog@2", records_for(root, "catalog@2"))
    problems = check(root).problems
    assert len(problems) == 3 and all("lost evidence" in p for p in problems)


def test_a_record_whose_text_is_not_its_item_fails(tmp_path: Path) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}})
    records = records_for(root, "catalog@1")
    first = sorted(records)[0]
    records[first]["text"] = "something else"
    provenance.write(root, "catalog@1", records)
    assert any("its `text` is not the first" in p for p in check(root).problems)


def test_an_anchor_that_yaml_reads_as_a_number_is_refused(tmp_path: Path) -> None:
    root = standard(tmp_path, {"catalog@1": {"e.one": NOTE}})
    provenance.write(root, "catalog@1", records_for(root, "catalog@1"))
    path = provenance.path_of(root, "catalog@1")
    first = sorted(records_for(root, "catalog@1"))[0][1]
    path.write_text(path.read_text(encoding="ascii").replace(f"{first}:", "123456789012:"),
                    encoding="ascii")
    assert any("123456789012 is not 12 hexadecimal digits in quotes" in p
               for p in check(root).problems)


def test_the_provenance_file_lies_outside_every_version_folder_and_task() -> None:
    assert not provenance.FOLDER.startswith("standard/catalog")
    from specfirst.harness import task

    assert all(not path.startswith(provenance.FOLDER)
               for path in (*task.STANDARD, task.SCHEMAS, task.ENTRIES))


def test_the_committed_notes_have_their_provenance() -> None:
    """Every item of every committed version has evidence; no draft holds a new item
    learned from held-out evidence alone; pruning was one way."""
    found = provenance.check(repo_root())
    assert found.problems == [], "\n".join(found.problems[:20])
    assert set(found.counts) >= {"catalog@1", "catalog@2", "catalog@3"}


def _study_alternatives(folder: Path, entry: str) -> set[str]:
    """The alternatives of an entry whose only sources hold a study's own documents or
    its displays and results (the ARS example)."""
    path = folder / "entries" / f"{entry}.yaml"
    if not path.is_file():
        return set()
    raw = yaml.safe_load(path.read_text(encoding="ascii")) or {}
    found = set()
    for alternative in raw.get("alternatives") or []:
        refs = {str(source.get("ref")) for source in alternative.get("sources") or []}
        if refs and refs <= set(provenance.STUDY_SOURCES) | set(provenance.STUDY_EXAMPLES):
            found.add(alternative["id"])
    return found


def test_an_item_that_names_an_alternative_learned_on_a_study_cites_the_study() -> None:
    """ADR-041, decision 5: an item that names an alternative of its entry whose only
    sources are a study's own documents or displays (p6, p7, ars) has the study among its
    evidence; under "Words to look for" (the study's words) the study alone, unless it is
    carried, with the evidence it had there, from the first version that has it, where its
    alternative was not so (rule 3 keeps that evidence)."""
    root = repo_root()
    wrong = []
    checked = 0
    first: dict[tuple[str, str], tuple[bool, list]] = {}  # flagged there; other evidence
    listed = versions.load(root)
    for label in sorted((label for label in listed if listed[label].kind == "catalog"),
                        key=versions.catalog_number):
        folder = versions.folder(root, label)
        version = provenance.load(root, label, listed[label].status)
        for path in sorted((folder / provenance.KNOWLEDGE).glob("*.md")):
            study = _study_alternatives(folder, path.stem)
            text = path.read_text(encoding="ascii")
            heading = {}
            current = ""
            for number, line in enumerate(text.split("\n"), start=1):
                current = line.lstrip("# ").strip() if line.startswith("#") else current
                heading[number] = current
            for item in provenance.items_of(text, path.stem):
                flagged = bool(set(re.findall(r"`([a-z0-9_]+)`", item.text)) & study)
                evidence = (version.records.get(item.key) or {}).get("evidence") or []
                others = [piece for piece in evidence if "study" not in piece]
                first.setdefault(item.key, (flagged, others))
                if not flagged:
                    continue
                checked += 1
                kinds = {next(iter(piece)) for piece in evidence}
                carried = not first[item.key][0] and others == first[item.key][1]
                if "study" not in kinds or (heading[item.line] == "Words to look for"
                                            and kinds != {"study"} and not carried):
                    wrong.append(f"{label} {item.entry} {item.anchor} ({heading[item.line]}): "
                                 f"{evidence}")
    assert wrong == [], "\n".join(wrong)
    assert checked >= 18


def test_the_gate_seed_split_plan_is_what_the_rules_read() -> None:
    from specfirst.gen import gate2

    context = provenance.Context.of(repo_root(), "catalog@3")
    assert context.gate_splits == {n: kits.split_of(n) for n in range(1, gate2.COUNT + 1)}
    assert context.gate_splits[1] == "train" and context.gate_splits[5] == "dev"
