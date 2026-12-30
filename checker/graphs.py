"""Independent check of SPEC 6 and the models of Western Bade, Itunyoso Triqui, Tsonga,
Fuzhou, Copperbelt Bemba, Paraguayan Guarani, Tlingit and Kinyarwanda. Imports nothing from src/fsot.

Graphs are lists of elements (label, first slot, last slot), never symbol strings. Every
output graph is enumerated, and constraints are read off the elements."""

from functools import lru_cache


def tier_graphs(n, labels, empty=False):
    """Every way to lay labelled, unbroken, ordered elements on n slots."""
    if n == 0:
        return [[]]
    out = [g for g in tier_graphs(n - 1, labels, empty)] if empty else []
    for size in range(1, n + 1):
        for rest in tier_graphs(n - size, labels, empty):
            out += [rest + [(l, n - size, n - 1)] for l in labels]
    return out


def contour_graphs(n, labels, empty=False):
    """The same, but a slot may carry two elements if their labels differ. Built by laying down
    one element at a time and counting how many each slot carries."""
    out, todo = [], [[]]
    while todo:
        g = todo.pop()
        load = [sum(a <= k <= b for _, a, b in g) for k in range(n)]
        if empty or all(load):
            out.append(g)
        for first in range(g[-1][2] if g else 0, n):
            if load[first] == 2 or not (empty or all(load[:first])):
                continue
            for l in labels:
                if load[first] == 0 or g[-1][0] != l:
                    todo += [g + [(l, first, last)] for last in range(first, n)]
    return out


def heard(graph, n):
    """What each slot carries, in the notation of 'out'."""
    return tuple("/".join(l for l, a, b in graph if a <= k <= b) or "." for k in range(n))


def read(row):
    """Elements of a row in the evidence notation."""
    out = []
    for k, cell in enumerate(row.split()):
        for c in cell.split("/"):
            if c == "-":
                out[-1] = (out[-1][0], out[-1][1], k)
            elif c != ".":
                out.append((c, k, k))
    return out


def carrier(graph, k):
    return next((e for e in graph if e[1] <= k <= e[2]), None)


def tier_runs(graph, pattern):
    seq = [e[0] for e in graph]
    return sum(seq[i : i + len(pattern)] == list(pattern) for i in range(len(seq)))


def bade(tone, laryngeal, phrase, out, derived_only):
    """Violations: anchor, edge, no_H_on_voiced, no_L_on_voiceless, ocp, no_L, ident, relink."""
    slots = range(max(e[2] for e in tone) + 1)
    was = [carrier(tone, k)[0] for k in slots]
    now = [carrier(out, k)[0] for k in slots]
    begins, began = {e[1] for e in out}, {e[1] for e in tone}
    kept = [k for k in slots if was[k] == now[k]]

    def linked(label, onset):
        hit = [k for _, a, b in out for k in range(a, b + 1) if now[k] == label and (onset, k, k) in laryngeal]
        return sum(not (derived_only and was[k] == label) for k in hit)

    return (
        sum(was[a] != l for l, a, _ in out),
        sum(k in began and k not in begins and any(p[1] == k for p in phrase) for k in kept),
        linked("H", "D"),
        linked("L", "T"),
        sum(x[0] == y[0] == "H" and x[2] + 1 == y[1] for x, y in zip(out, out[1:])),
        now.count("L"),
        len(was) - len(kept),
        sum((k in began) != (k in begins) for k in kept),
    )


def triqui(tone, syllable, out):
    """Violations: realize, no_4_outside_foot, spread_1, no_rise, few, ident, default, no_3."""
    slots = range(max(e[2] for e in syllable) + 1)
    now = [carrier(out, k)[0] for k in slots]
    was = [(carrier(tone, k) or (None,))[0] for k in slots]
    origins = [0] + [e[1] for e in tone]
    seams = list(zip(out, out[1:]))
    final = [(a, b) for l, a, b in syllable if l == "s"]
    return (
        sum(e[0] not in now[since : e[1] + 1] for e, since in zip(tone, origins)),
        sum(now[k] == "4" for l, a, b in syllable if l == "x" for k in range(a, b + 1)),
        sum(y[0] == "1" and x[2] > x[1] for x, y in seams),
        sum(x[0] < y[0] and any(a < y[1] <= b for a, b in final) for x, y in seams),
        len(out),
        sum(w is not None and w != o for w, o in zip(was, now)),
        sum(e[0] != "3" for e in out),
        now.count("3"),
    )


