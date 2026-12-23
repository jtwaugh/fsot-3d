import random
import sys
import unittest
from itertools import permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from checker import brute  # noqa: E402
from fsot import Grammar, banned, closure, contenders, edit_faith, hg, optimum, ot  # noqa: E402
from fsot.examples import kinyarwanda, mode_majority, ot_majority, thesis_ab  # noqa: E402
from fsot.engine import Scored  # noqa: E402
from fsot.rational import INF, _general, _integer  # noqa: E402


def words(alphabet, longest):
    return ["".join(w) for n in range(longest + 1) for w in product(alphabet, repeat=n)]


class Contenders(unittest.TestCase):
    def test_thesis_grammar_matches_brute_force(self):
        g = thesis_ab()
        marked = {"no_aa": brute.count("AA"), "no_abab": brute.count("ABAB")}
        for w in words("AB", 4):
            # AAAA needs five epenthetic segments (ABBABBABA), so the window is len + 5.
            table = brute.candidates(w, g.pairs, g.names, marked, len(w) + 5)
            self.assertEqual(contenders(g, w), brute.all_ot_winners(table, 4), w)

    def test_long_epenthesis_chain(self):
        # The 2018 code lost these: it squared n//2 and dropped the remainder.
        for n in range(1, 10):
            chain = "B" * n
            g = Grammar(
                ("dep", "short"),
                {("A", "A"): {}, ("", "B"): {"dep": 1}},
                {"short": banned("AB", *("A" + "B" * i + "A" for i in range(n)))},
            )
            self.assertIn("A" + chain + "A", contenders(g, "AA")[n, 0])

    def test_counts_are_not_capped(self):
        # With counts capped at n, A...A and B...B tie on hi and lo wrongly decides (SPEC 3).
        g = Grammar(("hi", "lo"), {("X", "A"): {"hi": 1, "lo": 1}, ("X", "B"): {"hi": 2}}, {})
        for n in range(1, 16):
            w, a, b = "X" * n, "A" * n, "B" * n
            self.assertEqual(contenders(g, w), {(n, n): {a}, (2 * n, 0): {b}})
            self.assertEqual(optimum(g, w, ot(g, "hi", "lo")), ((n, n), {a}))

    def test_tone_with_inviolable_shapes(self):
        g = kinyarwanda()
        marked = {"pfl": brute.count("H<", "M<"), "ar": brute.count("LH", "L.H", "L#H")}
        got = contenders(g, ">L.H<")
        # Outputs keep the edges, so enumerate only what lies between them.
        inner = {k: v for k, v in g.pairs.items() if not set("<>#|") & set("".join(k))}
        table = {}
        for p, outs in brute.candidates("L.H", inner, g.names, {}, 5).items():
            for o in outs:
                s = f">{o}<"
                if any(f in s for f in g.forbidden):
                    continue
                q = tuple(x + (marked[n](s) if n in marked else 0) for x, n in zip(p, g.names))
                table.setdefault(q, set()).add(s)
        self.assertEqual(got, brute.all_ot_winners(table, 5))


class Size(unittest.TestCase):
    def test_product_has_one_state_per_proper_prefix(self):
        rng = random.Random(3)
        for _ in range(500):
            alphabet = "abcd"[: rng.randint(2, 4)]
            bans = [
                ["".join(rng.choices(alphabet, k=rng.randint(1, 6))) for _ in range(rng.randint(1, 2))]
                for _ in range(rng.randint(1, 8))
            ]
            marked = {f"m{i}": banned(alphabet, *b) for i, b in enumerate(bans)}
            g = Grammar((*marked, "id"), edit_faith(alphabet, ident="id"), marked)
            prefixes = {s[:i] for b in bans for s in b for i in range(len(s))}
            self.assertEqual(len(g.step), len(prefixes), bans)


