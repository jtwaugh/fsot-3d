"""Look for a verb that separates rival rules which fit all our forms equally well.

usage: rivals.py [--wide]
Builds Kinyarwanda verbs, smallest first, runs each rival on them, and prints for every two rivals the
smallest verb they give different tones to, or that there is none up to the size reached.

The verbs are built from the parts of our forms: a prefix, 0-3 object markers of one mora, a radical of
one or two moras, 0-4 suffixes of one mora, and the ending. By default a prefix keeps the ending and the
input Hs it has in our forms ("known tenses"). --wide also gives every prefix every ending and every
choice of Hs on radical and suffix ("any combination"), which the language may not have.

A verb found here is a question for a speaker, not a form of the language: nobody has said it is one.
"No verb" is a result about the verbs built, and proves nothing about longer ones.
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, groupby, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from evidence import ROOT, load  # noqa: E402
from fsot import ot  # noqa: E402
from fsot.fragments import Fragment  # noqa: E402
from fsot.models import models  # noqa: E402

LANGUAGE, BASE = "kinyarwanda", "owned"  # Each rival is BASE with one more rule.
RIVALS = ("aga", "suffix-length", "tense")
MARKERS = ([], ["ki"], ["ki", "mu"], ["ki", "ha", "mu"])
EXTENSIONS = 4
ENDINGS = ("a", "aga", "e")
TIERS = ("tone", "syllable", "morph", "marker")


def frames(forms):
    """{(prefix words, prefix rows, H on the radical?, H on the suffix?, ending): {radical length: radical}}"""
    out = {}
    for f in forms:
        rows = {t: f[t].split() for t in TIERS}
        root = rows["morph"].index("root")
        end = next(k for k in range(root + 1, len(rows["morph"])) if rows["morph"][k] == "suf")
        size = next((k for k in range(root) if rows["morph"][k] == "om"), root)
        if f["printed"].endswith("báaga"):
            continue  # Its radical and ending are printed as one. Other infinitives have the same rows.
        words, kinds = f["printed"].split(), [m for m in rows["morph"] if m != "-"]
        prefix = tuple(words[: sum(k not in ("om", "root", "suf") for k in kinds)])
        # The printed accents are the output. A built verb is written without them.
        key = (
            tuple(plain(w) for w in prefix),
            tuple(tuple(rows[t][:size]) for t in TIERS),
            rows["tone"][root] == "H",
            rows["tone"][end] == "H",
            plain(words[-1]),
        )
        out.setdefault(key, {}).setdefault(end - root, plain(words[kinds.index("root")]))
    return out


def plain(word):
    return word.translate(str.maketrans("áéíóú", "aeiou"))


def verb(frame, radical, long, markers, extensions):
    """A form as in forms.toml, without "out"."""
    prefix, rows, root_h, suffix_h, ending = frame
    tone, syllable, morph, marker = (list(r) for r in rows)
    vowel = "e" if set(radical) & set("eo") else "i"  # The vowel of -ir/-er agrees with the one before.
    added = [f"{vowel}r"] if extensions == 1 else ["an"] * (extensions - 1) + ["ir"] * (extensions > 0)
    tail = extensions + (2 if ending == "aga" else 1)
    tone += ["."] * len(markers) + ["H" if root_h else "."] + ["."] * long + ["H" if suffix_h else "."] + ["."] * (tail - 1)
    syllable += ["s"] * len(markers) + ["s"] + ["-"] * long + ["s"] * tail
    morph += ["om"] * len(markers) + ["root"] + ["-"] * long + ["suf"] * tail
    marker += ["."] * (len(markers) + 1 + long + extensions) + (["aga", "-"] if ending == "aga" else ["."])
    printed = " ".join([*prefix, *markers, radical, *added, ending])
    return {"printed": printed} | {t: " ".join(r) for t, r in zip(TIERS, (tone, syllable, morph, marker))}


def verbs(forms, wide=False):
    """Every verb in the stated bounds with an H on its radical, smallest first (fewest moras, then
    fewest object markers). The others are left out because
    no rival can matter there: "one_each" keeps an H off a radical that has none, so each rival is satisfied
    by every output that could win, and the constraints below it are the same."""
    known = frames(forms)
    if wide:
        prefixes = {k[:2] for k in known}
        frames_ = {(*p, *hs, e): known.get((*p, *hs, e), {}) for p, *hs, e in product(prefixes, (False, True), (False, True), ENDINGS)}
    else:
        frames_ = known
    out = {}
    for frame, radicals in frames_.items():
        if not frame[2]:
            continue
        for long, markers, extensions in product((0, 1), MARKERS, range(EXTENSIONS + 1)):
            radical = radicals.get(1 + long) or {False: ("rim", "geend"), True: ("bon", "teek")}[frame[2]][long]
            v = verb(frame, radical, long, markers, extensions)
            out.setdefault(tuple(v[t] for t in TIERS), v)
    return sorted(out.values(), key=lambda v: (moras(v), v["morph"].split().count("om"), v["printed"], v["tone"]))


def same_words(forms):
    """Does "aga" pick the same words as "tense" among all verbs in known tenses with an H on the radical?
    Then the two put the same marks on every output of such a verb, however long it is, and always tie."""
    return all((ending == "aga") == ("focus" in rows[3]) for _, rows, high, _, ending in frames(forms) if high)


def moras(v):
    return len(v["tone"].split())


def picks(v):
    """{rival: does it keep the radical's H of this verb to one mora?}"""
    marker = v["marker"].split()
    return {"aga": "aga" in marker, "suffix-length": v["morph"].split().count("suf") >= 3, "tense": "focus" in marker}


def tones(v, names=RIVALS):
    """{rival: the tones it gives, one string for each tied output}"""
    out, x = {}, Fragment.parse({t: v[t] for t in TIERS})
    for name in names:
        a = models()[LANGUAGE][name]
        ys = a.grammar.optimum(x, ot(a.grammar.grammar, *a.ranking))[1]
        out[name] = sorted({" ".join(t or "." for t in y.heard("tone")) for y in ys})
    return out


def answers(v):
    """tones(v) with less work. Rivals that both pick a verb, or both leave it, put the same marks on its
    outputs, so one of them speaks for the others."""
    p = picks(v)
    speaker = {n: next(m for m in RIVALS if p[m] == p[n]) for n in RIVALS}
    if len(set(speaker.values())) == 1:
        return None
    found = tones(v, sorted(set(speaker.values())))
    return {n: found[speaker[n]] for n in RIVALS}


def compare(forms, wide=False, jobs=4):
    """{"tried", "largest", "pairs": [{"rivals", "verb": the smallest that separates them or None, "of": how many}]}"""
    todo = verbs(forms, wide)
    with ProcessPoolExecutor(jobs) as pool:
        results = list(pool.map(answers, todo, chunksize=10))
    pairs = []
    for a, b in combinations(RIVALS, 2):
        apart = [(v, r) for v, r in zip(todo, results) if r and r[a] != r[b]]
        first = apart[0][0] | {"tones": apart[0][1], "moras": moras(apart[0][0])} if apart else None
        pairs.append({"rivals": [a, b], "verb": first, "of": len(apart)})
    return {"tried": len(todo), "largest": moras(todo[-1]), "pairs": pairs}


def undecided(forms):
    """What the page says about the words that every rival gets right and BASE does not."""
    never = [["aga", "tense"]] if same_words(forms) else []
    return {"base": BASE, "rivals": RIVALS, "words": sorted(models()[LANGUAGE][BASE].misses), "never": never} | compare(forms)


def main(args):
    forms = load(ROOT / "evidence" / LANGUAGE / "forms.toml")[1]
    if same_words(forms):
        print("In known tenses, aga and tense pick the same verbs at any length, so no such verb separates them.")
    for wide in (False, True) if "--wide" in args else (False,):
        r = compare(forms, wide)
        print(f"{'any combination' if wide else 'known tenses'}: {r['tried']} verbs, up to {r['largest']} moras")
        for p in r["pairs"]:
            print(f"  {' / '.join(p['rivals'])}: " + ("no verb separates them" if not p["verb"] else f"{p['of']} verbs separate them"))
            if v := p["verb"]:
                print(f"    {v['printed']}  ({v['moras']} moras, input {v['tone']})")
                for same, names in groupby(sorted(RIVALS, key=lambda n: v["tones"][n]), key=lambda n: v["tones"][n]):
                    print(f"      {' or '.join(same)}  {', '.join(names)}")


if __name__ == "__main__":
    main(sys.argv[1:])
