"""Facts about one grammar for a critic to judge, and a packet that holds them without our own commentary.

usage: critic.py <language> <analysis>                     prints the facts
       critic.py <language> <analysis> --pack FOLDER       also writes FOLDER/packet.md, what a critic is given
       critic.py control                                   the same for a small made-up language whose grammar is right
       --say TIER=TEXT                                     describe a tier differently in the packet

The facts are about the listed forms and the words tried, and each says how many. None is a verdict. The critic's
brief and the way to run one are in .claude/skills/critique-grammar/. The packet leaves out the notes, the header of
forms.toml and the account in models.py, because a critic that reads our doubts only repeats them."""

import argparse
import multiprocessing
import os
import random
import sys
from collections import Counter
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import templates  # noqa: E402
from evidence import ROOT, comparisons, load, misses, rankable  # noqa: E402
from score import grammar_free  # noqa: E402

from fsot import ot  # noqa: E402
from fsot.engine import _erc  # noqa: E402
from fsot.fragments import EDGE, Fragment, FragmentGrammar, joins, marks  # noqa: E402
from fsot.models import Analysis, models  # noqa: E402

WORDS = 1500  # how many new words, or repeated-slot frames, to try
FEW = 12  # list the forms a constraint is needed for up to this many
SHOW = 6
FRAMES = 2100

# What each tier is, in words that do not say whether we trust it.
MEANING = {
    "copperbelt-bemba": {
        "tone": "H is a high tone and . no tone. An H that covers several moras is H - -",
        "syllable": "each syllable",
        "word": "each word",
        "phrase": "each phonological phrase",
        "iphrase": "each intonational phrase",
        "vowel": "v on the first mora of a word that starts with a vowel",
        "last": "one element over the last word of the utterance",
        "noun": "one element over each noun that is not built from a verb",
    },
    "paraguayan-guarani": {
        "nasal": "N is a nasal vowel and . an oral one. In the input, only a root's stressed nasal vowel and the last "
        "nasal vowel of a suffix are N",
        "onset": "M on a syllable that starts with m, n, ŋ or mb, nd, ng",
        "stress": "S on each syllable with lexical stress. Every root has one, and so do some suffixes",
        "domain": "starts at each word, prefixes included, and at each suffix",
    },
    "control": {"tone": "H is a high tone and . no tone", "onset": "D on a syllable with a voiced onset"},
}


def share(job, tasks):
    """[job(task)] in several processes. They are forked because constraints are closures and cannot be pickled."""
    global _job
    _job = job
    workers = min(6, os.cpu_count() or 1, len(tasks))
    if workers < 2 or "fork" not in multiprocessing.get_all_start_methods():
        return [job(t) for t in tasks]
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        return pool.map(_run, tasks, chunksize=1)


def _run(task):
    return _job(task)

# Constraints that tools/templates.py has no statement for. They count more than a window of slots can.
PLAIN = {
    ("copperbelt-bemba", "bounded"): "charge an H that goes too far past its input slots within its word. Its reach is the "
    "next mora, then on up to and including the first mora of the following syllable. The first mora of any word is always "
    "in reach. Charged once for each stretch after an input H that goes past its reach, but the stretch after the last "
    "input H of a word is free if that word ends its phrase. No template states this one",
}


# --- facts -------------------------------------------------------------------


def without(analysis, name):
    """The same analysis with one constraint left out."""
    g = analysis.grammar
    rest = {n: c for n, c in g.constraints.items() if n != name}
    outputs = [g.decode[o] for _, o in g.grammar.pairs if o != EDGE]
    free = {t: list(dict.fromkeys(l for o in outputs for l in ([m[0] for m in marks(o[g.tiers.index(t)])] or [None])))
            for t in grammar_free(g)}
    smaller = FragmentGrammar(g.labels, free, rest, g.contours, g.owners, g.whole)
    return Analysis(analysis.about, smaller, tuple(n for n in analysis.ranking if n != name))


