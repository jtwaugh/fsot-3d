"""Check the grammars found by search.py against every output, not a sample.

    python3 lit/leftovers/verify.py [name ...]

Each grammar is a listed model plus marks on the slots plus a few new constraints. Its ranking is computed
here: rank the constraints on the rivals seen so far, let the engine find the best output of every form
among all outputs, add each wrong winner as a rival, and repeat. So "all right" is exact for the engine.
The violations of the winner are computed again by checker/graphs.py and must agree."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("src", "tools", "checker", "lit/leftovers")]

import evidence  # noqa: E402
import graphs  # noqa: E402
import search  # noqa: E402

from fsot import models, ot  # noqa: E402
from fsot.fragments import Fragment, FragmentGrammar, correspondence  # noqa: E402

# --- patterns, as text: slots split by "|", each a list of feature=value, or "#" for the edge ---


def parse(pattern):
    return [dict(c.split("=") for c in s.split()) if s.strip() != "#" else "#" for s in pattern.split("|")]


def cell_values(cell):
    """The values that hold of one cell of the engine, as search.py names them."""
    if cell is None:
        return {"none", "not-"}
    label, starts = cell
    return {label, label + "*", "not-"} if starts else {label, label + "-"}


def engine_constraint(pattern, surface):
    slots = parse(pattern)

    def fits(want, seen, o):
        for f, v in want.items():
            if f == "in":
                if v != seen:
                    return False
            elif v not in cell_values(o[surface if f == "out" else f]):
                return False
        return True

    # State: for each proper prefix of the pattern, whether the slots so far end in a match of it.
    def step(state, seen, o):
        hit = [s != "#" and before and fits(s, seen, o) for s, before in zip(slots, (True, *state))]
        return tuple(hit[:-1]), int(hit[-1])

    start = (slots[0] == "#",) + (False,) * (len(slots) - 2) if len(slots) > 1 else ()
    end = (lambda state: int(state[-1])) if slots[-1] == "#" else None
    sees = lambda i: "none" if i[surface] is None else i[surface][0]  # noqa: E731
    return correspondence(start, step, sees, end)


def checker_count(pattern, slots):
    """The same count on slots as search.py makes them: {feature: set of values}."""
    want = parse(pattern)
    full = [*slots, "#"]
    fits = lambda w, s: (w == s == "#") if "#" in (w, s) else all(v in s[f] for f, v in w.items())  # noqa: E731
    return sum(all(fits(w, s) for w, s in zip(want, full[k:])) for k in range(len(full) - len(want) + 1))


# --- a grammar --------------------------------------------------------------------


def base_model(make, *args):
    """The labels, free tiers and constraints that a function of models.py passes on."""
    caught = []
    keep, models.FragmentGrammar = models.FragmentGrammar, lambda *a, **k: caught.append((a, k))
    try:
        make(*args)
    finally:
        models.FragmentGrammar = keep
    return caught[0]


class Test:
    def __init__(self, folder, make, order, violations, surface, marks, new, only=None):
        """violations(form, output graph): the old constraints, in order, from the checker.
        marks(form): {tier: one label per slot}."""
        self.surface, self.order, self.new, self.violations, self.marks = surface, order, new, violations, marks
        _, self.forms = evidence.load(ROOT / "evidence" / folder / "forms.toml")
        search.as_searched(folder, self.forms)
        self.forms = [f for f in self.forms if "fragment" in f and (only is None or f["id"] in only)]
        self.seen = []  # every wrong winner met: (id, graph)
        (labels, free, constraints), more = base_model(make)
        self.tiers = sorted({t for f in self.forms for t in marks(f)})
        values = {t: sorted({x for f in self.forms for x in marks(f)[t]}) for t in self.tiers}
        self.old = list(constraints)
        assert set(self.old) == set(order), (self.old, order)
        constraints = {**constraints, **{p: engine_constraint(p, surface) for p in new}}
        self.rows_used = list(labels)
        self.grammar = FragmentGrammar({**labels, **values}, free, constraints, **{**more, "whole": False})
        self.names = list(constraints)

    def fragment(self, f):
        return Fragment.parse({**{t: f[t] for t in self.rows_used}, **{t: " ".join(self.marks(f)[t]) for t in self.tiers}})

    def slots(self, f, graph):
        n, m = len(f[self.surface].split()), self.marks(f)
        cell = lambda els, k: next((((x, a == k)) for x, a, b in els if a <= k <= b), None)  # noqa: E731
        rows = {t: graphs.read(f[t]) for t in self.rows_used}
        return [
            {
                **{t: cell_values(cell(r, k)) for t, r in rows.items()},
                **{t: {v[k]} for t, v in m.items()},
                "in": {(cell(rows[self.surface], k) or ("none",))[0]},
                "out": cell_values(cell(graph, k)),
            }
            for k in range(n)
        ]

    def check(self, f, graph):
        """{constraint: violations}, all by the checker's reading."""
        slots = self.slots(f, graph)
        v = dict(zip(self.order, self.violations(f, graph)))
        return {**v, **{p: checker_count(p, slots) for p in self.new}}

    def attested(self, f):
        """Every graph that sounds like the attested output."""
        out = [[]]
        for k, c in enumerate(f["out"].split()):
            if c == ".":
                continue
            out = [
                g2
                for g in out
                for g2 in ([[*g, (c, k, k)]] + ([[*g[:-1], (c, g[-1][1], k)]] if g and g[-1][0] == c and g[-1][2] == k - 1 else []))
            ]
        return out

    def rank(self, pairs):
        """Names in order, or None if no ranking fits: pairs of violation dicts, right then wrong."""
        left, todo, order = list(pairs), list(self.names), []
        while todo:
            ready = [c for c in todo if all(g[c] <= r[c] for g, r in left)]
            if not ready:
                return None
            # Constraints that settle a pair come first, so that the rest sink.
            order += ready
            left = [(g, r) for g, r in left if all(g[c] == r[c] for c in ready)]
            todo = [c for c in todo if c not in ready]
        return None if left else order

    def run(self):
        # The attested output can be drawn as several graphs (one long H or two). Fix the one that is best
        # under the listed ranking. A grammar in which another drawing wins still counts as right.
        good = {}
        for f in self.forms:
            good[f["id"]] = min((self.check(f, g) for g in self.attested(f)), key=lambda v: [v[c] for c in self.order])
        pairs = []
        for rounds in range(1, 60):
            order = self.rank(pairs)
            if order is None:
                return None, rounds, []
            score, wrong = ot(self.grammar.grammar, *order), []
            for f in self.forms:
                for x in self.grammar.optimum(self.fragment(f), score)[1]:
                    if x.heard(self.surface) != f["target"]:
                        wrong.append((f["id"], x.heard(self.surface)))
                        graph = read_back(x, self.surface)
                        self.seen.append((f["id"], graph))
                        pairs.append((good[f["id"]], self.check(f, graph)))
            if not wrong:
                return order, rounds, self.compare(order)
        return None, rounds, wrong

    def compare(self, order):
        """The engine's least violations against the checker's for the same output. Returns the disagreements."""
        bad = []
        score = ot(self.grammar.grammar, *order)
        for f in self.forms:
            best, found = self.grammar.optimum(self.fragment(f), score)
            for x in found:
                v = self.check(f, read_back(x, self.surface))
                if tuple(best) != tuple(v[c] for c in order):
                    bad.append((f["id"], tuple(best), tuple(v[c] for c in order)))
        return bad


