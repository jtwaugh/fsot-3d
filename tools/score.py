"""Price every listed grammar in bits against simply listing its forms.

usage: score.py [language folder ...] [-v]     -v also prints each constraint's price

Both codes were written down before any total was run. Do not tune them to a result: change one only with a
reason that does not mention a total, and rerun everything.

What is priced. Both sides are given the input rows and have to supply the outputs. Forms with the same input
and output count once.

  List      which slots change, log2(n + 1) + log2 C(n, k), and what each becomes, log2(other values of a slot)
  Grammar   its constraints, log2(m!) for the ranking of m of them, which forms it misses (the same subset
            code), and the list code for those forms alone

Two codes for the constraints. Neither uses a size chosen by hand for a particular constraint.

  machine   The constraint as a finite-state machine with the fewest states. Each state is a decision tree over
            the slot. A node costs 1 bit, plus log2(tests) if it asks a question, or log2(states) +
            log2(largest cost + 1) if it is a leaf. Trees are built greedily.
  program   The constraint as the code in models.py that defines it, 5 bits per syntax node and 5 per name or
            constant. A function or table used by several constraints is paid for once. Helpers from
            fragments.py cost one symbol. A list of banned fragments is written out in full.

Both are upper bounds: a shorter description may exist. So "costs more than the list" is about these
descriptions, not about every way to state the grammar. The room per constraint does not depend on them."""

import ast
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import cache
from math import comb, inf, lgamma, log, log2
from os import cpu_count
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import evidence  # noqa: E402

from fsot import models as model_source  # noqa: E402
from fsot import ot  # noqa: E402
from fsot.fragments import Correspondence, PerSlot, marks  # noqa: E402
from fsot.models import models  # noqa: E402

SYMBOL = 5  # bits, as in code A of lit/economy/tsua.py
SHUFFLES = 200


# --- the forms --------------------------------------------------------------


def subset(k, n):
    """Bits to say which k of n things are marked, k included."""
    return log2(n + 1) + log2(comb(n, k))


def heard(fragment, surface):
    return fragment.heard(surface)


def list_bits(pairs, values):
    """pairs: [(input labels, output labels)]. values: how many things a slot of the surface tier can hold."""
    slots = [(a, b) for x, y in pairs for a, b in zip(x, y)]
    changed = sum(a != b for a, b in slots)
    return subset(changed, len(slots)) + changed * log2(max(values - 1, 1))


def data_bits(pairs, right, values):
    """Bits for the outputs once the grammar is known. right: did it get each form?"""
    wrong = [p for p, ok in zip(pairs, right) if not ok]
    return subset(len(wrong), len(pairs)) + (list_bits(wrong, values) if wrong else 0)


def slot_values(grammar, surface):
    """How many different things can be heard on one slot."""
    k = grammar.tiers.index(surface)
    cells = {p[k] for p in grammar.decode.values()}
    return len({"/".join(l.split("@")[0] for l, _ in marks(c)) for c in cells})


# --- code 1: machines -------------------------------------------------------


def questions(tiers, free, labels, seen):
    """{name: test(i, o, s)} for one slot: input cells, output cells, and what a correspondence sees of the input."""
    out = {}

    def about(side, tier, get):
        for label in labels[tier]:
            if label is not None:
                out[f"{side}.{tier} has {label}"] = lambda *x, l=label: any(m[0] == l for m in marks(get(*x)[tier]))
                out[f"{side}.{tier} starts {label}"] = lambda *x, l=label: (l, True) in marks(get(*x)[tier])
        out[f"{side}.{tier} is empty"] = lambda *x: not marks(get(*x)[tier])
        out[f"{side}.{tier} starts"] = lambda *x: any(m[1] for m in marks(get(*x)[tier]))
        for label in labels[tier]:
            if label is not None:  # tells H/L from L/H
                out[f"{side}.{tier} begins with {label}"] = lambda *x, l=label: marks(get(*x)[tier])[:1] in (
                    ((l, True),), ((l, False),))
        out[f"{side}.{tier} has two"] = lambda *x: len(marks(get(*x)[tier])) == 2

    for tier in tiers:
        about("out", tier, lambda i, o, s: o)
        if seen is None and tier in free:
            about("in", tier, lambda i, o, s: i)
            out[f"{tier} keeps its labels"] = lambda i, o, s, t=tier: (
                [m[0] for m in marks(i[t])] == [m[0] for m in marks(o[t])])
            out[f"{tier} is unchanged"] = lambda i, o, s, t=tier: i[t] == o[t]
    for value in seen or ():
        out[f"sees {value}"] = lambda i, o, s, v=value: s == v
    return out


