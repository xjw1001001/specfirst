"""Tests on invented treatment-by-outcome counts."""

from math import comb, exp, sqrt

import pytest

from specfirst.ae import ViewError
from specfirst.ae.association import association
from specfirst.machine import methods


def test_signed_two_by_two():
    # Expected counts (3, 5) in each row. Chi-square survival probabilities
    # for one degree of freedom from two tails of the standard normal.
    result = association([[1, 7], [5, 3]])
    assert set(result) == {
        "pearson", "likelihood_ratio", "continuity_adjusted", "mantel_haenszel",
        "phi", "contingency_coefficient", "cramer_v",
    }
    for key, statistic, p in (
        ("pearson", 64 / 15, 0.0388671038124173),
        ("likelihood_ratio", 4.55668923042472, 0.0327904025594471),
        ("continuity_adjusted", 2.4, 0.121335250358482),
        ("mantel_haenszel", 4, 0.0455002638963584),
    ):
        assert result[key] == pytest.approx({"df": 1, "value": statistic, "p": p}, rel=1e-12)
    assert result["phi"] == result["cramer_v"] == -sqrt(4 / 15)
    assert result["contingency_coefficient"] == pytest.approx(sqrt(4 / 19))
    reversed_arms = association([[5, 3], [1, 7]])
    assert reversed_arms["phi"] == reversed_arms["cramer_v"] == -result["phi"]


def test_continuity_adjustment_cannot_overshoot_independence():
    assert association([[1, 1], [1, 2]])["continuity_adjusted"] == {"df": 1, "value": 0, "p": 1}


def test_small_departure_from_independence_does_not_cancel():
    n = 10**8
    table = [[n + 1, n - 1], [n - 1, n + 1]]
    # G^2 = 4/n + 2/(3*n^3) + ... for these symmetric deviations.
    assert association(table)["likelihood_ratio"]["value"] == pytest.approx(4 / n, rel=1e-12, abs=0)


def test_ordered_categories_with_zero_cells():
    result = association([[3, 0, 1], [0, 2, 1]], fisher=True)
    assert "continuity_adjusted" not in result
    for key, value in (("pearson", 119 / 24), ("likelihood_ratio", 6.788124743566822)):
        assert result[key] == pytest.approx({"df": 2, "value": value, "p": exp(-value / 2)})
    # Correlation of the expanded pairs (0,0) x3, (0,2), (1,1) x2, (1,2).
    assert result["mantel_haenszel"] == pytest.approx(
        {"df": 1, "value": 25 / 17, "p": 0.22525290636064962}
    )
    # Of the 35 subsets of four subjects, the eight tables occur with
    # multiplicities 12, 6, 6, 3, 3, 2, 2 and 1. Both ties must count.
    assert result["fisher"] == pytest.approx({"table_probability": 2 / 35, "exact_p": 5 / 35})
    assert association([[3, 0], [0, 2], [1, 1]], fisher=True) == result


def test_exact_probability_display_boundaries():
    # A log-factorial sum can fall just below a decimal halfway case.
    assert association([[0, 1], [21, 10]], fisher=True)["fisher"]["two_sided_p"] == 11 / 32
    assert association([[0, 1], [1, 30]], fisher=True)["fisher"]["table_probability"] == 31 / 32
    assert association([[0, 1, 0], [15, 10, 6]], fisher=True)["fisher"]["exact_p"] == 17 / 32


@pytest.mark.parametrize("matrix", [
    [[1, 5], [2, 3]], [[1, 0, 2], [2, 3, 4]], [[1, 1, 2, 3], [0, 1, 0, 2]],
])
def test_same_probability_ordering_as_registry(matrix):
    fisher = association(matrix, fisher=True)["fisher"]
    metric = "exact_p" if len(matrix[0]) > 2 else "two_sided_p"
    assert fisher[metric] == pytest.approx(methods.fisher_exact_p(matrix), rel=1e-12, abs=0)


