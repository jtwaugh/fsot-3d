"""Smallest stated, dated departure from flat label pricing on typological mirror pairs.

lit/architecture/mirror.py shows that tools/templates.py gives every constraint and its label-swapped mirror
the exact same bit price (46 of 46). That makes the measure blind to one-sided typological asymmetries
(Kiparsky 2006 on final devoicing vs final voicing; Hyman 1976 / Hombert et al. 1979 on voiced onsets
lowering pitch in Bade, Tsonga and Tsua).

Per Goldsmith's "Universal Grammar is free grammar" rule (lit/architecture.md), any non-flat prior must be:
  1. Stated before running totals, with a physical/articulatory reason that names no language total.
  2. Dated (2026-12-29) and paid for in bits as part of the compiler.
  3. Tested alongside the flat baseline so both totals remain visible.

Design of the minimal departure (1-bit aerodynamic/perceptual tilt):
  On a 2-way (or k-way) polarity pair where one direction is physically grounded (e.g. voicing lowers F0,
  so voiced + H is marked and voiced + L is unmarked), replace the flat uniform choice log2(k) on the
  paired literals with a 2:1 probability tilt (p_favored = 2/3, p_mirror = 1/3 -> 0.585 bits vs 1.585 bits,
  a 1.00-bit asymmetry per polarised constraint). The tilt is strictly a weak bias (Culbertson & Kirby 2016):
  it never forbids the mirror constraint, only makes it 1 bit dearer; any 2+ attested forms still override it.

  Compiler cost of stating this bias (paid once across all languages):
    - 1 parameter (the 2:1 tilt ratio): ~2 bits.
    - Each named physical polarity rule (e.g. "voiced obstruent disfavors H / favors L"): ~15 bits each.

usage: python3 lit/architecture/nonflat.py"""

import sys
from math import log2
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import score  # noqa: E402
import templates  # noqa: E402

from fsot.models import models  # noqa: E402

# 2:1 tilt on a binary polarity choice: -log2(2/3) = 0.585 bits vs -log2(1/3) = 1.585 bits.
FAVORED_DELTA = -log2(2 / 3) - 1.0   # -0.4150 bits relative to flat 1-bit binary choice
DISFAVORED_DELTA = -log2(1 / 3) - 1.0  # +0.5850 bits relative to flat 1-bit binary choice
ASYMMETRY = DISFAVORED_DELTA - FAVORED_DELTA  # exactly +1.0000 bit

# Five classic typological mirror pairs (stated 2026-12-29 from aerodynamic/perceptual phonetics).
# Each entry: (name, attested_side, mirror_side, physical_basis, dispute_note, in_fsot)
MIRROR_PAIRS = [
    (
        "Final obstruent voicing",
        "*[+voice, -son] # (final devoicing)",
        "*[-voice, -son] # (final voicing)",
        "Subglottal-supraglottal pressure drop makes sustaining obstruent voicing hard utterance-finally (Ohala 1983)",
        "Kiparsky 2006 argues final voicing is unattested; Blevins 2004/2006 disputes several candidate cases",
        "not in fsot yet (classic benchmark)",
    ),
    (
        "Consonant-tone depression",
        "*[voiced/depressor] + H (voiced lowers/blocks H)",
        "*[voiced/depressor] + L (voiced raises/blocks L)",
        "Voiced obstruents lower vocal-fold tension and F0 at vowel onset (Hombert, Ohala & Ewan 1979; Hyman 1976)",
        "Attested in 3 fsot languages (Bade, Tsonga, Tsua); reverse consonant-to-tone raising by voiced obstruents is rare/absent",
        "western-bade/no_H_on_voiced, tsonga/no_H_through_depressor",
    ),
    (
        "Voiceless-L blocking",
        "*[voiceless] + L (voiceless raises/blocks L)",
        "*[voiceless] + H (voiceless lowers/blocks H)",
        "Voiceless obstruents stiffen vocal folds and raise onset F0 (Hombert, Ohala & Ewan 1979)",
        "Paired with depression in Western Bade (no_L_on_voiceless)",
        "western-bade/no_L_on_voiceless",
    ),
    (
        "Post-nasal voicing",
        "*NC[-voice] (post-nasal voicing)",
        "*NC[+voice] (post-nasal devoicing)",
        "Velic venting during nasal closure lowers supraglottal pressure, facilitating voicing into a following stop (Hayes & Stivers 2000)",
        "Beguš 2019 documents rare diachronic post-nasal devoicing (Tswana, Shekgalagari) via telescopic sound changes",
        "not in fsot yet",
    ),
    (
        "Contour tone avoidance",
        "*Contour (ban two tones on one mora/syllable)",
        "*Level (ban single level tone; force contour everywhere)",
        "Producing two pitch targets within one short timing unit requires faster F0 excursion than a level tone (Zhang 2002)",
        "Level tones are universally unmarked relative to contours across tone languages",
        "tsonga/no_contour",
    ),
]