def tsonga(tone, laryngeal, out, n):
    """Violations: anchor, no_fusion, ocp, no_H_through_depressor, spread, no_contour, ident."""

    def on(graph, k):
        return [l for l, a, b in graph if a <= k <= b]

    depressors = {k for _, a, b in laryngeal for k in range(a, b + 1)}
    begins = {(l, a) for l, a, _ in out}
    return (
        sum(l not in on(tone, a) for l, a, _ in out),
        sum(l in on(out, a) and (l, a) not in begins for l, a, _ in tone),
        tier_runs(out, "HH"),
        sum(l == "H" and a < k <= b for l, a, b in out for k in depressors),
        sum("H" not in on(out, k) for k in range(n - 1)),
        sum(len(on(out, k)) == 2 for k in range(n)),
        sum(l not in on(out, k) for k in range(n) for l in on(tone, k)),
    )


def tight_loose(final):
    """(series, steps from its tight end) of a Fuzhou final, worked out from its letters. The glottal stop is ignored."""
    if final in ("i", "ei"):
        return "i", "i ei".split().index(final)
    if final.strip("ŋ") in ("u", "ou"):
        return "u" + final[len(final.strip("ŋ")) :], int("o" in final)
    if final in ("uo", "wɔ"):
        return "uo", int(final == "wɔ")
    if final[0] in "yø" or final[:2] in ("ɔy", "oi"):
        return "yŋ" if "ŋ" in final else "y", {"y": 0, "ø": 1}.get(final[0], 2)
    lax = {"ɔ": "o", "ɑ": "a", "iɑŋ": "iaŋ", "ɑiŋ": "eiŋ"}
    return lax.get(final, final), int(final in lax)


def fuzhou(tone, vowel, word, out):
    """Violations: series, one_step, no_glottal_inside, tight_inside, ident."""
    n = max(e[2] for e in out) + 1
    was, now = ([carrier(g, k) for k in range(n)] for g in (vowel, out))
    inside = [k for k in range(n - 1) if not any(e[1] == k + 1 for e in word)]
    old, new = ([tight_loose(e[0]) for e in row] for row in (was, now))
    return (
        sum(a[0] != b[0] for a, b in zip(old, new)),
        sum(abs(a[1] - b[1]) == 2 for a, b in zip(old, new)),
        sum("ʔ" in now[k][0] for k in inside),
        sum(new[k][1] for k in inside if len(carrier(tone, k)[0]) == 3),
        sum(a[0] != b[0] or (a[1] == k) != (b[1] == k) for k, (a, b) in enumerate(zip(was, now))),
    )


def bemba(tone, syllable, word, phrase, out):
    """Violations: keep, bounded, cross_word, double, ocp, nonfinal, spread."""
    n = word[-1][2] + 1
    was = {k for _, a, b in tone for k in range(a, b + 1)}
    now = {k for _, a, b in out for k in range(a, b + 1)}
    begins, began = {e[1] for e in out}, {e[1] for e in tone}
    syllables, words, phrases = ({e[1] for e in t} for t in (syllable, word, phrase))
    doubled, reach = set(), set(words)
    for k in was:
        end = next(b for _, a, b in word if a <= k <= b)
        if k + 1 not in was and k < end:
            doubled.add(k + 1)
            stop = min([s for s in syllables if s > k + 1] + [end])
            reach |= set(range(k + 1, min(stop, end) + 1))
    far = 0
    for _, a, b in word:
        # Stretches of the word between its input Hs. The last one is free if the phrase ends there.
        stops = [k for k in range(a, b + 1) if k in was]
        for first, stop in zip([a] + [k + 1 for k in stops], stops + [b + 1]):
            free = stop == b + 1 and (stop == n or stop in phrases)
            far += not free and any(k in now and k not in reach for k in range(first, stop))
    return (
        sum((k in begins) != (k in began) or (k in was and k not in now) for k in range(n)),
        far,
        sum(k - 1 in now and k not in now for k in words),
        len(doubled - now),
        sum(k in begins and k - 1 in now and k not in words for k in range(n)),
        sum(k - 1 in now - begins and k not in phrases for k in words),
        n - len(now),
    )


