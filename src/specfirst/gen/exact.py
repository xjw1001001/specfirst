"""Fisher's exact test for an r x c table of counts, calculated by hand.

The demographics table compares the arms with Fisher's exact test
(test.fisher.exact). Property P2 holds every cell of a build to the
reference of its study (specfirst.gen.reference), and the reference shares
no code with the machine (ADR-007, decision 5; ADR-048, decision 5). This
module is the reference's p-value. It is written a second time, with
another walk over the tables than the machine's
(`specfirst.machine.methods.fisher_exact_p` walks row by row and cell by
cell, in logarithms), and in whole numbers. It imports only the standard
library: nothing from the machine, yamaa, the compiler or the method
registry.

What it computes. `fisher_p` gives the two-sided p-value of R's
fisher.test: the sum of the probabilities of every table with the row and
column totals of the observed table whose probability is at most that of
the observed table times 1 + 1e-7 (RELATIVE_EXCESS; R's
`relErr <- 1 + 10^(-7)` for a 2 x 2 table, statement 5 of the registry
entry). Rows and columns whose total is 0 are left out first. With fewer
than two rows or two columns left there is no test, and the result is None,
as the entry's statement 2 says and as the machine returns. A table that
is not a rectangle of whole numbers of at least 0 raises a ValueError.

How. The probability of a table is W / M. W is the product, over its
columns, of the multinomial coefficient C[j]! / (x[1][j]! ... x[r][j]!),
and M = N! / (R[1]! ... R[r]!) is the same for every table: it is the sum
of W over all of them. Both are whole numbers, so tables are compared
exactly (a table counts when 10^7 W <= (10^7 + 1) W of the observed table)
and the one division at the end rounds once. The columns are split into
two halves. Each half is filled column by column; a partial table is known
by the row totals it has used and by its product, and partial tables that
agree in both are counted together. A first half that used the row totals
u meets every second half that used R - u. Of those, the ones whose
product F is at most T // P count, where P is the product of the first
half and T the largest W that counts; a bisection in the sorted products
of the second halves finds them.

Ties. Tables of the same probability have the same W, so they always count.
RELATIVE_EXCESS matters only for a table that is more probable than the
observed one by a relative 1e-7 or less. R gives a table larger than 2 x 2
to FEXACT, which compares logarithms with a tolerance of 3.45254e-7 (`tol`
in R's fexact.c): a table more probable than the observed one by a
relative excess between 1e-7 and about 3.45e-7 counts in R and not here
(the registry entry's statement 8); tests/unit/test_gen_exact.py shows
two such tables with R's values. scipy's fisher_exact, for a 2 x 2 table,
allows a relative excess of 1e-14 only.

Bound. `walk_size` is the size of the walk, computed from the margins
alone in a time of the order of r c N: an upper bound on the number of
partial tables the walk makes, each counted by the cost of its numbers,
which grows with N once N is above several hundred. The time and the
memory of `fisher_p` grow with it, by about a microsecond a unit. When it
is above `max_tables` (MAX_TABLES, 2,000,000 by default: up to about 2
seconds on the pinned platform), `fisher_p` raises TableTooLarge before it
walks. A table too large for an exact sum fails at once, and `walk_size`
tells in advance whether a table is within the bound.
"""

from __future__ import annotations

import math
import operator
from bisect import bisect_right
from collections.abc import Iterator, Sequence
from fractions import Fraction
from itertools import accumulate

# A table counts when its probability is at most the observed one's times 1 + 1e-7.
RELATIVE_EXCESS = Fraction(1, 10**7)
# Above this size of the walk (walk_size), fisher_p refuses the table: about 2 seconds.
MAX_TABLES = 2_000_000

Used = tuple[int, ...]


class TableTooLarge(ValueError):
    """The table has too many tables with its margins for an exact sum."""