def tree(groups, columns, everything, leaf):
    """Bits for a decision tree. groups: disjoint sets of symbols with one answer each, as bitmasks."""

    def impurity(gs):
        n = sum(g.bit_count() for g in gs)
        return sum(-g.bit_count() * log2(g.bit_count() / n) for g in gs)

    def grow(gs, here):
        if len(gs) == 1:
            return 1 + leaf
        best, split = inf, None
        for c in columns:
            if c & here and here & ~c:
                yes, no = [g & c for g in gs if g & c], [g & ~c for g in gs if g & ~c]
                if (v := impurity(yes) + impurity(no)) < best:
                    best, split = v, (yes, no, c)
        if split is None:
            raise ValueError("the questions cannot tell two symbols apart")
        yes, no, c = split
        return 1 + log2(len(columns)) + grow(yes, here & c) + grow(no, here & ~c)

    return grow(groups, everything)


def answers(row):
    """[bitmask of the symbols with one answer], for a list of answers in symbol order."""
    out = {}
    for k, a in enumerate(row):
        out[a] = out.get(a, 0) | 1 << k
    return list(out.values())


def columns_of(tests, symbols):
    out = {sum(1 << k for k, x in enumerate(symbols) if t(*x)) for t in tests.values()}
    return [c for c in out if c and c != (1 << len(symbols)) - 1]


def machine_bits(grammar, name):
    """(bits, states) for one constraint."""
    c, tiers = grammar.constraints[name], grammar.tiers
    free = grammar_free(grammar)
    back = {char: p for p, char in grammar.code.items()}
    # Exactly the slots GEN can make: an output cell may be impossible even if the input can hold it.
    slots = [(dict(zip(tiers, back[i])), dict(zip(tiers, grammar.decode[o])))
             for i, o in grammar.grammar.pairs if i in back]
    extra = 0
    if isinstance(c, PerSlot):
        symbols = [(i, o, None) for i, o in slots]
        rows, ends = [[(0, c.cost(i, o)) for i, o, _ in symbols]], [0]
        tests = questions(tiers, free, grammar.labels, None)
    else:
        watching = isinstance(c, Correspondence)
        view = [dict(zip(tiers, p)) for p in grammar.code]
        sees = [c.sees(i) for i in view] if watching else [None] * len(view)
        kinds = list(dict.fromkeys(sees))
        if len(kinds) > 1:  # what it sees of the input is itself a tree over the input cells
            inputs = [(i, i, None) for i in view]
            cols = columns_of(questions(tiers, (), grammar.labels, None), inputs)
            extra = tree(answers(sees), cols, (1 << len(view)) - 1, log2(len(kinds)))
        found = {(c.sees(i) if watching else None, tuple(o.items())): None for i, o in slots}
        symbols = [(None, dict(o), s) for s, o in found]
        step = (lambda q, s, o: c.step(q, s, o)) if watching else (lambda q, s, o: c.step(q, o))
        ids, states, rows = {c.start: 0}, [c.start], []
        while len(rows) < len(states):
            row = []
            for _, o, s in symbols:
                to, cost = step(states[len(rows)], s, o)
                if to not in ids:
                    ids[to] = len(states)
                    states.append(to)
                row.append((ids[to], cost))
            rows.append(row)
        end = getattr(c, "end", None)
        ends = [end(q) if end else 0 for q in states]
        rows, ends = fewest_states(rows, ends)
        tests = questions(tiers, free, grammar.labels, kinds if len(kinds) > 1 else ())
    cols, everything = columns_of(tests, symbols), (1 << len(symbols)) - 1
    leaf = log2(len(rows)) + log2(max(max(x for row in rows for _, x in row), 0) + 1)
    trees = sum(tree(answers(row), cols, everything, leaf) for row in rows)
    return extra + trees + len(ends) * log2(max(ends) + 1), len(rows)


