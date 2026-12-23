"""Multipartite graph fragments and their compilation to the engine (SPEC 6)."""

from dataclasses import dataclass
from itertools import product

from .engine import contenders, optimum
from .grammar import Grammar, Markedness

EDGE = "#"


@dataclass(frozen=True)
class Fragment:
    """tiers: names in order. slots: one primitive per slot; a primitive holds one cell per
    tier: None (empty) or a mark (label, starts), where starts is False if the element
    continues. On the tiers in contours a cell is instead a tuple of zero, one or two marks."""

    tiers: tuple
    slots: tuple
    contours: tuple = ()

    def __post_init__(self):
        if unknown := set(self.contours) - set(self.tiers):
            raise ValueError(f"unknown contour tiers: {unknown}")
        object.__setattr__(self, "contours", tuple(t for t in self.tiers if t in self.contours))
        for t in self.contours:
            if not all(_contour(c) for c in self.row(t)):
                raise ValueError(f"{t}: a slot holds at most two elements, with different labels, the second one new")
        for x, y in zip(self.slots, self.slots[1:]):
            if not joins(x, y):
                raise ValueError("an element continues from a slot that does not carry it")

    @classmethod
    def parse(cls, rows, contours=()):
        """rows: {tier: "H - L"}. Cells are a label, "-" (continue), "." (empty), or, in the
        first slot only, "-H" (an open element). On the tiers in contours, "/" separates two
        elements on one slot, as in "H/L" or "-/L"."""
        columns = []
        for tier, row in rows.items():
            cells, last = [], None
            for k, text in enumerate(row.split()):
                cell = []
                for part in text.split("/") if text != "." else ():
                    if part in ("", "."):
                        raise ValueError(f"{tier}: cannot read '{text}'")
                    if part == "-":
                        if last is None:
                            raise ValueError(f"{tier}: nothing for '-' to continue in '{row}'")
                        cell.append((last[0], False))
                    elif part.startswith("-"):
                        if k:
                            raise ValueError(f"{tier}: an open element must be in the first slot")
                        cell.append((part[1:], False))
                    else:
                        cell.append((part, True))
                if len(cell) > 1 and tier not in contours:
                    raise ValueError(f"{tier}: '{text}' is a contour, but this is not a contour tier")
                last = cell[-1] if cell else None
                cells.append(tuple(cell) if tier in contours else last)
            columns.append(cells)
        if len({len(c) for c in columns}) != 1:
            raise ValueError("every tier needs one cell per slot")
        return cls(tuple(rows), tuple(zip(*columns)), tuple(contours))

    def __len__(self):
        return len(self.slots)

    def __add__(self, other):
        if (self.tiers, self.contours) != (other.tiers, other.contours):
            raise ValueError("fragments have different tiers")
        return Fragment(self.tiers, self.slots + other.slots, self.contours)

    def row(self, tier):
        i = self.tiers.index(tier)
        return [s[i] for s in self.slots]

    def labels(self, tier):
        """The label on each slot ("H/L" for a contour), ignoring which slots share an element."""
        return tuple("/".join(label for label, _ in marks(c)) or None for c in self.row(tier))

    def elements(self, tier):
        """The graph itself: [(label, first slot, last slot, open)] in tier order."""
        out = []
        for k, cell in enumerate(self.row(tier)):
            for label, starts in marks(cell):
                if starts or k == 0:
                    out.append((label, k, k, not starts))
                else:
                    label, first, _, open_ = out.pop()
                    out.append((label, first, k, open_))
        return out

    def __str__(self):
        def show(k, cell):
            return "/".join(l if starts else ("-" if k else "-" + l) for l, starts in marks(cell)) or "."

        wide = max(map(len, self.tiers))
        return "\n".join(
            f"{t.ljust(wide)}  " + " ".join(show(k, c) for k, c in enumerate(self.row(t))) for t in self.tiers
        )


def marks(cell):
    """The elements of any cell in order, as (label, starts)."""
    if not cell:
        return ()
    return cell if isinstance(cell[0], tuple) else (cell,)


def _contour(cell):
    """Is this a well-formed cell of a contour tier?"""
    if not isinstance(cell, tuple) or not all(isinstance(m, tuple) for m in cell):
        return False
    return len(cell) < 2 or (len(cell) == 2 and cell[0][0] != cell[1][0] and cell[1][1])


def joins(x, y):
    """Can primitive y stand right after primitive x?"""
    for a, b in zip(map(marks, x), map(marks, y)):
        if b and not b[0][1] and not (a and a[-1][0] == b[0][0]):
            return False
    return True


def primitives(labels, contours=()):
    """Every one-slot fragment over {tier: labels}, None meaning an empty cell."""

    def cells(tier, ls):
        single = [c for l in ls for c in ([None] if l is None else [(l, True), (l, False)])]
        if tier not in contours:
            return single
        pairs = [(m, (l, True)) for m in single if m for l in ls if l not in (None, m[0])]
        return [marks(c) for c in single] + pairs

    return list(product(*(cells(t, ls) for t, ls in labels.items())))


# --- constraints ------------------------------------------------------------


@dataclass(frozen=True)
class PerSlot:
    cost: object


@dataclass(frozen=True)
class Machine:
    """Reads primitives. step(state, {tier: cell}) -> (state, violations); state restarts at
    EDGE. Cells are as in Fragment."""

    start: object
    step: object


@dataclass(frozen=True)
class Correspondence:
    """step(state, seen, {tier: cell}) -> (state, violations), where seen = sees(input slot)."""

    start: object
    step: object
    sees: object


