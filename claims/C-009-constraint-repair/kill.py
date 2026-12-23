"""Test the 3-SAT reduction and the repair criterion of proof.md by brute force. No engine code.

    python3 claims/C-009-constraint-repair/kill.py [random formulas] [random tables] [seed]

A segment is a bitmask of the features it has. Variable i has features 2i (x_i) and 2i+1 (not x_i).
A bundle is a pair of masks (features required present, features required absent)."""

import random
import sys
from itertools import combinations, permutations, product


def satisfiable(n, clauses):
    return any(all(any(a[v] == s for v, s in c) for c in clauses) for a in product((0, 1), repeat=n))


def words(n, clauses):
    """(word, is it pronounced?) for each input. A word is a list of segments."""
    full = (1 << 2 * n) - 1
    feature = lambda v, s: 1 << (2 * v + (not s))
    kept = [([full & ~feature(v, 1) & ~feature(v, 0)], True) for v in range(n)]
    return kept + [([full & ~feature(v, not s) for v, s in c], False) for c in clauses]


def fits(ranking, data, bundle):
    """Does the ranking pick the observed output every time, comparing violation counts?"""
    plus, minus = bundle
    for word, pronounced in data:
        hits = sum(s & plus == plus and not s & minus for s in word)
        spoken = {"BAN": hits, "MPARSE": 0}
        null = {"BAN": 0, "MPARSE": 1}
        a, b = ([cand[c] for c in ranking] for cand in (spoken, null))
        if a == b or (a < b) != pronounced:
            return False
    return True


def bundles(features, binary):
    for spec in product((0, 1, -1) if binary else (0, 1), repeat=features):
        yield (sum(1 << i for i, x in enumerate(spec) if x == 1), sum(1 << i for i, x in enumerate(spec) if x == -1))


def repairable(n, clauses, binary):
    data = words(n, clauses)
    return any(fits(r, data, b) for b in bundles(2 * n, binary) for r in (("BAN", "MPARSE"), ("MPARSE", "BAN")))


def formulas(name, cases, binary):
    total = sat = bad = 0
    for n, clauses in cases:
        s = satisfiable(n, clauses)
        total, sat, bad = total + 1, sat + s, bad + (s != repairable(n, clauses, binary))
    print(f"{name}, {'binary' if binary else 'privative'}: formulas, satisfiable, mismatches =", (total, sat, bad))
    return bad


def every(n, sizes):
    """Every nonempty set of clauses with distinct variables and the given sizes."""
    pool = [tuple(zip(vs, signs)) for k in sizes for vs in combinations(range(n), k) for signs in product((0, 1), repeat=k)]
    for bits in range(1, 1 << len(pool)):
        yield n, [c for i, c in enumerate(pool) if bits >> i & 1]


def some(rng, n, count):
    for _ in range(count):
        m = rng.randint(2 * n, 8 * n)
        yield n, [[(v, rng.randint(0, 1)) for v in rng.sample(range(n), 3)] for _ in range(m)]


def repeats(rng, n, count):
    """Clauses that may repeat a literal or contain a literal and its negation."""
    for _ in range(count):
        yield n, [[(rng.randrange(n), rng.randint(0, 1)) for _ in range(rng.randint(1, 3))] for _ in range(rng.randint(1, 4 * n))]


