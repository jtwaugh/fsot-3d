"""Try to break C-010's step (1) => (2): the grammar of proof.md counts under every non-cyclic order.

Costs p > q > 0 of the two constraints live in an ordered group, coded as pairs of integers with a sign.
Three checks per order: brute force on all short inputs, the separating inputs, and the engine where it applies.
"""

import sys
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from checker import brute  # noqa: E402
from fsot import Grammar, banned, closure, hg, optimum, ot  # noqa: E402

TRACKS = ("Aa", "Bb")  # a and b are the marked variants
STRINGS = ("a", "b", *(x + y for s, t in (TRACKS, TRACKS[::-1]) for x in s for y in t))
# input: its output on track A and its output on track B, each with its number of F violations
PAIRS = {"z": (("A", 0), ("B", 1)), "w": (("A", 1), ("B", 0)), "u": (("A", 1), ("b", 0)), "y": (("a", 0), ("B", 1))}
GRAMMAR = Grammar(("M", "F"), {(i, o): {"F": f} for i, outs in PAIRS.items() for o, f in outs},
                  {"M": banned("AaBb", *STRINGS)})


def lex(v):
    return next(((x > 0) - (x < 0) for x in v if x), 0)


def surd(n):
    def sign(v):
        x, y = v
        if x * y >= 0:
            return lex((x + y, 0)) if x or y else 0
        return ((x > 0) - (x < 0)) if x * x > n * y * y else ((y > 0) - (y < 0))
    return sign


# name: sign, p, q, rational?
ORDERS = {
    "OT: M >> F": (lex, (1, 0), (0, 1), False),
    "HG sqrt2 : 1": (surd(2), (0, 1), (1, 0), False),
    "HG sqrt5 : 1": (surd(5), (0, 1), (1, 0), False),
    "HG 1 : sqrt3 - 1": (surd(3), (1, 0), (-1, 1), False),
    "near tie 1+e : 1": (lex, (1, 1), (1, 0), False),
    "near tie 1 : 1-e": (lex, (1, 0), (1, -1), False),
    "near 3/2, above": (lex, (3, 1), (2, 0), False),
    "near 3/2, below": (lex, (3, -1), (2, 0), False),
    "control 3 : 2": (lex, (3, 0), (2, 0), True),
    "control 7 : 5": (lex, (7, 0), (5, 0), True),
}


class Order:
    def __init__(self, sign, p, q):
        self.sign, self.p, self.q = sign, p, q

    def cost(self, m, f):
        return tuple(m * x + f * y for x, y in zip(self.p, self.q))

    def less(self, u, v):
        return self.sign(tuple(x - y for x, y in zip(u, v))) < 0

    def step(self, d, c):
        """d = best cost ending on track B minus best cost ending on track A."""
        lo, hi = self.cost(-1, 0), self.p
        cut = hi if self.less(hi, d) else lo if self.less(d, lo) else d
        move = {"z": (0, 1), "w": (0, -1), "u": (1, -1), "y": (-1, 1)}[c]
        return tuple(x + y for x, y in zip(cut, self.cost(*move))), cut != d

    def walk(self, word, d=(0, 0)):
        clipped = False
        for c in word:
            d, cut = self.step(d, c)
            clipped |= cut
        return d, clipped

    def winners(self, table):
        costs = {o: self.cost(*v) for v, outs in table.items() for o in outs}
        best = next(iter(costs.values()))
        for c in costs.values():
            best = c if self.less(c, best) else best
        return {o for o, c in costs.items() if c == best}


def table(word):
    """Every candidate, with violations counted by hand rather than by the engine."""
    out = {}
    for picks in product(*(PAIRS[c] for c in word)):
        o = "".join(s for s, _ in picks)
        m = sum(s in "ab" for s in o) + sum((x in "Aa") != (y in "Aa") for x, y in zip(o, o[1:]))
        out.setdefault((m, sum(f for _, f in picks)), set()).add(o)
    return out


def main():
    assert all(brute.count(*STRINGS)(o) == m for w in product("zwuy", repeat=4)
               for (m, _), outs in table(w).items() for o in outs)
    tables = {"".join(w): table(w) for n in range(1, 7) for w in product("zwuy", repeat=n)}
    bad = 0
    for name, (sign, p, q, rational) in ORDERS.items():
        g = Order(sign, p, q)
        zero = (0, 0)
        assert g.less(zero, q) and g.less(q, p)
        for w, t in tables.items():
            d, _ = g.walk(w)
            ends = {o[-1] in "Aa" for o in g.winners(t)}
            bad += (True in ends) != (not g.less(d, zero)) or (False in ends) != (not g.less(zero, d))
        # climb: T^k(0). descend: the word that S follows from T^k(0) back to 0.
        climb, descend, values, d = [""], [""], [zero], zero
        for _ in range(60):
            c = "u" if g.less(d, q) else "w"
            d, clipped = g.step(d, c)
            back = "y" if c == "u" else "z"
            assert not clipped and not g.less(d, zero) and g.less(d, p)
            climb.append(climb[-1] + c)
            descend.append(back + descend[-1])
            values.append(d)
        if rational:
            result = closure(GRAMMAR, hg(GRAMMAR, M=p[0], F=q[0]), cap=5000)
            print(f"{name:18} {len(set(values))} gaps on the climb; closure closed: {result.closed}")
            bad += not result.closed or len(set(values)) != p[0]
            continue
        bad += len(set(values)) != 61
        split = engine = 0
        for j, k in combinations(range(61), 2):
            hi, lo = (j, k) if g.less(values[k], values[j]) else (k, j)
            words = [climb[i] + descend[hi] for i in (hi, lo)]
            (up, c1), (down, c2) = (g.walk(w) for w in words)
            bad += c1 or c2 or up != zero or not g.less(down, zero)
            split += 1
            if name.startswith("OT") and max(j, k) <= 12:
                for w, want in zip(words, ({True, False}, {False})):
                    outs = optimum(GRAMMAR, w, ot(GRAMMAR, "M", "F"))[1]
                    bad += {o[-1] in "Aa" for o in outs} != want
                    engine += 1
        print(f"{name:18} 61 gaps on the climb, {split} pairs separated, {engine} engine runs")
    print(f"brute force: {len(tables)} inputs up to length 6 per order; {bad} mismatches")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
