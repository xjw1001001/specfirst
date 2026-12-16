"""Issue #32 on CDISCPILOT01's ADTTE (ADR-045): the survival methods on real data.

A reporting event of our own, not the CSR's: the time to the first
dermatologic event (ADTTE, PARAMCD TTDE: AVAL, CNSR) of the safety set by
actual treatment, with

    A_KM       the Kaplan-Meier estimate per arm (ci_transform log_log, the default)
    A_LR       the log-rank test of the three arms
    A_LR_SEX   the same, stratified by SEX
    A_COX_*    the Cox model, each arm against placebo, ties breslow, efron, discrete

The data hold 40 tied event times of 70, and 28 times with both an event and
a censored record (day 28 among them): the ties of the issue.

    S1-engines    rule R11: the Python and R engines give the same rows of the
                  Kaplan-Meier estimate and the log-rank test
    S2-curves     the curve data of the two engines are the same multiset per arm
                  and time, though they list the rows of a tied time in opposite
                  orders; a censored record counted as an event is seen
    S3-ties       each pair of the three ties gives a different hazard ratio
    S4-recompute  scripts of survival::survfit, survdiff and coxph (specfirst.recompute)
                  reproduce the engines' rows; they pass the static check and run sealed
    S5-planted    planted breaks of the engine (one option each: the transform, the
                  strata, the ties) are seen by the scripts (rule R5)

These tests need `specfirst fetch` and R, and carry the marker `evidence`.
Without them they are skipped, except under SPECFIRST_STRICT=1 (a gate),
where they fail. The fetch cache is only read.
"""

from __future__ import annotations

import copy
import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path

import pytest
import r_engine

from specfirst import kit as kits
from specfirst.machine import ard, ars, kmdata, methods, registry, rengine
from specfirst.machine.canonical import sha256_file
from specfirst.paths import cache_dir, repo_root
from specfirst.recompute import common, generate, static
from specfirst.recompute import run as recompute_run
from specfirst.recompute.reading import Event

pytestmark = pytest.mark.evidence
KIT = "cdiscpilot01"
ORIGIN = "cdiscpilot01/data/adam/adtte.parquet"
EVENT_ID = "survival-pilot"
ARMS = (("Trt_Pbo", "Placebo"), ("Trt_Low", "Xanomeline Low Dose"),
        ("Trt_High", "Xanomeline High Dose"))
KM_NAMES = ("Number of events", "Number of censored records", "Median survival time",
            "Lower confidence limit of the median survival time",
            "Upper confidence limit of the median survival time")
COX_NAMES = ("Log hazard ratio", "Standard error", "Hazard ratio", "Lower confidence limit",
             "Upper confidence limit", "P-value")
TIES = ("breslow", "efron", "discrete")


class Missing(Exception):
    pass


def code(**parameters) -> dict:
    return {"programmingCode": {"context": ars.REGISTRY_CONTEXT, "parameters": [
        {"name": name, "value": value} for name, value in parameters.items()]}}


def condition(variable: str, comparator: str, *values: str) -> dict:
    return {"condition": {"dataset": "ADTTE", "variable": variable, "comparator": comparator,
                          "value": list(values)}}


def event_data() -> dict:
    def method(method_id: str, registry_id: str, names: tuple[str, ...]) -> dict:
        return {"id": method_id, "name": method_id,
                "description": f"Method registry: {registry_id}",
                "operations": [{"id": f"{method_id}_{i}", "name": name, "order": i}
                               for i, name in enumerate(names, start=1)]}

    def analysis(analysis_id: str, method_id: str, by_group: bool, **options) -> dict:
        return {"id": analysis_id, "name": analysis_id, "methodId": method_id,
                "dataset": "ADTTE", "variable": "AVAL", "analysisSetId": "SAF",
                "dataSubsetId": "TTDE",
                "reason": {"controlledTerm": "SPECIFIED IN SAP"},
                "purpose": {"controlledTerm": "PRIMARY OUTCOME MEASURE"},
                "orderedGroupings": [{"order": 1, "groupingId": "TRT",
                                      "resultsByGroup": by_group}],
                **code(censor=["CNSR"], **options)}

    return {
        "id": EVENT_ID, "name": "Time to first dermatologic event (specfirst, issue #32)",
        "version": 1,
        "mainListOfContents": {"name": "contents", "contentsList": {"listItems": []}},
        "analysisSets": [{"id": "SAF", "name": "Safety population",
                          **condition("SAFFL", "EQ", "Y")}],
        "dataSubsets": [{"id": "TTDE", "name": "Time to first dermatologic event",
                         **condition("PARAMCD", "EQ", "TTDE")}],
        "analysisGroupings": [{
            "id": "TRT", "name": "Actual treatment", "groupingDataset": "ADTTE",
            "groupingVariable": "TRTA", "dataDriven": False,
            "groups": [{"id": key, "name": value, "order": i, **condition("TRTA", "EQ", value)}
                       for i, (key, value) in enumerate(ARMS, start=1)]}],
        "methods": [method("M_KM", "estimate.km_product_limit", KM_NAMES),
                    method("M_LR", "test.logrank", ("P-value",)),
                    method("M_COX", "model.cox_ph", COX_NAMES)],
        "analyses": [
            analysis("A_KM", "M_KM", True),
            analysis("A_LR", "M_LR", False),
            analysis("A_LR_SEX", "M_LR", False, strata=["SEX"]),
            *[analysis(f"A_COX_{ties.upper()}", "M_COX", True, reference=["Trt_Pbo"],
                       ties=[ties]) for ties in TIES],
        ],
    }


