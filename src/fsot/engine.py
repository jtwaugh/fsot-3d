"""Contenders (Riggle) and single-grammar optima over infinite candidate sets (SPEC 3-4)."""

from .grammar import Grammar


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


# --- contenders -----------------------------------------------------------


def _rankable(ercs):
    """Recursive constraint demotion on (winner-preferring, loser-preferring) bitmasks."""
    while ercs:
        losers = 0
        for _, l in ercs:
            losers |= l
        rest = [(w, l) for w, l in ercs if not w & ~losers]
        if len(rest) == len(ercs):
            return False
        ercs = rest
    return True


def _erc(a, b):
    w = l = 0
    bit = 1
    for x, y in zip(a, b):
        if x < y:
            w |= bit
        elif x > y:
            l |= bit
        bit <<= 1
    return w, l


def undominated(profiles):
    """The profiles that are optimal under at least one ranking.

    Recursive constraint demotion, on many profiles at once. Rank every constraint on which no rival beats p, drop
    the rivals that this rules out, and repeat. Profiles with the same such constraints keep the same rivals."""
    out, todo = set(), [(list(set(profiles)),) * 2]
    while todo:
        rivals, asked = todo.pop()
        if len(rivals) < 2:
            out.update(asked)
            continue
        lowest = dict.fromkeys(rivals, 0)  # as a bitmask: the constraints on which this rival has the fewest
        for k, column in enumerate(zip(*rivals)):
            low, bit = min(column), 1 << k
            for q, x in zip(rivals, column):
                if x == low:
                    lowest[q] |= bit
        groups = {}
        for p in asked:
            groups.setdefault(lowest[p], []).append(p)
        for top, group in groups.items():
            left = [q for q in rivals if lowest[q] & top == top]
            if len(left) < len(rivals):  # otherwise no constraint tells group from what is left, and it loses
                todo.append((left, group))
    return out


def _extend(cell, new, cost, o):
    """Add to a cell every candidate of another one, with one more arc. Nothing is pruned."""
    for p, outs in new.items():
        cell.setdefault(add(p, cost), set()).update([s + o for s in outs] if o else outs)


def _prune(cell):
    keep = undominated(cell)
    return {p: s for p, s in cell.items() if p in keep}


def _contender_closure(g, cells):
    todo = set(cells)
    while todo:
        q = todo.pop()
        for to, o, cost in g.arcs[q].get("", ()):
            old = cells.get(to, {})
            new = {p: set(outs) for p, outs in old.items()}
            _extend(new, cells[q], cost, o)
            cells[to] = _prune(new)
            if cells[to] != old:
                todo.add(to)
    return cells


def contenders(g: Grammar, word):
    """{profile: set of outputs} for every candidate optimal under some ranking."""
    cells = _contender_closure(g, {0: {(0,) * len(g.names): {""}}})
    for a in word:
        nxt = {}
        for q, cell in cells.items():
            for to, o, cost in g.arcs[q].get(a, ()):
                _extend(nxt.setdefault(to, {}), cell, cost, o)
        # Pruning once all arcs are in gives the same cells as pruning after each: what loses to some
        # of the candidates under every ranking loses to all of them.
        cells = _contender_closure(g, {q: _prune(cell) for q, cell in nxt.items()})
    total = {}
    for cell in cells.values():
        _extend(total, cell, (0,) * len(g.names), "")
    return _prune(total)


# --- one ranking or one weighting -----------------------------------------


def ot(g, *ranking):
    """Score for a total ranking, highest first. Scores are compared lexicographically."""
    if sorted(ranking) != sorted(g.names):
        raise ValueError("ranking must list every constraint once")
    order = [g.names.index(n) for n in ranking]
    return lambda p: tuple(p[i] for i in order)


def hg(g, **weights):
    """Score for positive integer weights. Scale rational weights to integers first."""
    if set(weights) != set(g.names):
        raise ValueError("weights must cover every constraint")
    if not all(isinstance(w, int) and w > 0 for w in weights.values()):
        raise ValueError("weights must be positive integers")
    ws = [weights[n] for n in g.names]
    return lambda p: (sum(w * x for w, x in zip(ws, p)),)


def _reaching(bad, edges):
    """Every node with a path into bad."""
    while more := {a for a, b, _ in edges if b in bad} - bad:
        bad |= more
    return bad