def needed(analysis, forms, surface):
    """{constraint: (forms newly missed when it is dropped, does another order of the rest fit every form?)}"""
    before = set(misses(analysis, forms, surface))

    def drop(name):
        a = without(analysis, name)
        lost = [i for i in misses(a, forms, surface) if i not in before]
        return lost, rankable(list(comparisons(a, forms, surface).values()))

    return dict(zip(analysis.ranking, share(drop, analysis.ranking)))


def outcomes(grammar, fragment, surface):
    """{what is heard: [the comparisons that make it win, one set per profile]}, over every ranking."""
    table, out = grammar.contenders(fragment), {}
    for p, ys in table.items():
        ercs = frozenset(_erc(p, q) for q in table if q != p)
        for heard in {y.heard(surface) for y in ys}:
            out.setdefault(heard, []).append(ercs)
    return out


def idle(analysis, forms, surface):
    """Forms that every ranking of these constraints gets right, so that fitting them shows nothing."""
    return [f["id"] for f in forms
            if set(outcomes(analysis.grammar, f["fragment"], surface)) == {f["target"]}]


def new_words(grammar, forms, limit=WORDS, seen=True):
    """(words not in the data, longest length covered in full). Shortest first. Each slot, each pair of neighbours,
    each first and each last slot occurs in some form. seen=False: only the slots occur, and any two that can be neighbours
    are, so some of these words may not be possible ones."""
    data = {f["fragment"].slots for f in forms}
    first, last = {w[0] for w in data}, {w[-1] for w in data}
    after = {}
    for w in data:
        for x, y in zip(w, w[1:]):
            after.setdefault(x, set()).add(y)
    if not seen:
        every, empty = {s for w in data for s in w}, (None,) * len(grammar.tiers)
        after = {x: {y for y in every if joins(x, y)} for x in every}
        first, last = {y for y in every if joins(empty, y)}, every
    order = {s: k for k, s in enumerate(grammar.code)}
    out, layer, full = [], [(x,) for x in sorted(first, key=order.get)], 0
    while layer and len(layer) < 50 * limit:
        found = [w for w in layer if w[-1] in last and w not in data]
        if len(out) + len(found) > limit:
            return out + found[: limit - len(out)], full
        out, full = out + found, full + 1
        layer = [(*w, y) for w in layer for y in sorted(after.get(w[-1], ()), key=order.get)]
    return out, full


def undecided(analysis, forms, surface, limit=WORDS, seen=True):
    """(new words on which rankings that fit every form disagree, words tried, length covered in full).
    A word comes with {what is heard}."""
    g = analysis.grammar
    fixed = set()
    options = []
    for o in comparisons(analysis, forms, surface).values():
        if len(o) == 1:
            fixed |= o[0]
        else:
            options.append(o)
    fixed = frozenset(fixed)
    if not rankable(options, fixed):
        return None, 0, 0
    words, full = new_words(g, forms, limit, seen)
    out = []
    for w in words:
        x = Fragment(g.tiers, w, g.contours)
        found = outcomes(g, x, surface)
        if len(found) > 1:
            left = {h for h, sets in found.items() if any(rankable(options, fixed | s) for s in sets)}
            if len(left) > 1:
                out.append((x, left))
    return out, len(words), full


def frames(grammar, forms, limit=FRAMES):
    """([(u, v, w)], how many there are). Slots built from cells that occur in the data, though maybe not together.
    A random but fixed sample if there are more than limit."""
    seen = {s for f in forms for s in f["fragment"].slots}
    cells = [sorted({s[k] for s in seen}, key=repr) for k in range(len(grammar.tiers))]
    slots = [s for s in product(*cells) if s in grammar.code]
    if len(slots) > 40:  # too many to combine freely: keep to whole slots that occur
        slots = sorted(seen, key=repr)
    empty = (None,) * len(grammar.tiers)
    found = [(u, v, w) for u in slots if joins(empty, u) for v in slots if joins(u, v) and joins(v, v)
             for w in slots if joins(v, w)]
    total = len(found)
    return (random.Random(0).sample(found, limit) if total > limit else found), total


