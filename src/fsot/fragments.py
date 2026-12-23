"""Multipartite graph fragments and their compilation to the engine (SPEC 6)."""

from dataclasses import dataclass
from itertools import product

from .engine import contenders, optimum
from .grammar import Grammar, Markedness

EDGE = "#"


@dataclass(frozen=True)
class Fragment:
    """tiers: names in order. slots: one primitive per slot; a primitive holds, for each
    tier, None (empty) or (label, starts), where starts is False if the element continues."""

    tiers: tuple
    slots: tuple

    def __post_init__(self):
        for x, y in zip(self.slots, self.slots[1:]):
            if not joins(x, y):
                raise ValueError("an element continues from a slot that does not carry it")

    @classmethod
    def parse(cls, rows):
        """rows: {tier: "H - L"}. Cells are a label, "-" (continue), "." (empty), or, in the
        first slot only, "-H" (an open element)."""
        columns = []
        for tier, row in rows.items():
            cells, last = [], None
            for k, text in enumerate(row.split()):
                if text == ".":
                    cell = None
                elif text == "-":
                    if last is None:
                        raise ValueError(f"{tier}: nothing for '-' to continue in '{row}'")
                    cell = (last[0], False)
                elif text.startswith("-"):
                    if k:
                        raise ValueError(f"{tier}: an open element must be in the first slot")
                    cell = (text[1:], False)
                else:
                    cell = (text, True)
                cells.append(cell)
                last = cell
            columns.append(cells)
        if len({len(c) for c in columns}) != 1:
            raise ValueError("every tier needs one cell per slot")
        return cls(tuple(rows), tuple(zip(*columns)))

    def __len__(self):
        return len(self.slots)

    def __add__(self, other):
        if self.tiers != other.tiers:
            raise ValueError("fragments have different tiers")
        return Fragment(self.tiers, self.slots + other.slots)

    def row(self, tier):
        i = self.tiers.index(tier)
        return [s[i] for s in self.slots]

    def labels(self, tier):
        """The label on each slot, ignoring which slots share an element."""
        return tuple(c and c[0] for c in self.row(tier))

    def elements(self, tier):
        """The graph itself: [(label, first slot, last slot, open)] in tier order."""
        out = []
        for k, cell in enumerate(self.row(tier)):
            if cell and (cell[1] or k == 0):
                out.append((cell[0], k, k, not cell[1]))
            elif cell:
                label, first, _, open_ = out.pop()
                out.append((label, first, k, open_))
        return out

    def __str__(self):
        def show(k, cell):
            if cell is None:
                return "."
            return cell[0] if cell[1] else ("-" if k else "-" + cell[0])

        wide = max(map(len, self.tiers))
        return "\n".join(
            f"{t.ljust(wide)}  " + " ".join(show(k, c) for k, c in enumerate(self.row(t))) for t in self.tiers
        )


def joins(x, y):
    """Can primitive y stand right after primitive x?"""
    return all(b is None or b[1] or (a is not None and a[0] == b[0]) for a, b in zip(x, y))


def primitives(labels):
    """Every one-slot fragment over {tier: labels}, None meaning an empty cell."""
    cells = [[c for l in ls for c in ([None] if l is None else [(l, True), (l, False)])] for ls in labels.values()]
    return list(product(*cells))


# --- constraints ------------------------------------------------------------


@dataclass(frozen=True)
class PerSlot:
    cost: object


@dataclass(frozen=True)
class Machine:
    """Reads primitives. step(state, {tier: cell}) -> (state, violations); state restarts at EDGE."""

    start: object
    step: object


def per_slot(cost):
    """cost(i, o) -> violations, where i and o are {tier: cell} for one slot."""
    return PerSlot(cost)


def _matcher(patterns, fits):
    """Counts occurrences of patterns, overlaps included. State: the partial matches."""

    def step(state, x):
        live = [(i, k) for i, k in state] + [(i, 0) for i in range(len(patterns))]
        grown = [(i, k + 1) for i, k in live if fits(patterns[i][k], x)]
        done = sum(k == len(patterns[i]) for i, k in grown)
        return frozenset((i, k) for i, k in grown if k < len(patterns[i])), done

    return step


