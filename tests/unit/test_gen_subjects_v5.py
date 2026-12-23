"""The four layouts of open-default@5 and the generator's reference on a planned arm without
subjects (ADR-003, amendment under ADR-051, part catalog-5a; SME-132).

A study of catalog@5 has every subject of its last planned arm taken out of the data, so the
arm is a column of 0 in all four outputs (tfl.columns.arms: the columns are the planned arms).
The machine compiles, builds and draws them (`specfirst.machine.grid` reads the layout key
`subjects`), and the hand calculation of specfirst.gen.reference, written apart from the
layouts, must give the same tables, cell by cell: two programs that share no code of the rule.
`gen verify` holds a kit to the reference of the catalog its design names, never to that of
the default pair.

Planted (rule R5): the layouts without the key; a kit of catalog@5 held to version 4's
reference, and the other way round.
"""

from __future__ import annotations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import versions
from specfirst.gen import (
    decisions,
    display,
    gold,
    kits,
    reaches,
    reference,
    scopes,
    sdtm,
    study,
    verify,
)
from specfirst.gen import reference_demog as demog
from specfirst.gen import reference_socpt as socpt
from specfirst.gen import reference_vitals as vitals
from specfirst.machine import layout as layouts

FIFTH = ("catalog@5", "open-default@5")
MAKERS = {scopes.SLICE_OUTPUT: reference.table, "tfl-ae-soc-pt": socpt.table,
          "tfl-demographics": demog.table, "tfl-vitals-by-visit": vitals.table}
ALWAYS = {"rule": "one_decimal_always", "decimals": 1}
ZERO_BLANK = {"rule": "one_decimal_zero_blank", "decimals": 1}
EVERY = {"tfl.output.include": {"rule": "included"}, "tfl.columns.total": {"rule": "all_arms"}}
# Two vectors: the changes of each family. Together they take every cell of the four layouts
# that has two parts or more, and both forms of the table of vital signs.
VECTORS = {
    "percent_always": {
        scopes.SLICE_OUTPUT: {"tfl.percent.format": ALWAYS},
        "tfl-ae-soc-pt": {"tfl.percent.format": ALWAYS,
                          "tfl.ae.socpt.counts": {"rule": "subjects_and_events"}},
        "tfl-demographics": {"tfl.percent.format": ALWAYS,
                             "tfl.demog.stats": {"rule": "with_quartiles"},
                             "tfl.tests.include": {"rule": "none"}},
        "tfl-vitals-by-visit": {"tfl.vs.layout": {"rule": "side_by_side"}}},
    "zero_blank": {
        scopes.SLICE_OUTPUT: {"tfl.percent.format": ZERO_BLANK},
        "tfl-ae-soc-pt": {"tfl.percent.format": ZERO_BLANK,
                          "tfl.ae.socpt.counts": {"rule": "subjects"}},
        "tfl-demographics": {"tfl.percent.format": ZERO_BLANK,
                             "tfl.demog.stats": {"rule": "n_mean_sd_median_min_max"},
                             "tfl.tests.include": {"rule": "none"}},
        "tfl-vitals-by-visit": {"tfl.vs.layout": {"rule": "stacked"}}},
}


@pytest.fixture(scope="module")
def pair(root):
    return (catalogs.load(catalogs.default_dir(root, FIFTH[0])),
            houses.load(houses.default_dir(root, FIFTH[1])))


@pytest.fixture(scope="module")
def emptied(root, pair, tmp_path_factory):
    """The study: its design, its vector, its SDTM rows, the arms and a workbench on them."""
    catalog, house = pair
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(versions, "DEFAULT_CATALOG", FIFTH[0])
        patch.setattr(versions, "DEFAULT_HOUSE", FIFTH[1])
        seed = kits.kit_seed("gen-1b", 1)
        scenario = decisions.m1_scenario(0)
        design, _ = kits.sample_design(seed, study.catalog_label(catalog), kits.split_of(1),
                                       scenario, scopes.M1)
        vector = kits.draw_vector(catalog, house, design, seed, kits.split_of(1),
                                  scenario["values"])
        people, _ = study.simulate(design, catalog, seed, "twin", vector=vector)
    arms = gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT))
    tables = sdtm.build(design, people)
    gone = reference.arms_from(arms)[-1]
    left = {row["USUBJID"] for row in tables["DM"]
            if row.get("ARM") in gone.names or row.get("ACTARM") in gone.names}
    assert left, "the last arm has subjects to take out"
    tables = {name: [row for row in rows if row.get("USUBJID") not in left]
              for name, rows in tables.items()}
    kit = tmp_path_factory.mktemp("emptied-kit")
    study.write_dataset(kit / gold.PLACES["visible"][0], design, tables,
                        study.catalog_label(catalog), study.data_stamp(people))
    bench = gold.Workbench(root, catalog, house, kit, "visible",
                           tmp_path_factory.mktemp("emptied-scratch"), gold.M1_DATASETS)
    return design, vector, tables, arms, bench


