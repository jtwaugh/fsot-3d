"""Search, check against every output, add the wrong winners as rivals, and search again.

    python3 lit/leftovers/refine.py loss|mora|all mark [mark ...]

Ends with a grammar that is right for every output, or with "no grammar", which holds for the pattern space
of search.py (one or two slots) and the drawing of the attested output that the listed ranking prefers.
Under a minute for loss and mora; "all vowel last low" takes about nine."""

import sys

import search
import verify

graphs = search.graphs


def text(pattern):
    """A pattern of search.py as text for verify.py."""
    slots = []
    for s in pattern:
        s = [c if isinstance(c, str) else "=".join(c) for c in s]
        slots.append("#" if "edge=#" in s else " ".join(s))
    return " | ".join(slots).replace("syll=", "syllable=").replace("=+", "=y").replace("=-", "=n")


def attempt(job):
    use, new, only = job
    t = verify.bemba(use, new, only)()
    order, _, bad = t.run()
    return order, bad, t.seen


def main(group, use, limit=4, at_once=6):
    forms = search.load("copperbelt-bemba")
    skip = {"loss": search.MORA, "mora": search.LOSS, "all": []}[group]
    some = [f for f in forms if f["id"] not in skip]
    by_id, only = {f["id"]: f for f in some}, {f["id"] for f in some}
    sample = search.bemba_sample(forms, some)
    for turn in range(1, 30):
        enough, size, ways, *_ = search.try_tiers(search.bemba_rows(some, sample, use), limit)
        if not enough or size is None:
            print(f"{group}, {use}: " + ("NO grammar" if not enough else f"more than {limit} new constraints") + f", turn {turn}")
            return
        ways = sorted(ways, key=lambda w: sum(len(s) for p in w for s in p))[:at_once]
        texts = [[text(p) for p in w] for w in ways]
        added = 0
        for new, (order, bad, seen) in zip(texts, search.spread(attempt, [(use, new, only) for new in texts])):
            if order:
                print(f"{group}, {use}: all {len(some)} right with {size} new constraint(s), turn {turn}, {len(bad)} disagreements")
                print("    " + "\n    ".join(order), flush=True)
                return
            for i, g in seen:
                f, key = by_id[i], tuple(sorted(g, key=lambda e: e[1]))
                if key not in sample[i][1]:
                    tiers = [graphs.read(f[t]) for t in ("tone", "syllable", "word", "phrase")]
                    sample[i][1][key] = graphs.bemba(*tiers, list(key))
                    added += 1
        print(f"{group}, {use}: turn {turn}, {size} new, {added} rivals added; tried {texts[0]}", flush=True)
        assert added


if __name__ == "__main__":
    main(sys.argv[1], tuple(sys.argv[2:]))
