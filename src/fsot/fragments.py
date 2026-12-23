"""Multipartite graph fragments and their compilation to the engine (SPEC 6)."""

from dataclasses import dataclass
from itertools import product

from .engine import add, contenders, optimum
from .grammar import Grammar, Markedness

EDGE = "#"
LINK = "@"  # H@root is an H that belongs to a root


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

    def heard(self, tier):
        """labels(tier) without owner links: "H" for "H@root"."""
        return tuple(c and "/".join(l.split(LINK)[0] for l in c.split("/")) for c in self.labels(tier))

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
    """step(state, seen, {tier: cell}) -> (state, violations), where seen = sees(input slot).
    end(state), if given, is the violations charged when the word ends."""

    start: object
    step: object
    sees: object
    end: object = None


def correspondence(start, step, sees, end=None):
    """sees({tier: cell}) must be hashable and small: it multiplies the output alphabet."""
    return Correspondence(start, step, sees, end)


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


class _Lazy:
    """A Grammar whose arcs are computed when first asked for. State 0 is the start; arcs[q] is
    {input symbol: [(next, output, profile)]}, all that engine.contenders reads."""

    def __init__(self, names, pairs, machines, ban):
        """machines: {name: (start, step, end)}; ban: (start, step), never violated."""
        self.names, self.arcs, self.pairs = names, self, pairs
        self._ways, self._steps, self._ban = {}, machines, ban[1]
        for (i, o), cost in pairs.items():
            self._ways.setdefault(i, []).append((o, cost))
        self._start = (ban[0], *(start for start, _, _ in machines.values()))
        self._ids, self._states, self._rows = {self._start: 0}, [self._start], {}

    def __getitem__(self, q):
        return _Row(self, q)

    def ways(self, q, i):
        if (q, i) not in self._rows:
            self._rows[q, i] = [arc for o, cost in self._ways.get(i, ()) if (arc := self._arc(q, o, cost))]
        return self._rows[q, i]

    def _arc(self, q, o, faith):
        last, *inner = self._states[q]
        if o == EDGE:
            to = self._start
            cost = {n: end(s) if end else 0 for (n, (_, _, end)), s in zip(self._steps.items(), inner)}
        else:
            last, bad = self._ban(last, o)
            if bad:
                return None
            moved = [step(s, o) for (_, step, _), s in zip(self._steps.values(), inner)]
            to, cost = (last, *(s for s, _ in moved)), dict(zip(self._steps, (v for _, v in moved)))
        if to not in self._ids:
            self._ids[to] = len(self._states)
            self._states.append(to)
        return self._ids[to], o, tuple(cost.get(n, 0) + faith.get(n, 0) for n in self.names)


class _Row:
    def __init__(self, lazy, q):
        self.lazy, self.q = lazy, q

    def get(self, i, default=()):
        return self.lazy.ways(self.q, i) or default


def _lazy_optimum(g, word, score):
    """engine.optimum without the pruning bound, which needs every state."""
    zero = score((0,) * len(g.names))
    cells = {0: (zero, {""})}
    for a in word:
        nxt = {}
        for q, (c, outs) in cells.items():
            for to, o, w in g.arcs[q].get(a):
                v = add(c, score(w))
                if to not in nxt or v < nxt[to][0]:
                    nxt[to] = (v, set())
                if v == nxt[to][0]:
                    nxt[to][1].update(s + o for s in outs)
        cells = nxt
    if not cells:
        return None, set()
    best = min(c for c, _ in cells.values())
    return best, set().union(*(outs for c, outs in cells.values() if c == best))


