"""The coverage of the gate gen-2c over the matrices of its kits (ADR-048 decision 9), on
matrices made by hand: a decision that some kit reads and no kit separates is a hole, so
is a pair separated in no kit (planted, rule R5); a decision no kit reads is listed."""

from __future__ import annotations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.gates import GATES
from specfirst.gen import gate2c, kits
from specfirst.machine.canonical import write_json


@pytest.fixture
def designs_of_catalog_4(monkeypatch):
    """The coverage reads the catalog each kit names in its design (catalog-5a: the rows of
    REACHES_M1 are keyed by it); here every kit names catalog@4."""
    monkeypatch.setattr(gate2c.designs, "load", lambda path: {"catalog": "specfirst-m1 4"})


def _item(entry_id, unit, read, separated, first="subjects", second="subjects_and_events"):
    return {"id": entry_id, "unit": unit, "read": read, "outputs": [],
            "applicable": read, "identifiable": "separated" if separated else "unseparated",
            "reason": "", "gold": first,
            "pairs": [{"first": first, "second": second, "gold": True, "separated": separated,
                       "claimed": read, "refused": [], "outputs": {}}]}


def _write(folder, matrices):
    for number, items in enumerate(matrices, 1):
        write_json(gate2c.kit_folder(folder, number) / kits.IDENTIFIABILITY,
                   {"data": "twin", "outputs": [], "summary": {}, "decisions": items})


