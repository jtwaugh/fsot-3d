"""The language log is complete: no language gets a model without a finished entry."""

import re
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fsot.models import models  # noqa: E402

BEFORE = {  # entered before the log began
    "copperbelt-bemba", "fuzhou-min", "itunyoso-triqui", "kinyarwanda", "paraguayan-guarani",
    "san-martin-peras-mixtec", "taiwanese-min", "tlingit", "tlingit-dictionary", "tsonga",
    "western-bade", "xiamen-min",
}
PARTS_R1 = ["Choice", "Source", "Result", "Repairs", "Labels to rule on", "Outcome"]
PARTS = ["Choice", "Source", "Old stock", "Result", "Repairs", "Labels to rule on", "Outcome"]


def problems(text, entered, modelled):
    """What is wrong with the log, given the folders in evidence/ and those with a model."""
    found, entries = [], {}
    for i, block in enumerate(re.split(r"^## ", text, flags=re.M)[1:], 1):
        title, _, body = block.partition("\n")
        head = re.fullmatch(rf"Round {i}: .+ \(`([a-z-]+)`\)", title)
        status = re.search(r"^Status: (open|done)$", body, re.M)
        if not head or not status:
            found.append(f"'{title}': needs 'Round {i}: Name (`folder`)' and 'Status: open' or 'done'")
            continue
        chunks = re.split(r"^### ", body, flags=re.M)[1:]
        parts = [c.partition("\n")[0] for c in chunks]
        empty = [p for p, c in zip(parts, chunks) if not c.partition("\n")[2].strip()]
        expected = PARTS_R1 if i == 1 else PARTS
        if parts != expected[:len(parts)] or not parts:
            found.append(f"{title}: parts must be {expected}, in this order")
        if empty:
            found.append(f"{title}: nothing under {empty}")
        done = status[1] == "done"
        if done and parts != expected:
            found.append(f"{title}: done, but parts are missing")
        if done and not re.search(r"^\*\*(Kept|Tentative|Dropped)\.\*\*", chunks[-1], re.M):
            found.append(f"{title}: the outcome must start with **Kept.**, **Tentative.** or **Dropped.**")
        entries[head[1]] = done
    found += [f"{f}: entered without a log entry" for f in sorted(entered - BEFORE - set(entries))]
    found += [f"{f}: has a model, but its entry is still open" for f in sorted(modelled) if entries.get(f) is False]
    return found


class LanguageLog(unittest.TestCase):
    def test_the_log_is_complete(self):
        text = (ROOT / "lit/language-log.md").read_text(encoding="utf-8")
        entered = {
            p.parent.name
            for p in ROOT.glob("evidence/*/forms.toml")
            if tomllib.loads(p.read_text(encoding="utf-8")).get("language", {}).get("entry_kind", "model") != "cline"
        }
        self.assertEqual(problems(text, entered, set(models())), [])

    def test_gaps_are_noticed(self):
        choice = "## Round 1: X (`x`)\n\nStatus: open\n\n### Choice\n\nWhy.\n"
        full = choice.replace("open", "done") + "".join(f"\n### {p}\n\nText.\n" for p in PARTS_R1[1:-1])
        r2_choice = full + "\n### Outcome\n\n**Kept.** Yes.\n\n## Round 2: Y (`y`)\n\nStatus: done\n\n### Choice\n\nWhy.\n"
        r2_missing_old = r2_choice + "".join(f"\n### {p}\n\nText.\n" for p in PARTS_R1[1:-1]) + "\n### Outcome\n\n**Kept.** Yes.\n"
        r2_full = r2_choice + "".join(f"\n### {p}\n\nText.\n" for p in PARTS[1:-1]) + "\n### Outcome\n\n**Kept.** Yes.\n"
        self.assertEqual(problems(choice, {"x"}, set()), [])
        self.assertEqual(problems(full + "\n### Outcome\n\n**Kept.** Yes.\n", {"x"}, {"x"}), [])
        self.assertEqual(problems(r2_full, {"x", "y"}, {"x", "y"}), [])
        self.assertTrue(problems(r2_missing_old, {"x", "y"}, {"x", "y"}))
        for text, entered, modelled in [
            ("", {"x"}, set()),                                   # no entry
            (choice, {"x"}, {"x"}),                               # modelled, entry open
            (choice.replace("open", "done"), {"x"}, {"x"}),       # closed with parts missing
            (full + "\n### Outcome\n\nFine.\n", {"x"}, {"x"}),    # no verdict
            (full + "\n### Outcome\n", {"x"}, {"x"}),             # empty part
            (choice.replace("Choice", "Result"), {"x"}, set()),   # result before choice
            (choice.replace("Round 1", "Round 2"), {"x"}, set()), # an entry has gone
        ]:
            self.assertTrue(problems(text, entered, modelled), text)


if __name__ == "__main__":
    unittest.main()
