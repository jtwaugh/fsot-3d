"""Constraint models of the languages in evidence/ (SPEC 7). Data stays out of this file."""

from dataclasses import dataclass

from .fragments import Fragment, FragmentGrammar, banned_fragments, per_slot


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


def models():
    """{evidence folder: {analysis name: Analysis}}"""
    return {
        "western-bade": {
            "any-link": Analysis(
                "H on a voiced onset and L on a voiceless one are always marked. A simplified "
                "relative of Lee's (2009) analysis, not a copy of it",
                _bade(derived_only=False),
                _BADE,
                frozenset({"26d"}),
            ),
            "derived-link": Analysis(
                "The same, but only tones that changed count", _bade(derived_only=True), _BADE
            ),
        }
    }
