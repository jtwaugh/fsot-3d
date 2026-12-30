"""Constraint models of the languages in evidence/ (SPEC 7). Data stays out of this file."""

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache

from .fragments import Fragment, FragmentGrammar, Machine, banned_fragments, banned_on_tier, correspondence, per_slot


@dataclass(frozen=True)
class Analysis:
    about: str
    grammar: FragmentGrammar
    ranking: tuple
    misses: frozenset = frozenset()  # forms this ranking is known to get wrong


def _bade(derived_only):
    """derived_only: a tone counts as marked on the wrong onset only if it is not
    the tone that slot had in the input."""

    def bad_link(tone, onset):
        def cost(i, o):
            linked = o["laryngeal"] is not None and o["laryngeal"][0] == onset and o["tone"][0] == tone
            return int(linked and not (derived_only and i["tone"][0] == tone))

        return per_slot(cost)

    def same(i, o):
        return i["tone"][0] == o["tone"][0]

    def fused(i, o):
        return same(i, o) and i["tone"][1] and not o["tone"][1]

    constraints = {
        # An element starts only on a slot that had its label in the input: tones spread
        # rightward from there, and may lose slots at their left edge.
        "anchor": per_slot(lambda i, o: int(o["tone"][1] and not same(i, o))),
        # Two input elements are not fused across the start of a phrase.
        "edge": per_slot(lambda i, o: int(fused(i, o) and o["phrase"][1])),
        "no_H_on_voiced": bad_link("H", "D"),
        "no_L_on_voiceless": bad_link("L", "T"),
        "ocp": banned_fragments(Fragment.parse({"tone": "H H"}), Fragment.parse({"tone": "-H H"})),
        "no_L": per_slot(lambda i, o: int(o["tone"][0] == "L")),
        "ident": per_slot(lambda i, o: int(not same(i, o))),
        # Same label, but the slot now starts an element where it did not, or the reverse.
        "relink": per_slot(lambda i, o: int(same(i, o) and i["tone"][1] != o["tone"][1])),
    }
    labels = {"tone": ["H", "L"], "laryngeal": [None, "D", "T", "G"], "phrase": ["p"]}
    return FragmentGrammar(labels, {"tone": ["H", "L"]}, constraints)


_BADE = ("anchor", "edge", "no_H_on_voiced", "no_L_on_voiceless", "ocp", "no_L", "ident", "relink")


def _triqui(without=()):
    """One word at a time: slots are moras, and the last syllable is the only one with two.
    syllable: x outside the final foot, w its weak syllable, s the final one."""
    tones = ["1", "2", "3", "4"]  # 5 is left out: no form has it

    def starts(i, o):
        return o["tone"][1]

    def new_tone(i):
        return i["tone"][0] if i["tone"] and i["tone"][1] else None

    def heard(state, want, o):
        here = frozenset({o["tone"][0]})
        return (here, int(want not in state | here)) if want else (state | here, 0)

    rises = [
        {"syllable": "s -", "tone": f"{first}{low} {high}"}
        for first in ("", "-") for low in tones for high in tones if low < high
    ]
    crowded = [{"tone": f"-{t} 1"} for t in tones]
    constraints = {
        # Each input tone is still there, on some slot from where the input tone before it
        # started up to where it started itself. So tones move left only, and stay in order.
        "realize": correspondence(frozenset(), heard, new_tone),
        "no_4_outside_foot": per_slot(lambda i, o: int(o["syllable"][0] == "x" and o["tone"][0] == "4")),
        # Tone 1 takes every mora it can: the tone before it keeps only one.
        "spread_1": banned_fragments(*map(Fragment.parse, crowded)),
        "no_rise": banned_fragments(*map(Fragment.parse, rises)),
        "few": per_slot(lambda i, o: int(starts(i, o))),
        "ident": per_slot(lambda i, o: int(i["tone"] is not None and i["tone"][0] != o["tone"][0])),
        # A tone other than the default 3 begins here.
        "default": per_slot(lambda i, o: int(starts(i, o) and o["tone"][0] != "3")),
        "no_3": per_slot(lambda i, o: int(o["tone"][0] == "3")),
    }
    constraints = {n: c for n, c in constraints.items() if n not in without}
    return FragmentGrammar({"tone": [None, *tones], "syllable": ["x", "w", "s"]}, {"tone": tones}, constraints)


