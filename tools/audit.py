"""How far is each constraint in models.py from classical OT? Facts for lit/ot-audit.md.

Moreton (ROA-364) calls a constraint *markedness* if its violations do not depend on the input, and *faithfulness* if
it never charges the fully faithful candidate. A classical grammar has only those two kinds. Here two inputs are
compared only if they agree on the tiers GEN never changes, since no candidate is shared otherwise.

Every input the grammar's alphabet allows is covered, not only the entered ones. The search keeps each different
memory once. If it runs out of new memories with no counterexample, the property holds for words of every length;
if it stops at a limit, the answer is "unsettled".

    python3 tools/audit.py                     one line per constraint, all languages
    python3 tools/audit.py paraguayan-guarani  one language, with the smallest counterexamples
"""

import sys
from collections import namedtuple
from concurrent.futures import ProcessPoolExecutor
from os import cpu_count
from pathlib import Path

if __name__ == "__main__":
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "src"), str(Path(__file__).resolve().parent)]

import evidence
import labels
import templates
from score import grammar_free, strings

from fsot.engine import ot
from fsot.fragments import LINK, Correspondence, Fragment, Machine, PerSlot, joins, marks
from fsot.models import models

LIMIT = 200_000  # memories kept before giving up

Row = namedtuple("Row", "folder name constraint kind faithful marked violated charged right inputs templates made again")


def reader(c):
    """(start, step(state, i, o), end) for any constraint."""
    if isinstance(c, PerSlot):
        return None, lambda s, i, o: (None, c.cost(i, o)), lambda s: 0
    if isinstance(c, Machine):
        return c.start, lambda s, i, o: c.step(s, o), lambda s: 0
    return c.start, lambda s, i, o: c.step(s, c.sees(i), o), c.end or (lambda s: 0)


def charge(grammar, c, fragment, output):
    """Violations of one output (a Fragment) of one input."""
    start, step, end = reader(c)
    linked = grammar.link(fragment) if grammar.owners else fragment
    total, state = 0, start
    for i, o in zip(linked.slots, output.slots, strict=True):
        state, cost = step(state, dict(zip(grammar.tiers, i)), dict(zip(grammar.tiers, o)))
        total += cost
    return total + end(state)


def tail(p):
    """What the next slot could continue."""
    return tuple(m[-1] and (m[-1][0], True) if m else None for m in map(marks, p))


def owned(grammar, p):
    """Does every element that starts on this input slot belong to the slot's own owner?"""
    at = dict(zip(grammar.tiers, p))
    return all(
        not (at[t] and at[t][1]) or (at[by] and at[t][0].endswith(LINK + at[by][0]))
        for t, by in grammar.owners.items()
    )


def flat(cells, contours, tiers):
    """tail() in the form joins() reads on contour tiers."""
    return tuple((c,) if c and t in contours else c for t, c in zip(tiers, cells))


def search(grammar, start, moves, final):
    """Shortest path to a memory that final() accepts; else True if every memory was seen, or None at the limit.
    moves(memory) yields (step taken, next memory)."""
    seen, layer = {start}, [(start, ())]
    while layer:
        grown = []
        for memory, path in layer:
            for taken, after in moves(memory):
                if after in seen:
                    continue
                if final(after):
                    return (*path, taken)
                seen.add(after)
                grown.append((after, (*path, taken)))
                if len(seen) > LIMIT:
                    return None
        layer = grown
    return True


def alphabet(grammar):
    """{input primitive: the outputs GEN allows over it}"""
    out = {}
    back = {c: p for p, c in grammar.code.items()}
    for a, b in grammar.grammar.pairs:
        if a in back and owned(grammar, back[a]):
            out.setdefault(back[a], {})[grammar.decode[b]] = None
    return out


def inclusive(grammar):
    """Is the fully faithful candidate always available?"""
    return all(i in outs for i, outs in alphabet(grammar).items())


