"""Which labels we made up, and what each costs. Used by score.py.

A label is free if the source gives it, or if a general rule gives it without naming any word, stem or morpheme:
"starts with a vowel" is free. Any other label is a list, whatever we call it, and pays for saying which items are
on it: log2(n + 1) + log2 C(n, k) for k of the n different items of its kind in the forms. That is the code
score.py uses to say which forms a grammar misses, so an exception costs the same kind of bits in either place.

An item is a word, stem or morpheme as the source prints it, less accents and hyphens. The same spelling with
and without the label counts as two items. A label is paid for once, by every grammar that uses it.

The rule was written on 2026-12-29 before any price was run with it. The price of the Bemba noun label by a
similar count, and so its effect, was already known. Every tier of every language needs a line in GIVEN or MADE,
and price() raises an error without one."""

import re
import unicodedata
from dataclasses import dataclass
from functools import cache
from math import comb, log2

import evidence

# {language: {tier or tier:label: why it is free}}
GIVEN = {
    "western-bade": {
        "tone": "printed", "laryngeal": "class of the printed onset", "phrase": "phrasing the source describes"},
    "itunyoso-triqui": {"tone": "printed", "syllable": "distance from the end of the word"},
    "tsonga": {"tone": "printed", "laryngeal": "class of the printed onset, from the source's inventory"},
    "fuzhou-min": {"tone": "printed", "vowel": "printed", "word": "printed"},
    "copperbelt-bemba": {
        "tone": "printed", "syllable": "printed", "word": "printed", "phrase": "phrasing the source describes",
        "iphrase": "phrasing the source describes", "vowel": "the word is printed with a vowel first",
        "last": "the last word of the utterance"},
    "paraguayan-guarani": {
        "nasal": "printed", "onset": "class of the printed onset", "stress": "roots and suffixes the source stresses",
        "domain": "words and suffixes the source divides"},
    "uyghur": {
        "back": "printed", "open": "the vowel the source writes /A/", "dorsal": "class of a printed consonant"},
    "tlingit": {
        "tone": "printed", "morph:o": "a suffix printed with a vowel last",
        "morph:c": "a suffix printed with a consonant last"},
    "kinyarwanda": {"tone": "the source's tables", "syllable": "printed", "morph": "the source's divisions"},
}  # fmt: skip
GIVEN["tlingit-dictionary"] = GIVEN["tlingit"]


def plain(text):
    """Without acute and grave accents, hyphens and plus signs."""
    text = "".join(c for c in unicodedata.normalize("NFD", text) if c not in "\u0300\u0301")
    return re.sub(r"[-+\s]", "", text)


def cells(form, tier):
    return form[tier].split()


def bemba_words(form):
    """[(word, its noun label or None)]"""
    words = []
    for w in form["printed"].split("->")[0].strip(" /").split():
        if w.startswith("+"):  # a melodic H, not a word
            continue
        if w == "kó":  # in the verb's word, as in the evidence file
            words[-1] += w
        else:
            words.append(w)
    starts = [k for k, c in enumerate(cells(form, "word")) if c == "w"]
    if len(starts) != len(words):
        raise ValueError(f"{form['id']}: {len(words)} printed words but {len(starts)} on the word row")
    return [(plain(w), {"n": "n"}.get(cells(form, "noun")[k])) for w, k in zip(words, starts)]


def kinyarwanda_morphemes(form):
    """[(morpheme, its marker label or None)]. The source spaces them apart, and a mora is a vowel letter."""
    row, at, out = cells(form, "marker"), 0, []
    for m in map(plain, form["printed"].split()):
        size = sum(c in "aeiou" for c in m)
        out.append((m, row[at] if size and row[at] not in ".-" else None))
        at += size
    if at != len(row):
        raise ValueError(f"{form['id']}: {at} printed moras but {len(row)} slots")
    return out


def tlingit_stem(form):
    """[(stem, n or b)]: the part before the suffix in the source's analysis."""
    printed = form["printed"]
    word = printed[1:printed.index("]")] if printed.startswith("[") else printed.split("->")[0]
    return [(plain(word.split("-")[0]), cells(form, "morph")[0])]


def uyghur_stem(form):
    """[(stem, r or None)]: what is printed before the first hyphen."""
    return [(plain(form["printed"].split("-")[0]), "r" if "r" in cells(form, "raised") else None)]


@dataclass(frozen=True)
class Made:
    tier: str
    labels: tuple  # naming any of these buys the list
    listed: str  # the label whose items are listed. With two labels, the rest have the other
    items: object  # form: [(item, label or None)]
    kind: str


_STEMS = (Made("morph", ("n", "b"), "b", tlingit_stem, "stems"),)
MADE = {
    "copperbelt-bemba": (Made("noun", ("n",), "n", bemba_words, "words"),),
    "kinyarwanda": tuple(Made("marker", (l,), l, kinyarwanda_morphemes, "morphemes") for l in ("aga", "focus")),
    "tlingit": _STEMS,
    "tlingit-dictionary": _STEMS,
    # Ruled made up for now, 2026-12-29: which vowels raise was read off the outputs (lit/language-log.md, round 1).
    "uyghur": (Made("raised", ("r",), "r", uyghur_stem, "stems"),),
}


def subset(k, n):
    """Bits to say which k of n things are marked, k included."""
    return log2(n + 1) + log2(comb(n, k))


def undeclared(folder, labels):
    """Labels with no line in GIVEN or MADE. labels: {tier: labels}, None for no label."""
    given = GIVEN.get(folder, {})
    made = {(m.tier, l) for m in MADE.get(folder, ()) for l in m.labels}
    return [f"{t}:{l}" for t, ls in labels.items() for l in ls
            if l is not None and t not in given and f"{t}:{l}" not in given and (t, l) not in made]


def used(folder, clauses, strings=()):
    """The made labels a constraint uses. clauses: its statement, or None if it is priced as a program. Then
    strings are the constants in its code, and naming the tier counts as using every label on it."""
    out = []
    for m in MADE.get(folder, ()):
        if clauses is None:
            hit = m.tier in strings
        else:
            named = [x for c in clauses for x in _named(c)]
            hit = any(t == m.tier and (l in m.labels or not l) for t, l in named)
        if hit:
            out.append(m)
    return out


def _named(clause):
    """[(tier, label or "")] in one clause."""
    kind, *args = clause
    if kind == "each":
        return [(args[0], ""), *_named(args[1])]
    if kind == "tier":
        return [(args[0], l) for l in args[1:]]
    return [m.groups() for a in args if isinstance(a, str)
            for x in re.split(r"[&|]", a) if (m := re.fullmatch(r"\s*!?(?:(?:in|out)\.)?(\w+)[:+\-/~=]?(.*?)\s*", x))]


@cache
def items(folder, made):
    """(items with the label, all items of the kind)"""
    _, forms = evidence.load(evidence.ROOT / "evidence" / folder / "forms.toml")
    found = {x for f in forms if "fragment" in f for x in made.items(f)}
    return sorted(i for i, l in found if l == made.listed), len(found)


def price(folder, made):
    marked, n = items(folder, made)
    return subset(len(marked), n)
