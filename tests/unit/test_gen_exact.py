"""Fisher's exact test of the reference (specfirst.gen.exact).

The p-value is held to R's fisher.test (vectors run once, written below with
their command and output), to scipy on 2 x 2 tables, and to a sum over every
table written out in this file in exact fractions. Each check fails on a
planted defect (rule R5): ties left out, no allowance, too wide an
allowance, a one-sided sum, empty rows kept, tables lost by the walk.
"""

from __future__ import annotations

import ast
import itertools
import math
import random
import time
from fractions import Fraction
from pathlib import Path

import pytest
from scipy.stats import fisher_exact

from specfirst.gen import exact

REL = 1e-9  # relative agreement with R and with scipy
# FEXACT's tolerance (`tol` in R's fexact.c, on logarithms), taken as a relative excess.
FEXACT_EXCESS = Fraction(345254, 10**12)

# The vectors of R: (name, table, p-value as R printed it). Run once, on 2026-12-09, under
# WSL in the checkout, with R 4.6.2 (2026-10-29), the pinned system R. The command:
#
#   cd /mnt/d/trial_work/specfirst-gen || exit 1
#   Rscript -e '
#   t <- list(
#     r2x2 = rbind(c(3, 1), c(1, 3)),
#     r2x2_ties = rbind(c(3, 3), c(3, 3)),
#     r2x2_zero = rbind(c(0, 5), c(6, 2)),
#     r2x2_150 = rbind(c(17, 58), c(6, 69)),
#     r2x3_ties = rbind(c(2, 1, 1), c(1, 2, 1)),
#     r3x2 = rbind(c(5, 0), c(2, 3), c(1, 6)),
#     r2x4 = rbind(c(4, 1, 0, 3), c(1, 5, 2, 2)),
#     r3x3 = rbind(c(3, 1, 0), c(1, 4, 2), c(0, 2, 5)),
#     r3x3_ties = rbind(c(2, 1, 0), c(0, 2, 1), c(1, 0, 2)),
#     r3x4 = rbind(c(2, 0, 3, 1), c(1, 4, 0, 2), c(3, 1, 2, 0)),
#     r4x4 = rbind(c(2, 1, 0, 1), c(0, 3, 1, 0), c(1, 0, 2, 2), c(1, 1, 0, 3)),
#     r4x3_zeros = rbind(c(0, 3, 1), c(4, 0, 0), c(1, 1, 5), c(0, 2, 2)),
#     zero_row = rbind(c(3, 0, 2), c(0, 0, 0), c(1, 4, 2)),
#     zero_column = rbind(c(2, 0, 3), c(4, 0, 1), c(1, 0, 5)),
#     zero_row_and_column = rbind(c(0, 0, 0), c(5, 0, 1), c(2, 0, 6)),
#     sex_by_arm = rbind(c(28, 24, 22), c(22, 26, 28)),
#     race_by_arm = rbind(c(33, 30, 31, 29), c(4, 6, 3, 5), c(1, 1, 3, 4)),
#     age_by_arm = rbind(c(18, 15, 20), c(22, 25, 19), c(10, 10, 11)),
#     near_tie_2x2 = rbind(c(4471, 4669), c(4245, 4431)),
#     near_miss_2x2 = rbind(c(2587, 2801), c(2345, 2537)),
#     wider_2x3 = rbind(c(0, 1, 25), c(25, 17, 41)),
#     wider_2x3_b = rbind(c(2, 21, 19), c(30, 43, 5)))
#   cat(R.version.string, "\n")
#   for (k in names(t)) cat(k, sprintf("%.17g", fisher.test(t[[k]], workspace = 2e7)$p.value),
#                           "\n")'
#
# Its output, pasted below: "R version 4.6.2 (2026-10-29)", then one line per table.
# near_tie_2x2: one table is more probable than the observed one by a relative 5.0e-8, and
# counts. near_miss_2x2: one is more probable by 1.5e-7, and does not count.
R_VECTORS = [
    ("r2x2", [[3, 1], [1, 3]], 0.4857142857142856),
    ("r2x2_ties", [[3, 3], [3, 3]], 1.0),
    ("r2x2_zero", [[0, 5], [6, 2]], 0.020979020979020973),
    ("r2x2_150", [[17, 58], [6, 69]], 0.021904724747807483),
    ("r2x3_ties", [[2, 1, 1], [1, 2, 1]], 0.99999999999999911),
    ("r3x2", [[5, 0], [2, 3], [1, 6]], 0.0166598107774578),
    ("r2x4", [[4, 1, 0, 3], [1, 5, 2, 2]], 0.12073220896750243),
    ("r3x3", [[3, 1, 0], [1, 4, 2], [0, 2, 5]], 0.046550345079756784),
    ("r3x3_ties", [[2, 1, 0], [0, 2, 1], [1, 0, 2]], 0.29285714285714171),
    ("r3x4", [[2, 0, 3, 1], [1, 4, 0, 2], [3, 1, 2, 0]], 0.10257441217193426),
    ("r4x4", [[2, 1, 0, 1], [0, 3, 1, 0], [1, 0, 2, 2], [1, 1, 0, 3]], 0.21926346296094082),
    ("r4x3_zeros", [[0, 3, 1], [4, 0, 0], [1, 1, 5], [0, 2, 2]], 0.0052682096025748627),
    ("zero_row", [[3, 0, 2], [0, 0, 0], [1, 4, 2]], 0.21212121212121166),
    ("zero_column", [[2, 0, 3], [4, 0, 1], [1, 0, 5]], 0.13898601398601418),
    ("zero_row_and_column", [[0, 0, 0], [5, 0, 1], [2, 0, 6]], 0.1025641025641027),
    ("sex_by_arm", [[28, 24, 22], [22, 26, 28]], 0.51964884417597501),
    ("race_by_arm", [[33, 30, 31, 29], [4, 6, 3, 5], [1, 1, 3, 4]], 0.67277678475560465),
    ("age_by_arm", [[18, 15, 20], [22, 25, 19], [10, 10, 11]], 0.81187350187468776),
    ("near_tie_2x2", [[4471, 4669], [4245, 4431]], 1.0),
    ("near_miss_2x2", [[2587, 2801], [2345, 2537]], 0.98422623077914595),
]
TIES = ("r2x2_ties", "r2x3_ties", "r3x3_ties")
# Tables larger than 2 x 2 in which one table is more probable than the observed one by a
# relative excess between 1e-7 and FEXACT's 3.45e-7: R counts it (FEXACT), this module does
# not (the registry entry's statement 8). (name, table, R's p-value, the table R counts.)
# A note only (base, 2026-12-09; no backlog item): that is R's own fisher.test, whose
# p-value is 6 to 10 percent above this module's here. The machine's R engine
# (r/specfirstr/R/methods.R) gives fisher.test 2 x 2 tables only and sums a larger table
# itself with the registry's 1e-7, so the two engines agree (R11) and so does this module.
R_WIDER = [
    ("wider_2x3", [[0, 1, 25], [25, 17, 41]], 2.2323662737778444e-05,
     [[6, 12, 8], [19, 6, 58]]),
    ("wider_2x3_b", [[2, 21, 19], [30, 43, 5]], 3.5765143044234528e-08,
     [[17, 8, 17], [15, 56, 7]]),
]
# Every 2 x 2 table of at most 12 subjects whose rows and columns all have a total, and
# a few larger ones.
SCIPY_SWEEP = [[[a, b], [c, d]]
               for a, b, c, d in itertools.product(range(13), repeat=4)
               if a + b + c + d <= 12 and min(a + b, c + d, a + c, b + d) > 0]
