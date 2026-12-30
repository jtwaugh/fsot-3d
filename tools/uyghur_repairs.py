"""Price the repairs and the cut-down grammars tried for Uyghur (lit/language-log.md, round 1).

python3 tools/uyghur_repairs.py     about half a minute, on four cores

A repair adds a constraint, and perhaps a label on roots, to one of the two listed grammars. A cut-down grammar
leaves constraints out, and may also do without the label for raised vowels. Totals are in bits, as in score.py."""

import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import evidence
import labels
import score
import templates

sys.path.insert(0, str(evidence.ROOT / "src"))
from fsot import models as M  # noqa: E402
from fsot.fragments import Fragment, FragmentGrammar, Machine, correspondence, per_slot  # noqa: E402

FRONT = "biz bilim welsipit ʃehit izli".split()  # only i and e, yet a front suffix
UVULAR = "tæstiq tæʃwiq tætqiq".split()  # a front vowel, yet a back suffix
# only i and e, and a back suffix
HIDDEN = "sir din hejt peʔil tip iz etiz deŋiz zemin semiz qiz jiʁin beliq peqir".split()
# The two one-label grammars found by lit/leftovers/search.py uyghur: one side of each set of forms that have
# the same rows and different outputs.
BACK = "sir din hejt peʔil tip iz etiz deŋiz zemin semiz".split()  # only i and e, a back suffix, no uvular
ONE_A = BACK + "mæntiq æqil".split()  # and the two where a front vowel wins over a uvular
ONE_B = BACK + UVULAR
FORMS = [f for f in evidence.load(evidence.ROOT / "evidence/uyghur/forms.toml")[1] if "fragment" in f]
ROOTS = {labels.plain(f["printed"].split("-")[0]) for f in FORMS}
RAISED = labels.price("uyghur", labels.MADE["uyghur"][0])


def total(heard, constraints, statements, tiers=None, forms=FORMS, label=0.0):
    """(total, forms missed) for a grammar with these constraints, highest ranked first."""
    base, names = M._uyghur(heard), tuple(constraints)
    old = {t: base.labels[t] for t in base.tiers}
    grammar = FragmentGrammar(old | (tiers or {}), {"back": [None, "F", "B"]}, constraints)
    templates.OWN["uyghur", "trial"] = statements
    try:
        s = score.score(M.Analysis("", grammar, names), forms, "back", "uyghur", "trial", shuffles=0, old=False)
    finally:
        del templates.OWN["uyghur", "trial"]
    order = score.ot(grammar.grammar, *names)
    missed = sum(not evidence.attested(grammar.optimum(f["fragment"], order)[1], f, "back") for f in forms)
    return s.grammar("template") + s.left + label, missed


def listed(heard):
    st = dict(templates.STATEMENTS["uyghur"])
    return dict(M._uyghur(heard).constraints), st | (templates.OWN["uyghur", "output-trigger"] if heard else {})


def has(slot, tier, label):
    return slot[tier] is not None and slot[tier][0] == label


def after(trigger, value):
    """No output vowel with this value after a slot where trigger holds."""
    return Machine(False, lambda met, o: (met or trigger(o), int(met and has(o, "back", value))))


def next_to(trigger, value):
    """No output vowel with this value right after a slot where trigger holds."""
    return Machine(False, lambda met, o: (trigger(o), int(met and has(o, "back", value))))


def marked(label, value):
    statement = [("after", f"extra:{label}", f"out.back:{value}")]
    return after(lambda o: has(o, "extra", label), value), statement


def on_roots(marks):
    def row(f):
        mark = marks.get(labels.plain(f["printed"].split("-")[0]), ".")
        return " ".join([mark] + ["."] * (len(f["back"].split()) - 1))
    return row


def on_suffixes(f, mark="."):
    n, stem = len(f["back"].split()), f["printed"].split("-")[0]
    k = 1 if stem == "izli" else sum(c in "yøæuoɑie" for c in stem)
    return " ".join(mark * k + "s" * (n - k))


def on_both(roots):
    """o on every root slot of these roots, s on every suffix slot."""
    return lambda f: on_suffixes(f, "o" if labels.plain(f["printed"].split("-")[0]) in roots else ".")


def repair(heard, row, added, cost=0.0, drop=(), order=None):
    """added: {name: (constraint, statement, the constraint it goes above, or None for the bottom)}
    order: the whole ranking, if the old constraints move too."""
    constraints, statements = listed(heard)
    names = [n for n in constraints if n not in drop]
    for n, (c, s, above) in added.items():
        constraints[n], statements[n] = c, s
        names.insert(names.index(above) if above else len(names), n)
    if order:
        assert sorted(order.split()) == sorted(names)
        names = order.split()
    old = ("back", "open", "dorsal", "raised")
    forms = [f | {"fragment": Fragment.parse({t: f[t] for t in old} | {"extra": row(f)})} for f in FORMS]
    used = sorted({x for f in forms for x in row(f).split()} - {"."})
    labels.GIVEN.setdefault("uyghur", {})["extra"] = "charged here"
    return total(heard, {n: constraints[n] for n in names}, statements, {"extra": [None, *used]}, forms, RAISED + cost)


