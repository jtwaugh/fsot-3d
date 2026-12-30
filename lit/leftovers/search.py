"""Search extra tiers and constraints for the forms the listed models get wrong.

    python3 lit/leftovers/search.py [tlingit] [dictionary] [kinyarwanda] [bemba] [uyghur]

The hypothesis space is finite and stated in full:
- a tier is a mark (+ or -) on every slot. The candidate tiers are listed per language below;
- a constraint counts the places where a pattern of one or two neighbouring slots occurs. Each slot of a
  pattern fixes any set of features of the input rows, the output tone and the new marks, or is the word edge;
- the old constraints stay, and everything may be re-ranked.

For each set of tiers it reports whether ANY number of such constraints is enough, and if so the fewest.
"No" is exhaustive over this space: each missed form is compared with a sample of rival outputs, and more
rivals only make a fit harder. "Yes" is only as good as the sample, so verify.py checks the grammars that we
keep against every output. Violations of the old constraints come from checker/graphs.py."""

import re
import sys
import tomllib
from itertools import combinations, product
from multiprocessing import get_context
from os import cpu_count
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "checker"))

import graphs  # noqa: E402

POP = bytes(bin(b).count("1") for b in range(256))


def load(folder):
    data = tomllib.loads((ROOT / "evidence" / folder / "forms.toml").read_text(encoding="utf-8"))
    return as_searched(folder, [f for f in data["form"] if not f.get("needs")])


def as_searched(folder, forms):
    """The Tlingit forms as they were coded when the search was run, on 2026-12-28. Later that day tú was
    relabelled from b to n, and áa-náx̱ was entered in its full form."""
    if folder.startswith("tlingit"):
        for f in forms:
            if f["id"].startswith("tú-") or f["id"] in ("5a", "51a"):
                assert f["morph"].startswith("n "), f["id"]
                f["morph"] = "b" + f["morph"][1:]
            if f["id"] == "áa-náx̱":
                assert f["out"] == "L H"
                f["out"] = "L L"
                if "target" in f:  # as tools/evidence.py reads it
                    f["target"] = ("L", "L")
    return forms


# --- the search ---------------------------------------------------------------


class Space:
    """rows: one (form id, output slots, old violations, is it the attested one) per candidate output.
    A slot is {feature: set of values that hold of it}."""

    def __init__(self, rows, longest=2):
        self.rows = rows
        # Two edges and one spare bit, so that a two-slot pattern cannot match across two words.
        self.bytes = (max(len(r[1]) for r in rows) + 3 + 7) // 8
        self.stride = 8 * self.bytes
        self.longest = longest
        good = {r[0]: k for k, r in enumerate(rows) if r[3]}
        assert len(good) == sum(r[3] for r in rows), "one attested output per form"
        self.pairs = [(good[r[0]], k) for k, r in enumerate(rows) if not r[3]]
        self.all = (1 << len(self.pairs)) - 1

    def erc(self, counts):
        """Bit sets of the (attested, rival) pairs where fewer marks go to the attested one, and to the rival."""
        w = l = 0
        for k, (g, r) in enumerate(self.pairs):
            if counts[g] < counts[r]:
                w |= 1 << k
            elif counts[g] > counts[r]:
                l |= 1 << k
        return w, l

    def cells(self):
        """{slot set: shortest description} over all conjunctions of features; slot sets are bit strings."""
        atoms = {}
        for k, (_, slots, _, _) in enumerate(self.rows):
            for j, slot in enumerate([{"edge": {"#"}}, *slots, {"edge": {"#"}}]):
                for feature, values in slot.items():
                    for v in values:
                        key = (feature, v)
                        atoms[key] = atoms.get(key, 0) | 1 << (k * self.stride + j)
        by_feature = {}
        for (feature, v), bits in atoms.items():
            by_feature.setdefault(feature, []).append((v, bits))
        every = 0
        for bits in atoms.values():
            every |= bits
        found = {every: ()}
        for feature, options in by_feature.items():
            for bits, text in list(found.items()):
                for v, more in options:
                    both = bits & more
                    if both and (both not in found or len(found[both]) > len(text) + 1):
                        found[both] = (*text, f"{feature}={v}")
        return found

    def constraints(self):
        """{(W, L): shortest pattern} over every pattern of up to self.longest slots."""
        cells = self.cells()
        self.tried = len(cells)
        masks = {b: (t,) for b, t in cells.items()}
        if self.longest == 2:
            shifted = [(b >> 1, t) for b, t in cells.items()]
            for a, s in cells.items():
                for b, t in shifted:
                    self.tried += 1
                    both = a & b
                    if both and (both not in masks or sum(map(len, masks[both])) > len(s) + len(t)):
                        masks[both] = (s, t)
        out, size = {}, self.bytes * len(self.rows)
        for bits, text in masks.items():
            marks = bits.to_bytes(size, "little").translate(POP)
            counts = marks[:: self.bytes]
            for k in range(1, self.bytes):
                counts = list(map(int.__add__, counts, marks[k :: self.bytes]))
            key = self.erc(counts)
            if key[0] and (key not in out or sum(map(len, out[key])) > sum(map(len, text))):
                out[key] = text
        return out

    def old(self):
        return [self.erc([r[2][c] for r in self.rows]) for c in range(len(self.rows[0][2]))]


