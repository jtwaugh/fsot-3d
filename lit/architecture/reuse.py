"""Count how often constraint names and statements are reused across languages in tools/templates.py.

Counts Tlingit once (skipping tlingit-dictionary, which shares STATEMENTS["tlingit"]). Normalises each language's
surface tier to "S" so that two languages stating the exact same rule on different surface tiers (e.g. tone vs
nasal) count as reusing a statement.

usage: python3 lit/architecture/reuse.py     under a second"""

import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import evidence  # noqa: E402
import templates  # noqa: E402


def surface_tiers():
    out = {}
    for folder in templates.STATEMENTS:
        if folder == "tlingit-dictionary":
            continue
        lang, _ = evidence.load(ROOT / "evidence" / folder / "forms.toml")
        out[folder] = lang["surface"]
    return out


def normalise(clause, surface):
    if isinstance(clause, tuple):
        return tuple(normalise(x, surface) for x in clause)
    if isinstance(clause, str):
        return re.sub(rf"\b{re.escape(surface)}\b", "S", clause)
    return clause


def counts():
    surfaces = surface_tiers()
    by_name = defaultdict(dict)
    seen_statements = set()
    reused_statements = []
    total = 0
    for lang, cons in templates.STATEMENTS.items():
        if lang == "tlingit-dictionary":
            continue
        surf = surfaces[lang]
        for name, clauses in cons.items():
            total += 1
            norm = tuple(normalise(c, surf) for c in clauses)
            by_name[name][lang] = norm
            if norm in seen_statements:
                reused_statements.append((lang, name, norm))
            seen_statements.add(norm)
    shared_names = {n: d for n, d in by_name.items() if len(d) > 1}
    same_everywhere = [n for n, d in shared_names.items() if len(set(d.values())) == 1]
    return {
        "languages": len(surfaces),
        "constraints": total,
        "names": len(by_name),
        "reused_statements": reused_statements,
        "shared_names": shared_names,
        "same_everywhere": same_everywhere,
    }


def main():
    c = counts()
    print(f"languages: {c['languages']}")
    print(f"constraints with a statement: {c['constraints']}")
    print(f"different names: {c['names']}")
    print(f"constraints whose statement an earlier language already had: {len(c['reused_statements'])}")
    for lang, name, _ in c["reused_statements"]:
        print(f"  reused: {lang} / {name}")
    print(f"names used in more than one language: {len(c['shared_names'])} ({', '.join(sorted(c['shared_names']))})")
    print(f"of those, names that mean the same thing everywhere: {len(c['same_everywhere'])}")
    for name, d in sorted(c["shared_names"].items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print(f"  {name}: {len(d)} languages, {len(set(d.values()))} different statements")
        for lang, st in d.items():
            print(f"    {lang}: {st}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
