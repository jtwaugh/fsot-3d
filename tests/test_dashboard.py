import itertools
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT)]

import dashboard  # noqa: E402


class Dashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = dashboard.collect()

    def test_page_holds_the_data(self):
        page = dashboard.page(self.data)
        for mark in ("/*STYLE*/", "/*DATA*/", "/*APP*/"):
            self.assertNotIn(mark, page)
        start = page.index('type="application/json">') + len('type="application/json">')
        inline = json.loads(page[start : page.index("</script>", start)])
        self.assertEqual(inline, json.loads(json.dumps(self.data)))

    def test_site_is_up_to_date(self):
        for name, text in dashboard.site(self.data).items():
            saved = (ROOT / "site" / name).read_text(encoding="utf-8")
            self.assertTrue(saved == text, f"site/{name} is stale: run tools/dashboard.py --site")

    def test_links_and_word_references_lead_somewhere(self):
        slug = lambda *parts: re.sub(r"[^A-Za-z0-9]+", "-", "-".join(parts)).strip("-")
        data = self.data
        words = [(lang["id"], f["id"]) for lang in data["languages"] for f in lang["forms"]]
        slugs = [f["slug"] for lang in data["languages"] for f in lang["forms"]]
        slugs += [slug("grammar", g["id"]) for g in data["grammars"]]
        slugs += [slug("rule", g["id"], c["name"]) for g in data["grammars"] for c in g["constraints"]]
        slugs += [slug("choice", c["id"]) for c in data["choices"]] + [slug("note", n["id"]) for n in data["notes"]]
        slugs += [slug("claim", c.lower()) for c in data["claims"]]
        self.assertEqual(len(slugs), len(set(slugs)))
        for choice in data["choices"]:
            for word in choice["words"]:
                self.assertIn(tuple(word.split("/")), words)
            self.assertTrue((ROOT / choice["source"]).exists(), choice["source"])
        for item in data["choices"] + data["notes"]:
            for link in re.findall(r"\]\(#([^)]+)\)", item["body"]):
                self.assertIn(link, slugs)
        for name, claim in data["claims"].items():
            self.assertTrue(claim["plain"], name)

    def test_addresses_written_in_the_page_lead_somewhere(self):
        """Sections, the Guide's steps, renamed sections, and records named outright in app.js or index.html."""
        slug = lambda *parts: re.sub(r"[^A-Za-z0-9]+", "-", "-".join(parts)).strip("-")
        app = (ROOT / "dashboard" / "app.js").read_text(encoding="utf-8")
        block = re.search(r"const SECTIONS = \[\n(.*?)\n\];", app, re.S)[1]
        sections = re.findall(r'^ +(?:\{ )?id: "([a-z]+)", name: "', block, re.M)
        self.assertEqual(
            sections, ["start", "languages", "words", "grammars", "comparisons", "claims", "literature"]
        )
        steps = re.findall(r'\["([a-z0-9-]+)", "', re.search(r"const STEPS = (\[\[.*?\]\]);", app, re.S)[1])
        self.assertEqual(len(steps), 7)
        for step in steps:
            self.assertTrue(f'stage("{step}"' in app or f'id: "at-{step}"' in app, step)
        renamed = dict(re.findall(r'(\w+): "(\w+)"', re.search(r"const RENAMED = \{(.*?)\}", app)[1]))
        self.assertEqual(renamed, {"choices": "comparisons", "sources": "literature"})
        known = {*sections, *steps, "rules"}
        known |= {f["slug"] for lang in self.data["languages"] for f in lang["forms"]}
        known |= {slug("source", x) for x in ["novelty", "background", "candidates"]}
        known |= {slug("claim", c.lower()) for c in self.data["claims"]}
        known |= {slug("grammar", g["id"]) for g in self.data["grammars"]}
        known |= {slug("choice", c["id"]) for c in self.data["choices"]}
        known |= {slug("note", n["id"]) for n in self.data["notes"]}
        page = app + (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8")
        used = re.findall(r'\bgo\("([A-Za-z0-9-]+)",|href[:=] ?"#([A-Za-z0-9-]+)"', page)
        self.assertGreater(len(used), 20)
        for address in {(a or b).split("--")[0] for a, b in used}:
            self.assertIn(address, known)
        self.assertLessEqual(set(renamed.values()), known)

    def test_every_kind_of_word_has_a_column_and_every_part_named_is_drawn(self):
        app = (ROOT / "dashboard" / "app.js").read_text(encoding="utf-8")
        kinds = set(re.findall(r'(\w+): "', re.search(r"const KINDS = \{(.*?)\};", app)[1]))
        self.assertEqual(kinds, {f["kind"] for lang in self.data["languages"] for f in lang["forms"]})
        parts = lambda name: set(re.findall(r'\bpart\("(\w+)"', app.split(f"function {name}(")[1].split("\n}\n")[0]))  # noqa: E731
        self.assertEqual(parts("wordRecord"), {"structure", "verdict", "why", "source"})
        self.assertLessEqual(set(re.findall(r'#word-[\w-]+?--([a-z]+)', app)), parts("wordRecord"))
        self.assertLessEqual({"assumes", "argument", "caveats", "proof"}, parts("claimRecord"))
        self.assertEqual(parts("grammarRecord"), {"misses", "rival", "rules", "words"})

    def test_rival_grammars_describe_the_rules_they_do_not_share(self):
        """The page shows only rules whose descriptions differ, so a rule that differs must say so."""
        pairs = 0
        for lang in self.data["languages"]:
            rivals = [g for g in self.data["grammars"] if g.get("language") == lang["id"]]
            for i, a in enumerate(rivals):
                for b in rivals[i + 1 :]:
                    pairs += 1
                    other = {c["name"]: c for c in b["constraints"]}
                    for c in a["constraints"]:
                        if c["name"] in other:
                            same = c["about"] == other[c["name"]]["about"]
                            self.assertEqual(c == other[c["name"]], same, (a["id"], b["id"], c["name"]))
        self.assertEqual(pairs, 8)

    def test_each_word_cites_the_publication_it_was_copied_from(self):
        named = {}
        for lang in self.data["languages"]:
            keys = [p["key"] for p in lang["publications"]]
            for p in lang["publications"]:
                named[p["key"]] = (p["name"], p["unit"])
            if len(keys) > 1:
                for f in lang["forms"]:
                    self.assertIn(f["id"].split("-")[0], keys)
        self.assertEqual(named["KB15"], ("Kula & Bickmore 2015, Phonology", "manuscript p."))
        self.assertTrue(named["E20"][0].startswith("Estigarribia 2020"))

    def test_only_a_claim_with_a_proof_file_is_called_reviewed(self):
        for name, claim in self.data["claims"].items():
            if claim["status"] == "reviewed":
                self.assertTrue(claim["proof"] and claim["reviews"], name)

    def test_a_claim_shows_its_whole_card_and_proof(self):
        words = lambda x: re.findall(r"\w+", x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))  # noqa: E731
        for name, claim in self.data["claims"].items():
            self.assertTrue(claim["argument"] and claim["hypotheses"] and claim["notes"], name)
            (path,) = ROOT.glob(f"claims/{name}-*")
            self.assertEqual((path / "proof.md").exists(), bool(claim["proof"]), name)
            if claim["proof"]:
                text = (path / "proof.md").read_text(encoding="utf-8").split("\n", 1)[1]
                shown = [w for kind, x in claim["proof"] for w in words(list(x.values()) if kind == "table" else x)]
                self.assertEqual(shown, words(re.sub(r"(?m)^\d+\. ", "", text)), name)

    def test_a_proof_line_the_site_cannot_draw_is_refused(self):
        self.assertEqual(dashboard.blocks("# T\n\na\n\n1. b\n2. c\n"), [("p", "a"), ("ol", ["b", "c"])])
        for bad in ("# T\na\nb", "# T\n\n- a\nb", "# T\n### a", "# T\n```"):
            with self.assertRaises(ValueError):
                dashboard.blocks(bad)

    def test_first_candidate_is_right_exactly_when_the_checker_says_so(self):
        for lang in self.data["languages"]:
            for analysis in lang["analyses"]:
                wrong = [
                    f["id"] for f in lang["forms"] if "tableaux" in f and not f["tableaux"][analysis["id"]][0]["attested"]
                ]
                self.assertEqual(wrong, analysis["misses"])

    def test_english_plurals_on_the_first_page(self):
        plural = self.data["plural"]
        marks = [{c["say"]: c["marks"] for c in w["candidates"]} for w in plural["words"]]
        hiss, consonants, buzz = set("sz"), set("bcdgkpstz"), set("bdgz")
        for word, candidates in zip(plural["words"], marks):
            stem = word["word"]
            for say, counted in candidates.items():
                ending = say.removeprefix(stem + "-")
                a, b = stem[-1], ending[0]
                self.assertEqual(
                    counted,
                    [
                        int(a in hiss and b in hiss),
                        int(b in consonants and (a in buzz) != (b in buzz)),
                        int(ending == "iz"),
                        int(ending == "s"),
                    ],
                    say,
                )
        orders = list(itertools.permutations(range(4)))
        results = [tuple(min(c, key=lambda k: [c[k][r] for r in order]) for c in marks) for order in orders]
        self.assertEqual(results[0], ("cat-s", "dog-z", "bus-iz"))
        self.assertEqual((results.count(results[0]), len(set(results))), (3, 5))
        self.assertFalse(any(r[0] == "cat-iz" and r[2] == "bus-s" for r in results))

    def test_machines_count_violations(self):
        cases = {
            ("ot_majority", "agree"): {"aabba": 2, "aaa": 0},
            ("mode_majority", "mode"): {"abab": 2, "baa": 2},
            ("rhythm", "rhythm"): {"abaab": 0, "bb": 1, "aaa": 1},
            ("thesis_ab", "no_aa"): {"AAA": 2, "ABA": 0},
            ("thesis_ab", "no_abab"): {"ABABAB": 2, "ABBA": 0},
            ("kinyarwanda", "ar"): {"LH": 1, "L.H": 1, "L#H": 1, "LMH": 0},
        }
        machines = {(g["id"], c["name"]): c.get("machine") for g in self.data["grammars"] for c in g["constraints"]}
        for key, strings in cases.items():
            for string, expected in strings.items():
                machine = machines[key]
                state, total = machine["start"], 0
                for symbol in string:
                    arc = next(a for a in machine["arcs"] if a["from"] == state and symbol in a["labels"])
                    state, total = arc["to"], total + arc["cost"]
                self.assertEqual(total, expected, (key, string))


if __name__ == "__main__":
    unittest.main()