_TRIQUI = ("realize", "no_4_outside_foot", "spread_1", "no_rise", "few", "ident", "default", "no_3")


def _tsonga(without=()):
    """Slots are syllables. A cell of the tone tier is a tuple of marks, so H/L is a falling tone."""

    def labels(cell):
        return {label for label, _ in cell}

    def new(cell):
        return {label for label, starts in cell if starts}

    # An L with no H on its slot, and any slot after it. The last slot is never counted.
    nexts = ("H", "-", "L", "H/L", "L/H", "-/H")
    lone = [{"tone": f"{first} {then}"} for first in ("L", "-L") for then in nexts]
    constraints = {
        # An element starts only on a slot that had its label in the input, so tones spread rightward only.
        "anchor": per_slot(lambda i, o: len(new(o["tone"]) - labels(i["tone"]))),
        # Two input elements are not fused into one.
        "no_fusion": per_slot(lambda i, o: len(new(i["tone"]) & labels(o["tone"]) - new(o["tone"]))),
        "ocp": banned_on_tier("tone", "HH"),
        # H does not run on through a depressor onset. An H that starts there is not affected.
        "no_H_through_depressor": per_slot(lambda i, o: int(o["laryngeal"] is not None and ("H", False) in o["tone"])),
        "spread": banned_fragments(*(Fragment.parse(f, ["tone"]) for f in lone)),
        "no_contour": per_slot(lambda i, o: int(len(o["tone"]) == 2)),
        "ident": per_slot(lambda i, o: len(labels(i["tone"]) - labels(o["tone"]))),
    }
    constraints = {n: c for n, c in constraints.items() if n not in without}
    tiers = {"tone": ["H", "L"], "laryngeal": [None, "V", "B", "A"]}
    return FragmentGrammar(tiers, {"tone": ["H", "L"]}, constraints, contours=("tone",))


_TSONGA = ("anchor", "no_fusion", "ocp", "no_H_through_depressor", "spread", "no_contour", "ident")


# Fuzhou finals, tightest first. Each step right is one "tight ~ loose" pair of Jiang-King's table (19),
# p. 39-40, so the middle of a series is loose for one pair and tight for the next. Ours: the glottal stop is
# ignored here, and oi (Wright's transcription) is placed with ɔy. A final that no form has is left out.
_FINALS = (
    "i ei", "u ou", "y øy ɔy", "y øyʔ", "øy oi", "uŋ ouŋ", "yŋ øyŋ ɔyŋ", "eiŋ ɑiŋ", "o ɔ", "a ɑ", "uo wɔ", "iaŋ iɑŋ",
    "ie", "ai", "au", "uɔi", "uoŋ", "uaŋ", "iɛŋ", "un",
)  # fmt: skip


def _fuzhou(without=()):
    """Slots are syllables. The tone tier holds input tones and is not changed: only vowels are compared."""
    loose, depth, series = {"MLM", "MHM"}, {}, {}
    for row in map(str.split, _FINALS):
        for final in row:
            before = row[: row.index(final)]
            depth.setdefault(final, depth[before[-1]] + 1 if before else 0)
            series.setdefault(final, series[row[0]] if row[0] in series else row[0])

    def before_syllable(count):
        """count(cells) violations for a slot, charged when the next slot continues its word."""
        return Machine(0, lambda due, x: (count(x), due * (not x["word"][1])))

    def vowel(cells):
        return cells["vowel"][0]

    constraints = {
        "series": per_slot(lambda i, o: int(series[vowel(i)] != series[vowel(o)])),
        "one_step": per_slot(lambda i, o: int(abs(depth[vowel(i)] - depth[vowel(o)]) > 1)),
        "no_glottal_inside": before_syllable(lambda x: int(vowel(x).endswith("ʔ"))),
        "tight_inside": before_syllable(lambda x: depth[vowel(x)] * (x["tone"][0] in loose)),
        "ident": per_slot(lambda i, o: int(i["vowel"] != o["vowel"])),
    }
    constraints = {n: c for n, c in constraints.items() if n not in without}
    tiers = {"tone": ["H", "HM", "ML", "MLM", "MHM"], "vowel": list(depth), "word": ["w"]}
    return FragmentGrammar(tiers, {"vowel": list(depth)}, constraints)


