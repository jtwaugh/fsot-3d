"""What a harmony tier is worth on Goldsmith and Riggle's (2012) Finnish list, in bits.

    python3 lit/economy/finnish.py

Every model is their bigram model with weights added for vowels that follow a non-adjacent vowel on
a tier. Unlike theirs, it is renormalised after each segment, so no partition function is needed."""

import random
from collections import Counter, defaultdict
from itertools import product
from math import exp, log, log2
from multiprocessing import Pool
from pathlib import Path

VOWELS = "äöyieaou"
HARMONY = dict(zip("äöyaou", "FFFBBB"))
PAIRS = ("aä", "oö", "uy")
BITS = 16  # Goldsmith and Riggle's price for one parameter


def load():
    path = Path(__file__).parent / "finnish/finnish-44040.txt"
    return path.read_bytes().decode("latin-1").lower().split()  # three words have a capital Ö


def bigram(words, add=0.0, symbols=None):
    """{previous: {segment: probability}}."""
    n = defaultdict(Counter)
    for w in words:
        for p, x in zip("#" + w, w + "#"):
            n[p][x] += 1
    out = {}
    for p in symbols or n:
        row = {x: n[p][x] + add for x in (symbols or n[p])}
        total = sum(row.values())
        out[p] = {x: c / total for x, c in row.items()}
    return out


def contexts(words, tier, window=None):
    """Counts of (previous, last tier vowel or '', segment). '' also when that vowel is adjacent,
    since the bigram sees it, or is more than `window` segments back."""
    n = Counter()
    for w in words:
        last, at = "", 0
        for i, (p, x) in enumerate(zip("#" + w, w + "#")):
            seen = last and i - at > 1 and (window is None or i - at <= window)
            n[p, last if seen else "", x] += 1
            if x in tier:
                last, at = x, i
    return n


def solve(a, b):
    n = len(b)
    m = [row[:] + [v] for row, v in zip(a, b)]
    for i in range(n):
        k = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[k] = m[k], m[i]
        for r in range(i + 1, n):
            f = m[r][i] / m[i][i]
            if f:
                for c in range(i, n + 1):
                    m[r][c] -= f * m[i][c]
    out = [0.0] * n
    for i in reversed(range(n)):
        out[i] = (m[i][n] - sum(m[i][c] * out[c] for c in range(i + 1, n))) / m[i][i]
    return out


class Model:
    """b(x | p) * exp(weight[key(s, x)]) / Z(p, s); key gives None where no weight applies."""

    def __init__(self, base, key):
        self.base, self.key, self.w = base, key, {}

    def tables(self, n):
        """Contexts that some weight touches, as (total, [(prob, count, key)]); and the rest's bits."""
        group, fixed = defaultdict(dict), 0.0
        for (p, s, x), c in n.items():
            group[p, s][x] = c
        out = []
        for (p, s), row in group.items():
            fixed -= sum(c * log2(self.base[p][x]) for x, c in row.items())
            if s:
                cells = [(b, row.get(x, 0), self.key(s, x)) for x, b in self.base[p].items()]
                cells = [c for c in cells if c[2] is not None]
                if cells:
                    out.append((sum(row.values()), cells))
        return out, fixed

    def gain(self, tables):
        g = 0.0
        for total, cells in tables:
            z = 1 + sum(b * (exp(self.w[k]) - 1) for b, _, k in cells)
            g += sum(c * self.w[k] for _, c, k in cells) - total * log(z)
        return g / log(2)

    def fit(self, tables):
        keys = sorted({k for _, cells in tables for *_, k in cells}, key=str)
        at = {k: i for i, k in enumerate(keys)}
        self.w = dict.fromkeys(keys, 0.0)
        best = 0.0
        for _ in range(60):
            grad = [-1e-3 * self.w[k] for k in keys]  # a trace of shrinkage: unseen pairs stay finite
            hess = [[1e-3 * (i == j) for j in range(len(keys))] for i in range(len(keys))]
            for total, cells in tables:
                mass = Counter()
                for b, c, k in cells:
                    mass[at[k]] += b * exp(self.w[k])
                    grad[at[k]] += c
                z = 1 + sum(mass.values()) - sum(b for b, _, _ in cells)
                for i, m in mass.items():
                    grad[i] -= total * m / z
                    hess[i][i] += total * m / z
                    for j, m2 in mass.items():
                        hess[i][j] -= total * m * m2 / z / z
            step, old, size = solve(hess, grad), dict(self.w), 1.0
            while True:
                self.w = {k: old[k] + size * step[at[k]] for k in keys}
                now = self.gain(tables)
                if now >= best - 1e-9 or size < 1e-6:
                    break
                size /= 2
            if now - best < 1e-6:
                break
            best = now
        return self


