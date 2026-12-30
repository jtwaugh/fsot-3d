"""Compare two rival template compilers across every modelled language (Goldsmith's "no free grammar" rule).

In tools/templates.py there is currently one shared template set ("paid for once"), so the template
vocabulary itself sits outside the economy. Here we price two rival template sets across all modelled
languages, including an explicit specification cost for each compiler:

  Set A ("Current", 6 templates + program):
    no, next, after, tier, run, word, program — allows input/output mixing in any clause.
    Compiler overhead: 6 structured templates (each costs a flat ~35 bits to state its semantics once).

  Set B ("Moreton-local", 3 classical templates + program):
    Allows only classical output-only markedness (`no`, `next`, `tier` with no `in.` / `~` / `=` literals)
    and pure slot faithfulness (`no` referencing only `~`, `=`, or `in.` vs `out.` of the surface tier, or
    `each` wrapping such a `no`). Everything else — `after`, `run`, `word`, and derived-only bans that mix
    `in.` and `out.` with markedness context — falls back to `program` pricing.
    Compiler overhead: 3 structured templates (~105 bits vs ~210 bits for Set A), plus smaller per-clause
    template header log2(4) = 2 bits instead of log2(7) = 2.81 bits.

This tests whether paying for the richer template vocabulary actually wins over a leaner classical compiler
across our 9 languages.

usage: python3 lit/architecture/rival_templates.py"""

import re
import sys
from math import log2
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import evidence  # noqa: E402
import score  # noqa: E402
import templates  # noqa: E402

from fsot.models import models  # noqa: E402

COMPILER_BITS_PER_TEMPLATE = 35.0
SET_A_TEMPLATES = 6  # no, next, after, tier, run, word (+ program)
SET_B_TEMPLATES = 3  # classical markedness (no, next, tier) + pure slot faithfulness (no) (+ program)


def is_moreton_local(clauses, grammar, free):
    """True if every clause fits Set B: strictly local output-only markedness (no, next, tier) or pure slot
    faithfulness (no/each with ~, =, or surface-tier input/output comparison only, no non-surface context mixing
    in. with out.)."""
    if not clauses:
        return False
    for c in clauses:
        each = c[0] == "each"
        inner = c[2] if each else c
        kind = inner[0]
        if kind in ("after", "run", "word"):
            return False
        if kind == "tier":
            # output-only by definition
            continue
        texts = [inner[1]] if kind == "no" else [inner[1], inner[2]]
        joined = " ".join(texts)
        reads_input = bool(re.search(r"\bin\.|[~=]", joined))
        if not reads_input:
            # Pure output-only markedness (no or next) -> allowed in Set B
            continue
        # If it reads the input, Set B permits only per-slot `no` (not `next`), and only pure faithfulness
        # (no non-surface condition mixed with a derived-only markedness ban like `out.tone:H & laryngeal:D & !in.tone:H`)
        if kind != "no":
            return False
        # Pure faithfulness may condition on position/tier presence only when comparing input vs output via ~ or =
        # or matching in.S:$ & !out.S:$ without naming a specific output markedness label alongside a fixed tier.
        if re.search(r"\bout\.\w+:", joined) and not each:
            return False
    return True


def set_b_statement_bits(clauses, grammar, free):
    """Same coding as templates.statement_bits, but with 4 template choices (no, next, tier, program)
    instead of 7."""
    # Adjust each clause's log2(7) -> log2(4)
    delta = log2(SET_B_TEMPLATES + 1) - log2(len(templates.TEMPLATES))
    return templates.statement_bits(clauses, grammar, free) + len(clauses) * delta


def compare():
    all_models = models()
    rows = []
    tot_a = tot_b = 0.0
    fallback_b = []

    # One primary (best-fitting) analysis per language (Tlingit counted once via tlingit-dictionary)
    chosen = [
        ("western-bade", "derived-link"),
        ("itunyoso-triqui", "foot"),
        ("tsonga", "depressor"),
        ("fuzhou-min", "one-step"),
        ("copperbelt-bemba", "bounded"),
        ("paraguayan-guarani", "unstressed-target"),
        ("uyghur", "input-trigger"),
        ("tlingit-dictionary", "clash"),
        ("kinyarwanda", "aga"),
    ]

    for folder, name in chosen:
        ana = all_models[folder][name]
        g = ana.grammar
        free = score.grammar_free(g)
        bits_a = bits_b = 0.0
        n_fall_a = n_fall_b = 0
        for cname in ana.ranking:
            clauses = templates.statement(folder, name, cname)
            prog = score.program_bits(g.constraints[cname], set())
            if clauses is not None:
                ba = templates.statement_bits(clauses, g, free)
            else:
                ba = log2(len(templates.TEMPLATES)) + prog
                n_fall_a += 1

            if clauses is not None and is_moreton_local(clauses, g, free):
                bb = set_b_statement_bits(clauses, g, free)
            else:
                bb = log2(SET_B_TEMPLATES + 1) + prog
                n_fall_b += 1
                if clauses is not None:
                    fallback_b.append(f"{folder}/{cname}")
            bits_a += ba
            bits_b += bb
        tot_a += bits_a
        tot_b += bits_b
        rows.append((folder, name, len(ana.ranking), bits_a, n_fall_a, bits_b, n_fall_b, bits_b - bits_a))

    comp_a = SET_A_TEMPLATES * COMPILER_BITS_PER_TEMPLATE
    comp_b = SET_B_TEMPLATES * COMPILER_BITS_PER_TEMPLATE
    return rows, tot_a, tot_b, comp_a, comp_b, fallback_b


def main():
    rows, tot_a, tot_b, comp_a, comp_b, fallback_b = compare()
    print(f"{'Language':20s} {'Rules':>5s} {'Set A (6 tpl)':>14s} {'FallA':>6s} {'Set B (3 tpl)':>14s} {'FallB':>6s} {'B - A':>9s}")
    print("-" * 80)
    for folder, name, n, ba, fa, bb, fb, diff in rows:
        print(f"{folder:20s} {n:5d} {ba:14.1f} {fa:6d} {bb:14.1f} {fb:6d} {diff:+9.1f}")
    print("-" * 80)
    print(f"{'Grammar subtotal':20s} {'':>5s} {tot_a:14.1f} {'':>6s} {tot_b:14.1f} {'':>6s} {tot_b - tot_a:+9.1f}")
    print(f"{'Compiler overhead':20s} {'':>5s} {comp_a:14.1f} {'':>6s} {comp_b:14.1f} {'':>6s} {comp_b - comp_a:+9.1f}")
    print(f"{'TOTAL (UG + G)':20s} {'':>5s} {tot_a + comp_a:14.1f} {'':>6s} {tot_b + comp_b:14.1f} {'':>6s} {(tot_b + comp_b) - (tot_a + comp_a):+9.1f}")
    print(f"\nConstraints accepted by Set A but rejected by Set B ({len(fallback_b)}):")
    print("  " + ", ".join(fallback_b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
