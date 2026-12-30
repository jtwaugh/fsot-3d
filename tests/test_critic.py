"""tools/critic.py against checker/graphs.py, and on a small language whose right grammar is known."""

import sys
import unittest
from itertools import permutations
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT)]

import critic  # noqa: E402
import evidence  # noqa: E402
import templates  # noqa: E402
from checker import graphs  # noqa: E402
from fsot.fragments import Fragment  # noqa: E402
from fsot.models import models  # noqa: E402


def rows(fragment):
    return dict(line.split(None, 1) for line in str(fragment).splitlines())


def heard(row):
    return tuple(c or "." for c in row)


class CriticGuarani(unittest.TestCase):
    """Columns of guarani_table are in the order of the ranking."""

    def setUp(self):
        _, forms = evidence.load(ROOT / "evidence/paraguayan-guarani/forms.toml")
        self.forms = [f for f in forms if "fragment" in f]
        self.analysis = models()["paraguayan-guarani"]["unstressed-target"]
        self.tables = {f["id"]: graphs.guarani_table(f, True) for f in self.forms}

    def says(self, table, order):
        """What is heard under a ranking of some of the columns."""
        best = min(tuple(p[c] for c in order) for p in table)
        return {o for p, outs in table.items() if tuple(p[c] for c in order) == best for o in outs}

    def test_what_each_constraint_is_needed_for(self):
        found = critic.needed(self.analysis, self.forms, "nasal")
        for k, name in enumerate(self.analysis.ranking):
            rest = [c for c in range(4) if c != k]
            lost, fits = found[name]
            self.assertEqual(lost, [f["id"] for f in self.forms
                                    if self.says(self.tables[f["id"]], rest) != {tuple(f["out"].split())}], name)
            fitting = any(all(self.says(self.tables[f["id"]], order) == {tuple(f["out"].split())} for f in self.forms)
                          for order in permutations(rest))
            self.assertEqual(fits, fitting, name)

    def test_forms_that_show_nothing(self):
        free = [f["id"] for f in self.forms
                if all(self.says(self.tables[f["id"]], o) == {tuple(f["out"].split())} for o in permutations(range(4)))]
        self.assertEqual(critic.idle(self.analysis, self.forms, "nasal"), free)

    def test_undecided_words(self):
        """With only two forms, several rankings fit and new words tell them apart."""
        some = [f for f in self.forms if f["id"] in ("CS23-14a", "CS23-26a")]
        fitting = [o for o in permutations(range(4)) if all(
            self.says(self.tables[f["id"]], o) == {tuple(f["out"].split())} for f in some)]
        found, tried, _ = critic.undecided(self.analysis, some, "nasal", limit=60, seen=False)
        found = {x: {heard(h) for h in left} for x, left in found}
        words, _ = critic.new_words(self.analysis.grammar, some, 60, seen=False)
        self.assertEqual(tried, len(words))
        self.assertTrue(found)
        for w in words:
            x = Fragment(self.analysis.grammar.tiers, w, self.analysis.grammar.contours)
            table = graphs.guarani_table(rows(x), True)
            options = set().union(*(self.says(table, o) for o in fitting))
            self.assertEqual(found.get(x, options), options)
            self.assertEqual(x in found, len(options) > 1)

    def test_counting(self):
        hits, tried, total = critic.counting(self.analysis, self.forms, "nasal")
        self.assertEqual(tried, total)
        hits = dict(hits)
        self.assertTrue(hits)
        g = self.analysis.grammar
        some = critic.frames(g, self.forms, 60)[0] + [x.slots for x in hits]
        for u, v, w in some:
            ends = [e for e, s in ((0, u), (-1, w)) if s[0]]
            kept = []
            for n in range(1, 6):
                x = Fragment(g.tiers, (u, *(v,) * n, w), g.contours)
                outs = self.says(graphs.guarani_table(rows(x), True), range(4))
                kept.append(tuple(frozenset(o[e] == heard(x.heard("nasal"))[e] for o in outs) for e in ends))
            x = Fragment(g.tiers, (u, v, w), g.contours)
            self.assertEqual(x in hits, len(set(kept)) > 1)
            self.assertEqual(hits.get(x, kept), kept)


