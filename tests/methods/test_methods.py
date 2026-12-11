"""The method vectors against both implementations and against exact arithmetic.

    python-vectors    every case of every vector file through specfirst.machine.methods
    r-vectors         the same cases through r/specfirstr (needs Rscript)
    exact-arithmetic  the expected values of the files, computed again by oracle.py
    fisher-r          the Fisher exact test on tables larger than 2 x 2: both
                      implementations against R's own fisher.test, case by
                      case (E27), and against exact fractions where
                      fisher.test is looser than statement 5
    fisher-limit      the R implementation refuses more tables than its limit

    survival          issue #32: the ties of the Cox model, the curve data of the
                      Kaplan-Meier estimate compared as multisets
                      (specfirst.machine.kmdata), and the planted defects of
                      the survival methods

Numbers must agree within a relative 1e-12, well inside the 1e-9 of rule R11.
The mixed model for repeated measures is the exception: its expected values
come from a second optimization (oracle_mmrm), and the two maxima of the
restricted likelihood agree to about 1e-8; there the tolerance is 1e-6. The
Cox model's maximum (survival::coxph, Newton-Raphson to a relative change of
1e-12 in the log partial likelihood) holds to COX_TOLERANCE.
A test that needs R is skipped where R is not installed, except under
SPECFIRST_STRICT=1 (set by the gate), where it fails: a gate never passes by
skipping.
"""

from __future__ import annotations

import json
import os
from fractions import Fraction
from pathlib import Path

import oracle
import oracle_survival
import pytest

from specfirst.machine import kmdata, methods, registry, rengine
from specfirst.paths import repo_root

TOLERANCE = 1e-12
# model.mmrm.*: two optimizations of the restricted likelihood (oracle_mmrm, mmrm).
MMRM_TOLERANCE = 1e-6
# model.cox_ph: coxph's iterations against the oracle's maximum (oracle_survival).
COX_TOLERANCE = 1e-9
ROOT = repo_root(Path(__file__).resolve().parent)


def vector_files() -> list[dict]:
    """Every vector file the registry names, in the order of the registry."""
    found = []
    for method in registry.load(ROOT).methods.values():
        with open(ROOT / method.vectors, encoding="ascii") as handle:
            data = json.load(handle)
        assert data["method"] == method.id, method.vectors
        found.append(data)
    return found


def python_result(method: str, case: dict) -> dict:
    given, options = case["input"], case.get("options") or {}
    if method == "count.subjects":
        return {"n": methods.count_subjects(given["values"])}
    if method == "count.records":
        return {"n": methods.count_records(given["values"])}
    if method == "percent.subjects":
        return {"pct": methods.percent(given["numerator"], given["denominator"])}
    if method == "summary.continuous":
        return methods.summary_continuous(given["values"], **options)
    if method == "test.chisq":
        return {"p_value": methods.chisq_p(given["table"])}
    if method == "test.anova.oneway":
        return {"p_value": methods.anova_oneway_p(given["groups"])}
    if method == "test.fisher.exact":
        return {"p_value": methods.fisher_exact_p(given["table"])}
    if method == "test.cmh":
        return {"p_value": methods.cmh_p(given["strata"], given.get("values"), **options)}
    if method == "estimate.km_product_limit":
        return methods.km_summary(given["time"], given["censor"], **options)
    if method == "test.logrank":
        groups = list(given["groups"])
        index = [groups.index(g) if g in groups else None for g in given["group"]]
        return {"p_value": methods.logrank_p(given["time"], given["censor"], index, len(groups),
                                             logrank_strata(case))}
    if method == "display.round.half_away_from_zero":
        return {"text": methods.round_half_away(given["value"], given["decimals"])}
    if method == "display.round.half_even":
        return {"text": methods.round_half_even(given["value"], given["decimals"])}
    if method == "display.pattern":
        return {"text": methods.pattern_text(given["value"], given["pattern"],
                                             mock=given.get("mock", False), **options)}
    if method == "display.pattern.signed":
        return {"text": methods.pattern_text(given["value"], given["pattern"], zero_sign="kept",
                                             **options)}
    if method == "display.pvalue":
        flag = given.get("flag")
        return {"text": methods.pvalue_text(
            given["value"], given["pattern"], mock=given.get("mock", False),
            below=given.get("below"), above=given.get("above"),
            flag=None if flag is None else (flag["below"], flag["text"]), **options)}
    if method == "display.truncate":
        return {"text": methods.truncate_text(given["label"], given["characters"])}
    raise AssertionError(f"no Python implementation of {method}")


