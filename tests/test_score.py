"""tools/score.py on cases with a known answer. The totals for the real grammars are not tested: they are
measurements, and are written up in lit/score.md."""

import random
import sys
import unittest
from math import comb, log2
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import evidence  # noqa: E402
import score  # noqa: E402

from fsot import ot  # noqa: E402
from fsot.fragments import Fragment  # noqa: E402
from fsot.models import models  # noqa: E402

SMALL = [("tsonga", "depressor"), ("western-bade", "derived-link"), ("tlingit-dictionary", "clash"),
         ("paraguayan-guarani", "unstressed-target")]


def made(folder, name, count, rng):
    """Forms made by the grammar itself, on random inputs of its alphabet."""
    analysis = models()[folder][name]
    g, (lang, _) = analysis.grammar, evidence.load(ROOT / "evidence" / folder / "forms.toml")
    order, out = ot(g.grammar, *analysis.ranking), {}
    while len(out) < count:
        slots = tuple(rng.choice(list(g.code)) for _ in range(rng.randint(3, 6)))
        try:
            fragment = Fragment(g.tiers, slots, g.contours)
            sounds = {f.heard(lang["surface"]) for f in g.optimum(fragment, order)[1]}
        except ValueError:  # an element with nothing to continue
            continue
        if len(sounds) == 1:
            out[fragment] = sounds.pop()
    return analysis, lang["surface"], [{"fragment": f, "target": t} for f, t in out.items()]


class ScoreTest(unittest.TestCase):
    def test_marks_match_the_published_tsua_prices(self):
        """Code A of lit/tsua.md: 41 of 212 marked in three classes, 141.5 bits."""
        self.assertAlmostEqual(sum(score.subset(k, n) for k, n in ((33, 112), (4, 88), (4, 12))), 141.5, delta=0.1)
        self.assertAlmostEqual(score.subset(4, 94), log2(95) + log2(comb(94, 4)))

    def test_list_price_by_hand(self):
        pairs = [(("H", "L"), ("H", "H")), (("L", "L"), ("L", "L"))]  # one slot of four, two values
        self.assertAlmostEqual(score.list_bits(pairs, 2), log2(5) + log2(4))
        self.assertAlmostEqual(score.list_bits(pairs, 4), log2(5) + log2(4) + log2(3))

    def test_fewest_states(self):
        # States 1 and 2 do the same thing, so two are left.
        rows = [[(1, 0), (0, 0)], [(2, 1), (0, 0)], [(1, 1), (0, 0)]]
        self.assertEqual(len(score.fewest_states(rows, [0, 0, 0])[0]), 2)
        self.assertEqual(len(score.fewest_states(rows, [0, 0, 1])[0]), 3)

    def test_tree_price_by_hand(self):
        # Two symbols, one question: a node with a question among one, then two leaves of 3 bits.
        self.assertAlmostEqual(score.tree([0b01, 0b10], [0b01], 0b11, 3), 1 + 0 + 2 * (1 + 3))

    def test_state_counts_known_by_hand(self):
        """OCP on the tier has seen an H last or not. A slot constraint has one state."""
        g = models()["tsonga"]["depressor"].grammar
        self.assertEqual(score.machine_bits(g, "ocp")[1], 2)
        self.assertEqual(score.machine_bits(g, "ident")[1], 1)
        self.assertEqual(score.machine_bits(models()["tlingit"]["clash"].grammar, "clash")[1], 2)

    def test_misses_agree_with_the_evidence_run(self):
        for folder, name in SMALL + [("western-bade", "any-link"), ("paraguayan-guarani", "any-target")]:
            lang, forms = evidence.load(ROOT / "evidence" / folder / "forms.toml")
            forms = [f for f in forms if "fragment" in f]
            analysis = models()[folder][name]
            wrong = {(f["fragment"], f["target"]) for f in forms if f["id"] in analysis.misses}
            found = score.score(analysis, forms, lang["surface"], shuffles=0)
            self.assertEqual(found.missed, len(wrong), (folder, name))

    def test_a_grammar_pays_for_itself_on_enough_of_its_own_forms_but_not_on_shuffled_ones(self):
        """600 forms are enough in the machine code. In the program code some would need thousands."""
        rng = random.Random(0)
        for folder, name in SMALL:
            with self.subTest(folder=folder):
                analysis, surface, forms = made(folder, name, 600, rng)
                s = score.score(analysis, forms, surface, shuffles=0)
                self.assertEqual(s.missed, 0)
                self.assertLess(s.total("machine"), s.listed)
                mixed = score.shuffle([f["target"] for f in forms], random.Random(1))
                forms = [{**f, "target": t} for f, t in zip(forms, mixed)]
                t = score.score(analysis, forms, surface, shuffles=0)
                self.assertGreater(t.total("machine"), t.listed)
                self.assertGreater(t.total("program"), t.listed)

    def test_one_price_is_shared_only_by_identical_constraints(self):
        bade = [a.grammar.constraints for a in models()["western-bade"].values()]
        self.assertEqual(score.identity(bade[0]["ocp"]), score.identity(bade[1]["ocp"]))
        self.assertNotEqual(score.identity(bade[0]["no_H_on_voiced"]), score.identity(bade[1]["no_H_on_voiced"]))
        for folder in ("western-bade", "paraguayan-guarani"):
            keys = [(folder, n) for n in models()[folder]]
            for (f, n), s in score.score_all(keys).items():
                g = models()[f][n].grammar
                self.assertEqual(s.machine, {c: score.machine_bits(g, c)[0] for c in g.constraints})


if __name__ == "__main__":
    unittest.main()
