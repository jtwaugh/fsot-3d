"""The Rust engine must return exactly what the Python engine returns (SPEC 8)."""

import random
import sys
import unittest
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

import fsot  # noqa: E402
from checker import brute  # noqa: E402
from fsot import Grammar, banned, edit_faith, hg, ot  # noqa: E402
from fsot.examples import kinyarwanda, mode_majority, ot_majority, thesis_ab  # noqa: E402
from fsot.models import models  # noqa: E402

try:
    from fsot import native
except ImportError as e:
    raise unittest.SkipTest(str(e))

FAITH = (("max_",), ("ident",), ("max_", "dep"), ("max_", "ident"), ("max_", "dep", "ident"))


def words(alphabet, longest):
    return ["".join(w) for n in range(longest + 1) for w in product(alphabet, repeat=n)]


def random_grammar(rng):
    """Two or three local constraints over abc; a third of the grammars also forbid two strings."""
    pool = words("abc", 3)[1:]
    marked = {f"m{i}": banned("abc", *rng.sample(pool, rng.choice((1, 2)))) for i in range(rng.choice((2, 3)))}
    ops = rng.choice(FAITH)
    forbidden = rng.sample(pool, 2) if rng.random() < 1 / 3 else ()
    return Grammar((*marked, *ops), edit_faith("abc", **{o: o for o in ops}), marked, forbidden)


def random_scores(rng, g, weights=(1, 2, 3, 5, 8, 13)):
    return hg(g, **{n: rng.choice(weights) for n in g.names}), ot(g, *rng.sample(g.names, len(g.names)))


class Native(unittest.TestCase):
    def same_closure(self, g, score, cap):
        want = fsot.closure(g, score, cap)
        for threads in (1, 3):
            self.assertEqual(native.closure(g, score, cap, threads), want)
        return want

    def test_closure_on_random_grammars(self):
        rng, closed = random.Random(1), set()
        for _ in range(300):
            g = random_grammar(rng)
            for score in random_scores(rng, g):
                closed.add(self.same_closure(g, score, rng.choice((1, 2, 10, 300))).closed)
        self.assertEqual(closed, {True, False})

    def test_cap_at_and_next_to_the_number_of_vectors(self):
        rng = random.Random(2)
        for _ in range(60):
            g = random_grammar(rng)
            score, _ = random_scores(rng, g)
            r = fsot.closure(g, score, 500)
            for cap in {max(1, r.vectors - 1), r.vectors, r.vectors + 1, 0, sum(r.by_length[:-1])}:
                self.same_closure(g, score, cap)

    def test_closure_with_numbers_that_need_wider_integers(self):
        rng = random.Random(3)
        for top in (1 << 20, 1 << 26, 1 << 35):
            for _ in range(15):
                g = random_grammar(rng)
                self.same_closure(g, random_scores(rng, g, (1, 2, top - 1, top))[0], 200)
        # Rankings of 6 to 16 numbers, the last without room to pack.
        for extra in (3, 7, 13):
            marked = {f"m{i}": banned("ab", w) for i, w in enumerate(words("ab", 3)[1 : extra + 1])}
            g = Grammar((*marked, "max_", "dep", "ident"), edit_faith("ab", "max_", "dep", "ident"), marked)
            for _ in range(3):
                self.same_closure(g, ot(g, *rng.sample(g.names, len(g.names))), 150)

    def test_closure_on_the_controls(self):
        g = ot_majority()
        self.same_closure(g, ot(g, "agree", "id"), 300)
        self.same_closure(g, hg(g, agree=5, id=1), 300)
        g = mode_majority()
        self.same_closure(g, hg(g, mode=2, id=1), 300)
        g = Grammar(("id",), {("a", "a"): {}, ("b", "c"): {"id": 1}}, forbidden=("c",))
        self.assertEqual(self.same_closure(g, hg(g, id=1), 10).vectors, 2)

    def test_threads_do_not_change_the_counts(self):
        a = models()["western-bade"]["derived-link"]
        g = a.grammar.grammar
        score = ot(g, *a.ranking)
        self.same_closure(g, score, 700)
        for cap in (4999, 60000):
            results = [native.closure(g, score, cap, threads) for threads in (1, 2, 5, 8)]
            self.assertEqual(results, results[:1] * 4)
            self.assertEqual((results[0].vectors, sum(results[0].by_length)), (cap, cap))

    def test_words_on_random_grammars(self):
        rng = random.Random(4)
        for _ in range(60):
            g = random_grammar(rng)
            for w in ["", "z", *("".join(rng.choices("abc", k=rng.randint(1, 5))) for _ in range(4))]:
                self.assertEqual(native.contenders(g, w), fsot.contenders(g, w), w)
                for score in random_scores(rng, g):
                    self.assertEqual(native.optimum(g, w, score), fsot.optimum(g, w, score), w)

    def test_words_on_the_example_grammars(self):
        g = kinyarwanda()
        self.assertEqual(native.contenders(g, ">L.H<"), fsot.contenders(g, ">L.H<"))
        g = thesis_ab()
        for w in words("AB", 4):
            self.assertEqual(native.contenders(g, w), fsot.contenders(g, w), w)

    def test_words_match_brute_force(self):
        rng, names, pool = random.Random(5), ("max", "dep", "id", "m"), words("ab", 3)[1:]
        pairs = edit_faith("ab", "max", "dep", "id")
        for _ in range(8):
            bans = rng.sample(pool, 2)
            g = Grammar(names, pairs, {"m": banned("ab", *bans)})
            weights = [rng.randint(1, 5) for _ in names]
            for w in words("ab", 3):
                table = brute.candidates(w, pairs, names, {"m": brute.count(*bans)}, 7)
                cost, outs = native.optimum(g, w, hg(g, **dict(zip(names, weights))))
                self.assertEqual((cost[0], outs), brute.hg_winners(table, weights), (bans, weights, w))
                self.assertEqual(native.contenders(g, w), brute.all_ot_winners(table, 4), (bans, w))

    def test_scores_it_cannot_take_are_refused(self):
        g = ot_majority()
        for score in (lambda p: (p[0] ** 2 + p[1],), lambda p: (p[0] - p[1],), lambda p: (p[0] << 50,)):
            with self.assertRaises(ValueError):
                native.closure(g, score)


if __name__ == "__main__":
    unittest.main()
