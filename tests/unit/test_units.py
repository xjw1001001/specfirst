"""The hash of a unit (specfirst.harness.units; issue #46, docs/decisions/ADR-031.md).

Every test works on a copy of the parts of the checkout that a hash reads,
and each rule is held against a planted change (rule R5): a line ending, a
file order, a line of one unit's reading note, a row of another unit's
probe, a stale record.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import versions
from specfirst.harness import units
from specfirst.machine.canonical import sha256_file

PARTS = (versions.VERSIONS, versions.relative(versions.DEFAULT_CATALOG),
         versions.relative(versions.DEFAULT_HOUSE), "skills", *units.SHARED[units.MACHINE])
UNIT = "mod-ae-emergence"
ENTRY = "ae.teae.end"  # an entry of UNIT alone


def copy_of(root: Path, target: Path) -> Path:
    for part in PARTS:
        source = root / part
        if source.is_dir():
            shutil.copytree(source, target / part,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            (target / part).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target / part)
    return target


def all_hashes(root: Path) -> dict[str, str]:
    catalog, house = units.pair(root)
    made = units.hashes(root, tuple(catalog.units), catalog, house)
    return {**made["units"], units.CORE: made[units.CORE], units.MACHINE: made[units.MACHINE]}


@pytest.fixture(scope="module")
def base(root, tmp_path_factory) -> Path:
    return copy_of(root, tmp_path_factory.mktemp("units-base"))


@pytest.fixture(scope="module")
def before(base) -> dict[str, str]:
    return all_hashes(base)


@pytest.fixture
def copy(base, tmp_path) -> Path:
    shutil.copytree(base, tmp_path / "copy")
    return tmp_path / "copy"


def catalog_dir(root: Path) -> Path:
    return catalogs.default_dir(root)


def changed(before: dict[str, str], root: Path) -> list[str]:
    after = all_hashes(root)
    return sorted(name for name in before if before[name] != after[name])


def test_every_unit_of_the_catalog_has_a_hash_of_its_own(root, before):
    catalog = catalogs.load(catalog_dir(root))
    assert set(before) == {*catalog.units, units.CORE, units.MACHINE}
    assert len(set(before.values())) == len(before)
    assert all(len(value) == 64 for value in before.values())
    assert before == all_hashes(root), "the copy has the hashes of the checkout"


def test_the_manifest_names_what_makes_the_unit_up(base):
    catalog, house = units.pair(base)
    paths = [path for path, _ in units.manifest(base, UNIT, catalog, house)]
    assert paths == sorted(paths)
    # The parts of a version of the standard stand by their path inside its folder.
    for wanted in (f"catalog/entries/{ENTRY}.yaml", f"catalog/knowledge/{ENTRY}.md",
                   f"catalog/phrasings/{ENTRY}.yaml", f"catalog/templates/{ENTRY}.yaml",
                   "catalog/probes.yaml#ae_starts_after_emergence_window",
                   f"catalog/catalog.yaml#units.{UNIT}", f"house/defaults.yaml#{ENTRY}",
                   f"skills/{UNIT}/SKILL.md"):
        assert wanted in paths, wanted
    # Review of read-2b, N2: the terms of its entries, and a family's house templates.
    family = [path for path, _ in units.manifest(base, "tfl-ae-summary", catalog, house)]
    for wanted in ("house/ars/ae-summary.yaml", "house/ars/common.yaml",
                   "house/layout/ae-summary.yaml"):
        assert wanted in family, wanted
    assert "house/layout/ae-soc-pt.yaml" not in family
    terms = [path for path, _ in units.manifest(base, "mod-populations", catalog, house)]
    assert "catalog/catalog.yaml#terms.randomized subject" in terms
    # Nothing of another unit, no file of the machine, no name of a version folder.
    assert not [path for path in paths if "trt.start.source" in path or path.startswith("src/")
                or "@" in path]


def test_a_unit_is_the_same_unit_in_another_version_of_the_standard(base, before, tmp_path):
    """Review of read-2b, H1: a new version that changes one unit changes the hash of that
    unit, no other. The copy of the pair stands under other folder names and says another
    version, and the rendered skills name the new version."""
    catalog, house = units.pair(base)
    other = tmp_path / "next"
    shutil.copytree(catalog.directory, other / "standard" / "catalog@99")
    shutil.copytree(house.directory, other / "standard" / "houses" / "open-default@99")
    shutil.copytree(base / "skills", other / "skills")
    index = other / "standard" / "catalog@99" / "catalog.yaml"
    index.write_text(index.read_text(encoding="ascii").replace(
        f"version: {catalog.version}", "version: 99", 1), encoding="ascii")
    for skill in sorted((other / "skills").glob("*/SKILL.md")):
        changed_text = skill.read_text(encoding="ascii").replace(
            f"{catalog.name} {catalog.version} and", f"{catalog.name} 99 and").replace(
            f"version {catalog.version} and", "version 99 and").replace(
            house.label, "open-default@99")
        skill.write_text(changed_text, encoding="ascii")
    next_catalog = catalogs.load(other / "standard" / "catalog@99")
    next_house = houses.load(other / "standard" / "houses" / "open-default@99")
    assert next_catalog.version == "99" or str(next_catalog.version) == "99"
    rendered = (other / "skills" / UNIT / "SKILL.md").read_text(encoding="ascii")
    assert "version 99 and the house standard `open-default@99`" in rendered

    def hashes_of() -> dict[str, str]:
        # The units alone: the copy holds the standard and the skills, not the machine
        # (review of read-2b, pass 2, P2-H1).
        return {name: units.unit_hash(other, name, next_catalog, next_house)
                for name in next_catalog.units}

    assert hashes_of() == {name: before[name] for name in catalog.units}
    note = other / "standard" / "catalog@99" / "knowledge" / f"{ENTRY}.md"
    note.write_text(note.read_text(encoding="ascii") + "One more line.\n", encoding="ascii")
    next_catalog = catalogs.load(other / "standard" / "catalog@99")
    after = hashes_of()
    assert sorted(name for name in after if after[name] != before[name]) == [UNIT]
    # Planted: the sentence of a skill that names the versions is the only part left out.
    skill = other / "skills" / "tfl-ae-summary" / "SKILL.md"
    skill.write_text(skill.read_text(encoding="ascii").replace(
        "the house standard `open-default@99`", "the house standard `open-default@99` (a "
        "note)"), encoding="ascii")
    assert hashes_of()["tfl-ae-summary"] != before["tfl-ae-summary"]


def test_the_hash_is_the_same_with_crlf_and_another_file_order(base, before, tmp_path):
    """A clone on another system: CRLF line endings, files created in the reverse order
    (so a file system that lists by creation lists them otherwise)."""
    other = tmp_path / "other"
    files = sorted((path for path in base.rglob("*") if path.is_file()), reverse=True)
    for path in files:
        target = other / path.relative_to(base)
        target.parent.mkdir(parents=True, exist_ok=True)
        data = path.read_bytes()
        assert b"\r" not in data
        target.write_bytes(data.replace(b"\n", b"\r\n"))
    assert all_hashes(other) == before
    # Planted: a hash of the bytes as they are would differ (the check can fail).
    sample = other / "skills" / UNIT / "SKILL.md"
    assert sha256_file(sample) != units.file_sha256(sample)
    assert units.file_sha256(sample) == sha256_file(base / "skills" / UNIT / "SKILL.md")


def test_one_line_of_a_reading_note_changes_only_that_unit(copy, before):
    path = catalog_dir(copy) / "knowledge" / f"{ENTRY}.md"
    path.write_text(path.read_text(encoding="ascii") + "One more line.\n", encoding="ascii")
    assert changed(before, copy) == [UNIT]


def test_each_part_of_a_unit_changes_its_hash_and_no_other(copy, before):
    folder = catalog_dir(copy)
    for relative in (f"entries/{ENTRY}.yaml", f"phrasings/{ENTRY}.yaml",
                     f"templates/{ENTRY}.yaml"):
        path = folder / relative
        kept = path.read_text(encoding="ascii")
        path.write_text(kept + "# a comment\n", encoding="ascii")
        assert changed(before, copy) == [UNIT], relative
        path.write_text(kept, encoding="ascii")
    skill = copy / "skills" / UNIT / "SKILL.md"
    kept = skill.read_text(encoding="ascii")
    skill.write_text(kept + "\nA note.\n", encoding="ascii")
    assert changed(before, copy) == [UNIT]
    skill.write_text(kept, encoding="ascii")
    assert changed(before, copy) == []


def test_a_row_of_a_shared_file_changes_only_the_units_it_names(copy, before):
    probes = catalog_dir(copy) / "probes.yaml"
    text = probes.read_text(encoding="ascii")
    recipe = "Adverse events that start exactly N days and N + 1 days after the last dose."
    assert text.count(recipe) == 1
    probes.write_text(text.replace(recipe, recipe + " Planted."), encoding="ascii")
    assert changed(before, copy) == [UNIT]
    probes.write_text(text, encoding="ascii")
    defaults = houses.default_dir(copy) / "defaults.yaml"
    text = defaults.read_text(encoding="ascii")
    line = "  trt.start.source: {rule: first_ex_with_dose}\n"
    assert text.count(line) == 1
    defaults.write_text(text.replace(line, "  trt.start.source: {rule: first_ex}\n"),
                        encoding="ascii")
    assert changed(before, copy) == ["mod-treatment"]
    # A comment in the shared file is no change of any unit.
    defaults.write_text(text + "# a comment\n", encoding="ascii")
    assert changed(before, copy) == []
    defaults.write_text(text, encoding="ascii")
    # A term's text (review of read-2b, N2): the unit of its entry.
    index = catalog_dir(copy) / "catalog.yaml"
    text = index.read_text(encoding="ascii")
    term = "    text: the subjects of the safety analyses, as the entry defines them\n"
    assert text.count(term) == 1
    index.write_text(text.replace(term, term.replace("them", "them, planted")),
                     encoding="ascii")
    assert changed(before, copy) == ["mod-populations"]
    index.write_text(text, encoding="ascii")
    # A house template of one family: that family.
    layout = houses.default_dir(copy) / "layout" / "ae-soc-pt.yaml"
    layout.write_text(layout.read_text(encoding="ascii") + "# planted\n", encoding="ascii")
    assert changed(before, copy) == ["tfl-ae-soc-pt"]


def test_the_shared_components_change_alone(copy, before):
    core = copy / "skills" / "core-reader" / "SKILL.md"
    core.write_text(core.read_text(encoding="ascii") + "\nOne more step.\n", encoding="ascii")
    assert changed(before, copy) == [units.CORE]
    machine = copy / "src" / "specfirst" / "machine" / "canonical.py"
    machine.write_text(machine.read_text(encoding="ascii") + "# planted\n", encoding="ascii")
    assert changed(before, copy) == [units.CORE, units.MACHINE]


def test_the_caches_of_the_interpreter_are_no_part_of_a_hash(copy, before):
    cache = copy / "src" / "specfirst" / "machine" / "__pycache__"
    cache.mkdir()
    (cache / "canonical.cpython-312.pyc").write_bytes(b"\x00planted")
    (copy / "skills" / UNIT / "x.pyc").write_bytes(b"\x00planted")
    assert changed(before, copy) == []
    # Nor what a system, an editor or a merge leaves behind (review of read-2b, N3).
    for name in (".DS_Store", "Thumbs.db", "desktop.ini", "SKILL.md.orig", "SKILL.md~",
                 ".SKILL.md.swp"):
        (copy / "skills" / UNIT / name).write_bytes(b"planted")
    (copy / "skills" / UNIT / ".git").mkdir()
    (copy / "skills" / UNIT / ".git" / "HEAD").write_bytes(b"planted")
    (catalog_dir(copy) / "knowledge" / "._ae.teae.end.md").write_bytes(b"planted")
    assert changed(before, copy) == []
    (copy / "skills" / UNIT / "extra.md").write_text("a file of the skill\n", encoding="ascii")
    assert changed(before, copy) == [UNIT]


def test_the_code_a_unit_names_is_part_of_its_hash(copy, before):
    """`units.<unit>.code` of catalog.yaml (a later catalog version): a file or a folder."""
    index = catalog_dir(copy) / "catalog.yaml"
    raw = yaml.safe_load(index.read_text(encoding="ascii"))
    raw["units"][UNIT]["code"] = ["src/specfirst/machine/canonical.py", "skills/core-reader"]
    index.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="ascii")
    assert changed(before, copy) == [UNIT]
    with_code = all_hashes(copy)
    paths = [path for path, _ in units.manifest(copy, UNIT, *units.pair(copy))]
    assert "src/specfirst/machine/canonical.py" in paths
    assert "skills/core-reader/SKILL.md" in paths
    code = copy / "src" / "specfirst" / "machine" / "canonical.py"
    code.write_text(code.read_text(encoding="ascii") + "# planted\n", encoding="ascii")
    after = all_hashes(copy)
    assert sorted(name for name in after if after[name] != with_code[name]) == [
        units.MACHINE, UNIT]
    raw["units"][UNIT]["code"] = ["src/specfirst/no_such_file.py"]
    index.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="ascii")
    with pytest.raises(units.UnitError, match="no such file or folder"):
        all_hashes(copy)


def test_a_unit_the_catalog_lacks_has_no_hash(base):
    with pytest.raises(units.UnitError, match="has no unit 'mod-nothing'"):
        units.unit_hash(base, "mod-nothing")
    with pytest.raises(units.UnitError, match="a shared component is one of"):
        units.shared_hash(base, "reader")


# ---- current, and the pairing rule ---------------------------------------------------------


def record_of(root: Path, scope: tuple[str, ...] = (UNIT, "tfl-ae-summary"),
              selection: str = "docs", model: str = "claude-opus-5-5") -> dict:
    return {"record": 2, "run": "R-task-0", "arm": "R", "stage": "C", "condition": "notes",
            **units.hashes(root, scope),
            "inputs": {"set": selection.split("/")[0], "items": [], "selection": selection},
            "reader": {"model": model, "adapter": "claude-code"}}


def test_a_record_made_now_is_current(base):
    made = record_of(base)
    assert set(units.currency(base, made).values()) == {units.CURRENT}
    assert all(line.endswith(": current") for line in units.currency_lines(base, made))


def test_a_planted_record_with_a_stale_hash_is_not_current(copy):
    made = record_of(copy)
    note = catalog_dir(copy) / "knowledge" / f"{ENTRY}.md"
    note.write_text(note.read_text(encoding="ascii") + "A new note.\n", encoding="ascii")
    found = units.currency(copy, made)
    assert found == {UNIT: units.NOT_CURRENT, "tfl-ae-summary": units.CURRENT,
                     units.CORE: units.CURRENT, units.MACHINE: units.CURRENT}
    lines = units.currency_lines(copy, made)
    assert f"run R-task-0: {UNIT}: not current (older code)" in lines
    assert "run R-task-0: tfl-ae-summary: current" in lines
    # A hash edited by hand, and a record of version 1, which holds none.
    planted = {**made, "units": {**made["units"], "tfl-ae-summary": "0" * 64}}
    assert units.currency(copy, planted)["tfl-ae-summary"] == units.NOT_CURRENT
    old = {"record": 1, "run": "R-task-old"}
    assert units.currency_lines(copy, old) == [
        "run R-task-old: record version 1 holds no unit hash: not current"]
    assert units.main(copy, ["hash", UNIT]) == 0


def test_two_records_pair_only_on_equal_hashes_selection_and_model(copy):
    train, test = record_of(copy), record_of(copy)
    assert units.pairing(train, test, UNIT) == []
    assert units.pairing_line(train, test, UNIT) == f"unit {UNIT}: comparable"
    cases = {
        "input selection: docs against person/outputs,start":
            record_of(copy, selection="person/outputs,start"),
        "model: claude-opus-5-5 against claude-sonnet-5-5":
            record_of(copy, model="claude-sonnet-5-5"),
        "core: ": {**test, units.CORE: "1" * 64},
        "machine: ": {**test, units.MACHINE: "2" * 64},
        f"unit {UNIT}: ": {**test, "units": {**test["units"], UNIT: "3" * 64}},
        # Review of read-2b, H2: a stub records the default model; arms S and C none.
        "reader: claude-code against stub": {**test, "reader": {**test["reader"],
                                                                "adapter": "stub"}},
        "arm: R against S": {**test, "arm": "S"},
        "stage: C against T": {**test, "stage": "T"},
        "condition: notes against catalog": {**test, "condition": "catalog"},
        "reader: claude-code against api": {**test, "reader": {**test["reader"],
                                                               "adapter": "api"}},
    }
    for reason, other in cases.items():
        found = units.pairing(train, other, UNIT)
        assert len(found) == 1 and found[0].startswith(reason), (reason, found)
        assert units.pairing_line(train, other, UNIT).startswith(
            f"unit {UNIT}: not comparable: {reason}")
    # Another unit of the same two records still pairs when only UNIT changed.
    assert units.pairing(train, cases[f"unit {UNIT}: "], "tfl-ae-summary") == []
    # A record of version 1 and a unit outside the record's scope pair with nothing.
    assert units.pairing(train, {"record": 1}, UNIT) == [
        f"the second record holds no hash of the unit {UNIT} (record version 1)"]
    assert units.pairing(train, test, "mod-treatment")[0].startswith(
        "the first record holds no hash of the unit mod-treatment")
    # A record that names no adapter was read by the CLI: it pairs with one that does.
    unnamed = {**test, "reader": {"model": test["reader"]["model"]}}
    assert units.pairing(train, unnamed, UNIT) == []
    assert units.pairing(train, {**test, "reader": None}, UNIT)[0].startswith("model: ")
    # Two records that name no reader at all do not pair (review of read-2b, P2-N2).
    readerless = {key: value for key, value in test.items() if key != "reader"}
    assert units.pairing(readerless, dict(readerless), UNIT) == ["reader: None against None"]
    # Two records without a selection do not pair: nothing says what they were given.
    bare = {key: value for key, value in train.items() if key != "inputs"}
    assert units.pairing(bare, dict(bare), UNIT) == ["input selection: None against None"]