def identity(value):
    """Equal only for constraints with the same code and the same values behind it, so one price will do."""
    if hasattr(value, "__code__"):
        cells = tuple(identity(c.cell_contents) for c in value.__closure__ or ())
        return value.__module__, value.__code__, identity(value.__defaults__), cells
    if hasattr(value, "__dataclass_fields__"):
        return type(value), tuple(identity(getattr(value, f)) for f in value.__dataclass_fields__)
    if isinstance(value, dict):
        return dict, tuple((identity(k), identity(v)) for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return type(value), tuple(map(identity, value))
    if isinstance(value, (set, frozenset)):
        return type(value), frozenset(map(identity, value))
    return type(value), value


def fewest_states(rows, ends):
    """Merge states that no word tells apart (Moore)."""
    block = list(ends)
    while True:
        keys = [(block[q], tuple((block[to], cost) for to, cost in row)) for q, row in enumerate(rows)]
        names = {k: n for n, k in enumerate(dict.fromkeys(keys))}
        new = [names[k] for k in keys]
        if len(names) == len(set(block)):
            break
        block = new
    pick = {}
    for q, b in enumerate(new):
        pick.setdefault(b, q)
    return [[(new[to], cost) for to, cost in rows[q]] for q in pick.values()], [ends[q] for q in pick.values()]


def grammar_free(grammar):
    """The tiers GEN may change, read back from the compiled pairs."""
    pairs = grammar.grammar.pairs
    free = set()
    decode, back = grammar.decode, {c: p for p, c in grammar.code.items()}
    for i, o in pairs:
        if i in back:
            free |= {t for t, a, b in zip(grammar.tiers, back[i], decode[o]) if a != b}
        if len(free) == len(grammar.tiers):
            break
    return free


# --- code 2: programs -------------------------------------------------------


@cache
def syntax():
    """{first line: function nodes of models.py that start there}."""
    out = {}
    for node in ast.walk(ast.parse(Path(model_source.__file__).read_text(encoding="utf-8"))):
        if isinstance(node, (ast.FunctionDef, ast.Lambda)):
            out.setdefault(node.lineno, []).append(node)
    return out


def node_of(function):
    code = function.__code__
    found = syntax().get(code.co_firstlineno, [])
    if code.co_name != "<lambda>":
        found = [n for n in found if getattr(n, "name", None) == code.co_name]
    else:
        spots = [(a, x) for a, _, x, _ in code.co_positions() if a and x is not None and (a, x) != (a, 0)]
        found = [n for n in found if isinstance(n, ast.Lambda)
                 and all((n.lineno, n.col_offset) <= p <= (n.end_lineno, n.end_col_offset) for p in spots)]
        found.sort(key=lambda n: (n.end_lineno - n.lineno, n.end_col_offset - n.col_offset))
    if not found:
        raise ValueError(f"no source found for {code.co_name}, line {code.co_firstlineno}")
    return found[0]


def text_bits(node):
    """5 bits per syntax node, and 5 per name or constant on it. Docstrings are free."""
    if isinstance(node, ast.FunctionDef) and ast.get_docstring(node) is not None:
        node = ast.FunctionDef(name=node.name, args=node.args, body=node.body[1:], decorator_list=[])
    total = 0
    for n in ast.walk(node):
        if isinstance(n, (ast.expr_context, ast.arguments)):
            continue
        named = isinstance(n, (ast.Name, ast.arg, ast.Attribute, ast.Constant, ast.FunctionDef, ast.keyword))
        total += SYMBOL * (1 + named)
    return total


def value_bits(value, paid):
    """A constant, a collection, or a function with everything it closes over. paid: function texts bought already."""
    if callable(value):
        if value.__module__ != model_source.__name__:
            return SYMBOL
        node = node_of(value)
        total = SYMBOL
        if (key := ("text", node.lineno, node.col_offset)) not in paid:
            paid.add(key)
            total += text_bits(node)
        known = value.__globals__
        used = [f for n in value.__code__.co_names if getattr(f := known.get(n), "__code__", None)
                and f.__module__ == model_source.__name__]
        for x in [cell.cell_contents for cell in value.__closure__ or ()] + used:
            if callable(x) and x.__module__ == model_source.__name__:
                inner = ("closure", x.__code__.co_firstlineno, x.__code__.co_name, repr_cells(x))
                if inner in paid:
                    continue
                paid.add(inner)
            total += value_bits(x, paid)
        return total
    if isinstance(value, dict):
        if ("table", id(value)) in paid:
            return SYMBOL
        paid.add(("table", id(value)))
        return SYMBOL + sum(value_bits(k, paid) + value_bits(v, paid) for k, v in value.items())
    if isinstance(value, (tuple, list, set, frozenset)):
        return SYMBOL + sum(value_bits(v, paid) for v in value)
    return SYMBOL


def repr_cells(function):
    return repr([c.cell_contents for c in function.__closure__ or () if not callable(c.cell_contents)])


def program_bits(constraint, paid):
    if isinstance(constraint, PerSlot):
        return SYMBOL + value_bits(constraint.cost, paid)
    step = constraint.step
    if step.__module__ != model_source.__name__:  # banned_fragments or banned_on_tier: a list of patterns
        cells = dict(zip(step.__code__.co_freevars, (c.cell_contents for c in step.__closure__)))
        if "match" in cells:
            inner = cells["match"]
            patterns = dict(zip(inner.__code__.co_freevars, (c.cell_contents for c in inner.__closure__)))["patterns"]
            return SYMBOL + value_bits(cells["tier"], paid) + value_bits(patterns, paid)
        return SYMBOL + value_bits(cells["patterns"], paid)
    total = SYMBOL + value_bits(constraint.start, paid) + value_bits(step, paid)
    if isinstance(constraint, Correspondence):
        total += value_bits(constraint.sees, paid) + (value_bits(constraint.end, paid) if constraint.end else 0)
    return total


# --- one grammar ------------------------------------------------------------


@dataclass
class Score:
    folder: str
    name: str
    forms: int  # different input-output pairs
    missed: int
    listed: float
    left: float  # bits for the outputs the grammar misses
    ranking: float
    machine: dict
    program: dict
    states: dict
    chance: float  # the most bits the grammar saved on shuffled outputs, before its own cost

    def grammar(self, code):
        return self.ranking + sum(getattr(self, code).values())

    def total(self, code):
        return self.grammar(code) + self.left

    @property
    def saves(self):
        """Bits it saves on the outputs, before its own cost."""
        return self.listed - self.left

    def needs(self, code):
        """How many forms like these it would take to pay for the grammar."""
        return self.grammar(code) / (self.saves / self.forms) if self.saves > 0 else inf

    @property
    def room(self):
        """The most a constraint may cost, on average, before the list is shorter. No code for constraints needed."""
        return (self.saves - self.ranking) / len(self.program)

    @property
    def verdict(self):
        wins = {self.total(c) < self.listed for c in ("machine", "program")}
        return "depends on the code" if len(wins) == 2 else "compresses" if True in wins else "does not compress"


def distinct(forms):
    return list({(f["fragment"], f["target"]): f for f in forms}.values())


def score(analysis, forms, surface, folder="", name="", shuffles=SHUFFLES, machines=None):
    """machines: {constraint: machine_bits(...)} if they are known already."""
    g, forms = analysis.grammar, distinct(forms)
    values = slot_values(g, surface)
    order = ot(g.grammar, *analysis.ranking)
    # An output counts only if every tied one sounds like it, as in evidence.attested.
    says = []
    for f in forms:
        sounds = {heard(y, surface) for y in g.optimum(f["fragment"], order)[1]}
        says.append(sounds.pop() if len(sounds) == 1 else None)
    inputs, targets = [heard(f["fragment"], surface) for f in forms], [f["target"] for f in forms]

    def saved(outs):
        pairs = list(zip(inputs, outs))
        return list_bits(pairs, values) - data_bits(pairs, [a == b for a, b in zip(says, outs)], values)

    right = [a == b for a, b in zip(says, targets)]
    pairs = list(zip(inputs, targets))
    machine, states, program, paid = {}, {}, {}, set()
    for n in analysis.ranking:
        machine[n], states[n] = machines[n] if machines else machine_bits(g, n)
        program[n] = program_bits(g.constraints[n], paid)
    return Score(
        folder, name, len(forms), right.count(False), list_bits(pairs, values), data_bits(pairs, right, values),
        lgamma(len(analysis.ranking) + 1) / log(2), machine, program, states,
        max((saved(shuffle(targets, random.Random(k))) for k in range(shuffles)), default=0.0),
    )  # fmt: skip


def shuffle(targets, rng):
    """Hand the outputs round among forms of the same length."""
    out, lengths = list(targets), {}
    for k, t in enumerate(targets):
        lengths.setdefault(len(t), []).append(k)
    for ks in lengths.values():
        for k, j in zip(ks, rng.sample(ks, len(ks))):
            out[k] = targets[j]
    return out


def machine_job(key):
    folder, name, constraint = key
    return machine_bits(models()[folder][name].grammar, constraint)


def score_job(key, machines):
    folder, name = key
    lang, forms = evidence.load(evidence.ROOT / "evidence" / folder / "forms.toml")
    usable = [f for f in forms if "fragment" in f]
    return score(models()[folder][name], usable, lang["surface"], folder, name, machines=machines)


def score_all(keys):
    """{(folder, analysis): Score}. Each different constraint of a language is priced once."""
    same = {}  # (folder, identity): the first (folder, analysis, constraint) that has it
    first = {}
    for folder, name in keys:
        g = models()[folder][name].grammar
        for n, c in g.constraints.items():
            first[folder, name, n] = same.setdefault((folder, identity(g.labels), identity(c)), (folder, name, n))
    # Kinyarwanda has the slow ones, so they go first.
    todo = sorted(same.values(), key=lambda k: k[0] != "kinyarwanda")
    with ProcessPoolExecutor(min(6, cpu_count() or 1)) as pool:
        priced = dict(zip(todo, pool.map(machine_job, todo)))
        jobs = {k: pool.submit(score_job, k, {n: priced[first[*k, n]] for n in models()[k[0]][k[1]].ranking})
                for k in keys}
        return {k: j.result() for k, j in jobs.items()}


def main(args):
    wanted = [a for a in args if a != "-v"]
    if stray := set(wanted) - set(models()):
        print(f"no model for: {', '.join(sorted(stray))}")
        return 1
    keys = [(f, n) for f in models() if not wanted or f in wanted for n in models()[f]]
    found = score_all(keys)
    print(f"{'':<38}{'bits for the outputs':>38} |{'room per':>11} |{'grammar, bits':>16} |{'forms to repay it':>18}")
    print(f"{'':<38}{'forms':>6}{'missed':>7}{'list':>7}{'saves':>7}{'by chance':>11} |{'constraint':>11} |"
          f"{'machine':>8}{'program':>8} |{'machine':>9}{'program':>9}  verdict")
    for key in keys:
        s = found[key]
        print(f"{s.folder + ' ' + s.name:<38}{s.forms:>6}{s.missed:>7}{s.listed:>7.0f}{s.saves:>7.0f}{s.chance:>11.0f} |"
              f"{s.room:>11.1f} |{s.grammar('machine'):>8.0f}{s.grammar('program'):>8.0f} |"
              f"{s.needs('machine'):>9.0f}{s.needs('program'):>9.0f}  {s.verdict}")
        if "-v" in args:
            for n in s.machine:
                print(f"    {n:<32}{s.states[n]:>4} states{s.machine[n]:>9.0f}{s.program[n]:>8.0f}")
    print("Verdicts: " + ", ".join(f"{n} {v}" for v, n in Counter(s.verdict for s in found.values()).items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
