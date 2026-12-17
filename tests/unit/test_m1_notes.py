"""Issue #68: the reading notes of every unit of an M1 kit (specfirst.harness.knowledge).

An M1 kit (the scope m1 of ADR-048) has nine units. Before fix-2 the
renderer wrote the notes of the four units of the slice only, so the task
of condition `notes` of an M1 kit stopped at the first unit without a skill
("no skill skills/mod-demographics/SKILL.md"), and so did arm S, before any
reader. The skills of the slice must not change by one byte: the kept dry
run of read-2a binds them (ADR-017), and its task names their SHA-256.

The kit. Of a kit the task builder and arm S read the units its kit.yaml
lists and the files it names, nothing of its scope (`harness.task.build`).
Writing a kit of the scope m1 takes about seven minutes without R (kit 1 of
the seed of the gate gen-2c, 391 s on 4 processors), more than half of the
unit suite. So the kit here is a kit of the slice, written once for the
module without R, whose kit.yaml lists the units of the scope m1 in the
order an M1 kit lists them (`scopes.units_of`). docs/reports/fix-2.md shows
the same commands on kit 1 of the seed gen-2c itself, before and after.
"""

from __future__ import annotations

import json

import pytest
import yaml

from specfirst.compile import house as houses
from specfirst.gen import kits as genkits
from specfirst.gen import scopes
from specfirst.harness import knowledge, provenance, runs
from specfirst.harness import task as tasks
from specfirst.machine.canonical import sha256_file

SEED = "unit-m1-notes"
NUMBER = 4
SLICE = ("mod-treatment", "mod-populations", "mod-ae-emergence", "tfl-ae-summary")
NEW = ("mod-demographics", "mod-bds-visits", "tfl-demographics", "tfl-ae-soc-pt",
       "tfl-vitals-by-visit")
KEPT_TASK = "src/specfirst/harness/kept/R-task-6cfc8b16badb/task.json"
# The items of the new units' entries that catalog@1 to @3 learned from Tier C pilot
# evidence alone: listed to prune, not failed (ADR-041). catalog@4, frozen on 2026-12-14,
# keeps them; a later version drops them (point D).
TO_PRUNE = {("demo.bmi.rule", "95a2101919fb"), ("tfl.ae.socpt.sort", "6352f0cb5ff7"),
            ("tfl.ae.socpt.sort", "db4dd918cf06"), ("tfl.percent.format", "376d019956f0"),
            ("tfl.percent.format", "906690bb7dd1"), ("tfl.percent.format", "caa8321785e7")}


@pytest.fixture(scope="module")
def m1_kit(root, tmp_path_factory):
    out = tmp_path_factory.mktemp("m1-notes") / f"kit-{NUMBER:03d}"
    genkits.generate(root, genkits.kit_seed(SEED, NUMBER), out, genkits.split_of(NUMBER),
                     with_r=False, number=NUMBER)
    catalog, _ = houses.load_pair(root)
    path = out / genkits.MANIFEST
    manifest = yaml.safe_load(path.read_text(encoding="ascii"))
    assert tuple(manifest["units"]) == SLICE
    manifest["units"] = list(scopes.units_of(catalog, scopes.M1))
    path.write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="ascii")
    return out


@pytest.fixture(scope="module")
def scratch(tmp_path_factory):
    return tmp_path_factory.mktemp("m1-notes-scratch")


def test_the_units_of_the_notes_are_those_of_an_m1_kit(root, m1_kit):
    units = tuple(genkits.read_manifest(m1_kit)["units"])
    assert genkits.split_of(NUMBER) == "train"
    assert sorted(units) == sorted(SLICE + NEW)
    catalog, _ = houses.load_pair(root)
    assert knowledge.UNITS == tuple(unit for unit in catalog.units if unit in units)
    assert knowledge.SLICE == SLICE  # the units of the kept dry run, named in the module
    for unit in units:
        assert tasks.skill_path(root, unit).is_file(), unit


def test_the_task_of_condition_notes_ships_every_unit_of_an_m1_kit(root, m1_kit, scratch):
    """Before: TaskError "no skill skills/mod-demographics/SKILL.md"."""
    made = tasks.build(root, m1_kit, scratch / "tasks", condition="notes")
    shipped = sorted(path.parent.name for path in (made.folder / tasks.KNOWLEDGE).glob(
        "*/SKILL.md"))
    assert shipped == sorted((tasks.CORE, *SLICE, *NEW))
    for name in shipped:
        assert (made.folder / tasks.KNOWLEDGE / name / "SKILL.md").read_bytes() == \
            tasks.skill_path(root, name).read_bytes(), name


def test_arm_s_runs_on_an_m1_kit_with_the_notes(root, m1_kit, scratch):
    """Before: the same TaskError, before any reader (`run arm --arm S`)."""
    made = runs.run(root, m1_kit, "S", scratch / "tasks", scratch / "runs",
                    seed=genkits.kit_seed(SEED, NUMBER))
    assert made.passed, runs.lines(made)
    assert made.record["condition"] == "notes"


def test_the_skills_of_the_slice_are_those_the_kept_dry_run_read(root):
    """Not one byte of the five skills the kept run of arm R read has changed."""
    manifest = json.loads((root / KEPT_TASK).read_text(encoding="ascii"))["manifest"]
    kept = {path.split("/")[1]: sha for path, sha in manifest.items()
            if path.startswith(f"{tasks.KNOWLEDGE}/")}
    assert sorted(kept) == sorted((tasks.CORE, *SLICE))
    for name, sha in kept.items():
        assert sha256_file(tasks.skill_path(root, name)) == sha, name