def settle(left, constraints):
    """Rank every constraint that hurts no pair still open; repeat. Returns the pairs left open."""
    todo = list(constraints)
    while left:
        ready = [c for c in todo if not c[1] & left]
        rest = left
        for w, _ in ready:
            rest &= ~w
        if rest == left:
            return left
        left, todo = rest, [c for c in todo if c[1] & left]
    return 0


def fewest(space, new, old, limit=4):
    """The smallest number of new constraints that lets a ranking fit, and the ways to do it. Placing a
    constraint that hurts no open pair is always safe, and one that settles more open pairs is always at
    least as good, so only the largest are followed. Returns (None, []) if more than limit are needed."""
    start = settle(space.all, old)
    if not start:
        return 0, [()]
    layer = {start: [()]}
    for size in range(1, limit + 1):
        nxt = {}
        for left, ways in layer.items():
            gains = {}
            for (w, l), text in new.items():
                if not l & left and w & left:
                    g = w & left
                    if g not in gains or sum(map(len, gains[g])) > sum(map(len, text)):
                        gains[g] = text
            top = []
            for g in sorted(gains, key=int.bit_count, reverse=True):
                if not any(g & ~h == 0 for h in top):
                    top.append(g)
            for g in top:
                rest = settle(left & ~g, old)
                nxt.setdefault(rest, []).extend((*w, gains[g]) for w in ways[:3])
        if 0 in nxt:
            return size, nxt[0]
        layer = nxt
    return None, []


def show(pattern):
    return " | ".join(" ".join(s) or "any" for s in pattern)


def try_tiers(rows, limit=4, longest=2):
    space = Space(rows, longest)
    new, old = space.constraints(), space.old()
    enough = not settle(space.all, [*old, *new])
    size, ways = fewest(space, new, old, limit) if enough else (None, [])
    return enough, size, ways, space.tried, len(new), space, new


def stuck(space, new):
    """Forms with a rival that no ranking of all constraints rules out."""
    left = settle(space.all, [*space.old(), *new])
    return sorted({space.rows[g][0] for k, (g, _) in enumerate(space.pairs) if left >> k & 1})


def report(name, rows, limit=4, longest=2):
    enough, size, ways, tried, kinds, space, new = try_tiers(rows, limit, longest)
    head = f"  [{name}] {len(space.pairs)} rivals, {tried} patterns, {kinds} distinct: "
    if not enough:
        print(head + "NO grammar; conflict in " + ", ".join(stuck(space, new)), flush=True)
    else:
        print(head + (f"{size} new constraint(s), {len(ways)} way(s)" if size is not None else f"yes, with more than {limit}"))
        for w in sorted(ways, key=lambda w: sum(len(s) for p in w for s in p))[:3]:
            print("      " + "\n    + ".join(show(p) for p in w), flush=True)
    return enough, size, ways


