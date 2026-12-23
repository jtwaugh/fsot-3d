"""Try to break C-011: optimal candidates are regular iff the least cost Val has an unambiguous automaton.

An automaton U for Val is built from right to left, so it is unambiguous but usually not deterministic.
Unambiguous => regular: each pair (grammar state, U state) on an optimal path must have one cost offset, and
the paths that respect the offsets must be exactly the optimal paths, with the outputs that checker/brute.py finds.
Regular => unambiguous: keep the least optimal path per input; exactly one run must be left, at cost Val.
Controls: an automaton for Val that is not single-valued must give conflicting offsets, and a wrong weight must show.
Last, a grammar with deletion whose map is rational although its optimal paths are not regular.
"""

import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from checker import brute  # noqa: E402
from fsot import Grammar, closure, hg, ot  # noqa: E402
from fsot.examples import mode_majority, ot_majority  # noqa: E402
from fsot.grammar import Markedness  # noqa: E402

ANY = {0: {"a": 0, "b": 0}}  # legal inputs, read from right to left: t -> {symbol: t'}
MARKED_END = {0: {"e": 1, "f": 1}, 1: {"a": 1, "b": 1}}  # {a, b}* then e or f


def add(u, v):
    return tuple(x + y for x, y in zip(u, v))


def sub(u, v):
    return tuple(x - y for x, y in zip(u, v))


class Machine:
    """The grammar's product machine with scored arcs."""

    def __init__(self, g, score):
        self.zero = score((0,) * len(g.names))
        self.n = len(g.arcs)
        self.arcs = [{i: [(to, o, score(c)) for to, o, c in arcs] for i, arcs in row.items()} for row in g.arcs]

    def back(self, after, a):
        """Least cost from each state to read a and then finish, given the least costs after a."""
        cost = [None] * self.n
        for p in range(self.n):
            for to, _, c in self.arcs[p].get(a, ()):
                if after[to] is not None and (cost[p] is None or add(c, after[to]) < cost[p]):
                    cost[p] = add(c, after[to])
        changed = True
        while changed:
            changed = False
            for p in range(self.n):
                for to, _, c in self.arcs[p].get("", ()):
                    if cost[to] is not None and (cost[p] is None or add(c, cost[to]) < cost[p]):
                        cost[p], changed = add(c, cost[to]), True
        return cost

    def paths(self, word):
        """(Val, all optimal paths). A path is a list of (state, symbols read, cost so far), plus the output of each arc."""
        after = [[self.zero] * self.n]
        for a in reversed(word):
            after.insert(0, self.back(after[0], a))
        val, found = after[0][0], []
        if val is None:
            return None, []
        stack = [(((0, 0, self.zero),), ())]
        while stack:
            path, out = stack.pop()
            p, k, d = path[-1]
            if k == len(word) and d == val:
                found.append((path, out))
            for i, step in (("", 0), (word[k], 1)) if k < len(word) else (("", 0),):
                for to, o, c in self.arcs[p].get(i, ()):
                    rest = after[k + step][to]
                    if rest is not None and add(add(d, c), rest) == val:
                        stack.append((path + ((to, k + step, add(d, c)),), out + (o,)))
        return val, found


class Auto:
    """Weighted automaton: start and final weights, arcs[state][symbol] = [(next, weight)]."""

    def __init__(self, start, arcs, final):
        self.start, self.arcs, self.final = start, arcs, final

    def runs(self, word):
        level = [((s,), (w,)) for s, w in self.start.items()]
        for a in word:
            level = [(ss + (t,), ws + (add(ws[-1], w),)) for ss, ws in level
                     for t, w in self.arcs.get(ss[-1], {}).get(a, ())]
        return [(ss, ws, add(ws[-1], self.final[ss[-1]])) for ss, ws in level if ss[-1] in self.final]


def backward(m, legal, cap):
    """The right-to-left automaton for Val, or None at the cap. At most one accepting run per input."""
    first = (0, (m.zero,) * m.n)
    seen, todo, arcs = {first}, [first], {}
    while todo:
        t, vec = todo.pop()
        for a, t2 in legal.get(t, {}).items():
            raw = m.back(vec, a)
            if all(c is None for c in raw):
                continue
            low = min(c for c in raw if c is not None)
            new = (t2, tuple(None if c is None else sub(c, low) for c in raw))
            arcs.setdefault(new, {}).setdefault(a, []).append(((t, vec), low))
            if new not in seen:
                if len(seen) >= cap:
                    return None
                seen.add(new)
                todo.append(new)
    last = max(legal)  # a legal input is one whose reading ends here
    start = {s: s[1][0] for s in seen if s[0] == last and s[1][0] is not None}
    return Auto(start, arcs, {first: m.zero})