def never_charges_faithful(grammar, c):
    """True, None (unsettled), or an input whose faithful candidate is charged."""
    begin, step, end = reader(c)
    cells = {i: dict(zip(grammar.tiers, i)) for i, outs in alphabet(grammar).items() if i in outs}

    def follows(last, p):
        return joins(flat(last, grammar.contours, grammar.tiers), p)

    def moves(memory):
        last, state, _ = memory
        for i, at in cells.items():
            if follows(last, i):
                after, cost = step(state, at, at)
                yield i, (tail(i), after, cost > 0 or end(after) > 0)

    # An early charge is final, so the search never has to add charges up.
    found = search(grammar, ((None,) * len(grammar.tiers), begin, False), moves, lambda m: m[2])
    return found if found in (True, None) else Fragment(grammar.tiers, found, grammar.contours)


def ignores_input(grammar, c):
    """True, None (unsettled), or (input, input, output) where one output is charged differently for two inputs
    that agree on the tiers GEN never changes."""
    if isinstance(c, Machine):
        return True
    begin, step, end = reader(c)
    gen = alphabet(grammar)
    free = grammar_free(grammar)
    view = {p: dict(zip(grammar.tiers, p)) for i, outs in gen.items() for p in (i, *outs)}
    groups = {}
    for i in gen:
        groups.setdefault(tuple(x for t, x in zip(grammar.tiers, i) if t not in free), []).append(i)
    if isinstance(c, Correspondence) and all(len({c.sees(view[i]) for i in g}) == 1 for g in groups.values()):
        return True

    if isinstance(c, PerSlot) and all(
        len({c.cost(view[i], view[o]) for i in g}) == 1 for g in groups.values() for o in gen[g[0]]
    ):
        return True

    def follows(last, p):
        return joins(flat(last, grammar.contours, grammar.tiers), p)

    def moves(memory):
        (a, b, last), s, t, gap = memory
        for group in groups.values():
            left, right = [i for i in group if follows(a, i)], [i for i in group if follows(b, i)]
            if not left or not right:
                continue
            for o in gen[group[0]]:
                if not follows(last, o):
                    continue
                ones = [(i, step(s, view[i], view[o])) for i in left]
                twos = [(i, step(t, view[i], view[o])) for i in right]
                for i, (s2, x) in ones:
                    for j, (t2, y) in twos:
                        yield (i, j, o), ((tail(i), tail(j), tail(o)), s2, t2, gap + x - y)

    none = (None,) * len(grammar.tiers)
    found = search(
        grammar, ((none, none, none), begin, begin, 0), moves, lambda m: m[3] + end(m[1]) - end(m[2]) != 0
    )
    if found in (True, None):
        return found
    return tuple(Fragment(grammar.tiers, side, grammar.contours) for side in zip(*found))


def kind(faithful, marked):
    if None in (faithful, marked):
        return "unsettled"
    return {(1, 1): "both", (1, 0): "faithfulness", (0, 1): "markedness", (0, 0): "neither"}[
        faithful is True, marked is True
    ]


def kinds(key):
    """(faithful, marked) for one constraint."""
    folder, name, constraint = key
    grammar = models()[folder][name].grammar
    c = grammar.constraints[constraint]
    return never_charges_faithful(grammar, c), ignores_input(grammar, c)


def again(grammar, score, won):
    """Feed each winner back in as an input until it stays put: (most steps taken, inputs that end in a circle).
    Among tied winners the first in print order is followed. None if winners cannot be inputs (owner links)."""
    if grammar.owners:
        return None
    won, longest, circles = dict(won), 0, []
    for i in list(won):
        path = [i]
        while True:
            x = path[-1]
            if x not in won:
                won[x] = grammar.optimum(x, score)[1]
            if x in won[x]:
                break
            after = min(won[x], key=str)
            if after in path:
                circles.append(i)
                break
            path.append(after)
        longest = max(longest, len(path) - 1)
    return longest, circles


