import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LISTED = ("src/fsot/*.py", "tools/*.py", "tools/*.sh", "checker/*.py", "tests/*.py", "dashboard/*.*", "lit/*.md")


class Map(unittest.TestCase):
    def test_map_matches_the_files(self):
        quoted = re.findall(r"`([^`\s]+)`", (ROOT / "MAP.md").read_text(encoding="utf-8"))
        paths = {q for q in quoted if ("/" in q or re.fullmatch(r"[A-Z]+\.md", q)) and "<" not in q and "…" not in q}
        self.assertEqual([p for p in sorted(paths) if not (ROOT / p).exists()], [])
        files = {str(p.relative_to(ROOT)) for pattern in LISTED for p in ROOT.glob(pattern)}
        self.assertEqual(sorted(f for f in files - paths if not Path(f).name.startswith(".")), [])


if __name__ == "__main__":
    unittest.main()
