# Status

Updated 2026-12-22.

**Question.** Where does strict ranking (OT) stop being finite-state while weighting (HG) does not?

## Picture so far

- Two simple constraints over two symbols already split them: AGREE and IDENT (C-001 for OT; HG with weights 5 and 1 has a closure certificate).
- With strictly local markedness, HG looks finite-state in general (C-002). There is a short proof sketch, and every grammar tried has closed: 19,845 small ones exhaustively and 45,000 larger ones at random. The machines can get big (up to 73,790 cost vectors).
- Locality matters: one three-state constraint is enough to make HG count (C-003).
- Finite-state does not mean small (C-004, proof reviewed once by a fresh agent). A family of HG grammars with one strictly local markedness constraint (weight 3) and IDENT (weight 1) has a product of 2p - 1 states, but every transducer for the map (all optima, at most one input symbol per arc) needs at least 2^(p-1). So Siewert's (2026) fast generation for one input does not carry over to compiling the whole map.
- Graph fragments are now the representation for tone and laryngeal data (SPEC 6), run against `evidence/` (SPEC 7). See "Evidence so far".

Only C-004 has been reviewed. C-001 is known. Lamont and Emerson may already have C-002.

## Evidence so far

Three languages are entered: 31 forms, of which 29 can be modelled in version 1. Only Western Bade has models. Both use the same eight constraints, and both agree with an independent enumeration of every output graph, on the data and on 60 random inputs.

| Western Bade analysis | Fit | Finite-state? |
|---|---|---|
| `derived-link`: only tones that changed count as badly linked | One ranking fits all 23 forms, and so do weights 128, 64, ..., 1 | Yes with those weights (16,123 cost vectors). Strict ranking not settled at 200,000 |
| `any-link`: every H on a voiced onset, or L on a voiceless one, counts | No ranking fits. 12b and 26d already conflict | Yes with those weights (16,147), though they miss 26d. Strict ranking not settled at 200,000 |

- The case against `any-link` depends on our coding. The source does not say how the cluster ɗɡ counts; we code it voiced. Coded as glottalized, `any-link` has a ranking that fits everything.
- `any-link` is a simplified relative of Lee's (2009) analysis, so this says nothing yet about Lee's own.
- The constraints were chosen with these forms in view, so a fit is a consistency check, not a prediction.
- No model uses `banned_on_tier` yet, so the open question in SPEC 6 is untouched by data.

## Next

1. Decide the angle. The general theorem is the part most likely to be taken. The open ground is the boundary: which finite-state constraints keep HG finite-state, and can that be decided from the grammar?
2. Read the four items at the end of `lit/novelty.md`.
3. Model Itunyoso Triqui, then test `banned_on_tier`: vary the pattern and look for weighted grammars whose closure keeps growing. Search the literature for its row in `lit/novelty.md` first.
4. Find Schuh's Bade material to settle how ɗɡ counts.
5. Second implementation of the closure certificate, then vary the axes listed as `unvaried` in C-002.

## Dead ends

None yet.
