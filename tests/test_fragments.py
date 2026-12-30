import contextlib
import io
import random
import sys
import tempfile
import unittest
from itertools import permutations, product
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT)]

import evidence  # noqa: E402
import rivals  # noqa: E402
from checker import graphs  # noqa: E402
from fsot import closure, hg, ot  # noqa: E402
from fsot.fragments import (  # noqa: E402
    EDGE,
    Fragment,
    FragmentGrammar,
    banned_fragments,
    banned_on_tier,
    correspondence,
    joins,
    marks,
    per_slot,
    primitives,
)
from fsot.models import _BEMBA, Analysis, _bemba, _guarani, _tlingit, _tsonga, _uyghur, models  # noqa: E402

BADE = ROOT / "evidence" / "western-bade" / "forms.toml"
TRIQUI = ROOT / "evidence" / "itunyoso-triqui" / "forms.toml"
UYGHUR = ROOT / "evidence" / "uyghur" / "forms.toml"
GUARANI = ROOT / "evidence" / "paraguayan-guarani" / "forms.toml"
BEMBA = ROOT / "evidence" / "copperbelt-bemba" / "forms.toml"
TLINGIT = ROOT / "evidence" / "tlingit" / "forms.toml"
TLINGIT_DICTIONARY = ROOT / "evidence" / "tlingit-dictionary" / "forms.toml"
TSONGA = ROOT / "evidence" / "tsonga" / "forms.toml"
FUZHOU = ROOT / "evidence" / "fuzhou-min" / "forms.toml"


def fragments(tiers, labels, n, contours=()):
    """Every fragment with n slots, open or not."""
    prims = primitives({t: labels for t in tiers}, contours)
    out = [()]
    for _ in range(n):
        out = [s + (p,) for s in out for p in prims if not s or joins(s[-1], p)]
    return [Fragment(tuple(tiers), s, contours) for s in out]


def any_link(form):
    return graphs.bade_table(form, False)


def derived(form):
    return graphs.bade_table(form, True)


def complete(f):
    return all(not m or m[0][1] for m in map(marks, f.slots[0]))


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


class Contours(unittest.TestCase):
    TIER = ("t",)

    def test_primitive_sequences_match_independently_enumerated_graphs(self):
        for labels, empty, longest in (("HL", True, 4), ("HL", False, 4), ("HML", True, 3)):
            for n in range(1, longest + 1):
                built = [f for f in fragments("t", ([None] if empty else []) + list(labels), n, self.TIER) if complete(f)]
                mine = [tuple(e[:3] for e in f.elements("t")) for f in built]
                theirs = [tuple(g) for g in graphs.contour_graphs(n, labels, empty)]
                self.assertEqual(len(mine), len(set(mine)))
                self.assertEqual(len(theirs), len(set(theirs)))
                self.assertEqual(set(mine), set(theirs))
                for f in built:
                    slots = tuple(x or "." for x in f.labels("t"))
                    self.assertEqual(slots, graphs.heard([e[:3] for e in f.elements("t")], n))

    def test_cells_per_tier(self):
        for k in range(1, 5):
            self.assertEqual(len(primitives({"t": "1234"[:k]}, self.TIER)), 2 * k * k)

    def test_notation_round_trips(self):
        for f in fragments("ab", [None, "x", "y"], 2, ("a",)):
            rows = dict(line.split(maxsplit=1) for line in str(f).splitlines())
            self.assertEqual(Fragment.parse(rows, ("a",)), f)
        for f in fragments("t", [None, "H", "L"], 3, self.TIER):
            row = str(f).split(maxsplit=1)[1]
            self.assertEqual(Fragment.parse({"t": row}, self.TIER), f)
            if complete(f):
                self.assertEqual(graphs.read(row), [e[:3] for e in f.elements("t")])

    def test_open_elements_merge_with_the_last_element(self):
        parts = [f for n in (1, 2) for f in fragments("t", [None, "H", "L"], n, self.TIER)]
        for a, b in product(parts, repeat=2):
            left, right = a.elements("t"), b.elements("t")
            open_ = bool(right) and right[0][3]
            fits = not open_ or (bool(left) and left[-1][2] == len(a) - 1 and left[-1][0] == right[0][0])
            if not fits:
                with self.assertRaises(ValueError):
                    a + b
                continue
            moved = [(l, x + len(a), y + len(a), o) for l, x, y, o in right]
            if open_:
                left, moved = left[:-1] + [(*left[-1][:2], moved[0][2], left[-1][3])], moved[1:]
            self.assertEqual((a + b).elements("t"), left + moved)

    def test_bad_rows_are_rejected(self):
        for row in ("H/H", "H/L/H", "H -/H", "H/-", "./H", "H/", "H H/-L", "-/L"):
            with self.assertRaises(ValueError, msg=row):
                Fragment.parse({"t": row}, self.TIER)
        with self.assertRaises(ValueError):
            Fragment.parse({"t": "H/L"})
        with self.assertRaises(ValueError):
            Fragment.parse({"t": "H"}, ("u",))
        with self.assertRaises(ValueError):
            Fragment.parse({"t": "H"}) + Fragment.parse({"t": "L"}, self.TIER)
        with self.assertRaises(ValueError):
            FragmentGrammar({"t": "HL"}, {}, {}, ("u",))

    def test_constraints_match_enumeration(self):
        # Each constraint is counted a second time from the elements of every output graph.
        def dropped(i, o):
            return sum(m[0] not in [x[0] for x in marks(o["t"])] for m in marks(i["t"]))

        def step(last, seen, o):
            return seen, int(last is not None and any(label == last for label, _ in o["t"]))

        for empty in (False, True):
            labels = ([None] if empty else []) + ["H", "L"]
            g = FragmentGrammar(
                {"t": labels},
                {"t": labels},
                {
                    "dropped": per_slot(dropped),
                    "tier": banned_on_tier("t", "HL", "LHL"),
                    "near": banned_fragments(
                        Fragment.parse({"t": "H H"}), Fragment.parse({"t": "-H/L H"}, self.TIER)
                    ),
                    "contour": per_slot(lambda i, o: int(len(o["t"]) == 2)),
                    "echo": correspondence(None, step, lambda i: i["t"][-1][0] if i["t"] else None),
                    "few": per_slot(lambda i, o: sum(starts for _, starts in o["t"])),
                },
                self.TIER,
            )

            def count(was, now, n):
                def on(graph, k):
                    return [e for e in graph if e[1] <= k <= e[2]]

                def near(k):
                    a, b = on(now, k), on(now, k + 1)
                    if [(e[0], e[1]) for e in b] != [("H", k + 1)]:
                        return 0
                    alone = [(e[0], e[1]) for e in a] == [("H", k)]
                    return int(alone or (len(a) == 2 and a[0][0] == "H" and a[0][1] < k))

                return (
                    sum(e[0] not in [x[0] for x in on(now, k)] for k in range(n) for e in on(was, k)),
                    graphs.tier_runs(now, "HL") + graphs.tier_runs(now, "LHL"),
                    sum(near(k) for k in range(n - 1)),
                    sum(len(on(now, k)) == 2 for k in range(n)),
                    sum(bool(on(was, k)) and on(was, k)[-1][0] in [e[0] for e in on(now, k + 1)] for k in range(n - 1)),
                    len(now),
                )

            for n in (1, 2, 3):
                inputs = [f for f in fragments("t", labels, n, self.TIER) if complete(f)]
                outputs = graphs.contour_graphs(n, "HL", empty)
                for f in random.Random(8).sample(inputs, min(len(inputs), 25)):
                    table = {}
                    was = graphs.read(str(f).split(maxsplit=1)[1])
                    for now in outputs:
                        table.setdefault(count(was, now, n), set()).add(tuple(now))
                    mine = g.contenders(f)
                    self.assertEqual(set(mine), graphs.winners(table), str(f))
                    for p, outs in mine.items():
                        self.assertEqual({tuple(e[:3] for e in y.elements("t")) for y in outs}, table[p])

    def test_grammar_rejects_a_fragment_without_its_contour_tiers(self):
        g = FragmentGrammar({"t": "HL"}, {}, {"one": per_slot(lambda i, o: 1)}, self.TIER)
        with self.assertRaises(ValueError):
            g.encode(Fragment.parse({"t": "H"}))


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