_FUZHOU = ("series", "one_step", "no_glottal_inside", "tight_inside", "ident")


def _bemba(without=(), full=False):
    """Slots are moras. Hs spread rightward only, and "." is toneless.
    full: add the iphrase, vowel, last and noun tiers and the seven constraints that need them or were found with
    them, and stop cross_word at the edge of an intonational phrase.
    Without them this is the grammar of C-007."""

    def begins(x, tier):
        return x[tier][1]

    def toned(x):
        return x["tone"] is not None

    # How far a bounded H reaches past its input slots, within its word. The stage is 1 on the H and 2 on the
    # next mora, and stays 2 up to the first mora of the next syllable, where it drops to 0.
    def advance(stage, was_H, o):
        if was_H:
            return 1
        if begins(o, "word") or not stage or (stage == 2 and begins(o, "syllable")):
            return 0
        return 2

    def double(stage, was_H, o):
        due = stage == 1 and not was_H and not begins(o, "word") and not toned(o)
        return advance(stage, was_H, o), int(due)

    def bounded(state, was_H, o):
        """far: this word has an H past that reach. Only the last H of a word that ends
        its phrase may do that, so it is charged when an H or a word of the same phrase follows."""
        stage, far = state
        word = begins(o, "word")
        cost = int(far and (was_H if not word else not begins(o, "phrase")))
        past = toned(o) and not (was_H or word or stage)
        return (advance(stage, was_H, o), past or (far and not word and not was_H)), cost

    def keep(i, o):
        starts = [toned(x) and begins(x, "tone") for x in (i, o)]
        return int(starts[0] != starts[1] or (toned(i) and not toned(o)))

    def seams(first, then, phrase):
        """The last mora of a word and the first of the next. phrase "-": both in one phrase."""
        return [
            {"tone": f"{a} {b}", "word": f"{w} w", **({"phrase": f"{p} -"} if phrase else {})}
            for a in first for b in then for w in ("w", "-w") for p in (("p", "-p") if phrase else ("",))
        ]

    constraints = {
        # Every input H keeps its slots and its left edge, and no other H appears: no loss, no fusion.
        "keep": per_slot(keep),
        "bounded": correspondence((0, False), bounded, toned),
        # H on the last mora of a word goes on to the first mora of the next (IWD).
        "cross_word": banned_fragments(*map(Fragment.parse, seams(("H", "-H"), (".",), False))),
        # An input H goes on to the next mora of its word (HD).
        "double": correspondence(0, double, toned),
        # No two H elements on neighbouring moras of one word.
        "ocp": banned_fragments(
            *(Fragment.parse({"tone": f"{a} H", "word": f"{w} -"}) for a in ("H", "-H") for w in ("w", "-w"))
        ),
        # No H spread onto the last mora of a word that does not end its phrase.
        "nonfinal": banned_fragments(*map(Fragment.parse, seams(("-H",), (".", "H", "-"), True))),
        "spread": per_slot(lambda i, o: int(not toned(o))),
    }
    def quiet_start(due, was_H, o):
        """due: the slot before was toneless in the input and does not continue an H."""
        cost = int(due and begins(o, "word") and toned(o))
        return not was_H and not (toned(o) and not begins(o, "tone")), cost

    def late_start(late, was_H, o):
        """late: an H starts on the slot before, which was toneless in the input."""
        return toned(o) and begins(o, "tone") and not was_H, int(late and was_H)

    def second_half(due, was_H, o):
        """due: the slot before continues a syllable, was toneless in the input and is H."""
        return toned(o) and not was_H and o["syllable"] is not None and not begins(o, "syllable"), int(due and was_H)

    def noun_end(state, was_H, o):
        """own: this slot's plain noun has had an input H. spread: this slot is H and was toneless."""
        own = o["noun"] is not None and (was_H or (state[0] and not begins(o, "noun")))
        return (own, toned(o) and not was_H), 0

    def one_mora(one, was_H, o):
        """one: the slot before is the first mora of an H. It is charged unless this slot continues that H."""
        return toned(o) and begins(o, "tone"), int(one and not (toned(o) and not begins(o, "tone")))

    tiers = {"tone": [None, "H"], "syllable": ["s"], "word": ["w"], "phrase": ["p"]}
    if full:
        constraints |= {
            # H on the last mora of a word goes on to the next word of the same intonational phrase (KB15's 46).
            "cross_word": banned_fragments(
                *(Fragment.parse({"tone": f"{a} .", "word": f"{w} w", "iphrase": f"{p} -"})
                  for a in ("H", "-H") for w in ("w", "-w") for p in ("i", "-i"))
            ),
            # No H that covers both sides of an intonational phrase edge (KB15's CRISP EDGE-H,I).
            "crisp_edge": banned_fragments(
                *(Fragment.parse({"tone": f"{a} -", "iphrase": f"{p} i"}) for a in ("H", "-H") for p in ("i", "-i"))
            ),
            # No H on one mora only (KB15's *MONOMORAIC HTS).
            "one_mora": correspondence(False, one_mora, toned, int),
            # No H on the first mora of a word after an input-toneless mora, unless that mora continues an H.
            "quiet_start": correspondence(False, quiet_start, toned),
            # No H that starts on an input-toneless mora right before an input H.
            "late_start": correspondence(False, late_start, toned),
            # No H spread to the second half of a long vowel right before an input H.
            "second_half": correspondence(False, second_half, toned),
            # Tentative. No H spread to the last mora of the utterance in a plain noun with an input H.
            "noun_end": correspondence((False, False), noun_end, toned, lambda s: int(s[0] and s[1])),
            # No H on the initial vowel of a word that is not the last of the utterance.
            "initial_vowel": per_slot(lambda i, o: int(bool(o["vowel"]) and not o["last"] and toned(o))),
        }
        constraints = {n: constraints[n] for n in _BEMBA_FULL}
        tiers = tiers | {"iphrase": ["i"], "vowel": [None, "v"], "last": [None, "l"], "noun": [None, "n"]}
    constraints = {n: c for n, c in constraints.items() if n not in without}
    return FragmentGrammar(tiers, {"tone": [None, "H"]}, constraints)


