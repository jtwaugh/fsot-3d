"""Test the construction and the size bound in proof.md. Imports nothing from src/fsot.

Builds the transducer of the proof for random grammars, then compares its outputs with brute force.
Usage: kill_bound.py [grammars] [seed]
"""

import random
import sys
import time
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from checker.brute import candidates, count, hg_winners  # noqa: E402

INF = float("inf")


class Transducer:
    """bans: [(string, weight)]. pairs: {(input, output): cost}. cut: the threshold B, or a wrong one."""

    def __init__(self, sigma, bans, pairs, cut=None):
        self.pairs, self.bans = pairs, bans
        self.names = sorted({s[:i] for s, _ in bans for i in range(len(s))}, key=lambda s: (len(s), s))
        ids = {s: i for i, s in enumerate(self.names)}
        self.B = sum(w * (len(s) - 1) for s, w in bans)
        self.cut = self.B if cut is None else cut
        self.go = []  # go[state][symbol] = (next, markedness cost)
        for q in self.names:
            row = {"": (ids[q], 0)}
            for c in sigma:
                text = q + c
                to = next(text[i:] for i in range(len(text) + 1) if text[i:] in ids)
                row[c] = (ids[to], sum(w for s, w in bans if text.endswith(s)))
            self.go.append(row)
        self.steps = {}
        self.first = self.close([0] + [INF] * (len(self.names) - 1))

    def arcs(self, q, i):
        for (x, o), f in self.pairs.items():
            if x == i:
                to, m = self.go[q][o]
                yield to, o, f + m

    def close(self, v):
        """Epenthesis to a fixed point, then subtract the minimum and drop what is above the cut."""
        changed = True
        while changed:
            changed = False
            for q, c in enumerate(v):
                if c < INF:
                    for to, _, w in self.arcs(q, ""):
                        if c + w < v[to]:
                            v[to], changed = c + w, True
        low = min(v)
        return (None, 0) if low == INF else (tuple(c - low if c - low <= self.cut else INF for c in v), low)

    def step(self, t, a):
        if (t, a) not in self.steps:
            v = [INF] * len(t)
            for q, c in enumerate(t):
                if c < INF:
                    for to, _, w in self.arcs(q, a):
                        v[to] = min(v[to], c + w)
            self.steps[t, a] = self.close(v)
        return self.steps[t, a]

    def outputs(self, word):
        """Every output of an accepting path."""

        def spread(t, cell):
            todo = [(q, s) for q in cell for s in cell[q]]
            while todo:
                q, s = todo.pop()
                for to, o, w in self.arcs(q, ""):
                    if t[to] < INF and t[q] + w == t[to] and s + o not in cell.setdefault(to, set()):
                        cell[to].add(s + o)
                        todo.append((to, s + o))
            return cell

        t = self.first[0]
        cell = spread(t, {0: {""}})
        for a in word:
            t2, low = self.step(t, a)
            if t2 is None:
                return set()
            new = {}
            for q, outs in cell.items():
                for to, o, w in self.arcs(q, a):
                    if t2[to] < INF and t[q] + w == t2[to] + low:
                        new.setdefault(to, set()).update(s + o for s in outs)
            t, cell = t2, spread(t2, new)
        return set().union(*(outs for q, outs in cell.items() if t[q] == 0))

    def vectors(self, inputs, cap):
        seen, todo = {self.first[0]}, [self.first[0]]
        while todo and len(seen) < cap:
            t = todo.pop()
            for a in inputs:
                u = self.step(t, a)[0]
                if u is not None and u not in seen:
                    seen.add(u)
                    todo.append(u)
        return seen, not todo

    def largest_gap(self, sigma):
        """The most one output costs from one state beyond its cost from another. The proof says <= B."""
        n, k = len(self.go), max(len(s) for s, _ in self.bans) - 1
        gap = {(p, q): 0 for p in range(n) for q in range(n)}
        for _ in range(k):  # after k symbols the states have merged
            gap = {
                (p, q): max([0] + [self.go[q][c][1] - self.go[p][c][1] + gap[self.go[p][c][0], self.go[q][c][0]] for c in sigma])
                for p, q in gap
            }
        for u in product(sigma, repeat=k):  # they really have
            ends = set()
            for q in range(n):
                for c in u:
                    q = self.go[q][c][0]
                ends.add(q)
            assert len(ends) == 1, "states did not merge"
        return max(gap.values())


