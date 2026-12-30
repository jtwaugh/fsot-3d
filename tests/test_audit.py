"""tools/audit.py against checker/graphs.py: the class of each constraint, by trying every short word."""

import sys
import unittest
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT)]

import audit  # noqa: E402
from checker import graphs  # noqa: E402
from fsot.models import models  # noqa: E402


def points(n, label):
    """Every way to put a one-slot element on some of n slots."""
    return [[(label, k, k) for k in range(n) if on[k]] for on in product((0, 1), repeat=n)]


def classes(settings, inputs, outputs, count):
    """The class of each constraint, from count(input, setting, output) -> violations."""
    faithful = marked = None
    for fixed in settings:
        allowed = inputs(fixed)
        for i in allowed:
            own = count(i, fixed, i)
            faithful = [not v and f for v, f in zip(own, faithful or [True] * len(own))]
        for o in outputs:
            rows = [count(i, fixed, o) for i in allowed]
            marked = [len(set(col)) == 1 and m for col, m in zip(zip(*rows), marked or [True] * len(rows[0]))]
    return [audit.kind(f, m) for f, m in zip(faithful, marked)]


class TestClasses(unittest.TestCase):
    def compare(self, folder, name, order, expected):
        grammar = models()[folder][name].grammar
        for constraint, kind in zip(order.split(), expected, strict=True):
            c = grammar.constraints[constraint]
            found = audit.kind(audit.never_charges_faithful(grammar, c), audit.ignores_input(grammar, c))
            self.assertEqual(found, kind, f"{folder} {name} {constraint}")

    def test_guarani(self):
        n = 2
        tones = graphs.tier_graphs(n, "N", True)
        fixed = list(product(points(n, "M"), points(n, "S"), graphs.tier_graphs(n, "d")))
        for name, flag in (("any-target", False), ("unstressed-target", True)):
            found = classes(fixed, lambda _: tones, tones, lambda i, f, o: graphs.guarani(i, *f, o, flag))
            self.compare("paraguayan-guarani", name, "keep_stressed spread_from_vowel spread_from_onset ident", found)

    def test_bade(self):
        n = 2
        tones = graphs.tier_graphs(n, "HL")
        onsets = [[(l, k, k) for k, l in enumerate(row) if l] for row in product((None, *"DGT"), repeat=n)]
        fixed = list(product(onsets, graphs.tier_graphs(n, "p")))
        for name, flag in (("any-link", False), ("derived-link", True)):
            found = classes(fixed, lambda _: tones, tones, lambda i, f, o: graphs.bade(i, *f, o, flag))
            order = "anchor edge no_H_on_voiced no_L_on_voiceless ocp no_L ident relink"
            self.compare("western-bade", name, order, found)

    def test_tlingit(self):
        n = 2
        tones = graphs.tier_graphs(n, "HL")
        found = classes(graphs.tier_graphs(n, "nboc"), lambda _: tones, tones, graphs.tlingit)
        self.compare("tlingit-dictionary", "clash", "stem closed clash suffix ident", found)

    def test_bemba(self):
        n = 3
        tones = graphs.tier_graphs(n, "H", True)
        syllables, words = graphs.tier_graphs(n, "s"), graphs.tier_graphs(n, "w")
        phrases = [p for p in graphs.tier_graphs(n, "p")]
        iphrases = graphs.tier_graphs(n, "i")
        nouns = [[], [("n", 0, n - 1)], [("n", n - 1, n - 1)]]
        lasts = [[], [("l", 0, n - 1)]]
        # Only words and syllables that nest, which is what the checker is written for.
        starts = lambda g: {a for _, a, _ in g}  # noqa: E731
        fixed = [
            f for f in product(syllables, words, phrases, iphrases, points(n, "v")[:2], lasts, nouns)
            if starts(f[3]) <= starts(f[2]) <= starts(f[1]) <= starts(f[0])
        ]  # fmt: skip
        found = classes(fixed, lambda _: tones, tones, lambda i, f, o: graphs.bemba_full(i, *f, o))
        order = ("bounded cross_word crisp_edge second_half noun_end double quiet_start late_start initial_vowel keep "
                 "one_mora ocp nonfinal spread")  # fmt: skip
        self.compare("copperbelt-bemba", "bounded", order, found)

    def test_kinyarwanda(self):
        n = 3
        holders = ("neg", "root", "suf", "tm")
        shapes = graphs.tier_graphs(n, "H", True)
        outputs = graphs.tier_graphs(n, holders, True)
        morphs = graphs.tier_graphs(n, ("neg", "om", "root", "suf", "tm"))

        def inputs(morph):
            return [g for g in (graphs.owned(s, morph) for s in shapes) if all(x in holders for x, _, _ in g)]

        found = classes(morphs, inputs, outputs, lambda i, f, o: graphs.kinyarwanda(i, f, o))
        order = ("one_each not_initial some_H stay_in_stem not_rightward keep_H radical_on_feet suffix_not_on_first_om "
                 "suffix_not_early to_om reach_radical short near")  # fmt: skip
        self.compare("kinyarwanda", "owned", order, found)


class TestCircles(unittest.TestCase):
    def test_a_circle_is_found(self):
        class Swap:
            owners = ()

            def optimum(self, x, _):
                return None, {{"a": "b", "b": "a", "c": "c"}[x]}

        self.assertEqual(audit.again(Swap(), None, {"a": {"b"}, "c": {"c"}}), (1, ["a"]))


if __name__ == "__main__":
    unittest.main()