_BEMBA = ("keep", "bounded", "cross_word", "double", "ocp", "nonfinal", "spread")
_BEMBA_FULL = (
    "bounded", "cross_word", "crisp_edge", "second_half", "noun_end", "double", "quiet_start", "late_start",
    "initial_vowel", "keep", "one_mora", "ocp", "nonfinal", "spread",
)  # fmt: skip


def _guarani(unstressed_only, without=()):
    """Slots are syllables, and "." is oral. The spread constraints ban an oral slot before a trigger,
    and none bans one after it, so nasality goes left only.
    unstressed_only: a stressed oral slot may stand before a trigger. If it may not, a spread that meets
    one gains nothing by starting, and the model wrongly leaves the slots after it oral too."""

    def changed(i, o):
        return (i["nasal"] is None) != (o["nasal"] is None)

    def oral_before(*triggers):
        """An oral slot before one of these, with no start of a domain between them."""
        stresses = [{"stress": f". {then}"} for then in (".", "S")] if unstressed_only else [{}]
        return banned_fragments(
            *(Fragment.parse({**t, **s, "domain": f"{d} -"}) for t in triggers for s in stresses for d in ("d", "-d"))
        )

    constraints = {
        # A syllable with lexical stress is as nasal or as oral as it was in the input.
        "keep_stressed": per_slot(lambda i, o: int(o["stress"] is not None and changed(i, o))),
        "spread_from_vowel": oral_before({"nasal": ". N"}),
        "spread_from_onset": oral_before(
            *({"nasal": f". {then}", "onset": f"{first} M"} for then in (".", "N") for first in (".", "M"))
        ),
        "ident": per_slot(lambda i, o: int(changed(i, o))),
    }
    constraints = {n: c for n, c in constraints.items() if n not in without}
    tiers = {"nasal": [None, "N"], "onset": [None, "M"], "stress": [None, "S"], "domain": ["d"]}
    return FragmentGrammar(tiers, {"nasal": [None, "N"]}, constraints)


