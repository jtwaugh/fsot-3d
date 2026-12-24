import json
import sys
import tomllib
import unittest
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import tiers  # noqa: E402


class Tiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = tiers.collect()

    def test_count_against_the_raw_files(self):
        """Group the raw rows by every set of tiers, instead of comparing forms in pairs."""
        for lang in self.data:
            raw = tomllib.loads((ROOT / "evidence" / lang["key"] / "forms.toml").read_text(encoding="utf-8"))
            forms = [f for f in raw["form"] if not f.get("needs")]
            surface, extra = raw["language"]["surface"], lang["tiers"][1:]
            clean = {f["id"]: [] for f in forms}
            for size in range(len(extra) + 1):
                for kept in combinations(extra, size):
                    outs = {}
                    key = lambda f: tuple(" ".join(f[t].split()) for t in (surface, *kept))  # noqa: E731
                    for f in forms:
                        outs.setdefault(key(f), set()).add(" ".join(f["out"].split()))
                    for f in forms:
                        if len(outs[key(f)]) == 1:
                            clean[f["id"]].append(list(kept))
            self.assertEqual({f["id"] for f in lang["forms"]}, set(clean))
            for f in lang["forms"]:
                sets = clean[f["id"]]
                self.assertEqual(f["need"], [s for s in sets if len(s) == len(sets[0])], (lang["key"], f["id"]))
                self.assertEqual(bool(f["stuck"]), not sets)

    def test_output_links_carry_the_attested_labels(self):
        for lang in self.data:
            raw = tomllib.loads((ROOT / "evidence" / lang["key"] / "forms.toml").read_text(encoding="utf-8"))
            attested = {f["id"]: f["out"].split() for f in raw["form"] if "out" in f}
            for f in lang["forms"]:
                cells = ["/".join(l for l, a, b in f["out"] if a <= k <= b) or "." for k in range(f["n"])]
                self.assertEqual(cells, attested[f["id"]], (lang["key"], f["id"]))

    def test_page_holds_the_data(self):
        page = tiers.page(self.data)
        start = page.index('type="application/json">') + len('type="application/json">')
        self.assertEqual(json.loads(page[start : page.index("</script>", start)]), self.data)


if __name__ == "__main__":
    unittest.main()
