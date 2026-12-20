"""real-4, S-lab3 (asked by real-4d, 2026-12-16): rule R11 near zero, for summary.continuous
(ADR-002, amendment of 2026-12-16 by real-4).

A mean that is 0 in exact arithmetic has no relative scale: the two engines' floating error
gives two values near 1e-16 whose relative difference is large. A result of
summary.continuous now also agrees when its absolute difference is within 1e-9 times the
scale of its cell: the largest absolute value among the results of the same analysis,
groups and method, over both engines' rows, but those the registry declares integer (the
count `n`; `results.counts_of`, which the caller gives). A count itself takes no floor (the
final review of real-4, M1): it agrees within the relative allowance only. Every other
method stays relative only, and without the counts no result has a floor. The two values
of the mean are those
of real-4d's case (14-6.01, our two engines; the CSR prints neither); every other value is
invented, the SD of that case's cell too (rule 4: the CSR prints it).
"""

from __future__ import annotations

import toy_results as toy

from specfirst.machine import ars, registry, results

PY_MEAN, R_MEAN = -1.9466924267400004e-16, -1.9504424763634296e-16  # real-4d's case
CELL = {"n": 12, "sd": 0.21, "median": 0.0, "q1": -0.1, "q3": 0.1, "min": -0.4, "max": 0.5}
COUNTS = frozenset({"M_n"})  # the operation bound to summary.continuous's integer result
MEAN = "ard:A_CHG/M_mean/Arm_P"


def row(op: str, value, method: str = "summary.continuous", analysis: str = "A_CHG",
        arm: str = "Arm_P") -> dict:
    return {"id": f"ard:{analysis}/M_{op}/{arm}", "analysis_id": analysis,
            "operation_id": f"M_{op}", "group1_groupingId": "ARM", "group1_groupId": arm,
            "method_id": method, "method_options_hash": "h", "raw_value": value}


def engines(mean_py, mean_r, cell: dict | None = None, method: str = "summary.continuous",
            r_cell: dict | None = None) -> tuple[dict, dict]:
    """The rows of one cell in both engines: the same values but the mean's."""
    cell = CELL if cell is None else cell
    python = {r["id"]: r for r in [row(op, value, method) for op, value in cell.items()]
              + [row("mean", mean_py, method)]}
    other = cell if r_cell is None else r_cell
    r = {r["id"]: r for r in [row(op, value, method) for op, value in other.items()]
         + [row("mean", mean_r, method)]}
    return python, r


def agree(python: dict, r: dict, counts=COUNTS) -> tuple[list[str], list[str]]:
    return results.agreement(python, r, counts=counts)


def test_a_mean_of_zero_agrees_within_the_floor_of_its_cell():
    """Today's case: a cell of n, mean and SD (no minimum or maximum), a mean of changes that
    sum to 0. Relative difference 1.9e-03, absolute 3.75e-19; the floor 1e-9 times the SD."""
    _, problems = agree(*engines(PY_MEAN, R_MEAN, {"n": 73, "sd": 10.0}), counts=None)
    assert len(problems) == 1 and "relative difference 1.9e-03" in problems[0]
    lines, problems = agree(*engines(PY_MEAN, R_MEAN, {"n": 73, "sd": 10.0}))
    assert problems == []
    assert lines == ["engines: 3 results in both, 0 disagree; largest relative difference "
                     "0.0e+00 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its "
                     "cell (largest 3.8e-20 of it)"]
    lines, problems = agree(*engines(PY_MEAN, R_MEAN))
    assert problems == [] and lines[0].endswith("(largest 7.5e-19 of it)")


def test_the_line_is_unchanged_when_no_result_needs_the_floor():
    lines, problems = agree(*engines(0.25, 0.25 * (1 + 5e-10)))
    assert problems == [] and lines == [
        "engines: 8 results in both, 0 disagree; largest relative difference 5.0e-10 "
        "(allowed 1e-09)"]


def test_without_the_counts_no_result_has_a_floor():
    _, problems = agree(*engines(PY_MEAN, R_MEAN), counts=None)
    assert len(problems) == 1 and "relative difference 1.9e-03" in problems[0]
    _, problems = agree(*engines(PY_MEAN, R_MEAN), counts=frozenset())
    assert problems == []  # with counts given, even none, the floor holds