def spread(function, jobs):
    """function over jobs, in parallel, in order. Forked and sent by number, so both may hold closures."""
    global _work
    _work = function, jobs
    with get_context("fork").Pool(max(1, (cpu_count() or 2) - 2)) as pool:
        return pool.map(_call, range(len(jobs)), chunksize=1)


def _call(k):
    function, jobs = _work
    return function(jobs[k])


def marks(name, cells):
    return [{name: {"+" if c else "-"}} for c in cells]


def join(*layers):
    return [{k: v for d in ds for k, v in d.items()} for ds in zip(*layers)]


def row_cells(name, row):
    """A cell of an input row: its label, whether it starts, and the label it continues."""
    out, last = [], None
    for c in row.split():
        if c not in "-":
            last = c
        out.append({name: {"none"} if c == "." else {last, last + ("-" if c == "-" else "*")}})
    return out


# --- Tlingit, both sources ------------------------------------------------------


def tlingit(folder, closed, title):
    forms = load(folder)
    print(f"\n{title}: {len(forms)} forms")
    kinds = lambda f: f["morph"].split()  # noqa: E731

    def parts(f):
        """The stem and the suffix, by name."""
        if folder == "tlingit-dictionary":
            stem, _, suffix = f["id"].rpartition("-")
            return stem.removesuffix("-t"), suffix
        stem, _, suffix = f["printed"].split(" -> ")[0].rpartition("-")
        return stem, suffix

    def rows(stems=(), suffixes=()):
        """stems and suffixes are partitions; a slot carries the number of its block."""
        block = lambda x, blocks: {str(k) for k, b in enumerate(blocks) if x in b}  # noqa: E731
        out = []
        for f in forms:
            tone, morph = f["tone"].split(), graphs.read(f["morph"])
            stem, suffix = parts(f)
            n, was = len(tone), graphs.read(f["tone"])
            base = join(
                [{"in": {t}, "morph": {graphs.carrier(morph, k)[0]}} for k, t in enumerate(tone)],
                [{"stem": block(stem, stems) if k < n - 1 else set()} for k in range(n)],
                [{"suffix": block(suffix, suffixes) if k == n - 1 else set()} for k in range(n)],
            )
            for o in product("HL", repeat=n):
                v = graphs.tlingit(was, morph, [(x, k, k) for k, x in enumerate(o)])
                v = v if closed else v[:1] + v[2:]
                slots = join(base, [{"out": {x}, "same": {str(x == y)}} for x, y in zip(o, tone)])
                out.append((f["id"], slots, v, list(o) == f["out"].split()))
        return out

    # Stems that behave alike in every form they have cannot need different labels.
    def types(which):
        table = {}
        for f in forms:
            key, other = parts(f)[which], parts(f)[1 - which]
            table.setdefault(key, set()).add((other, f["tone"], f["morph"], f["out"]))
        alike = {}
        for key, seen in table.items():
            alike.setdefault(frozenset(seen), []).append(key)
        return [tuple(a) for a in alike.values()]

    report("no new tier", rows())
    stems, suffixes = types(0), types(1)
    print(f"  stem types {stems}\n  suffix types {suffixes}")
    report("every type its own label", rows(stems, suffixes))

    def partitions(items, blocks):
        """Partitions of items into this many blocks."""
        if not items:
            if blocks == 0:
                yield []
            return
        first, rest = items[0], items[1:]
        if blocks:
            for p in partitions(rest, blocks - 1):
                yield [first, *p]
        for p in partitions(rest, blocks):
            for k in range(len(p)):
                yield [*p[:k], first + p[k], *p[k + 1 :]]

    for extra in range(1, 6):
        jobs = [
            (a, b)
            for k in range(extra + 1)
            for a in partitions(stems, k + 1)
            for b in partitions(suffixes, extra - k + 1)
        ]

        def job(ab):
            # Two forms with the same rows and labels but different outputs settle it at once.
            seen = {}
            for i, slots, _, ok in rows(*ab):
                if ok:
                    key = str([[sorted(s[x]) for x in ("in", "morph", "stem", "suffix")] for s in slots])
                    out = [s["out"] for s in slots]
                    if seen.setdefault(key, out) != out:
                        return False, None, []
            return try_tiers(rows(*ab), 3)[:3]

        found = spread(job, jobs)
        fits = sorted((size or 99, len(str(ways[0])) if ways else 0, a, b, ways) for (a, b), (ok, size, ways) in zip(jobs, found) if ok)
        print(f"  {extra} extra label(s): {len(fits)} of {len(jobs)} labellings work", flush=True)
        for size, _, a, b, ways in fits[:6]:
            small = lambda p: " / ".join(" ".join(x) for x in sorted(p, key=len)[:-1]) or "-"  # noqa: E731
            print(f"    stems split off: {small(a)}; suffixes split off: {small(b)}; {size} new constraint(s)")
            for w in ways[:1]:
                print("        " + "\n      + ".join(show(p) for p in w))
        if fits:
            return