_GUARANI = ("keep_stressed", "spread_from_vowel", "spread_from_onset", "ident")


def _uyghur(heard, without=()):
    """Slots are syllables. F is a front vowel, B a back one, and /i e/ are empty, so harmony skips them.
    heard: a vowel agrees with the last F or B of the output. Otherwise it agrees with the last one of the
    input, which is a different vowel if that one was raised."""

    def is_open(i):
        return i["open"] is not None and i["raised"] is None

    def label(cell):
        return cell and cell[0]

    def agree(last, seen, o):
        # At an F or B of the input, both it and the last one before it count.
        now = label(o["back"])
        return seen or last, sum(now is not None and now != want for want in {last, seen} - {None})

    def after_velar(met, o):
        return met or label(o["dorsal"]) == "K", int(met and label(o["back"]) == "B")

    constraints = {
        # A vowel that is neither open nor raised is as it was in the input.
        "keep": per_slot(lambda i, o: int(not (i["open"] or i["raised"]) and label(i["back"]) != label(o["back"]))),
        "fill": per_slot(lambda i, o: int(is_open(i) and o["back"] is None)),
        "raise": per_slot(lambda i, o: int(i["raised"] is not None and o["back"] is not None)),
        "harmony": banned_on_tier("back", "FB", "BF")
        if heard
        else correspondence(None, agree, lambda i: label(i["back"])),
        "velar": Machine(False, after_velar),
        "no_front": per_slot(lambda i, o: int(label(o["back"]) == "F")),
    }
    constraints = {n: c for n, c in constraints.items() if n not in without}
    tiers = {"back": [None, "F", "B"], "open": [None, "A"], "dorsal": [None, "K", "Q"], "raised": [None, "r"]}
    return FragmentGrammar(tiers, {"back": [None, "F", "B"]}, constraints)


_UYGHUR = ("keep", "fill", "raise", "harmony", "velar", "no_front")
_UYGHUR_ODD = frozenset({"6a", "6b", "6c", "38d", "p7b", "11a", "11b", "11c", "15c", "15e"})


def _tlingit(without=()):
    """Slots are syllables. The morph tier gives the kind of stem (n, b) and of suffix (o, c)."""

    def lost(*kinds):
        """An H or L that is gone from a slot whose morph is one of these."""
        return per_slot(lambda i, o: int(i["morph"][0] in kinds and i["tone"][0] != o["tone"][0]))

    def clash(after_H, _, o):
        high = o["tone"][0] == "H"
        return high, int(after_H and high and o["morph"] in (("o", True), ("c", True)))

    constraints = {
        "stem": lost("n"),
        "closed": lost("c"),
        # A suffix is not H right after an H, whether that is two elements or one. Only the output's tones count.
        "clash": correspondence(False, clash, lambda i: None),
        "suffix": lost("o", "c"),
        "ident": lost("n", "b", "o", "c"),
    }
    constraints = {n: c for n, c in constraints.items() if n not in without}
    return FragmentGrammar({"tone": ["H", "L"], "morph": ["n", "b", "o", "c"]}, {"tone": ["H", "L"]}, constraints)


_TLINGIT = ("stem", "closed", "clash", "suffix", "ident")


