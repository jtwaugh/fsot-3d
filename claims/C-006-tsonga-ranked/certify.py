"""Certify that one strictly ranked grammar has a finite-state map. See proof.md.

    python3 claims/C-006-tsonga-ranked/certify.py        about 15 s

build(g, K) makes a finite transducer by capping relative costs at K. check(...) then decides,
for all input lengths at once, whether it gives exactly the optimal outputs. The ranking is the
order of g.names. Only for grammars without epenthesis."""

import sys
import time
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from fsot.grammar import Grammar, banned, edit_faith  # noqa: E402
from fsot.models import _TSONGA, _tsonga, models  # noqa: E402

INF = float("inf")


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def build(g, K, limit=5000):
    """(states, delta). A state is {product state: capped cost relative to the cheapest}.
    delta[state, input] = (next state, tight arcs {(from, output, to)}). None past the limit."""
    if any("" in row for row in g.arcs):
        raise ValueError("epenthesis is not supported")
    start = ((0, (0,) * len(g.names)),)
    ids, todo, delta = {start: 0}, [start], {}
    while todo:
        state = todo.pop()
        for a in g.inputs:
            new = {}
            arcs = [(q, o, to, add(c, w)) for q, c in state for to, o, w in g.arcs[q].get(a, ())]
            for _, _, to, c in arcs:
                new[to] = min(c, new.get(to, c))
            if not new:
                continue
            low = min(new.values())
            nxt = tuple(sorted((q, tuple(max(-K, min(K, x)) for x in sub(c, low))) for q, c in new.items()))
            if nxt not in ids:
                if len(ids) >= limit:
                    return None
                ids[nxt] = len(ids)
                todo.append(nxt)
            delta[ids[state], a] = ids[nxt], frozenset((q, o, to) for q, o, to, c in arcs if c == new[to])
    return [dict(s) for s in ids], delta


def rivals(g, states, delta):
    """Graph of pairs (accepted output so far, any output so far) for the same input. A node is
    (state, y's product state, z's product state, has z left the tight arcs?). An edge carries
    cost of z minus cost of y, the smallest one when several join the same nodes."""
    zero = (0,) * len(g.names)
    cost = {(q, a, o, to): c for q, row in enumerate(g.arcs) for a, l in row.items() for to, o, c in l}
    ways, back = {}, {}
    for (v, a), (w, tight) in delta.items():
        for q, o, to in tight:
            ways.setdefault((v, q), []).append((a, o, w, to))
            back.setdefault((w, to), set()).add((v, q))
    live = {(v, q) for v, s in enumerate(states) for q, c in s.items() if c == zero}
    todo = list(live)
    while todo:
        fresh = back.get(todo.pop(), set()) - live
        live |= fresh
        todo += fresh
    nodes, edges = [(0, 0, 0, False)], []
    ids = {nodes[0]: 0}
    for v, q, p, left in nodes:
        best = {}
        for a, o, w, to in ways.get((v, q), ()):
            if (w, to) in live:
                y, tight = cost[q, a, o, to], delta[v, a][1]
                for pt, oz, z in g.arcs[p].get(a, ()):
                    key, d = (w, to, pt, left or (p, oz, pt) not in tight), sub(z, y)
                    best[key] = min(d, best.get(key, d))
        for key in best:
            if key not in ids:
                ids[key] = len(nodes)
                nodes.append(key)
        edges.append([(ids[key], d) for key, d in best.items()])
    return nodes, edges


def floors(edges, size):
    """For each node, a lexicographic lower bound on every path from node 0: exact, except that
    a component that can fall forever is -inf and ends the list."""
    n = len(edges)
    out, alive, kept = [[] for _ in range(n)], set(range(n)), edges
    for k in range(size):
        d, parent = [INF] * n, [None] * n
        d[0], todo, waiting, pops = 0, deque([0]), {0}, 0

        def sink(x):
            stack = [x]
            while stack:
                x = stack.pop()
                if d[x] > -INF:
                    d[x] = -INF
                    stack += [y for y, _ in kept[x]]

        while todo:
            x = todo.popleft()
            waiting.discard(x)
            pops += 1
            if d[x] > -INF:
                for y, c in kept[x]:
                    if d[x] + c[k] < d[y]:
                        d[y], parent[y] = d[x] + c[k], x
                        if y not in waiting:
                            waiting.add(y)
                            todo.append(y)
            if pops % n == 0:  # a cycle of parents is a cycle of negative cost
                seen = [None] * n
                for root in range(n):
                    x = root
                    while x is not None and d[x] > -INF and seen[x] is None:
                        seen[x], x = root, parent[x]
                    if x is not None and d[x] > -INF and seen[x] == root:
                        sink(x)
        for x in alive:
            out[x].append(d[x])
        alive = {x for x in alive if d[x] > -INF}
        kept = [
            [(y, c) for y, c in kept[x] if y in alive and d[x] + c[k] == d[y]] if x in alive else [] for x in range(n)
        ]
    return out


def check(g, states, delta):
    """(transducer states, nodes, edges, failures). Without failures, the transducer gives exactly
    the optimal outputs of every input."""
    zero = (0,) * len(g.names)
    nodes, edges = rivals(g, states, delta)
    failures = []
    for (v, q, p, left), low in zip(nodes, floors(edges, len(zero))):
        if states[v][q] == zero:
            sign = next((x for x in low if x), 0)
            if sign < 0 or (sign == 0 and (left or states[v][p] != zero)):
                failures.append(((v, q, p, left), low))
    size = len({(v, q) for v, q, _, _ in nodes})  # every useful pair occurs, with z = y
    return size, len(nodes), sum(map(len, edges)), failures


def certify(g, K, limit=5000):
    made = build(g, K, limit)
    if made is None:
        return f"cap {K}: over {limit} cost maps, not settled"
    size, nodes, edges, failures = check(g, *made)
    verdict = f"REJECTED, {len(failures)} failures" if failures else "EXACT, so the map is finite-state"
    return f"cap {K}: {len(made[0])} cost maps, {size} states, {nodes} nodes, {edges} edges: {verdict}"


def majority():
    """C-001: not finite-state, so no cap may pass."""
    return Grammar(("AGREE", "IDENT"), edit_faith("ab", ident="IDENT"), {"AGREE": banned("ab", "ab", "ba")})


if __name__ == "__main__":
    tsonga = _tsonga().grammar
    assert tsonga.names == _TSONGA
    runs = [("majority rule (control)", majority(), (1, 2, 5, 20, 80)), ("tsonga", tsonga, (1, 2, 3))]
    for name, analysis in models()["western-bade"].items():
        g = analysis.grammar.grammar
        assert g.names == analysis.ranking
        runs.append((f"western-bade {name}", g, (1,)))
    for name, g, caps in runs:
        for K in caps:
            t = time.time()
            print(f"{name}: {certify(g, K)} ({time.time() - t:.1f} s)", flush=True)