# --- Kinyarwanda ----------------------------------------------------------------


def kinyarwanda():
    forms = load("kinyarwanda")
    print(f"\nKinyarwanda: {len(forms)} forms")
    wrong = {"15s-3", "15l-3", "19Hs-3", "19Hl-3"}
    sample = {}
    for f in forms:
        morph, before = graphs.read(f["morph"]), None
        before = graphs.owned(graphs.read(f["tone"]), morph)
        table = graphs.kinyarwanda_table(f)
        want, n = tuple(f["out"].split()), len(f["tone"].split())
        heard = lambda g: tuple("H" if graphs.carrier(g, k) else "." for k in range(n))  # noqa: E731
        ranked = sorted((v, g) for v, gs in table.items() for g in gs)
        good = next((v, g) for v, g in ranked if heard(g) == want)
        # The best rivals under the listed ranking, and every rival that differs from the attested graph in one H.
        rivals = [(v, g) for v, g in ranked if heard(g) != want]
        near = [(v, g) for v, g in rivals if len(set(g) ^ set(good[1])) <= 2]
        keep = {g: v for v, g in rivals[:12] + near[: 80 if f["id"] in wrong else 25]}
        sample[f["id"]] = (f, morph, good, keep)

    def rows(tier=None):
        out = []
        for i, (f, morph, good, rivals) in sample.items():
            n = len(f["tone"].split())
            base = join(row_cells("morph", f["morph"]), row_cells("syll", f["syllable"]), marks("mark", tier(f)) if tier else [{}] * n)
            for g, v, ok in [(good[1], good[0], True), *((g, v, False) for g, v in rivals.items())]:
                tone = []
                for k in range(n):
                    e = graphs.carrier(g, k)
                    tone.append({"out": {"none"} if e is None else {"H", "H*" if e[1] == k else "H-", e[0], e[0] + ("*" if e[1] == k else "-")}})
                out.append((i, join(base, tone), v, ok))
        return out

    report("no new tier", rows())

    count = lambda f, *kinds: sum(b - a + 1 for x, a, b in graphs.read(f["morph"]) if x in kinds)  # noqa: E731
    whole = lambda test: lambda f: [test(f)] * len(f["tone"].split())  # noqa: E731
    tiers = {}
    kinds = ("neg", "sm", "tm", "om", "root", "suf")
    for r in range(1, 7):
        for c in combinations(kinds, r):
            for m in range(2, 13):
                tiers[f"at least {m} moras of {'+'.join(c)}"] = whole(lambda f, c=c, m=m: count(f, *c) >= m)
    for m in range(1, 9):
        tiers[f"slot is among the last {m}"] = lambda f, m=m: [len(f["tone"].split()) - k <= m for k in range(len(f["tone"].split()))]
        tiers[f"slot is among the first {m}"] = lambda f, m=m: [k < m for k in range(len(f["tone"].split()))]
    pieces = lambda f: f["printed"].split()  # noqa: E731
    last = sorted({p for i in wrong for p in pieces(sample[i][0])})
    for r in (1, 2):
        for c in combinations(last, r):
            tiers[f"has the piece {' and '.join(c)}"] = whole(lambda f, c=c: all(p in pieces(f) for p in c))
    tiers["tone on the tense marker, or aa"] = whole(lambda f: "ára" in pieces(f) or "aa" in pieces(f))
    # A tier with the same marks on every form as an earlier one is the same tier.
    distinct = {}
    for name, t in tiers.items():
        distinct.setdefault(tuple(tuple(t(f)) for f, *_ in sample.values()), []).append((name, t))
    print(f"  {len(tiers)} tiers, {len(distinct)} distinct on these forms", flush=True)
    fits = {}
    groups = list(distinct.values())
    for same, (enough, size, ways) in zip(groups, spread(lambda same: try_tiers(rows(same[0][1]), 2, longest=1)[:3], groups)):
        if enough:
            fits.setdefault(size or 99, []).append(([n for n, _ in same], ways))
    for size, found in sorted(fits.items()):
        print(f"  {len(found)} distinct tier(s) need {size} new one-slot constraint(s)")
        for names, ways in found:
            print(f"    {' = '.join(names[:6])}{' ...' if len(names) > 6 else ''}")
            print("        " + "\n      + ".join(show(p) for p in min(ways, key=lambda w: sum(len(s) for p in w for s in p))))