def bemba_full(tone, syllable, word, phrase, iphrase, vowel, last, noun, out):
    """Violations: bounded, cross_word, crisp_edge, second_half, noun_end, double, quiet_start, late_start,
    initial_vowel, keep, one_mora, ocp, nonfinal, spread."""
    keep, bounded, _, double, *rest = bemba(tone, syllable, word, phrase, out)
    was, now, vowels, final = ({k for _, a, b in g for k in range(a, b + 1)} for g in (tone, out, vowel, last))
    begins = {a for _, a, _ in out}
    # Moras that an H reaches from the left.
    reached = {k for _, a, b in out for k in range(a + 1, b + 1)}
    inside = {k for _, a, b in syllable for k in range(a + 1, b + 1)}
    end = word[-1][2]
    seams = {a for _, a, _ in iphrase}
    ends_in_noun = any(b == end and was & set(range(a, b + 1)) for _, a, b in noun)
    return (
        bounded,
        sum(a - 1 in now and a not in now and a not in seams for _, a, _ in word),
        len(seams & reached),
        sum(k in now - was and k + 1 in was for k in inside),
        int(ends_in_noun and end in now - was),
        double,
        sum(a > 0 and a in now and a - 1 not in was | reached for _, a, _ in word),
        len({k + 1 for k in begins - was} & was),
        len((now & vowels) - final),
        keep,
        sum(a == b for _, a, b in out),
        *rest,
    )


def bemba_near(tone, n, most):
    """The output graphs with at most this many keep violations, built slot by slot."""
    was, began = {k for _, a, b in tone for k in range(a, b + 1)}, {a for _, a, _ in tone}
    todo = [([], 0)]
    for k in range(n):
        grown = []
        for g, bad in todo:
            options = [(g, False, False), (g + [("H", k, k)], True, True)]
            if g and g[-1][2] == k - 1:
                options.append((g[:-1] + [("H", g[-1][1], k)], False, True))
            for new, starts, covered in options:
                cost = bad + (starts != (k in began) or (k in was and not covered))
                if cost <= most:
                    grown.append((new, cost))
        todo = grown
    return [g for g, _ in todo]


def guarani(nasal, onset, stress, domain, out, unstressed_only):
    """Violations: keep_stressed, spread_from_vowel, spread_from_onset, ident."""
    was, now = ({k for _, a, b in g for k in range(a, b + 1)} for g in (nasal, out))
    changed = was ^ now
    stressed = {e[1] for e in stress}
    exempt = now | stressed if unstressed_only else now
    # The oral slots that count and have a next slot in their own domain, each given by that next slot.
    after_oral = {k for _, a, b in domain for k in range(a + 1, b + 1) if k - 1 not in exempt}
    return (
        len(changed & stressed),
        len(after_oral & now),
        len(after_oral & {e[1] for e in onset}),
        len(changed),
    )


def tlingit(tone, morph, out):
    """Violations in the order stem, closed, clash, suffix, ident."""
    changed = {"n": 0, "b": 0, "o": 0, "c": 0}
    clashes = 0
    for kind, first, last in morph:
        for k in range(first, last + 1):
            changed[kind] += carrier(tone, k)[0] != carrier(out, k)[0]
        if kind in "oc" and first > 0:
            clashes += carrier(out, first - 1)[0] == carrier(out, first)[0] == "H"
    return changed["n"], changed["c"], clashes, changed["o"] + changed["c"], sum(changed.values())


def owned(tone, morph):
    """Each input element with the label of the morph element it starts on in place of its own."""
    return [(carrier(morph, a)[0], a, b) for _, a, b in tone]