def without_empty(table: Sequence[Sequence[int]]) -> list[list[int]]:
    """The counts of the table without its rows and columns whose total is 0."""
    rows = [list(row) for row in table]
    if not rows or not rows[0]:
        raise ValueError("a table needs at least one row and one column")
    width = len(rows[0])
    for i, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"row {i + 1} of the table has {len(row)} counts, not {width}")
        for j, count in enumerate(row):
            try:
                if isinstance(count, bool):
                    raise TypeError
                row[j] = operator.index(count)
            except TypeError:
                raise ValueError(f"a table holds whole numbers, not {count!r}") from None
            if row[j] < 0:
                raise ValueError(f"a table holds counts of at least 0, not {count!r}")
    keep = [j for j in range(width) if any(row[j] for row in rows)]
    return [[row[j] for j in keep] for row in rows if any(row)]


def _multinomial(parts: Sequence[int]) -> int:
    """sum(parts)! / (parts[0]! ... parts[-1]!)."""
    value, left = 1, 0
    for part in parts:
        left += part
        value *= math.comb(left, part)
    return value


def _weight(rows: Sequence[Sequence[int]]) -> int:
    """W of a table: the product over its columns of their multinomial coefficients."""
    value = 1
    for column in zip(*rows, strict=True):
        value *= _multinomial(column)
    return value


def probability(table: Sequence[Sequence[int]]) -> Fraction:
    """The probability of one table given its margins, as an exact fraction."""
    rows = without_empty(table)
    return Fraction(_weight(rows), _multinomial([sum(row) for row in rows]))


def _largest_counted(observed: int) -> int:
    """The largest W that counts: W of the observed table times 1 + RELATIVE_EXCESS."""
    excess = RELATIVE_EXCESS
    return observed + observed * excess.numerator // excess.denominator


def _filling_count(total: int, room: Sequence[int]) -> int:
    """The number of ways to put `total` into cells that hold at most room[i] each."""
    ways = [1] + [0] * total
    for cap in room:
        running = list(accumulate(ways))
        ways = [running[t] - (running[t - cap - 1] if t > cap else 0)
                for t in range(total + 1)]
    return ways[total]


def _fillings(total: int, room: Sequence[int]) -> Iterator[tuple[Used, int]]:
    """Every way to put `total` into cells of at most room[i], with its multinomial."""
    cells = len(room)
    later = [0] * cells  # later[i]: what the cells after cell i hold together at most
    for i in range(cells - 2, -1, -1):
        later[i] = later[i + 1] + room[i + 1]
    filling = [0] * cells

    def fill(i: int, left: int, weight: int) -> Iterator[tuple[Used, int]]:
        lowest = max(0, left - later[i])
        binomial = math.comb(left, lowest)  # comb(left, count), updated as count grows
        for count in range(lowest, min(left, room[i]) + 1):
            filling[i] = count
            if i == cells - 2:  # the last two cells: the last one takes what is left
                filling[i + 1] = left - count
                yield tuple(filling), weight * binomial
            else:
                yield from fill(i + 1, left - count, weight * binomial)
            binomial = binomial * (left - count) // (count + 1)

    if total > sum(room):
        return
    if cells == 1:
        yield (total,), 1
    else:
        yield from fill(0, total, 1)


def _walk(columns: Sequence[int], totals: Sequence[int]) -> dict[Used, dict[int, int]]:
    """Fill the columns one by one: {row totals used: {product W: partial tables}}."""
    level: dict[Used, dict[int, int]] = {(0,) * len(totals): {1: 1}}
    for total in columns:
        following: dict[Used, dict[int, int]] = {}
        for used, products in level.items():
            room = [whole - part for whole, part in zip(totals, used, strict=True)]
            for filling, weight in _fillings(total, room):
                key = tuple(map(operator.add, used, filling))
                bucket = following.setdefault(key, {})
                for product, tables in products.items():
                    value = product * weight
                    bucket[value] = bucket.get(value, 0) + tables
        level = following
    return level