class Tsonga(unittest.TestCase):
    def setUp(self):
        _, self.forms = evidence.load(TSONGA)
        self.analysis = models()["tsonga"]["depressor"]

    def compare(self, form):
        table = graphs.tsonga_table(form)
        rows = {t: form[t] for t in ("tone", "laryngeal")}
        mine = self.analysis.grammar.contenders(Fragment.parse(rows, contours=("tone",)))
        self.assertEqual(set(mine), graphs.winners(table))
        for p, outs in mine.items():
            self.assertEqual({y.labels("tone") for y in outs}, table[p])

    def test_every_form_matches_enumeration(self):
        for f in self.forms:
            self.compare(f)

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(7)
        for _ in range(60):
            tone = []
            for _ in range(rng.randint(1, 4)):
                tone.append(rng.choice([*"HL", "H/L", "L/H"] + ["-", "-"] * bool(tone)))
            lar = [rng.choice([".", ".", *"VBA"]) for _ in tone]
            self.compare({"tone": " ".join(tone), "laryngeal": " ".join(lar)})

    def test_listed_ranking_wins_by_enumeration(self):
        self.assertEqual(self.analysis.ranking, self.analysis.grammar.grammar.names)
        for f in self.forms:
            table = graphs.tsonga_table(f)
            self.assertEqual(table[min(table)], {tuple(f["out"].split())}, f["id"])

    def test_no_ranking_fits_without_any_one_constraint(self):
        self.assertIsNotNone(graphs.fitting_ranking(self.forms, graphs.tsonga_table))
        for i, name in enumerate(self.analysis.ranking):

            def table(form):
                out = {}
                for p, rows in graphs.tsonga_table(form).items():
                    out.setdefault(p[:i] + p[i + 1 :], set()).update(rows)
                return out

            self.assertIsNone(graphs.fitting_ranking(self.forms, table), name)

    def test_the_onset_is_what_blocks(self):
        # 9b and 16a have the same tones, so without the onset constraint they must come out alike.
        g = _tsonga(without=("no_H_through_depressor",))
        x, y = (next(f for f in self.forms if f["id"] == i) for i in ("9b", "16a"))
        self.assertEqual(x["tone"], y["tone"])
        tones = [{p: {o.labels("tone") for o in outs} for p, outs in g.contenders(f["fragment"]).items()} for f in (x, y)]
        self.assertEqual(*tones)
        self.assertNotEqual(x["target"], y["target"])