# --- Uyghur ---------------------------------------------------------------------

UYGHUR_VOWELS = "yøæuoɑie"
UYGHUR_OLD = ("keep", "fill", "raise", "harmony", "velar", "no_front")  # as checker/graphs.py counts them


def count(pattern, slots):
    """How often a pattern found by Space occurs in one word, counted without Space."""
    word = [{"edge": {"#"}}, *slots, {"edge": {"#"}}]
    fits = lambda cell, slot: all(v in slot.get(f, ()) for f, v in (c.split("=", 1) for c in cell))  # noqa: E731
    return sum(all(fits(c, word[j + k]) for k, c in enumerate(pattern)) for j in range(len(word) - len(pattern) + 1))


def confirm(rows, patterns, old=None):
    """A ranking of the old constraints and these patterns that is right against these rows, as strata from the
    top, or None. Old constraints are named by old, or numbered; a pattern is shown as itself."""
    space = Space(rows)
    todo = dict(zip(old or map(str, range(len(rows[0][2]))), space.old()))
    todo |= {show(p): space.erc([count(p, r[1]) for r in rows]) for p in patterns}
    left, strata = space.all, []
    while todo:
        ready = [n for n, (_, l) in todo.items() if not l & left]
        if not ready:
            return None
        for n in ready:
            left &= ~todo.pop(n)[0]
        strata.append(ready)
    return None if left else strata