class FragmentGrammar:
    """labels: {tier: labels}, with None in a list if the tier may be empty on a slot.
    free: {tier: labels} that GEN may put on that tier of any output slot.
    contours: tiers where a slot may hold two elements, in inputs and in outputs.
    constraints: {name: per_slot(...), banned_fragments(...), banned_on_tier(...) or
    correspondence(...)}. An output symbol is a primitive plus what the correspondences see
    of the input slot under it; decode drops the second part.
    owners: {tier: owner tier}. encode links each input element of the first tier to the element
    of the second on the slot where it starts, so labels and free hold linked labels ("H@root").
    whole: False if the grammar is too large to build. Then only optimum and contenders work."""

    def __init__(self, labels, free, constraints, contours=(), owners=None, whole=True):
        self.tiers = tuple(labels)
        self.contours = tuple(t for t in self.tiers if t in contours)
        self.labels = labels
        unknown = set(free) - set(labels)
        if unknown:
            raise ValueError(f"unknown free tiers: {unknown}")
        if unknown := set(contours) - set(labels):
            raise ValueError(f"unknown contour tiers: {unknown}")
        self.owners = dict(owners or {})
        if unknown := {*self.owners, *self.owners.values()} - set(labels):
            raise ValueError(f"unknown owner tiers: {unknown}")
        if both := {*self.owners, *self.owners.values()} & set(contours):
            raise ValueError(f"owner links are not available on contour tiers: {both}")
        self.closes = any(isinstance(c, Correspondence) and c.end for c in constraints.values())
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
        self.names = tuple(constraints)
        self.whole, self.constraints, self._found = whole, constraints, {}
        if not whole:
            machines = {
                n: (c.start, self._reader(n, c, view), getattr(c, "end", None))
                for n, c in constraints.items()
                if not isinstance(c, PerSlot)
            }
            self.grammar = _Lazy(self.names, pairs, machines, ((None,) * len(self.tiers), self._join))
            return
        forbidden = self._dfa((None,) * len(self.tiers), self._join, alphabet)
        marked = {
            n: self._dfa(c.start, self._reader(n, c, view), alphabet, getattr(c, "end", None))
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

    def _dfa(self, start, step, alphabet, end=None):
        delta, todo = {}, [start]
        while todo:
            s = todo.pop()
            if s in delta:
                continue
            delta[s] = {c: (start, end(s) if end else 0) if c == EDGE else step(s, c) for c in alphabet}
            todo += [to for to, _ in delta[s].values()]
        return Markedness(start, delta)

    def link(self, fragment):
        """The input with its owner links drawn."""
        rows = {t: fragment.row(t) for t in fragment.tiers}
        for tier, owner in self.owners.items():
            held = None
            for k, (cell, by) in enumerate(zip(rows[tier], fragment.row(owner))):
                if cell and cell[1]:
                    if by is None:
                        raise ValueError(f"{tier}: the element on slot {k + 1} has no owner on {owner}")
                    held = cell[0] + LINK + by[0]
                rows[tier][k] = cell and (held, cell[1])
        return Fragment(fragment.tiers, tuple(zip(*rows.values())), fragment.contours)

    def encode(self, fragment):
        if fragment.tiers != self.tiers:
            raise ValueError(f"expected tiers {self.tiers}, got {fragment.tiers}")
        if fragment.contours != self.contours:
            raise ValueError(f"expected contour tiers {self.contours}, got {fragment.contours}")
        if any(m and not m[0][1] for m in map(marks, fragment.slots[0])):
            raise ValueError("an input must not start with an open element")
        if self.owners:
            fragment = self.link(fragment)
        missing = [s for s in fragment.slots if s not in self.code]
        if missing:
            raise ValueError(f"not in this grammar's alphabet: {missing[0]}")
        return EDGE + "".join(self.code[s] for s in fragment.slots) + EDGE * self.closes

    def _fragments(self, outputs):
        return {Fragment(self.tiers, tuple(self.decode[c] for c in o if c != EDGE), self.contours) for o in outputs}

    def optimum(self, fragment, score):
        best, outputs = (optimum if self.whole else _lazy_optimum)(self.grammar, self.encode(fragment), score)
        return best, self._fragments(outputs)

    def contenders(self, fragment):
        word = self.encode(fragment)
        if word not in self._found:
            self._found[word] = contenders(self.grammar, word)
        found = self._found[word]
        return {p: self._fragments(outs) for p, outs in found.items()}