def counting(analysis, forms, surface, limit=FRAMES):
    """(frames, tried, total). Frames u v...v w where a label that u or w has in the input is kept with some number
    of v's and lost with another, from 1 to 5: the outcome depends on how many slots stand between."""
    g, score = analysis.grammar, ot(analysis.grammar.grammar, *analysis.ranking)
    k = g.tiers.index(surface)
    tried, total = frames(g, forms, limit)

    def flips(some):
        out = []
        for u, v, w in some:
            ends = [e for e, s in ((0, u), (-1, w)) if s[k]]
            kept = []
            for n in range(1, 6) if ends else ():
                x = Fragment(g.tiers, (u, *(v,) * n, w), g.contours)
                heard = {y.heard(surface) for y in g.optimum(x, score)[1]}
                kept.append(tuple(frozenset(h[e] == x.heard(surface)[e] for h in heard) for e in ends))
            if len(set(kept)) > 1:
                out.append((Fragment(g.tiers, (u, v, w), g.contours), kept))
        return out

    parts = share(flips, [tried[i : i + 100] for i in range(0, len(tried), 100)])
    return [hit for part in parts for hit in part], len(tried), total


def ties(analysis, forms, surface):
    """Listed forms for which the ranking leaves more than one thing to be heard."""
    score = ot(analysis.grammar.grammar, *analysis.ranking)
    return [f["id"] for f in forms
            if len({y.heard(surface) for y in analysis.grammar.optimum(f["fragment"], score)[1]}) > 1]


# --- text --------------------------------------------------------------------


def row(labels):
    return " ".join(c or "." for c in labels)


def block(fragment):
    return "```\n" + str(fragment) + "\n```"


def facts(analysis, forms, surface):
    """Markdown lines."""
    n, out = len(forms), []
    say = out.append
    missed = misses(analysis, forms, surface)
    say(f"- The ranking gets {n - len(missed)} of {n} forms. Misses: {', '.join(missed) or 'none'}.")
    if tied := ties(analysis, forms, surface):
        say(f"- It leaves a tie between different pronunciations for {', '.join(tied)}.")
    kinds = Counter(f["kind"] for f in forms)
    say("- Kinds of form: " + ", ".join(f"{kinds[k]} {k}" for k in ("applies", "blocked", "control"))
        + ". \"Applies\": the form changes. \"Blocked\": it could change and does not. \"Control\": it has no trigger."
        + (" **No form is marked blocked.**" if not kinds["blocked"] else ""))
    say(f"- The {n} forms have {len({f['fragment'] for f in forms})} different inputs.")
    free = idle(analysis, forms, surface)
    say(f"- {len(free)} of {n} forms come out right under every ranking of these constraints"
        + (f": {', '.join(free)}." if 0 < len(free) <= FEW else "."))
    say("\n**What each constraint is needed for.** Forms newly wrong, or newly tied with a wrong output, when it is dropped and the order kept, and "
        "whether another order of the remaining constraints still gets every form.\n")
    say("| Constraint | Forms it is needed for | Do the others suffice in another order? |\n|---|---|---|")
    for name, (lost, fits) in needed(analysis, forms, surface).items():
        listed = f": {', '.join(lost)}" if 0 < len(lost) <= FEW else ""
        say(f"| `{name}` | {len(lost)}{listed} | {'yes' if fits else 'no'} |")
    say("\n**What other rankings of the same constraints give**, for the shortest inputs with a choice:\n")
    shortest = sorted({f["fragment"]: f for f in forms}.values(), key=lambda f: len(f["fragment"]))
    shown = 0
    for f in shortest:
        found = outcomes(analysis.grammar, f["fragment"], surface)
        if len(found) > 2 and shown < SHOW:
            shown += 1
            others = sorted(row(h) for h in found if h != f["target"])
            say(f"- {f['id']} `{row(f['fragment'].heard(surface))}`: attested `{row(f['target'])}`; also possible "
                + ", ".join(f"`{h}`" for h in others[:SHOW]) + (f" and {len(others) - SHOW} more" if len(others) > SHOW else ""))
    words, tried, full = undecided(analysis, forms, surface)
    if words is None:
        say("\nNo ranking fits every form, so there is no set of fitting rankings to compare on new words.")
    else:
        say(f"\n**New words the data leave undecided.** {tried} words were built from slots and neighbours that occur "
            f"in the forms, all of them up to {full} slots. Rankings that fit every form disagree on {len(words)}.")
        for x, left in words[:SHOW]:
            say(f"\n{block(x)}\n" + " or ".join(f"`{row(h)}`" for h in sorted(left, key=row)))
        loose, tried, full = undecided(analysis, forms, surface, seen=False)
        pairs = {(x, y) for f in forms for x, y in zip(f["fragment"].slots, f["fragment"].slots[1:])}
        loose = [(x, left) for x, left in loose if not set(zip(x.slots, x.slots[1:])) <= pairs]
        say(f"\nThe same with neighbours that never occur together in the forms, so that some may not be possible words: "
            f"{tried} words, all of them up to {full} slots. Fitting rankings disagree on {len(loose)} that hold such a pair.")
        for x, left in loose[:SHOW]:
            say(f"\n{block(x)}\n" + " or ".join(f"`{row(h)}`" for h in sorted(left, key=row)))
    found, tried, total = counting(analysis, forms, surface)
    seen = {s for f in forms for s in f["fragment"].slots}
    say(f"\n**Counting.** {tried} of {total} frames u v w were tried with one to five copies of the middle slot. The "
        f"slots need not occur next to each other in the data, so a frame may not be a possible word. In "
        f"{len(found)}, whether an input {surface} label at an end survives depends on how many copies there are.")
    found.sort(key=lambda hit: sum(s not in seen for s in hit[0].slots))
    for x, kept in found[:SHOW]:
        story = "; ".join(f"{i}: " + "/".join("tie" if len(e) > 1 else "kept" if True in e else "lost" for e in k)
                          for i, k in enumerate(kept, 1))
        strange = sum(s not in seen for s in x.slots)
        say(f"\n{block(x)}\n{story}. " + ("Each slot occurs in the data." if not strange else
                                          f"{strange} of its slots do not occur in the data."))
    return out


