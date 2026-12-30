# Typological mirror pairs and the smallest departure from a flat price

Written 2026-12-29. Follows `lit/architecture.md`, "What the theory cannot see yet". Script: `lit/architecture/nonflat.py`.

## The problem

`lit/architecture/mirror.py` checks every constraint stated in `tools/templates.py` (121 statements across 16 analyses; 46 name a label on a multi-label tier). Rotating every label to the next label on its tier leaves all **46 of 46** at the exact same bit price.

Given data, the measure still chooses (because the mirror constraint misses the language's forms). Before data, it treats attested patterns and unattested mirror images as an exact 0-bit tie. As `lit/architecture.md` notes, that is the classic *SPE* Chapter 9 gap (Chomsky & Halle 1968), and it leaves the theory unable to say which languages never occur.

## Five typological mirror pairs

Each pair below pits a recurrent, physically grounded phonological pattern against its formal mirror image. The bias direction is stated from articulatory/aerodynamic phonetics, before computing any total in `fsot`.

| Pattern | Attested side | Mirror side | Physical basis | Dispute / nuance | Present in `fsot`? |
|---|---|---|---|---|---|
| **Final obstruent voicing** | `*[+voice, -son] #` (final devoicing) | `*[-voice, -son] #` (final voicing) | Sustaining obstruent voicing utterance-finally is aerodynamically hard (Ohala 1983) | Kiparsky (2006) argues final voicing is unattested; Blevins (2004, 2006) disputes candidate cases | Benchmark (not yet entered) |
| **Consonant-tone depression** | `*[voiced/depressor] + H` (voiced lowers/blocks H) | `*[voiced/depressor] + L` (voiced raises/blocks L) | Voiced obstruents lower F0 at vowel onset (Hyman 1976; Hombert, Ohala & Ewan 1979) | Three `fsot` languages agree (Bade, Tsonga, Tsua); reverse voiced-obstruent raising is unattested/rare | `western-bade/no_H_on_voiced`, `tsonga/no_H_through_depressor` |
| **Voiceless-L blocking** | `*[voiceless] + L` (voiceless raises/blocks L) | `*[voiceless] + H` (voiceless lowers/blocks H) | Voiceless obstruents stiffen vocal folds and raise onset F0 (Hombert et al. 1979) | Paired with depression in Western Bade | `western-bade/no_L_on_voiceless` |
| **Post-nasal voicing** | `*NC[-voice]` (post-nasal voicing) | `*NC[+voice]` (post-nasal devoicing) | Nasal venting lowers supraglottal pressure, aiding voicing (Hayes & Stivers 2000) | Rare diachronic post-nasal devoicing exists via telescopic change (Beguš 2019: Tswana, Shekgalagari) | Not yet entered |
| **Contour avoidance** | `*Contour` (ban two tones on one timing unit) | `*Level` (ban single level tone; require contour) | Two pitch targets on one mora/syllable require faster F0 excursion (Zhang 2002) | Level tones are universally unmarked relative to contours | `tsonga/no_contour` |

## The smallest departure from a flat price

Following Goldsmith's rule ("Universal Grammar is free grammar"), a non-flat prior cannot be smuggled in free: it must be **stated before totals**, **dated** (`2026-12-29`), and **paid for** in the compiler's own bits.

`lit/architecture/nonflat.py` tests a minimal **1-bit (2:1) polarity tilt**:

- Instead of flat `log2(2) = 1.000` bit on a binary polarity choice, the physically grounded direction pays `-log2(2/3) = 0.585` bits (`-0.415` relative to flat) and its mirror pays `-log2(1/3) = 1.585` bits (`+0.585` relative to flat).
- **Asymmetry:** exactly **1.00 bit** per polarised constraint.
- **Compiler cost:** ~77 bits paid once across all languages (1 tilt parameter + 5 stated physical polarity rules).
- **Weak bias, not a ban (Culbertson & Kirby 2016):** Nothing is forbidden. A 1-bit tilt breaks exact 0-bit mirror ties before data, while even 1–2 attested forms (~4–14 bits) still override it — allowing rare diachronic "crazy rules" (like Beguš's post-nasal devoicing) to stay learnable whenever history actually produces them.

### Effect on `fsot`

| Source / analysis | Constraint | Flat (bits) | Non-flat attested | Non-flat mirror |
|---|---|---:|---:|---:|
| `western-bade/any-link` | `no_H_on_voiced` | 20.69 | 20.28 | 21.28 |
| `western-bade/derived-link` | `no_H_on_voiced` | 28.63 | 28.22 | 29.22 |
| `western-bade/any-link` | `no_L_on_voiceless` | 20.69 | 20.28 | 21.28 |
| `western-bade/derived-link` | `no_L_on_voiceless` | 28.63 | 28.22 | 29.22 |
| `tsonga/depressor` | `no_H_through_depressor` | 20.40 | 19.98 | 20.98 |
| `tsonga/depressor` | `no_contour` | 12.60 | 12.19 | 13.19 |

**Rival stability:** No existing rival-grammar verdict changes (`western-bade`'s `any-link` and `derived-link` both carry the same two voicing constraints so the `-0.83` bit shift cancels exactly; Guarani, Kinyarwanda, and Uyghur are untouched).

## Limits

- **Does not yet pay for itself in bits on our corpus alone.** Four tagged constraints across two languages save `4 × 0.415 = 1.66` bits against ~77 bits of compiler overhead. A substance prior pays for itself in cross-linguistic MDL only over a much larger sample of languages (dozens of languages showing the same asymmetry), or via iterated transmission (Culbertson & Kirby 2016), where a weak prior amplifies across generations without blocking counterexamples.
- **Flat pricing stays the baseline** in `tools/score.py` so every reported total remains auditable with and without the polarity prior.