def correspondence(start, step, sees):
    """sees({tier: cell}) must be hashable and small: it multiplies the output alphabet."""
    return Correspondence(start, step, sees)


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
    """One violation per occurrence in the output. Tiers not mentioned can hold anything.
    Whole cells are compared, so "H" does not match "H/L"."""
    patterns = [[{t: marks(c) for t, c in zip(f.tiers, s)} for s in f.slots] for f in fragments]
    if not all(patterns):
        raise ValueError("a banned fragment needs at least one slot")
    return Machine(frozenset(), _matcher(patterns, lambda want, x: all(marks(x[t]) == c for t, c in want.items())))


def banned_on_tier(tier, *patterns):
    """One violation per run of labels adjacent on the tier, whatever slots lie between."""
    if not all(patterns):
        raise ValueError("a tier pattern needs at least one label")
    match = _matcher(patterns, lambda want, label: want == label)

    def step(state, x):
        total = 0
        for label, starts in marks(x[tier]):
            if starts:
                state, found = match(state, label)
                total += found
        return state, total

    return Machine(frozenset(), step)


# --- compiling --------------------------------------------------------------


class FragmentGrammar:
    """labels: {tier: labels}, with None in a list if the tier may be empty on a slot.
    free: {tier: labels} that GEN may put on that tier of any output slot.
    contours: tiers where a slot may hold two elements, in inputs and in outputs.
    constraints: {name: per_slot(...), banned_fragments(...), banned_on_tier(...) or
    correspondence(...)}. An output symbol is a primitive plus what the correspondences see
    of the input slot under it; decode drops the second part."""

    def __init__(self, labels, free, constraints, contours=()):
        self.tiers = tuple(labels)
        self.contours = tuple(t for t in self.tiers if t in contours)
        self.labels = labels
        unknown = set(free) - set(labels)
        if unknown:
            raise ValueError(f"unknown free tiers: {unknown}")
        if unknown := set(contours) - set(labels):
            raise ValueError(f"unknown contour tiers: {unknown}")
        inputs = primitives(labels, contours)
        outputs = primitives({t: free.get(t, ls) for t, ls in labels.items()}, contours)
        view = {p: dict(zip(self.tiers, p)) for p in inputs + outputs}
        watching = [n for n, c in constraints.items() if isinstance(c, Correspondence)]
        seen = {i: tuple(constraints[n].sees(view[i]) for n in watching) for i in inputs}
        symbols = list(dict.fromkeys([((), i) for i in inputs] + [(s, o) for s in seen.values() for o in outputs]))
        char = {x: chr(0x4E00 + k) for k, x in enumerate(symbols)}
        self.code = {i: char[(), i] for i in inputs}
        self.decode = {c: p for (_, p), c in char.items()}
        self.sight = {c: dict(zip(watching, s)) for (s, _), c in char.items() if s}
        fixed = [i for i, t in enumerate(self.tiers) if t not in free]
        pairs = {(EDGE, EDGE): {}}
        for i in inputs:
            for o in outputs:
                if all(i[k] == o[k] for k in fixed):
                    cost = {n: c.cost(view[i], view[o]) for n, c in constraints.items() if isinstance(c, PerSlot)}
                    pairs[self.code[i], char[seen[i], o]] = cost
        used = {o for _, o in pairs if o != EDGE}
        alphabet = [EDGE, *sorted(used)]
        forbidden = self._dfa((None,) * len(self.tiers), self._join, alphabet)
        marked = {
            n: self._dfa(c.start, self._reader(n, c, view), alphabet)
            for n, c in constraints.items()
            if not isinstance(c, PerSlot)
        }
        self.grammar = Grammar(tuple(constraints), pairs, marked, forbidden)

    def _join(self, last, x):
        """The state is the label that each tier's next slot could continue."""
        p = self.decode[x]
        before = tuple(label and (label, True) for label in last)
        return tuple(m[-1][0] if m else None for m in map(marks, p)), int(not joins(before, p))

    def _reader(self, name, c, view):
        if isinstance(c, Correspondence):
            return lambda s, x: c.step(s, self.sight[x][name], view[self.decode[x]])
        return lambda s, x: c.step(s, view[self.decode[x]])

    def _dfa(self, start, step, alphabet):
        delta, todo = {}, [start]
        while todo:
            s = todo.pop()
            if s in delta:
                continue
            delta[s] = {c: (start, 0) if c == EDGE else step(s, c) for c in alphabet}
            todo += [to for to, _ in delta[s].values()]
        return Markedness(start, delta)

    def encode(self, fragment):
        if fragment.tiers != self.tiers:
            raise ValueError(f"expected tiers {self.tiers}, got {fragment.tiers}")
        if fragment.contours != self.contours:
            raise ValueError(f"expected contour tiers {self.contours}, got {fragment.contours}")
        if any(m and not m[0][1] for m in map(marks, fragment.slots[0])):
            raise ValueError("an input must not start with an open element")
        missing = [s for s in fragment.slots if s not in self.code]
        if missing:
            raise ValueError(f"not in this grammar's alphabet: {missing[0]}")
        return EDGE + "".join(self.code[s] for s in fragment.slots)

    def _fragments(self, outputs):
        return {Fragment(self.tiers, tuple(self.decode[c] for c in o[1:]), self.contours) for o in outputs}

    def optimum(self, fragment, score):
        best, outputs = optimum(self.grammar, self.encode(fragment), score)
        return best, self._fragments(outputs)

    def contenders(self, fragment):
        found = contenders(self.grammar, self.encode(fragment))
        return {p: self._fragments(outs) for p, outs in found.items()}
