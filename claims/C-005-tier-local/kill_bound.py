"""Test the bound B of the card by brute force on graphs. Imports nothing from src/fsot.

For an input of n slots, every output graph is listed. Take an optimal one, cut it after k slots, and
compare the cost of that part with the cheapest output of the first k input slots: the excess must be <= B.
Usage: kill_bound.py [grammars] [seed]
"""

import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from checker.graphs import tier_graphs, tier_runs  # noqa: E402


def cut(graph, k):
    return [(l, a, min(b, k - 1)) for l, a, b in graph if a < k]


def labels_of(graph, n):
    row = ["."] * n
    for l, a, b in graph:
        row[a : b + 1] = [l] * (b + 1 - a)
    return row


def cost(before, voice, after, n, w):
    """w: {name: weight}, plus w['bans'] = [(tier pattern, weight)] and w['adjacent'] = (x, y, weight)."""
    was, now = labels_of(before, n), labels_of(after, n)
    began, begins = {e[1] for e in before}, {e[1] for e in after}
    x, y, near = w["adjacent"]
    return (
        sum(v * tier_runs(after, p) for p, v in w["bans"])
        + near * sum(e[0] == x and f[0] == y and e[2] + 1 == f[1] and e[1] == e[2] for e, f in zip(after, after[1:]))
        + w["ident"] * sum(a != b for a, b in zip(was, now))
        + w["relink"] * len(began ^ begins)
        + w["few"] * len(after)
        + w["H_on_D"] * sum(a == "H" and b == "D" for a, b in zip(now, voice))
    )


def B(w):
    return sum(v * len(p) for p, v in w["bans"]) + 2 * w["adjacent"][2] + sum(w[n] for n in SLOT)


SLOT = ("ident", "relink", "few", "H_on_D")

if __name__ == "__main__":
    total, seed = (int(a) for a in (sys.argv[1:] + ["150", "1"][len(sys.argv) - 1 :]))
    rng, start = random.Random(seed), time.time()
    checked = largest = 0
    ratio, mode_excess = 0.0, {}
    grammars = 0
    while grammars < total and time.time() - start < 50:
        grammars += 1
        tones = rng.choice(("HL", "HL", "HLM"))
        empty = rng.random() < 0.6
        n = 6 if tones == "HL" and not empty else 5 if tones == "HL" else 4
        w = {s: rng.choice((0, 1, 2, 3)) for s in SLOT}
        w["bans"] = [
            (rng.choices(tones, k=rng.randint(2, 4)), rng.choice((1, 2, 3, 5, 8))) for _ in range(rng.choice((1, 2)))
        ]
        w["adjacent"] = (rng.choice(tones), rng.choice(tones), rng.choice((0, 0, 1, 3)))
        graphs = {k: tier_graphs(k, tones, empty) for k in range(1, n + 1)}
        for _ in range(3):
            before = rng.choice(graphs[n])
            voice = rng.choices("TD", k=n)
            scored = [(cost(before, voice, g, n, w), g) for g in graphs[n]]
            low = min(c for c, _ in scored)
            winners = [g for c, g in scored if c == low]
            for k in range(1, n):
                part = cut(before, k)
                best = min(cost(part, voice[:k], g, k, w) for g in graphs[k])
                for g in winners:
                    excess = cost(part, voice[:k], cut(g, k), k, w) - best
                    checked += 1
                    largest = max(largest, excess)
                    ratio = max(ratio, excess / B(w)) if B(w) else ratio
                    assert excess <= B(w), ("VIOLATION", w, before, voice, g, k, excess, B(w))
    print(f"{grammars} grammars, {checked} cuts of optimal graphs; excess at most {largest}, at most {ratio:.2f} of B")

    # Control: MODE (each element unlike the first, weight 3), relink 2, ident 1. The excess must grow with length.
    def mode(before, after, n):
        was, now = labels_of(before, n), labels_of(after, n)
        flips = len({e[1] for e in before} ^ {e[1] for e in after})
        return 3 * sum(e[0] != after[0][0] for e in after) + 2 * flips + sum(a != b for a, b in zip(was, now))

    for k in (1, 2, 3, 4):
        n = 2 * k + 1
        before = [("H" if j < k else "L", j, j) for j in range(n)]
        graphs = tier_graphs(n, "HL")
        low = min(mode(before, g, n) for g in graphs)
        best = min(mode(before[:k], g, k) for g in tier_graphs(k, "HL"))
        mode_excess[n] = max(mode(before[:k], cut(g, k), k) - best for g in graphs if mode(before, g, n) == low)
    print(f"control, excess by input length: {mode_excess}; {time.time() - start:.0f}s")
    assert mode_excess[9] > mode_excess[7] > mode_excess[5], "control failed"
