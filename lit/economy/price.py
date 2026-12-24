"""Fit and rough cost in bits of three ways to handle the four Kinyarwanda misses.

    python3 lit/economy/price.py

The codes are chosen by hand, so only large gaps mean anything."""

import sys
from math import log2
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("src", "tools", "checker")]

import evidence  # noqa: E402
import graphs  # noqa: E402

from fsot.engine import undominated  # noqa: E402


def suffix_moras(f):
    return sum(b - a + 1 for x, a, b in graphs.read(f["morph"]) if x == "suf")


RULES = {
    "none": lambda f: False,
    "label": lambda f: f["printed"].split()[-1] == "aga",
    "states": lambda f: suffix_moras(f) >= 3,
}


def job(f):
    """(id, {rule: right?}, outputs that win under some ranking, all outputs)."""
    table, want = graphs.kinyarwanda_table(f), tuple(f["out"].split())

    def heard(g):
        return tuple("H" if graphs.carrier(g, k) else "." for k in range(len(want)))

    right = {}
    for name, marked in RULES.items():
        # A new top constraint: in marked words, one mark per slot where a radical H goes on.
        out = {}
        for p, gs in table.items():
            for g in gs:
                more = sum(b - a for x, a, b in g if x == "root") if marked(f) else 0
                out.setdefault((more, *p), set()).add(heard(g))
        right[name] = out[min(out)] == {want}
    winners = {heard(g) for p in undominated(table) for g in table[p]}
    return f["id"], right, len(winners), len({heard(g) for gs in table.values() for g in gs})


def main():
    _, forms = evidence.load(ROOT / "evidence/kinyarwanda/forms.toml")
    with Pool() as pool:
        rows = pool.map(job, forms)
    for name in RULES:
        wrong = [i for i, right, _, _ in rows if not right[name]]
        print(f"{name}: {len(rows) - len(wrong)} of {len(rows)}; wrong: {', '.join(wrong) or 'none'}")

    # An exception names a form and then its output, among the contenders or among all outputs.
    misses = [r for r in rows if not r[1]["none"]]
    low, high = (sum(log2(len(rows)) + log2(r[i]) for r in misses) for i in (2, 3))
    print(f"exceptions: {low:.1f} to {high:.1f} bits, {low / len(misses):.1f} to {high / len(misses):.1f} each")

    rank = log2(14)  # where the new constraint goes among 13
    cells = log2(9)  # a tone slot: empty, or one of 4 owners begun or continued
    shape = 2 + 2 * log2(3)  # how many slots it reads, and which of 3 tiers each condition is on
    for suffixes in (8, 50):
        label = rank + log2(3) + cells + log2(suffixes)  # the 3: which tier holds the label
        print(f"label, {suffixes} suffixes to choose from: {label:.1f} bits; with its shape {label + shape:.1f}")
    print(f"states, as 'this slot, that morpheme, three': {rank + cells + log2(7) + shape:.1f} bits")
    # Four states and four kinds of slot, each entry a next state and a mark or none.
    print(f"states, as a raw table: {rank + 4 * 4 * log2(4 * 2):.1f} bits")


if __name__ == "__main__":
    main()