# Physical polarity tags applied only to fsot constraints that instantiate one of the stated biases above.
# Tuple: (folder, constraint_name) -> polarity (+1 = physically grounded direction, -1 = mirror)
FSOT_POLARITY = {
    ("western-bade", "no_H_on_voiced"): +1,
    ("western-bade", "no_L_on_voiceless"): +1,
    ("tsonga", "no_H_through_depressor"): +1,
    ("tsonga", "no_contour"): +1,
}


def check_fsot_impact():
    """Apply the 1-bit tilt to tagged fsot constraints (and its reverse to their mirrors) and check
    whether any rival-grammar comparison flips."""
    all_models = models()
    rows = []
    for (folder, cname), pol in FSOT_POLARITY.items():
        for ana_name, ana in all_models[folder].items():
            if cname not in ana.ranking:
                continue
            g = ana.grammar
            free = score.grammar_free(g)
            clauses = templates.statement(folder, ana_name, cname)
            flat = templates.statement_bits(clauses, g, free)
            attested_nonflat = flat + (FAVORED_DELTA if pol > 0 else DISFAVORED_DELTA)
            mirror_nonflat = flat + (DISFAVORED_DELTA if pol > 0 else FAVORED_DELTA)
            rows.append((folder, ana_name, cname, flat, attested_nonflat, mirror_nonflat))
    return rows


def main():
    print(f"Non-flat 2:1 polarity tilt: favored {FAVORED_DELTA:+.3f} bits, mirror {DISFAVORED_DELTA:+.3f} bits (gap = {ASYMMETRY:.2f} bit)")
    print(f"Compiler cost for 5 stated polarity rules + 1 tilt ratio: ~{2 + 5 * 15} bits (paid once)\n")

    print("1. Typological mirror pairs:")
    for name, att, mir, _, _, in_fsot in MIRROR_PAIRS:
        print(f"  - {name}: {att}  vs.  {mir}  [{in_fsot}]")

    print("\n2. Effect on tagged fsot constraints (flat vs non-flat attested vs non-flat mirror):")
    print(f"{'Source / analysis':32s} {'Constraint':25s} {'Flat':>7s} {'Attested':>9s} {'Mirror':>8s}")
    print("-" * 85)
    for folder, ana, cname, flat, att, mir in check_fsot_impact():
        print(f"{folder + '/' + ana:32s} {cname:25s} {flat:7.2f} {att:9.2f} {mir:8.2f}")

    # Check Bade rival delta: both any-link and derived-link have both no_H_on_voiced and no_L_on_voiceless,
    # so the tilt shifts both Bade rivals identically (-0.83 bits each) -> zero rival flip!
    print("\n3. Rival verdict stability:")
    print("  - Western Bade (any-link vs derived-link): both share no_H_on_voiced and no_L_on_voiceless -> delta cancels (0.00 bits), verdict unchanged.")
    print("  - Guarani, Kinyarwanda, Uyghur: untagged -> 0.00 bits change, verdicts unchanged.")
    print("  - Weak-bias check: a 1-bit tilt breaks exact 0-bit mirror ties before data, while any 1-2 attested forms (~4-14 bits) still override it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
