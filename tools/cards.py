"""Check every claim card and print a table. Exits 1 on an error."""

import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"theorem", "exhaustive", "conjecture"}
STATUSES = {"draft", "killed", "reviewed", "checked"}
NEEDED = ("id", "title", "kind", "status", "statement", "hypotheses", "novelty", "kill_test", "kill_runs", "reviews")

errors = []
novelty = (ROOT / "lit/novelty.md").read_text()
print("| Claim | Kind | Status | Kill runs | Novelty |\n|---|---|---|---|---|")
for path in sorted(ROOT.glob("claims/*/card.toml")):
    c = tomllib.loads(path.read_text())
    name = path.parent.name
    missing = [k for k in NEEDED if k not in c]
    if missing:
        errors.append(f"{name}: missing {', '.join(missing)}")
        continue
    if not name.startswith(c["id"] + "-"):
        errors.append(f"{name}: id does not match the folder")
    if c["kind"] not in KINDS or c["status"] not in STATUSES:
        errors.append(f"{name}: unknown kind or status")
    if not (ROOT / c["kill_test"].split(",")[0]).exists():
        errors.append(f"{name}: kill_test not found")
    if c["id"] + ":" not in novelty:
        errors.append(f"{name}: no row in lit/novelty.md")
    if any("used_in" not in h for h in c["hypotheses"]):
        errors.append(f"{name}: a hypothesis does not say where it is used")
    if any("tested_to" not in r for r in c["kill_runs"]):
        errors.append(f"{name}: a kill run does not say how far it tested")
    if c["status"] in ("reviewed", "checked") and not (c["reviews"] and c["kill_runs"]):
        errors.append(f"{name}: {c['status']} needs a review and a kill run")
    print(f"| {c['id']} {c['title']} | {c['kind']} | {c['status']} | {len(c['kill_runs'])} | {c['novelty']} |")
print(*errors, sep="\n", file=sys.stderr)
sys.exit(bool(errors))