def banned_fragments(*fragments):
    """One violation per occurrence in the output. Tiers not mentioned can hold anything."""
    patterns = [[dict(zip(f.tiers, s)) for s in f.slots] for f in fragments]
    if not all(patterns):
        raise ValueError("a banned fragment needs at least one slot")
    return Machine(frozenset(), _matcher(patterns, lambda want, x: all(x[t] == c for t, c in want.items())))


def banned_on_tier(tier, *patterns):
    """One violation per run of labels adjacent on the tier, whatever slots lie between."""
    if not all(patterns):
        raise ValueError("a tier pattern needs at least one label")
    match = _matcher(patterns, lambda want, cell: want == cell[0])

    def step(state, x):
        cell = x[tier]
        return match(state, cell) if cell and cell[1] else (state, 0)

    return Machine(frozenset(), step)


# --- compiling --------------------------------------------------------------


class FragmentGrammar:
    """labels: {tier: labels}, with None in a list if the tier may be empty on a slot.
    free: {tier: labels} that GEN may put on that tier of any output slot.
    constraints: {name: per_slot(...), banned_fragments(...) or banned_on_tier(...)}."""

    def __init__(self, labels, free, constraints):
        self.tiers = tuple(labels)
        self.labels = labels
        unknown = set(free) - set(labels)
        if unknown:
            raise ValueError(f"unknown free tiers: {unknown}")
        inputs = primitives(labels)
        outputs = primitives({t: free.get(t, ls) for t, ls in labels.items()})
        everything = list(dict.fromkeys(inputs + outputs))
        self.code = {p: chr(0x4E00 + i) for i, p in enumerate(everything)}
        self.decode = {c: p for p, c in self.code.items()}
        view = {p: dict(zip(self.tiers, p)) for p in everything}
        fixed = [i for i, t in enumerate(self.tiers) if t not in free]
        pairs = {(EDGE, EDGE): {}}
        for i in inputs:
            for o in outputs:
                if all(i[k] == o[k] for k in fixed):
                    cost = {n: c.cost(view[i], view[o]) for n, c in constraints.items() if isinstance(c, PerSlot)}
                    pairs[self.code[i], self.code[o]] = cost
        used = {o for _, o in pairs if o != EDGE}
        alphabet = [EDGE, *sorted(used)]
        blank = (None,) * len(self.tiers)
        forbidden = tuple(
            a + b for a in alphabet for b in alphabet[1:] if not joins(self.decode.get(a, blank), self.decode[b])
        )
        marked = {
            n: self._dfa(c, alphabet, view) for n, c in constraints.items() if isinstance(c, Machine)
        }
        self.grammar = Grammar(tuple(constraints), pairs, marked, forbidden)

    def _dfa(self, machine, alphabet, view):
        delta, todo = {}, [machine.start]
        while todo:
            s = todo.pop()
            if s in delta:
                continue
            delta[s] = {
                c: (machine.start, 0) if c == EDGE else machine.step(s, view[self.decode[c]]) for c in alphabet
            }
            todo += [to for to, _ in delta[s].values()]
        return Markedness(machine.start, delta)

    def encode(self, fragment):
        if fragment.tiers != self.tiers:
            raise ValueError(f"expected tiers {self.tiers}, got {fragment.tiers}")
        if any(cell and not cell[1] for cell in fragment.slots[0]):
            raise ValueError("an input must not start with an open element")
        missing = [s for s in fragment.slots if s not in self.code]
        if missing:
            raise ValueError(f"not in this grammar's alphabet: {missing[0]}")
        return EDGE + "".join(self.code[s] for s in fragment.slots)

    def _fragments(self, outputs):
        return {Fragment(self.tiers, tuple(self.decode[c] for c in o[1:])) for o in outputs}

    def optimum(self, fragment, score):
        best, outputs = optimum(self.grammar, self.encode(fragment), score)
        return best, self._fragments(outputs)

    def contenders(self, fragment):
        found = contenders(self.grammar, self.encode(fragment))
        return {p: self._fragments(outs) for p, outs in found.items()}
