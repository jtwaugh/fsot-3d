import contextlib
import io
import random
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT)]

import evidence  # noqa: E402
from checker import graphs  # noqa: E402
from fsot import closure, hg, ot  # noqa: E402
from fsot.fragments import (  # noqa: E402
    Fragment,
    FragmentGrammar,
    banned_fragments,
    banned_on_tier,
    correspondence,
    joins,
    per_slot,
    primitives,
)
from fsot.models import models  # noqa: E402

BADE = ROOT / "evidence" / "western-bade" / "forms.toml"
TRIQUI = ROOT / "evidence" / "itunyoso-triqui" / "forms.toml"


def fragments(tiers, labels, n):
    """Every fragment with n slots, open or not."""
    prims = primitives({t: labels for t in tiers})
    out = [()]
    for _ in range(n):
        out = [s + (p,) for s in out for p in prims if not s or joins(s[-1], p)]
    return [Fragment(tuple(tiers), s) for s in out]


def any_link(form):
    return graphs.bade_table(form, False)


def derived(form):
    return graphs.bade_table(form, True)


def complete(f):
    return all(c is None or c[1] for c in f.slots[0])


class Algebra(unittest.TestCase):
    def test_primitive_sequences_match_independently_enumerated_graphs(self):
        for n in range(1, 6):
            built = [f for f in fragments(["t"], [None, "H", "L"], n) if complete(f)]
            mine = [tuple(e[:3] for e in f.elements("t")) for f in built]
            theirs = [tuple(g) for g in graphs.tier_graphs(n, "HL", empty=True)]
            self.assertEqual(len(mine), len(set(mine)))
            self.assertEqual(len(theirs), len(set(theirs)))
            self.assertEqual(set(mine), set(theirs))

    def test_two_tier_graphs_are_pairs_of_one_tier_graphs(self):
        for n in range(1, 4):
            built = {f for f in fragments("ab", [None, "x", "y"], n) if complete(f)}
            one = len(graphs.tier_graphs(n, "xy", empty=True))
            self.assertEqual(len({(tuple(f.elements("a")), tuple(f.elements("b"))) for f in built}), one * one)
            self.assertEqual(len(built), one * one)

    def test_links_never_cross(self):
        for f in fragments(["t"], [None, "H", "L"], 5):
            e = f.elements("t")
            self.assertTrue(all(x[2] < y[1] for x, y in zip(e, e[1:])))

    def test_notation_round_trips(self):
        for f in fragments("ab", [None, "x"], 3):
            rows = dict(line.split(maxsplit=1) for line in str(f).splitlines())
            self.assertEqual(Fragment.parse(rows), f)

    def test_join_is_associative_and_merges_only_open_elements(self):
        def join(a, b):
            try:
                return a and b and a + b
            except ValueError:
                return None

        parts = [f for n in (1, 2) for f in fragments(["t"], [None, "H", "L"], n)]
        defined = 0
        for a, b in product(parts, repeat=2):
            ab = join(a, b)
            if ab:
                defined += 1
                merged = len(a.elements("t")) + len(b.elements("t")) - len(ab.elements("t"))
                self.assertEqual(merged, int(any(e[3] for e in b.elements("t"))))
        self.assertGreater(defined, 0)
        for a, b, c in product(parts, repeat=3):
            left, right = join(join(a, b), c), join(a, join(b, c))
            # Undefined on one side must be undefined on the other.
            self.assertEqual(left, right)

    def test_bad_rows_are_rejected(self):
        for rows in ({"t": "- H"}, {"t": "H . -"}, {"t": "H -L"}, {"t": "H", "u": "H H"}):
            with self.assertRaises(ValueError):
                Fragment.parse(rows)
        with self.assertRaises(ValueError):
            Fragment.parse({"t": "H"}) + Fragment.parse({"t": "-L"})


class Constraints(unittest.TestCase):
    def test_tier_pattern_ignores_distance_and_fragment_pattern_does_not(self):
        label = per_slot(lambda i, o: int((i["t"] and i["t"][0]) != (o["t"] and o["t"][0])))
        labels = {"t": [None, "H", "L"]}
        # GEN copies the input here, so each output's violations can be read off directly.
        for name, c, count in [
            ("tier", banned_on_tier("t", "HH", "HL"), lambda e: graphs.tier_runs(e, "HH") + graphs.tier_runs(e, "HL")),
            (
                "near",
                banned_fragments(Fragment.parse({"t": "H H"}), Fragment.parse({"t": "-H H"})),
                lambda e: sum(x[0] == y[0] == "H" and x[2] + 1 == y[1] for x, y in zip(e, e[1:])),
            ),
        ]:
            g = FragmentGrammar(labels, {}, {"label": label, name: c})
            for n in range(1, 6):
                for f in fragments(["t"], [None, "H", "L"], n):
                    if complete(f):
                        best, outs = g.optimum(f, ot(g.grammar, "label", name))
                        self.assertEqual(outs, {f})
                        self.assertEqual(best, (0, count([e[:3] for e in f.elements("t")])), str(f))

    def test_correspondence_reads_the_input_under_each_output_slot(self):
        # Violated where the output repeats the input label of the slot before.
        def step(last, seen, o):
            return seen, int(last is not None and last == o["t"][0])

        c = correspondence(None, step, lambda i: i["t"][0])
        g = FragmentGrammar({"t": ["H", "L"]}, {"t": ["H", "L"]}, {"c": c, "one": per_slot(lambda i, o: 1)})
        for word in product("HL", repeat=4):
            best, outs = g.optimum(Fragment.parse({"t": " ".join(word)}), ot(g.grammar, "c", "one"))
            other = {"H": "L", "L": "H"}
            self.assertEqual(best, (0, 4))
            self.assertEqual({y.labels("t")[1:] for y in outs}, {tuple(other[x] for x in word[:-1])})
            self.assertEqual({y.labels("t")[0] for y in outs}, {"H", "L"})

    def test_inputs_outside_the_grammar_are_rejected(self):
        g = models()["western-bade"]["any-link"].grammar
        with self.assertRaises(ValueError):
            g.encode(Fragment.parse({"tone": "-H", "laryngeal": ".", "phrase": "p"}))
        with self.assertRaises(ValueError):
            g.encode(Fragment.parse({"tone": "M", "laryngeal": ".", "phrase": "p"}))