@dataclass
class Pilot:
    root: Path
    adam: Path  # the folder of the reference ADaM in the fetch cache, only read
    tables: dict[str, ard.Table]
    python: dict[str, object]  # ARD rows by ID
    r: dict[str, object]
    r_rows: list[dict]
    meta: dict
    work: Path


def run_engines(root: Path, data: dict, tables: dict[str, ard.Table], work: Path
                ) -> tuple[dict, list[dict], dict]:
    event = ars.index(data)
    assert event.problems == [], event.problems
    known = registry.load(root)
    python = {row["id"]: row["raw_value"]
              for row in ard.run(event, known, ars.bind(event, known), tables)}
    work.mkdir(parents=True, exist_ok=True)
    path = work / "event.json"
    path.write_text(json.dumps(event.data), encoding="ascii")
    rows, meta, _ = rengine.run(root, work / "r", path, registry.json_path(root),
                                ars.bind(event, known), tables, "USUBJID")
    return python, rows, meta


@pytest.fixture(scope="module")
def pilot(tmp_path_factory) -> Pilot:
    root = repo_root()
    entry = next(f for f in kits.load_kit(root, KIT).files if f.origin == ORIGIN)
    source = cache_dir(root) / entry.source / entry.origin
    try:
        if not source.is_file():
            raise Missing(f"not in the fetch cache: {entry.source}:{ORIGIN}; run "
                          "`specfirst fetch`")
        if r_engine.missing() is not None:
            raise Missing(r_engine.missing())
    except Missing as error:
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail(str(error))
        pytest.skip(str(error))
    assert sha256_file(source) == entry.sha256, "the cache's ADTTE is not the pinned file"
    event = ars.index(event_data())
    tables = ard.load_tables(source.parent, ars.columns(event, "USUBJID"))
    work = tmp_path_factory.mktemp("survival")
    python, rows, meta = run_engines(root, event_data(), tables, work / "honest")
    return Pilot(root, source.parent, tables, python, {row["id"]: row["raw_value"] for row in rows},
                 rows, meta, work)


def records(pilot: Pilot, arm: str | None = None) -> tuple[list[float], list[float]]:
    """AVAL and CNSR of the safety set's TTDE records, of one arm or of all."""
    table = pilot.tables["ADTTE"]
    columns = table.columns
    keep = [i for i in range(table.rows) if columns["SAFFL"][i] == "Y"
            and columns["PARAMCD"][i] == "TTDE"
            and (arm is None or columns["TRTA"][i] == arm)]
    return [float(columns["AVAL"][i]) for i in keep], [float(columns["CNSR"][i]) for i in keep]


def s1_engines(pilot: Pilot) -> list[str]:
    problems = [f"the R engine read other data: {p}"
                for p in rengine.data_problems(pilot.meta, pilot.tables)]
    shared = {key for key in pilot.r if not key.startswith("ard:A_COX_")}
    if shared != set(pilot.python):
        problems.append(f"the engines give other rows: {sorted(shared ^ set(pilot.python))}")
    worst = 0.0
    for key in sorted(shared & set(pilot.python)):
        a, b = pilot.python[key], pilot.r[key]
        if (a is None) != (b is None):
            problems.append(f"{key}: Python {a!r}, R {b!r}")
        elif a is not None and a != b:
            gap = abs(a - b) / max(abs(a), abs(b))
            worst = max(worst, gap)
            if gap > 1e-9:
                problems.append(f"{key}: Python {a!r}, R {b!r}")
    for key in sorted(pilot.python):
        print(f"{key}: Python {pilot.python[key]!r}, R {pilot.r[key]!r}")
    events = sum(pilot.python[f"ard:A_KM/M_KM_1/{arm}"] for arm, _ in ARMS)
    censored = sum(pilot.python[f"ard:A_KM/M_KM_2/{arm}"] for arm, _ in ARMS)
    _, censor = records(pilot)
    if (events, censored) != (censor.count(0.0), len(censor) - censor.count(0.0)):
        problems.append(f"{events} events and {censored} censored records in the arms; the "
                        f"data have {censor.count(0.0)} and {len(censor) - censor.count(0.0)}")
    print(f"S1: {len(shared)} rows in both engines, largest relative difference {worst:.1e} "
          f"(allowed 1e-09); {events} events, {censored} censored records")
    return problems


