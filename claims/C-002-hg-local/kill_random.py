"""Vary what kill.py keeps fixed: three symbols, two or three markedness constraints, spread-out weights.

Usage: kill_random.py [grammars per seed] [seeds] [retry cap]
Seeds run in parallel. Every grammar that hits the first cap is retried with the larger one.
"""

import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from fsot import Grammar, banned, closure, edit_faith, hg  # noqa: E402

CAP = 5000
FAITH = (("max_",), ("ident",), ("max_", "dep"), ("max_", "ident"), ("max_", "dep", "ident"))


def run(bans, ops, weights, cap):
    marked = {n: banned("abc", *b) for n, b in bans.items()}
    g = Grammar((*bans, *ops), edit_faith("abc", **{o: o for o in ops}), marked)
    return closure(g, hg(g, **weights), cap)


def sample(job):
    seed, count = job
    rng, largest, suspects = random.Random(seed), 0, []
    for _ in range(count):
        bans = {
            f"m{i}": sorted({"".join(rng.choices("abc", k=rng.randint(1, 3))) for _ in range(rng.choice((1, 2)))})
            for i in range(rng.choice((2, 3)))
        }
        ops = rng.choice(FAITH)
        weights = {n: rng.choice((1, 2, 3, 5, 8, 13)) for n in (*bans, *ops)}
        r = run(bans, ops, weights, CAP)
        if r.closed:
            largest = max(largest, r.vectors)
        else:
            suspects.append((bans, ops, weights))
    return largest, suspects


def retry(job):
    start = time.time()
    return job, run(*job), time.time() - start


if __name__ == "__main__":
    count, seeds, cap = (int(a) for a in (sys.argv[1:] + ["5000", "3", "200000"][len(sys.argv) - 1 :]))
    start = time.time()
    with ProcessPoolExecutor(max(1, min(8, (os.cpu_count() or 2) - 2))) as pool:
        results = list(pool.map(sample, [(s, count) for s in range(1, seeds + 1)]))
        suspects = [s for _, found in results for s in found]
        print(f"tested {count * seeds}; most vectors when closed: {max(l for l, _ in results)}", end="; ")
        print(f"hit the {CAP} cap: {len(suspects)}; {time.time() - start:.0f}s", flush=True)
        still = 0
        for (bans, ops, weights, _), r, took in pool.map(retry, [(*s, cap) for s in suspects]):
            still += not r.closed
            print(f"  {'closed' if r.closed else 'OPEN  '} {r.vectors:6} {took:4.0f}s {bans} {weights}", flush=True)
    print(f"still open at {cap}: {still}; {time.time() - start:.0f}s in total")