class Fuzhou(unittest.TestCase):
    def setUp(self):
        lang, self.forms = evidence.load(FUZHOU)
        self.finals = lang["tiers"]["vowel"]
        self.analysis = models()["fuzhou-min"]["one-step"]

    def table(self, form):
        return graphs.fuzhou_table(form, self.finals)

    def compare(self, form):
        table = self.table(form)
        mine = self.analysis.grammar.contenders(Fragment.parse({t: form[t] for t in ("tone", "vowel", "word")}))
        self.assertEqual(set(mine), graphs.winners(table))
        for p, outs in mine.items():
            self.assertEqual({y.labels("vowel") for y in outs}, table[p])

    def test_the_model_has_the_finals_of_the_data(self):
        self.assertEqual(set(self.analysis.grammar.labels["vowel"]), set(self.finals))

    def test_every_form_matches_enumeration(self):
        for f in self.forms:
            self.compare(f)

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(7)
        for k in range(60):
            n = 3 if k < 6 else rng.randint(1, 2)  # three slots have 34,848 output graphs
            rows = {"tone": ["H", "HM", "ML", "MLM", "MHM"], "vowel": self.finals, "word": ["w"]}
            self.compare(
                {
                    t: " ".join(rng.choice([rng.choice(ls)] + ["-"] * bool(i and (t == "word" or rng.random() < 0.2))) for i in range(n))
                    for t, ls in rows.items()
                }
            )

    def test_listed_ranking_wins_by_enumeration(self):
        self.assertEqual(self.analysis.ranking, self.analysis.grammar.grammar.names)
        for f in self.forms:
            table = self.table(f)
            self.assertEqual(table[min(table)], {tuple(f["out"].split())}, f["id"])

    def test_no_ranking_fits_without_any_one_constraint(self):
        tables = {f["id"]: self.table(f) for f in self.forms}
        self.assertIsNotNone(graphs.fitting_ranking(self.forms, lambda f: tables[f["id"]]))
        for i, name in enumerate(self.analysis.ranking):

            def table(form):
                out = {}
                for p, rows in tables[form["id"]].items():
                    out.setdefault(p[:i] + p[i + 1 :], set()).update(rows)
                return out

            self.assertIsNone(graphs.fitting_ranking(self.forms, table), name)


class Bemba(unittest.TestCase):
    TIERS = ("tone", "syllable", "word", "phrase", "iphrase", "vowel", "last", "noun")
    FULL = 8  # longest form for which compare lists every output graph
    WHOLE = 12  # the same for the listed ranking, which needs no contenders
    LOST, MOST_LOST = 2, 4  # keep violations to allow at first, and at most, for one that is longer than that

    def setUp(self):
        _, forms = evidence.load(BEMBA)
        self.forms = [f for f in forms if "fragment" in f]
        self.analysis = models()["copperbelt-bemba"]["bounded"]
        self.fitted = [f for f in self.forms if f["id"] not in self.analysis.misses]

    def compare(self, form):
        kept = len(form["tone"].split()) > self.FULL
        table = graphs.bemba_table(form, most=0 if kept else None)
        keep = self.analysis.ranking.index("keep")
        mine = self.analysis.grammar.contenders(Fragment.parse({t: form[t] for t in self.TIERS}))
        if kept:  # keep can be ranked first, so the contenders that satisfy it are those among these graphs
            mine = {p: outs for p, outs in mine.items() if p[keep] == 0}
        self.assertEqual(set(mine), graphs.winners(table))
        for p, outs in mine.items():
            self.assertEqual({tuple(c or "." for c in y.labels("tone")) for y in outs}, table[p])

    def test_every_form_matches_enumeration(self):
        for f in self.forms:
            with self.subTest(f["id"]):
                self.compare(f)

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(7)
        for _ in range(60):
            rows = {t: [] for t in self.TIERS}
            for k in range(rng.randint(1, 7)):
                iphrase = k == 0 or rng.random() < 0.1
                phrase = iphrase or rng.random() < 0.15
                word = phrase or rng.random() < 0.25
                syllable = word or rng.random() < 0.7
                for tier, starts in (("iphrase", iphrase), ("phrase", phrase), ("word", word), ("syllable", syllable)):
                    rows[tier].append(tier[0] if starts else "-")
                held = k and rows["tone"][-1] != "."
                rows["tone"].append(rng.choice([".", ".", "H"] + ["-"] * bool(held)))
                rows["vowel"].append(rng.choice(".v") if word else ".")
                rows["noun"].append(rng.choice(".n") if word else rows["noun"][-1].replace("n", "-"))
            last = max(k for k, c in enumerate(rows["word"]) if c == "w")
            if rng.random() < 0.5:  # otherwise the last word is not marked, which no form has
                last = len(rows["word"])
            rows["last"] = ["." if k < last else "l" if k == last else "-" for k in range(len(rows["word"]))]
            self.compare({t: " ".join(row) for t, row in rows.items()})

    def test_vowel_and_last_rows_match_the_other_rows(self):
        for f in self.forms:
            words, last = graphs.read(f["word"]), graphs.read(f["last"])
            self.assertEqual([e[1:] for e in last], [words[-1][1:]], f["id"])
            vowels = graphs.read(f["vowel"])
            self.assertTrue({e[1:] for e in vowels} <= {(a, a) for _, a, _ in words}, f["id"])
            printed = f["printed"].split("/")[1].lstrip("(")
            self.assertEqual(f["vowel"].startswith("v"), printed[0] in "aeiouáéíóú", f["id"])

    def test_listed_ranking_wins_by_enumeration(self):
        self.assertEqual(self.analysis.ranking, self.analysis.grammar.grammar.names)
        right = set()
        for f in self.forms:
            long = len(f["tone"].split()) > self.WHOLE
            most, keep = self.LOST if long else None, self.analysis.ranking.index("keep")
            table = graphs.bemba_table(f, most=most)
            # Once nothing above keep is violated, an output with more keep violations cannot win.
            while long and any(min(table)[:keep]):
                most += 1
                self.assertLessEqual(most, self.MOST_LOST, f["id"])
                table = graphs.bemba_table(f, most=most)
            if table[min(table)] == {tuple(f["out"].split())}:
                right.add(f["id"])
        self.assertEqual({f["id"] for f in self.forms} - right, self.analysis.misses)

    def test_no_ranking_fits_without_any_one_constraint(self):
        def fits(grammar):
            names = grammar.grammar.names
            table = evidence.comparisons(Analysis("", grammar, names), self.fitted, "tone")
            return evidence.rankable(list(table.values()))

        self.assertTrue(fits(self.analysis.grammar))
        for name in self.analysis.ranking:
            self.assertFalse(fits(_bemba(without=(name,), full=True)), name)

    def test_no_ranking_gives_the_misses(self):
        """By the checker's counts. Leaving out outputs with many keep violations cannot make a ranking fail."""
        def losers(i):
            f = next(f for f in self.forms if f["id"] == i)
            want = tuple(f["out"].split())
            for most in range(self.MOST_LOST + 1):
                table = graphs.bemba_table(f, most=most)
                if mine := [p for p, outs in table.items() if want in outs]:
                    return [[b - a for a, b in zip(mine[0], p)] for p in table if p != mine[0]]

        def rankable(rows):
            left = set(range(len(self.analysis.ranking)))
            while rows:
                top = {c for c in left if all(r[c] >= 0 for r in rows)}
                if not top:
                    return False
                left -= top
                rows = [r for r in rows if not any(r[c] > 0 for c in top)]
            return True

        self.assertFalse(rankable(losers("BK13-9")))
        thing, doctor, name = map(losers, ("KB15-26a", "KB15-29c", "KB15-26b"))
        self.assertTrue(rankable(thing))
        self.assertFalse(rankable(thing + doctor))
        self.assertFalse(rankable(thing + name))

    def test_the_vowel_row_is_needed(self):
        # Without it these two forms have the same rows and different outputs.
        x, y = (next(f for f in self.forms if f["id"] == i) for i in ("KB15-3c", "KB15-20a"))
        self.assertEqual({t for t in self.TIERS if x[t] != y[t]}, {"vowel"})
        self.assertNotEqual(x["out"], y["out"])