def _counted_weight(totals: Sequence[int], first: Sequence[int], second: Sequence[int],
                    largest: int) -> int:
    """The sum of W over the tables whose W is at most `largest`.

    `first` and `second` are the column totals of the two halves, each in the
    order it is filled. The second half is kept whole, its products sorted
    with their running sums; the last column of the first half is filled
    while the halves are joined, so that the largest level is never kept.
    """
    seconds: dict[Used, tuple[list[int], list[int]]] = {}
    level = _walk(second, totals)
    while level:
        used, products = level.popitem()
        values = sorted(products)
        seconds[used] = (values, list(accumulate(value * products[value] for value in values)))
    *head, last = first
    found = 0
    for used, products in _walk(head, totals).items():
        room = [whole - part for whole, part in zip(totals, used, strict=True)]
        for filling, weight in _fillings(last, room):
            rest = tuple(map(operator.sub, room, filling))  # what the second half must use
            match = seconds.get(rest)
            if match is None:
                continue
            values, running = match
            for product, tables in products.items():
                value = product * weight
                index = bisect_right(values, largest // value)
                if index:
                    found += tables * value * running[index - 1]
    return found


def _half_size(sizes: Sequence[int]) -> int:
    """The partial tables of a half whose columns have these numbers of fillings, at most."""
    total, product = 0, 1
    for size in sizes:
        product *= size
        total += product
    return total


def _plan(rows: list[list[int]]) -> tuple[int, list[list[int]], list[int], list[int]]:
    """How to walk: (size, the table as walked, column totals of the first half, of the second).

    Both orientations of the table are tried; the one with the smaller size
    is walked. A column's number of fillings, given the row totals, bounds
    the ways to fill it in any partial table; the columns go, largest first,
    to the half whose product of them is the smaller, and each half is
    filled from its smallest column to its largest. The size is the bound on
    the partial tables times the cost of one, which grows with the length of
    the numbers: M < r^N has at most b = N ceil(log2 r) bits, and a partial
    table costs (1 + b // 1024)^1.5 (the growth of a product and a quotient
    of long integers, measured on the pinned platform).
    """
    best: tuple[int, list[list[int]], list[int], list[int]] | None = None
    for oriented in (rows, [list(column) for column in zip(*rows, strict=True)]):
        totals = [sum(row) for row in oriented]
        sizes = sorted(((_filling_count(sum(column), totals), sum(column))
                        for column in zip(*oriented, strict=True)), reverse=True)
        halves: tuple[list[tuple[int, int]], list[tuple[int, int]]] = ([], [])
        products = [1, 1]
        for count, total in sizes:
            side = 0 if products[0] <= products[1] else 1
            halves[side].append((count, total))
            products[side] *= count
        # The second half is kept whole: it is the one with the smaller product.
        first, second = sorted(halves[0]), sorted(halves[1])
        if products[1] > products[0]:
            first, second = second, first
        words = 1 + sum(totals) * (len(totals) - 1).bit_length() // 1024
        size = math.isqrt(words**3) * (_half_size([count for count, _ in first])
                                       + _half_size([count for count, _ in second]))
        if best is None or size < best[0]:
            best = (size, oriented, [total for _, total in first],
                    [total for _, total in second])
    assert best is not None
    return best


def walk_size(table: Sequence[Sequence[int]]) -> int:
    """The size of the walk of `fisher_p`; 0 for a table without a test.

    An upper bound on the partial tables the walk makes, each counted by the
    cost of its numbers (once below N = 1024 for two rows, 512 for three or
    four). It takes a time of the order of r c N. `fisher_p` refuses a table
    whose size is above its `max_tables`.
    """
    rows = without_empty(table)
    if len(rows) < 2 or len(rows[0]) < 2:
        return 0
    return _plan(rows)[0]


def fisher_p(table: Sequence[Sequence[int]], max_tables: int = MAX_TABLES) -> float | None:
    """The two-sided p-value of Fisher's exact test for an r x c table of counts.

    None when fewer than two rows or two columns have a total above 0. Raises
    TableTooLarge when `walk_size(table)` is above `max_tables` (default
    MAX_TABLES, 2,000,000: up to about 2 seconds), before any table is walked.
    """
    rows = without_empty(table)
    if len(rows) < 2 or len(rows[0]) < 2:
        return None
    size, oriented, first, second = _plan(rows)
    if size > max_tables:
        raise TableTooLarge(
            f"Fisher's exact test: the table {rows} is too large for an exact sum: the walk "
            f"has a size of {size} partial tables, more than {max_tables}")
    totals = [sum(row) for row in oriented]
    found = _counted_weight(totals, first, second, _largest_counted(_weight(oriented)))
    return float(Fraction(found, _multinomial(totals)))
