"""Price the ways to store the Tsua roots whose H is not lowered after a depressor.

    python3 lit/economy/tsua.py

The codes are chosen by hand, so only large gaps mean anything. Both were fixed before any total
was run. Every analysis stores each root's melody, so that cost is left out throughout.

Code A. A rule is a string over 32 symbols, 5 bits each, with a full stop at the end.
        Marking k of n roots costs log2(n + 1) + log2 C(n, k), counted per onset class.
Code B. A rule is a feature matrix: 2 bits for the kind of statement, 1 to end it, 1 per position,
        and 1 + log2 8 = 4 per feature named. Marks are pointers, log2 n each, or one bit
        per root if that is shorter.

A class rule exempts some onset classes in some melodies from lowering. In code A it adds one
symbol, plus one for each onset class and melody it has to name."""

import random
import tomllib
import unicodedata
from fractions import Fraction
from itertools import combinations, product
from math import comb, lgamma, log, log2
from pathlib import Path

DATA = tomllib.loads(Path(__file__).with_suffix(".toml").read_text())
ONSETS, MELODIES = ("voiced", "aspirated", "h"), ("HH", "HM", "HL")
SHUFFLES = 10_000

DEPRESSOR = "( - son + voice or + sg )"      # one position with two features, one with one
LOWER = f"H > L H / # {DEPRESSOR} _"
LOWER_B = [1, 1, 2, 1]                       # H, the added L, and the two onset positions
# name: (statements for code A, the same for code B as features per position)
RULES = {
    # No statement, but then roots without a depressor need their tone stored as well.
    "List": ([], []),
    "Flag": ([LOWER + " ! X ."], [LOWER_B + [1]]),
    # The exceptions carry an extra tone, which takes the slot of the added L and then deletes.
    "Tone, exceptions": ([LOWER + " .", "T > 0 / _ H ."], [LOWER_B, [1, 1]]),
    # The lowered roots are stored as LHM and LHL. The ban says why they need a depressor.
    "Tone, lowered roots": ([f"* # ! {DEPRESSOR} L H ."], [[3, 1, 1, 1]]),
    # The exceptions are stored with a nasal kind of obstruent that is never heard as nasal.
    "Nasal, own kind": ([LOWER + " ! + nas .", "+ nas - son > - nas ."], [LOWER_B + [1], [2, 1]]),
    # The exceptions are stored as ordinary nasals, and a mark says which nasals are lost.
    "Nasal, marked": ([LOWER + " .", "+ nas X > - nas - son ."], [LOWER_B, [2, 2]]),
    # The same, supposing that which nasals are lost came free. Added after the first run.
    "Nasal, best case": ([LOWER + " .", "+ nas > - nas - son ."], [LOWER_B, [1, 2]]),
}


def rule_a(statements):
    return 5 * sum(len(s.split()) for s in statements)


def rule_b(statements):
    return sum(3 + len(s) + 4 * sum(s) for s in statements)


def marks_a(k, n):
    """(without the count, with it). The first is worked out a second way."""
    bits = log2(comb(n, k))
    assert abs(bits - (lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)) / log(2)) < 1e-6
    return bits, bits + log2(n + 1)


def marks_b(k, n):
    return min(k * log2(n), n) if n else 0


UNLOWERED, LOWERED = (
    {o: tuple(DATA["melodies"][side][o][m] for m in MELODIES) for o in ONSETS}
    for side in ("unlowered", "lowered"))
SIZE = {o: tuple(map(sum, zip(UNLOWERED[o], LOWERED[o]))) for o in ONSETS}


def check_counts():
    c = DATA["counts"]["2015"]
    for o in ONSETS:
        assert sum(UNLOWERED[o]) == c["exceptions"][o] and sum(SIZE[o]) == c["expected"][o]


def subsets(xs):
    return [s for r in range(1, len(xs) + 1) for s in combinations(xs, r)]


ALL, NOT_HH = (0, 1, 2), (1, 2)              # which melodies a search looks at
_part = {}