SCIPY_TABLES = SCIPY_SWEEP + [[[45, 30], [30, 45]], [[17, 58], [6, 69]], [[0, 86], [5, 79]],
                              [[120, 3], [98, 12]], [[2587, 2801], [2345, 2537]]]
# Tables without a test: fewer than two rows or two columns with a total.
NO_TEST = [[[0, 0], [3, 4]], [[5], [3]], [[0, 0], [0, 0]], [[0, 3, 0], [0, 4, 0]],
           [[2, 0], [0, 0]]]


def _r_misses(vectors) -> list[str]:
    """The names of the vectors of R that the module does not give to a relative REL."""
    misses = []
    for name, table, expected in vectors:
        found = exact.fisher_p(table)
        if found is None or abs(found - expected) > REL * expected:
            misses.append(name)
    return misses


def _scipy_misses(tables) -> list[list[list[int]]]:
    """The 2 x 2 tables on which the module and scipy differ by more than a relative REL."""
    misses = []
    for table in tables:
        expected = float(fisher_exact(table, alternative="two-sided").pvalue)
        found = exact.fisher_p(table)
        if found is None or abs(found - expected) > REL * expected:
            misses.append(table)
    return misses


def _every_table(row_totals, column_totals):
    """Every table with these totals, row by row: the test's own enumeration."""
    if len(row_totals) == 1:
        yield [list(column_totals)]
        return
    first, *rest = row_totals
    for row in itertools.product(*(range(min(first, total) + 1) for total in column_totals)):
        if sum(row) == first:
            left = [total - count for total, count in zip(column_totals, row, strict=True)]
            for others in _every_table(rest, left):
                yield [list(row), *others]


