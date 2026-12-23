"""Try to break the C-004 lower bound, then show how fast the closure certificate grows.

Usage: kill.py [largest p for the engine] [largest p for closure]

Grammar(p): substitution only over {a, b}; IDENT = 1; RHYTHM = 3 bans a^p and b a^m b for m < p-1,
so an output without violations has a b at exactly every p-th position.
Letter i (0 <= i < p) is the block a^i b a^(p-1-i). REF is letter 0 repeated.
Claim: on a word 0x, with x over letters 1..p-1, REF is optimal iff no letter of x repeats.
"""

import sys
import time
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from checker import brute  # noqa: E402
from fsot import Grammar, banned, closure, edit_faith, hg  # noqa: E402
from fsot.engine import Scored  # noqa: E402

IDENT, RHYTHM = 1, 3


def bans(p):
    return ["a" * p, *("b" + "a" * m + "b" for m in range(p - 1))]


def grammar(p):
    g = Grammar(("rhythm", "id"), edit_faith("ab", ident="id"), {"rhythm": banned("ab", *bans(p))})
    return g, hg(g, rhythm=RHYTHM, id=IDENT)


def spell(p, letters):
    return "".join("a" * i + "b" + "a" * (p - 1 - i) for i in letters)


def ref_cost(p, letters):
    """REF has no RHYTHM violations and misses two segments in every block but letter 0."""
    return 2 * IDENT * sum(i != 0 for i in letters)


def engine_best(m, word):
    cost = m.close({0: m.zero})
    for a in word:
        cost = m.advance(cost, a)
    return min(cost.values())[0]


def brute_best(p, word):
    """No engine code: every output of the same length, scored directly."""
    marks = brute.count(*bans(p))
    best = None
    for out in map("".join, product("ab", repeat=len(word))):
        ident = sum(x != y for x, y in zip(word, out))
        if best is None or ident < best:
            cost = IDENT * ident + RHYTHM * marks(out)
            best = cost if best is None else min(best, cost)
    return best


def subsets(p):
    for bits in product((0, 1), repeat=p - 1):
        yield tuple(i for i in range(1, p) if bits[i - 1])


def fooling_words(p):
    """(Z, Z', 0 Z complement(Z')) for all pairs of subsets."""
    for z, y in product(subsets(p), repeat=2):
        yield z, y, (0, *z, *(i for i in range(1, p) if i not in y))


def main(top, top_closure):
    start = time.time()
    checked = 0
    for p in (2, 3):  # independent of the engine
        for n in range(1, 15 // p + 1):
            for x in product(range(1, p), repeat=n - 1):
                w = (0, *x)
                optimal = brute_best(p, spell(p, w)) == ref_cost(p, w)
                assert optimal == (len(set(x)) == len(x)), (p, w)
                checked += 1
    print(f"brute force: {checked} words, p = 2 and 3, length <= 15, all as claimed; {time.time() - start:.0f}s")
    for p in range(2, top + 1):
        g, score = grammar(p)
        m = Scored(g, score)
        assert len(g.step) == 2 * p - 1
        good = {}
        for z, y, w in fooling_words(p):
            good[z, y] = engine_best(m, spell(p, w)) == ref_cost(p, w)
            assert good[z, y] == (not set(z) - set(y)), (p, z, y)
        assert all(good[z, z] and (z == y or not (good[z, y] and good[y, z])) for z, y in good)
        print(f"p = {p}: {2 * p - 1} product states, fooling set of {2 ** (p - 1)} confirmed; {time.time() - start:.0f}s")
    for p in range(2, top_closure + 1):
        r = closure(*grammar(p), cap=200000)
        print(f"p = {p}: {r.vectors} cost vectors{'' if r.closed else ' (cap hit)'}; {time.time() - start:.0f}s")


if __name__ == "__main__":
    args = [int(a) for a in sys.argv[1:]]
    main(*(args + [6, 6][len(args) :]))