def offsets(m, auto, words):
    """{(p, s): the set of differences between path cost and automaton cost}."""
    pi = {}
    for w in words:
        runs = auto.runs(w)
        for path, _ in m.paths(w)[1]:
            for ss, ws, _ in runs:
                for p, k, d in path:
                    pi.setdefault((p, ss[k]), set()).add(sub(d, ws[k]))
    return pi


class Regular:
    """The finite machine that keeps exactly the arcs that agree with the offsets."""

    def __init__(self, m, auto, pi):
        self.m, self.auto, self.pi = m, auto, pi

    def glide(self, pair, trail=()):
        """The pair itself and all it reaches by epenthesis: (next pair, trail of arcs)."""
        yield pair, trail
        p, s = pair
        for to, o, c in self.m.arcs[p].get("", ()):
            if self.pi.get((to, s)) == add(self.pi[pair], c):
                yield from self.glide((to, s), trail + ((to, o, c),))

    def first(self):
        for s, w in self.auto.start.items():
            if self.pi.get((0, s)) == sub(self.m.zero, w):
                yield from self.glide((0, s))

    def blocks(self, pair, a):
        """Read a, then glide. A block is the unit that the least path is chosen by."""
        p, s = pair
        for t, w in self.auto.arcs.get(s, {}).get(a, ()):
            for to, o, c in self.m.arcs[p].get(a, ()):
                if self.pi.get((to, t)) == sub(add(self.pi[pair], c), w):
                    yield from self.glide((to, t), ((to, o, c),))

    def accepts(self, pair):
        return pair[1] in self.auto.final and self.pi[pair] == self.auto.final[pair[1]]

    def outputs(self, word):
        level = {(q, "".join(o for _, o, _ in tr)) for q, tr in self.first()}
        for a in word:
            level = {(r, out + "".join(o for _, o, _ in tr)) for q, out in level for r, tr in self.blocks(q, a)}
        return {out for q, out in level if self.accepts(q)}

    def paths(self, word):
        """The accepted paths, written as Machine.paths writes them."""
        def extend(done, trail, k):
            path, out = done
            for to, o, c in trail:
                path, out = path + ((to, k, add(path[-1][2], c)),), out + (o,)
            return path, out

        root = (((0, 0, self.m.zero),), ())
        level = {(q, extend(root, tr, 0)) for q, tr in self.first()}
        for k, a in enumerate(word, 1):
            level = {(r, extend(done, tr, k)) for q, done in level for r, tr in self.blocks(q, a)}
        return {done for q, done in level if self.accepts(q)}

    def least(self, word):
        """Costs of the runs of the unambiguous automaton: state = (pair, pairs of lesser paths)."""
        def split(options, lesser, spent):
            options = sorted(options, key=lambda b: (b[1], repr(b[0])))
            for i, (r, tr) in enumerate(options):
                cost = spent
                for _, _, c in tr:
                    cost = add(cost, c)
                yield r, frozenset(lesser | {q for q, _ in options[:i]}), cost

        level = list(split(self.first(), set(), self.m.zero))
        for a in word:
            level = [new for q, lesser, cost in level
                     for new in split(self.blocks(q, a), {r for x in lesser for r, _ in self.blocks(x, a)}, cost)]
        return [cost for q, lesser, cost in level if self.accepts(q) and not any(map(self.accepts, lesser))]


def words(legal, longest):
    last, level, out = max(legal), [("", 0)], []
    for _ in range(longest + 1):
        out += [w for w, t in level if t == last]
        level = [(a + w, t2) for w, t in level for a, t2 in legal.get(t, {}).items()]
    return out


def reader(dfa):
    def count(out):
        state, total = dfa.start, 0
        for c in out:
            state, v = dfa.delta[state][c]
            total += v
        return total
    return count


