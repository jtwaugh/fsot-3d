"""An exact certificate that one grammar's optimal map is finite-state (SPEC 5)."""

from collections import deque
from dataclasses import dataclass

from .engine import Scored, sub


@dataclass
class Closure:
    closed: bool  # True: the map is finite-state. False: not settled by this cap.
    vectors: int  # distinct relative-cost vectors found
    by_length: list  # new vectors first reached at each input length


INF = float("inf")  # marks an unreachable or pruned state in the integer path


def closure(g, score, cap=2000):
    m = Scored(g, score)
    first, advance = (_integer if len(m.zero) == 1 else _general)(m)
    seen, queue, by_length = {first}, deque([(first, 0)]), [1]
    while queue:
        vector, depth = queue.popleft()
        for a in g.inputs:
            nxt = advance(vector, a)
            if nxt in seen:
                continue
            if len(seen) >= cap:
                return Closure(False, len(seen), by_length)
            seen.add(nxt)
            if len(by_length) <= depth + 1:
                by_length.append(0)
            by_length[depth + 1] += 1
            queue.append((nxt, depth + 1))
    return Closure(True, len(seen), by_length)


def _general(m):
    """(first vector, step function) for any score; vectors are sets of (state, relative cost)."""

    def normal(cost):
        low = min(cost.values(), default=m.zero)
        return frozenset((q, sub(c, low)) for q, c in cost.items())

    return normal(m.close({0: m.zero})), lambda vector, a: normal(m.advance(dict(vector), a))


def _integer(m):
    """The same as _general for one-number scores; vectors are tuples of costs indexed by state."""
    n = len(m.arcs)
    arcs = {}  # arcs[input][state] = [(next, cost)]
    for i in {"", *(i for row in m.arcs for i in row)}:
        arcs[i] = [[(to, w) for to, _, (w,) in row.get(i, ())] for row in m.arcs]
    bounds = [[] for _ in range(n)]
    for (p, q), (b,) in m.bound.items():
        bounds[p].append((q, b))

    def close(cost):
        """Epenthesis, pruning and normalizing; changes cost in place."""
        todo = [q for q in range(n) if cost[q] < INF]
        while todo:
            q = todo.pop()
            c = cost[q]
            for to, w in arcs[""][q]:
                if c + w < cost[to]:
                    cost[to] = c + w
                    todo.append(to)
        kept = cost[:]
        for p, c in enumerate(cost):
            if c < INF:
                for q, b in bounds[p]:
                    if c > cost[q] + b:
                        kept[p] = INF
                        break
        low = min(kept)
        return tuple([c - low if c < INF else INF for c in kept])

    def advance(vector, a):
        nxt = [INF] * n
        for c, row in zip(vector, arcs.get(a, ())):  # no arcs: no state can read a
            if c < INF:
                for to, w in row:
                    if c + w < nxt[to]:
                        nxt[to] = c + w
        return close(nxt)

    return close([0] + [INF] * (n - 1)), advance
