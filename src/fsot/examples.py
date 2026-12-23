"""Named grammars used by tests and claim cards."""

from .grammar import Grammar, Markedness, banned, edit_faith


def thesis_ab():
    """The {A, B} grammar of the 2018 thesis."""
    return Grammar(
        ("dep", "max", "no_aa", "no_abab"),
        edit_faith("AB", max_="max", dep="dep"),
        {"no_aa": banned("AB", "AA"), "no_abab": banned("AB", "ABAB")},
    )


def kinyarwanda():
    """The thesis tone grammar. The 2018 code filtered bad shapes after the fact, so they
    could still knock out other candidates; here GEN never produces them."""
    out = "LMH.#><|"
    pairs = {(c, c): {} for c in "LH.#><|"}
    pairs.update({("", t): {"dep": 1} for t in "LMH"})
    pairs.update({(c, ""): {"max": 1} for c in "LH."})
    pairs.update({("H", "L"): {"tf": 2}, ("L", "H"): {"tf": 2}, ("H", "M"): {"tf": 1}, ("L", "M"): {"tf": 1}})
    triples = [a + b + c for a in "LMH" for b in "LMH" for c in "LMH"]
    return Grammar(
        ("max", "dep", "tf", "pfl", "ar"),
        pairs,
        {"pfl": banned(out, "H<", "M<"), "ar": banned(out, "LH", "L.H", "L#H")},
        forbidden=(*triples, "..", ">.", ".<", "#.", ".#", "#<", ">#"),
    )


def ot_majority():
    """AGREE and IDENT with substitution only: majority rule under OT."""
    return Grammar(("agree", "id"), edit_faith("ab", ident="id"), {"agree": banned("ab", "ab", "ba")})


def mode_majority():
    """One violation for each segment that differs from the first one. Three states, not local."""
    delta = {
        "": {"a": ("a", 0), "b": ("b", 0)},
        "a": {"a": ("a", 0), "b": ("a", 1)},
        "b": {"a": ("b", 1), "b": ("b", 0)},
    }
    return Grammar(("mode", "id"), edit_faith("ab", ident="id"), {"mode": Markedness("", delta)})