TEMPLATE_HELP = (templates.__doc__ or "").split("A statement is", 1)[1].split("Price.")[0]


def clause(c):
    return " ".join(clause(x) if isinstance(x, tuple) else f"[{x}]" if " " in str(x) else str(x) for x in c)


def packet(language, name, analysis, lang, forms, statements, meaning):
    usable = [f for f in forms if "fragment" in f]
    surface, tiers = lang["surface"], list(lang["tiers"])
    if absent := [t for t in tiers if t not in meaning]:
        raise ValueError(f"{language}: say what these tiers are in MEANING first: {', '.join(absent)}")
    out = [f"# {lang['name']}: a grammar to judge", "",
           f"Source: {lang['source']}", "", f"Pages read: {lang['read']}", "",
           f"A slot is a {lang['slot']}. The grammar predicts the `{surface}` row; the other rows are given.", "",
           "## Rows", ""]
    out += [f"- `{t}`: {meaning[t]}" for t in tiers]
    out += ["", "`-` continues the element before it, and `.` is an empty slot.", "", "## Grammar", "",
            f"Ranked, highest first: {' > '.join(f'`{c}`' for c in analysis.ranking)}. The order is strict.", ""]
    out += [f"- `{c}`: " + (PLAIN[language, c] if statements[c] is None else "; ".join(clause(x) for x in statements[c]))
            for c in analysis.ranking]
    out += ["", "How to read a constraint: a statement is" + TEMPLATE_HELP.rstrip(), "", "## Facts from a script", ""]
    out += facts(analysis, usable, surface)
    out += ["", "## Forms", ""]
    for f in forms:
        out += [f"### {f['id']} ({f['kind']}, p. {f['page']})", "", f"{f['gloss']}: {f['printed']}", ""]
        if "fragment" in f:
            wide = max(map(len, [*tiers, "out"]))
            out += ["```", *(f"{t.ljust(wide)}  {f[t]}" for t in tiers), f"{'out'.ljust(wide)}  {f['out']}", "```", ""]
        else:
            out += ["Left out of the test. Needs: " + ", ".join(f["needs"]), ""]
    return "\n".join(out)


# --- a grammar that is right --------------------------------------------------

