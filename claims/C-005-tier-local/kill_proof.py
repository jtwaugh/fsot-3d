"""Test each step of proof.md on random fragment grammars and on Itunyoso Triqui.

Usage: kill_proof.py [grammars] [seed]. Imports checker/ only, never src/fsot. The machines
here are written again from SPEC 6. Brute force reads violations off elements, not machines.

Unlike kill.py and kill_bound.py: two free tiers in half of the grammars.
For each grammar:
  carry  the exact carry-over of each constraint (a longest walk in the graph of pairs) is at most Lemma 2's K
  gap    on inputs up to length 12, V(q, y) - V(p, y) <= B for all states p, q after the same input
  cut    the vectors, cut at the exact carry-overs, accept exactly the brute-force winners on short inputs
Controls: cutting at 0 must lose winners (asserted on Triqui; few random inputs are long enough to show it), and MODE must have no finite carry-over."""

import random
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from checker.graphs import carrier, tier_graphs, tier_runs, triqui

INF = float("inf")


def cells(labels, empty):
    return [(l, s) for l in labels for s in (True, False)] + [None] * empty


def legal(last, o):
    """last: {tier: label or None}. o: {tier: cell}."""
    return all(c is None or c[1] or last[t] == c[0] for t, c in o.items())


# --- constraints: tiers read, start state, step(state, i, o) -> (state, violations), claimed K, count(i graphs, o graphs, n)


class PerSlot:
    start = None

    def __init__(self, tiers, f, universe):
        self.tiers, self.f = tiers, f
        self.K = 0
        for i, o in universe(tiers):
            conts = [t for t in tiers if o[t] and not o[t][1]]
            for flip in product((0, 1), repeat=len(conts)):
                o2 = {**o, **{t: (o[t][0], True) for t, x in zip(conts, flip) if x}}
                self.K = max(self.K, f(i, o2) - f(i, o))

    def step(self, s, i, o):
        return None, self.f(i, o)

    def count(self, i, o, n):
        return sum(self.f(cells_at(i, k), cells_at(o, k)) for k in range(n))


class Fragments:
    """patterns: lists of {tier: cell}. State: the last few slots."""

    start = ()

    def __init__(self, patterns):
        self.patterns = patterns
        self.tiers = tuple(sorted({t for p in patterns for s in p for t in s}))
        self.wide = max(map(len, patterns)) - 1
        self.K = sum(map(len, patterns))

    def hits(self, slots):
        return sum(
            len(p) <= len(slots) and all(slots[len(slots) - len(p) + k][t] == c for k, s in enumerate(p) for t, c in s.items())
            for p in self.patterns
        )

    def step(self, s, i, o):
        now = s + (tuple(o[t] for t in self.tiers),)
        found = self.hits([dict(zip(self.tiers, x)) for x in now])
        return now[len(now) - min(len(now), self.wide):], found

    def count(self, i, o, n):
        slots = [cells_at(o, k) for k in range(n)]
        return sum(self.hits(slots[: k + 1]) for k in range(n))


class OnTier:
    """State: the last few labels started on the tier."""

    start = ()

    def __init__(self, tier, patterns, free):
        self.tiers, self.patterns = (tier,), patterns
        self.wide = max(map(len, patterns)) - 1
        self.K = sum(map(len, patterns)) if free else 0

    def step(self, s, i, o):
        c = o[self.tiers[0]]
        if c is None or not c[1]:
            return s, 0
        now = s + (c[0],)
        return now[len(now) - min(len(now), self.wide):], sum(now[-len(p):] == p for p in self.patterns)

    def count(self, i, o, n):
        return sum(tier_runs(o[self.tiers[0]], p) for p in self.patterns)


class Mode:
    """Control. One violation per element unlike the first."""

    start, K = None, INF

    def __init__(self, tier):
        self.tiers = (tier,)

    def step(self, s, i, o):
        c = o[self.tiers[0]]
        if c is None or not c[1]:
            return s, 0
        return s or c[0], int(s is not None and c[0] != s)


class Realize:
    """Triqui. State: tone labels since the last slot where an input tone started."""

    start, K, tiers = frozenset(), 1, ("tone",)

    def step(self, s, i, o):
        here = frozenset({o["tone"][0]})
        if i["tone"] and i["tone"][1]:
            return here, int(i["tone"][0] not in s | here)
        return s | here, 0


def cells_at(graphs, k):
    out = {}
    for t, g in graphs.items():
        e = carrier(g, k)
        out[t] = e and (e[0], e[1] == k)
    return out


# --- the grammar


