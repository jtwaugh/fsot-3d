"""Bits to pick out a ranking that fits, against bits to pick out weights that fit.

    python3 lit/economy/weigh.py [samples]

Bits are -log2 of the share that fits. Every ranking is tried; weights are random draws under two
priors. The candidates are every output graph, from the checker. Forms a model is listed as missing
are left out, so some ranking fits the rest."""

import random
import sys
from itertools import permutations
from math import log2
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("src", "tools", "checker")]

import evidence  # noqa: E402
import graphs  # noqa: E402

from fsot.models import models  # noqa: E402

MODELS = (
    ("western-bade", "derived-link", lambda f: graphs.bade_table(f, True)),
    ("itunyoso-triqui", "foot", graphs.triqui_table),
    ("tsonga", "depressor", graphs.tsonga_table),
    ("fuzhou-min", "one-step", None),  # its table needs the list of finals
    ("paraguayan-guarani", "unstressed-target", lambda f: graphs.guarani_table(f, True)),
    ("tlingit", "clash", lambda f: graphs.tlingit_table(f, False)),
    ("tlingit-dictionary", "clash", graphs.tlingit_table),
)
# {violations: outputs}, with constraints A, B, C.
TOYS = {
    "toy: loser violates A and B, winner C": [({(1, 1, 0): {"no"}, (0, 0, 1): {"yes"}}, "yes")],
    "toy: loser violates C, winner A and B": [({(1, 1, 0): {"yes"}, (0, 0, 1): {"no"}}, "yes")],
}


def tables():
    """{name: [(table, attested output)]}"""
    known, out = models(), dict(TOYS)
    for folder, name, table in MODELS:
        lang, forms = evidence.load(ROOT / "evidence" / folder / "forms.toml")
        table = table or (lambda f, finals=lang["tiers"]["vowel"]: graphs.fuzhou_table(f, finals))
        missed = known[folder][name].misses
        usable = [f for f in forms if "fragment" in f and f["id"] not in missed]
        out[f"{folder} {name}"] = [(table(f), tuple(f["out"].split())) for f in usable]
    return out


def distinct(data):
    """The different problems the forms pose: [[(profile, right?)]], without profiles that never win."""
    found = set()
    for table, want in data:
        keep = [p for p in table if not any(q != p and all(a <= b for a, b in zip(q, p)) for q in table)]
        found.add(frozenset((p, table[p] == {want}) for p in keep))
    return [list(x) for x in found]


def job(args):
    name, data, samples = args
    problems, rng = distinct(data), random.Random(1)
    n = len(problems[0][0][0])

    def fits(cost):
        for i, options in enumerate(problems):
            if not min(options, key=lambda x: cost(x[0]))[1]:
                problems.insert(0, problems.pop(i))  # try the form that failed first next time
                return False
        return True

    rankings = list(permutations(range(n)))
    ranked = sum(fits(lambda p, o=order: tuple(p[c] for c in o)) for order in rankings)
    hits = []
    for draw in (lambda: rng.expovariate(1), lambda: 10 ** rng.uniform(0, 3)):
        count = 0
        for _ in range(samples):
            w = [draw() for _ in range(n)]
            count += fits(lambda p, w=w: sum(a * b for a, b in zip(w, p)))
        hits.append(count)
    return name, n, len(data), len(problems), ranked, len(rankings), hits


def bits(hits, total):
    return f"{-log2(hits / total):.2f}" if hits else f"over {log2(total):.1f}"


def main(samples):
    print("bits: rankings | weights uniform on the simplex | weights log-uniform over 1 to 1000")
    with Pool() as pool:
        jobs = [(name, data, samples) for name, data in tables().items()]
        for name, n, forms, kinds, ranked, total, hits in pool.imap(job, jobs):
            print(
                f"{name} ({n} constraints, {forms} forms, {kinds} distinct): {bits(ranked, total)} ({ranked} of {total})",
                *(f"{bits(h, samples)} ({h} hits)" for h in hits),
                sep=" | ",
            )


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 300000)