def uses(key):
    """What one analysis does with its constraints on the entered forms: (forms right, inputs, {constraint: (right
    forms whose winner violates it, inputs whose faithful candidate it charges)}, again())."""
    folder, name = key
    language, forms = evidence.load(evidence.ROOT / "evidence" / folder / "forms.toml")
    analysis = models()[folder][name]
    grammar, allowed = analysis.grammar, alphabet(analysis.grammar)
    forms = [f for f in forms if "fragment" in f]
    inputs = list(dict.fromkeys(f["fragment"] for f in forms))
    score = ot(grammar.grammar, *analysis.ranking)
    won = {i: grammar.optimum(i, score)[1] for i in inputs}
    right = [f["fragment"] for f in forms if evidence.attested(won[f["fragment"]], f, language["surface"])]
    linked = {i: grammar.link(i) if grammar.owners else i for i in inputs}
    linked = {i: x for i, x in linked.items() if all(p in allowed.get(p, ()) for p in x.slots)}
    out = {}
    for name in analysis.ranking:
        c = grammar.constraints[name]
        broken = {i: any(charge(grammar, c, i, o) for o in won[i]) for i in set(right)}
        out[name] = sum(broken[i] for i in right), sum(charge(grammar, c, i, x) > 0 for i, x in linked.items())
    return len(right), len(inputs), out, again(grammar, score, won)


def rows(folders=None):
    """One Row per constraint of each analysis. A constraint that analyses share is searched once."""
    chosen = [(f, n, a) for f, of in models().items() if not folders or f in folders for n, a in of.items()]
    first, share = {}, {}
    for f, n, a in chosen:
        for c in a.ranking:
            same = f, c, id(a.grammar.constraints[c]), repr(a.grammar.labels)
            share[f, n, c] = first.setdefault(same, (f, n, c))
    slow = sorted(first.values(), key=lambda k: k[0] != "kinyarwanda")
    with ProcessPoolExecutor(min(6, cpu_count() or 1)) as pool:
        used = pool.map(uses, [(f, n) for f, n, _ in chosen])
        found = dict(zip(slow, pool.map(kinds, slow)))
        used = dict(zip([(f, n) for f, n, _ in chosen], used))
    out = []
    for f, n, a in chosen:
        right, inputs, of, steps = used[f, n]
        for c in a.ranking:
            faithful, marked = found[share[f, n, c]]
            said = templates.statement(f, n, c)
            made = [m.tier for m in labels.used(f, said, () if said else strings(a.grammar.constraints[c]))]
            shapes = [x[2][0] if x[0] == "each" else x[0] for x in said] if said else ["no template"]
            out.append(Row(f, n, c, kind(faithful, marked), faithful, marked, of[c][0], of[c][1], right, inputs,
                           tuple(dict.fromkeys(shapes)), tuple(dict.fromkeys(made)), steps))  # fmt: skip
    return out


def main(args):
    if unknown := set(args) - set(models()):
        raise SystemExit(f"unknown language: {', '.join(sorted(unknown))}")
    table = rows(args)
    for folder in dict.fromkeys(r.folder for r in table):
        for name, a in models()[folder].items():
            mine = {r.constraint: r for r in table if (r.folder, r.name) == (folder, name)}
            has = "has" if inclusive(a.grammar) else "does not always have"
            print(f"\n{folder} {name}: GEN {has} the faithful candidate; {mine[a.ranking[0]].right} forms right")
            if steps := mine[a.ranking[0]].again:
                print(f"  winners fed back in settle within {steps[0]} step{'s' * (steps[0] != 1)}"
                      + (f", but {len(steps[1])} inputs go round in a circle" if steps[1] else ", with no circles"))
            for c in a.ranking:
                r = mine[c]
                print(f"  {c:30}{r.kind:14}winners violate {r.violated:<4}charges faithful {r.charged} of "
                      f"{r.inputs:<4}{', '.join(r.templates)}" + (f"; made up: {', '.join(r.made)}" if r.made else ""))
                if args and r.kind in ("neither", "faithfulness") and r.marked not in (True, None):
                    print("      same output, different charge:", *(str(x).replace("\n", "\n        ") for x in r.marked),
                          sep="\n        ")
                if args and r.kind == "neither":
                    print("      faithful output charged:\n        " + str(r.faithful).replace("\n", "\n        "))
    count = {}
    for r in table:
        count.setdefault(r.kind, set()).add((r.folder, r.constraint))
    print("\n" + ", ".join(f"{k} {len(v)}" for k, v in sorted(count.items())))


if __name__ == "__main__":
    main(sys.argv[1:])