class G:
    def __init__(self, tiers, free, constraints, weights):
        """tiers: {name: (input cells, output cells)}."""
        self.tiers, self.free, self.cons, self.w = tiers, free, constraints, weights
        self.start = (tuple([None] * len(tiers)), tuple(c.start for c in constraints))
        self.memo = {}

    def slots(self, i, tiers):
        """Every output cell choice over an input slot."""
        for combo in product(*(self.tiers[t][1] if t in self.free else [i[t]] for t in tiers)):
            yield dict(zip(tiers, combo))

    def arcs(self, state, key):
        """[(output symbol, next state, cost)] from state over the input slot key."""
        if (state, key) not in self.memo:
            last, inner = state
            names = tuple(self.tiers)
            i, before, out = dict(zip(names, key)), dict(zip(names, last)), []
            for o in self.slots(i, names):
                if legal(before, o):
                    moved = [c.step(s, i, o) for c, s in zip(self.cons, inner)]
                    to = (tuple(o[t] and o[t][0] for t in names), tuple(m[0] for m in moved))
                    out.append((tuple(o.values()), to, sum(w * m[1] for w, m in zip(self.w, moved))))
            self.memo[state, key] = out
        return self.memo[state, key]

    def carry(self, c):
        """The exact carry-over of c, or infinity. Only the tiers c reads matter."""
        ts = c.tiers
        ins = [dict(zip(ts, x)) for x in product(*(self.tiers[t][0] for t in ts))]
        after = lambda o: tuple(o[t] and o[t][0] for t in ts)
        first = (tuple([None] * len(ts)), c.start)

        seen = {}

        def moves(state, k):
            if (state, k) not in seen:
                last, out = dict(zip(ts, state[0])), []
                for o in self.slots(ins[k], ts):
                    if legal(last, o):
                        s, v = c.step(state[1], ins[k], o)
                        out.append((o, (after(o), s), v))
                seen[state, k] = out, {x for _, x, _ in out}
            return seen[state, k]

        def after_slot(s2, k, o):
            """c.step, remembered: later slots are the same in both copies."""
            key = s2, k, tuple(o.values())
            if key not in seen:
                seen[key] = c.step(s2, ins[k], o)
            return seen[key]

        pairs, todo = {(first, first)}, [(first, first)]
        while todo:
            a, b = todo.pop()
            for k in range(len(ins)):
                new = set(product(moves(a, k)[1], moves(b, k)[1])) - pairs
                pairs |= new
                todo += new
        best = {}  # (last labels, state after w, state after w') -> largest excess so far
        for a, b in pairs:
            last = dict(zip(ts, b[0]))
            for n, i in enumerate(ins):
                for o, (lab, s), v in moves(a, n)[0]:
                    fixed = {t: (x[0], True) if x and not x[1] and last[t] != x[0] else x for t, x in o.items()}
                    assert legal(last, fixed), "Lemma 1: the repair is illegal"
                    assert all(fixed[t] == o[t] for t in ts if t not in self.free), "Lemma 1: a fixed tier changed"
                    s2, v2 = c.step(b[1], i, fixed)
                    assert after(fixed) == lab
                    k = (lab, s, s2)
                    best[k] = max(best.get(k, -INF), v2 - v)
        frontier, rounds = dict(best), 0
        while frontier:
            rounds += 1
            grown = {}
            for (lab, s, s2), e in frontier.items():
                for n in range(len(ins)):
                    for o, (lab2, r), v in moves((lab, s), n)[0]:
                        r2, v2 = after_slot(s2, n, o)
                        k, e2 = (lab2, r, r2), e + v2 - v
                        if e2 > best.get(k, -INF):
                            best[k] = grown[k] = e2
            if rounds > len(best) + 1:
                return INF  # a longest walk that never settles: a cycle of positive weight
            frontier = grown
        return max(0, max(best.values(), default=0))

    def spread(self, word):
        """Largest V(q, y) - V(p, y) over all cuts xy of word and all states p, q after x."""
        layers = [{self.start}]
        for a in word:
            layers.append({r for q in layers[-1] for _, r, _ in self.arcs(q, a)})
        back, worst = {q: 0 for q in layers[-1]}, 0
        for a, layer in zip(reversed(word), reversed(layers[:-1])):
            back = {q: min((c + back[r] for _, r, c in self.arcs(q, a)), default=INF) for q in layer}
            low, high = min(back.values()), max(back.values())
            if low == INF:
                return worst
            worst = max(worst, high - low)
        return worst

    def accepted(self, word, bound):
        """Outputs of the transducer of Theorem 1, and how many entries were cut."""
        t, runs, dropped = {self.start: 0}, {(self.start, ())}, 0
        for a in word:
            v = {}
            for q, x in t.items():
                for _, r, c in self.arcs(q, a):
                    v[r] = min(v.get(r, INF), x + c)
            low = min(v.values())
            new = {r: x - low for r, x in v.items() if x - low <= bound}
            dropped += len(v) - len(new)
            runs = {
                (r, out + (o,)) for q, out in runs for o, r, c in self.arcs(q, a)
                if r in new and t[q] + c == low + new[r]
            }
            t = new
        return {out for q, out in runs if t[q] == 0}, dropped