class Uyghur(unittest.TestCase):
    TIERS = ("back", "open", "dorsal", "raised")
    MODELS = {"input-trigger": False, "output-trigger": True}

    def setUp(self):
        _, forms = evidence.load(UYGHUR)
        self.forms = [f for f in forms if "fragment" in f]
        self.analyses = models()["uyghur"]

    def compare(self, form):
        for name, heard in self.MODELS.items():
            table = graphs.uyghur_table(form, heard)
            mine = self.analyses[name].grammar.contenders(Fragment.parse({t: form[t] for t in self.TIERS}))
            self.assertEqual(set(mine), graphs.winners(table))
            for p, outs in mine.items():
                self.assertEqual({tuple(c or "." for c in y.labels("back")) for y in outs}, table[p])

    def test_every_form_matches_enumeration(self):
        for f in {tuple(f[t] for t in self.TIERS): f for f in self.forms}.values():
            with self.subTest(f["id"]):
                self.compare(f)

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(11)
        for _ in range(60):
            rows = {t: [] for t in self.TIERS}
            for _ in range(rng.randint(1, 5)):
                vowel = rng.choice("FB.A")
                rows["back"].append("." if vowel == "A" else vowel)
                rows["open"].append("A" if vowel == "A" else ".")
                rows["dorsal"].append(rng.choice(".KQ"))
                rows["raised"].append(rng.choice("..r") if vowel != "." else ".")
            self.compare({t: " ".join(row) for t, row in rows.items()})

    def test_listed_ranking_wins_by_enumeration(self):
        for name, heard in self.MODELS.items():
            analysis = self.analyses[name]
            self.assertEqual(analysis.ranking, analysis.grammar.grammar.names)
            wrong = set()
            for f in self.forms:
                table = graphs.uyghur_table(f, heard)
                if table[min(table)] != {tuple(f["out"].split())}:
                    wrong.add(f["id"])
            self.assertEqual(wrong, analysis.misses)

    def test_no_ranking_fits_the_rest_without_any_one_constraint(self):
        def fits(grammar, misses):
            forms = [f for f in self.forms if f["id"] not in misses]
            table = evidence.comparisons(Analysis("", grammar, grammar.grammar.names), forms, "back")
            return evidence.rankable(list(table.values()))

        for name, heard in self.MODELS.items():
            misses = self.analyses[name].misses
            self.assertTrue(fits(_uyghur(heard), misses))
            for c in self.analyses[name].ranking:
                self.assertFalse(fits(_uyghur(heard, without=(c,)), misses), (name, c))

    def test_some_roots_need_a_label(self):
        # The same input on every tier, and two outputs. So no constraints on these tiers can give both.
        by_id = {f["id"]: f for f in self.forms}
        for one, other in (("5b", "6a"), ("5d", "6b"), ("10a", "11a")):
            a, b = by_id[one], by_id[other]
            self.assertEqual([a[t] for t in self.TIERS], [b[t] for t in self.TIERS])
            self.assertNotEqual(a["out"], b["out"])


