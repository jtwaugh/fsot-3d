"""Certify that the strictly ranked Bemba grammar has a finite-state map on legal inputs. See proof.md.

    python3 claims/C-007-bemba-ranked/certificate.py        about 10 s

legal(fg) restricts the compiled grammar to legal inputs. build and check are C-006's."""

import sys
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "C-006-tsonga-ranked"))
from certify import _tsonga, build, check  # noqa: E402  (also puts src on the path)
from fsot.fragments import EDGE, joins, marks  # noqa: E402
from fsot.models import _BEMBA, _bemba  # noqa: E402


def legal(fg):
    """fg.grammar times the automaton of legal inputs: one edge symbol, first, and then slots
    in which every open element continues an element of the slot before. The arcs of an illegal
    symbol are missing. An automaton state is the label each tier could continue."""
    start = (0, None)

    def step(last, a):
        if (a == EDGE) != (last is None):
            return None
        if a == EDGE:
            return (None,) * len(fg.tiers)
        p = fg.decode[a]
        if not joins(tuple(label and (label, True) for label in last), p):
            return None
        return tuple(m[-1][0] if m else None for m in map(marks, p))

    ids, order, arcs = {start: 0}, [start], []
    for q, last in order:
        row = {}
        for a, ways in fg.grammar.arcs[q].items():
            if (nxt := step(last, a)) is None:
                continue
            for to, o, c in ways:
                if (to, nxt) not in ids:
                    ids[to, nxt] = len(ids)
                    order.append((to, nxt))
                row.setdefault(a, []).append((ids[to, nxt], o, c))
        arcs.append(row)
    return SimpleNamespace(names=fg.grammar.names, inputs=fg.grammar.inputs, arcs=arcs)


def weighted(g, weights):
    """The same arcs with one constraint, whose cost is the weighted sum."""
    arcs = [
        {a: [(to, o, (sum(w * x for w, x in zip(weights, c)),)) for to, o, c in ways] for a, ways in row.items()}
        for row in g.arcs
    ]
    return SimpleNamespace(names=("sum",), inputs=g.inputs, arcs=arcs)


def report(name, g, K):
    t = time.time()
    states, delta = build(g, K)
    size, nodes, edges, failures = check(g, states, delta)
    verdict = f"REJECTED, {len(failures)} failures" if failures else "EXACT, so the map is finite-state"
    print(
        f"{name}, cap {K}: {len(g.arcs)} product states, {len(states)} cost maps, {size} useful pairs, "
        f"{nodes} nodes, {edges} edges: {verdict} ({time.time() - t:.1f} s)",
        flush=True,
    )
    return failures


if __name__ == "__main__":
    bemba = _bemba()
    assert bemba.grammar.names == _BEMBA
    for K in (1, 2, 3, 5):
        report("bemba, legal inputs", legal(bemba), K)
    for K in (1, 2, 3):
        report("bemba, every string", bemba.grammar, K)
    for K in (120, 200, 400):
        g = weighted(legal(bemba), (200, 100, 60, 40, 20, 10, 1))
        report("bemba, legal inputs, weights 200 100 60 40 20 10 1", g, K)
    report("tsonga, legal inputs (control)", legal(_tsonga()), 2)
