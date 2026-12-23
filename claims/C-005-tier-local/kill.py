"""Look for an HG fragment grammar with banned_on_tier whose closure does not finish.

Each random grammar gets two tests: `closure` (SPEC 5), and `gap`, a bound on how much one state can
cost beyond another. A finite gap for every pair of states is enough for a finite-state map (card).
`closure` cannot prune fragment grammars (they use `forbidden`), so a cap hit there says little.
Suspects are run again with `gap_closure`, which prunes with the gaps, and `dropped` checks that this
pruning never removes a state that an optimal path uses.
Usage: kill.py [grammars per seed] [seeds] [first seed]
"""

import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from fsot import hg  # noqa: E402
from fsot.fragments import Fragment, FragmentGrammar, Machine, banned_fragments, banned_on_tier, per_slot  # noqa: E402
from fsot.native import closure  # noqa: E402

CAP, RETRY = 3000, 10000


def gap(g, weights, limit):
    """{(p, q): most that q can need beyond p}, over states that one input can reach together.

    q answers each step of p as it comes, so this can overestimate: None (above limit) settles nothing.
    """
    w = [weights[n] for n in g.names]
    arcs = []
    for row in g.arcs:
        best = {}
        for i, found in row.items():
            assert i, "epenthesis is not handled"
            for to, _, cost in found:
                c = sum(a * b for a, b in zip(w, cost))
                cell = best.setdefault(i, {})
                cell[to] = min(c, cell.get(to, c))
        arcs.append({i: list(cell.items()) for i, cell in best.items()})
    value, todo = {(0, 0): 0}, [(0, 0)]
    while todo:
        p, q = todo.pop()
        for i in arcs[p].keys() & arcs[q].keys():
            for a, _ in arcs[p][i]:
                for b, _ in arcs[q][i]:
                    if (a, b) not in value:
                        value[a, b] = 0
                        todo.append((a, b))
    changed = True
    while changed:
        changed = False
        for (p, q), old in value.items():
            if p == q:
                continue
            new = old
            for i, moves in arcs[p].items():
                if i not in arcs[q]:
                    return None
                for a, c in moves:
                    new = max(new, min(d - c + value[a, b] for b, d in arcs[q][i]))
            if new > limit:
                return None
            if new > old:
                value[p, q], changed = new, True
    return value


def moves(g, weights):
    w = [weights[n] for n in g.names]
    return [{i: [(to, sum(a * b for a, b in zip(w, c))) for to, _, c in found] for i, found in row.items()} for row in g.arcs]


def advance(arcs, cost, i, gaps=None):
    """Cheapest cost of each state after reading i. With gaps, drop states that no optimal path can use."""
    out = {}
    for q, c in cost.items():
        for to, d in arcs[q].get(i, ()):
            if c + d < out.get(to, c + d + 1):
                out[to] = c + d
    if gaps is None:
        return out
    ordered = sorted(out.items(), key=lambda x: x[1])
    return {p: c for p, c in out.items() if not any(c > d + gaps[p, q] for q, d in ordered if d < c)}


def gap_closure(g, weights, gaps, cap):
    """The closure of SPEC 5, pruned with `gaps`: (closed, vectors)."""
    arcs = moves(g, weights)
    start = ((0, 0),)
    seen, todo = {start}, [start]
    while todo:
        cost = dict(todo.pop())
        for i in g.inputs:
            out = advance(arcs, cost, i, gaps)
            if not out:
                continue
            low = min(out.values())
            new = tuple(sorted((q, c - low) for q, c in out.items()))
            if new not in seen:
                if len(seen) >= cap:
                    return False, cap
                seen.add(new)
                todo.append(new)
    return True, len(seen)


def dropped(g, weights, gaps, word):
    """States that lie on an optimal path for word but that pruning removes, over all positions."""
    arcs = moves(g, weights)
    full, cut = [{0: 0}], [{0: 0}]
    for i in word:
        full.append(advance(arcs, full[-1], i))
        cut.append(advance(arcs, cut[-1], i, gaps))
    if not full[-1]:
        return 0
    low = min(full[-1].values())
    live = {q for q, c in full[-1].items() if c == low}
    lost = 0
    for k in range(len(word), -1, -1):
        lost += sum(cut[k].get(q) != full[k][q] for q in live)
        if k:
            live = {q for q, c in full[k - 1].items() for to, d in arcs[q].get(word[k - 1], ()) if to in live and c + d == full[k][to]}
    return lost


def bound(spec, weights):
    """The B of the card."""
    size = {"tier": len, "frag": lambda f: len(f["tone"].split())}
    total = sum(weights[n] * sum(map(size[kind], what)) for n, (kind, what) in spec.items() if kind in size)
    return total + sum(weights[n] for n, (kind, _) in spec.items() if kind == "slot")


SLOT = {
    "ident": lambda i, o: int((i["tone"] and i["tone"][0]) != (o["tone"] and o["tone"][0])),
    "relink": lambda i, o: int(bool(i["tone"] and i["tone"][1]) != bool(o["tone"] and o["tone"][1])),
    "few": lambda i, o: int(bool(o["tone"] and o["tone"][1])),
    "no_H": lambda i, o: int(bool(o["tone"]) and o["tone"][0] == "H"),
    "H_on_D": lambda i, o: int(bool(o["tone"]) and o["tone"][0] == "H" and o["voice"][0] == "D"),
}