class Guarani(unittest.TestCase):
    TIERS = ("nasal", "onset", "stress", "domain")
    MODELS = {"any-target": False, "unstressed-target": True}

    def setUp(self):
        _, forms = evidence.load(GUARANI)
        self.forms = [f for f in forms if "fragment" in f]
        self.analyses = models()["paraguayan-guarani"]

    def compare(self, form):
        for name, unstressed_only in self.MODELS.items():
            table = graphs.guarani_table(form, unstressed_only)
            mine = self.analyses[name].grammar.contenders(Fragment.parse({t: form[t] for t in self.TIERS}))
            self.assertEqual(set(mine), graphs.winners(table))
            for p, outs in mine.items():
                self.assertEqual({tuple(c or "." for c in y.labels("nasal")) for y in outs}, table[p])

    def test_every_form_matches_enumeration(self):
        for f in self.forms:
            with self.subTest(f["id"]):
                self.compare(f)

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(7)
        for _ in range(60):
            rows = {t: [] for t in self.TIERS}
            for k in range(rng.randint(1, 7)):
                held = k and rows["nasal"][-1] != "."
                rows["nasal"].append(rng.choice([".", ".", "N"] + ["-"] * bool(held)))
                rows["onset"].append(rng.choice([".", ".", "M"]))
                rows["stress"].append(rng.choice([".", ".", "S"]))
                rows["domain"].append("d" if k == 0 or rng.random() < 0.25 else "-")
            self.compare({t: " ".join(row) for t, row in rows.items()})

    def test_listed_ranking_wins_by_enumeration(self):
        for name, unstressed_only in self.MODELS.items():
            analysis = self.analyses[name]
            self.assertEqual(analysis.ranking, analysis.grammar.grammar.names)
            wrong = set()
            for f in self.forms:
                table = graphs.guarani_table(f, unstressed_only)
                if table[min(table)] != {tuple(f["out"].split())}:
                    wrong.add(f["id"])
            self.assertEqual(wrong, analysis.misses)

    def test_no_ranking_fits_without_any_one_constraint(self):
        def fits(grammar):
            table = evidence.comparisons(Analysis("", grammar, grammar.grammar.names), self.forms, "nasal")
            return evidence.rankable(list(table.values()))

        self.assertTrue(fits(_guarani(True)))
        for name in self.analyses["unstressed-target"].ranking:
            self.assertFalse(fits(_guarani(True, without=(name,))), name)

    def test_partial_spread_is_never_optimal_if_stressed_syllables_count(self):
        # Another output is at least as good on every constraint, so no ranking or weights give E20-44d.
        f = next(f for f in self.forms if f["id"] == "E20-44d")
        table = graphs.guarani_table(f, unstressed_only=False)
        attested = next(p for p, outs in table.items() if tuple(f["out"].split()) in outs)
        self.assertTrue(any(q != attested and all(a <= b for a, b in zip(q, attested)) for q in table))

    def test_unstressed_nasals_give_majority_rule(self):
        # b oral slots, then n nasal ones, no stress: the ranking changes whichever are fewer. So the
        # ranked map is not finite-state on all inputs (the argument of C-001).
        analysis = self.analyses["unstressed-target"]
        score = ot(analysis.grammar.grammar, *analysis.ranking)
        for k in range(2, 8):
            for b in range(1, k):
                n = k - b
                rows = {"nasal": "." * b + "N" * n, "onset": "." * k, "stress": "." * k, "domain": "d" + "-" * (k - 1)}
                form = {t: " ".join(row) for t, row in rows.items()}
                want = ({("N",) * k} if n >= b else set()) | ({(".",) * k} if n <= b else set())
                table = graphs.guarani_table(form, unstressed_only=True)
                self.assertEqual(table[min(table)], want)
                _, outs = analysis.grammar.optimum(Fragment.parse(form), score)
                self.assertEqual({tuple(c or "." for c in y.labels("nasal")) for y in outs}, want)

    def test_stress_and_domains_are_both_needed(self):
        # Without the row, the listed ranking lets nasality through somewhere it is attested to stop.
        analysis = self.analyses["unstressed-target"]
        score = ot(analysis.grammar.grammar, *analysis.ranking)
        # In E20-44d only stress stops the spread, in CS23-50a only the start of a suffix.
        changes = {
            "E20-44d": {"stress": ". . . S"},
            "CS23-50a": {"domain": "d - - - -"},
        }
        for i, change in changes.items():
            f = next(f for f in self.forms if f["id"] == i)
            for rows, same in ((f, True), (f | change, False)):
                x = Fragment.parse({t: rows[t] for t in self.TIERS})
                outs = {y.labels("nasal") for y in analysis.grammar.optimum(x, score)[1]}
                self.assertEqual(outs == {f["target"]}, same, i)