def repairs(heard):
    bits = lambda roots: labels.subset(len(roots), len(ROOTS))  # noqa: E731
    front, uvular = (*marked("f", "B"), "no_front"), (*marked("u", "F"), "harmony")
    f, u, b = dict.fromkeys(FRONT, "f"), dict.fromkeys(UVULAR, "u"), dict.fromkeys(HIDDEN, "b")
    velar = after(lambda o: has(o, "extra", "s") and has(o, "dorsal", "K"), "B")
    no_back = per_slot(lambda i, o: int(has(o, "back", "B")))
    yield "label the front-taking roots", repair(heard, on_roots(f), {"front": front}, bits(FRONT))
    yield "label the uvular roots", repair(heard, on_roots(u), {"uvular": uvular}, bits(UVULAR))
    yield "both labels", repair(heard, on_roots(f | u), {"front": front, "uvular": uvular}, bits(FRONT) + bits(UVULAR))
    yield "a velar in a suffix wins", repair(
        heard, on_suffixes, {"suffix_velar": (velar, [("after", "dorsal:K & extra", "out.back:B")], "harmony")})
    yield "a hidden back vowel, front by default", repair(
        heard, on_roots(b), {"hidden": (*marked("b", "F"), None), "no_back": (no_back, [("no", "out.back:B")], None)},
        bits(HIDDEN), drop=("velar", "no_front"))
    if heard:  # the search found no one-label grammar for output-trigger
        return
    odd = lambda o: has(o, "extra", "o")  # noqa: E731
    suffix_velar = (next_to(lambda o: has(o, "extra", "s") and has(o, "dorsal", "K"), "B"),
                    [("next", "dorsal:K & extra:s", "out.back:B")], None)
    uvular = correspondence(False, lambda met, seen, o: (seen is None and has(o, "dorsal", "Q") and not odd(o),
                                                         int(met and has(o, "back", "F"))), lambda i: i["back"] and i["back"][0])
    yield "one label, 12 roots, three constraints", repair(heard, on_both(ONE_A), {
        "uvular": (uvular, [("next", "!in.back & dorsal:Q & !extra:o", "out.back:F")], None),
        "suffix_velar": suffix_velar,
        "plain_front": (next_to(lambda o: not odd(o), "B"), [("next", "!extra:o", "out.back:B")], None),
    }, bits(ONE_A), order="keep fill raise uvular suffix_velar harmony velar plain_front no_front")
    yield "one label, 13 roots, three constraints", repair(heard, on_both(ONE_B), {
        "odd_back": (next_to(odd, "F"), [("next", "extra:o", "out.back:F")], None),
        "suffix_velar": suffix_velar,
        "plain_front": (next_to(lambda o: o["dorsal"] is None, "B"), [("next", "!dorsal", "out.back:B")], None),
    }, bits(ONE_B), order="keep fill raise odd_back suffix_velar harmony velar plain_front no_front")


def cut_down(heard, raised):
    constraints, statements = listed(heard)
    if not raised:
        del constraints["raise"]
        constraints["keep"] = per_slot(lambda i, o: int(o["open"] is None and i["back"] != o["back"]))
        constraints["fill"] = per_slot(lambda i, o: int(o["open"] is not None and o["back"] is None))
        statements |= {"keep": [("no", "!open & !back~")], "fill": [("no", "open & !out.back")]}
    for k in range(4):
        for drop in combinations(constraints, k):
            left = {n: c for n, c in constraints.items() if n not in drop}
            yield (*total(heard, left, statements, label=RAISED if raised else 0.0), tuple(left))


def part(job):
    heard, what = job
    if what == "listed":
        return total(heard, *listed(heard), label=RAISED)
    if what == "repairs":
        return list(repairs(heard))
    return sorted(cut_down(heard, what == "with"))[:4]


def main():
    if not {*FRONT, *UVULAR, *HIDDEN, *ONE_A} <= ROOTS:
        raise ValueError("a listed root is not in the forms")
    print(f"{len(FORMS)} forms, {len(ROOTS)} roots. The label for raised vowels costs {RAISED:.0f} bits\n")
    jobs = [(heard, what) for what in ("with", "without", "repairs", "listed") for heard in (False, True)]
    with ProcessPoolExecutor(4) as pool:
        done = dict(zip(jobs, pool.map(part, jobs)))
    for heard, name in ((False, "input-trigger"), (True, "output-trigger")):
        start, missed = done[heard, "listed"]
        print(f"{name}: {start:.0f} bits, {missed} missed")
        for what, (t, m) in done[heard, "repairs"]:
            print(f"  {what:40}{t:5.0f} ({t - start:+.0f}), {m} missed")
        for raised in ("with", "without"):
            print(f"  cut down, {raised} the raised label:")
            for t, m, names in done[heard, raised]:
                print(f"    {t:5.0f}, {m:2} missed: {' '.join(names)}")


if __name__ == "__main__":
    main()
