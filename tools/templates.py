"""One set of constraint templates for every language, and each constraint stated with them.

Used by score.py. The templates, their price and every statement below were written on 2026-12-28 before any
total was computed with them, but after the grammars and their totals in two other codes were known. Do not tune
them to a result: change one only with a reason that does not mention a total, and rerun everything.

A statement is a list of clauses, and its violations add up. A clause names a template and fills it in:

  no X                 each slot that is X
  next X Y             each slot that is Y right after a slot that is X
  after X Y            each slot that is Y with an X on some earlier slot
  tier t labels        each run of these labels on neighbouring elements of tier t
  run how X Z Y        each slot that is Y while a run is on. X starts one on its own slot, Z ends it after its own.
                       how: "every" X starts one, only the "first" does, or none does once a Z has "ever" been
  word X Y sign n      once per word that has an X and at least n (">=") or fewer than n ("<") slots that are Y
  each t clause        the clause once for every label of tier t, written $ in it

X, Y and Z are tests on one slot: literals joined by & and |, with & binding tighter, and ! for not.

  tier:a  tier+a  tier-a     the slot has an a / one starts there / one continues there
  tier  tier+  tier-         the same for any label
  tier/                      it has two elements
  tier~  tier=               a tier GEN can change: same labels as the input / nothing changed at all
  first3  last1  any         among the first three slots / the last slot / every slot
  in.tier, out.tier          which side is meant, on the tiers GEN can change

Price. A choice among k things costs log2(k), and a whole number n costs 2 floor(log2 n) + 1. The templates
themselves are paid for once for all languages, so they never decide between two grammars. A constraint that
fits no template is priced as a program instead (score.py), and is listed by missing().

usage: templates.py     checks that every statement agrees with models.py, on every output GEN allows for every
                        input in evidence/. About a minute. It says nothing about other inputs."""

import re
import sys
from concurrent.futures import ProcessPoolExecutor
from math import log2
from os import cpu_count
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "src")]

import evidence  # noqa: E402

from fsot.fragments import EDGE, Correspondence, PerSlot, joins, marks  # noqa: E402
from fsot.models import models  # noqa: E402

TEMPLATES = ("no", "next", "after", "tier", "run", "word", "program")
HOW = ("every", "first", "ever")

_STEM_H = "out.tone:H@root | out.tone:H@suf"