class Tlingit(unittest.TestCase):
    TIERS = ("tone", "morph")

    def setUp(self):
        # Each entry: analysis, whether it has the constraint "closed", forms by id.
        self.sets = {}
        for path, closed in ((TLINGIT, False), (TLINGIT_DICTIONARY, True)):
            analysis = models()[path.parent.name]["clash"]
            self.sets[path.parent.name] = analysis, closed, {f["id"]: f for f in evidence.load(path)[1]}

    def compare(self, analysis, closed, form):
        table = graphs.tlingit_table(form, closed)
        mine = analysis.grammar.contenders(Fragment.parse({t: form[t] for t in self.TIERS}))
        self.assertEqual(set(mine), graphs.winners(table))
        for p, outs in mine.items():
            self.assertEqual({y.labels("tone") for y in outs}, table[p])

    def test_every_form_matches_enumeration(self):
        for analysis, closed, forms in self.sets.values():
            for f in forms.values():
                self.compare(analysis, closed, f)

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(7)
        for analysis, closed, _ in self.sets.values():
            for _ in range(60):
                rows = {"tone": [], "morph": []}
                for k in range(rng.randint(1, 6)):
                    rows["tone"].append(rng.choice(["H", "H", "L"] + ["-"] * bool(k)))
                    rows["morph"].append(rng.choice([*"nboc"] + ["-"] * bool(k)))
                self.compare(analysis, closed, {t: " ".join(row) for t, row in rows.items()})

    def test_listed_ranking_wins_by_enumeration(self):
        for analysis, closed, forms in self.sets.values():
            self.assertEqual(analysis.ranking, analysis.grammar.grammar.names)
            wrong = set()
            for f in forms.values():
                table = graphs.tlingit_table(f, closed)
                if table[min(table)] != {tuple(f["out"].split())}:
                    wrong.add(f["id"])
            self.assertEqual(wrong, analysis.misses)

    def test_which_constraints_are_needed(self):
        needed = {}
        for name, (analysis, closed, forms) in self.sets.items():
            fitted = [f for i, f in forms.items() if i not in analysis.misses]
            self.assertIsNotNone(graphs.fitting_ranking(fitted, lambda f: graphs.tlingit_table(f, closed)))
            needed[name] = set()
            for i, constraint in enumerate(analysis.ranking):

                def table(form):
                    out = {}
                    for p, rows in graphs.tlingit_table(form, closed).items():
                        out.setdefault(p[:i] + p[i + 1 :], set()).update(rows)
                    return out

                if graphs.fitting_ranking(fitted, table) is None:
                    needed[name].add(constraint)
        self.assertEqual(needed["tlingit"], {"stem", "clash", "suffix"})
        self.assertEqual(needed["tlingit-dictionary"], {"stem", "closed", "clash", "suffix", "ident"})

    def test_no_ranking_does_better(self):
        """Over all rankings of the five constraints, the listed misses are as few as can be."""
        for analysis, _, forms in self.sets.values():
            tables = [(tuple(f["out"].split()), graphs.tlingit_table(f)) for f in forms.values()]
            fewest = min(
                sum(t[min(t, key=lambda p: [p[k] for k in order])] != {out} for out, t in tables)
                for order in permutations(range(5))
            )
            self.assertEqual(fewest, len(analysis.misses))

    def test_one_input_with_two_outputs(self):
        # Neither source can be fitted in full over these tiers, whatever the constraints.
        forms = self.sets["tlingit-dictionary"][2]
        crippen = self.sets["tlingit"][2]
        for x, y in ((forms["tú-dáx̱"], forms["tú-náx̱"]), (crippen["5a"], crippen["14a"])):
            self.assertEqual([x[t] for t in self.TIERS], [y[t] for t in self.TIERS])
            self.assertNotEqual(x["out"], y["out"])

    def test_the_sources_disagree(self):
        x, y = self.sets["tlingit"][2]["51a"], self.sets["tlingit-dictionary"][2]["tú-dáx̱"]
        self.assertEqual([x[t] for t in self.TIERS], [y[t] for t in self.TIERS])
        self.assertEqual((x["out"], y["out"]), ("H L", "L H"))

    def test_two_forms_separate_the_two_models(self):
        """Each model tried on the other source. Crippen's 51a and 73a tell against the dictionary's model."""

        def wrong(grammar, forms):
            out = set()
            for i, f in forms.items():
                won = grammar.contenders(f["fragment"])
                if {" ".join(y.labels("tone")) for y in won[min(won)]} != {f["out"]}:
                    out.add(i)
            return out

        crippen, dictionary = (s[2] for s in self.sets.values())
        self.assertEqual(wrong(_tlingit(), crippen), {"5a", "51a", "73a"})
        blocked = {i for i, f in dictionary.items() if f["kind"] == "blocked"}
        self.assertEqual(len(blocked), 9)
        misses = self.sets["tlingit-dictionary"][0].misses
        self.assertEqual(wrong(_tlingit(without=("closed",)), dictionary), misses | blocked)


class OwnerLinks(unittest.TestCase):
    def grammar(self, whole):
        tones = [None, "H@a", "H@b"]

        def lost(state, was, o):
            return (state[0] | {was}, state[1] | {o["t"] and o["t"][0]}), 0

        return FragmentGrammar(
            {"t": tones, "m": ["a", "b"]},
            {"t": tones},
            {
                "lost": correspondence(
                    (frozenset(), frozenset()), lost, lambda i: i["t"] and i["t"][0], lambda s: len(s[0] - s[1] - {None})
                ),
                "home": per_slot(lambda i, o: int(bool(o["t"]) and o["t"][0] != "H@" + o["m"][0])),
                "short": per_slot(lambda i, o: int(bool(o["t"]))),
                "last": banned_fragments(Fragment.parse({"t": "H@a", "m": "a"})),
            },
            owners={"t": "m"},
            whole=whole,
        )

    def test_links_are_drawn_from_the_input(self):
        g, x = self.grammar(True), Fragment.parse({"t": "H - H", "m": "a b -"})
        self.assertEqual(g.link(x).labels("t"), ("H@a", "H@a", "H@b"))
        self.assertEqual(g.link(x).heard("t"), x.labels("t"))
        self.assertEqual([e[1:3] for e in g.link(x).elements("t")], [e[1:3] for e in x.elements("t")])

    def test_an_owner_is_required(self):
        g = FragmentGrammar({"t": [None, "H@a"], "m": [None, "a"]}, {}, {"c": per_slot(lambda i, o: 0)}, owners={"t": "m"})
        with self.assertRaises(ValueError):
            g.link(Fragment.parse({"t": "H", "m": "."}))

    def test_computing_arcs_when_needed_changes_nothing(self):
        big, small, rng = self.grammar(True), self.grammar(False), random.Random(3)
        for _ in range(80):
            n = rng.randint(1, 5)
            rows = {t: " ".join(rng.choice(c + ["-"] * bool(k)) for k in range(n)) for t, c in (("t", ["H"]), ("m", ["a", "b"]))}
            x = Fragment.parse(rows)
            table = big.contenders(x)
            self.assertEqual(table, small.contenders(x))
            for order in permutations(big.names):
                score = ot(big.grammar, *order)
                self.assertEqual(big.optimum(x, score), small.optimum(x, score))