def agree(tier):
    """One weight, for a tier vowel that disagrees with the last one."""
    return lambda s, x: "disagree" if x in tier and tier[s] != tier[x] else None


KINDS = {
    "8 vowels, a weight per pair": (VOWELS, lambda s, x: (s, x) if x in VOWELS else None),
    "6 vowels, a weight per pair": (HARMONY, lambda s, x: (s, x) if x in HARMONY else None),
    "2 classes, a weight per class and vowel": (HARMONY, lambda s, x: (HARMONY[s], x) if x in HARMONY else None),
    "2 classes, a weight per class": (HARMONY, lambda s, x: HARMONY[s] if x in HARMONY and HARMONY[s] != HARMONY[x] else None),
    "2 classes, one weight": (HARMONY, agree(HARMONY)),
}


def one_weight(words, base, tier):
    """Gain of the one-weight model on this tier."""
    m = Model(base, agree(tier))
    t, _ = m.tables(contexts(words, tier))
    return m.fit(t).gain(t)


def check(words, base, w):
    """The one-weight gain again, segment by segment, sharing no code with Model or contexts."""
    g = 0.0
    for word in words:
        s = word + "#"
        for i in range(2, len(s)):
            back = [j for j in range(i) if s[j] in "äöyaou"]
            if back and back[-1] < i - 1:
                other = "aou" if s[back[-1]] in "äöy" else "äöy"
                z = sum(b * (exp(w) if x in other else 1) for x, b in base[s[i - 1]].items())
                g += (w if s[i] in other else 0) - log(z)
    return g / log(2)


def neighbour(job):
    """The tier with one segment relabelled: front, back or off."""
    words, base, x, c = job
    tier = {**HARMONY, x: c}
    if c is None:
        del tier[x]
    return one_weight(words, base, tier), x, c or "off"


def shuffled(words, seed):
    """Deal the harmonic vowels out again at random over the same positions."""
    rng = random.Random(seed)
    vs = [x for w in words for x in w if x in HARMONY]
    rng.shuffle(vs)
    it = iter(vs)
    return ["".join(next(it) if x in HARMONY else x for x in w) for w in words]


def published(words):
    """Unigram, bigram and Boltzmann totals, to compare with (16) on p. 884 of the paper."""
    uni = Counter("".join(w + "#" for w in words))
    total = sum(uni.values())
    u = {x: c / total for x, c in uni.items()}
    b = bigram(words)
    unigram = -sum(c * log2(u[x]) for x, c in uni.items())
    big = -sum(c * log2(b[p][x]) for (p, _, x), c in contexts(words, "").items())
    pairs = Counter()
    for w in words:
        vs = [x for x in w if x in VOWELS]
        pairs.update(zip(vs, vs[1:]))
    n = sum(pairs.values())
    left, right = Counter(), Counter()
    for (v, x), c in pairs.items():
        left[v] += c
        right[x] += c
    mi = {(v, x): log2(c * n / left[v] / right[x]) for (v, x), c in pairs.items()}
    far = contexts(words, VOWELS)
    score = big - sum(c * mi[s, x] for (_, s, x), c in far.items() if s and x in VOWELS)
    # Z: total weight of all strings, by iterating the product of the bigram and the last vowel.
    mass, z = {("#", "", False): 1.0}, 0.0
    for _ in range(400):
        new = defaultdict(float)
        for (p, v, near), m in mass.items():
            for x, q in b[p].items():
                k = m * q * (2 ** mi.get((v, x), 0) if v and not near and x in VOWELS else 1)
                if x == "#":
                    z += k
                else:
                    new[(x, x, True) if x in VOWELS else (x, v, False)] += k
        mass = new
    return uni, unigram, big, score + len(words) * log2(z), z