def uyghur():
    """Both listed grammars. Rivals are sampled (every output that leaves the fixed vowels alone), and each
    grammar found is then confirmed against every output of every form."""
    forms = load("uyghur")
    print(f"\nUyghur: {len(forms)} forms")
    stem = lambda f: f["printed"].split("-")[0]  # noqa: E731
    size = lambda f: len(f["back"].split())  # noqa: E731
    # izli is the root iz with a suffix that has no open vowel; its verb takes front suffixes (6e).
    root = lambda f: 1 if stem(f) == "izli" else sum(c in UYGHUR_VOWELS for c in stem(f))  # noqa: E731
    cell = lambda name, row: [{name: {"none" if c == "." else c}} for c in row.split()]  # noqa: E731
    tables = {(f["id"], heard): graphs.uyghur_table(f, heard) for f in forms for heard in (False, True)}

    def rows(heard, tier=None, every=False):
        out = []
        for f in forms:
            want, was = tuple(f["out"].split()), f["back"].split()
            base = join(*(cell(t, f[t]) for t in ("back", "open", "dorsal", "raised")), tier(f) if tier else [{}] * size(f))
            for v, outputs in tables[f["id"], heard].items():
                for o in outputs:
                    if every or o == want or not v[0]:  # v[0] is keep: a fixed vowel has changed
                        now = [{"out": {"none" if x == "." else x}, "same": {str(x == y)}} for x, y in zip(o, was)]
                        out.append((f["id"], join(base, now), v, o == want))
        return out

    def run(name, heard, tier=None):
        enough, _, ways = report(name, rows(heard, tier))
        if enough and ways:
            exact = sum(confirm(rows(heard, tier, every=True), w) is not None for w in ways)
            print(f"      against every output: {exact} of {len(ways)} way(s) still right", flush=True)
        return enough

    suffix = lambda f: marks("suffix", [k >= root(f) for k in range(size(f))])  # noqa: E731
    for heard, title in ((False, "input-trigger"), (True, "output-trigger")):
        print(f"  {title}")
        if run("no new tier", heard) or run("suffix: the slot is in a suffix", heard, suffix):
            continue
        # A label on roots. Forms with the same rows and different outputs force one: mark one side of each.
        same = {}
        for f in forms:
            key = tuple(f[t] for t in ("back", "open", "dorsal", "raised")) + tuple(suffix(f)[k]["suffix"] == {"+"} for k in range(size(f)))
            same.setdefault(key, {}).setdefault(f["out"], set()).add(stem(f))
        clashes = [list(by_out.items()) for by_out in same.values() if len(by_out) > 1]
        print(f"    {len(clashes)} set(s) of forms with the same rows and different outputs")
        for c in clashes:
            print("      " + "  against  ".join(f"{out}: {' '.join(sorted(roots))}" for out, roots in c))
        jobs = [[c[side][1] for c, side in zip(clashes, sides)] for sides in product(*(range(len(c)) for c in clashes))]

        def labelled(marked):
            return lambda f: join(suffix(f), marks("odd", [stem(f) in marked and k < root(f) for k in range(size(f))]))

        def job(groups):
            label = labelled(set().union(*groups))
            enough, size_, ways = try_tiers(rows(heard, label), 3)[:3]
            return enough, size_, [w for w in ways if confirm(rows(heard, label, every=True), w)]

        found = spread(job, jobs) if jobs else []
        fits = sorted(((n or 99, len(set().union(*g)), sorted(set().union(*g)), ways) for g, (ok, n, ways) in zip(jobs, found) if ok and ways), key=lambda x: x[:2])
        some = sum(ok for ok, _, _ in found)
        print(f"    one label, on one side of each set: {len(fits)} of {len(jobs)} choices work against every output "
              f"with up to 3 new constraints; {len(jobs) - some} have no grammar at all on the sample")
        for n, _, marked, ways in fits[:4]:
            way = min(ways, key=lambda w: sum(len(s) for p in w for s in p))
            print(f"      odd = {' '.join(marked)}: {n} new constraint(s)")
            print("          " + "\n        + ".join(show(p) for p in way))
            strata = confirm(rows(heard, labelled(set(marked)), every=True), way, UYGHUR_OLD)
            print("          ranking: " + "  >  ".join(", ".join(layer) for layer in strata))


# --- Copperbelt Bemba -------------------------------------------------------------

ROOT_H = ("mulámu", "mu-lámu", "Búupe", "shínganga", "sáaná", "paanóonó")  # words that keep a toneless mora
LOW = {"mulámu": 2, "mu-lámu": 2, "Búupe": 2, "shínganga": 4, "sáaná": 1, "paanóonó": 3}  # and where, from 0
VOWEL = "aeiouáéíóú"
# Nouns not built from a verb whose stem has an H of its own. ka-fúnd-ish-a "teacher" is left out: it spreads to
# the end (BK13-20a), and with it in, no ranking fits. So the list was not chosen by gloss alone.
NOUNS = ("mulámu", "mu-lámu", "Búupe", "shínganga", "í-ci-báta", "í-ci-paapá", "ú-lu-tandá", "Kapembuá", "cuulá")
ADVERB_FORMS = {"BK13-24a", "BK13-24b", "BK13-30c", "BK13-30d"}


def bemba_words(f):
    text = re.search(r"/(.*?)/", f["printed"]).group(1)
    return [w for w in text.split() if not w.startswith("+")]