def test_every_skill_is_its_rendering_and_leaks_nothing(root):
    catalog, house = houses.load_pair(root)
    for unit in NEW:
        assert tasks.skill_path(root, unit).read_text(encoding="ascii") == \
            knowledge.render_unit(catalog, house, unit), unit
    from specfirst.gen import natural

    assert knowledge.problems(root, [], knowledge.store_paragraphs(natural.store_dir())) == []


def test_every_item_of_the_new_notes_has_its_provenance_and_none_is_from_a_kit(root):
    """Each paragraph and bullet the new skills render has a record of where it was
    learned (ADR-041), and no record cites a held-out kit."""
    catalog, _ = houses.load_pair(root)
    version = provenance.load(root, catalog.label, "frozen")
    context = provenance.Context.of(root, catalog.label)
    entries = {entry.id for entry in catalog.entries.values()
               if any(unit in entry.units for unit in NEW)}
    items = [item for key, item in version.items.items() if key[0] in entries]
    assert {item.entry for item in items} == entries
    skills = {unit: knowledge.words(tasks.skill_path(root, unit).read_text(encoding="ascii"))
              for unit in NEW}
    for item in items:
        said = f" {knowledge.words(item.text)} "
        units = [unit for unit in NEW if unit in catalog.entries[item.entry].units]
        assert all(said in f" {skills[unit]} " for unit in units), item.key
        record = version.records.get(item.key)
        assert record is not None, item
        for piece in record["evidence"]:
            kind, why = provenance.classify(piece, context, item.entry)
            assert why is None, (item.key, why)
            assert not ("kit" in piece and kind == provenance.HELD_OUT), item.key
    assert provenance.check(root).problems == []


def test_the_items_to_prune_of_the_new_units_are_rendered_as_catalog_3_states_them(root):
    """The six items of the new units' entries learned from Tier C pilot evidence alone are
    rendered as catalog@3 states them, as the slice renders its own (the base session's
    decision for the owner, 2026-12-14), and provenance lists exactly them to prune."""
    import re

    catalog, _ = houses.load_pair(root)
    entries = {entry.id for entry in catalog.entries.values()
               if any(unit in entry.units for unit in NEW)}
    said = [re.match(r"^catalog@[0-9]+: (\S+) (\S+) \(line ", line)
            for line in provenance.check(root).to_prune]
    assert all(said)
    assert {(m.group(1), m.group(2)) for m in said if m.group(1) in entries} == TO_PRUNE
    version = provenance.load(root, catalog.label, "frozen")
    for key in sorted(TO_PRUNE):
        item = version.items[key]
        for unit in NEW:
            if unit in catalog.entries[key[0]].units:
                text = tasks.skill_path(root, unit).read_text(encoding="ascii")
                assert f" {knowledge.words(item.text)} " in f" {knowledge.words(text)} ", key


def test_a_run_only_a_note_of_a_frozen_version_said_is_named_with_that_note(root, monkeypatch):
    """ADR-049, decision 10 as amended by fix-2: a run of a family's template that a skill
    quotes and that only a reading note of the catalog said, before the family was written,
    is no leak only when `NOTE_RUNS` names it, one by one with its note, for a frozen
    version. Planted twice: the runs named for another version, and the default catalog
    read as a draft; each time the skills' quotes of them are leaks again."""
    import dataclasses
    from types import SimpleNamespace

    from specfirst.compile import versions
    from specfirst.gen import natural

    known = versions.load(root)
    assert knowledge.NOTE_RUNS == {label: {
        "from baseline next to each other": f"standard/{label}/knowledge/tfl.vs.layout.md",
        "is used if two are equally": f"standard/{label}/knowledge/bds.window.tiebreak.md"}
        for label in ("catalog@3", "catalog@4")}
    # Version 4's notes are those of version 3 byte for byte (catalog-4d, part 4d2).
    for path in knowledge.NOTE_RUNS["catalog@4"].values():
        assert (root / path).read_bytes() == (
            root / path.replace("catalog@4", "catalog@3", 1)).read_bytes()
    for label, named in knowledge.NOTE_RUNS.items():
        assert known[label].status == "frozen", label
        for run, path in named.items():
            assert run == knowledge.words(run) and len(run.split()) == knowledge.RUN_WORDS
            assert path.startswith(f"standard/{label}/knowledge/") and path.endswith(".md")
            text = (root / path).read_text(encoding="ascii")
            assert f" {run} " in f" {knowledge.words(text)} ", run
            assert run not in knowledge.CATALOG_RUNS.get(label, {})
    paragraphs = knowledge.store_paragraphs(natural.store_dir())
    assert knowledge.problems(root, [], paragraphs) == []
    label = versions.DEFAULT_CATALOG  # the skills are rendered over the default pair
    named = knowledge.NOTE_RUNS[label]

    def leaks_again(found):
        return all(any(f": quotes the paragraph '{run}...'" in line for line in found)
                   for run in named)

    monkeypatch.setattr(knowledge, "NOTE_RUNS", {"catalog@99": named})
    assert leaks_again(knowledge.problems(root, [], paragraphs))
    monkeypatch.setattr(knowledge, "NOTE_RUNS", {label: named})
    drafted = {**known, label: dataclasses.replace(known[label], status="draft")}
    monkeypatch.setattr(knowledge, "versions", SimpleNamespace(load=lambda root: drafted))
    assert leaks_again(knowledge.problems(root, [], paragraphs))
