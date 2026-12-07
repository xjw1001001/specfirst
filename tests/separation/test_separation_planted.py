"""std-2d (PLAN.md section 13.4): the matrix of the pilot and its records fail on planted
defects (rule R5).

The gate std-2d makes the identifiability matrix of the pilot's own vector with every other
value rebuilt from the gold build (`specfirst.edit.rebuild`), holds the pilot's records to
it, and makes it again with every value built in full: the two must be the same bytes.
Each check of the gate fails here on a defect planted for it:

- C1-sep01 (control): on SEP01 the matrix with every value rebuilt is the matrix with every
  value built in full, byte for byte; a value names the cells it changes.
- S1-rebuild: the rebuild loses the changed spec elements (nothing is built again): the
  rebuilt matrix differs from the full one, and the differences name the decisions.
- S2-record: the machine's fields written into a copy of the pilot's records hold; a
  planted class, a lost `identifiable`, a field on a custom record and a decision the
  matrix lacks are each named.
- S3-reach: the static reach is empty: the window of SEP01 is inert, yet its values change
  the table, and the matrix names the problem.

SEP01 is data in memory (`specfirst.gen.sep01`); its matrix takes about a minute each way.
These tests carry the marker `evidence` and are run by the gate std-2d.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from specfirst.edit import rebuild
from specfirst.gen import sep01, separate
from specfirst.machine import separation as sep
from specfirst.paths import repo_root
from specfirst.score.candidate import Machine

pytestmark = pytest.mark.evidence


@pytest.fixture(scope="module")
def machine() -> Machine:
    return Machine(repo_root())


@pytest.fixture(scope="module")
def records(machine) -> list[dict]:
    return sep01.records(machine.catalog, machine.house)


@pytest.fixture(scope="module")
def full(machine, records) -> dict:
    return separate.Mutation(machine, sep01.data(), sep01.ARMS, records).matrix(study="sep01")


def _item(matrix: dict, key) -> dict:
    return next(item for item in matrix["decisions"] if (item["id"], item["unit"]) == key)


def c1_sep01(request) -> None:
    machine, records, full = (request.getfixturevalue(name)
                              for name in ("machine", "records", "full"))
    rebuilt = separate.Mutation(machine, sep01.data(), sep01.ARMS, records,
                                rebuilt=True).matrix(study="sep01")
    assert separate.dumps(rebuilt) == separate.dumps(full)
    assert sep01.check(rebuilt) == [] and rebuilt["problems"] == []
    window = {value["label"]: value for value in _item(rebuilt, sep01.WINDOW)["values"]}
    shorter = window["last_dose_plus_days(days=34)"]
    print(f"window of 34 days: {shorter['changed']}")
    assert len(shorter["changed"]["cells"]) == shorter["cells"] > 0
    assert "ADAE.TRTEMFL" in shorter["changed"]["adam"]
    assert window["last_dose_plus_days(days=36)"]["changed"] == {"adam": [], "cells": []}


def s1_rebuild(request) -> None:
    machine, records, full = (request.getfixturevalue(name)
                              for name in ("machine", "records", "full"))
    def window(plants: rebuild.Plants | None) -> dict:
        mutation = separate.Mutation(machine, sep01.data(), sep01.ARMS, records, rebuilt=True)
        if plants is not None:
            mutation.rebuilder.plants = plants
        return mutation.matrix(study="sep01, the window", keys=[sep01.WINDOW])

    planted = window(rebuild.Plants("S1-rebuild", elements=lambda found: set()))
    found = sep.differences({**full, "decisions": [_item(full, sep01.WINDOW)]}, planted)
    for line in found:
        print(line)
    assert found and all(line.startswith("ae.teae.end (mod-ae-emergence)") for line in found)
    # Like with like (review F5): the same decision and study text, rebuilt without the
    # plant, is the full matrix's own decision byte for byte, and the planted one is not.
    control = window(None)
    assert control["decisions"] == [_item(full, sep01.WINDOW)]
    assert separate.dumps(planted) != separate.dumps(control)


def _pilot_copy(folder: Path) -> Path:
    """A root with a copy of the pilot's manifest and decision records."""
    root = repo_root()
    kit = separate.kits.manifest_path(root, separate.PILOT).parent
    target = folder / "kits" / separate.PILOT
    for name in ("kit.yaml", *separate.kits.load_kit(root, separate.PILOT).decisions):
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(kit / name, target / name)
    return folder