STATEMENTS = {
    "western-bade": {
        "anchor": [("no", "out.tone+ & !tone~")],
        "edge": [("no", "tone~ & in.tone+ & !out.tone+ & phrase+")],
        "no_H_on_voiced": [("no", "out.tone:H & laryngeal:D")],
        "no_L_on_voiceless": [("no", "out.tone:L & laryngeal:T")],
        "ocp": [("next", "out.tone:H", "out.tone+H")],
        "no_L": [("no", "out.tone:L")],
        "ident": [("no", "!tone~")],
        "relink": [("no", "tone~ & !tone=")],
    },
    "itunyoso-triqui": {
        "no_4_outside_foot": [("no", "syllable:x & out.tone:4")],
        "spread_1": [("next", "out.tone-", "out.tone+1")],
        "no_rise": [
            ("next", "syllable+s & out.tone:1", "syllable- & out.tone+ & !out.tone:1"),
            ("next", "syllable+s & out.tone:2", "syllable- & out.tone+3 | syllable- & out.tone+4"),
            ("next", "syllable+s & out.tone:3", "syllable- & out.tone+4"),
        ],
        "few": [("no", "out.tone+")],
        "ident": [("no", "in.tone & !tone~")],
        "default": [("no", "out.tone+ & !out.tone:3")],
        "no_3": [("no", "out.tone:3")],
    },
    "tsonga": {
        "anchor": [("each", "tone", ("no", "out.tone+$ & !in.tone:$"))],
        "no_fusion": [("each", "tone", ("no", "in.tone+$ & out.tone-$"))],
        "ocp": [("tier", "tone", "H", "H")],
        "no_H_through_depressor": [("no", "laryngeal & out.tone-H")],
        "spread": [("next", "out.tone:L & !out.tone:H", "any")],
        "no_contour": [("no", "out.tone/")],
        "ident": [("each", "tone", ("no", "in.tone:$ & !out.tone:$"))],
    },
    "fuzhou-min": {
        "no_glottal_inside": [("next", "out.vowel:øyʔ", "word-")],
        "ident": [("no", "!vowel=")],
    },
    "copperbelt-bemba": {
        "cross_word": [("next", "out.tone", "word+ & !iphrase+ & !out.tone")],
        "crisp_edge": [("no", "iphrase+ & out.tone-")],
        "one_mora": [("next", "out.tone+", "!out.tone-"), ("no", "last1 & out.tone+")],
        "second_half": [("next", "out.tone & !in.tone & syllable-", "in.tone")],
        "noun_end": [("run", "every", "in.tone & noun", "noun+ & !in.tone", "last1 & noun- & out.tone & !in.tone")],
        "double": [("next", "in.tone", "!in.tone & !word+ & !out.tone")],
        "quiet_start": [("next", "!in.tone & !out.tone-", "word+ & out.tone")],
        "late_start": [("next", "out.tone+ & !in.tone", "in.tone")],
        "initial_vowel": [("no", "vowel & !last & out.tone")],
        "keep": [("no", "in.tone+ & !out.tone+ | out.tone+ & !in.tone+ | in.tone & !out.tone")],
        "ocp": [("next", "out.tone", "out.tone+ & word-")],
        "nonfinal": [("next", "out.tone-", "word+ & phrase-")],
        "spread": [("no", "!out.tone")],
    },
    "paraguayan-guarani": {
        "keep_stressed": [("no", "stress & !nasal~")],
        "spread_from_vowel": [("next", "!out.nasal", "out.nasal & domain-")],
        "spread_from_onset": [("next", "!out.nasal", "onset+ & domain-")],
        "ident": [("no", "!nasal~")],
    },
    "uyghur": {
        "keep": [("no", "!open & !raised & !back~")],
        "fill": [("no", "open & !raised & !out.back")],
        "raise": [("no", "raised & out.back")],
        "harmony": [("each", "back", ("run", "every", "in.back:$", "in.back & !in.back:$", "out.back & !out.back:$"))],
        "velar": [("after", "dorsal:K", "out.back:B")],
        "no_front": [("no", "out.back:F")],
    },
    "tlingit": {
        "stem": [("no", "morph:n & !tone~")],
        "clash": [("next", "out.tone:H", "out.tone:H & morph+o | out.tone:H & morph+c")],
        "suffix": [("no", "morph:o & !tone~ | morph:c & !tone~")],
        "ident": [("no", "!tone~")],
        "closed": [("no", "morph:c & !tone~")],
    },
    "kinyarwanda": {
        "one_each": [
            ("each", "tone", ("after", "out.tone:$", "out.tone+$")),
            ("each", "tone", ("word", "out.tone:$", "in.tone:$", "<", 1)),
        ],
        "not_initial": [("no", "first1 & out.tone")],
        "some_H": [("word", "in.tone", "out.tone", "<", 1)],
        "stay_in_stem": [
            ("no", "out.tone:H@root & !morph:om & !morph:root & !morph:suf"
                   " | out.tone:H@suf & !morph:om & !morph:root & !morph:suf")],
        "not_rightward": [("each", "tone", ("after", "in.tone:$", "out.tone:$"))],
        "keep_H": [("each", "tone", ("word", "in.tone:$", "out.tone:$", "<", 1))],
        "suffix_not_early": [("no", "first3 & morph:root & out.tone:H@suf")],
        "to_om": [("run", "first", "morph:om", _STEM_H, "!out.tone:H@root & !out.tone:H@suf")],
        "reach_radical": [("run", "every", "out.tone:H@root & !morph:root", "morph:root", "!out.tone:H@root")],
        "short": [("no", "out.tone")],
        "near": [
            ("each", "tone", ("run", "ever", "in.tone:$", "out.tone:$", "!out.tone:$")),
            ("each", "tone", ("run", "ever", "out.tone:$", "in.tone:$", "!in.tone:$")),
        ],
        "short_with_aga": [("word", "out.tone-H@root", "marker:aga", ">=", 1)],
        "short_with_three_suffix_moras": [("word", "out.tone-H@root", "morph:suf", ">=", 3)],
        "short_in_focused_past": [("word", "out.tone-H@root", "marker:focus", ">=", 1)],
    },
}  # fmt: skip
STATEMENTS["tlingit-dictionary"] = STATEMENTS["tlingit"]

