"""Look for an HG grammar with one strictly local markedness constraint whose closure does not finish.

A cap hit is a suspect, not a violation: raise the cap, then look for a non-rational map by hand.
"""

import sys
import time
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from fsot import Grammar, banned, closure, edit_faith, hg, ot  # noqa: E402
from fsot.examples import mode_majority  # noqa: E402

CAP = 400
LONGEST = int(sys.argv[1]) if len(sys.argv) > 1 else 2  # longest banned substring

start = time.time()
control = mode_majority()
assert not closure(control, hg(control, mode=2, id=1), CAP).closed, "positive control failed"

strings = ["".join(w) for n in range(1, LONGEST + 1) for w in product("ab", repeat=n)]
sets = [c for r in (1, 2) for c in combinations(strings, r)]
faiths = [f for r in (1, 2, 3) for f in combinations(("max_", "dep", "ident"), r)]
tested, largest, suspects, ot_open = 0, 0, [], set()
for ban, ops in product(sets, faiths):
    names = ("m", *ops)
    g = Grammar(names, edit_faith("ab", **{o: o for o in ops}), {"m": banned("ab", *ban)})
    for ws in product((1, 2, 3), repeat=len(names)):
        r = closure(g, hg(g, **dict(zip(names, ws))), CAP)
        tested += 1
        largest = max(largest, r.vectors)
        if not r.closed:
            suspects.append((ban, ops, ws))
    if len(names) == 2:  # contrast: the same constraints, strictly ranked
        for order in (names, names[::-1]):
            if not closure(g, ot(g, *order), CAP).closed:
                ot_open.add((ban, order))
print(f"HG grammars tested: {tested}; cap hits: {len(suspects)}; most vectors: {largest}; cap: {CAP}")
print("suspects:", suspects[:5])
print(f"OT two-constraint rankings that hit the cap: {len(ot_open)}")
for x in sorted(ot_open)[:20]:
    print("  ", x)
print(f"{time.time() - start:.1f}s")