def check(g, score, legal, longest, cap, spoil=None):
    """None if U does not close, else (conflicts, wrong winner sets, inputs without one least run, facts)."""
    m = Machine(g, score)
    auto = backward(m, legal, cap)
    if auto is None:
        return None
    if spoil:
        spoil(auto)
    inputs = words(legal, longest)
    found = offsets(m, auto, inputs)
    conflicts = sum(len(v) > 1 for v in found.values())
    reg = Regular(m, auto, {k: next(iter(v)) for k, v in found.items()})
    marked = {n: reader(d) for n, d in g.marked.items()}
    epen = any(i == "" for i, _ in g.pairs)
    wrong = lone = ties = 0
    for w in inputs:
        # An optimal path never repeats a state while it only inserts, so this length is enough.
        limit = len(w) + (len(w) + 1) * (m.n - 1) if epen else len(w)
        table = brute.candidates(w, g.pairs, g.names, marked, limit, g.forbidden)
        costs = {p: score(p) for p in table}
        best = min(costs.values(), default=None)
        want = set().union(*(table[p] for p, c in costs.items() if c == best)) if table else set()
        wrong += reg.outputs(w) != want or reg.paths(w) != set(m.paths(w)[1]) or [r[2] for r in auto.runs(w)] != ([best] if table else [])
        lone += reg.least(w) != ([best] if table else [])
        ties += len(m.paths(w)[1]) > 1
    return conflicts, wrong, lone, (len(inputs), len(found), ties)


def random_grammar(rng, epen):
    n = 2 if epen else rng.choice((2, 3))
    dfa = Markedness(0, {q: {c: (rng.randrange(n), rng.choice((0, 0, 1, 2))) for c in "ab"} for q in range(n)})
    pairs = {(x, y): {"I": rng.choice((0, 1, 1, 2))} for x, y in product("ab", repeat=2)}
    if epen:
        pairs |= {("", y): {"D": rng.choice((1, 2))} for y in "ab" if rng.random() < 0.7} or {("", "a"): {"D": 1}}
        pairs |= {(x, ""): {"D": rng.choice((1, 2))} for x in "ab" if rng.random() < 0.7}
    return Grammar(("M", "I", "D") if epen else ("M", "I"), pairs, {"M": dfa})


def tracks(*ends):
    """Outputs stay on track A or B. An a costs one X on B, a b one Y on A; e ends only A, f only B."""
    pairs = {("a", "A"): {}, ("a", "B"): {"X": 1}, ("b", "A"): {"Y": 1}, ("b", "B"): {}}
    pairs |= {(i, o): {} for i, o in (("e", "A"), ("f", "B")) if i in ends}
    return Grammar(("X", "Y"), pairs, {}, ("AB", "BA"))


def deletion(longest, brute_longest):
    """Inputs r s x e f, x in {a, b}* of even length 2k > 0. Exactly one of s, e is deleted: s at cost H, the
    number of mismatches of x with (ab)^k, or e at cost 2k - H. The output is R (cd)^k c F either way."""
    pairs = {(i, o): {} for i, o in ("rR", "sc", "ac", "bd", "ec", "fF")} | {("s", ""): {}, ("e", ""): {}}
    pairs |= {("a", "d"): {"I": 1}, ("b", "c"): {"I": 1}}
    g = Grammar(("I",), pairs, {}, ("cc", "dd", "Rd", "dF"))
    machines = [(score, Machine(g, score)) for score in (hg(g, I=1), ot(g, "I"))]
    bad = n = by_brute = 0
    for k in range(1, longest + 1):
        for x in map("".join, product("ab", repeat=2 * k)):
            w, n = "rs" + x + "ef", n + 1
            miss = sum(p != q for p, q in zip(x, "ab" * k))
            low, output = min(miss, 2 * k - miss), {"R" + "cd" * k + "cF"}
            if k <= brute_longest:
                by_brute += 1
                table = brute.candidates(w, g.pairs, g.names, {}, len(w), g.forbidden)
                bad += min(table) != (low,) or table[min(table)] != output
            for score, m in machines:
                val, paths = m.paths(w)
                bad += val != score((low,)) or {"".join(out) for _, out in paths} != output
                bad += {out[1] == "" for _, out in paths} != {s for s, c in ((True, miss), (False, 2 * k - miss))
                                                              if c == low}
    return bad, (f"deletion: one output per input, and s is deleted exactly when H <= k: {n} inputs under HG and "
                 f"OT, {by_brute} of them also by brute force; {bad} failures")


