"""Which tiers do the forms force? Drop tiers from the input and look for clashes.

    python3 lit/economy/drop.py [language folder ...] [-v]

Two forms clash if their remaining input rows are the same and their outputs differ. A grammar that sees
only those rows and gives one output per input must miss one of them, whatever its constraints. "Must
miss" is the fewest forms any such grammar misses. The surface tier is always kept.

A clash is a proof about the forms as coded. No clash is weak evidence: "compared" counts the forms that
share their remaining rows with another form, and only those could have clashed. -v lists the clashes."""

import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("src", "tools")]

import evidence  # noqa: E402


def groups(forms, tiers):
    """{input rows on these tiers: {output: form ids}}"""
    out = defaultdict(lambda: defaultdict(list))
    for f in forms:
        out[tuple(tuple(f[t].split()) for t in tiers)][f["target"]].append(f["id"])
    return out


def must_miss(table):
    return sum(sum(map(len, outs.values())) - max(map(len, outs.values())) for outs in table.values())


def by_pairs(forms, tiers):
    """must_miss again, another way: compare the forms two at a time, then keep the largest set without a clash."""
    same = lambda f, g: all(f[t].split() == g[t].split() for t in tiers)  # noqa: E731
    kept = 0
    todo = list(forms)
    while todo:
        alike = [g for g in todo if same(todo[0], g)]
        todo = [g for g in todo if g not in alike]
        kept += max(sum(g["out"].split() == h["out"].split() for h in alike) for g in alike)
    return len(forms) - kept


def measure(folder):
    """The counts for one language: words any grammar must miss, for the surface tier with every set of other tiers."""
    lang, forms = evidence.load(folder / "forms.toml")
    forms = [f for f in forms if "fragment" in f]
    surface = lang["surface"]
    others = [t for t in lang["tiers"] if t != surface]
    kept = [(surface, *c) for r in range(len(others) + 1) for c in combinations(others, r)]
    tables = {k: groups(forms, k) for k in kept}
    miss = {k: must_miss(t) for k, t in tables.items()}
    for k in kept:
        assert miss[k] == by_pairs(forms, k), (folder.name, k)
    floor = miss[kept[-1]]
    enough = [k for k in kept if miss[k] == floor]
    least = [k for k in enough if not any(set(j) < set(k) for j in enough)]
    forced = [t for t in others if miss[tuple(x for x in kept[-1] if x != t)] > floor]
    return {"name": lang["name"], "forms": len(forms), "kept": kept, "tables": tables, "miss": miss, "floor": floor,
            "least": least, "forced": forced}  # fmt: skip


def report(folder, verbose):
    m = measure(folder)
    kept, tables, miss, floor, least, forced = (m[k] for k in ("kept", "tables", "miss", "floor", "least", "forced"))
    print(f"{m['name']}: {m['forms']} forms")
    for k in kept:
        sizes = Counter({rows: sum(map(len, outs.values())) for rows, outs in tables[k].items()})
        compared = sum(n for n in sizes.values() if n > 1)
        print(f"  {' + '.join(k)}: must miss {miss[k]}; {compared} compared")
        if verbose:
            for outs in tables[k].values():
                if len(outs) > 1:
                    print("    " + " | ".join(f"{' '.join(c or '.' for c in o)}: {', '.join(i)}" for o, i in outs.items()))
    print(f"  extra tier needed: {'yes' if miss[kept[0]] > floor else 'not shown'}; "
          f"forced one by one: {', '.join(forced) or 'none'}; "
          f"smallest sets that do as well as all tiers: {'; '.join(' + '.join(k) for k in least)}")  # fmt: skip


def main(args):
    wanted = [a for a in args if a != "-v"]
    for folder in sorted(p for p in (ROOT / "evidence").iterdir() if p.is_dir()):
        if not wanted or folder.name in wanted:
            report(folder, "-v" in args)


if __name__ == "__main__":
    main(sys.argv[1:])