class Kinyarwanda(unittest.TestCase):
    NAME, SHORT = "owned", None

    def setUp(self):
        self.analysis = models()["kinyarwanda"][self.NAME]
        self.grammar = self.analysis.grammar
        self.score = ot(self.grammar.grammar, *self.analysis.ranking)
        self.forms = evidence.load(ROOT / "evidence" / "kinyarwanda" / "forms.toml")[1]

    @staticmethod
    def links(fragment):
        return tuple((e[0].split("@")[1], e[1], e[2]) for e in fragment.elements("tone"))

    def test_every_form_matches_enumeration(self):
        self.assertEqual(self.analysis.ranking, self.grammar.names)
        wrong = set()
        for f in self.forms:
            table = graphs.kinyarwanda_table(f, short=self.SHORT)
            best, outs = self.grammar.optimum(f["fragment"], self.score)
            self.assertEqual(best, min(table), f["id"])
            self.assertEqual({self.links(y) for y in outs}, table[best], f["id"])
            if {graphs.heard([("H", a, b) for _, a, b in g], len(f["target"])) for g in table[best]} != {tuple(f["out"].split())}:
                wrong.add(f["id"])
        self.assertEqual(wrong, self.analysis.misses)

    def test_printed_graphs_are_matched_link_for_link(self):
        printed = [f for f in self.forms if "graph" in f]
        self.assertEqual(len(printed), 21)
        for f in printed:
            for y in self.grammar.optimum(f["fragment"], self.score)[1]:
                spans = [[e[1:3] for e in x.elements("tone")] for x in (y, f["graph"])]
                self.assertEqual(*spans, f["id"])

    def test_random_inputs_match_enumeration(self):
        rng = random.Random(5)
        for trial in range(100):
            rows, used, kind = {"tone": [], "syllable": [], "morph": [], "marker": []}, set(), None
            for k in range(rng.randint(1, 4 if trial % 5 == 0 else 3)):
                same = k and rng.random() < 0.3
                kind = kind if same else rng.choice(["neg", "inf", "sm", "tm", "om", "om", "root", "suf"])
                rows["morph"].append("-" if same else kind)
                rows["syllable"].append("s")
                rows["marker"].append(rng.choice([".", ".", "aga", "focus"]))
                if kind in ("neg", "tm", "root", "suf") and kind not in used and rng.random() < 0.6:
                    used.add(kind)
                    rows["tone"].append("H")
                else:
                    rows["tone"].append("-" if k and rows["tone"][-1] != "." and rng.random() < 0.2 else ".")
            form = {t: " ".join(r) for t, r in rows.items()}
            table = graphs.kinyarwanda_table(form, single=False, short=self.SHORT)
            mine = self.grammar.contenders(Fragment.parse(form))
            self.assertEqual(set(mine), graphs.winners(table))
            for p, outs in mine.items():
                self.assertEqual({self.links(y) for y in outs}, table[p])


class KinyarwandaAga(Kinyarwanda):
    NAME = SHORT = "aga"


class KinyarwandaSuffixLength(Kinyarwanda):
    NAME = SHORT = "suffix-length"


class KinyarwandaTense(Kinyarwanda):
    NAME = SHORT = "tense"


class KinyarwandaRivals(unittest.TestCase):
    """tools/rivals.py against the checker."""

    def setUp(self):
        self.forms = evidence.load(ROOT / "evidence" / "kinyarwanda" / "forms.toml")[1]

    def checked(self, verb):
        out = {}
        for name in rivals.RIVALS:
            table = graphs.kinyarwanda_table(verb, short=name)
            n = len(verb["tone"].split())
            heard = {graphs.heard([("H", a, b) for _, a, b in g], n) for g in table[min(table)]}
            out[name] = sorted(" ".join(row) for row in heard)
        return out

    def test_each_rival_only_adds_its_rule(self):
        analyses = models()["kinyarwanda"]
        for name in rivals.RIVALS:
            self.assertEqual(analyses[name].ranking[1:], analyses["owned"].ranking)

    def test_smallest_verb_that_separates_them(self):
        """Every smaller verb is checked by enumeration too, so "smallest" does not rest on the engine."""
        todo = rivals.verbs(self.forms)
        first = next(k for k, v in enumerate(todo) if len({tuple(t) for t in self.checked(v).values()}) > 1)
        self.assertEqual(todo[first]["printed"], "tu ra ki mu bon an ir a")
        for v in todo[: first + 1]:
            self.assertEqual(rivals.tones(v), self.checked(v), v["printed"])
            self.assertIn(rivals.answers(v), (None, rivals.tones(v)))
        got = self.checked(todo[first])
        self.assertEqual(got["aga"], [". . H H H . . ."])
        self.assertEqual(got["tense"], got["aga"])
        self.assertEqual(got["suffix-length"], [". . H . . . . ."])

    def test_aga_and_tense_pick_the_same_verbs(self):
        self.assertTrue(rivals.same_words(self.forms))
        todo = rivals.verbs(self.forms)
        self.assertEqual(len(todo), 200)
        for v in todo:
            picked = {n: graphs.kinyarwanda_short(v, n) for n in rivals.RIVALS}
            self.assertEqual(rivals.picks(v), picked)
            self.assertEqual(picked["aga"], picked["tense"])