def r_curves(pilot: Pilot, cases: list[dict], folder: str) -> list[list[dict]]:
    found = rengine.run_vectors(pilot.root, pilot.work / folder,
                                [{"method": "km_curve", "cases": cases}])
    curves = []
    for index in range(len(cases)):
        rows = found[("km_curve", index)]
        curves.append([] if not rows["time"] else [
            {"group": cases[index]["name"], "time": rows["time"][k],
             "mark": "event" if rows["event"][k] == 1 else "censored",
             "count": rows["count"][k], "s": rows["s"][k], "n": rows["n"][k]}
            for k in sorted(rows["time"], key=int)])
    return curves


def s2_curves(pilot: Pilot) -> list[str]:
    problems = []
    cases = []
    for _, arm in ARMS:
        time, censor = records(pilot, arm)
        cases.append({"name": arm, "input": {"time": time, "censor": censor}})
    theirs = r_curves(pilot, cases, "curves")
    tied_total = 0
    for case, r_rows in zip(cases, theirs, strict=True):
        given = case["input"]
        ours = kmdata.rows(methods.km_curve(given["time"], given["censor"]), case["name"])
        problems += [f"{case['name']}: {p}" for p in kmdata.problems(ours, r_rows)]
        marks: dict[float, set[str]] = {}
        for row in ours:
            marks.setdefault(row["time"], set()).add(row["mark"])
        tied = sorted(t for t, m in marks.items() if len(m) == 2)
        tied_total += len(tied)
        by_place = [(r["time"], r["mark"]) for r in ours] == \
            [(r["time"], r["mark"]) for r in r_rows]
        print(f"S2: {case['name']}: {len(ours)} rows; {len(tied)} times with an event and a "
              f"censored record ({', '.join(f'{t:g}' for t in tied[:6])}"
              f"{', ...' if len(tied) > 6 else ''}); the same by place: {by_place}; "
              "the same as multisets: " + str(not kmdata.problems(ours, r_rows)))
        if tied and by_place:
            problems.append(f"{case['name']}: the engines list the rows of a tied time in the "
                            "same order; the check proves nothing about the order")
    if not tied_total or 28.0 not in {t for c in cases for t, e in
                                      zip(c["input"]["time"], c["input"]["censor"],
                                          strict=True) if e == 0}:
        problems.append("no tied event and censoring time, or no event at day 28")
    # Planted: the censored records of the first tied time of the first arm counted as events.
    given = cases[0]["input"]
    events = {t for t, c in zip(given["time"], given["censor"], strict=True) if c == 0}
    first = min(t for t, c in zip(given["time"], given["censor"], strict=True)
                if c != 0 and t in events)
    planted = [0.0 if t == first else c for t, c in zip(given["time"], given["censor"],
                                                        strict=True)]
    seen = kmdata.problems(kmdata.rows(methods.km_curve(given["time"], planted), cases[0]["name"]),
                           theirs[0])
    print(f"S2 planted: the censored records at day {first:g} counted as events: "
          f"{len(seen)} times differ" + (f"; first: {seen[0]}" if seen else ""))
    if not seen:
        problems.append("kmdata does not see a censored record counted as an event")
    return problems


def s3_ties(pilot: Pilot) -> list[str]:
    problems = []
    for arm, name in ARMS[1:]:
        ratios = {ties: pilot.r[f"ard:A_COX_{ties.upper()}/M_COX_3/{arm}"] for ties in TIES}
        print(f"S3: {name} against placebo, hazard ratio: "
              + ", ".join(f"{ties} {value!r}" for ties, value in ratios.items()))
        for a in TIES:
            for b in TIES:
                if a < b:
                    x, y = ratios[a], ratios[b]
                    if x is None or y is None or abs(x - y) <= 1e-6 * max(abs(x), abs(y)):
                        problems.append(f"{name}: ties {a} and {b} give {x!r} and {y!r}")
    return problems