def kinyarwanda(before, morph, after):
    """before and after hold (owner, first, last). Violations in the order one_each, not_initial, some_H,
    stay_in_stem, not_rightward, keep_H, radical_on_feet, suffix_not_on_first_om, suffix_not_early,
    to_om, reach_radical, short, near."""
    n = morph[-1][2] + 1
    home, place = {}, {}
    for spots, graph in ((home, before), (place, after)):
        for x, a, _ in graph:
            spots.setdefault(x, a)
    lost, new = home.keys() - place.keys(), place.keys() - home.keys()
    covered = [(x, k) for x, a, b in after for k in range(a, b + 1)]
    kind = [carrier(morph, k)[0] for k in range(n)]
    skip = next((k for k in range(n) if kind[k] != "neg"), n)
    ends = [k for x, a, b in after if x == "root" for k in (a, b)]
    om = next((e for e in morph if e[0] == "om"), None)
    lag = 0
    if om:
        lag = min([k for x, k in covered if x in ("root", "suf") and k >= om[1]], default=n) - om[1]
    radical = {k for x, k in covered if x == "root"}
    gap = set()
    for j in radical:
        if kind[j] != "root":
            goal = next((k for k in range(j, n) if kind[k] == "root"), n - 1)
            gap |= set(range(j, goal + 1)) - radical
    return (
        len(after) - len(place) + len(new),
        sum(a == 0 for _, a, _ in after),
        int(bool(home) and not place),
        sum(x in ("root", "suf") and kind[k] not in ("om", "root", "suf") for x, k in covered),
        sum(x in home and k > home[x] for x, k in covered),
        len(lost),
        sum(k >= skip and (k - skip) % 2 for k in ends),
        sum(x == "suf" and om is not None and om[1] <= k <= om[2] for x, k in covered),
        sum(x == "suf" and k < 3 and kind[k] == "root" for x, k in covered),
        lag,
        len(gap),
        len(covered),
        sum(abs(home.get(x, n) - place.get(x, n)) for x in home.keys() | place.keys()),
    )


def uyghur(back, opened, dorsal, raised, out, n, heard):
    """Violations: keep, fill, raise, harmony, velar, no_front."""
    was, now = ({k: l for l, a, b in g for k in range(a, b + 1)} for g in (back, out))
    opened, raised = ({e[1] for e in g} for g in (opened, raised))
    velars = [a for l, a, _ in dorsal if l == "K"]
    if heard:
        row = [l for l, _, _ in sorted(out, key=lambda e: e[1])]
        clashes = sum(x != y for x, y in zip(row, row[1:]))
    else:
        clashes = 0
        for k, l in now.items():
            before = [was[j] for j in range(k) if j in was]
            clashes += len({*before[-1:], *([was[k]] if k in was else [])} - {l})
    return (
        sum(was.get(k) != now.get(k) for k in range(n) if k not in opened | raised),
        len(opened - raised - set(now)),
        len(raised & set(now)),
        clashes,
        sum(l == "B" and any(v < k for v in velars) for k, l in now.items()),
        sum(l == "F" for l in now.values()),
    )


def tabulate(n, labels, count):
    """{violations: set of output label rows} over every fully toned output graph."""
    out = {}
    for g in tier_graphs(n, labels):
        out.setdefault(count(g), set()).add(tuple(carrier(g, k)[0] for k in range(n)))
    return out


def bade_table(form, derived_only):
    tone, lar, phrase = (read(form[t]) for t in ("tone", "laryngeal", "phrase"))
    return tabulate(len(form["tone"].split()), "HL", lambda g: bade(tone, lar, phrase, g, derived_only))


def triqui_table(form):
    tone, syllable = read(form["tone"]), read(form["syllable"])
    return tabulate(len(form["tone"].split()), "1234", lambda g: triqui(tone, syllable, g))


def tsonga_table(form):
    tone, laryngeal, n = read(form["tone"]), read(form["laryngeal"]), len(form["tone"].split())
    out = {}
    for g in contour_graphs(n, "HL"):
        out.setdefault(tsonga(tone, laryngeal, g, n), set()).add(heard(g, n))
    return out


def fuzhou_table(form, finals):
    tone, vowel, word = (read(form[t]) for t in ("tone", "vowel", "word"))
    return tabulate(len(form["tone"].split()), finals, lambda g: fuzhou(tone, vowel, word, g))


def bemba_table(form, most=None):
    """With empty slots there are about 2.6^n graphs. most: only the graphs with at most this many keep
    violations. A form with a vowel row is scored by bemba_full, any other by bemba."""
    count, tiers = bemba, ["tone", "syllable", "word", "phrase"]
    if "vowel" in form:
        count, tiers = bemba_full, tiers + ["iphrase", "vowel", "last", "noun"]
    tone, *rest = (read(form[t]) for t in tiers)
    n = len(form["tone"].split())
    graphs = tier_graphs(n, "H", empty=True) if most is None else bemba_near(tone, n, most)
    out = {}
    for g in graphs:
        out.setdefault(count(tone, *rest, g), set()).add(heard(g, n))
    return out


