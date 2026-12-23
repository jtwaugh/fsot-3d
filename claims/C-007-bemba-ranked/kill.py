"""Compare the capped transducer with two other programs.

    python3 claims/C-007-bemba-ranked/kill.py [seconds] [seed]

1. checker/graphs.py, which lists every output graph: all inputs of 1 to 4 moras whose words,
   phrases and syllables nest, then random ones of 5 and 6.
2. An exact search with uncapped costs, on long random inputs, nested or not.
3. The same for the weighted grammar at caps 30, 60, 120 and 200."""

import random
import sys
import time
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).parent)]
from certificate import _bemba, build, legal, weighted  # noqa: E402
from checker.graphs import bemba_table  # noqa: E402
from fsot.fragments import Fragment  # noqa: E402

TIERS = ("tone", "syllable", "word", "phrase")


def trace(steps, ends):
    """Every output string along the tight arcs that lead to the end states."""
    ends = {q: {""} for q in ends}
    for tight in reversed(steps):
        back = {}
        for q, o, to in tight:
            if to in ends:
                back.setdefault(q, set()).update(o + rest for rest in ends[to])
        ends = back
    return ends.get(0, set())


def capped(states, delta, word):
    v, steps = 0, []
    for a in word:
        v, tight = delta[v, a]
        steps.append(tight)
    return trace(steps, [q for q, c in states[v].items() if not any(c)])


def exact(g, word):
    cost, steps = {0: (0,) * len(g.names)}, []
    for a in word:
        ways = [
            (q, o, to, tuple(x + y for x, y in zip(c, w))) for q, c in cost.items() for to, o, w in g.arcs[q].get(a, ())
        ]
        cost = {}
        for _, _, to, c in ways:
            cost[to] = min(c, cost.get(to, c))
        steps.append([(q, o, to) for q, o, to, c in ways if c == cost[to]])
    low = min(cost.values())
    return trace(steps, [q for q, c in cost.items() if c == low])


def rows(depths, tones):
    """depths: how many of syllable, word and phrase start on each mora."""
    form = {"tone": " ".join(tones)}
    for k, tier in enumerate(TIERS[1:]):
        form[tier] = " ".join(tier[0] if d > k else "-" for d in depths)
    return form


def linked(tones):
    return all(t != "-" or (k and tones[k - 1] != ".") for k, t in enumerate(tones))


def nested(n):
    for depths in product(range(4), repeat=n - 1):
        for tones in product(".H-", repeat=n):
            if linked(tones):
                yield rows((3, *depths), tones)


def long_words(fg, g, machines, seconds, rng):
    """Random legal words of up to 80 slots, against exact costs. The largest cap is the certified one."""
    moves = {}
    delta = machines[max(machines)][1]
    for v, a in delta:
        moves.setdefault(v, []).append(a)
    end, count, longest, wrong, short = time.time() + seconds, 0, 0, dict.fromkeys(machines, 0), {}
    while time.time() < end:
        toned, starts = rng.choice((0.03, 0.08, 0.2, 0.5)), rng.choice((0.005, 0.02, 0.1, 0.4))
        word, v = "#", delta[0, "#"][0]
        for _ in range(rng.choice((3, 5, 8, 15, 40, 80))):
            odds = []
            for a in moves[v]:
                t, *others = fg.decode[a]
                w = 1 - toned if t is None else toned
                for _, s in others:
                    w *= starts if s else 1 - starts
                odds.append(w)
            a = rng.choices(moves[v], odds)[0]
            word, v = word + a, delta[v, a][0]
        want = exact(g, word)
        count, longest = count + 1, max(longest, len(word) - 1)
        for K, made in machines.items():
            if capped(*made, word) != want:
                wrong[K] += 1
                short[K] = min(short.get(K, 999), len(word) - 1)
    print(f"against exact costs: {count} words, longest {longest}; wrong by cap {wrong}, shortest {short}")


def main(seconds=40, seed=1):
    fg, rng = _bemba(), random.Random(seed)
    g = legal(fg)
    machines = {K: build(g, K) for K in (1, 2)}
    wrong, first, tested = {1: 0, 2: 0}, {}, {}

    def compare(form):
        n = len(form["tone"].split())
        tested[n] = tested.get(n, 0) + 1
        table = bemba_table(form)
        word = fg.encode(Fragment.parse({t: form[t] for t in TIERS}))
        for K, made in machines.items():
            got = {tuple(c or "." for c in y.labels("tone")) for y in fg._fragments(capped(*made, word))}
            if got != table[min(table)]:
                wrong[K] += 1
                first.setdefault(K, form)

    for n in range(1, 5):
        for form in nested(n):
            compare(form)
    end = time.time() + seconds / 2
    while time.time() < end:
        n = rng.choice((5, 6))
        tones = [rng.choice(".H-") for _ in range(n)]
        if linked(tones):
            compare(rows((3, *(rng.randrange(4) for _ in range(n - 1))), tones))
    print("against the checker, inputs by length", dict(sorted(tested.items())))
    print("wrong at cap 1 (control):", wrong[1], first.get(1), "\nwrong at cap 2:", wrong[2], first.get(2))

    long_words(fg, g, machines, seconds / 4, rng)
    heavy = weighted(g, (200, 100, 60, 40, 20, 10, 1))
    long_words(fg, heavy, {K: build(heavy, K) for K in (30, 60, 120, 200)}, seconds / 4, rng)


if __name__ == "__main__":
    main(*map(int, sys.argv[1:]))