def bemba_marks(f):
    """{tier name: marks per slot}"""
    n = len(f["tone"].split())
    word, phrase = (graphs.read(f[t]) for t in ("word", "phrase"))
    words = bemba_words(f)
    # The clitic kó is coded inside the word before it.
    if len(words) == len(word) + 1 and words[-1] == "kó":
        words.pop()
    assert len(words) == len(word), (f["id"], words, word)
    at = [next(j for j, (_, a, b) in enumerate(word) if a <= k <= b) for k in range(n)]
    started = [any(a == k for _, a, _ in word) for k in range(n)]
    was = f["tone"].split()
    size = [b - a + 1 for _, a, b in word]
    tones = [sum(c == "H" for c in was[a : b + 1]) for _, a, b in word]
    ends = {b for _, _, b in phrase}
    return {
        "vowel": [started[k] and words[at[k]][0] in VOWEL for k in range(n)],
        "last": [at[k] == len(word) - 1 for k in range(n)],
        "first": [at[k] == 0 for k in range(n)],
        "phrase-final": [word[at[k]][2] in ends for k in range(n)],
        "rootH": [words[at[k]] in ROOT_H for k in range(n)],
        "noun": [words[at[k]] in NOUNS for k in range(n)],
        "low": [LOW.get(words[at[k]]) == k - word[at[k]][1] for k in range(n)],
        "next word starts toneless": [at[k] + 1 < len(word) and was[word[at[k] + 1][1]] == "." for k in range(n)],
        "next word has an H": [at[k] + 1 < len(word) and tones[at[k] + 1] > 0 for k in range(n)],
        "previous word has an H": [at[k] > 0 and tones[at[k] - 1] > 0 for k in range(n)],
        "word has two Hs": [tones[at[k]] > 1 for k in range(n)],
        **{f"word has {m} moras or more": [size[at[k]] >= m for k in range(n)] for m in (3, 4, 5, 6)},
    }


def bemba_outputs(f):
    """Every output where an input H is gone, or starts at most one mora late and ends anywhere before the next."""
    tone, n = graphs.read(f["tone"]), len(f["tone"].split())
    out = [[]]
    for j, (_, a, b) in enumerate(tone):
        limit = tone[j + 1][1] if j + 1 < len(tone) else n
        spans = [("H", s, e) for s in (a, a + 1) for e in range(s, limit)]
        out = [g + [s] for g in out for s in spans] + out
    return out


def neighbours(g, n):
    """Graphs one edit from g: an H gone, one end moved anywhere, two Hs fused, or a new H of any length."""
    for i, (x, a, b) in enumerate(g):
        low, high = (g[i - 1][2] + 1 if i else 0), (g[i + 1][1] if i + 1 < len(g) else n)
        rest = lambda *new: [*g[:i], *new, *g[i + 1 :]]  # noqa: E731
        yield rest()
        yield from (rest((x, s, b)) for s in range(low, b + 1) if s != a)
        yield from (rest((x, a, e)) for e in range(a, high) if e != b)
        if i + 1 < len(g):
            yield [*g[:i], (x, a, g[i + 1][2]), *g[i + 2 :]]
    free = [k for k in range(n) if not any(a <= k <= b for _, a, b in g)]
    for a in free:
        for b in range(a, n):
            if b not in free:
                break
            yield sorted([*g, ("H", a, b)], key=lambda e: e[1])


def bemba_sample(forms, some):
    """{id: (attested graph, rivals)}. The attested drawing is the best under the listed ranking. The rivals:
    the best 12 under it, one-edit neighbours of the attested graph, and the least violating of them all."""
    out = {}
    for f in some:
        tiers = [graphs.read(f[t]) for t in ("tone", "syllable", "word", "phrase")]
        n, want = len(f["tone"].split()), tuple(f["out"].split())
        cost = lambda g: graphs.bemba(*tiers, g)  # noqa: E731
        scored = sorted((cost(g), sorted(g, key=lambda e: e[1])) for g in bemba_outputs(f))
        good = next((v, g) for v, g in scored if graphs.heard(g, n) == want)
        rivals = [(v, g) for v, g in scored if graphs.heard(g, n) != want][:12]
        near = [(cost(g), g) for g in neighbours(good[1], n) if graphs.heard(g, n) != want]
        out[f["id"]] = (good, {tuple(g): v for v, g in rivals + near})
    return out