CONTROL = {
    "anchor": [("no", "out.tone+ & !in.tone+")],
    "keep": [("no", "in.tone & !out.tone")],
    "no_H_on_voiced": [("no", "out.tone & onset")],
    "spread": [("after", "out.tone", "!out.tone")],
    "ident": [("no", "!tone~")],
}


def control():
    """(language, forms, analysis). H spreads right to the end of the word and stops before a voiced onset. The forms
    are every word of one to three syllables and some longer ones, made by that rule and not by the grammar."""
    from fsot.fragments import Machine, per_slot

    def spread(after, x):
        return after or x["tone"] is not None, int(after and x["tone"] is None)

    def toned(x):
        return x["tone"] is not None

    def begins(x):
        return toned(x) and x["tone"][1]

    grammar = FragmentGrammar({"tone": [None, "H"], "onset": [None, "D"]}, {"tone": [None, "H"]}, {
        "anchor": per_slot(lambda i, o: int(begins(o) and not begins(i))),
        "keep": per_slot(lambda i, o: int(toned(i) and not toned(o))),
        "no_H_on_voiced": per_slot(lambda i, o: int(toned(o) and o["onset"] is not None)),
        "spread": Machine(False, spread),
        "ident": per_slot(lambda i, o: int(toned(i) != toned(o))),
    })
    words = [w for n in (1, 2, 3) for w in product(product(".H", ".D"), repeat=n)]
    words += random.Random(1).sample(list(product(product(".H", ".D"), repeat=4)), 12)
    words += random.Random(2).sample(list(product(product(".H", ".D"), repeat=6)), 8)
    forms = []
    for k, w in enumerate(words, 1):
        tone, out, on = [t for t, _ in w], [], False
        for t, d in w:
            on = t == "H" or (on and d == ".")
            out.append("H" if on else ".")

        def spell(row):
            return "".join(("d" if d == "D" else "t") + ("á" if t == "H" else "a") for t, (_, d) in zip(row, w))

        blocked = any(a == "H" and t == "." and d == "D" for a, (t, d) in zip(out, w[1:]))
        kind = "applies" if out != tone else "blocked" if blocked else "control"
        f = {"id": f"X{k}", "page": "-", "gloss": f"word {k}", "printed": f"/{spell(tone)}/ -> {spell(out)}", "kind": kind,
             "tone": " ".join(tone), "onset": " ".join(d for _, d in w), "out": " ".join(out)}
        f["fragment"] = Fragment.parse({"tone": f["tone"], "onset": f["onset"]})
        f["target"] = tuple(None if c == "." else c for c in out)
        forms.append(f)
    lang = {"name": "Language X", "slot": "syllable", "surface": "tone", "tiers": {"tone": ["H"], "onset": ["D"]},
            "source": "constructed data, no publication", "read": "not applicable"}
    return lang, forms, Analysis("", grammar, tuple(CONTROL))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("language")
    p.add_argument("analysis", nargs="?")
    p.add_argument("--pack", type=Path)
    p.add_argument("--say", action="append", default=[], metavar="TIER=TEXT")
    a = p.parse_args()
    if a.language == "control":
        lang, forms, analysis = control()
        statements = CONTROL
    else:
        known = models().get(a.language) if a.language in models() else p.error(f"no model for {a.language}")
        if a.analysis not in known:
            p.error(f"{a.language} has: {', '.join(known)}")
        analysis = known[a.analysis]
        lang, forms = load(ROOT / "evidence" / a.language / "forms.toml")
        statements = {c: templates.statement(a.language, a.analysis, c) for c in analysis.ranking}
    if not a.pack:
        print("\n".join(facts(analysis, [f for f in forms if "fragment" in f], lang["surface"])))
        return
    meaning = MEANING.get(a.language, {}) | dict(s.split("=", 1) for s in a.say)
    text = packet(a.language, a.analysis, analysis, lang, forms, statements, meaning)
    a.pack.mkdir(parents=True, exist_ok=True)
    (a.pack / "packet.md").write_text(text + "\n", encoding="utf-8")
    print(f"wrote {a.pack / 'packet.md'}")


if __name__ == "__main__":
    main()