class RankedCertificate(unittest.TestCase):
    """C-006. The cap-1 machine and majority rule are controls that must be rejected."""

    def test_only_the_exact_machine_passes(self):
        sys.path.insert(0, str(ROOT / "claims/C-006-tsonga-ranked"))
        self.addCleanup(sys.path.pop, 0)
        import certify

        g = _tsonga().grammar
        self.assertEqual(g.names, models()["tsonga"]["depressor"].ranking)
        for grammar, cap, exact in ((g, 1, False), (g, 2, True), (certify.majority(), 5, False)):
            maps, delta = certify.build(grammar, cap)
            size, _, _, failures = certify.check(grammar, maps, delta)
            self.assertEqual(not failures, exact)
            if exact:
                self.assertEqual((len(maps), size), (515, 915))

    def test_bemba_passes_on_legal_inputs_only(self):
        """C-007."""
        sys.path.insert(0, str(ROOT / "claims/C-007-bemba-ranked"))
        self.addCleanup(sys.path.remove, str(ROOT / "claims/C-007-bemba-ranked"))
        import certificate

        g = _bemba().grammar
        self.assertEqual(g.names, _BEMBA)  # the seven-constraint grammar, not the listed one
        legal = certificate.legal(_bemba())
        for grammar, cap, exact in ((legal, 1, False), (legal, 2, True), (g, 2, False)):
            maps, delta = certificate.build(grammar, cap)
            size, _, _, failures = certificate.check(grammar, maps, delta)
            self.assertEqual(not failures, exact)
            if exact:
                self.assertEqual((len(maps), size), (131, 150))

    def test_guarani_passes_on_restricted_inputs_only(self):
        """An input nasal must be stressed or start a domain, as in every form we have."""
        sys.path.insert(0, str(ROOT / "claims/C-007-bemba-ranked"))
        self.addCleanup(sys.path.remove, str(ROOT / "claims/C-007-bemba-ranked"))
        import certificate

        fg = _guarani(True)
        self.assertEqual(fg.grammar.names, models()["paraguayan-guarani"]["unstressed-target"].ranking)
        nasal, stress, domain = (list(fg.tiers).index(t) for t in ("nasal", "stress", "domain"))

        def allowed(a):
            if a == EDGE:
                return True
            m = [marks(p) for p in fg.decode[a]]
            return not m[nasal] or bool(m[stress]) or bool(m[domain] and m[domain][0][1])

        legal = certificate.legal(fg)
        some = SimpleNamespace(
            names=legal.names,
            inputs=legal.inputs,
            arcs=[{a: ways for a, ways in row.items() if allowed(a)} for row in legal.arcs],
        )
        for grammar, exact in ((some, True), (legal, False)):
            maps, delta = certificate.build(grammar, 2)
            *_, failures = certificate.check(grammar, maps, delta)
            self.assertEqual(not failures, exact)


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
        self.check('id = "12a"', 'id = "12a"\nlinked = "L L L L"', "different labels")

    def test_contours_need_a_declared_tier(self):
        self.check('out       = "H H H H"', 'out       = "H H/L H H"', "not a contour tier")
        self.check('read = ', 'contours = ["tune"]\nread = ', "not in [language.tiers]")
        self.check('read = ', 'contours = ["tone"]\nread = ', "MODEL ERROR")

    def test_every_language_loads(self):
        for path in sorted((ROOT / "evidence").glob("*/forms.toml")):
            evidence.load(path)

    def test_printed_graphs_are_kept(self):
        forms = {f["id"]: f for f in evidence.load(ROOT / "evidence" / "kinyarwanda" / "forms.toml")[1]}
        self.assertEqual(sum("graph" in f for f in forms.values()), 21)
        # Figure 2d: one H on three object markers, not three Hs.
        self.assertEqual(forms["5H-3"]["graph"].elements("tone"), [("H", 2, 4, False)])

    def test_a_form_that_breaks_a_model_is_unexpected(self):
        self.check('out       = "H H H H"', 'out       = "H H L H"', "UNEXPECTED")


class FiniteState(unittest.TestCase):
    def test_bade_with_weights_closes(self):
        # Weights 8, 7, ..., 1 in ranking order.
        for a in models()["western-bade"].values():
            weights = {n: len(a.ranking) - i for i, n in enumerate(a.ranking)}
            self.assertTrue(closure(a.grammar.grammar, hg(a.grammar.grammar, **weights), 5000).closed)

    def test_tsonga_with_weights_closes(self):
        a = models()["tsonga"]["depressor"]
        for weights in ((7, 6, 5, 4, 3, 2, 1), (64, 32, 16, 8, 4, 2, 1)):
            score = hg(a.grammar.grammar, **dict(zip(a.ranking, weights)))
            self.assertTrue(closure(a.grammar.grammar, score, 5000).closed)

    def test_guarani_with_weights_closes_and_fits(self):
        a = models()["paraguayan-guarani"]["unstressed-target"]
        score = hg(a.grammar.grammar, **dict(zip(a.ranking, (27, 9, 3, 1))))
        self.assertTrue(closure(a.grammar.grammar, score, 5000).closed)
        _, forms = evidence.load(GUARANI)
        for f in forms:
            if "fragment" in f:
                outs = a.grammar.optimum(f["fragment"], score)[1]
                self.assertEqual({y.labels("nasal") for y in outs}, {f["target"]}, f["id"])

    def test_tlingit_closes_with_weights_and_with_ranking(self):
        for folder in ("tlingit", "tlingit-dictionary"):
            a = models()[folder]["clash"]
            weights = {"stem": 3, "closed": 3, "clash": 3, "suffix": 1, "ident": 1}
            g = a.grammar.grammar
            score = hg(g, **{n: weights[n] for n in a.ranking})
            self.assertTrue(closure(g, score, 5000).closed)
            self.assertTrue(closure(g, ot(g, *a.ranking), 5000).closed)
            for f in evidence.load(ROOT / "evidence" / folder / "forms.toml")[1]:
                # These weights choose the same outputs as the ranking.
                won = a.grammar.contenders(f["fragment"])
                self.assertEqual(won[min(won, key=score)], won[min(won)])


if __name__ == "__main__":
    unittest.main()