@pytest.fixture(scope="module", params=list(VECTORS))
def shown(request, pair, emptied):
    """The four outputs of one vector: the vector and the build."""
    _, vector, _, arms, bench = emptied
    changed = dict(vector)
    for family, changes in VECTORS[request.param].items():
        for entry_id, value in {**EVERY, **changes}.items():
            assert (entry_id, family) in changed or entry_id not in pair[0].entries or \
                family not in pair[0].entries[entry_id].units, (entry_id, family)
            if (entry_id, family) in changed:
                changed[(entry_id, family)] = value
    return changed, bench.show(scopes.records_of(changed, pair[0]), arms)


def _grids(built) -> dict[str, dict]:
    return {family: built.grids[display.output_id(layout)]
            for family, layout in built.compiled.layouts.items()}


def _of_nobody(made: dict) -> set[str]:
    """The columns of a grid without subjects; side by side, both columns of the group."""
    labels = {column["id"]: (column.get("spanner"), column["label"])
              for column in made["columns"]}
    header = next(row for row in made["rows"] if row.get("section") == layouts.HEADER_SECTION)
    zero = {cell["column"] for cell in header["cells"] if cell["text"] == "(N=0)"}
    groups = {labels[column][0] for column in zero} - {None}
    return zero | {column for column, (spanner, _) in labels.items() if spanner in groups}


def test_the_four_layouts_name_the_subjects_of_a_column(pair, shown):
    _, built = shown
    assert set(built.compiled.layouts) == set(MAKERS)
    for family, data in built.compiled.layouts.items():
        assert data["subjects"] == "N", family
        assert layouts.problems(layouts.parse(data), built.event) == [], family


def test_a_column_without_subjects_shows_counts_alone_and_no_statistic(shown):
    vector, built = shown
    for family, made in _grids(built).items():
        nobody = _of_nobody(made)
        assert nobody, f"{family}: the arm is a column of 0"
        found = {cell["text"] for row in made["rows"] for cell in row["cells"]
                 if cell["column"] in nobody}
        events = vector.get(("tfl.ae.socpt.counts", family), {}).get("rule")
        wanted = {"(N=0)", "0 0" if events == "subjects_and_events" else "0"}
        assert found == wanted | ({""} if family in (
            "tfl-demographics", "tfl-vitals-by-visit") else set()), family


def test_the_grid_and_the_reference_agree_with_an_arm_without_subjects(emptied, shown):
    design, _, tables, arms, _ = emptied
    vector, built = shown
    for family, made in _grids(built).items():
        view = scopes.view(vector, family)
        # Through `gen verify`, which takes the version from the design.
        halves: list[str] = []
        assert verify.p2_output(family, tables, view, arms, made, design, halves) == [], family
        # The column without subjects holds no exact half: it is equal as it stands.
        assert not [text for text in halves if "'0'" in text or "''" in text]
        # Planted: version 4's reference, which shows the parts without a value ("0 ", " ()").
        old = verify.reference_view(MAKERS[family](tables, view, reference.arms_from(arms), 4))
        new = verify.reference_view(MAKERS[family](tables, view, reference.arms_from(arms), 5))
        assert (old != new) is (family in _changed(vector)), family


def _changed(vector) -> set[str]:
    """The families whose column without subjects reads otherwise under version 4."""
    always = {family for family in MAKERS
              if vector.get(("tfl.percent.format", family), {}).get("rule")
              == "one_decimal_always"}
    return always | {"tfl-demographics", "tfl-vitals-by-visit"}


def test_planted_a_layout_without_the_key_is_not_the_reference(emptied, shown):
    design, _, tables, arms, _ = emptied
    vector, built = shown
    by_id = {row["id"]: row for row in built.rows}
    for family, data in built.compiled.layouts.items():
        without = {key: value for key, value in data.items() if key != "subjects"}
        event = built.event_of(display.output_id(data))
        made = display.build(event, without, by_id, built.decimals)
        found = verify.p2_output(family, tables, scopes.view(vector, family), arms, made, design)
        assert bool(found) is (family in _changed(vector)), family


def test_verify_takes_the_version_from_the_design(emptied, shown):
    """Planted: the same grids under a design that names catalog@4."""
    design, _, tables, arms, _ = emptied
    vector, built = shown
    four = {**design, "catalog": "specfirst-m1 4"}
    for family, made in _grids(built).items():
        found = verify.p2_output(family, tables, scopes.view(vector, family), arms, made, four)
        assert bool(found) is (family in _changed(vector)), family
    # The slice's P2 takes the version as it is given; None is the default pair's.
    view = scopes.view(vector, scopes.SLICE_OUTPUT)
    made = _grids(built)[scopes.SLICE_OUTPUT]
    assert verify.p2(tables, view, arms, made, 5) == []
    for version in (4, None):
        assert bool(verify.p2(tables, view, arms, made, version)) is (
            scopes.SLICE_OUTPUT in _changed(vector))


def test_the_bounds_of_fisher_take_the_claims_of_the_catalog_of_the_design(
        pair, emptied, monkeypatch):
    """`kits.fisher_variants` asks which decisions the demographics table claims by the rows
    of the catalog the design names (review of catalog-5a, F2)."""
    design, vector, _, _, _ = emptied
    asked: set[int] = set()

    def claimed(family, entry_id, view, parameters, version):
        asked.add(version)
        return False

    monkeypatch.setattr(reaches, "claimed", claimed)
    assert kits.fisher_variants(pair[0], design, "planted", vector) is None
    assert asked == {5}
