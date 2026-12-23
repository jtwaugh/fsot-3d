"""Compare "is a ranking" with "unchanged by rescaling single constraints" on matrix orders.

    python3 claims/C-008-scale-free/kill.py [samples] [seed]

By Robbiano's theorem, extended to preorders, every additive weak order on Z^n compares M*d
lexicographically for a real matrix M. Here M is a small integer matrix. Column i is the cost of
constraint i, and costs are never negative."""

import random
import sys
from itertools import product


def sign(rows, d):
    """Sign of the cost of the violation difference d."""
    for row in rows:
        s = sum(x * y for x, y in zip(row, d))
        if s:
            return 1 if s > 0 else -1
    return 0


def lead(column):
    """Index of the first nonzero entry, or None for a constraint that costs nothing."""
    return next((i for i, x in enumerate(column) if x), None)


def is_ranking(columns):
    """Exact: c_i exceeds every multiple of c_j iff its first nonzero entry comes earlier."""
    leads = [lead(c) for c in columns if any(c)]
    return len(set(leads)) == len(leads)


def scale_free(columns, top):
    """Look for a sign change under scaling by 1 or top + 1.

    Every difference is a rescaled sign pattern, so patterns suffice. Two costs that share a
    leading row have leading entries at most `top` apart in ratio, so top + 1 exposes them."""
    n, rows = len(columns), list(zip(*columns))
    return all(
        sign(rows, d) == sign(rows, [k * x for k, x in zip(scale, d)])
        for d in product((-1, 0, 1), repeat=n)
        for scale in product((1, top + 1), repeat=n)
    )


def compare(cases, top):
    total = rankings = bad = 0
    for columns in cases:
        r = is_ranking(columns)
        total, rankings = total + 1, rankings + r
        bad += r != scale_free(columns, top)
    return total, rankings, bad


def columns_of(height, low, top):
    """Columns that are zero or have a positive first nonzero entry."""
    return [c for c in product(range(low, top + 1), repeat=height) if lead(c) is None or c[lead(c)] > 0]


def main(samples=5000, seed=1):
    bad = 0
    for n in (1, 2, 3):
        result = compare(product(columns_of(n, -1, 2), repeat=n), 2)
        print(f"n={n}, all {n}-row matrices, entries -1..2: matrices, rankings, mismatches =", result)
        bad += result[2]
    rng = random.Random(seed)
    for n in (4, 5):
        # Triangular-looking columns, so that rankings are not vanishingly rare.
        def column():
            k = rng.randrange(n + 1)
            return tuple([0] * k + [rng.randint(1, 5)] * (k < n) + [rng.randint(-5, 5) for _ in range(n - k - 1)])

        result = compare(([column() for _ in range(n)] for _ in range(samples)), 5)
        print(f"n={n}, random, entries -5..5: matrices, rankings, mismatches =", result)
        bad += result[2]

    # Outside the class: majority of signs is scale-free, but it is neither additive nor a ranking.
    def majority(d):
        s = sum((x > 0) - (x < 0) for x in d)
        return (s > 0) - (s < 0)

    a, b = (1, 1, -5), (1, -5, 1)
    c = tuple(x + y for x, y in zip(a, b))
    print("control, sign majority:", a, majority(a), b, majority(b), "sum", c, majority(c))
    return bad


if __name__ == "__main__":
    sys.exit(bool(main(*map(int, sys.argv[1:]))))
