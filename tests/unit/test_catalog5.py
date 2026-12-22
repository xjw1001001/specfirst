"""Version 5 (catalog@5, open-default@5), a draft of part catalog-5a (ADR-051, decision 3).

Each change from version 4 is held here against version 4, so a case fails on a copy of
version 4 (rule R5):

a. i36.plain-phrasing-dm: the phrasings 'plain' of pop.adsl.subjects/all_dm and
   exclude_screen_failures name DM, as their statements do, and no other phrasing changes;
   no phrasing of version 5 then fails the slot check of the natural form but those of
   catalog@3 that mean the same (tests/unit/test_gen_families.py).
b. i36.randomized-undisposed-probe: the third probe of pop.adsl.subjects,
   randomized_without_disposition_or_dose, and no other probe changes. Its subject is S10
   of the tiny study (tests/unit/test_catalog4_on_tiny.py, which holds its pairs).
d. i60.visit-unsched-case: the house's ADVS reads a visit unscheduled when its name holds
   UNSCHED, Unsched or unsched (SME-134), in both matches: the flag _SCHED of the layer for
   an SDTM without VISITDY, and the match behind `_VISITDY IS NOT NULL` in the parent spec.

The four records are accepted for version 5 and name ADR-051; migration.yaml of catalog@5
has no line (a phrasing and a probe are no meaning) and names both changes in its comment;
the change log of the house opens with open-default@5. Change c, the layout key `subjects`
(ADR-003, amendment under ADR-051), is in tests/unit/test_layout_subjects.py, the four
layouts and the generator's reference of them in tests/unit/test_gen_subjects_v5.py and
tests/unit/test_gen_reference_v5.py.
"""

from __future__ import annotations

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst.compile import backlog, checks, migration, tiny
from specfirst.compile import catalog as catalogs
from specfirst.compile import gate as std1
from specfirst.compile import house as house_module
from specfirst.compile.catalog import read_yaml
from specfirst.compile.compiler import compile_decisions, relative_reference
from specfirst.gen import natural_families as families

FIFTH = ("catalog@5", "open-default@5")
FOURTH = ("catalog@4", "open-default@4")
ENTRY = "pop.adsl.subjects"
PLAIN = {
    "all_dm": "ADSL has one record for each subject in DM, screen failures included.",
    "exclude_screen_failures": "ADSL has one record for each subject in DM who is not a "
                               "screen failure.",
}
PROBE = "randomized_without_disposition_or_dose"
RECIPE = ("A subject in DM who is randomized and has no exposure record and no disposition "
          "event of the study (randomized at the data cut, not yet dosed).")
PAIRS = [["all_dm", "disposition_or_dosed"],
         ["exclude_screen_failures", "disposition_or_dosed"],
         ["disposition_or_dosed", "randomized_or_dosed"]]
# The phrasings of catalog@3 that the slot check refuses although they mean the same (as
# tests/unit/test_gen_families.py lists them); catalog@4's two of pop.adsl.subjects are gone.
KNOWN_FAILING_PHRASINGS = {
    ("demo.age.groups", "lt65_65to80_gt80", "formal"),
    ("demo.age.groups", "lt65_65to80_gt80", "brief"),
    ("demo.age.groups", "lt65_ge65", "brief"),
    ("demo.age.groups", "stated_cuts", "plain"),
    ("demo.age.groups", "stated_cuts", "formal"),
    ("demo.age.groups", "stated_cuts", "brief"),
    ("tfl.decimals.rule", "stated_decimals", "formal"),
    ("tfl.decimals.rule", "stated_decimals", "brief"),
}
RECORDS = {"i36.plain-phrasing-dm": "catalog@5", "i36.randomized-undisposed-probe": "catalog@5",
           "i42.empty-column-cell": "open-default@5", "i60.visit-unsched-case": "open-default@5"}


@pytest.fixture(scope="module")
def pairs(root):
    return {label: house_module.load_pair(root, *pair) for label, pair in (
        ("5", FIFTH), ("4", FOURTH))}


def _phrasings(catalog) -> dict[str, dict]:
    return {entry.id: catalog.read_yaml(entry.phrasings) for entry in catalog.entries.values()}


# ---- a. the phrasings 'plain' that name DM ----------------------------------------------


def test_the_two_phrasings_plain_name_dm_and_nothing_else_changes(pairs):
    new, old = _phrasings(pairs["5"][0]), _phrasings(pairs["4"][0])
    assert set(new) == set(old)
    for alternative, text in PLAIN.items():
        assert new[ENTRY]["alternatives"][alternative]["plain"] == text
        assert old[ENTRY]["alternatives"][alternative]["plain"] != text
        old[ENTRY]["alternatives"][alternative]["plain"] = text
    assert new == old