def search(job):
    """Every way to put these vowels, all on the tier, in two classes: (gain with one weight, F, B)."""
    words, base, on = job
    n = contexts(words, on)
    out = []
    for cut in product("FB", repeat=len(on) - 1):
        tier = dict(zip(on, ("F",) + cut))
        if "B" in cut:
            m = Model(base, agree(tier))
            t, _ = m.tables(n)
            out.append((m.fit(t).gain(t), *("".join(v for v in on if tier[v] == c) for c in "FB")))
    return out


def held_out(job):
    words, seed, stem = job
    # Split by the first `stem` letters, so that inflected forms of one stem stay on one side.
    heads = sorted({w[:stem] for w in words})
    side = set(random.Random(seed).sample(heads, len(heads) // 2))
    train, test = [w for w in words if w[:stem] in side], [w for w in words if w[:stem] not in side]
    symbols = sorted(set("".join(words)) | {"#"})
    base = bigram(train, 0.5, symbols)
    out = {}
    for name, (tier, key) in KINDS.items():
        m = Model(base, key)
        m.fit(m.tables(contexts(train, tier))[0])
        t, _ = m.tables(contexts(test, tier))
        for *_, cells in t:
            for *_, k in cells:
                m.w.setdefault(k, 0.0)
        out[name] = m.gain(t)
    return {k: v / len(test) for k, v in out.items()}


def main():
    words = load()
    base = bigram(words)
    uni, unigram, big, boltz, z = published(words)
    print(f"{len(words)} words, {len(set(words))} distinct, {sum(uni.values())} segments, {len(uni)} symbols")
    print("counts:", " ".join(f"{x}{c}" for x, c in uni.most_common()))
    print(f"unigram {unigram:.0f}, bigram {big:.0f}, Boltzmann {boltz:.0f} with Z = {z:.4f}")

    labels = len(uni) * log2(3)
    print(f"\nlabels for one tier (front, back or off, for {len(uni)} symbols): {labels:.0f} bits")
    print("model: weights, gain over the bigram, price, net")
    for name, (tier, key) in KINDS.items():
        m = Model(base, key)
        t, _ = m.tables(contexts(words, tier))
        g = m.fit(t).gain(t)
        price = BITS * len(m.w) + labels
        print(f"  {name}: {len(m.w)}, {g:.0f}, {price:.0f}, {g - price:.0f}")
        if len(m.w) < 13:
            print("     ", {str(k): round(v / log(2), 2) for k, v in m.w.items()}, "bits")
    pair = {v: p for p in PAIRS for v in p}
    m = Model(base, lambda s, x: pair[x] if x in HARMONY and HARMONY[s] != HARMONY[x] else None)
    t, _ = m.tables(contexts(words, HARMONY))
    g = m.fit(t).gain(t)
    print(f"  a weight per pair of vowels: gain {g:.0f}; price {3 * BITS + labels:.0f} sharing one tier, {3 * (BITS + labels):.0f} with a private copy each")
    g = sum(one_weight(words, base, {v: HARMONY[v] for v in p}) for p in PAIRS)
    print(f"  three tiers that each see only their own pair: gain {g:.0f}, price {3 * (BITS + labels):.0f}")
    table = 3 * len(uni) * log2(3)
    print(f"  the same one-weight model as a bare 3-state table: price {BITS + table:.0f}")
    m = Model(base, agree(HARMONY))
    t, _ = m.tables(contexts(words, HARMONY))
    g = m.fit(t).gain(t)
    print(f"  check: {g:.3f} here, {check(words, base, m.w['disagree']):.3f} segment by segment")
    print("  harmonic vowels shuffled over the list:", *(f"{one_weight(w, bigram(w), HARMONY):.0f}" for w in (shuffled(words, k) for k in range(3))))

    # Second use of the tier: before any harmonic vowel, but after i or e, is front the default?
    n = Counter()
    for w in words:
        tier_empty, neutral = True, 0
        for i, (p, x) in enumerate(zip("#" + w, w + "#")):
            n[p, "N" if tier_empty and neutral and i - neutral > 0 else "", x] += 1
            if x in "ie":
                neutral = i + 1
            tier_empty = tier_empty and x not in HARMONY
    m = Model(base, lambda s, x: "back" if HARMONY.get(x) == "B" else None)
    t, _ = m.tables(n)
    print(f"  back vowel when only i, e came before: gain {m.fit(t).gain(t):.0f}, weight {m.w['back'] / log(2):.2f} bits")

    print("\none weight, tier vowel at most k segments back: gain")
    for k in (2, 3, 4, 5, 6, 8, 10, None):
        m = Model(base, agree(HARMONY))
        t, _ = m.tables(contexts(words, HARMONY, k))
        print(f"  {k}: {m.fit(t).gain(t):.0f}", end="")

    # Hard harmony, with each word that breaks it flagged and left to the bigram.
    def breaks(w):
        c = contexts([w], HARMONY)
        return any(s and x in HARMONY and HARMONY[s] != HARMONY[x] for _, s, x in c)

    bad = [w for w in words if breaks(w)]
    good = [w for w in words if not breaks(w)]
    m = Model(base, agree(HARMONY))
    t, _ = m.tables(contexts(good, HARMONY))
    m.w = {"disagree": -50.0}
    q = len(bad) / len(words)
    flags = -len(words) * (q * log2(q) + (1 - q) * log2(1 - q))
    print(f"\n\nhard tier: {len(bad)} words break it; gain {m.gain(t):.0f}, flags {flags:.0f}, net {m.gain(t) - flags - labels:.0f}")
    known = set(words)

    def two(w, ok=lambda a, b: True):
        return any(w[:i] in known and w[i:] in known and ok(w[:i], w[i:]) for i in range(3, len(w) - 2))

    print(f"  split into two listed words: {sum(map(two, bad))} of {len(bad)} that break it, {sum(map(two, good))} of {len(good)} others")

    print("\nextra weight for one more segment after a front, or a back, tier vowel: gain (price 32)")
    n = contexts(words, HARMONY)
    m0 = Model(base, agree(HARMONY))
    t0, _ = m0.tables(n)
    g0, rows = m0.fit(t0).gain(t0), []
    for y in sorted(set(uni) - set(HARMONY)):
        m = Model(base, lambda s, x, y=y: (HARMONY[s], y) if x == y else agree(HARMONY)(s, x))
        t, _ = m.tables(n)
        rows.append((m.fit(t).gain(t) - g0, y, {k[0]: round(v / log(2), 2) for k, v in m.w.items() if k != "disagree"}))
    for g, y, w in sorted(rows, key=lambda r: -r[0]):
        print(f"  {y}: {g:.0f} {w}", end=";")

    with Pool() as pool:
        ons = ["".join(v for v, b in zip(VOWELS, bits) if b) for bits in product((0, 1), repeat=8)]
        jobs = [(words, base, on) for on in ons if len(on) > 1]
        found = sorted((r for rs in pool.imap_unordered(search, jobs) for r in rs), reverse=True)
        tests = {n: pool.map(held_out, [(words, s, n) for s in range(6)]) for n in (99, 4)}
        near = [(words, base, x, c) for x in uni if x != "#" for c in ("F", "B", None) if c != HARMONY.get(x)]
        near = sorted(pool.map(neighbour, near), reverse=True)
    print(f"\n\nall {len(found)} two-class tiers over the vowels, one weight: best")
    for g, f, b in found[:6]:
        print(f"  {f} | {b}: {g:.0f}")
    print("\nrelabel one segment, any letter, one weight: best")
    print("  " + "; ".join(f"{x} {c}: {g:.0f}" for g, x, c in near[:6]))
    for n, runs in tests.items():
        print(f"\nheld out, split by {'word' if n == 99 else f'first {n} letters'}: bits a word saved on the other half, 6 splits")
        for name in KINDS:
            g = sorted(t[name] for t in runs)
            print(f"  {name}: {g[0]:.3f} to {g[-1]:.3f}")


if __name__ == "__main__":
    main()
