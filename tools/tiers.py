"""Build the 3D tier viewer: one self-contained page from evidence/ and the models.

usage: tiers.py [output file]     (default: build/tiers.html)

The page sorts forms by "tiers forced". Two forms of a language clash on a set of tiers if their input
rows on those tiers are the same and their outputs differ. A form's count is the size of the smallest
set, always with the surface tier in it, on which the form clashes with no other. It is a lower bound
that holds for the forms as coded: a form with nothing to compare it with gets 1, which says little.
This is lit/economy/drop.py asked of one form at a time.
"""

import json
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import evidence  # noqa: E402
from fsot import ot  # noqa: E402
from fsot.models import models  # noqa: E402


def forced(forms, surface, tiers):
    """{form id: (smallest sets of extra tiers, clashes on the surface tier, clashes on every tier, others alike)}

    No sets: the form clashes even with every tier. "Others alike" counts forms with the same surface input.
    """
    extra = [t for t in tiers if t != surface]
    rows = {f["id"]: {t: tuple(f[t].split()) for t in tiers} for f in forms}
    out = {}
    for f in forms:
        mine = rows[f["id"]]
        alike = [g for g in forms if g is not f and rows[g["id"]][surface] == mine[surface]]
        rivals = [g["id"] for g in alike if g["target"] != f["target"]]
        differ = {i: {t for t in extra if rows[i][t] != mine[t]} for i in rivals}
        least = []
        for size in range(len(extra) + 1):
            if least := [list(c) for c in combinations(extra, size) if all(d & set(c) for d in differ.values())]:
                break
        out[f["id"]] = (least, rivals, [i for i in rivals if not differ[i]], len(alike))
    return out


def graph(x, tier):
    """[label, first slot, last slot] per element."""
    return [[label.split("@")[0], a, b] for label, a, b, _ in x.elements(tier)]


def predicted(analyses, f, surface):
    """The surface graph of the first analysis that gets the form right with one graph, or None."""
    for a in analyses.values():
        ys = a.grammar.optimum(f["fragment"], ot(a.grammar.grammar, *a.ranking))[1]
        if evidence.attested(ys, f, surface):
            first, *rest = [graph(y, surface) for y in ys]
            if all(g == first for g in rest):
                return first
    return None


def output(analyses, f, surface):
    """(output graph, where its links come from)"""
    if "graph" in f:
        return graph(f["graph"], surface), "source"
    if (g := predicted(analyses, f, surface)) is not None:
        return g, "model"
    return [[part, k, k] for k, cell in enumerate(f["target"]) if cell for part in cell.split("/")], "labels"


def collect():
    known = models()
    languages = []
    for folder in sorted(p for p in (ROOT / "evidence").iterdir() if p.is_dir()):
        lang, forms = evidence.load(folder / "forms.toml")
        forms = [f for f in forms if "fragment" in f]
        surface = lang["surface"]
        tiers = [surface, *(t for t in lang["tiers"] if t != surface)]
        counts = forced(forms, surface, tiers)
        rows = []
        for f in forms:
            need, rivals, stuck, alike = counts[f["id"]]
            links, how = output(known.get(folder.name, {}), f, surface)
            rows.append({
                **{k: f[k] for k in ("id", "gloss", "printed", "page")},
                "n": len(f["fragment"]), "tiers": {t: graph(f["fragment"], t) for t in tiers},
                "out": links, "how": how, "need": need, "rivals": rivals, "stuck": stuck, "alike": alike,
            })
        languages.append({"key": folder.name, "name": lang["name"], "slot": lang["slot"], "tiers": tiers, "forms": rows})
    return languages


def page(data):
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    before, after = (ROOT / "dashboard" / "tiers.html").read_text(encoding="utf-8").split("/*DATA*/")
    return before + text + after


def write(out):
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(collect()), encoding="utf-8")
    print(f"{out} ({out.stat().st_size // 1024} KB)")


def main(args):
    write(Path(args[0]) if args else ROOT / "build" / "tiers.html")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
