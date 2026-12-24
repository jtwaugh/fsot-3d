"""Do spans licensed by checks on neighbouring slots give the costs of to_om and reach_radical?

    python3 lit/economy/span.py

For each word and tone output, list every labelling of the slots as inside or outside a span, keep
those that pass the local checks, and compare the number of slots inside with the checker's cost."""

import sys
from itertools import product
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("src", "tools", "checker")]

import evidence  # noqa: E402
import graphs  # noqa: E402

STEM = ("root", "suf")
ORDER = ["neg", "inf", "sm", "tm", "om", "root", "suf"]
TO_OM, REACH = 9, 10  # places in the checker's violation tuple


def spans(n, bad):
    """Every row of n labels (1 inside, 0 outside) with no bad pair. The word edge counts as outside."""
    out = [[]]
    for k in range(n):
        out = [s + [x] for s in out for x in (0, 1) if not bad(k, s[-1] if s else 0, x)]
    return out


def to_om(kind, H):
    def bad(k, was, now):
        starts = kind[k] == "om" and (k == 0 or kind[k - 1] != "om")
        return now != int(H[k] not in STEM and bool(starts or was))

    return spans(len(kind), bad)


def reach_radical(kind, H):
    def bad(k, was, now):
        after = k > 0 and kind[k - 1] != "root" and (H[k - 1] == "root" or was)
        return now != int(H[k] != "root" and bool(after))

    return spans(len(kind), bad)


def agrees(before, morph, after):
    n = morph[-1][2] + 1
    kind = [graphs.carrier(morph, k)[0] for k in range(n)]
    H = [(graphs.carrier(after, k) or (None,))[0] for k in range(n)]
    v = graphs.kinyarwanda(before, morph, after)
    found = (to_om(kind, H), reach_radical(kind, H))
    return all(len(s) == 1 and sum(s[0]) == v[i] for s, i in zip(found, (TO_OM, REACH)))


def form(f):
    """(outputs, how many agree) for one attested form."""
    morph = graphs.read(f["morph"])
    outs = [list(g) for gs in graphs.kinyarwanda_table(f).values() for g in gs]
    return len(outs), sum(agrees([], morph, g) for g in outs)


def short(n):
    """The same for every word of n moras with morphemes in order and a radical, and every placement
    of root and suffix H. Object markers and suffixes are one mora each."""
    total = good = 0
    for labels in product(range(len(ORDER)), repeat=n):
        if any(b < a for a, b in zip(labels, labels[1:])) or ORDER.index("root") not in labels:
            continue
        morph = []
        for i, x in enumerate(ORDER[k] for k in labels):
            if morph and morph[-1][0] == x and x not in ("om", "suf"):
                morph[-1] = (x, morph[-1][1], i)
            else:
                morph.append((x, i, i))
        for H in product((None, *STEM), repeat=n):
            g = []
            for i, h in enumerate(H):
                if h and g and g[-1][0] == h and g[-1][2] == i - 1:
                    g[-1] = (h, g[-1][1], i)
                elif h:
                    g.append((h, i, i))
            total += 1
            good += agrees([], morph, g)
    return n, total, good


def main():
    _, forms = evidence.load(ROOT / "evidence/kinyarwanda/forms.toml")
    with Pool() as pool:
        attested = pool.map(form, forms)
        words = pool.map(short, range(6, 0, -1), chunksize=1)
    total, good = (sum(x) for x in zip(*attested))
    print(f"{len(forms)} forms: {good} of {total} outputs agree")
    for n, t, g in words:
        print(f"all words of {n} moras: {g} of {t} outputs agree")
    return int(good != total or any(t != g for _, t, g in words))


if __name__ == "__main__":
    sys.exit(main())