def test_a_statistic_off_by_more_than_the_floor_disagrees():
    """A planted engine defect at 1e-6 of the cell's scale (0.5)."""
    _, problems = agree(*engines(0.0, 0.5e-6))
    assert len(problems) == 1 and problems[0].startswith(f"{MEAN}: Python 0.0, R 5e-07")


def test_p_values_stay_relative_only():
    cell = {"statistic": 70.0, "df": 4.0}
    _, problems = agree(*engines(1e-12, 2e-12, cell, method="test.fisher.exact"))
    assert len(problems) == 1 and "relative difference 5.0e-01" in problems[0]


def test_a_large_count_does_not_widen_the_floor():
    """n is a count: with it in the scale, the floor would be 1e9 * 1e-9 = 1."""
    cell = {"n": 10**9, "sd": 1e-8, "min": -1e-8, "max": 1e-8}
    _, problems = agree(*engines(1e-16, 3e-16, cell))
    assert len(problems) == 1 and problems[0].startswith(f"{MEAN}: Python 1e-16, R 3e-16")


def test_whole_valued_results_keep_their_place_in_the_scale():
    """A minimum and a maximum that are whole (data of integers) are no counts."""
    _, problems = agree(*engines(PY_MEAN, R_MEAN, {"n": 12, "min": -1, "max": 1}))
    assert problems == []


def test_a_cell_of_the_statistic_alone_gets_no_wider_than_relative():
    _, problems = agree(*engines(1e-16, 2e-16, {"n": 3}))
    assert len(problems) == 1 and "relative difference 5.0e-01" in problems[0]


def test_the_scale_is_taken_over_both_engines():
    """The other results of the cell missing in one engine: those rows disagree, but the mean
    is held to the same floor whichever engine is read first."""
    python, r = engines(PY_MEAN, R_MEAN, r_cell={**CELL, "max": None, "min": None, "sd": None,
                                                  "q1": None, "q3": None})
    for first, second in ((python, r), (r, python)):
        _, problems = agree(first, second)
        assert problems and not any(problem.startswith(f"{MEAN}:") for problem in problems)


def test_another_method_near_zero_stays_relative_only():
    _, problems = agree(*engines(PY_MEAN, R_MEAN, {"n": 12, "max": 0.5},
                                 method="percent.subjects"))
    assert len(problems) == 1 and problems[0].startswith(f"{MEAN}:")


def test_the_counts_are_the_operations_the_registry_declares_integer(root):
    known = registry.load(root)
    binding = ars.bind(ars.index(toy.event_data()), known, {})
    counts = results.counts_of(binding, known)
    assert {"M_CONT_n", "M_N_n"} <= counts
    assert not counts & {"M_CONT_mean", "M_CONT_sd", "M_CONT_min", "M_CONT_max"}
    assert all(known.operation(*binding.operations[op])["result"] == "integer" for op in counts)


def test_an_integer_result_by_another_name_is_a_count_too(root):
    """The registry declares results integer by more names than `n` (the survival entry's
    events and censored): what counts is the declaration, not the name."""
    known = registry.load(root)
    binding = ars.Binding(operations={"OP_N": ("summary.continuous", "n"),
                                      "OP_MEAN": ("summary.continuous", "mean"),
                                      "OP_EVENTS": ("estimate.km_product_limit", "n_events")},
                          options={})
    assert results.counts_of(binding, known) == {"OP_N", "OP_EVENTS"}


def test_a_count_off_by_one_in_a_cell_of_scale_2e9_disagrees():
    """The final review of real-4, M1 (ADR-002, after the final review): a count takes no
    floor. In a cell whose largest non-count value is 2e9 the floor is 2; a count `n` of 12
    in one engine and 13 in the other would fall within it, and a count carries no floating
    error. The mean and the SD are equal in both engines here."""
    cell = {"sd": 2e9}
    python = {r["id"]: r for r in [row("n", 12), row("sd", 2e9), row("mean", 1.0)]}
    r = {r["id"]: r for r in [row("n", 13), row("sd", 2e9), row("mean", 1.0)]}
    assert cell["sd"] * 1e-9 >= 1  # the floor would take the difference of the counts
    lines, problems = agree(python, r)
    assert len(problems) == 1 and "ard:A_CHG/M_n/Arm_P" in problems[0], (lines, problems)
    assert "near zero" not in " ".join(lines)
