"""Grammars: a table of segment pairs plus output-reading constraint machines (SPEC 1-2)."""

from collections import deque
from dataclasses import dataclass, field
from operator import add


@dataclass(frozen=True)
class Markedness:
    """A complete DFA over the output alphabet. delta[state][symbol] = (next, violations)."""

    start: object
    delta: dict


def banned(alphabet, *strings):
    """One violation for each occurrence of each banned substring (strictly local)."""
    if not strings or "" in strings:
        raise ValueError("banned substrings must be non-empty")
    prefixes = {s[:i] for s in strings for i in range(len(s))}
    delta = {}
    for p in prefixes:
        delta[p] = {}
        for c in alphabet:
            text = p + c
            nxt = next(text[i:] for i in range(len(text) + 1) if text[i:] in prefixes)
            delta[p][c] = (nxt, sum(text.endswith(s) for s in strings))
    return Markedness("", delta)


def edit_faith(alphabet, max_=None, dep=None, ident=None):
    """Pair table for MAX, DEP and IDENT. Pass the name of each constraint to use;
    an operation whose name is None is not available to GEN."""
    pairs = {(a, a): {} for a in alphabet}
    for a in alphabet:
        if max_:
            pairs[a, ""] = {max_: 1}
        if dep:
            pairs["", a] = {dep: 1}
        if ident:
            pairs.update({(a, b): {ident: 1} for b in alphabet if a != b})
    return pairs


@dataclass
class Grammar:
    """names: constraint order used in every violation profile.
    pairs: {(input, output): {constraint: violations}}; "" is the empty string.
    marked: {constraint: Markedness}.
    forbidden: output substrings GEN may never produce, or a Markedness whose violating arcs
    GEN may never take."""

    names: tuple
    pairs: dict
    marked: dict = field(default_factory=dict)
    forbidden: tuple | Markedness = ()

    def __post_init__(self):
        self.names = tuple(self.names)
        index = {n: i for i, n in enumerate(self.names)}
        if len(index) != len(self.names):
            raise ValueError("duplicate constraint name")
        used = {n for cost in self.pairs.values() for n in cost} | set(self.marked)
        if used != set(self.names):
            raise ValueError(f"constraints declared and used differ: {used ^ set(self.names)}")
        if ("", "") in self.pairs:
            raise ValueError("the pair ('', '') is not allowed")
        self.inputs = sorted({i for i, _ in self.pairs if i})
        self.outputs = sorted({o for _, o in self.pairs if o})
        machines = [(index[n], m) for n, m in self.marked.items()]
        if self.forbidden:
            ban = self.forbidden
            machines.append((None, ban if isinstance(ban, Markedness) else banned(self.outputs, *ban)))
        zero = (0,) * len(self.names)

        # Reachable product of the output machines: step[state][symbol] = (next, profile) or None.
        start = tuple(m.start for _, m in machines)
        ids, queue, self.step = {start: 0}, deque([start]), []
        while queue:
            state = queue.popleft()
            row = {"": (ids[state], zero)}
            for c in self.outputs:
                cost, nxt, ok = list(zero), [], True
                for part, (i, m) in zip(state, machines):
                    to, v = m.delta[part][c]
                    nxt.append(to)
                    if i is None:
                        ok = ok and not v
                    else:
                        cost[i] += v
                if not ok:
                    row[c] = None
                    continue
                nxt = tuple(nxt)
                if nxt not in ids:
                    ids[nxt] = len(ids)
                    queue.append(nxt)
                row[c] = (ids[nxt], tuple(cost))
            self.step.append(row)

        # arcs[state][input symbol or ""] = [(next, output, profile)]
        self.arcs = [{} for _ in self.step]
        by_output = {}  # only the pairs whose output a state allows are looked at; k keeps their order
        for k, ((i, o), faith) in enumerate(self.pairs.items()):
            by_output.setdefault(o, []).append((k, i, o, tuple(faith.get(n, 0) for n in self.names)))
        sums = {}
        for q, row in enumerate(self.step):
            for _, i, o, faith in sorted(x for o, xs in by_output.items() if row[o] is not None for x in xs):
                to, mark = row[o]
                if (cost := sums.get((mark, faith))) is None:
                    cost = sums[mark, faith] = tuple(map(add, mark, faith))
                    if min(cost, default=0) < 0:
                        raise ValueError("violations must be non-negative")
                self.arcs[q].setdefault(i, []).append((to, o, cost))
        self._reject_free_epenthesis(zero)

    def _reject_free_epenthesis(self, zero):
        """A cycle of cost-free epenthesis would give infinitely many tied outputs."""
        free = {q: {to for to, _, c in arcs.get("", ()) if c == zero} for q, arcs in enumerate(self.arcs)}
        while free:
            sinks = [q for q, tos in free.items() if not tos & free.keys()]
            if not sinks:
                raise ValueError("GEN has a cycle of cost-free epenthesis")
            for q in sinks:
                del free[q]