def logrank_strata(case: dict) -> list | None:
    """The stratum of each record of a test.logrank case: its values of the columns the
    option strata names, None where one is missing; None for one stratum."""
    names = list((case.get("options") or {}).get("strata") or [])
    if not names:
        return None
    columns = [case["input"]["strata"][name] for name in names]
    return [None if any(value in (None, "") for value in values)
            else tuple(str(value) for value in values) for values in zip(*columns, strict=True)]


def differences(expected: dict, found: dict, tolerance: float = TOLERANCE) -> list[str]:
    """What differs. A model-based method gives one value per group: a mapping."""
    problems = []
    if set(expected) != set(found):
        return [f"operations {sorted(found)} for {sorted(expected)}"]
    for name, want in expected.items():
        got = found[name]
        if isinstance(want, dict) or isinstance(got, dict):
            if not isinstance(want, dict) or not isinstance(got, dict):
                problems.append(f"{name}: {got!r}, expected {want!r}")
            else:
                problems += [f"{name}, {problem}"
                             for problem in differences(want, got, tolerance)]
            continue
        if want is None or got is None or isinstance(want, str):
            if want != got:
                problems.append(f"{name}: {got!r}, expected {want!r}")
        elif abs(got - want) > tolerance * max(abs(got), abs(want)):
            problems.append(f"{name}: {got!r}, expected {want!r}")
    return problems


def need_r() -> None:
    if not rengine.available():
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail("Rscript is not installed")
        pytest.skip("Rscript is not installed")


def python_vectors(tmp_path) -> list[str]:
    problems, count = [], 0
    known = registry.load(ROOT).methods
    for file in vector_files():
        if "python" not in known[file["method"]].implementations:
            continue  # a model-based method is R only (section 7.3)
        for case in file["cases"]:
            count += 1
            problems += [f"{file['method']}, {case['name']}: {problem}" for problem in
                         differences(case["expected"], python_result(file["method"], case))]
    print(f"Python implementations: {count} cases of "
          f"{sum('python' in m.implementations for m in known.values())} methods, "
          f"{len(problems)} differences")
    return problems


def r_vectors(tmp_path) -> list[str]:
    need_r()
    known = registry.load(ROOT).methods
    files = [file for file in vector_files() if "r" in known[file["method"]].implementations]
    found = rengine.run_vectors(ROOT, tmp_path, files)
    problems, count = [], 0
    for file in files:
        for index, case in enumerate(file["cases"]):
            count += 1
            problems += [f"{file['method']}, {case['name']}: {problem}" for problem in
                         differences(case["expected"], found[(file["method"], index)],
                                     model_tolerance(file["method"]))]
    print(f"R implementations: {count} cases of {len(files)} methods, {len(problems)} "
          "differences")
    return problems


def exact_arithmetic(tmp_path) -> list[str]:
    problems, covered, by_hand = [], 0, 0
    for file in vector_files():
        for case in file["cases"]:
            try:
                expected = oracle.expected(file["method"], case)
            except oracle.NotCovered:
                by_hand += 1
                continue
            covered += 1
            tolerance = 1e-9 if file["method"].startswith("model.mmrm.") else TOLERANCE
            problems += [f"{file['method']}, {case['name']}: the file says {problem}"
                         for problem in differences(expected, case["expected"], tolerance)]
    print(f"expected values computed again in exact arithmetic: {covered} cases, {len(problems)} "
          f"differences; written by hand: {by_hand} cases (the display rules)")
    return problems


