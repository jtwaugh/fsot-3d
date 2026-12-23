"""Compare the capped transducer with checker/graphs.py, which enumerates every output graph.

    python3 claims/C-006-tsonga-ranked/kill.py [seconds] [seed]"""

import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).parent)]
from certify import _tsonga, build  # noqa: E402
from checker.graphs import contour_graphs, tsonga  # noqa: E402
from fsot.fragments import Fragment  # noqa: E402


def outputs(states, delta, word):
    """Every output string the transducer gives."""
    zero, v, path = (0,) * 7, 0, []
    for a in word:
        v, tight = delta[v, a]
        path.append(tight)
    ends = {q: {""} for q, c in states[v].items() if c == zero}
    for tight in reversed(path):
        back = {}
        for q, o, to in tight:
            if to in ends:
                back.setdefault(q, set()).update(o + rest for rest in ends[to])
        ends = back
    return ends.get(0, set())


def elements(cells):
    """One tier of a compiled output as checker elements (label, first, last)."""
    out = []
    for k, cell in enumerate(cells):
        for label, starts in cell:
            if starts:
                out.append((label, k, k))
            else:
                out[-1] = (label, out[-1][1], k)
    return tuple(out)


def main(seconds=25, seed=1):
    fg, rng = _tsonga(), random.Random(seed)
    graphs = {n: contour_graphs(n, "HL") for n in range(1, 6)}
    machines = {K: build(fg.grammar, K) for K in (1, 2)}
    tested, wrong, first = {}, {1: 0, 2: 0}, {}
    end = time.time() + seconds
    while time.time() < end:
        n = rng.choice((1, 2, 3, 3, 4, 4, 5))
        tone = rng.choice(graphs[n])
        onsets = [rng.choice("..VBA") for _ in range(n)]
        rows = [["-" if a < k else l for l, a, b in tone if a <= k <= b] for k in range(n)]
        lar = [(o, k, k) for k, o in enumerate(onsets) if o != "."]
        cells = [tuple((l, a == k) for l, a, b in tone if a <= k <= b) for k in range(n)]
        slots = tuple((c, None if o == "." else (o, True)) for c, o in zip(cells, onsets))
        slots = tuple(s if s in fg.code else (s[0], () if s[1] is None else s[1]) for s in slots)
        word = fg.encode(Fragment(fg.tiers, slots, fg.contours))
        costs = {tuple(g): tsonga(tone, lar, g, n) for g in graphs[n]}
        best = min(costs.values())
        want = {g for g, c in costs.items() if c == best}
        tested[n] = tested.get(n, 0) + 1
        for K, made in machines.items():
            got = {elements([fg.decode[c][0] for c in o[1:]]) for o in outputs(*made, word)}
            if got != want:
                wrong[K] += 1
                first.setdefault(K, (n, rows, onsets))
    print("inputs by length", dict(sorted(tested.items())))
    print("wrong at cap 1 (control):", wrong[1], first.get(1), "\nwrong at cap 2:", wrong[2], first.get(2))


if __name__ == "__main__":
    main(*map(int, sys.argv[1:]))
