"""Planted defects for three checks of std-2c1 that had none (rule R5; review of std-2c1,
F4).

- The gate check "house standard" (`checks._without_problems`): a layer of the house for a
  variable the SDTM lacks names a variable of an SDTM input of its dataset, exists, writes
  columns only, and only columns that the parent spec defines.
- The compiler: a fragment's input alias that the house reads from another file, or that
  is an ADaM dataset (`compile_decisions`, the inputs of a fragment).
- The compiler: a layer of the house that writes a column the parent spec does not define,
  when the compile knows the SDTM lacks the variable.

Each plant is made in a copy of standard/ (catalog@3 and open-default@3 are frozen; a
frozen folder is never changed in place).
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from specfirst.compile import checks, tiny
from specfirst.compile import house as houses
from specfirst.compile.compiler import CompileError, compile_decisions

PAIR = ("catalog@3", "open-default@3")
LAYER = "adam/advs-without-visitdy.yaml"
SCALES = ["ALZHEIMER'S DISEASE ASSESSMENT SCALE"]


@pytest.fixture(scope="module")
def clean(root, tmp_path_factory) -> Path:
    base = tmp_path_factory.mktemp("catalog3") / "root"
    shutil.copytree(root / "standard", base / "standard")
    (base / "third_party").mkdir()
    shutil.copy(root / "third_party" / "sources.yaml", base / "third_party" / "sources.yaml")
    return base


@pytest.fixture
def work(clean, tmp_path) -> Path:
    copy = tmp_path / "root"
    shutil.copytree(clean, copy)
    return copy


def house_dir(work: Path) -> Path:
    return work / "standard" / "houses" / "open-default@3"


def change(path: Path, plant) -> None:
    data = yaml.safe_load(path.read_text(encoding="ascii"))
    plant(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False, width=10_000), encoding="ascii",
                    newline="\n")


def house_problems(work: Path) -> list[str]:
    catalog, house = houses.load_pair(work, *PAIR)
    return checks.house_problems(catalog, house, work)


def advs(plant):
    return lambda data: plant(data["adam"]["ADVS"])


def test_the_clean_copy_passes(work):
    assert house_problems(work) == []


@pytest.mark.parametrize("plant, words", [
    (advs(lambda d: d.__setitem__("without", {"VSX.VISITDY": LAYER})),
     "ADVS: without names 'VSX.VISITDY', not a variable of an SDTM input of the dataset"),
    (advs(lambda d: d.__setitem__("without", {"ADSL.VISITDY": LAYER})),
     "ADVS: without names 'ADSL.VISITDY', not a variable of an SDTM input of the dataset"),
    (advs(lambda d: d.__setitem__("without", {"VS.VISITDY": "adam/nowhere.yaml"})),
     "ADVS: the layer adam/nowhere.yaml is missing"),
])
def test_a_without_entry_that_names_no_input_or_no_layer(work, plant, words):
    change(house_dir(work) / "house.yaml", plant)
    assert words in "\n".join(house_problems(work))


def test_a_layer_that_writes_more_than_columns(work):
    change(house_dir(work) / LAYER, lambda d: d.__setitem__("intermediates", []))
    assert ("house: ADVS: the layer adam/advs-without-visitdy.yaml may write columns only, "
            "not ['intermediates']") in house_problems(work)


def unknown_column(data: dict) -> None:
    data["columns"].append({"name": "XVISDY", "type": "float", "label": "A plant",
                            "derivation": "NULL"})


def test_a_layer_that_writes_a_column_the_parent_lacks(work):
    change(house_dir(work) / LAYER, unknown_column)
    assert ("house: ADVS: the layer adam/advs-without-visitdy.yaml writes XVISDY, which the "
            "parent spec does not define") in house_problems(work)


def compiled(work: Path, decisions: dict | None = None, sdtm: dict | None = None):
    catalog, house = houses.load_pair(work, *PAIR)
    records = [{**record, "value": decisions[record["id"]]}
               if record["id"] in (decisions or {}) else record
               for record in checks.base_vector(catalog, house)]
    return compile_decisions(catalog, house, records, "../house", sdtm=sdtm)


# The columns of the tiny study's SDTM, without VS.VISITDY: the compile includes the
# house's layer for it.
SDTM = {stem: [name for name in table.column_names if (stem, name) != ("vs", "VISITDY")]
        for stem, table in tiny.tables().items()}
EFFICACY = {"pop.efficacy.rule": {"rule": "post_baseline_records_of_scales",
                                  "scales": SCALES}}


def test_the_compiles_of_the_clean_copy_pass(work):
    compiled(work, EFFICACY)
    compiled(work, sdtm=SDTM)


def test_a_fragment_that_reads_an_input_from_another_file(work):
    change(house_dir(work) / "house.yaml",
           lambda data: data["adam"]["ADSL"]["inputs"].__setitem__("QS", "qsx"))
    with pytest.raises(CompileError, match="ADSL: pop.efficacy.rule reads QS from 'qs', "
                                           "which the house reads from 'qsx'"):
        compiled(work, EFFICACY)


def test_a_fragment_whose_input_is_an_adam_dataset(work):
    template = work / "standard" / "catalog@3" / "templates" / "pop.efficacy.rule.yaml"
    text = template.read_text(encoding="ascii")
    assert text.count("inputs: {QS: qs}") == 1
    template.write_text(text.replace("inputs: {QS: qs}", "inputs: {ADAE: qs}"),
                        encoding="ascii", newline="\n")
    with pytest.raises(CompileError, match="ADSL: pop.efficacy.rule reads ADAE from 'qs'"):
        compiled(work, EFFICACY)


def test_a_layer_of_the_compile_that_writes_a_column_the_parent_lacks(work):
    change(house_dir(work) / LAYER, unknown_column)
    with pytest.raises(CompileError, match="ADVS: the layer of the house without VS.VISITDY "
                                           "writes XVISDY, which the parent spec does not "
                                           "define"):
        compiled(work, sdtm=SDTM)