MODEL_METHODS = ("model.ancova.lsmeans", "model.ancova.pairwise", "model.ancova.dose_response",
                 "model.cox_ph", "model.mmrm.lsmeans", "model.mmrm.pairwise")


def model_tolerance(method: str) -> float:
    if method == "model.cox_ph":
        return COX_TOLERANCE
    return MMRM_TOLERANCE if method.startswith("model.mmrm.") else TOLERANCE


def options_used(file: dict) -> list[str]:
    """Every value of every option with values is given by some vector of the file."""
    problems = []
    for name, option in registry.load(ROOT).methods[file["method"]].options.items():
        if "values" not in option:
            continue
        used = {json.dumps((case.get("options") or {}).get(name, option["default"]))
                for case in file["cases"]}
        if len(used) != len(option["values"]):
            problems.append(f"{file['method']}: the vectors give option {name} "
                            f"{len(used)} of its {len(option['values'])} values")
    return problems


def model_vectors(tmp_path) -> list[str]:
    """The model-based methods (R only): every vector, and every option seen to matter.

    The expected values come from oracle_models (exact fractions and the
    closed form of the t distribution) and oracle_mmrm (a restricted
    likelihood maximized in numpy), which share nothing with the R
    implementation. A vector file whose cases leave an option at one value
    proves nothing about it; and what an implementation that ignored an
    option would compute (the LS means always with equal weights, the
    comparisons always with residual degrees of freedom, the dose always by
    its rank, the LS means of the mixed model always at the last visit, its
    comparisons always with the Kenward-Roger standard errors), planted by
    fixing the option in the inputs, not in the R code, must be seen by the
    vectors (rule R5).
    """
    need_r()
    files = [file for file in vector_files() if file["method"] in MODEL_METHODS]
    if [file["method"] for file in files] != sorted(MODEL_METHODS):
        return [f"vector files of the model-based methods: {[f['method'] for f in files]}"]
    problems, count = [], 0
    found = rengine.run_vectors(ROOT, tmp_path / "honest", files)
    for file in files:
        for index, case in enumerate(file["cases"]):
            count += 1
            problems += [f"{file['method']}, {case['name']}: {problem}" for problem in
                         differences(case["expected"], found[(file["method"], index)],
                                     model_tolerance(file["method"]))]
    for file in files:
        problems += options_used(file)
    print(f"model-based methods in R: {count} cases of {len(files)} methods, {len(problems)} "
          "differences")
    planted = {"model.ancova.lsmeans": [("weights", "equal")],
               "model.ancova.pairwise": [("df", "residual")],
               "model.ancova.dose_response": [("dose", "group_rank")],
               "model.cox_ph": [("ties", "breslow"), ("ties", "efron"), ("ties", "discrete")],
               "model.mmrm.lsmeans": [("at", "last")],
               "model.mmrm.pairwise": [("df", "kenward_roger_linear")]}
    for file in files:
        for option, fixed in planted[file["method"]]:
            changed = [dict(case, options={**(case.get("options") or {}), option: fixed})
                       for case in file["cases"]]
            wrong = rengine.run_vectors(ROOT, tmp_path / f"planted-{option}-{fixed}",
                                        [dict(file, cases=changed)])
            seen = sum(bool(differences(case["expected"], wrong[(file["method"], index)],
                                        model_tolerance(file["method"])))
                       for index, case in enumerate(file["cases"]))
            print(f"planted: {file['method']} always with {option} = {fixed}: {seen} cases "
                  "differ")
            if not seen:
                problems.append(f"{file['method']}: the vectors do not see option {option} "
                                f"fixed at {fixed}")
    return problems


