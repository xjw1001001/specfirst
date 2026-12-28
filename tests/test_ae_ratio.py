"""Independent binomial risks, with invented counts only."""

from math import inf, nan

import pytest

from specfirst.ae.ratio import risk_ratio


@pytest.mark.parametrize("counts, confidence, expected", [
    ((7, 31, 4, 27), 0.95, (1.524193548387097, 0.5297636421275285, 4.544100399838879)),
    ((1, 122, 3, 119), 0.90, (0.325136612021858, 0.0601691506252302, 1.745440996306682)),
    ((23, 27, 8, 31), 0.99, (3.300925925925926, 1.615835787993980, 7.798400933316110)),
    ((1, 10**8, 81, 99), 0.95, (1.222222222222222e-8, 2.154166015315526e-9, 6.935217266646433e-8)),
    ((12, 12, 3, 14), 0.95, (14 / 3, 2.078160423557591, 13.46979962414313)),
    ((12, 12, 0, 14), 0.95, (inf, 4.504277694978925, inf)),
    ((0, 25, 8, 31), 0.95, (0, 0, 0.5452618879362294)),
    ((0, 27, 1, 31), 0.95, (0, 0, 4.358714751505033)),
    ((1, 1, 0, 1), 0.95, (inf, 0.2603177716270058, inf)),
])
def test_corrected_score_limits(counts, confidence, expected):
    # Independent decimal bisections: first solve the log-likelihood derivative
    # for p0 on [0, min(1, 1/R)], then solve the signed score for each limit.
    assert risk_ratio(*counts, confidence) == pytest.approx(expected, rel=1e-11, abs=0)


def test_both_risks_one():
    # When R < 1 the restricted risks are (R, 1), giving a closed-form limit.
    correction = 1.959963984540054**2 * 26 / 25
    expected = (1, 12 / (12 + correction), (14 + correction) / 14)
    assert risk_ratio(12, 12, 14, 14) == pytest.approx(expected, rel=1e-12)


def test_reverse_comparison_inverts_and_exchanges_limits():
    point, low, high = risk_ratio(3, 19, 7, 13)
    assert risk_ratio(7, 13, 3, 19) == pytest.approx((1 / point, 1 / high, 1 / low))


def test_pooled_risk_rounding_to_one_does_not_erase_the_only_failure():
    size = 2**53 - 1
    point, low, high = risk_ratio(size - 1, size, size, size)
    assert 0 < low < point < high


@pytest.mark.parametrize("counts", [
    (0, 12, 0, 17), (0, 0, 1, 2), (1, 2, 0, 0), (1, -2, 1, 2),
    (-1, 4, 1, 4), (1, 4, -1, 4), (5, 4, 1, 4), (1, 4, 5, 4),
    (1.5, 4, 1, 4), (1, 4, True, 4), (1, nan, 1, 4), (1, 4, 1, "4"),
])
def test_undefined_ratio_or_invalid_counts(counts):
    with pytest.raises(ValueError):
        risk_ratio(*counts)


@pytest.mark.parametrize("confidence", [0, 1, -0.5, 1.1, nan, inf, "0.95", None])
def test_invalid_confidence(confidence):
    with pytest.raises(ValueError):
        risk_ratio(1, 4, 2, 4, confidence)