class Bade(unittest.TestCase):
    def setUp(self):
        self.lang, forms = evidence.load(BADE)
        self.forms = [f for f in forms if "fragment" in f]
        self.analyses = models()["western-bade"]

    def compare(self, analysis, form, derived):
        """Engine against enumeration: the same winning profiles with the same surface forms."""
        table = graphs.bade_table(form, derived)
        mine = analysis.grammar.contenders(Fragment.parse({t: form[t] for t in self.lang["tiers"]}))
        self.assertEqual(set(mine), graphs.winners(table))
        for p, outs in mine.items():
            self.assertEqual({y.labels("tone") for y in outs}, table[p])

    def test_every_form_matches_enumeration(self):
        for name, a in self.analyses.items():
            for f in self.forms:
                self.compare(a, f, name == "derived-link")

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(6)
        for _ in range(60):
            n = rng.randint(1, 5)
            form = {
                "tone": " ".join(rng.choice("HL") for _ in range(n)),
                "laryngeal": " ".join(rng.choice(".DTG") for _ in range(n)),
                "phrase": " ".join(["p"] + [rng.choice("p-") for _ in range(n - 1)]),
            }
            for name, a in self.analyses.items():
                self.compare(a, form, name == "derived-link")

    def test_which_analysis_fits(self):
        self.assertIsNotNone(graphs.fitting_ranking(self.forms, derived))
        self.assertIsNone(graphs.fitting_ranking(self.forms, any_link))
        clash = [f for f in self.forms if f["id"] in ("12b", "26d")]
        self.assertIsNone(graphs.fitting_ranking(clash, any_link))
        for f in clash:
            self.assertIsNotNone(graphs.fitting_ranking([f], any_link))

    def test_the_failure_depends_on_how_the_cluster_is_coded(self):
        recoded = [dict(f, laryngeal=". G" + f["laryngeal"][3:]) if f["id"] in ("25d", "26d") else f for f in self.forms]
        self.assertIsNotNone(graphs.fitting_ranking(recoded, any_link))


class Triqui(unittest.TestCase):
    def setUp(self):
        _, self.forms = evidence.load(TRIQUI)
        self.analysis = models()["itunyoso-triqui"]["foot"]

    def compare(self, form):
        table = graphs.triqui_table(form)
        mine = self.analysis.grammar.contenders(Fragment.parse({t: form[t] for t in ("tone", "syllable")}))
        self.assertEqual(set(mine), graphs.winners(table))
        for p, outs in mine.items():
            self.assertEqual({y.labels("tone") for y in outs}, table[p])

    def test_every_form_matches_enumeration(self):
        for f in self.forms:
            self.compare(f)

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(7)
        for _ in range(60):
            shape = rng.choice(["s -", "w s -", "x w s -"])
            cells = []
            for _ in shape.split():
                cells.append(rng.choice(["-" if cells and cells[-1] != "." else ".", *"1234", "."]))
            self.compare({"tone": " ".join(cells), "syllable": shape})

    def test_listed_ranking_wins_by_enumeration(self):
        # Constraint order in the checker is the listed ranking, so profiles compare directly.
        self.assertEqual(self.analysis.ranking, self.analysis.grammar.grammar.names)
        for f in self.forms:
            table = graphs.triqui_table(f)
            self.assertEqual(table[min(table)], {tuple(f["out"].split())}, f["id"])


class Runner(unittest.TestCase):
    def check(self, old, new, message=None):
        text = BADE.read_text(encoding="utf-8")
        self.assertIn(old, text)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "forms.toml"
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ok = evidence.report(Path(d), models()["western-bade"])
        self.assertEqual(ok, message is None, out.getvalue())
        self.assertIn(message or "", out.getvalue())

    def test_real_data_passes(self):
        self.check('id = "12a"', 'id = "12a"')

    def test_bad_data_is_reported(self):
        self.check('id = "12b"', 'id = "12a"', "duplicate id")
        self.check('laryngeal = ". T T T"', 'laryngeal = ". T T X"', "not declared")
        self.check('out       = "H H H H"', 'out       = "H H H"', "slots")
        self.check('out       = "H H H H"', 'out       = "H L L H"', "says otherwise")
        self.check('kind = "applies"', 'kind = "aplies"', "kind must be")
        self.check('gloss = "I pressed"\n', "", "missing")
        self.check('id = "12a"', 'id = "12a"\nnots = "x"', "unknown or unused")

    def test_a_form_that_breaks_a_model_is_unexpected(self):
        self.check('out       = "H H H H"', 'out       = "H H L H"', "UNEXPECTED")


class FiniteState(unittest.TestCase):
    def test_bade_with_weights_closes(self):
        # Weights 8, 7, ..., 1 in ranking order.
        for a in models()["western-bade"].values():
            weights = {n: len(a.ranking) - i for i, n in enumerate(a.ranking)}
            self.assertTrue(closure(a.grammar.grammar, hg(a.grammar.grammar, **weights), 5000).closed)


if __name__ == "__main__":
    unittest.main()