def fisher_r(tmp_path) -> list[str]:
    """Tables larger than 2 x 2: our sums against R's fisher.test (E27).

    fisher.test is R's own function here, not the R implementation of the
    registry. The two must agree, except where a table with the same margins
    is more probable than the observed one by a relative 1e-7 to 1e-6: by
    statement 5 it does not count, and fisher.test counts it (statement 8).
    There the registry implementations must give the sum in exact fractions,
    and fisher.test must be seen to differ, or statement 8 says too much.
    """
    need_r()
    with open(ROOT / "tests/methods/test_fisher_exact.json", encoding="ascii") as handle:
        file = json.load(handle)
    larger = [case for case in file["cases"]
              if len(case["input"]["table"]) > 2 or len(case["input"]["table"][0]) > 2]
    assert len(larger) >= 8
    theirs = rengine.run_vectors(ROOT, tmp_path / "fisher.test",
                                 [{"method": "stats::fisher.test", "cases": larger}])
    in_r = rengine.run_vectors(ROOT, tmp_path / "registry",
                               [{"method": file["method"], "cases": larger}])
    problems, looser = [], 0
    for index, case in enumerate(larger):
        table = case["input"]["table"]
        ours = methods.fisher_exact_p(table)
        ours_in_r = in_r[(file["method"], index)]["p_value"]
        r_own = theirs[("stats::fisher.test", index)]["p_value"]
        above = oracle.fisher_just_above(table, Fraction(1, 10**7), Fraction(1, 10**6))
        print(f"{len(table)} x {len(table[0])} {case['name'][:55]:55s} Python {ours!r:22} R "
              f"{ours_in_r!r:22} fisher.test {r_own!r}"
              + (f"  (a table {above[0]:.3e} more probable)" if above else ""))
        problems += [f"{case['name']}: Python against R: {problem}"
                     for problem in differences({"p_value": ours_in_r}, {"p_value": ours})]
        if not above:
            problems += [f"{case['name']}: against fisher.test: {problem}"
                         for problem in differences({"p_value": r_own}, {"p_value": ours})]
            continue
        looser += 1
        exact = oracle.fisher_exact_p(table)
        problems += [f"{case['name']}: against exact fractions: {problem}"
                     for problem in differences({"p_value": exact}, {"p_value": ours})]
        if ours is None or r_own is None or abs(r_own - ours) <= 1e-9 * ours:
            problems.append(f"{case['name']}: fisher.test gives {r_own!r}, the sum of statement "
                            f"5 is {ours!r}: statement 8 says they differ")
    print(f"tables larger than 2 x 2: {len(larger)}; with a table just above the observed "
          f"probability, where fisher.test is looser: {looser}")
    if looser < 2:
        problems.append("no vector shows what statement 8 says of fisher.test")
    return problems


def fisher_limit(tmp_path) -> list[str]:
    """Statement 6 in R: more tables than the limit are refused, not approximated."""
    need_r()
    table = [[3, 1, 2], [4, 0, 5], [1, 2, 6]]
    case = {"name": "limit", "input": {"table": table}}
    found = rengine.run_vectors(ROOT, tmp_path / "under", [
        {"method": "test.fisher.exact", "cases": [case]}])
    problems = differences({"p_value": methods.fisher_exact_p(table)},
                           found[("test.fisher.exact", 0)])
    try:
        rengine.run_vectors(ROOT, tmp_path / "over", [{"method": "test.fisher.exact", "cases": [
            {"name": "limit", "input": {"table": table, "max_tables": 50}}]}])
    except rengine.REngineError as error:
        said = [line for line in str(error).splitlines() if "tables to sum" in line]
        print(f"R, with a limit of 50 tables: {said[0] if said else error}")
        if "more than 50 tables to sum" not in str(error):
            problems.append(f"the R implementation fails for another reason: {error}")
    else:
        problems.append("the R implementation sums more tables than its limit")
    return problems


def _file(method: str) -> dict:
    return next(file for file in vector_files() if file["method"] == method)


def _seen(file: dict, cases: list[dict]) -> int:
    """How many cases the vectors of `file` see differ, through the Python implementation."""
    return sum(bool(differences(case["expected"], python_result(file["method"], changed)))
               for case, changed in zip(file["cases"], cases, strict=True))