def _oracle(table) -> float:
    """The p-value by the definition, in exact fractions, over every table."""
    row_totals = [sum(row) for row in table]
    column_totals = [sum(column) for column in zip(*table, strict=True)]
    margins = math.prod(math.factorial(total) for total in row_totals + column_totals)
    whole = math.factorial(sum(row_totals))

    def chance(cells) -> Fraction:
        return Fraction(margins, whole * math.prod(math.factorial(count)
                                                   for row in cells for count in row))

    limit = chance(table) * (1 + Fraction(1, 10**7))
    return float(sum(p for cells in _every_table(row_totals, column_totals)
                     if (p := chance(cells)) <= limit))


def _random_tables() -> list[list[list[int]]]:
    """Seeded small tables with a test, from 2 x 2 to 4 x 4 and up to 12 subjects."""
    stream = random.Random(48)
    tables = []
    while len(tables) < 60:
        rows, columns = stream.randint(2, 4), stream.randint(2, 4)
        table = [[stream.choice((0, 0, 1, 1, 2, 3, 4)) for _ in range(columns)]
                 for _ in range(rows)]
        kept = exact.without_empty(table)
        if sum(map(sum, table)) <= 12 and len(kept) > 1 and len(kept[0]) > 1:
            tables.append(table)
    return tables


def _oracle_misses(tables) -> list[list[list[int]]]:
    """The tables on which the module is not the exact sum, rounded once."""
    return [table for table in tables
            if exact.fisher_p(table) != _oracle(exact.without_empty(table))]


def _misses_with_every_table_counted(tables) -> list[list[list[int]]]:
    """The tables whose p-value is not exactly 1 when every table counts.

    The sum of W over every table is M, so the walk visits each table once
    exactly when this list is empty.
    """
    return [table for table in tables if exact.fisher_p(table) != 1.0]


# ---- the checks ------------------------------------------------------------------------


def test_the_p_values_of_r():
    assert _r_misses(R_VECTORS) == []


def test_scipy_on_2_x_2_tables():
    assert len(SCIPY_SWEEP) > 1000
    assert _scipy_misses(SCIPY_TABLES) == []


def test_the_sum_over_every_table_in_exact_fractions():
    assert _oracle_misses(_random_tables()) == []


def test_the_walk_visits_every_table_once(monkeypatch):
    monkeypatch.setattr(exact, "_largest_counted", lambda observed: 10**400)
    tables = [table for _, table, _ in R_VECTORS if sum(map(sum, table)) < 200]
    assert _misses_with_every_table_counted(tables + _random_tables()) == []


@pytest.mark.parametrize("name, table, r_value, counted", R_WIDER, ids=[v[0] for v in R_WIDER])
def test_r_counts_more_in_a_larger_table_than_this_module(name, table, r_value, counted):
    """FEXACT's allowance is wider: R adds a table that is more probable by 1.9e-7 or 2.5e-7."""
    excess = exact.probability(counted) / exact.probability(table) - 1
    assert Fraction(1, 10**7) < excess < FEXACT_EXCESS
    found = exact.fisher_p(table)
    assert abs(found + float(exact.probability(counted)) - r_value) <= REL * r_value
    assert found < 0.95 * r_value


def test_scipy_allows_a_smaller_excess_than_r():
    """scipy's own allowance is a relative 1e-14: it leaves out the near tie that R counts."""
    table = [[4471, 4669], [4245, 4431]]
    mode = [[4472, 4668], [4244, 4432]]
    excess = exact.probability(mode) / exact.probability(table) - 1
    assert 0 < excess < Fraction(1, 10**7)
    assert exact.fisher_p(table) == 1.0
    found = float(fisher_exact(table, alternative="two-sided").pvalue)
    assert abs(found - (1 - float(exact.probability(mode)))) <= 1e-9


def test_a_table_without_a_test_gives_none():
    assert [exact.fisher_p(table) for table in NO_TEST] == [None] * len(NO_TEST)
    assert [exact.walk_size(table) for table in NO_TEST] == [0] * len(NO_TEST)


@pytest.mark.parametrize("table", [[], [[]], [[1, 2], [3]], [[1, -1], [2, 3]],
                                   [[1.0, 2], [3, 4]], [[True, 2], [3, 4]], [["1", 2], [3, 4]]])
def test_a_table_that_is_not_one_of_counts_is_refused(table):
    with pytest.raises(ValueError):
        exact.fisher_p(table)


def test_the_orientation_and_the_order_do_not_change_the_p_value():
    table = [[2, 0, 3, 1], [1, 4, 0, 2], [3, 1, 2, 0]]
    turned = [list(column) for column in zip(*table, strict=True)]
    shuffled = [row[::-1] for row in table[::-1]]
    assert exact.fisher_p(table) == exact.fisher_p(turned) == exact.fisher_p(shuffled)