def test_a_decision_read_and_separated_somewhere_has_no_hole(root, tmp_path, designs_of_catalog_4):
    catalog = catalogs.load(catalogs.default_dir(root))
    _write(tmp_path, [[_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", True, False)],
                      [_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", True, True)]])
    lines, holes = gate2c.coverage(catalog, tmp_path, 2)
    assert holes == []
    assert any(line.startswith("tfl.ae.socpt.counts@tfl-ae-soc-pt") and "2" in line
               for line in lines)


def test_a_decision_read_and_separated_nowhere_is_a_hole(root, tmp_path, designs_of_catalog_4):
    catalog = catalogs.load(catalogs.default_dir(root))
    _write(tmp_path, [[_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", True, False)],
                      [_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", False, False)]])
    _, holes = gate2c.coverage(catalog, tmp_path, 2)
    assert holes[0].startswith("tfl.ae.socpt.counts@tfl-ae-soc-pt: read in kits [1]")
    assert any("separated in no kit" in hole for hole in holes[1:])


def test_a_decision_no_kit_reads_is_listed_and_no_hole(root, tmp_path, designs_of_catalog_4):
    catalog = catalogs.load(catalogs.default_dir(root))
    _write(tmp_path, [[_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", False, False)]])
    lines, holes = gate2c.coverage(catalog, tmp_path, 1)
    assert holes == []
    assert "tfl.ae.socpt.counts@tfl-ae-soc-pt" in lines[-1]


def test_the_gate_has_the_checks_of_gen_2a_on_kits_of_m1():
    names = [check.name for check in GATES["gen-2c"]]
    assert names[0] == "environment"
    assert names.index("kits") < names.index("separation") < names.index("engines") \
        < names.index("splits")
    assert gate2c.SEED == "gen-2c" and gate2c.COUNT == 10
    assert set(gate2c.NEW_FAMILIES) == {"tfl-demographics", "tfl-ae-soc-pt",
                                        "tfl-vitals-by-visit"}


def test_the_plant_of_the_coverage_of_p4_needs_a_check_that_sees_it(tmp_path, monkeypatch):
    """Base, 2026-12-11: the gate plants a matrix of P4 with no decision and one without a
    decision an output reads. On a kit whose matrix covers its decisions the plant holds;
    with a coverage check that sees nothing it fails (rule R5)."""
    from specfirst.gen import gold, verify
    from specfirst.machine.canonical import write_jsonl

    kit_dir = gate2c.kit_folder(tmp_path, 1)
    items = [_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", True, True),
             _item("tfl.ae.socpt.sort", "tfl-ae-soc-pt", False, False)]
    write_json(kit_dir / kits.IDENTIFIABILITY,
               {"data": "twin", "outputs": [], "summary": {"decisions": 2}, "decisions": items})
    write_jsonl(kit_dir / gold.DECISIONS,
                [{"id": item["id"], "unit": item["unit"], "value": {"rule": "subjects"}}
                 for item in items])
    said: list[str] = []
    assert gate2c.planted_coverage(said.append, kit_dir)
    assert [line.split(":")[0] for line in said] == [
        "planted defect", "planted defect"]
    assert "checked no decision" in said[0] and "tfl.ae.socpt.counts@tfl-ae-soc-pt" in said[1]
    monkeypatch.setattr(verify, "p4_coverage", lambda matrix, records, read: [])
    said.clear()
    assert not gate2c.planted_coverage(said.append, kit_dir)
    assert said and "was not seen" in said[0]


def test_the_plant_of_an_unused_adam_column_copies_what_p3_of_a_whole_kit_opens(
        tmp_path, monkeypatch):
    """The plant of P3 adds a column nothing uses to ADSL in a copy of the twin. P3 of a
    whole kit resolves the kit's project (conformance.through_of), so the copy holds the
    specs too: without them the check stopped with a RunnerError before it saw the plant
    (the clean-clone gate gen-2c on 0715a89)."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    from specfirst.gen import gold, verify
    from specfirst.machine import runner
    from specfirst.machine.canonical import write_jsonl

    kit_dir = gate2c.kit_folder(tmp_path, 1)
    sdtm_dir, place = gold.PLACES["twin"]
    (kit_dir / place / gold.ADAM).mkdir(parents=True)
    pq.write_table(pa.table({"USUBJID": ["S1", "S2"]}),
                   kit_dir / place / gold.ADAM / "adsl.parquet")
    (kit_dir / sdtm_dir).mkdir(parents=True)
    pq.write_table(pa.table({"USUBJID": ["S1", "S2"]}), kit_dir / sdtm_dir / "dm.parquet")
    (kit_dir / gold.PROJECT).parent.mkdir(parents=True)
    (kit_dir / gold.PROJECT).write_text("project: kit\n", encoding="ascii")
    write_jsonl(kit_dir / gold.DECISIONS, [])

    def p3(root, copy_of, which, records, catalog, whole=False):
        assert whole and which == "twin"
        if not (copy_of / gold.PROJECT).is_file():
            raise runner.RunnerError(f"the project file {gold.PROJECT} is not in the kit")
        names = pq.read_schema(copy_of / place / gold.ADAM / "adsl.parquet").names
        return [], [f"adam:ADSL.{name}: an ADaM column in the layer conformance"
                    for name in names if name != "USUBJID"]

    monkeypatch.setattr(gate2c.gate2, "planted_p3", lambda *args: True)
    monkeypatch.setattr(verify, "p3", p3)
    said: list[str] = []
    assert gate2c.planted_p3(tmp_path, said.append, kit_dir, None)
    assert said == ["planted defect: an ADaM column that nothing uses: adam:ADSL.XORPHAN: an "
                    "ADaM column in the layer conformance"]
    monkeypatch.setattr(verify, "p3", lambda *args, **options: ([], []))
    said.clear()
    assert not gate2c.planted_p3(tmp_path, said.append, kit_dir, None)
    assert said and "did not see an ADaM column that nothing uses" in said[0]


def test_the_build_without_a_family_keeps_each_probe_chosen_and_plants_none_of_it(
        root, monkeypatch):
    """The planted build `without:<family>` (kits.plant_without): each recipe of the
    family's module, its late parts too, keeps its name and plants nothing. probes.chosen
    still picks every probe of the design, as on the generator's own build: an emptied table
    raised KeyError there, at the first probe of the family, so the plant never reached the
    check that must refuse the kit (the clean-clone gate gen-2c on 9c34807)."""
    from specfirst.gen import (
        decisions,
        plant_demog,
        plant_socpt,
        plant_vitals,
        probes,
        scopes,
        study,
    )
    from specfirst.gen.rng import Stream

    catalog = catalogs.load(catalogs.default_dir(root))
    seed = kits.kit_seed(gate2c.SEED, gate2c.PLANTED)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog),
                                   kits.split_of(gate2c.PLANTED),
                                   decisions.m1_scenario(gate2c.PLANTED - 1), scopes.M1)
    units = scopes.units_of(catalog, scopes.M1)
    picked = probes.chosen(catalog, design, Stream(seed, "probes"), 1.0, units)
    modules = {"tfl-demographics": plant_demog, "tfl-ae-soc-pt": plant_socpt,
               "tfl-vitals-by-visit": plant_vitals}
    assert sorted(modules) == sorted(gate2c.NEW_FAMILIES)
    for family, module in modules.items():
        for name in ("RECIPES", "LATE"):
            if hasattr(module, name):
                monkeypatch.setattr(module, name, getattr(module, name))
        own = [*module.RECIPES, *getattr(module, "LATE", {})]
        assert {probe.split("@")[0] for probe in own} & set(picked), family
        kits.plant_without(family)
        recipes = probes.all_recipes()
        assert [probe for probe in own if recipes.get(probe) is not kits._plants_nothing] == []
        assert [probe for probe in recipes if probe.endswith(f"@{family}")
                and recipes[probe] is not kits._plants_nothing] == []
        assert probes.chosen(catalog, design, Stream(seed, "probes"), 1.0, units) == picked


def test_a_twin_without_the_probes_of_a_family_fails_the_check_of_gen_1b(root, monkeypatch):
    """ADR-048 decision 9: a twin that lacks the probes of a new family is not written. On
    the twin of the planted kit the other data separate every pair of the organ class and
    term table without its probes (the clean-clone gate gen-2c, lesson 230), so the writer
    holds the twin to the check of the probes of gen-1b too: the honest twin passes it, and
    the twin of each family's plant fails it, and the decisions it names are of that family
    and of the modules alone (planted, rule R5)."""
    from specfirst.compile import house as houses
    from specfirst.gen import (
        decisions,
        plant_demog,
        plant_socpt,
        plant_vitals,
        scopes,
        sdtm,
        study,
    )

    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    seed = kits.kit_seed(gate2c.SEED, gate2c.PLANTED)
    split = kits.split_of(gate2c.PLANTED)
    scenario = decisions.m1_scenario(gate2c.PLANTED - 1)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), split, scenario,
                                   scopes.M1)
    vector = kits.draw_vector(catalog, house, design, seed, split, scenario["values"])
    units = scopes.units_of(catalog, scopes.M1)

    def twin():
        people, log = study.simulate(design, catalog, seed, "twin", vector=vector)
        return kits.twin_coverage(catalog, design, log, sdtm.build(design, people), units)

    assert twin() == ([], [])
    modules = {"tfl-demographics": plant_demog, "tfl-ae-soc-pt": plant_socpt,
               "tfl-vitals-by-visit": plant_vitals}
    for family, module in modules.items():
        for name in ("RECIPES", "LATE"):
            if hasattr(module, name):
                monkeypatch.setattr(module, name, dict(getattr(module, name)))
        kits.plant_without(family)
        missing, named = twin()
        tables = {name.split("@")[1] for name in named if scopes.is_family(name.split("@")[1])}
        assert missing and tables == {family}, (family, missing[:3], named)
        assert {name.split("@")[1] for name in named} <= set(units), named
        assert any("the twin does not carry it" in problem for problem in missing), family
        monkeypatch.undo()
