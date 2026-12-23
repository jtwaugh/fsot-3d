"""Independent check of SPEC 6 and the Western Bade models. Imports nothing from src/fsot.

Graphs are lists of elements (label, first slot, last slot), never symbol strings. Every
output graph is enumerated, and constraints are read off the elements."""

from functools import lru_cache


def tier_graphs(n, labels, empty=False):
    """Every way to lay labelled, unbroken, ordered elements on n slots."""
    if n == 0:
        return [[]]
    out = [g for g in tier_graphs(n - 1, labels, empty)] if empty else []
    for size in range(1, n + 1):
        for rest in tier_graphs(n - size, labels, empty):
            out += [rest + [(l, n - size, n - 1)] for l in labels]
    return out


def read(row):
    """Elements of a row in the evidence notation."""
    out = []
    for k, c in enumerate(row.split()):
        if c == "-":
            out[-1] = (out[-1][0], out[-1][1], k)
        elif c != ".":
            out.append((c, k, k))
    return out


def carrier(graph, k):
    return next((e for e in graph if e[1] <= k <= e[2]), None)


def tier_runs(graph, pattern):
    seq = [e[0] for e in graph]
    return sum(seq[i : i + len(pattern)] == list(pattern) for i in range(len(seq)))


def bade(tone, laryngeal, phrase, out, derived_only):
    """Violations: anchor, edge, no_H_on_voiced, no_L_on_voiceless, ocp, no_L, ident, relink."""
    slots = range(max(e[2] for e in tone) + 1)
    was = [carrier(tone, k)[0] for k in slots]
    now = [carrier(out, k)[0] for k in slots]
    begins, began = {e[1] for e in out}, {e[1] for e in tone}
    kept = [k for k in slots if was[k] == now[k]]

    def linked(label, onset):
        hit = [k for _, a, b in out for k in range(a, b + 1) if now[k] == label and (onset, k, k) in laryngeal]
        return sum(not (derived_only and was[k] == label) for k in hit)

    return (
        sum(was[a] != l for l, a, _ in out),
        sum(k in began and k not in begins and any(p[1] == k for p in phrase) for k in kept),
        linked("H", "D"),
        linked("L", "T"),
        sum(x[0] == y[0] == "H" and x[2] + 1 == y[1] for x, y in zip(out, out[1:])),
        now.count("L"),
        len(was) - len(kept),
        sum((k in began) != (k in begins) for k in kept),
    )


def table(form, derived_only):
    """{violations: set of output label rows} over every fully toned output graph."""
    tone, lar, phrase = (read(form[t]) for t in ("tone", "laryngeal", "phrase"))
    n, out = len(form["tone"].split()), {}
    for g in tier_graphs(n, "HL"):
        labels = tuple(carrier(g, k)[0] for k in range(n))
        out.setdefault(bade(tone, lar, phrase, g, derived_only), set()).add(labels)
    return out


def winners(profiles):
    """Every profile that wins under some ranking, by trying all rankings with shared prefixes."""
    size = len(next(iter(profiles)))

    @lru_cache(None)
    def rec(left, unused):
        if len(left) == 1 or not unused:
            return left
        found = frozenset()
        for c in unused:
            low = min(p[c] for p in left)
            found |= rec(frozenset(p for p in left if p[c] == low), unused - {c})
        return found

    return set(rec(frozenset(profiles), frozenset(range(size))))


def fitting_ranking(forms, derived_only):
    """A ranking (constraint indices, best first) that yields 'out' for every form, or None.
    Depth-first over rankings; a branch dies once some form has lost every attested output."""
    start = []
    for f in forms:
        t = table(f, derived_only)
        start.append((t, {tuple(f["out"].split())}))
    size = len(next(iter(start[0][0])))
    dead = set()

    def rec(alive, order):
        if any(not any(t[p] == want for p in a) for a, (t, want) in zip(alive, start)):
            return None
        if len(order) == size:
            return order
        key = tuple(alive)
        if (key, frozenset(order)) in dead:
            return None
        for c in range(size):
            if c not in order:
                nxt = [frozenset(p for p in a if p[c] == min(x[c] for x in a)) for a in alive]
                if (hit := rec(nxt, order + (c,))) is not None:
                    return hit
        dead.add((key, frozenset(order)))
        return None

    return rec([frozenset(t) for t, _ in start], ())