def _lines(root: Path) -> dict[str, list[str]]:
    return {path.name: path.read_text(encoding="ascii").splitlines()
            for path in separate.record_files(root)}


def s2_record(request) -> None:
    root = _pilot_copy(request.getfixturevalue("tmp_path"))
    before = _lines(root)
    catalog = [json.loads(line) for lines in before.values() for line in lines
               if line.strip() and not json.loads(line)["id"].startswith("custom:")]
    kinds = [*sep.CLASSES, sep.NO_ALTERNATIVE]
    matrix = {"decisions": [{"id": record["id"], "unit": record["unit"],
                             "class": kinds[number % len(kinds)]}
                            for number, record in enumerate(catalog)]}
    written = separate.write_records(root, matrix)
    assert written and separate.record_problems(root, matrix) == []
    assert separate.write_records(root, matrix) == []
    after = _lines(root)
    for name, lines in before.items():
        for old, new in zip(lines, after[name], strict=True):
            record = json.loads(new)
            if record["id"].startswith("custom:"):
                assert new == old and "separation" not in record
            else:
                klass = _item(matrix, (record["id"], record["unit"]))["class"]
                assert record.get("separation") == (None if klass == sep.NO_ALTERNATIVE
                                                    else klass)
                assert record.get("identifiable") == sep.identifiable(klass)
    path = next(path for path in separate.record_files(root) if path.name == "safety.jsonl")
    lines = path.read_text(encoding="ascii").splitlines()
    parsed = [json.loads(line) for line in lines]
    one, two = [n for n, record in enumerate(parsed) if "separation" in record][:2]
    custom = next(n for n, record in enumerate(parsed) if record["id"].startswith("custom:"))
    planted = "unseparated" if parsed[one]["separation"] != "unseparated" else "separated"
    lines[one] = json.dumps({**parsed[one], "separation": planted})
    lines[two] = json.dumps({k: v for k, v in parsed[two].items() if k != "identifiable"})
    lines[custom] = json.dumps({**parsed[custom], "separation": "separated"})
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    last = (catalog[-1]["id"], catalog[-1]["unit"])
    lacking = {"decisions": [item for item in matrix["decisions"]
                             if (item["id"], item["unit"]) != last]}
    found = separate.record_problems(root, lacking)
    for line in found:
        print(line)

    def named(number: int, field: str) -> bool:
        record = parsed[number]
        return any(line.startswith(f"safety.jsonl:{number + 1} {record['id']} "
                                   f"({record['unit']}): {field}") for line in found)

    assert named(one, "separation") and named(two, "identifiable")
    assert named(custom, "separation")
    assert any(line.endswith(f"{last[0]} ({last[1]}): no decision of the matrix")
               for line in found)
    assert len(found) == 4


def s3_reach(request) -> None:
    machine, records = request.getfixturevalue("machine"), request.getfixturevalue("records")
    planted = separate.Mutation(machine, sep01.data(), sep01.ARMS, records, rebuilt=True,
                                reach_of=lambda build: {}).matrix(
        study="sep01, planted reach", keys=[sep01.WINDOW])
    for line in planted["problems"]:
        print(line)
    assert _item(planted, sep01.WINDOW)["class"] == "inert"
    assert planted["problems"] and all(line.startswith("ae.teae.end (mod-ae-emergence): inert")
                                       for line in planted["problems"])


CASES = {"C1-sep01": c1_sep01, "S1-rebuild": s1_rebuild, "S2-record": s2_record,
         "S3-reach": s3_reach}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_separation_defects(case, request):
    print(f"\n--- {case}")
    CASES[case](request)