def _tied_censored(case: dict) -> list[int]:
    """The places of the censored records whose time is also an event time."""
    time, censor = case["input"]["time"], case["input"]["censor"]
    events = {t for t, c in zip(time, censor, strict=True) if t is not None and c == 0}
    return [i for i, (t, c) in enumerate(zip(time, censor, strict=True))
            if t in events and c not in (None, 0)]


def _with(case: dict, **given) -> dict:
    return dict(case, input={**case["input"], **given})


def _censored_before(case: dict) -> dict:
    """The plant "a censored record at an event time not at risk at it": each such record
    moved half a unit earlier, so that it leaves the risk set before the event. A record at
    time 0 stays: a time is never negative (statement 1), so the plant cannot reach it."""
    moved = set(_tied_censored(case))
    return _with(case, time=[t - 0.5 if i in moved and t >= 0.5 else t
                             for i, t in enumerate(case["input"]["time"])])


def survival(tmp_path) -> list[str]:
    """Issue #32: the ties of the Cox model, the curve data, the planted defects.

    The ties: on records with tied event times every pair of the three values
    of the option ties gives a different hazard ratio, and without tied event
    times they agree (model.cox_ph, statement 3). The curve data
    (estimate.km_product_limit, statement 4): the rows of the Python and R
    implementations and of the exact oracle are the same multiset per time
    (specfirst.machine.kmdata), though the two implementations list the rows of
    a tied time in opposite orders, so that a comparison by place fails. The
    planted defects (rule R5), each in the inputs or the options, never in the
    implementations, must be seen by the vectors: the transform or the level
    always the default; a censored record at an event time not at risk at it,
    or counted as an event; the log-rank test never stratified.
    """
    problems = []
    km, logrank, cox = (_file(name) for name in (
        "estimate.km_product_limit", "test.logrank", "model.cox_ph"))
    problems += options_used(km)

    # The ties of the Cox model.
    by_data: dict[str, dict[str, dict]] = {}
    for case in cox["cases"]:
        options = dict(case.get("options") or {})
        ties = options.pop("ties", "breslow")
        by_data.setdefault(json.dumps([case["input"], options], sort_keys=True), {})[ties] = case
    apart = together = 0
    for cases in by_data.values():
        if len(cases) < 2:
            continue
        tied = any(len([1 for t, c in zip(case["input"]["time"], case["input"]["censor"],
                                           strict=True) if t == u and c == 0]) > 1
                   for case in cases.values() for u in set(case["input"]["time"]))
        ratios = {ties: case["expected"]["hazard_ratio"] for ties, case in cases.items()}
        for a, b in [(a, b) for a in ratios for b in ratios if a < b]:
            for group, value in ratios[a].items():
                other = ratios[b][group]
                if value is None or other is None:
                    continue
                differ = abs(value - other) > 1e-6 * max(abs(value), abs(other))
                if differ != tied:
                    problems.append(f"model.cox_ph: ties {a} and {b} give hazard ratios "
                                    f"{value!r} and {other!r} for {group}"
                                    + (" on tied event times" if tied else " without ties"))
        if tied and len(cases) == 3:
            apart += 1
        if not tied:
            together += 1
    print(f"model.cox_ph: {apart} data sets with tied event times under all three ties, "
          f"{together} without ties under two or more")
    if not apart or not together:
        problems.append("model.cox_ph: no vectors show the ties apart and together")

    # The curve data, compared as multisets per time.
    curve_cases = [{"name": case["name"], "input": case["input"]} for case in km["cases"]]
    need_r()
    in_r = rengine.run_vectors(ROOT, tmp_path / "km_curve",
                               [{"method": "km_curve", "cases": curve_cases}])
    reordered = 0
    for index, case in enumerate(km["cases"]):
        given = case["input"]
        python_rows = kmdata.rows(methods.km_curve(given["time"], given["censor"]))
        exact_rows = kmdata.rows(oracle_survival.curve_rows(given["time"], given["censor"]))
        found = in_r[("km_curve", index)]
        r_rows = [] if not found["time"] else [
            {"group": "", "time": found["time"][k],
             "mark": "event" if found["event"][k] == 1 else "censored",
             "count": found["count"][k], "s": found["s"][k], "n": found["n"][k]}
            for k in sorted(found["time"], key=int)]
        for who, rows in (("Python", python_rows), ("R", r_rows)):
            problems += [f"curve data, {case['name']}: {who}: {problem}"
                         for problem in kmdata.problems(rows, exact_rows)]
        places = [(row["time"], row["mark"]) for row in python_rows]
        if places != [(row["time"], row["mark"]) for row in r_rows]:
            reordered += 1
    print(f"curve data: {len(km['cases'])} cases, the rows of a tied time in another order "
          f"in R in {reordered}")
    if not reordered:
        problems.append("curve data: no case has the rows of a tied time in another order")
    tied_case = next(case for case in km["cases"] if _tied_censored(case))
    given = tied_case["input"]
    honest = kmdata.rows(methods.km_curve(given["time"], given["censor"]))
    as_event = [0 if i in _tied_censored(tied_case) else c for i, c in enumerate(given["censor"])]
    moved = [dict(row, time=row["time"] - 0.5) if row["mark"] == "censored" else row
             for row in honest]
    for name, rows in (("a censored record counted as an event",
                        kmdata.rows(methods.km_curve(given["time"], as_event))),
                       ("the censored rows moved to another time", moved)):
        seen = kmdata.problems(rows, honest)
        print(f"planted in the curve data: {name}: {len(seen)} times differ")
        if not seen:
            problems.append(f"curve data: kmdata does not see {name}")

    # The planted defects of the Kaplan-Meier estimate and the log-rank test.
    plants = []
    for option, fixed in (("ci_transform", "log_log"), ("confidence_level", 95)):
        plants.append((km, f"{option} always {fixed}",
                       [dict(case, options={**(case.get("options") or {}), option: fixed})
                        for case in km["cases"]]))
    plants.append((km, "a censored record at an event time not at risk at it",
                   [_censored_before(case) for case in km["cases"]]))
    plants.append((km, "a censored record at an event time counted as an event",
                   [_with(case, censor=[0 if i in set(_tied_censored(case)) else c
                                        for i, c in enumerate(case["input"]["censor"])])
                    for case in km["cases"]]))
    plants.append((logrank, "never stratified",
                   [dict(case, options={**(case.get("options") or {}), "strata": []})
                    for case in logrank["cases"]]))
    plants.append((logrank, "a censored record at an event time not at risk at it",
                   [_censored_before(case) for case in logrank["cases"]]))
    for file, name, cases in plants:
        seen = _seen(file, cases)
        print(f"planted: {file['method']}, {name}: {seen} cases differ")
        if not seen:
            problems.append(f"{file['method']}: the vectors do not see {name}")
    return problems