# ---- the bound -------------------------------------------------------------------------


def test_a_large_table_fails_at_once():
    table = [[20] * 6 for _ in range(6)]
    start = time.perf_counter()
    with pytest.raises(exact.TableTooLarge, match="too large for an exact sum"):
        exact.fisher_p(table)
    # The size comes from the margins alone: a few milliseconds, with room for a busy machine.
    assert time.perf_counter() - start < 2.0
    assert exact.walk_size(table) > exact.MAX_TABLES


def test_a_lowered_bound_refuses_a_mid_size_table():
    table = [[18, 15, 20], [22, 25, 19], [10, 10, 11]]
    with pytest.raises(exact.TableTooLarge, match=r"too large for an exact sum.*100000"):
        exact.fisher_p(table, max_tables=100_000)


def test_walk_size_tells_in_advance_whether_a_table_is_within_the_bound():
    table = [[33, 30, 31, 29], [4, 6, 3, 5], [1, 1, 3, 4]]
    size = exact.walk_size(table)
    assert 0 < size <= exact.MAX_TABLES
    with pytest.raises(exact.TableTooLarge):
        exact.fisher_p(table, max_tables=size - 1)
    assert abs(exact.fisher_p(table, max_tables=size) - 0.67277678475560465) <= REL


def test_the_module_shares_no_code_with_the_machine():
    """Standard library only: no machine, yamaa, compiler, registry, numpy or scipy."""
    source = Path(exact.__file__).read_text(encoding="ascii")
    imported = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module)
    assert imported <= {"__future__", "bisect", "collections.abc", "fractions", "itertools",
                        "math", "operator"}


# ---- planted defects (R5) --------------------------------------------------------------


def test_the_checks_find_ties_left_out(monkeypatch):
    """Strictly less probable than the observed table: the observed one and its ties go."""
    monkeypatch.setattr(exact, "_largest_counted", lambda observed: observed - 1)
    assert set(TIES) <= set(_r_misses(R_VECTORS))
    assert _scipy_misses(SCIPY_SWEEP)
    assert _oracle_misses(_random_tables())


def test_the_checks_find_a_missing_allowance(monkeypatch):
    """Exact ties only, without the allowance of 1e-7: the near tie of R no longer counts."""
    monkeypatch.setattr(exact, "RELATIVE_EXCESS", Fraction(0))
    assert _r_misses(R_VECTORS) == ["near_tie_2x2"]


def test_the_checks_find_too_wide_an_allowance(monkeypatch):
    """FEXACT's allowance for every table: R's 2 x 2 near miss counts, and no other vector moves."""
    monkeypatch.setattr(exact, "RELATIVE_EXCESS", FEXACT_EXCESS)
    assert _r_misses(R_VECTORS) == ["near_miss_2x2"]


def test_the_checks_find_a_one_sided_sum(monkeypatch):
    """The lower tail of a 2 x 2 table alone, a plausible slip for a two-sided test."""

    def one_sided(table, max_tables=exact.MAX_TABLES):
        (a, b), (c, d) = table
        return float(sum(exact.probability([[x, a + b - x], [a + c - x, d - a + x]])
                         for x in range(max(0, a - d), a + 1)))

    monkeypatch.setattr(exact, "fisher_p", one_sided)
    two_by_two = [vector for vector in R_VECTORS
                  if len(vector[1]) == len(vector[1][0]) == 2 and sum(map(sum, vector[1])) < 200]
    assert _r_misses(two_by_two) == ["r2x2", "r2x2_ties", "r2x2_zero", "r2x2_150"]
    assert _scipy_misses(SCIPY_SWEEP)


def test_the_checks_find_empty_rows_kept(monkeypatch):
    """Rows and columns without a total kept: a table of one row gets a p-value of 1."""
    keep = exact.without_empty

    def kept(table):
        keep(table)  # the counts are still checked
        return [list(row) for row in table]

    monkeypatch.setattr(exact, "without_empty", kept)
    assert [exact.fisher_p(table) for table in NO_TEST] != [None] * len(NO_TEST)


def test_the_check_of_every_table_finds_a_lost_table(monkeypatch):
    """A walk that never fills a cell to the brim loses tables: the sum is below M."""
    fillings = exact._fillings

    def lossy(total, room):
        return ((filling, weight) for filling, weight in fillings(total, room)
                if not 0 < room[0] == filling[0])

    monkeypatch.setattr(exact, "_largest_counted", lambda observed: 10**400)
    monkeypatch.setattr(exact, "_fillings", lossy)
    assert _misses_with_every_table_counted([[[3, 1], [1, 3]], [[2, 0, 3, 1], [1, 4, 0, 2]]])