class Scored:
    """A grammar under one score, with the safe pruning bound of SPEC 5."""

    def __init__(self, g, score, inputs=None):
        """inputs: the only input symbols that will be read, to save work. None means all."""
        self.arcs = [
            {
                i: [(to, o, score(c)) for to, o, c in arcs]
                for i, arcs in row.items()
                if inputs is None or i == "" or i in inputs
            }
            for row in g.arcs
        ]
        self.zero = score((0,) * len(g.names))
        bounds = self._integer_bounds if len(self.zero) == 1 else self._bounds
        self.bound = {} if g.forbidden else bounds(g, score)

    def _bounds(self, g, score):
        """bound[p, q]: the most that any output can cost from q beyond its cost from p.
        Pairs where this is unbounded are left out."""
        n = len(g.step)
        best = {(p, q): self.zero for p in range(n) for q in range(n)}
        edges = [
            ((p, q), (g.step[p][c][0], g.step[q][c][0]), sub(score(g.step[q][c][1]), score(g.step[p][c][1])))
            for p, q in best
            for c in g.outputs
        ]
        for _ in range(n * n):
            changed = False
            for a, b, w in edges:
                v = add(w, best[b])
                if v > best[a]:
                    best[a], changed = v, True
            if not changed:
                return best
        # Still growing: drop every pair that can reach a growing pair.
        bad = _reaching({a for a, b, w in edges if add(w, best[b]) > best[a]}, edges)
        return {k: v for k, v in best.items() if k not in bad}

    def _integer_bounds(self, g, score):
        """The same as _bounds for one-number scores. The pair (p, q) is numbered p * n + q."""
        n = len(g.step)
        rows = [[(row[c][0], score(row[c][1])[0]) for c in g.outputs] for row in g.step]
        best = [0] * (n * n)
        edges = [
            (p * n + q, p2 * n + q2, w2 - w)
            for p in range(n)
            for q in range(n)
            for (p2, w), (q2, w2) in zip(rows[p], rows[q])
        ]
        bad = set()
        for _ in range(n * n):
            changed = False
            for a, b, w in edges:
                v = w + best[b]
                if v > best[a]:
                    best[a], changed = v, True
            if not changed:
                break
        else:
            bad = _reaching({a for a, b, w in edges if w + best[b] > best[a]}, edges)
        return {divmod(k, n): (v,) for k, v in enumerate(best) if k not in bad}

    def prune(self, cost):
        """Drop states that no optimal candidate can pass through."""
        return {
            p: c
            for p, c in cost.items()
            if not any((p, q) in self.bound and c > add(d, self.bound[p, q]) for q, d in cost.items())
        }

    def close(self, cost):
        """Cheapest cost of each state after any epenthesis."""
        cost, todo = dict(cost), set(cost)
        while todo:
            q = todo.pop()
            for to, _, w in self.arcs[q].get("", ()):
                v = add(cost[q], w)
                if to not in cost or v < cost[to]:
                    cost[to] = v
                    todo.add(to)
        return self.prune(cost)

    def advance(self, cost, a):
        nxt = {}
        for q, c in cost.items():
            for to, _, w in self.arcs[q].get(a, ()):
                v = add(c, w)
                if to not in nxt or v < nxt[to]:
                    nxt[to] = v
        return self.close(nxt)


def optimum(g, word, score):
    """(score, set of all optimal outputs), or (None, set()) if GEN is empty."""
    m = Scored(g, score, set(word))
    costs = [m.close({0: m.zero})]
    for a in word:
        costs.append(m.advance(costs[-1], a))
    if not costs[-1]:
        return None, set()
    best = min(costs[-1].values())
    into = {}
    for q, row in enumerate(m.arcs):
        for i, arcs in row.items():
            for to, o, w in arcs:
                into.setdefault(to, []).append((q, i, o, w))
    # Walk back along tight arcs only; every such path is optimal.
    outputs, stack = set(), [(len(word), q, "") for q, c in costs[-1].items() if c == best]
    seen = set(stack)
    while stack:
        k, q, tail = stack.pop()
        if k == 0 and q == 0 and costs[0][0] == m.zero:
            outputs.add(tail)
        for p, i, o, w in into.get(q, ()):
            j = k if i == "" else k - 1
            if j < 0 or (i and word[j] != i) or p not in costs[j]:
                continue
            item = (j, p, o + tail)
            if add(costs[j][p], w) == costs[k][q] and item not in seen:
                seen.add(item)
                stack.append(item)
    return best, outputs