def read_back(x, surface):
    """The surface tier of an engine output as (label, first, last)."""
    out = []
    for k, label in enumerate(x.row(surface).split() if isinstance(x.row(surface), str) else x.row(surface)):
        cell = label
        if cell in (None, "."):
            continue
        if cell == "-" or (isinstance(cell, tuple) and not cell[1]):
            out[-1] = (out[-1][0], out[-1][1], k)
        else:
            out.append((cell[0] if isinstance(cell, tuple) else cell, k, k))
    return out


# --- the grammars -------------------------------------------------------------------


def yes(cells):
    return ["y" if c else "n" for c in cells]


def bemba_marks(*use):
    names = {"vowel": "vowel", "last": "last", "low": "low", "rootH": "rootH", "noun": "noun"}
    return lambda f: {names[u]: yes(search.bemba_marks(f)[u]) for u in use}


def bemba_violations(f, g):
    return graphs.bemba(*(graphs.read(f[t]) for t in ("tone", "syllable", "word", "phrase")), sorted(g, key=lambda e: e[1]))


def bemba(use, new, only=None):
    return lambda: Test(
        "copperbelt-bemba", models._bemba, models._BEMBA, bemba_violations, "tone", bemba_marks(*use), new, only
    )


def tlingit(folder, closed, stems, suffixes, new, skip=()):
    """stems, suffixes: {label: names}. Everything else is labelled 0."""
    order = models._TLINGIT if closed else tuple(c for c in models._TLINGIT if c != "closed")
    make = models._tlingit if closed else lambda: models._tlingit(("closed",))

    def label(name, table):
        return next((k for k, names in table.items() if name in names), "0")

    def marks(f):
        if closed:
            stem, _, suffix = f["id"].rpartition("-")
            stem = stem.removesuffix("-t")
        else:
            stem, _, suffix = f["printed"].split(" -> ")[0].rpartition("-")
        n = len(f["tone"].split())
        out = {"stem": [label(stem, stems)] * (n - 1) + ["x"]}
        if suffixes:
            out["suffix"] = ["x"] * (n - 1) + [label(suffix, suffixes)]
        return out

    def violations(f, g):
        v = graphs.tlingit(graphs.read(f["tone"]), graphs.read(f["morph"]), g)
        return v if closed else v[:1] + v[2:]

    only = {f["id"] for f in search.load(folder)} - set(skip)
    return lambda: Test(folder, make, order, violations, "tone", marks, new, only)