def test_no_phrasing_of_version_5_fails_the_slot_check_but_those_of_catalog_3(pairs):
    failing = {}
    for label in ("5", "4"):
        catalog = pairs[label][0]
        found = set()
        for template in families.templates(catalog):
            phrasings = catalog.read_yaml(
                catalog.entries[template.entry].phrasings)["alternatives"]
            for name, text in phrasings[template.alternative].items():
                if families.rewrite_problems(catalog, template, text):
                    found.add((template.entry, template.alternative, name))
        failing[label] = found
    assert failing["5"] == KNOWN_FAILING_PHRASINGS
    assert failing["4"] - failing["5"] == {(ENTRY, "all_dm", "plain"),
                                           (ENTRY, "exclude_screen_failures", "plain")}


# ---- b. the third probe of the subjects of ADSL -----------------------------------------


def test_the_third_probe_of_the_subjects_of_adsl_and_nothing_else_changes(pairs):
    new, old = pairs["5"][0].probes, pairs["4"][0].probes
    assert set(new) - set(old) == {PROBE} and set(old) <= set(new)
    assert {name: new[name] for name in old} == old
    recipe = new[PROBE]
    assert recipe["kind"] == "record"
    assert recipe["domains"] == ["DM", "DS", "EX"]
    assert " ".join(recipe["recipe"].split()).startswith(RECIPE)
    assert recipe["separates"] == {ENTRY: PAIRS}
    # It stands after the other two probes of the entry, in the order of the file.
    order = list(new)
    assert order.index(PROBE) == order.index("subject_without_disposition_or_dose") + 1


def test_every_pair_of_the_subjects_of_adsl_is_separated_by_a_probe_of_version_5(pairs):
    pairs_of = {tuple(sorted(pair)) for recipe in pairs["5"][0].probes.values()
                for pair in (recipe.get("separates") or {}).get(ENTRY) or []}
    rules = [alternative.id for alternative in pairs["5"][0].entries[ENTRY].alternatives]
    assert pairs_of == {tuple(sorted((one, two))) for n, one in enumerate(rules)
                        for two in rules[n + 1:]}


# ---- d. an unscheduled visit not written in capitals ------------------------------------


def _advs(pairs, tmp_path_factory, tag: str, names: dict[tuple[str, int], str],
          without_visitdy: bool) -> dict[str, dict]:
    """ADVS of the base vector of each version on the tiny study with the visits `names`
    ((USUBJID, VSSEQ) -> VISIT) renamed, with or without VSVISITDY: rows by (USUBJID,
    PARAMCD, VSSEQ, DTYPE)."""
    built = {}
    for label, (catalog, house) in pairs.items():
        folder = tmp_path_factory.mktemp(f"advs{tag}{label}")
        tables = tiny.tables()
        rows = tables["vs"].to_pylist()
        for row in rows:
            row["VISIT"] = names.get((row["USUBJID"], row["VSSEQ"]), row["VISIT"])
        tables["vs"] = pa.Table.from_pylist(rows, schema=tables["vs"].schema)
        if without_visitdy:
            tables["vs"] = tables["vs"].drop_columns(["VISITDY"])
        (folder / "sdtm").mkdir()
        for domain, table in tables.items():
            pq.write_table(table, folder / "sdtm" / f"{domain}.parquet")
        compiled = compile_decisions(
            catalog, house, checks.base_vector(catalog, house),
            relative_reference(house.directory, folder / "spec" / "adam"),
            sdtm_dir="../../sdtm", adam_dir="../../adam",
            sdtm={stem: table.column_names for stem, table in tables.items()},
            allow_proposed=True)
        assert ("advs-without-visitdy.yaml" in compiled.files["adam/advs.yaml"]) \
            is without_visitdy
        compiled.write(folder / "spec")
        (folder / "adam").mkdir()
        for dataset in compiled.datasets:
            assert checks.yamaa_run(folder / "spec" / "adam" / f"{dataset.lower()}.yaml") == []
        advs = pq.read_table(folder / "adam" / "advs.parquet").to_pylist()
        built[label] = {(r["USUBJID"], r["PARAMCD"], r["VSSEQ"], r["DTYPE"]): r for r in advs}
    return built


@pytest.fixture(scope="module")
def advs_without_visitdy(pairs, tmp_path_factory):
    """The tiny study without VISITDY, S1's visits UNSCHEDULED 3.1 and 3.2 (VSSEQ 5 and 11)
    written in two other spellings, and S2's first visit in a fourth."""
    return _advs(pairs, tmp_path_factory, "without", {
        ("S1", 5): "Unscheduled 3.1", ("S1", 11): "unscheduled 3.2",
        ("S2", 1): "UnScheduled 1.1"}, True)