def shorter(rng, count, binary):
    """The two reductions under "Shorter words", as W/L rows. Rankings: all for two columns, else RCD."""
    sat = bad = 0
    for _ in range(count):
        n, clauses = next(repeats(rng, rng.randint(2, 3) if not binary else 2, 1))
        full = (1 << 2 * n) - 1
        feature = lambda v, s: 1 << (2 * v + (not s))
        clause_words = [full & ~sum({feature(v, s) for v, s in c}) for c in clauses]
        pairs = [(full & ~feature(v, 1), full & ~feature(v, 0)) for v in range(n)]
        found = [False, False]
        for plus, minus in bundles(2 * n, binary):
            hit = lambda s: int(s & plus == plus and not s & minus)
            # Columns: new constraint, MPARSE, then A_v and B_v for each variable.
            spoken = {(-hit(s), 1) for s in clause_words}
            two = spoken | {(int(hit(a) or hit(b)), -1) for a, b in pairs}
            one = {row + (0,) * 2 * n for row in spoken}
            for v, ab in enumerate(pairs):
                for sign, s in zip((1, -1), ab):
                    extra = [0] * 2 * n
                    extra[2 * v], extra[2 * v + 1] = sign, -sign
                    one.add((hit(s), -1, *extra))
            found[0] = found[0] or ranked(two, range(2))
            found[1] = found[1] or not residue(list(one), 2 + 2 * n)
        s = satisfiable(n, clauses)
        sat, bad = sat + s, bad + (found != [s, s])
    print(f"shorter words, {'binary' if binary else 'privative'}: formulas, satisfiable, mismatches =", (count, sat, bad))
    return bad


def ranked(rows, columns):
    """Is there a ranking of the columns under which every row's first nonzero entry is a W (1)?"""
    return any(all(next((r[c] for c in order if r[c]), 0) > 0 for r in rows) for order in permutations(columns))


def residue(rows, k):
    """The rows left when Recursive Constraint Demotion on columns 0..k-1 gets stuck."""
    left = set(range(k))
    while rows:
        good = {c for c in left if all(r[c] >= 0 for r in rows)}
        rest = [r for r in rows if not any(r[c] > 0 for c in good)]
        if len(rest) == len(rows):
            break
        rows, left = rest, left - good
    return rows


def criterion(rng, count):
    """Column k is the new constraint. Compare the criterion with trying every ranking."""
    stuck = repaired = bad = 0
    for _ in range(count):
        k = rng.randint(1, 4)
        rows = [tuple(rng.choice((-1, 0, 1)) for _ in range(k + 1)) for _ in range(rng.randint(1, 6))]
        r = residue(rows, k)
        if bool(r) == ranked(rows, range(k)):
            bad += 1
        if not r:
            continue
        truth = ranked(rows, range(k + 1))
        ours = all(x[k] >= 0 for x in r) and ranked([x for x in r if x[k] <= 0], range(k))
        stuck, repaired, bad = stuck + 1, repaired + truth, bad + (truth != ours)
    print("repair criterion: unrankable tables, repaired, mismatches =", (stuck, repaired, bad))
    return bad


def one_segment(rng, count):
    """Outside the class: if every word has one segment, the most specific bundle is enough."""
    bad = yes = 0
    for _ in range(count):
        f = rng.randint(2, 6)
        data = [([rng.randrange(1 << f)], i > 1 and rng.random() < 0.6) for i in range(rng.randint(3, 8))]
        lost = [w[0] for w, pronounced in data if not pronounced]
        plus, minus = (1 << f) - 1, (1 << f) - 1
        for s in lost:
            plus, minus = plus & s, minus & ~s
        quick = fits(("BAN", "MPARSE"), data, (plus, minus))
        truth = any(fits(("BAN", "MPARSE"), data, b) for b in bundles(f, True))
        yes, bad = yes + truth, bad + (quick != truth)
    print("control, one-segment words, one bundle tried: cases, repairable, mismatches =", (count, yes, bad))
    return bad


def main(samples=100, tables=20000, seed=1):
    rng = random.Random(seed)
    bad = 0
    for binary in (False, True):
        bad += formulas("n=1, every formula", every(1, (1,)), binary)
        bad += formulas("n=2, every formula", every(2, (1, 2)), binary)
        bad += formulas("n=3, every 3-CNF", every(3, (3,)), binary)
        for n in (4,) if binary else (4, 5):
            bad += formulas(f"n={n}, random 3-CNF", some(rng, n, samples), binary)
        bad += formulas("n=3, random, repeats allowed", repeats(rng, 3, samples), binary)
        bad += shorter(rng, 3 * samples, binary)
    return bad + criterion(rng, tables) + one_segment(rng, 1000)


if __name__ == "__main__":
    sys.exit(bool(main(*map(int, sys.argv[1:]))))