L = "low=y out=H"
LOSS = ["in=none out=not- | word=w* out=H", "in=none out=H* | in=H", "vowel=y last=n out=H"]
HALF = "in=none syllable=s- out=H | in=H"  # no spreading to the second half of a long vowel before an H
NOUN = "in=none noun=y out=H | #"  # no spreading to the last mora of the utterance in a listed noun (search.NOUNS)
V3 = "vowel=y last=n out=H | out=H- | in=none word=w- out=H-"
GRAMMARS = {
    "bemba": bemba(("vowel", "last", "low"), [L, *LOSS]),
    "bemba, class": bemba(("vowel", "last", "rootH"), ["in=H | rootH=n out=none", "rootH=y out=H | #", *LOSS]),
    "bemba, nouns": bemba(("vowel", "last", "noun"), [HALF, NOUN, *LOSS]),
    "bemba, no noun label": bemba(("vowel", "last"), [HALF, *LOSS]),
    "bemba, one long pattern": bemba(("vowel", "last", "low"), [L, V3]),
    "crippen": tlingit("tlingit", False, {"t": ["tú"]}, {}, ["stem=t | morph=c out=H"]),
    "dictionary": tlingit(
        "tlingit-dictionary", True, {"a": ["áa"], "t": ["tú"]}, {"d": ["dáx̱"]},
        ["out=H | morph=c out=L", "stem=t out=L | suffix=0", "stem=a | morph=c out=H suffix=0"],
    ),
    "dictionary without áa-náx̱": tlingit(
        "tlingit-dictionary", True, {"t": ["tú"]}, {"d": ["dáx̱"]}, ["stem=t out=L | suffix=0"], ["áa-náx̱"]
    ),
}  # fmt: skip


# --- Kinyarwanda: one new top constraint, "a radical H covers one mora in marked words" ----


def suffix_moras(f):
    return sum(b - a + 1 for x, a, b in graphs.read(f["morph"]) if x == "suf")


MARKED = {
    "none": lambda f: False,
    "aga": lambda f: "aga" in f["printed"].split(),
    "3 suffix moras or more": lambda f: suffix_moras(f) >= 3,
    "tense ára or aa": lambda f: bool({"ára", "aa"} & set(f["printed"].split())),
    "printed mu (circular)": lambda f: "mu" in f["printed"].split(),
}


def kinyarwanda_job(f):
    """{mark: right?} over every output of the checker, with the listed ranking below the new constraint."""
    want, right = tuple(f["out"].split()), {}
    table = graphs.kinyarwanda_table(f)
    heard = lambda g: tuple("H" if graphs.carrier(g, k) else "." for k in range(len(want)))  # noqa: E731
    for name, marked in MARKED.items():
        best = {}
        for v, gs in table.items():
            for g in gs:
                more = sum(b - a for x, a, b in g if x == "root") if marked(f) else 0
                best.setdefault((more, *v), set()).add(heard(g))
        right[name] = best[min(best)] == {want}
    return f["id"], right


def kinyarwanda():
    rows = search.spread(kinyarwanda_job, search.load("kinyarwanda"))
    for name in MARKED:
        wrong = [i for i, right in rows if not right[name]]
        print(f"kinyarwanda, marked by {name}: {len(rows) - len(wrong)} of {len(rows)}; wrong: {', '.join(wrong) or 'none'}")


if __name__ == "__main__":
    if not sys.argv[1:] or "kinyarwanda" in sys.argv[1:]:
        kinyarwanda()
    for name in [a for a in sys.argv[1:] if a != "kinyarwanda"] or ([] if sys.argv[1:] else GRAMMARS):
        t = GRAMMARS[name]()
        order, rounds, bad = t.run()
        if order is None:
            print(f"{name}: NO ranking fits (round {rounds}) {bad[:5]}", flush=True)
        else:
            print(f"{name}: all {len(t.forms)} right, {rounds} rounds, {len(bad)} disagreements with the checker {bad[:2]}")
            print("    " + "\n    ".join(order), flush=True)