@pytest.fixture(scope="module")
def advs_with_visitdy(pairs, tmp_path_factory):
    """The tiny study with VISITDY, S1's visits WEEK 2 and WEEK 4 (VSSEQ 4 and 6, each with
    a planned study day) named Unscheduled 1 and unscheduled 2: the match of the parent spec
    behind `_VISITDY IS NOT NULL`."""
    return _advs(pairs, tmp_path_factory, "with", {
        ("S1", 4): "Unscheduled 1", ("S1", 6): "unscheduled 2"}, False)


def test_a_visit_named_unsched_in_three_spellings_is_unscheduled(advs_without_visitdy):
    new, old = advs_without_visitdy["5"], advs_without_visitdy["4"]
    for seq in (5, 11):   # Unscheduled 3.1, unscheduled 3.2
        assert new[("S1", "SYSBP", seq, None)]["AVISIT"] is None
        assert old[("S1", "SYSBP", seq, None)]["AVISIT"] is not None
    # A scheduled visit is one in both versions.
    assert new[("S1", "SYSBP", 4, None)]["AVISIT"] == old[("S1", "SYSBP", 4, None)]["AVISIT"]
    assert new[("S1", "SYSBP", 4, None)]["AVISIT"] == "WEEK 2"
    # A name in a fourth spelling stays scheduled (the known gap of SME-134: yamaa has no
    # UPPER or LOWER in an expression).
    assert (new[("S2", "SYSBP", 1, None)]["AVISIT"]
            == old[("S2", "SYSBP", 1, None)]["AVISIT"])


def test_with_visitdy_a_visit_named_unsched_in_three_spellings_is_unscheduled(
        advs_with_visitdy):
    new, old = advs_with_visitdy["5"], advs_with_visitdy["4"]
    for seq in (4, 6):    # Unscheduled 1, unscheduled 2: each with a planned study day
        assert new[("S1", "SYSBP", seq, None)]["AVISIT"] is None
        assert old[("S1", "SYSBP", seq, None)]["AVISIT"] is not None
    # Another visit of S1 is scheduled in both versions.
    assert new[("S1", "SYSBP", 7, None)]["AVISIT"] == old[("S1", "SYSBP", 7, None)]["AVISIT"]
    assert new[("S1", "SYSBP", 7, None)]["AVISIT"] == "WEEK 6"


@pytest.mark.parametrize("name, where", [
    ("advs-without-visitdy.yaml", "VISIT IS NULL OR "),
    ("advs.yaml", "_VISITDY IS NOT NULL AND (VISIT IS NULL OR "),
])
def test_both_matches_of_advs_read_the_three_spellings(pairs, name, where):
    for label, spellings in (("5", ("UNSCHED", "Unsched", "unsched")), ("4", ("UNSCHED",))):
        spec = read_yaml(pairs[label][1].directory / "adam" / name)
        sched = next(column for column in spec["columns"] if column["name"] == "_SCHED")
        condition = sched["derivation"]["flag"]["condition"]
        assert condition.startswith(where)
        assert [word for word in ("UNSCHED", "Unsched", "unsched")
                if f"'%{word}%'" in condition] == list(spellings)


# ---- the records, the migration file and the change log ---------------------------------


def test_the_four_records_are_accepted_for_version_5_and_name_adr_051(root):
    records = backlog.load(root)
    by_id = {record["id"]: record for record in records}
    for record_id, version in RECORDS.items():
        record = by_id[record_id]
        assert (record["status"], record["version"], record["adr"]) == (
            "accepted", version, "ADR-051"), record_id
    assert {"i36.plain-phrasing-dm", "i36.randomized-undisposed-probe"} <= backlog.accepted_for(
        records, "catalog@5")
    assert {"i42.empty-column-cell", "i60.visit-unsched-case"} <= backlog.accepted_for(
        records, "open-default@5")
    assert backlog.problems(root) == []


def test_the_migration_of_catalog_5_has_no_line_and_names_both_changes(root):
    new = catalogs.load(catalogs.default_dir(root, FIFTH[0]))
    raw = migration.read(new)
    assert (raw["from"], raw["to"], raw["changes"]) == ("catalog@4", "catalog@5", [])
    text = (new.directory / migration.FILE).read_text(encoding="ascii")
    comment = " ".join(line.lstrip("# ") for line in text.splitlines() if line.startswith("#"))
    for named in ("i36.plain-phrasing-dm", "i36.randomized-undisposed-probe", PROBE):
        assert named in comment
    lines: list[str] = []
    assert std1.migration_check(root, lines.append, FIFTH, FOURTH[0]), lines


def test_the_change_log_of_the_house_opens_with_version_5(pairs):
    house = pairs["5"][1]
    first = read_yaml(house.directory / "house.yaml")["change_log"][0]
    assert first["version"] == "open-default@5"
    text = " ".join(str(first["text"]).split())
    assert text.startswith("ADR-051: for catalog@5; built by catalog-5a;")
    for named in ("i42.empty-column-cell", "i60.visit-unsched-case", "migration.yaml of catalog@5"):
        assert named in text