def bundle(pilot: Pilot) -> tuple[Path, dict[str, set[float]]]:
    """The recomputation scripts of the event, in a bundle of their own (issue #29's form)."""
    root = pilot.root
    known = json.loads(registry.json_path(root).read_text(encoding="ascii"))["methods"]
    event = Event(event_data(), EVENT_ID, known, {})
    dest = pilot.work / "bundle"
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "scripts").mkdir(parents=True)
    types = generate.column_types(pilot.adam, ["ADTTE"])
    found = generate.versions(root)
    plans, numbers = [], {}
    for analysis_id in event.analyses:
        plan = generate.write_script(
            event, analysis_id, "survival-pilot", known, common.Decisions(),
            lambda d, c: types.get(d.upper(), {}).get(c, "absent"), "USUBJID", found, dest)
        plans.append(plan.record())
        numbers[analysis_id] = event.analysis(analysis_id).numbers
    entry = next(f for f in kits.load_kit(root, KIT).files if f.origin == ORIGIN)
    (dest / "plan.json").write_text(json.dumps({"kit": "survival-pilot", "analyses": plans}),
                                    encoding="ascii")
    (dest / "manifest.json").write_text(json.dumps({"kit": "survival-pilot", "reference_adam": [
        {"dataset": "ADTTE", "file": "adtte.parquet", "sha256": entry.sha256}]}),
        encoding="ascii")
    for name in generate.STANDALONE:
        shutil.copyfile(generate.FILES / name, dest / name)
    return dest, numbers


def write_ard(folder: Path, rows: list[dict]) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / f"{EVENT_ID}.jsonl", "w", encoding="ascii", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    return folder


def s4_recompute(pilot: Pilot) -> list[str]:
    dest, numbers = bundle(pilot)
    plan = json.loads((dest / "plan.json").read_text(encoding="ascii"))
    problems = [f"{e['analysis']}: not covered: {e['not_covered']}"
                for e in plan["analyses"] if "not_covered" in e]
    checked = static.check(dest, plan, {(EVENT_ID, a): n for a, n in numbers.items()})
    problems += [f"{name}: {p}" for name, found in checked.items() for p in found]
    report, failed = recompute_run.run_bundle(dest, pilot.adam, pilot.work / "run",
                                              write_ard(pilot.work / "ard", pilot.r_rows))
    problems += [f"{name}: the script failed: {why}" for name, why in failed.items()]
    for line in report["analyses"]:
        print(f"S4: {line['analysis']}: {line['status']}, {line.get('rows')} rows, largest "
              f"relative difference {line.get('largest', 0.0):.1e}"
              + (f"; {line.get('differ') or line.get('reason')}"
                 if line["status"] != "reproduced" else ""))
    if report["counts"] != {"reproduced": len(plan["analyses"])}:
        problems.append(f"the scripts give {report['counts']}")
    return problems


def s5_planted(pilot: Pilot) -> list[str]:
    """The engine run with one option other than the ARS states; the scripts, written from
    the ARS, must see the change."""
    problems = []
    if not (pilot.work / "run" / "out").is_dir():
        s4_recompute(pilot)
    dest = pilot.work / "bundle"
    plants = {"A_KM": ("ci_transform", ["log"]), "A_LR_SEX": ("strata", []),
              "A_COX_BRESLOW": ("ties", ["efron"])}
    data = copy.deepcopy(event_data())
    for analysis in data["analyses"]:
        if analysis["id"] in plants:
            name, value = plants[analysis["id"]]
            parameters = [p for p in analysis["programmingCode"]["parameters"]
                          if p["name"] != name]
            if value:
                parameters.append({"name": name, "value": value})
            analysis["programmingCode"]["parameters"] = parameters
    _, rows, _ = run_engines(pilot.root, data, pilot.tables, pilot.work / "planted")
    (pilot.work / "planted-report").mkdir(exist_ok=True)
    report = recompute_run.compare(dest, pilot.work / "run" / "out",
                                   write_ard(pilot.work / "planted-ard", rows),
                                   pilot.work / "planted-report" / "report.json")
    for line in report["analyses"]:
        planted = line["analysis"] in plants
        print(f"S5: {line['analysis']}: " + (f"planted {plants[line['analysis']]}, "
                                              if planted else "") + line["status"])
        if planted and line["status"] != "differs":
            problems.append(f"{line['analysis']}: the planted {plants[line['analysis']]} is not "
                            "seen")
        if not planted and line["status"] != "reproduced":
            problems.append(f"{line['analysis']}: {line['status']} without a plant")
    return problems


CASES = {"S1-engines": s1_engines, "S2-curves": s2_curves, "S3-ties": s3_ties,
         "S4-recompute": s4_recompute, "S5-planted": s5_planted}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_survival_pilot(case, pilot):
    print(f"\n--- {case}")
    problems = CASES[case](pilot)
    assert not problems, "\n".join(problems)