class CriticBemba(unittest.TestCase):
    def test_dropped_constraints_on_short_forms(self):
        _, forms = evidence.load(ROOT / "evidence/copperbelt-bemba/forms.toml")
        forms = [f for f in forms if "fragment" in f and len(f["fragment"]) <= 8]
        analysis = models()["copperbelt-bemba"]["bounded"]
        self.assertEqual(analysis.ranking, analysis.grammar.grammar.names)
        self.assertGreater(len(forms), 10)
        tables = [(f, graphs.bemba_table(f)) for f in forms]
        for k, name in enumerate(analysis.ranking):
            smaller = critic.without(analysis, name)
            for f, table in tables:
                low = min(p[:k] + p[k + 1:] for p in table)
                outs = {o for p, os in table.items() if p[:k] + p[k + 1:] == low for o in os}
                self.assertEqual({heard(h) for h in critic_heard(smaller, f, "tone")}, outs, (name, f["id"]))


def critic_heard(analysis, form, surface):
    from fsot import ot

    score = ot(analysis.grammar.grammar, *analysis.ranking)
    return {y.heard(surface) for y in analysis.grammar.optimum(form["fragment"], score)[1]}


class CriticControl(unittest.TestCase):
    """The made-up language is right, so the facts should show no gap that is not there."""

    def setUp(self):
        self.lang, self.forms, self.analysis = critic.control()

    def test_nothing_is_wrong(self):
        self.assertEqual(evidence.misses(self.analysis, self.forms, "tone"), [])
        self.assertEqual(critic.ties(self.analysis, self.forms, "tone"), [])
        for seen in (True, False):
            self.assertEqual(critic.undecided(self.analysis, self.forms, "tone", seen=seen)[0], [])
        self.assertEqual(critic.counting(self.analysis, self.forms, "tone")[0], [])

    def test_a_gap_is_found(self):
        """Without the forms where H meets a voiced onset, the data do not say what happens there."""
        some = [f for f in self.forms if f["kind"] != "blocked" and "D" not in f["onset"].split()[1:]]
        some += [f for f in self.forms if f["kind"] == "control" and "H" not in f["tone"].split()]
        found = critic.undecided(self.analysis, some, "tone", limit=60, seen=False)[0]
        self.assertTrue(any(x.heard("tone")[0] == "H" and rows(x)["onset"].split()[1] == "D" for x, _ in found))


class CriticPacket(unittest.TestCase):
    def test_no_commentary(self):
        """A critic must not be told what we think. Notes, reasons and accounts stay out."""
        for folder, name in (("copperbelt-bemba", "bounded"), ("paraguayan-guarani", "unstressed-target")):
            with self.subTest(folder):
                lang, forms = evidence.load(ROOT / "evidence" / folder / "forms.toml")
                analysis = models()[folder][name]
                statements = {c: templates.statement(folder, name, c) for c in analysis.ranking}
                with mock.patch.object(critic, "facts", return_value=["(facts)"]):  # only numbers, and slow
                    text = critic.packet(folder, name, analysis, lang, forms, statements, critic.MEANING[folder])
                for f in forms:
                    if len(f.get("note", "")) > 12:
                        self.assertNotIn(f["note"], text)
                self.assertNotIn(analysis.about, text)
                self.assertNotIn("tentative", text)

    def test_every_tier_needs_a_meaning(self):
        lang, forms, analysis = critic.control()
        with self.assertRaises(ValueError):
            critic.packet("control", "", analysis, lang, forms, critic.CONTROL, {"tone": "H"})


if __name__ == "__main__":
    unittest.main()