# Statements of one analysis that differ from its language's.
OWN = {
    ("uyghur", "output-trigger"): {
        "harmony": [("tier", "back", "F", "B"), ("tier", "back", "B", "F")],
    },
    ("western-bade", "derived-link"): {
        "no_H_on_voiced": [("no", "out.tone:H & laryngeal:D & !in.tone:H")],
        "no_L_on_voiceless": [("no", "out.tone:L & laryngeal:T & !in.tone:L")],
    },
    ("paraguayan-guarani", "unstressed-target"): {
        "spread_from_vowel": [("next", "!out.nasal & !stress", "out.nasal & domain-")],
        "spread_from_onset": [("next", "!out.nasal & !stress", "onset+ & domain-")],
    },
}


def statement(folder, name, constraint):
    """The clauses for one constraint, or None if it fits no template."""
    return {**STATEMENTS.get(folder, {}), **OWN.get((folder, name), {})}.get(constraint)


def missing(folder, name, constraints):
    return [c for c in constraints if statement(folder, name, c) is None]


# --- what a statement means -------------------------------------------------


def literal(text, k, n, i, o):
    """Is it true of slot k of n, with input cells i and output cells o?"""
    if text == "any":
        return True
    if m := re.fullmatch(r"(first|last)(\d+)", text):
        return k < int(m[2]) if m[1] == "first" else k >= n - int(m[2])
    side, tier, kind, label = re.fullmatch(r"(?:(in|out)\.)?(\w+)([:+\-/~=]?)(.*)", text).groups()
    if kind in ("~", "="):
        a, b = marks(i[tier]), marks(o[tier])
        return a == b if kind == "=" else [l for l, _ in a] == [l for l, _ in b]
    cell = marks((i if side == "in" else o)[tier])
    if kind == "/":
        return len(cell) == 2
    return any((not label or l == label) and (kind not in ("+", "-") or starts == (kind == "+")) for l, starts in cell)


def terms(test):
    """[[(literal, wanted)]]: some inner list must hold in full."""
    return [[(x.strip().lstrip("!"), not x.strip().startswith("!")) for x in t.split("&")] for t in test.split("|")]


def holds(test, *slot):
    return any(all(literal(x, *slot) == want for x, want in t) for t in terms(test))


def fill(clause, label):
    return tuple(x.replace("$", label) if isinstance(x, str) else x for x in clause)


def unfold(clauses, labels):
    """The clauses with every "each" written out. labels: {tier: labels}."""
    out = []
    for c in clauses:
        out += [fill(c[2], l) for l in labels[c[1]] if l is not None] if c[0] == "each" else [c]
    return out


START = {"no": None, "next": False, "after": False, "tier": (), "run": (False, False), "word": (False, 0)}


def step(clause, state, *slot):
    """(state, violations) after one more slot."""
    kind, *args = clause
    if kind == "no":
        return None, int(holds(args[0], *slot))
    if kind == "next":
        return holds(args[0], *slot), int(state and holds(args[1], *slot))
    if kind == "after":
        return state or holds(args[0], *slot), int(state and holds(args[1], *slot))
    if kind == "tier":
        tier, *want = args
        cost = 0
        for label, starts in marks(slot[3][tier]):
            if starts:
                state = (*state, label)[-len(want):]
                cost += state == tuple(want)
        return state, cost
    if kind == "run":
        how, x, z, y = args
        on, over = state
        on = not over and (on or holds(x, *slot))
        cost = int(on and holds(y, *slot))
        if holds(z, *slot):
            over = over or how == "ever" or (how == "first" and on)
            on = False
        return (on, over), cost
    x, y, _, n = args
    return (state[0] or holds(x, *slot), min(state[1] + holds(y, *slot), n)), 0


def finish(clause, state):
    if clause[0] != "word":
        return 0
    _, _, _, sign, n = clause
    return int(state[0] and (state[1] == n) == (sign == ">="))


# --- what it costs ----------------------------------------------------------


def number(n):
    return 2 * (n.bit_length() - 1) + 1


def literals(grammar, free, each=False):
    """How many literals there are to choose from. first and last count once each, and then pay for their number."""
    total = 3
    for tier in grammar.tiers:
        labels = [l for l in grammar.labels[tier] if l is not None]
        one = 3 * (len(labels) + 1 + each) + (tier in grammar.contours)
        total += 2 * one + 2 if tier in free else one
    return total


def test_bits(test, count):
    """Each literal: which one, whether negated, and whether "&", "|" or nothing follows."""
    bits = 0
    for x, _ in (x for t in terms(test) for x in t):
        bits += log2(count) + 1 + log2(3)
        if m := re.fullmatch(r"(?:first|last)(\d+)", x):
            bits += number(int(m[1]))
    return bits


