"""Independent checker. Imports nothing from src/fsot; keep it that way.

Enumerates outputs up to a length, every alignment of each, and every ranking.
Markedness is given as a function from an output string to a violation count.
"""

from itertools import permutations
from operator import add


def candidates(word, pairs, names, marked, longest, forbidden=()):
    """{profile: set of outputs}, all alignments, nothing pruned.

    row[i] holds the faithfulness profile of every alignment of word[:i] with one output.
    The row for an output is built from the row for that output without its last symbol.
    """
    symbols = sorted({o for _, o in pairs if o})
    costs = {pair: tuple(cost.get(x, 0) for x in names) for pair, cost in pairs.items()}

    def extend(before, c):
        """The row after output symbol c, or the row of the empty output if before is None."""
        row = []
        for i in range(len(word) + 1):
            moves = []  # the last step of the alignment: (profiles before it, its pair)
            if before:
                moves.append((before[i], ("", c)))
            if before and i:
                moves.append((before[i - 1], (word[i - 1], c)))
            if i:
                moves.append((row[i - 1], (word[i - 1], "")))
            found = set() if before or i else {(0,) * len(names)}
            for profiles, pair in moves:
                if pair in costs:
                    found.update(tuple(map(add, p, costs[pair])) for p in profiles)
            row.append(found)
        return row

    table = {}
    level = {} if "" in forbidden else {"": extend(None, "")}
    for n in range(longest + 1):
        for out, row in level.items():
            mark = [marked[x](out) if x in marked else 0 for x in names]
            for p in row[-1]:
                table.setdefault(tuple(map(add, p, mark)), set()).add(out)
        if n < longest:
            level = {
                out + c: extend(row, c)
                for out, row in level.items()
                for c in symbols
                if not any((out + c).endswith(f) for f in forbidden)
            }
    return table


def ot_winner(table, order):
    best = min(table, key=lambda p: [p[i] for i in order])
    return best, table[best]


def all_ot_winners(table, k):
    return dict(ot_winner(table, order) for order in permutations(range(k)))


def hg_winners(table, weights):
    score = {p: sum(w * x for w, x in zip(weights, p)) for p in table}
    best = min(score.values())
    return best, set().union(*(table[p] for p in table if score[p] == best))


def count(*strings):
    """Occurrences, overlaps included, of the given substrings."""
    return lambda out: sum(out[i : i + len(s)] == s for s in strings for i in range(len(out)))