def guarani_table(form, unstressed_only):
    tiers, n = [read(form[t]) for t in ("nasal", "onset", "stress", "domain")], len(form["nasal"].split())
    out = {}
    for g in tier_graphs(n, "N", empty=True):
        out.setdefault(guarani(*tiers, g, unstressed_only), set()).add(heard(g, n))
    return out


def uyghur_table(form, heard_only):
    tiers, n = [read(form[t]) for t in ("back", "open", "dorsal", "raised")], len(form["back"].split())
    out = {}
    for g in tier_graphs(n, "FB", empty=True):
        out.setdefault(uyghur(*tiers, g, n, heard_only), set()).add(heard(g, n))
    return out


def tlingit_table(form, closed=True):
    """closed=False leaves out that constraint."""
    tone, morph = read(form["tone"]), read(form["morph"])

    def count(g):
        v = tlingit(tone, morph, g)
        return v if closed else v[:1] + v[2:]

    return tabulate(len(form["tone"].split()), "HL", count)


def kinyarwanda_short(form, why):
    """Is this a word where the rule keeps a radical's H to one mora? why: "aga", "suffix-length" or "tense"."""
    if why == "suffix-length":
        return sum(last - first + 1 for x, first, last in read(form["morph"]) if x == "suf") > 2
    return {"aga": "aga", "tense": "focus"}[why] in form["marker"].split()


def kinyarwanda_table(form, single=True, short=None):
    """{violations: set of output graphs}. single: only graphs with no one_each violation, which are
    those where each input H is one element or none. Otherwise every graph, for short words only.
    short: a rule of kinyarwanda_short, counted first."""
    morph = read(form["morph"])
    marked = short and kinyarwanda_short(form, short)
    before, n = owned(read(form["tone"]), morph), morph[-1][2] + 1
    if single:
        spans = [(a, b) for a in range(n) for b in range(a, n)]
        graphs = [[]]
        for x, _, _ in before:
            graphs += [
                g + [(x, a, b)] for g in graphs for a, b in spans if all(b < e[1] or e[2] < a for e in g)
            ]
        graphs = [sorted(g, key=lambda e: e[1]) for g in graphs]
    else:
        graphs = tier_graphs(n, ("neg", "tm", "root", "suf"), empty=True)
    out = {}
    for g in graphs:
        counts = kinyarwanda(before, morph, g)
        if short:
            counts = (int(bool(marked) and any(x == "root" and a < b for x, a, b in g)), *counts)
        out.setdefault(counts, set()).add(tuple(g))
    return out


def winners(profiles):
    """Every profile that wins under some ranking, by trying all rankings with shared prefixes."""
    size = len(next(iter(profiles)))

    @lru_cache(None)
    def rec(left, unused):
        if len(left) == 1 or not unused:
            return left
        found = frozenset()
        for c in unused:
            low = min(p[c] for p in left)
            found |= rec(frozenset(p for p in left if p[c] == low), unused - {c})
        return found

    return set(rec(frozenset(profiles), frozenset(range(size))))


def fitting_ranking(forms, table):
    """table(form) gives its profiles. A ranking (constraint indices, best first) that yields 'out' for every form, or None.
    Depth-first over rankings; a branch dies once some form has lost every attested output."""
    start = []
    for f in forms:
        t = table(f)
        start.append((t, {tuple(f["out"].split())}))
    size = len(next(iter(start[0][0])))
    dead = set()

    def rec(alive, order):
        if any(not any(t[p] == want for p in a) for a, (t, want) in zip(alive, start)):
            return None
        if len(order) == size:
            return order
        key = tuple(alive)
        if (key, frozenset(order)) in dead:
            return None
        for c in range(size):
            if c not in order:
                nxt = [frozenset(p for p in a if p[c] == min(x[c] for x in a)) for a in alive]
                if (hit := rec(nxt, order + (c,))) is not None:
                    return hit
        dead.add((key, frozenset(order)))
        return None

    return rec([frozenset(t) for t, _ in start], ())