CASES = {"python-vectors": python_vectors, "r-vectors": r_vectors,
         "exact-arithmetic": exact_arithmetic, "fisher-r": fisher_r,
         "fisher-limit": fisher_limit, "model-vectors": model_vectors, "survival": survival}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_methods(case, tmp_path):
    print(f"\n--- {case}")
    problems = CASES[case](tmp_path)
    assert not problems, "\n".join(problems)


# Statements no vector can exercise, because they are about which results an
# analysis references, not about arithmetic. tests/unit/test_ard.py has them.
NOT_IN_VECTORS = {"percent.subjects": {2, 3}}


def test_every_operation_and_every_statement_has_a_vector():
    for file in vector_files():
        method = registry.load(ROOT).methods[file["method"]]
        seen = {name for case in file["cases"] for name in case["expected"]}
        assert seen == set(method.operations), file["method"]
        for case in file["cases"]:
            assert set(case) <= {"name", "statements", "input", "options", "expected", "source"}
            assert all(1 <= number <= len(method.semantics) for number in case["statements"])
        cited = {number for case in file["cases"] for number in case["statements"]}
        wanted = set(range(1, len(method.semantics) + 1)) - NOT_IN_VECTORS.get(method.id, set())
        assert cited >= wanted, (
            f"{file['method']}: no vector for statement {sorted(wanted - cited)}")
