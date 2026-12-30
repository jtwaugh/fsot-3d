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
import labels  # noqa: E402
import score  # noqa: E402
import templates  # noqa: E402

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

    def test_the_aga_rule_is_cheaper_than_its_four_exceptions(self):
        """lit/economy.md, by another code: 12 to 19 bits against 41 to 56."""
        of = {n: score.score_job(("kinyarwanda", n), None, old=False) for n in ("owned", "aga")}
        self.assertLess(of["aga"].total("template"), of["owned"].total("template"))
        self.assertLess(of["owned"].grammar("template"), of["aga"].grammar("template"))
        flip = score.flips(of["aga"], of["owned"])
        self.assertGreater(flip, 1)
        self.assertAlmostEqual(  # at that price the two are level
            flip * (of["aga"].grammar("template") - of["owned"].grammar("template")), of["owned"].given - of["aga"].given)


class LabelsTest(unittest.TestCase):
    def test_every_label_says_where_it_comes_from(self):
        for folder, of in models().items():
            for name, a in of.items():
                self.assertEqual(labels.undeclared(folder, a.grammar.labels), [], (folder, name))
        self.assertEqual(labels.undeclared("tlingit", {"morph": [None, "n", "o", "z"], "new": [None, "x"]}),
                         ["morph:z", "new:x"])

    def test_items_and_price_by_hand(self):
        aga, focus = labels.MADE["kinyarwanda"]
        self.assertEqual(labels.items("kinyarwanda", aga)[0], ["aga"])
        self.assertEqual(labels.items("kinyarwanda", focus)[0], ["aa", "ara"])
        stems = labels.MADE["tlingit-dictionary"][0]  # hé wé yá yú haa haan tú, and four that lower
        self.assertEqual(labels.items("tlingit-dictionary", stems), (["aa", "jee", "ka", "ya"], 11))
        self.assertAlmostEqual(labels.price("tlingit-dictionary", stems), log2(12) + log2(comb(11, 4)))

    def test_words_line_up_with_the_noun_row(self):
        noun = labels.MADE["copperbelt-bemba"][0]
        nouns, _ = labels.items("copperbelt-bemba", noun)
        for word in ("mulamu", "Buupe", "shinganga"):
            self.assertIn(word, nouns)
        self.assertNotIn("kafundisha", nouns)

    def test_which_constraints_use_a_label(self):
        def used(folder, name, constraint):
            clauses = templates.statement(folder, name, constraint)
            c = models()[folder][name].grammar.constraints[constraint]
            return [m.listed for m in labels.used(folder, clauses, score.strings(c) if clauses is None else ())]

        self.assertEqual(used("copperbelt-bemba", "bounded", "noun_end"), ["n"])
        self.assertEqual(used("copperbelt-bemba", "bounded", "second_half"), [])
        self.assertEqual(used("tlingit", "clash", "stem"), ["b"])  # it names n, and b is the other half
        self.assertEqual(used("tlingit", "clash", "clash"), [])
        self.assertEqual(used("kinyarwanda", "aga", "short_with_aga"), ["aga"])
        self.assertEqual(used("kinyarwanda", "tense", "short_in_focused_past"), ["focus"])
        self.assertEqual(used("kinyarwanda", "suffix-length", "short_with_three_suffix_moras"), [])

    def test_a_program_that_reads_a_made_label_is_caught(self):
        """The statements and the code name the same tiers, so the fallback for constraints with no template works."""
        for folder, of in models().items():
            for name, a in of.items():
                for n in a.ranking:
                    clauses, c = templates.statement(folder, name, n), a.grammar.constraints[n]
                    said = [m.listed for m in labels.used(folder, clauses or [])]
                    seen = [m.listed for m in labels.used(folder, None, score.strings(c))]
                    if said:
                        self.assertLessEqual(set(said), set(seen), (folder, name, n))
                    if folder != "tlingit" and folder != "tlingit-dictionary":  # their morph tier has free labels too
                        self.assertEqual(bool(said) if clauses else bool(seen), bool(seen), (folder, name, n))

    def test_the_total_pays_for_labels_once(self):
        s = score.score_job(("tlingit-dictionary", "clash"), None, old=False)
        price = labels.price("tlingit-dictionary", labels.MADE["tlingit-dictionary"][0])
        self.assertEqual(s.labels, {"morph:b": price})
        self.assertAlmostEqual(s.total("template"), s.grammar("template") + s.left + price)
        self.assertEqual(s.own_labels("stem"), price)
        self.assertEqual(s.own_labels("clash"), 0)


class TemplatesTest(unittest.TestCase):
    """The full check is `python3 tools/templates.py`. Here Kinyarwanda and Fuzhou get one input in twelve."""

    def test_statements_agree_with_the_models(self):
        for key in templates.stated():
            if key[0] == "kinyarwanda" and key[1] != "aga" and not key[2].startswith("short_"):
                continue  # the same constraints as in "aga"
            with self.subTest(key=key):
                every = 12 if key[0] in ("kinyarwanda", "fuzhou-min") else 1
                self.assertIsNone(templates.check(key, every)[1])

    def test_a_wrong_statement_is_caught(self):
        analysis = models()["tsonga"]["depressor"]
        _, forms = evidence.load(ROOT / "evidence" / "tsonga" / "forms.toml")
        fragment = next(f["fragment"] for f in forms if "fragment" in f)
        for name, clauses in (("ocp", [("tier", "tone", "L", "L")]), ("spread", [("next", "out.tone:L", "any")])):
            self.assertIsNotNone(templates.disagreement(analysis.grammar, name, clauses, fragment), name)

    def test_price_by_hand(self):
        g = models()["tlingit"]["clash"].grammar
        free = score.grammar_free(g)
        one = log2(templates.literals(g, free)) + 1 + log2(3)  # which literal, negated or not, what follows
        no = 2 + log2(len(templates.TEMPLATES))  # no more clauses, not for each label, which template
        self.assertAlmostEqual(templates.statement_bits([("no", "!tone~")], g, free), no + one)
        self.assertAlmostEqual(templates.statement_bits([("no", "first3 & !tone~")], g, free), no + 2 * one + 3)

    def test_run_by_hand(self):
        """X on slots 0 and 3, Z on slot 1, and every slot is Y."""
        slots = [{"a": "x"}, {"a": "z"}, {"a": None}, {"a": "x"}, {"a": None}]
        cells = [{"a": (s["a"], True) if s["a"] else (None, None)} for s in slots]
        for how, cost in (("every", 4), ("first", 2), ("ever", 2)):
            clause, state, total = ("run", how, "a:x", "a:z", "any"), templates.START["run"], 0
            for k, c in enumerate(cells):
                state, v = templates.step(clause, state, k, 5, c, c)
                total += v
            self.assertEqual(total, cost, how)


if __name__ == "__main__":
    unittest.main()