def bemba_rows(forms, sample, use):
    out = []
    for f in forms:
        good, rivals = sample[f["id"]]
        n, was, m = len(f["tone"].split()), f["tone"].split(), bemba_marks(f)
        base = join(
            [{"in": {"none"} if c == "." else {"H"}} for c in was],
            row_cells("syll", f["syllable"]), row_cells("word", f["word"]), row_cells("phrase", f["phrase"]),
            *(marks(t, m[t]) for t in use),
        )  # fmt: skip
        for v, g, ok in [(*good, True), *((v, list(g), False) for g, v in rivals.items())]:
            tone = []
            for k in range(n):
                e = graphs.carrier(g, k)
                tone.append({"out": {"none", "not-"} if e is None else {"H", "H*", "not-"} if e[1] == k else {"H", "H-"}})
            out.append((f["id"], join(base, tone), v, ok))
    return out


LOSS = "BK13-30e BK13-30f KB15-3c KB15-19b KB15-22a KB15-23b KB15-28a KB15-28b".split()
MORA = "BK13-24a BK13-24b BK13-30c BK13-30d BK13-31a BK13-31b BK13-31c BK13-33b KB15-20b KB15-29b KB15-29c".split()


CONTEXT = (
    "last", "first", "phrase-final", "next word starts toneless", "next word has an H", "previous word has an H",
    "word has two Hs", *(f"word has {m} moras or more" for m in (3, 4, 5, 6)),
)  # fmt: skip


def bemba():
    forms = load("copperbelt-bemba")
    print(f"\nCopperbelt Bemba: {len(forms)} forms")
    rows = lambda f: [f[t].split() for t in ("tone", "syllable", "word", "phrase")]  # noqa: E731
    twins = [(f["id"], g["id"]) for f, g in combinations(forms, 2) if rows(f) == rows(g) and f["out"] != g["out"]]
    print(f" same rows, different outputs (no tier computed from the rows can help): {twins}")
    for title, skip, sets in (
        ("loss of an initial H", MORA, [("vowel",), *((c,) for c in CONTEXT), *(("vowel", c) for c in CONTEXT)]),
        ("a toneless mora is kept", LOSS, [("rootH",), ("low",), *((c,) for c in CONTEXT)]),
        ("the same, adverbs only", {*LOSS, *MORA} - ADVERB_FORMS, []),
        ("the same, nouns only", {*LOSS, *ADVERB_FORMS}, [("noun",)]),
    ):
        some = [f for f in forms if f["id"] not in skip]
        print(f" {title}: {len(some)} forms", flush=True)
        sample = bemba_sample(forms, some)
        got = spread(lambda use: try_tiers(bemba_rows(some, sample, use), 4)[:3], [(), *sets])
        print("  no grammar with: " + "; ".join(" + ".join(u) or "no new tier" for u, g in zip([(), *sets], got) if not g[0]))
        for use, (enough, size, ways) in zip([(), *sets], got):
            if enough:
                print(f"  {' + '.join(use)}: " + (f"{size} new constraint(s), {len(ways)} way(s)" if size else "yes, with more than 4"))
                for w in sorted(ways, key=lambda w: sum(len(s) for p in w for s in p))[:3]:
                    print("      " + "\n    + ".join(show(p) for p in w))
        sys.stdout.flush()


if __name__ == "__main__":
    asked = sys.argv[1:] or ["tlingit", "dictionary", "kinyarwanda", "bemba"]
    if "tlingit" in asked:
        tlingit("tlingit", False, "Tlingit (Crippen)")
    if "dictionary" in asked:
        tlingit("tlingit-dictionary", True, "Tlingit (dictionary)")
    if "kinyarwanda" in asked:
        kinyarwanda()
    if "bemba" in asked:
        bemba()
    if "uyghur" in asked:
        uyghur()