class Optima(unittest.TestCase):
    def test_random_local_grammars_match_brute_force(self):
        rng = random.Random(1)
        names = ("max", "dep", "id", "m1", "m2")
        pairs = edit_faith("ab", "max", "dep", "id")
        pool = words("ab", 3)[1:]
        for _ in range(12):
            b1, b2 = rng.sample(pool, 2), rng.sample(pool, 1)
            g = Grammar(names, pairs, {"m1": banned("ab", *b1), "m2": banned("ab", *b2)})
            marked = {"m1": brute.count(*b1), "m2": brute.count(*b2)}
            weights = [rng.randint(1, 5) for _ in names]
            for w in words("ab", 3):
                table = brute.candidates(w, pairs, names, marked, 7)
                cost, outs = optimum(g, w, hg(g, **dict(zip(names, weights))))
                self.assertEqual((cost[0], outs), brute.hg_winners(table, weights), (b1, b2, weights, w))
                self.assertEqual(contenders(g, w), brute.all_ot_winners(table, 5), (b1, b2, w))
                order = rng.choice(list(permutations(range(5))))
                _, outs = optimum(g, w, ot(g, *(names[i] for i in order)))
                self.assertEqual(outs, brute.ot_winner(table, order)[1], (b1, b2, order, w))

    def test_free_epenthesis_is_rejected(self):
        with self.assertRaises(ValueError):
            Grammar(("id",), {("a", "b"): {"id": 1}, ("", "a"): {}})


class Rationality(unittest.TestCase):
    def test_ot_majority_control(self):
        g = ot_majority()
        for m, n in product(range(1, 6), repeat=2):
            _, outs = optimum(g, "a" * m + "b" * n, ot(g, "agree", "id"))
            want = {c * (m + n) for c, wins in (("a", m >= n), ("b", n >= m)) if wins}
            self.assertEqual(outs, want)
        self.assertFalse(closure(g, ot(g, "agree", "id"), cap=300).closed)
        self.assertTrue(closure(g, hg(g, agree=5, id=1)).closed)

    def test_ot_majority_with_agree_split(self):
        marked = {"ab": banned("ab", "ab"), "ba": banned("ab", "ba")}
        g = Grammar(("ab", "ba", "id"), edit_faith("ab", ident="id"), marked)
        for m, n in product(range(1, 6), repeat=2):
            _, outs = optimum(g, "a" * m + "b" * n, ot(g, "ab", "ba", "id"))
            want = {c * (m + n) for c, wins in (("a", m >= n), ("b", n >= m)) if wins}
            self.assertEqual(outs, want)

    def test_hg_majority_with_a_nonlocal_constraint(self):
        g = mode_majority()
        score = hg(g, mode=2, id=1)
        for w in words("ab", 7)[1:]:
            a, b = w.count("a"), w.count("b")
            want = {c * len(w) for c, wins in (("a", a >= b), ("b", b >= a)) if wins}
            self.assertEqual(optimum(g, w, score)[1], want, w)
        self.assertFalse(closure(g, score, cap=300).closed)

    def assert_same_vectors(self, g, score, cap):
        """Walk both closure paths together and compare every vector they reach."""
        m = Scored(g, score)
        if not g.forbidden:
            self.assertEqual(m.bound, m._bounds(g, score))
        (slow, slow_step), (fast, fast_step) = _general(m), _integer(m)
        seen, todo = {slow}, [(slow, fast)]
        while todo:
            slow, fast = todo.pop()
            self.assertEqual(slow, {(q, (c,)) for q, c in enumerate(fast) if c < INF})
            for a in g.inputs:
                nxt = slow_step(slow, a)
                if nxt not in seen and len(seen) < cap:
                    seen.add(nxt)
                    todo.append((nxt, fast_step(fast, a)))
        return len(seen)

    def test_integer_path_matches_general_path(self):
        rng = random.Random(2)
        pool = words("abc", 3)[1:]
        for k in range(150):
            ops = rng.choice((("max_",), ("ident",), ("max_", "dep"), ("max_", "ident"), ("max_", "dep", "ident")))
            marked = {n: banned("abc", *rng.sample(pool, rng.choice((1, 2)))) for n in ("m1", "m2")}
            forbidden = rng.sample(pool, 2) if k % 3 == 0 else ()
            g = Grammar((*marked, *ops), edit_faith("abc", **{o: o for o in ops}), marked, forbidden)
            score = hg(g, **{n: rng.choice((1, 2, 3, 5, 8, 13)) for n in g.names})
            self.assert_same_vectors(g, score, 200)
        g = mode_majority()
        self.assertEqual(self.assert_same_vectors(g, hg(g, mode=2, id=1), 300), 300)

    def test_input_that_no_state_can_read(self):
        g = Grammar(("id",), {("a", "a"): {}, ("b", "c"): {"id": 1}}, forbidden=("c",))
        self.assertEqual(self.assert_same_vectors(g, hg(g, id=1), 10), 2)
        self.assertTrue(closure(g, hg(g, id=1)).closed)


if __name__ == "__main__":
    unittest.main()