def statement_bits(clauses, grammar, free):
    """free: the tiers GEN may change."""
    total = 0
    for c in clauses:
        total += 2  # does another clause follow, and is this one for each label?
        each = c[0] == "each"
        if each:
            total += log2(len(free))
            c = c[2]
        kind, *args = c
        count = literals(grammar, free, each)
        total += log2(len(TEMPLATES))
        if kind == "tier":
            labels = [l for l in grammar.labels[args[0]] if l is not None]
            total += log2(len(grammar.tiers)) + len(args) * log2(len(labels) + 1)  # one more to say it ends
            continue
        if kind == "run":
            total += log2(len(HOW))
            args = args[1:]
        if kind == "word":
            total += 1 + number(args[3])
            args = args[:2]
        total += sum(test_bits(x, count) for x in args)
    return total


# --- does it say what models.py says? ---------------------------------------


def disagreement(grammar, name, clauses, fragment):
    """None if the statement and the constraint in models.py give every candidate output of this input the same
    number of violations. Otherwise one output where they differ. All candidates are covered: the search keeps
    each different pair of memories, with the difference so far, and not each output."""
    c = grammar.constraints[name]
    clauses = unfold(clauses, grammar.labels)
    linked = grammar.link(fragment) if grammar.owners else fragment
    code = grammar.encode(fragment).strip(EDGE)
    n, ways = len(code), {}
    for a, b in grammar.grammar.pairs:
        ways.setdefault(a, []).append(b)
    start = (None, getattr(c, "start", None), tuple(START[x[0]] for x in clauses), 0)
    live = {start: ()}
    for k, a in enumerate(code):
        i = dict(zip(grammar.tiers, linked.slots[k]))
        seen = c.sees(i) if isinstance(c, Correspondence) else None
        cells = list(dict.fromkeys(grammar.decode[b] for b in ways[a]))
        # Neither side looks at anything but the slot and its own memory.
        grown = {}
        for (last, theirs, ours, gap), path in live.items():
            for p in cells:
                if not joins(last or (None,) * len(p), p):
                    continue
                o = dict(zip(grammar.tiers, p))
                if isinstance(c, PerSlot):
                    after, cost = None, c.cost(i, o)
                elif isinstance(c, Correspondence):
                    after, cost = c.step(theirs, seen, o)
                else:
                    after, cost = c.step(theirs, o)
                moved = [step(x, s, k, n, i, o) for x, s in zip(clauses, ours)]
                key = (p, after, tuple(s for s, _ in moved), gap + sum(v for _, v in moved) - cost)
                grown.setdefault(key, (*path, p))
        live = grown
    end = getattr(c, "end", None)
    for (_, theirs, ours, gap), path in live.items():
        if gap + sum(map(finish, clauses, ours)) != (end(theirs) if end else 0):
            return path
    return None


def check(key, every=1):
    """(key, None or the first input and output where it disagrees). every: take only each so many inputs."""
    folder, name, constraint = key
    _, forms = evidence.load(evidence.ROOT / "evidence" / folder / "forms.toml")
    grammar = models()[folder][name].grammar
    for fragment in list(dict.fromkeys(f["fragment"] for f in forms if "fragment" in f))[::every]:
        if (bad := disagreement(grammar, constraint, statement(*key), fragment)) is not None:
            return key, (fragment, bad)
    return key, None


def stated():
    return [(f, n, c) for f, of in models().items() for n, a in of.items() for c in a.ranking if statement(f, n, c)]


def main():
    keys = sorted(stated(), key=lambda k: k[0] != "kinyarwanda")  # the slow ones first
    with ProcessPoolExecutor(min(6, cpu_count() or 1)) as pool:
        wrong = [(k, bad) for k, bad in pool.map(check, keys) if bad]
    for k, (fragment, output) in wrong:
        print(f"{' '.join(k)} disagrees with models.py on\n{fragment}\n  output {output}")
    for folder, of in models().items():
        for name, a in of.items():
            if left := missing(folder, name, a.ranking):
                print(f"{folder} {name}: no template for {', '.join(left)}")
    print(f"{len(keys) - len(wrong)} of {len(keys)} statements agree with models.py on every output of every entered "
          "input")
    return bool(wrong)


if __name__ == "__main__":
    sys.exit(main())
