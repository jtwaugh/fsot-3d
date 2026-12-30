"""Checks for the scripts in lit/architecture/."""

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import deposits  # noqa: E402
import evidence  # noqa: E402
import score  # noqa: E402
import templates  # noqa: E402

from fsot.models import models  # noqa: E402


def load_script(name):
    path = ROOT / "lit" / "architecture" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"arch_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ArchitectureScripts(unittest.TestCase):
    def test_mirror_keeps_price_identical(self):
        mirror = load_script("mirror")
        moved = 0
        for folder, name, constraint in templates.stated():
            grammar = models()[folder][name].grammar
            free = score.grammar_free(grammar)
            clauses = templates.statement(folder, name, constraint)
            swapped = [mirror.walk(c, grammar) for c in clauses]
            if swapped == [tuple(c) for c in clauses]:
                continue
            moved += 1
            a = templates.statement_bits(clauses, grammar, free)
            b = templates.statement_bits(swapped, grammar, free)
            self.assertAlmostEqual(a, b, places=12, msg=(folder, name, constraint))
        self.assertGreaterEqual(moved, 40)

    def test_reuse_counts_all_languages(self):
        reuse = load_script("reuse")
        c = reuse.counts()
        expected_langs = len([k for k in templates.STATEMENTS if k != "tlingit-dictionary"])
        self.assertEqual(c["languages"], expected_langs)
        expected_total = sum(len(v) for k, v in templates.STATEMENTS.items() if k != "tlingit-dictionary")
        self.assertEqual(c["constraints"], expected_total)
        self.assertEqual(c["same_everywhere"], [])

    def test_every_modelled_tier_and_constraint_has_a_deposit(self):
        all_models = models()
        for folder, anas in all_models.items():
            lang, _ = evidence.load(ROOT / "evidence" / folder / "forms.toml")
            self.assertIn(folder, deposits.TIERS)
            self.assertIn(folder, deposits.CONSTRAINTS)
            for tier in lang["tiers"]:
                self.assertIn(tier, deposits.TIERS[folder], (folder, tier))
            for ana in anas.values():
                for cname in ana.ranking:
                    self.assertIn(cname, deposits.CONSTRAINTS[folder], (folder, cname))
        self.assertGreater(len(deposits.column()), 80)

    def test_nonflat_polarity_breaks_mirror_symmetry(self):
        nonflat = load_script("nonflat")
        rows = nonflat.check_fsot_impact()
        self.assertGreaterEqual(len(rows), 4)
        for _, _, _, flat, att, mir in rows:
            self.assertLess(att, flat)
            self.assertGreater(mir, flat)
            self.assertAlmostEqual(mir - att, 1.0, places=6)

    def test_tsua_cline_loads_and_shows_unavoidable_clashes(self):
        lang, forms = evidence.load(ROOT / "evidence" / "tsua" / "forms.toml")
        self.assertEqual(lang["entry_kind"], "cline")
        self.assertEqual(len(forms), 40)
        # 'moon' and 'chest' share identical present-day input rows yet different outputs
        by_id = {f["id"]: f for f in forms}
        moon, chest = by_id["M15-T25-3"], by_id["M15-T28-10"]
        self.assertEqual((moon["tone"], moon["onset"]), (chest["tone"], chest["onset"]))
        self.assertNotEqual(moon["out"], chest["out"])

    def test_replay_exact_permutations_invariant(self):
        replay = load_script("replay")
        stats, p_m2_m5, _, total = replay.part_b_permutations()
        self.assertEqual(total, 362880)
        self.assertEqual(p_m2_m5, 0.0)
        self.assertEqual(stats["M1_nonlocal"]["median"], 2)


if __name__ == "__main__":
    unittest.main()
