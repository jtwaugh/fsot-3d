"""Run every model against every form in evidence/ (SPEC 7).

usage: evidence.py [language folder ...] [-v]
Exits 1 on malformed data, or when a model's misses differ from the ones it lists.
"""

import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fsot import ot  # noqa: E402
from fsot.engine import _erc, _rankable  # noqa: E402
from fsot.fragments import Fragment, marks  # noqa: E402
from fsot.models import models  # noqa: E402

LANGUAGE = {"name", "family", "slot", "surface", "source", "read", "tiers"}
ALWAYS = {"id", "page", "gloss", "printed", "kind"}
KINDS = {"applies", "blocked", "control"}


def load(path):
    """(language table, forms). Each usable form gains "fragment" and "target". Raises ValueError.

    A form with "linked" also gains "graph", the surface tier the source draws.
    """
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    lang, forms = data.get("language", {}), data.get("form", [])
    if set(lang) - {"contours", "entry_kind"} != LANGUAGE:
        raise ValueError(
            f"[language] fields missing or unknown: {sorted((set(lang) - {'contours', 'entry_kind'}) ^ LANGUAGE)}"
        )
    if lang.get("entry_kind", "model") not in {"model", "cline"}:
        raise ValueError(f"entry_kind must be 'model' or 'cline', got {lang['entry_kind']!r}")
    tiers, surface, contours = lang["tiers"], lang["surface"], lang.get("contours", [])
    if unknown := set(contours) - set(tiers):
        raise ValueError(f"contour tiers {sorted(unknown)} are not in [language.tiers]")
    if surface not in tiers:
        raise ValueError(f"surface tier '{surface}' is not in [language.tiers]")
    if not forms:
        raise ValueError("no forms")
    seen = set()
    for f in forms:
        where = f"form {f.get('id', '?')}"
        rows = set() if f.get("needs") else set(tiers) | {"out"}
        if missing := (ALWAYS | rows) - set(f):
            raise ValueError(f"{where}: missing {sorted(missing)}")
        if extra := set(f) - ALWAYS - rows - {"needs", "note", "variation"} - (set() if f.get("needs") else {"linked"}):
            raise ValueError(f"{where}: unknown or unused fields {sorted(extra)}")
        if f["id"] in seen:
            raise ValueError(f"{where}: duplicate id")
        seen.add(f["id"])
        if f["kind"] not in KINDS:
            raise ValueError(f"{where}: kind must be one of {sorted(KINDS)}")
        if f.get("needs"):
            continue
        try:
            x = Fragment.parse({t: f[t] for t in tiers}, contours)
            on_surface = [t for t in contours if t == surface]
            Fragment.parse({surface: f["out"]}, on_surface)
            graph = Fragment.parse({surface: f["linked"]}, on_surface) if "linked" in f else None
        except ValueError as e:
            raise ValueError(f"{where}: {e}") from None
        target = tuple(None if c == "." else c for c in f["out"].split())
        if len(target) != len(x):
            raise ValueError(f"{where}: 'out' has {len(target)} slots, the input has {len(x)}")
        for t, allowed in tiers.items():
            used = x.labels(t) + (target if t == surface else ())
            if bad := {part for c in used if c for part in c.split("/")} - set(allowed):
                raise ValueError(f"{where}: labels {sorted(bad)} are not declared for {t}")
        if any(m and not m[0][1] for m in map(marks, x.slots[0])):
            raise ValueError(f"{where}: an input cannot start with an open element")
        if (target != x.labels(surface)) != (f["kind"] == "applies"):
            raise ValueError(f"{where}: kind is '{f['kind']}' but the surface tier says otherwise")
        if graph is not None:
            if graph.labels(surface) != target:
                raise ValueError(f"{where}: 'linked' and 'out' have different labels")
            f["graph"] = graph
        f["fragment"], f["target"] = x, target
    return lang, forms


def attested(fragments, form, surface):
    """True if there is an output and every tied output has the attested labels."""
    return bool(fragments) and all(y.heard(surface) == form["target"] for y in fragments)


def misses(analysis, forms, surface):
    score = ot(analysis.grammar.grammar, *analysis.ranking)
    return [f["id"] for f in forms if not attested(analysis.grammar.optimum(f["fragment"], score)[1], f, surface)]


def comparisons(analysis, forms, surface):
    """{form id: one comparison set per attested contender}. An empty list: no ranking gives that form."""
    out = {}
    for f in forms:
        table = analysis.grammar.contenders(f["fragment"])
        out[f["id"]] = [
            frozenset(_erc(p, q) for q in table if q != p) for p, ys in table.items() if attested(ys, f, surface)
        ]
    return out


def rankable(options, chosen=frozenset()):
    """Can one ranking satisfy some choice of attested contender for every form?"""
    if not _rankable(list(chosen)):
        return False
    return not options or any(rankable(options[1:], chosen | o) for o in options[0])


def conflict(table):
    """A smallest-by-deletion set of forms that no ranking fits together; [] if one ranking fits all."""
    ids = list(table)
    if rankable([table[i] for i in ids]):
        return []
    for i in list(ids):
        rest = [j for j in ids if j != i]
        if not rankable([table[j] for j in rest]):
            ids = rest
    return ids


def report(folder, analyses, verbose=False):
    """Print one language. Returns True if nothing unexpected happened."""
    try:
        lang, forms = load(folder / "forms.toml")
    except (OSError, ValueError) as e:  # TOMLDecodeError is a ValueError
        print(f"{folder.name}: BAD DATA: {e}")
        return False
    usable = [f for f in forms if "fragment" in f]
    kinds = ", ".join(f"{sum(f['kind'] == k for f in forms)} {k}" for k in ("applies", "blocked", "control"))
    print(f"{lang['name']}: {len(forms)} forms ({kinds}); {len(forms) - len(usable)} not modelled")
    for f in forms:
        if "fragment" not in f:
            print(f"  not modelled: {f['id']} needs {', '.join(f['needs'])}")
    if not analyses:
        print("  no model yet")
    ok = True
    for name, a in analyses.items():
        if a.grammar.tiers != tuple(lang["tiers"]):
            print(f"  {name}: MODEL ERROR: tiers {a.grammar.tiers} differ from the data's")
            ok = False
            continue
        if set(a.grammar.contours) != set(lang.get("contours", [])):
            print(f"  {name}: MODEL ERROR: contour tiers {a.grammar.contours} differ from the data's")
            ok = False
            continue
        missed = misses(a, usable, lang["surface"])
        clash = conflict(comparisons(a, usable, lang["surface"]))
        print(f"  {name}: {len(usable) - len(missed)}/{len(usable)} with the listed ranking")
        for i in missed if not verbose else [f["id"] for f in usable]:
            print(f"    {'miss' if i in missed else 'pass'} {i}" + (" (known)" if i in a.misses else ""))
        print("    some ranking fits every form" if not clash else f"    no ranking fits: {', '.join(clash)}")
        if set(missed) != a.misses:
            print(f"    UNEXPECTED: the model lists misses {sorted(a.misses)}, found {sorted(missed)}")
            ok = False
    return ok


def main(args):
    wanted = [a for a in args if a != "-v"]
    known = models()
    folders = sorted(p for p in (ROOT / "evidence").iterdir() if p.is_dir())
    names = {p.name for p in folders}
    if stray := (set(known) | set(wanted)) - names:
        print(f"no evidence folder for: {', '.join(sorted(stray))}")
        return 1
    results = [report(p, known.get(p.name, {}), "-v" in args) for p in folders if not wanted or p.name in wanted]
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