def _kinyarwanda(without=(), short=None):
    """Slots are moras, and an H is linked to the morpheme it belongs to. The stem is everything from the
    first object marker on, or from the radical if there is none.
    short: one of _SHORT, a further constraint that keeps a radical's H to one mora in some words."""
    stem = ("root", "suf")  # the owners whose H can move within the stem

    def H(x):
        """(owner, starts) of the H on a slot, or (None, False)."""
        return (x["tone"][0].split("@")[1], x["tone"][1]) if x["tone"] else (None, False)

    def sees(i):
        return H(i)[0]

    def on(x, *morphs):
        return x["morph"][0] in morphs

    def machine(start, step):
        """A constraint on the output graph alone."""
        return correspondence(start, lambda state, _, o: step(state, o), lambda i: None)

    # Which owners have had their H so far, in the input and in the output.
    def tally(state, was, o):
        ins, outs = state
        return ins | ({was} - {None}), outs | ({H(o)[0]} - {None})

    def count(cost):
        """cost(owners with an H in the input, in the output), charged once per word."""
        empty = (frozenset(), frozenset())
        return correspondence(empty, lambda s, was, o: (tally(s, was, o), 0), sees, lambda s: cost(*s))

    def copies(state, was, o):
        owner, starts = H(o)
        return tally(state, was, o), int(starts and owner in state[1])

    def rightward(past, was, o):
        return past | ({was} - {None}), int(H(o)[0] in past)

    def displaced(state, was, o):
        ins, outs = tally(state, was, o)
        return (ins, outs), len(ins ^ outs)

    # Feet are pairs of moras counted from the start of the word, leaving out an initial nti-.
    # state: is the next mora the first of a foot; does a radical H end on a second mora just before it?
    def feet(state, o):
        first, open_ = state
        if first is None:
            first = True
            if on(o, "neg"):
                return (None, False), 0
        owner, starts = H(o)
        mine = owner == "root"
        ended = open_ and not (mine and not starts)
        return (not first, mine and not first), int(ended) + int(mine and starts and not first)

    # state: 0 before the object markers, 1 on the first, 2 after it
    def first_om(stage, o):
        if on(o, "om"):
            stage = 1 if stage == 0 else 2 if o["morph"][1] else stage
        return stage, int(stage == 1 and on(o, "om") and H(o)[0] == "suf")

    def early(k, o):
        return min(k + 1, 3), int(k < 3 and on(o, "root") and H(o)[0] == "suf")

    # state: 0 before the object markers, 1 while waiting for a stem H, 2 once it has begun
    def lag(state, o):
        if state == 0 and on(o, "om"):
            state = 1
        if state == 1 and H(o)[0] in stem:
            state = 2
        return state, int(state == 1)

    # state: has a radical H begun, and is its radical still to come?
    def reach(waiting, o):
        mine = H(o)[0] == "root"
        waiting = waiting or (mine and not on(o, "root"))
        return waiting and not on(o, "root"), int(waiting and not mine)

    def marked(o, label):
        return bool(o["marker"]) and o["marker"][0] == label

    # state: is a radical H longer than one mora, and how much of what the rule looks for has gone by?
    def one_mora(looks_for, enough):
        def step(state, _, o):
            long, seen = state
            return (long or H(o) == ("root", False), min(seen + looks_for(o), enough)), 0

        return correspondence((False, 0), step, lambda i: None, lambda s: int(s[0] and s[1] == enough))

    rivals = {
        "short_with_aga": one_mora(lambda o: marked(o, "aga"), 1),
        "short_with_three_suffix_moras": one_mora(lambda o: on(o, "suf"), 3),
        "short_in_focused_past": one_mora(lambda o: marked(o, "focus"), 1),
    }
    constraints = {
        **({short: rivals[short]} if short else {}),
        # Each input H is at most one output H, and no H is new.
        "one_each": correspondence((frozenset(), frozenset()), copies, sees, lambda s: len(s[1] - s[0])),
        "not_initial": machine(True, lambda first, o: (False, int(first and bool(o["tone"])))),
        # A word that had an H still has one.
        "some_H": count(lambda ins, outs: int(bool(ins) and not outs)),
        "stay_in_stem": per_slot(lambda i, o: int(H(o)[0] in stem and not on(o, "om", *stem))),
        "not_rightward": correspondence(frozenset(), rightward, sees),
        "keep_H": count(lambda ins, outs: len(ins - outs)),
        # A radical H begins and ends on the first mora of a foot.
        "radical_on_feet": correspondence((None, False), lambda s, _, o: feet(s, o), lambda i: None, lambda s: int(s[1])),
        "suffix_not_on_first_om": machine(0, first_om),
        # A suffixal H is not on the radical within the first three moras of the word.
        "suffix_not_early": machine(0, early),
        # A stem H is as near as possible to the start of the first object marker.
        "to_om": machine(0, lag),
        # A radical H covers every mora up to the first one of its radical.
        "reach_radical": machine(False, reach),
        "short": per_slot(lambda i, o: int(bool(o["tone"]))),
        # An H is not far from where it was.
        "near": correspondence((frozenset(), frozenset()), displaced, sees),
    }
    constraints = {n: c for n, c in constraints.items() if n not in without}
    tones = [None, "H@neg", "H@tm", *(f"H@{m}" for m in stem)]
    tiers = {"tone": tones, "syllable": ["s"], "morph": ["neg", "inf", "sm", "tm", "om", "root", "suf"]}
    tiers["marker"] = [None, "aga", "focus"]
    return FragmentGrammar(tiers, {"tone": tones}, constraints, owners={"tone": "morph"}, whole=False)