# --- random grammars


def random_grammar(rng):
    two = rng.random() < 0.5
    labels = {"tone": rng.choice(("HL", "HLM")) if not two else "HL", "voice": "DT"}
    empty = {"tone": rng.random() < 0.5, "voice": rng.random() < 0.5}
    free = ["tone"]
    if two:
        labels["reg"], empty["reg"] = "BC", rng.random() < 0.5
        free.append("reg")
    tiers = {t: (cells(ls, empty[t]),) * 2 for t, ls in labels.items()}

    def universe(ts):
        for combo in product(*(tiers[t][0] for t in ts)):
            i = dict(zip(ts, combo))
            for out in product(*(tiers[t][1] if t in free else [i[t]] for t in ts)):
                yield i, dict(zip(ts, out))

    def slot():
        t, other = rng.choice(free), rng.choice([x for x in tiers])
        a, b = rng.choice(labels[t]), rng.choice(labels[other])
        kind = rng.randrange(5)
        lab = lambda x: x and x[0]
        if kind == 0:
            f = lambda i, o: int(lab(i[t]) != lab(o[t]))
        elif kind == 1:
            f = lambda i, o: int(lab(o[t]) == a)
        elif kind == 2:
            f = lambda i, o: int(bool(o[t] and o[t][1]))
        elif kind == 3:
            f = lambda i, o: int(bool(i[t] and i[t][1]) != bool(o[t] and o[t][1]))
        else:
            f = lambda i, o: int(lab(o[t]) == a and lab(o[other]) == b)
        return PerSlot((t, other) if kind == 4 and other != t else (t,), f, universe)

    def frags():
        out = []
        for _ in range(rng.randint(1, 2)):
            ts = rng.sample(list(tiers), 2) if rng.random() < 0.4 else [rng.choice(list(tiers))]
            out.append([{t: rng.choice(tiers[t][1]) for t in ts} for _ in range(rng.randint(1, 3 if len(ts) == 1 else 2))])
        return Fragments(out)

    def on_tier():
        t = rng.choice(free) if rng.random() < 0.85 else "voice"
        n = rng.randint(1, 2)
        return OnTier(t, [tuple(rng.choice(labels[t]) for _ in range(rng.randint(1, 4))) for _ in range(n)], t in free)

    cons = [on_tier()] + [rng.choice((on_tier, frags, slot))() for _ in range(rng.randint(0, 2))] + [slot(), slot()]
    return G(tiers, free, cons, [rng.randint(1, 13) for _ in cons]), labels, empty


def symbols(graphs, tiers, n):
    return tuple(tuple(cells_at(graphs, k)[t] for t in tiers) for k in range(n))


def brute(g, labels, empty, given, n):
    best, wins = INF, set()
    choices = [tier_graphs(n, labels[t], empty[t]) if t in g.free else [given[t]] for t in g.tiers]
    for combo in product(*choices):
        o = dict(zip(g.tiers, combo))
        cost = 0
        for w, c in zip(g.w, g.cons):
            cost += w * c.count(given, o, n)
            if cost > best:
                break
        if cost < best:
            best, wins = cost, set()
        if cost == best:
            wins.add(symbols(o, g.tiers, n))
    return wins


# --- Triqui


def triqui_grammar(weights):
    tones = "1234"
    out = {"tone": cells(tones, False), "syllable": cells("xws", False)}
    tiers = {"tone": (cells(tones, True), out["tone"]), "syllable": (out["syllable"],) * 2}

    def universe(ts):
        for combo in product(*(tiers[t][0] for t in ts)):
            i = dict(zip(ts, combo))
            for o in product(*(tiers[t][1] if t == "tone" else [i[t]] for t in ts)):
                yield i, dict(zip(ts, o))

    slot = lambda ts, f: PerSlot(ts, f, universe)
    one = ("tone",)
    rise = [
        [{"syllable": ("s", True), "tone": (a, s)}, {"syllable": ("s", False), "tone": (b, True)}]
        for s in (True, False) for a in tones for b in tones if a < b
    ]
    cons = [
        Realize(),
        slot(("tone", "syllable"), lambda i, o: int(o["syllable"][0] == "x" and o["tone"][0] == "4")),
        Fragments([[{"tone": (a, False)}, {"tone": ("1", True)}] for a in tones]),
        Fragments(rise),
        slot(one, lambda i, o: int(o["tone"][1])),
        slot(one, lambda i, o: int(i["tone"] is not None and i["tone"][0] != o["tone"][0])),
        slot(one, lambda i, o: int(o["tone"][1] and o["tone"][0] != "3")),
        slot(one, lambda i, o: int(o["tone"][0] == "3")),
    ]
    return G(tiers, ["tone"], cons, weights)


