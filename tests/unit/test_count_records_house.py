"""count.records through the house: the events of a term (real-4, ADR-044, decision 7).

The entry is ADR-048's (amendment of gen-2c; its own tests are test_count_records.py).
real-4 added the same entry on its track and keeps these tests of its use at the merge
of main 27b8869: the house's table by organ class and term with the value
`subjects_and_events` of `tfl.ae.socpt.counts` counts every record of a term, a
subject's second record too, on both engines, and the recomputation script counts the
same. The data are invented and seeded.
"""

from __future__ import annotations

import json
import random

import pytest
import r_engine

from specfirst.compile import checks
from specfirst.gen import gold
from specfirst.machine import ard, ars, rengine, results
from specfirst.machine import registry as registries
from specfirst.recompute import common, pywrite
from specfirst.score.candidate import Data, Machine

ARMS = ["Placebo", "Drug 10 mg", "Drug 20 mg"]
DESIGN = [{"code": arm, "dose": float(dose), "names": [arm]}
          for arm, dose in zip(ARMS, (0, 10, 20), strict=True)]
UNIT = "tfl-ae-soc-pt"
EVENTS = "An_AESOCPT_Pt_Events"  # the events by organ class and preferred term
SUBJECTS = "An_AESOCPT_Pt"


def invented(seed: int = 3, n_subj: int = 60, n_ae: int = 200):
    """ADSL and ADAE of an invented study; a subject may have a term more than once."""
    import pyarrow as pa

    rnd = random.Random(seed)
    subjects = [f"S{i:03d}" for i in range(n_subj)]
    arm_of = {subject: ARMS[i % 3] for i, subject in enumerate(subjects)}
    adsl = pa.table({"USUBJID": subjects, "SAFFL": ["Y"] * n_subj,
                     "TRT01A": [arm_of[subject] for subject in subjects]})
    terms = [(f"SOC {i}", f"PT {i}-{j}") for i in range(4) for j in range(3)]
    events = [(rnd.choice(subjects[:20]), *rnd.choice(terms)) for _ in range(n_ae)]
    seq: dict[str, int] = {}
    numbers = []
    for subject, _, _ in events:
        seq[subject] = seq.get(subject, 0) + 1
        numbers.append(float(seq[subject]))
    adae = pa.table({"USUBJID": [e[0] for e in events], "TRTEMFL": ["Y"] * n_ae,
                     "AESEQ": numbers, "AESOC": [e[1] for e in events],
                     "AEDECOD": [e[2] for e in events]})
    return adsl, adae, events, arm_of


@pytest.fixture(scope="module")
def machine(root):
    return Machine(root, datasets=("ADSL", "ADAE"))


@pytest.fixture(scope="module")
def records(machine):
    """The base vector with the table by organ class and term as its only output, counting
    subjects and events."""
    found = []
    for record in checks.base_vector(machine.catalog, machine.house):
        kind = machine.catalog.units[record["unit"]].kind
        if kind == "table_family" and record["unit"] != UNIT:
            if record["id"] == "tfl.output.include":
                found.append({**record, "value": {"rule": "not_included"}})
            continue
        if (record["id"], record["unit"]) == ("tfl.ae.socpt.counts", UNIT):
            record = {**record, "value": {"rule": "subjects_and_events"}}
        found.append(record)
    return found


def _by_arm_and_term(build, analysis_id: str, method_id: str) -> dict[tuple, int]:
    found = {}
    for row in build.ard.values():
        if row["analysis_id"] != analysis_id or row["method_id"] != method_id:
            continue
        key = [build.groups[(row["group1_groupingId"], row["group1_groupId"])]["name"]
               if "group1_groupId" in row else row["group1_groupValue"]]
        key += [row[f"group{n}_groupValue"] for n in (2, 3) if f"group{n}_groupValue" in row]
        found[tuple(key)] = row["raw_value"]
    return found


def test_the_house_counts_events_by_term(machine, records):
    adsl, adae, events, arm_of = invented()
    build = machine.build(records, Data("count-records/3", adam={"ADSL": adsl, "ADAE": adae}),
                          DESIGN)
    assert build.failure is None, build.failure
    pairs = sorted({(soc, pt) for _, soc, pt in events})
    counted = _by_arm_and_term(build, EVENTS, "count.records")
    # count.records, statements 1 and 4: every record whose variable is not missing, and two
    # records of the same value count twice, so a subject's second record of a term too
    # (statement numbers as in main's entry; the final review of real-4, M4).
    assert counted == {(arm, soc, pt): sum(1 for s, c, p in events
                                           if (c, p) == (soc, pt) and arm_of[s] == arm)
                       for arm in ARMS for soc, pt in pairs}
    subjects = _by_arm_and_term(build, SUBJECTS, "count.subjects")
    assert any(counted[key] > subjects[key] for key in counted)  # the two methods differ


