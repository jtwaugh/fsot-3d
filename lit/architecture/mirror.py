"""Does the price of a constraint change when its labels are swapped for others on the same tier?

For every constraint with a statement in tools/templates.py, replace each label of each tier by the next label of
that tier, in the order SPEC 7 lists them, and price the result with the same code. A tier with one label is left
alone. The swapped statement is a different constraint: Western Bade's ban on H after a voiced onset becomes a ban
on L after a voiceless one, and so on round each tier.

This says nothing about fit. A swapped constraint will usually get the forms wrong. It is about the price alone:
whether the code that chooses between grammars can prefer a constraint to its mirror image before any form is seen.

usage: python3 lit/architecture/mirror.py     a few seconds"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import score  # noqa: E402
import templates  # noqa: E402

from fsot.models import models  # noqa: E402


def swap(text, grammar):
    """Every tier:label, tier+label and tier-label moves to the next label of its tier."""

    def one(m):
        tier, sign, label = m[1], m[2], m[3]
        labels = [l for l in grammar.labels.get(tier, ()) if l is not None]
        if label not in labels or len(labels) < 2:
            return m[0]
        return f"{tier}{sign}{labels[(labels.index(label) + 1) % len(labels)]}"

    return re.sub(r"([a-z]+)([:+-])([^\s&|!@$]+)", one, text)


def walk(clause, grammar):
    return tuple(walk(x, grammar) if isinstance(x, tuple) else swap(x, grammar) if isinstance(x, str) else x for x in clause)


def main():
    same = changed = unmoved = 0
    shown = []
    for folder, name, constraint in templates.stated():
        grammar = models()[folder][name].grammar
        free = score.grammar_free(grammar)
        clauses = templates.statement(folder, name, constraint)
        mirror = [walk(c, grammar) for c in clauses]
        if mirror == [tuple(c) for c in clauses]:
            unmoved += 1
            continue
        a, b = templates.statement_bits(clauses, grammar, free), templates.statement_bits(mirror, grammar, free)
        same += a == b
        changed += a != b
        if a != b or (folder, constraint) in {("western-bade", "no_H_on_voiced"), ("tsonga", "no_H_through_depressor")}:
            shown.append((folder, name, constraint, clauses, mirror, a, b))
    print(f"constraints whose labels moved: {same + changed}; same price: {same}; different price: {changed}")
    print(f"constraints that name no label, so have no mirror here: {unmoved}")
    for folder, name, constraint, clauses, mirror, a, b in shown:
        print(f"\n{folder} / {name} / {constraint}: {a:.2f} bits against {b:.2f}\n  {clauses}\n  {mirror}")
    return changed


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