def triqui_part(rng):
    g = triqui_grammar(list(range(8, 0, -1)))
    exact, claimed = [g.carry(c) for c in g.cons], [c.K for c in g.cons]
    print("triqui carry-over, exact:", exact, " claimed:", claimed)
    assert all(e <= k for e, k in zip(exact, claimed))
    B = sum(w * k for w, k in zip(g.w, claimed))
    assert B == 182, B
    profiles, tried, dropped, lost, worst = {}, 0, 0, 0, 0
    for _ in range(12):
        n = rng.randint(4, 6)
        syl = [("x", k, k) for k in range(n - 3)] + [("w", n - 3, n - 3), ("s", n - 2, n - 1)]
        tone, k = [], 0
        while k < n:
            size = rng.randint(1, 2)
            if rng.random() < 0.7:
                tone.append((rng.choice("1234"), k, min(n, k + size) - 1))
            k += size
        given = {"tone": tone, "syllable": syl}
        table = [(o, triqui(tone, syl, o)) for o in tier_graphs(n, "1234")]
        for w in (list(range(8, 0, -1)), [2**k for k in range(7, -1, -1)], *([rng.randint(1, 30) for _ in range(8)] for _ in range(3))):
            h = triqui_grammar(w)
            low = min(sum(map(int.__mul__, w, v)) for _, v in table)
            wins = {symbols({"tone": o, "syllable": syl}, h.tiers, n) for o, v in table if sum(map(int.__mul__, w, v)) == low}
            word = symbols(given, h.tiers, n)
            tight = sum(a * b for a, b in zip(w, exact))
            got, cut = h.accepted(word, tight)
            assert got == wins, (w, given)
            worst = max(worst, h.spread(word) / tight)
            dropped += cut > 0
            lost += h.accepted(word, 0)[0] != wins
            tried += 1
    print(f"triqui: {tried} weightings of 12 inputs, lengths 4 to 6: accepted = brute force in all. "
          f"{dropped} had entries cut. Largest gap {worst:.2f} of the exact-carry-over B. Control, cut at 0: {lost} wrong")
    assert lost


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    cons = tightK = inputs = cutting = lost = longs = two = 0
    ratio = ratio_exact = 0.0
    for _ in range(count):
        g, labels, empty = random_grammar(rng)
        two += len(g.free) == 2
        exact = [g.carry(c) for c in g.cons]
        for c, e in zip(g.cons, exact):
            assert e <= c.K, ("Lemma 2", type(c).__name__, vars(c), e)
            cons += 1
            tightK += e == c.K > 0
        B, tight = (sum(w * k for w, k in zip(g.w, ks)) for ks in ([c.K for c in g.cons], exact))
        for _ in range(3):
            n = rng.randint(2, 3 if len(g.free) == 2 else 4 if len(labels["tone"]) == 3 else 5)
            given = {t: rng.choice(tier_graphs(n, labels[t], empty[t])) for t in g.tiers}
            word, wins = symbols(given, g.tiers, n), brute(g, labels, empty, given, n)
            got, cut = g.accepted(word, tight)
            assert got == wins == g.accepted(word, B)[0], ("Theorem 1", given)
            inputs += 1
            cutting += cut > 0
            lost += g.accepted(word, 0)[0] != wins
        n = 7 if len(g.free) == 2 else 12
        given = {t: rng.choice(tier_graphs(7, labels[t], empty[t])) for t in g.tiers}
        word = symbols(given, g.tiers, 7)
        word = (word + word)[:n]  # joins at the seam are legal: a graph starts with started cells
        s = g.spread(word)
        assert s <= tight <= B, ("gap", s, tight, B)
        longs += 1
        if B:
            ratio = max(ratio, s / B)
        if tight:
            ratio_exact = max(ratio_exact, s / tight)
    print(f"{count} grammars, {two} with two free tiers; {cons} constraints: exact carry-over <= K in all, equal and nonzero in {tightK}")
    print(f"gap on {longs} inputs of length 7 or 12: at most {ratio:.2f} of B, {ratio_exact:.2f} of the exact-carry-over B")
    print(f"{inputs} short inputs: accepted = brute force in all; {cutting} had entries cut. Control, cut at 0: {lost} wrong")
    tone = cells("HL", False)
    m = G({"tone": (tone, tone)}, ["tone"], [Mode("tone")], [1])
    print("control, carry-over of MODE:", m.carry(m.cons[0]))
    assert m.carry(m.cons[0]) == INF
    triqui_part(rng)


if __name__ == "__main__":
    main()