def grammar(rng):
    sigma = rng.choice(("ab", "ab", "abc"))
    top = 4 if sigma == "ab" else 3
    strings = {"".join(rng.choices(sigma, k=rng.randint(1, top))) for _ in range(rng.randint(1, 3))}
    bans = [(s, rng.randint(1, 4)) for s in sorted(strings)]
    pairs = {(a, a): 0 for a in sigma}
    # Unequal costs, and operations missing for some segments: the proof allows any table.
    kinds = rng.choice(("sub", "del", "sub del", "sub del ins"))
    for a in sigma:
        for b in sigma:
            if "sub" in kinds and a != b and rng.random() < 0.8:
                pairs[a, b] = rng.randint(1, 3)
        if "del" in kinds and rng.random() < 0.8:
            pairs[a, ""] = rng.randint(1, 3)
        if "ins" in kinds and rng.random() < 0.8:
            pairs["", a] = rng.randint(1, 3)
    return sigma, bans, pairs


def brute(sigma, bans, pairs, words):
    """{word: optimal outputs}, leaving out words where a longer output might still win."""
    names = [s for s, _ in bans] + ["faith"]
    marked = {s: count(s) for s, _ in bans}
    table = {pair: {"faith": f} for pair, f in pairs.items()}
    insert = min((f for (i, _), f in pairs.items() if not i), default=None)
    found = {}
    for word in words:
        longest = len(word) + (3 if insert else 0)
        best, outs = hg_winners(candidates(word, table, names, marked, longest), [w for _, w in bans] + [1])
        if not insert or insert * (longest + 1 - len(word)) > best:
            found[word] = outs
    return found


if __name__ == "__main__":
    total, seed = (int(a) for a in (sys.argv[1:] + ["400", "1"][len(sys.argv) - 1 :]))
    rng, start = random.Random(seed), time.time()
    checked = skipped = capped = tight = caught = most = 0
    for _ in range(total):
        sigma, bans, pairs = grammar(rng)
        m = Transducer(sigma, bans, pairs)
        n = len(m.go)
        gap = m.largest_gap(sigma)
        assert gap <= m.B, (bans, gap, m.B)
        tight += gap == m.B
        seen, done = m.vectors(sigma, 3000)
        assert len(seen) <= (m.B + 2) ** n - (m.B + 1) ** n, (bans, len(seen))
        capped += not done
        most = max(most, len(seen))
        length = 6 if len(sigma) == 2 else 4
        if any(not i for i, _ in pairs):
            length = 3
        words = ["".join(w) for k in range(length + 1) for w in product(sigma, repeat=k)]
        truth = brute(sigma, bans, pairs, words)
        skipped += len(words) - len(truth)
        checked += len(truth)
        bad = [w for w, outs in truth.items() if m.outputs(w) != outs]
        assert not bad, ("VIOLATION", bans, pairs, bad[0], m.outputs(bad[0]), truth[bad[0]])
        if gap:  # control: a cut of 0 is too low, and the comparison must notice
            low = Transducer(sigma, bans, pairs, cut=0)
            caught += any(low.outputs(w) != outs for w, outs in truth.items())
    print(f"{total} grammars, {checked} words agree with brute force, {skipped} skipped; {time.time() - start:.0f}s")
    print(f"gap never above B, equal to B in {tight}; most vectors {most}; {capped} stopped at 3000 vectors")
    print(f"control: a cut of 0 gave wrong outputs in {caught} grammars")