def part(onset, row, exempt, cells):
    """Code A marks for one onset class, with the exempt melodies counted on their own."""
    key = onset, row, exempt, cells
    if key not in _part:
        sides = exempt, tuple(i for i in cells if i not in exempt)
        _part[key] = sum(marks_a(sum(row[i] for i in s), sum(SIZE[onset][i] for i in s))[1] for s in sides)
    return _part[key]


def saving(rows, onsets, exempt, cells):
    """Bits a class rule saves over marking alone, its own cost taken off."""
    named = len(onsets) % len(ONSETS) + len(exempt) % len(cells)   # taking all of them needs no name
    return sum(part(o, rows[o], (), cells) - part(o, rows[o], exempt, cells) for o in onsets) - 5 * (1 + named)


def best(rows, cells):
    return max((saving(rows, o, m, cells), o, m) for o in subsets(ONSETS) for m in subsets(cells))


def shuffled(rng, cells):
    rows = {}
    for o in ONSETS:
        roots = [i for i in cells for _ in range(SIZE[o][i])]
        k = sum(UNLOWERED[o][i] for i in cells)
        got = rng.sample(roots, k)
        rows[o] = tuple(got.count(i) if i in cells else UNLOWERED[o][i] for i in range(3))
    return rows


def exact(cells, seen):
    """Chance that a random placement saves at least `seen`, over every placement."""
    tables = []
    for o in ONSETS:
        k, n = sum(UNLOWERED[o][i] for i in cells), sum(SIZE[o][i] for i in cells)
        options = []
        for row in product(*(range(min(k, SIZE[o][i]) + 1) if i in cells else (UNLOWERED[o][i],)
                             for i in range(3))):
            if sum(row[i] for i in cells) == k:
                ways = 1
                for i in cells:
                    ways *= comb(SIZE[o][i], row[i])
                options.append((row, Fraction(ways, comb(n, k))))
        assert sum(p for _, p in options) == 1
        tables.append(options)
    hit = 0.0
    for combo in product(*tables):
        if best(dict(zip(ONSETS, (row for row, _ in combo))), cells)[0] >= seen - 1e-9:
            hit += float(combo[0][1] * combo[1][1] * combo[2][1])
    return hit


def properties(f):
    """Present-day properties of a printed root, its onset aside."""
    plain = "".join(c for c in unicodedata.normalize("NFD", f["form"]) if not unicodedata.combining(c))
    rest = plain[min(plain.index(v) for v in "aeiou" if v in plain):].replace(" ", "")
    shape = "".join("V" if c in "aeiou" else "C" for c in rest)
    onset = plain[:len(plain.replace(" ", "")) - len(rest)]
    return {"onset": onset, "melody": f["melody"].replace("DH-", "H"), "first vowel": rest[0],
            "second sound": rest[1], "last sound": rest[-1], "shape": shape}


def separators(lost, kept, names):
    """Which sets of one or two properties are never shared by a root of each group."""
    return [s for r in (1, 2) for s in combinations(names, r)
            if not {tuple(properties(f)[x] for x in s) for f in lost}
            & {tuple(properties(f)[x] for x in s) for f in kept}]