def test_three_by_three_scaling_and_fisher_scope():
    counts = [[1, 2, 0], [0, 4, 1], [3, 1, 0]]
    result = association(counts)
    assert result["pearson"] == pytest.approx(
        {"df": 4, "value": 6.35, "p": 0.17449038455454058}
    )
    assert result["phi"] == pytest.approx(sqrt(6.35 / 12))
    assert result["cramer_v"] == pytest.approx(sqrt(6.35 / 24))
    assert result["mantel_haenszel"]["value"] == pytest.approx(1.1459957476966691)
    with pytest.raises(ViewError, match="Fisher"):
        association(counts, fisher=True)


def test_exact_tails_include_observation_and_two_sided_uses_probability_order():
    # Multiplicities for cell (1, 1) from 0 through 6:
    # 36, 504, 1890, 2520, 1260, 216, 9. The opposite tail contributes 225.
    assert association([[1, 6], [5, 3]], fisher=True)["fisher"] == pytest.approx({
        "cell11_n": 1, "left_p": 540 / 6435, "right_p": 6399 / 6435,
        "table_probability": 504 / 6435, "two_sided_p": 765 / 6435,
    }, rel=1e-12)


def test_extreme_tails_survive_cancellation():
    size = 500
    ways = comb(2 * size, size)
    result = association([[size, 0], [0, size]], fisher=True)
    assert result["fisher"] == pytest.approx({
        "cell11_n": size, "left_p": 1, "right_p": 1 / ways,
        "table_probability": 1 / ways, "two_sided_p": 2 / ways,
    }, rel=1e-10, abs=0)
    assert 0 < result["pearson"]["p"] < 1e-200


@pytest.mark.parametrize("size", [539, 100_000_000])
def test_fisher_refuses_underflow_or_excessive_totals(size):
    with pytest.raises(ViewError, match="Fisher"):
        association([[size, 0], [0, size]], fisher=True)


def test_fisher_request_and_number_of_categories():
    with pytest.raises(ViewError, match="Fisher"):
        association([[1, 1], [1, 1]], fisher="false")
    with pytest.raises(ViewError, match="Fisher"):
        association([[1] * 65, [1] * 65], fisher=True)


def test_balanced_three_categories():
    # Only the mode and the two unit transfers between the two equally
    # large columns have greater weight than this observed unit transfer.
    mode = comb(332, 166) * comb(334, 167)**2
    larger = comb(332, 166) * comb(334, 166)**2
    observed = comb(332, 165) * comb(334, 168) * comb(334, 167)
    total = comb(1000, 500)
    table = [[165, 168, 167], [167, 166, 167]]
    assert association(table, fisher=True)["fisher"] == pytest.approx({
        "table_probability": observed / total,
        "exact_p": (total - mode - 2 * larger) / total,
    }, rel=1e-10)


def test_exact_work_limit_does_not_prevent_asymptotic_tests(monkeypatch):
    table = [[100] * 12, [100] * 12]
    monkeypatch.setattr(methods, "fisher_exact_p", lambda _: pytest.fail("over-budget walk"))
    with pytest.raises(ViewError, match="Fisher"):
        association(table, fisher=True)
    assert association(table)["pearson"]["p"] == 1


def test_budget_includes_every_tied_table(monkeypatch):
    table = [[3, 0, 1], [0, 2, 1]]
    monkeypatch.setattr(methods, "FISHER_MAX_TABLES", 8)
    assert association(table, fisher=True)["fisher"]["exact_p"] == pytest.approx(5 / 35)
    monkeypatch.setattr(methods, "FISHER_MAX_TABLES", 7)
    with pytest.raises(ViewError, match="Fisher"):
        association(table, fisher=True)


@pytest.mark.parametrize("table", [
    None, [], [[], []], [[1, 1]], [[1], [1]], [1, 2], [[1, 2], [2]],
    [[1, 2], [3, -1]], [[1, True], [3, 4]], [[1, 2], [1.0, 4]], [[1, "2"], [3, 4]],
    [[1, 2], [0, 0]], [[1, 0], [2, 0]], [[2**53, 1], [1, 1]],
])
def test_invalid_counts_or_margins(table):
    with pytest.raises(ViewError):
        association(table)