def test_the_r_engine_gives_the_same_events(root, machine, records, tmp_path):
    """Rule R11: both engines run the event counts."""
    r_engine.need()  # skips, or fails under a gate, where the pinned R library does not load
    adsl, adae, _, _ = invented()
    compiled = machine.compile(records)
    event = ars.index(compiled.ars)
    given = {"ADSL": adsl, "ADAE": adae}
    tables = {dataset: ard.table_from_arrow(dataset, given[dataset].select(names))
              for dataset, names in ars.columns(event, gold.SUBJECT_KEY).items()}
    listed = gold.resolve_groupings(compiled.ars, tables, compiled.layouts, DESIGN)
    event, binding, ours, _ = gold.python_results(root, listed, tables)
    path = tmp_path / "event.json"
    path.write_text(json.dumps(event.data), encoding="ascii")
    theirs, meta, _ = rengine.run(root, tmp_path / "work", path,
                                  registries.json_path(root), binding, tables, gold.SUBJECT_KEY)
    assert rengine.data_problems(meta, tables) == []
    _, problems = results.agreement(results.by_id(ours), results.by_id(theirs))
    assert problems == [], problems[:5]
    assert any(row["method_id"] == "count.records" for row in theirs)


# ---- the recomputation script (ADR-021) ------------------------------------------------


def test_the_python_template_counts_records(tmp_path):
    import shutil
    import subprocess
    import sys
    from pathlib import Path

    import pyarrow as pa
    import pyarrow.parquet as pq

    from specfirst.recompute.reading import Event

    package = Path(pywrite.__file__).resolve().parent
    registry = json.loads((Path(__file__).resolve().parents[2] / "standard" / "methods"
                           / "registry.json").read_text(encoding="ascii"))["methods"]
    arm = [{"id": f"Arm_{a}", "name": a, "order": i, "condition": {
        "dataset": "ADAE", "variable": "ARM", "comparator": "EQ", "value": [a]}}
        for i, a in enumerate(("A", "B"), start=1)]
    data = {
        "id": "toy", "analysisSets": [{"id": "Set", "name": "Safety", "condition": {
            "dataset": "ADAE", "variable": "SAFFL", "comparator": "EQ", "value": ["Y"]}}],
        "analysisGroupings": [{"id": "G_Arm", "name": "Arm", "groupingDataset": "ADAE",
                               "groupingVariable": "ARM", "dataDriven": False, "groups": arm}],
        "methods": [{"id": "M_Rec", "description": "by names (rule B3)", "operations": [
            {"id": "M_Rec_1", "name": "Count of records", "order": 1}]}],
        "analyses": [{"id": "An_Rec", "name": "Events", "dataset": "ADAE", "variable": "AETERM",
                      "analysisSetId": "Set", "methodId": "M_Rec", "orderedGroupings": [
                          {"order": 1, "groupingId": "G_Arm", "resultsByGroup": True}]}],
    }
    adae = {"USUBJID": ["S1", "S1", "S2", "S3", "S3", "S3", "S4"],
            "SAFFL": ["Y", "Y", "Y", "Y", "Y", "Y", "N"],
            "ARM": ["A", "A", "A", "B", "B", "B", "B"],
            "AETERM": ["Rash", "Rash", None, "Cough", "", "Cough", "Rash"]}
    kinds = {name: "text" for name in adae}
    event = Event(data, "toy", registry, {})
    analysis = event.analysis("An_Rec")
    assert [(op.method, op.operation) for op in analysis.operations] == [("count.records", "n")]
    writer = pywrite.PyWriter(analysis, "toykit", registry, common.Decisions(by_element={}),
                              lambda d, c: kinds.get(c, "absent") if d == "ADAE" else "absent",
                              "USUBJID", {"pandas": "x", "numpy": "y", "scipy": "z"},
                              event.analysis)
    text, kind = writer.write()
    assert kind == "descriptive"
    assert "count.records, statements 1 to 4" in text
    folder = tmp_path / "adam"
    folder.mkdir()
    pq.write_table(pa.table(adae), folder / "adae.parquet")
    script, out = tmp_path / "script.py", tmp_path / "out.csv"
    script.write_text(text, encoding="ascii")
    shutil.copyfile(package / "seal.py", tmp_path / "seal.py")
    done = subprocess.run([sys.executable, "-I", str(tmp_path / "seal.py"), str(script),
                           str(folder), str(out)], capture_output=True, text=True, cwd=tmp_path)
    assert done.returncode == 0, done.stderr
    rows = {tuple(line.split(",")[:-1]): line.split(",")[-1]
            for line in out.read_text(encoding="ascii").splitlines()[1:]}
    # Arm A: Rash, Rash, missing -> 2 records; arm B (safety): Cough, empty, Cough -> 2.
    assert rows == {("M_Rec_1", "Arm_A"): "2.0", ("M_Rec_1", "Arm_B"): "2.0"}