def main():
    check_counts()
    print("Marks in code A: without the count, with it")
    for year, c in DATA["counts"].items():
        rows = [(c["exceptions"][o], c["expected"][o]) for o in ONSETS]
        for o, (k, n) in zip(ONSETS, rows):
            print(f"  {year} {o:<13} {k:>3} of {n:<3} {marks_a(k, n)[0]:6.1f} {marks_a(k, n)[1]:6.1f}")
        a, b = (sum(marks_a(k, n)[i] for k, n in rows) for i in (0, 1))
        print(f"  {year} {'classes summed':<24} {a:6.1f} {b:6.1f}")
        k, n = map(sum, zip(*rows))
        print(f"  {year} {'all together':<13} {k:>3} of {n:<3} {marks_a(k, n)[0]:6.1f} {marks_a(k, n)[1]:6.1f}")

    rows = [(sum(UNLOWERED[o]), sum(SIZE[o])) for o in ONSETS]
    k, n = map(sum, zip(*rows))
    base_a, base_b = sum(marks_a(*r)[1] for r in rows), marks_b(k, n)
    print(f"\nPrices, 2015 counts. Pointers alone would be {k * log2(n):.1f}; one bit per root is {n}")
    print(f"  {'':<22}{'A rules':>8}{'marks':>7}{'total':>7}   {'B rules':>8}{'marks':>7}{'total':>7}")
    for name, (a, b) in RULES.items():
        ra, rb = rule_a(a), rule_b(b)
        print(f"  {name:<22}{ra:>8}{base_a:>7.1f}{ra + base_a:>7.1f}   {rb:>8}{base_b:>7.1f}{rb + base_b:>7.1f}")
    # List has no rule, so an H root with no depressor also needs its "not lowered" stored.
    low, flag = n - k, rule_a(RULES["Flag"][0]) + marks_a(k, n)[1]
    m = next(m for m in range(10_000) if marks_a(low, n + m)[1] > flag)
    print(f"  Pooled marks, code A: List costs more than Flag once {m} H roots have no depressor")

    print("\nClass rules, code A")
    seen, onsets, exempt = best(UNLOWERED, ALL)
    print(f"  best: no lowering in {'/'.join(MELODIES[i] for i in exempt)} after {'/'.join(onsets)}; "
          f"saves {seen:.1f}, leaving marks and rule at {base_a - seen:.1f}")
    left = [(sum(UNLOWERED[o][1:]), sum(SIZE[o][1:])) for o in ONSETS]
    k2, n2 = map(sum, zip(*left))
    print(f"  still marked: {k2} of {n2}; code B marks {marks_b(k, n):.1f} -> {marks_b(k2, n2):.1f}")
    rng = random.Random(0)
    for label, cells in (("all three melodies", ALL), ("HH left out", NOT_HH)):
        top, o, m = best(UNLOWERED, cells)
        draws = [best(shuffled(rng, cells), cells)[0] for _ in range(SHUFFLES)]
        hits = sum(d >= top - 1e-9 for d in draws)
        print(f"  {label}: best saves {top:.1f} ({'/'.join(MELODIES[i] for i in m)} after {'/'.join(o)}); "
              f"{hits} of {SHUFFLES} shuffles save as much, at most {max(draws):.1f}; "
              f"exact chance {exact(cells, top):.1e}")
    for o in ONSETS:
        print(f"  {o:<10}" + "".join(f"  {m} {UNLOWERED[o][i]} of {SIZE[o][i]}" for i, m in enumerate(MELODIES)))

    print("\nPrinted forms. Examples, not a sample")
    forms = DATA["forms"]
    names = list(properties(forms["surviving"][0]))
    # The onset is left out for the nasals: lost and kept ones differ there by definition.
    lost = [f for f in forms["exceptions"] if f["form"].startswith("ɡǁ")]
    for label, one, two, props in (
            ("lateral nasals, lost (from cognates) or kept", lost, forms["surviving"], names[1:]),
            ("voiced roots, exceptions or lowered", forms["exceptions"], forms["lowered"], names)):
        found = separators(one, two, props)
        print(f"  {label}: {len(one)} and {len(two)}")
        for r in (1, 2):
            print(f"    told apart by {r}: " + ("; ".join(" + ".join(s) for s in found if len(s) == r) or "none"))
        if comb(len(one) + len(two), len(two)) < 1000:
            pool = one + two
            splits = list(combinations(range(len(pool)), len(two)))
            ok = sum(bool(separators([f for i, f in enumerate(pool) if i not in s], [pool[i] for i in s], props))
                     for s in splits)
            print(f"    split at random, the same forms are told apart in {ok} of {len(splits)} splits")
    for f, g in product(forms["exceptions"], forms["lowered"]):
        a, b = properties(f), properties(g)
        same = [x for x in names if a[x] == b[x]]
        if set(names) - set(same) <= {"melody"} or set(names) - set(same) <= {"onset"}:
            print(f"    {f['form']} '{f['gloss']}' {f['melody']} against {g['form']} '{g['gloss']}' {g['melody']}")


if __name__ == "__main__":
    main()