def random_part(epen, longest, want, seed):
    rng = random.Random(seed)
    bad = kept = tried = open_forward = inputs = ties = 0
    while kept < want:
        g = random_grammar(rng, epen)
        order = list(g.names)
        rng.shuffle(order)
        score = ot(g, *order) if tried % 2 else hg(g, **{x: rng.randint(1, 4) for x in g.names})
        tried += 1
        got = check(g, score, ANY, longest, 60)
        if got is None:
            continue
        kept += 1
        bad += any(got[:3])
        inputs += got[3][0]
        ties += got[3][2]
        open_forward += not closure(g, score, 500).closed
    return bad, (f"random, {'epenthesis and deletion' if epen else 'substitution only'}: {kept} of {tried} grammars "
                 f"had a U; {open_forward} of them not closed by closure at 500; {inputs} inputs up to length "
                 f"{longest}, {ties} with several optimal paths; grammars with a failure: {bad}")


def marked_end():
    bad, lines, g = 0, [], tracks("e", "f")
    for name, score in (("HG 1 : 1", hg(g, X=1, Y=1)), ("HG 3 : 2", hg(g, X=3, Y=2)), ("OT", ot(g, "X", "Y"))):
        got = check(g, score, MARKED_END, 9, 60)
        shut = closure(g, score, 2000).closed
        lines.append(f"marked end, {name}: {got}; closure closed at 2000: {shut}")
        bad += got is None or any(got[:3]) or shut
    return bad, "\n".join(lines)


def controls():
    """Without the marked end, HG 1 : 1 is majority. The OT map is rational: all A if the input has an a, else all B."""
    bad, lines, g = 0, [], tracks()
    for name, score in (("HG 1 : 1", hg(g, X=1, Y=1)), ("OT", ot(g, "X", "Y"))):
        m = Machine(g, score)
        # The grammar's own machine, outputs erased: it computes Val, but its runs on one input differ in value.
        own = Auto({0: m.zero}, {p: {i: [(to, c) for to, _, c in arcs] for i, arcs in row.items()}
                                 for p, row in enumerate(m.arcs)}, {p: m.zero for p in range(m.n)})
        inputs = words(ANY, 6)
        right = all(min(r[2] for r in own.runs(w)) == m.paths(w)[0] for w in inputs)
        clash = sum(len(v) > 1 for v in offsets(m, own, inputs).values())
        lines.append(f"control, no marked end, {name}: own machine computes Val: {right}; pairs in conflict: {clash}; "
                     f"right-to-left automaton closed at 2000: {backward(m, ANY, 2000) is not None}")
        bad += not right or not clash
    return bad, "\n".join(lines)


def majority():
    lines = []
    for name, g in (("C-001", ot_majority()), ("C-003", mode_majority())):
        score = ot(g, "agree", "id") if name == "C-001" else hg(g, mode=2, id=1)
        shut = backward(Machine(g, score), ANY, 2000) is not None
        lines.append((shut, f"{name}: right-to-left automaton closed at 2000: {shut}"))
    return sum(s for s, _ in lines), "\n".join(t for _, t in lines)


def planted(want, seed):
    rng = random.Random(seed)

    def spoil(auto):
        arcs = [(row, i) for by in auto.arcs.values() for row in by.values() for i in range(len(row))]
        row, i = rng.choice(arcs)
        row[i] = row[i][0], add(row[i][1], (1,))

    caught = tried = 0
    while tried < want:
        g = random_grammar(rng, False)
        got = check(g, hg(g, M=rng.randint(1, 4), I=rng.randint(1, 4)), ANY, 4, 60, spoil)
        if got is not None:
            tried += 1
            caught += any(got[:3])
    return caught < want / 2, f"one weight of U raised by 1: caught in {caught} of {tried}, inputs up to length 4"


PARTS = (
    (random_part, False, 6, 300, 11), (random_part, True, 3, 150, 12), (random_part, True, 3, 150, 13),
    (marked_end,), (controls,), (majority,), (planted, 60, 14), (deletion, 5, 2),
)


def run(part):
    began = time.time()
    bad, text = part[0](*part[1:])
    return bad, f"{text}  [{time.time() - began:.0f} s]"


def main():
    bad = 0
    with ProcessPoolExecutor(max_workers=4) as pool:
        for wrong, text in pool.map(run, PARTS):
            bad += wrong
            print(text)
    print(f"{bad} failures")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