def build(labels, spec):
    make = {
        "tier": lambda pats: banned_on_tier("tone", *pats),
        "frag": lambda rows: banned_fragments(*map(Fragment.parse, rows)),
        "slot": lambda name: per_slot(SLOT[name]),
        "mode": lambda _: Machine(None, lambda s, x: mode(s, x["tone"])),
    }
    constraints = {n: make[kind](what) for n, (kind, what) in spec.items()}
    return FragmentGrammar({"tone": labels, "voice": ["T", "D"]}, {"tone": labels}, constraints).grammar


def mode(first, cell):
    """Each element that differs from the first one: local on no tier."""
    if not (cell and cell[1]):
        return first, 0
    return first or cell[0], int(first not in (None, cell[0]))


def draw(rng):
    tones = rng.choice(("HL", "HL", "HLM"))
    labels = [*([None] if rng.random() < 0.6 else []), *tones]
    longest = 4 if tones == "HL" else 3
    spec = {}
    for k in range(rng.choice((1, 1, 2))):
        some = {"".join(rng.choices(tones, k=rng.randint(2, longest))) for _ in range(rng.choice((1, 2)))}
        spec[f"t{k}"] = ("tier", sorted(some))
    if rng.random() < 0.4:
        cells = [rng.choice([x for l in labels for x in ([l, "-"] if l else ["."])]) for _ in range(2)]
        if cells[0] != "-" and not (cells[0] == "." and cells[1] == "-"):
            spec["f"] = ("frag", [{"tone": " ".join(cells)}])
    for name in rng.sample(sorted(SLOT), rng.choice((1, 2, 3))):
        spec[name] = ("slot", name)
    return labels, spec, {n: rng.choice((1, 2, 3, 5, 8, 13)) for n in spec}


def test(job, cap=CAP):
    labels, spec, weights = job
    g = build(labels, spec)
    r = closure(g, hg(g, **weights), cap, threads=1)
    return r.closed, r.vectors, gap(g, weights, 200)


def sample(job):
    seed, count = job
    rng, start = random.Random(seed), time.time()
    out = {"tested": 0, "largest": 0, "no gap": [], "above B": [], "suspects": [], "tight": 0}
    for _ in range(count):
        if time.time() - start > 45:
            break
        g = draw(rng)
        closed, vectors, found = test(g)
        out["tested"] += 1
        if closed:
            out["largest"] = max(out["largest"], vectors)
        else:
            out["suspects"].append(g)
        if found is None:
            out["no gap"].append(g)
        else:
            top, B = max(found.values()), bound(g[1], g[2])
            out["tight"] = max(out["tight"], top / B)
            if top > B:
                out["above B"].append((g, top, B))
    return out


def retry(job):
    labels, spec, weights = job
    g = build(labels, spec)
    gaps, rng = gap(g, weights, 200), random.Random(5)
    words = [rng.choices(g.inputs, k=rng.randint(1, 12)) for _ in range(40)]
    lost = sum(dropped(g, weights, gaps, word) for word in words)
    # Control: pruning at half the gap should remove states that are needed.
    half = sum(dropped(g, weights, {k: v // 2 for k, v in gaps.items()}, word) for word in words)
    return (*gap_closure(g, weights, gaps, RETRY), lost, half)


if __name__ == "__main__":
    count, seeds, first = (int(a) for a in (sys.argv[1:] + ["400", "6", "1"][len(sys.argv) - 1 :]))
    start = time.time()
    # Control: the same kind of grammar with a constraint that is local on no tier must fail both tests.
    for labels in (["H", "L"], [None, "H", "L"]):
        spec = {"mode": ("mode", None), "relink": ("slot", "relink"), "ident": ("slot", "ident")}
        closed, vectors, found = test((labels, spec, {"mode": 3, "relink": 2, "ident": 1}))
        print(f"control {labels}: closed={closed} at {vectors}, gap={'above 200' if found is None else 'finite'}")
        assert not closed and found is None, "control failed"
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
        found = list(pool.map(sample, [(s, count) for s in range(first, first + seeds)]))
        suspects = [g for f in found for g in f["suspects"]]
        print(f"tested {sum(f['tested'] for f in found)}; most vectors when closed {max(f['largest'] for f in found)}")
        print(f"hit the {CAP} cap: {len(suspects)}")
        for key in ("no gap", "above B"):
            print(f"{key}: {sum(len(f[key]) for f in found)}", *[x for f in found for x in f[key]][:3])
        print(f"largest gap / B: {max(f['tight'] for f in found):.2f}; {time.time() - start:.0f}s", flush=True)
        again = list(pool.map(retry, suspects[:150]))
        print(f"suspects rerun with gap pruning, cap {RETRY}: {len(again)}, of which closed {sum(r[0] for r in again)}")
        print(f"needed states dropped: {sum(r[2] for r in again)}; grammars where half the gap drops one: "
              f"{sum(r[3] > 0 for r in again)}; {time.time() - start:.0f}s")