_KINYARWANDA = (
    "one_each", "not_initial", "some_H", "stay_in_stem", "not_rightward", "keep_H", "radical_on_feet",
    "suffix_not_on_first_om", "suffix_not_early", "to_om", "reach_radical", "short", "near",
)  # fmt: skip

# Analysis name: the constraint it puts on top of _KINYARWANDA. Three rival reasons for the same four forms.
_SHORT = {
    "aga": "short_with_aga",
    "suffix-length": "short_with_three_suffix_moras",
    "tense": "short_in_focused_past",
}


class _Models(Mapping):
    """{evidence folder: {analysis name: Analysis}}. A language's grammars are built when first asked for."""

    def __init__(self, builders):
        self._builders, self._built = builders, {}

    def __getitem__(self, folder):
        if folder not in self._built:
            self._built[folder] = self._builders[folder]()
        return self._built[folder]

    def __iter__(self):
        return iter(self._builders)

    def __len__(self):
        return len(self._builders)


@cache
def models():
    """The listed analyses, shared by everything in the process: do not change them."""
    return _Models({
        "western-bade": lambda: {
            "any-link": Analysis(
                "H on a voiced onset and L on a voiceless one are always marked. A simplified "
                "relative of Lee's (2009) analysis, not a copy of it",
                _bade(derived_only=False),
                _BADE,
                frozenset({"26d"}),
            ),
            "derived-link": Analysis(
                "The same as any-link, but only tones that changed count", _bade(derived_only=True), _BADE
            ),
        },
        "itunyoso-triqui": lambda: {
            "foot": Analysis(
                "Tone 1 spreads as far as it can, 4 only within the final foot, and 3 fills the rest. "
                "Built here from DiCanio's description, not a published ranking",
                _triqui(),
                _TRIQUI,
            )
        },
        "tsonga": lambda: {
            "depressor": Analysis(
                "H spreads right to the second-to-last syllable unless it would run through a depressor onset. "
                "A simplified relative of Lee's (2009) analysis, not a copy of it",
                _tsonga(),
                _TSONGA,
            )
        },
        "fuzhou-min": lambda: {
            "one-step": Analysis(
                "Inside a word, a syllable with a loose tone moves its vowel one step towards the tight end. "
                "The steps are Jiang-King's (1996) tight and loose pairs; the constraints are ours, not hers",
                _fuzhou(),
                _FUZHOU,
            )
        },
        "copperbelt-bemba": lambda: {
            "bounded": Analysis(
                "H spreads as far right as it can. Unless it is the last H of a word that ends its phrase, "
                "it stops at the first mora of the syllable after the next mora. An initial vowel loses its H to "
                "that spread unless its word is the last. Built here from Bickmore and Kula's rules, not a "
                "published ranking, with three of Kula and Bickmore's (2015) constraints. noun_end is tentative: it "
                "was made to fit three nouns that hold back at the end of an utterance, and the next noun entered, "
                "in KB15-26a, does not. No ranking of these constraints gives BK13-9",
                _bemba(full=True),
                _BEMBA_FULL,
                frozenset({"BK13-9", "KB15-26a"}),
            )
        },
        "paraguayan-guarani": lambda: {
            "any-target": Analysis(
                "Any oral syllable before a trigger counts, stressed or not. Fails where a stressed oral "
                "syllable stops the spread part of the way. Built here, not a published ranking",
                _guarani(unstressed_only=False),
                _GUARANI,
                frozenset({"CS23-26a", "E20-44d"}),
            ),
            "unstressed-target": Analysis(
                "The same as any-target, but only unstressed oral syllables count. Built here from Cabrera Sanchez's and "
                "Estigarribia's descriptions, not a published ranking",
                _guarani(unstressed_only=True),
                _GUARANI,
            ),
        },
        "uyghur": lambda: {
            "input-trigger": Analysis(
                "A suffix vowel agrees with the last front or back vowel of the input, even one that was raised to i "
                "or e. Without such a vowel it is front after a velar, and otherwise back. Built here from the "
                "description of Mayer, McCollum and Eziz, not a published ranking",
                _uyghur(heard=False),
                _UYGHUR,
                # Roots that take the suffix their own sounds do not lead to: four with only i and e, the verb of iz
                # "trace", and three where a uvular wins over the vowel. Then two suffixes with a front vowel of
                # their own. No label for them pays (lit/language-log.md, round 1).
                _UYGHUR_ODD,
            ),
            "output-trigger": Analysis(
                "The same as input-trigger, but a suffix vowel agrees with the last front or back vowel that is "
                "heard. Fails after most raised vowels",
                _uyghur(heard=True),
                _UYGHUR,
                _UYGHUR_ODD | {"p18b", "p19a", "37f", "37h"},
            ),
        },
        "tlingit": lambda: {
            "clash": Analysis(
                "A suffix is not H after an H. It gives way to an ordinary stem, but a few relational nouns and the "
                "pronoun á give way to it. Built here from Crippen's forms, not a published ranking",
                _tlingit(without=("closed",)),
                tuple(n for n in _TLINGIT if n != "closed"),
                frozenset({"5a"}),  # tú- loses its H here and keeps it in 51a.
            )
        },
        "tlingit-dictionary": lambda: {
            "clash": Analysis(
                "The same as the grammar for the other Tlingit list, but a suffix that ends in a consonant keeps its H even after an ordinary stem. "
                "Built here from the dictionary's paradigms, not a published ranking",
                _tlingit(),
                _TLINGIT,
                # tú keeps its H in every other form. The source prints this one differently elsewhere.
                frozenset({"tú-dáx̱"}),
            )
        },
        "kinyarwanda": lambda: {
            "owned": Analysis(
                "Each H is linked to the morpheme it belongs to, and constraints are stated on those links. "
                "Built here to fit these forms, not a published ranking",
                _kinyarwanda(),
                _KINYARWANDA,
                # Four verbs with three object markers keep the H on one mora. The analyses below say why, three ways.
                frozenset({"15s-3", "15l-3", "19Hs-3", "19Hl-3"}),
            ),
            **{
                name: Analysis(
                    f"The same as owned, but a radical's H keeps to one mora {when}. "
                    "Built here after seeing the four forms it fixes, not a published ranking",
                    _kinyarwanda(short=_SHORT[name]),
                    (_SHORT[name], *_KINYARWANDA),
                )
                for name, when in (
                    ("aga", "in a word that ends in -aga"),
                    ("suffix-length", "in a word whose suffixes have three moras or more"),
                    ("tense", "in the two focused past tenses"),
                )
            },
        },
    })
