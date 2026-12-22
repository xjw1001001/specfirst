"""A yamaa project of our own in a kit (ADR-044, decision 5).

kit.yaml may name `build.own_project`: a project of our own, gold/adam/project.yaml,
and the specification files of our own it runs, under gold/adam/. The build runs it after
the kit's pinned project; its specifications read the kit's SDTM and the datasets the first
project built, by file name. Its datasets join the build's ADaM folder and the graph; no
dataset of the first project is changed or replaced. A dataset of our own has no reference
ADaM: P2 lists it as "no reference" and compares nothing for it.
"""

from __future__ import annotations

import json

import pytest
import toy_kit
from test_kit import manifest

from specfirst import kit as kits
from specfirst.machine import build, runner

OWN = {"project": "gold/adam/project.yaml", "specs": ["gold/adam/adown.yaml"]}


def with_own(own, **build_changes) -> dict:
    return manifest(build={**manifest()["build"], "own_project": own, **build_changes})


# The manifest.

def test_a_kit_may_name_a_project_of_its_own():
    kit = kits.parse_kit(with_own(OWN))
    assert kit.own_project == kits.OwnProject("gold/adam/project.yaml",
                                              ("gold/adam/adown.yaml",))
    assert {"gold/adam/project.yaml", "gold/adam/adown.yaml"} <= set(kit.own_files())
    plain = kits.parse_kit(manifest())
    assert plain.own_project is None
    assert not any(name.startswith("gold/adam/") for name in plain.own_files())


@pytest.mark.parametrize("own", [
    "gold/adam/project.yaml",                                         # not a mapping
    {"project": "gold/adam/project.yaml"},                            # no specs
    {"project": "gold/adam/project.yaml", "specs": []},
    {"project": "gold/own/project.yaml", "specs": ["gold/own/a.yaml"]},  # not gold/adam/
    {"project": "gold/adam/project.yaml", "specs": ["gold/other/a.yaml"]},
    {"project": "gold/adam/project.yaml", "specs": ["gold/adam/a.yaml", "gold/adam/a.yaml"]},
    {"project": "gold/adam/project.yaml", "specs": ["gold/adam/project.yaml"]},
    {"project": "gold/adam/project.yaml", "specs": ["gold/adam/a.json"]},
    {"project": "gold/adam/project.yaml", "specs": ["gold/adam/../spec/a.yaml"]},
    {"project": "gold/adam/project.yaml", "specs": ["gold/adam/a.yaml"], "more": 1},
])
def test_a_project_of_our_own_is_named_with_its_specs_under_gold_adam(own):
    with pytest.raises(kits.KitError, match="build.own_project"):
        kits.parse_kit(with_own(own))


def test_a_project_of_our_own_needs_the_pinned_project_and_its_own_files():
    with pytest.raises(kits.KitError, match="build.own_project"):  # a reproduction kit
        kits.parse_kit(manifest(
            standard={"catalog": "catalog@3", "house": "open-default@3"},
            build={"compile": {"datasets": ["ADSL"]}, "sdtm": "inputs/data/sdtm",
                   "reference": "gold/reference/adam", "decisions": "gold/d.jsonl",
                   "own_project": OWN}))
    with pytest.raises(kits.KitError, match="build.own_project"):  # also an exceptions file
        kits.parse_kit(with_own(OWN, exceptions="gold/adam/adown.yaml"))


# The build, on the toy kit.

@pytest.fixture
def make(tmp_path, root, monkeypatch):
    pytest.importorskip("yamaa")
    pytest.importorskip("pyarrow")
    monkeypatch.delenv("SPECFIRST_CACHE", raising=False)
    monkeypatch.delenv("SPECFIRST_ROOT", raising=False)

    def factory(**options):
        return toy_kit.make(tmp_path, root, **options)

    return factory


def run(function, *args, **kwargs):
    lines: list[str] = []
    result = function(*args, out=lines.append, **kwargs)
    return result, "\n".join(lines)


def test_the_project_of_our_own_reads_the_first_projects_datasets(make):
    toy = make(own=toy_kit.OWN)
    kit = kits.load_kit(toy, "toy")
    dest = kits.assembled_dir(toy, "toy")
    assert kits.assemble(toy, kit) == []
    first = runner.run_project(dest, kit.project, kit.sdtm)
    plans = runner.run_project(dest, kit.own_project.project, kit.sdtm, upstream=first)
    assert [plan.name for plan in plans] == ["ADOWN"]
    assert plans[0].entry == "gold/adam/adown.yaml"
    assert plans[0].inputs == (
        runner.InputSource("ADSL", "adam", "ADSL", None),
        runner.InputSource("AE", "sdtm", "AE", "inputs/data/sdtm/ae.parquet"),
    )
    table = plans[0].table
    assert table.column("USUBJID").to_pylist() == ["S1", "S1", "S2"]
    assert table.column("AGEGR1").to_pylist() == [">=65", ">=65", "<65"]
    # Without the first project's datasets, ADSL is no input it knows.
    with pytest.raises(runner.RunnerError, match="input ADSL"):
        runner.run_project(dest, kit.own_project.project, kit.sdtm)


def test_a_dataset_of_our_own_does_not_replace_one_of_the_first_project(make):
    toy = make(own={"project.yaml": toy_kit.OWN_PROJECT,
                    "adown.yaml": toy_kit.ADOWN.replace("domain: ADOWN", "domain: ADAE")})
    code, text = run(build.build, toy, "toy")
    assert code == 1
    assert "ADAE is a dataset of the first project" in text


def test_every_listed_spec_is_one_the_project_runs(make):
    toy = make(own={**toy_kit.OWN, "adtwo.yaml": toy_kit.ADOWN.replace("ADOWN", "ADTWO")})
    code, text = run(build.build, toy, "toy")
    assert code == 1
    assert "gold/adam/adtwo.yaml" in text and "does not run" in text


def test_a_build_with_a_project_of_our_own_passes_its_checks(make):
    toy = make(own=toy_kit.OWN)
    code, text = run(build.build, toy, "toy")
    assert code == 0, text
    assert "built ADOWN" in text
    folder = kits.assembled_dir(toy, "toy")
    record = build.read_manifest(folder)
    assert record["datasets"] == ["ADSL", "ADAE", "ADOWN"]
    assert record["own_datasets"] == ["ADOWN"]
    assert (folder / build.ADAM / "adown.parquet").is_file()
    ok, text = run(build.reproduction, toy, "toy")
    assert ok, text
    assert "ADOWN: no reference (a dataset of our own, ADR-044 decision 5)" in text
    assert "P2 reproduction: 2 of 2 datasets equal their reference" in text
    ok, text = run(build.trace, toy, "toy")
    assert ok, text
    graph = json.loads((folder / build.GRAPH / "coverage.json").read_text(encoding="ascii"))
    agegr1 = next(c for c in graph["columns"] if c["column"] == "adam:ADOWN.AGEGR1")
    assert agegr1["terminal"] == "sdtm"


def test_a_build_without_a_project_of_our_own_is_as_before(make):
    toy = make()
    code, text = run(build.build, toy, "toy")
    assert code == 0, text
    record = build.read_manifest(kits.assembled_dir(toy, "toy"))
    assert "own_datasets" not in record
    ok, text = run(build.reproduction, toy, "toy")
    assert ok and "no reference" not in text
