# Status

Updated 2026-12-29.

**Question.** Where does strict ranking (OT) stop being finite-state while weighting (HG) does not?

## Picture so far

- Two simple constraints over two symbols already split them: AGREE and IDENT (C-001 for OT; HG with weights 5 and 1 has a closure certificate).
- With strictly local markedness, HG is finite-state (C-002, proof reviewed once by a fresh agent). The proof gives a transducer with at most N(B + 2)^N states: N is the product size and B sums weight * (length - 1) over the banned strings. The transducer it describes matched brute force on 157,662 words from 1,600 random grammars. With C-004, exponential size is sometimes needed, and on that family the two bounds differ only by a log factor in the exponent.
- Locality matters: one three-state constraint is enough to make HG count (C-003).
- Rational weights are the whole safe zone (C-010, proof reviewed once by a fresh agent). Among additive orders, only HG with rational weights makes every strictly local grammar finite-state. Irrational weight ratios fail as strict ranking does. In logical terms, the costs must satisfy Presburger arithmetic. This is about all grammars over an order, so a particular ranked grammar can still be finite-state.
- Finite-state does not mean small (C-004, proof reviewed once by a fresh agent). A family of HG grammars with one strictly local markedness constraint (weight 3) and IDENT (weight 1) has a product of 2p - 1 states, but every transducer for the map (all optima, at most one input symbol per arc) needs at least 2^(p-1). So Siewert's (2026) fast generation for one input does not carry over to compiling the whole map.
- Constraints that are local on a tier keep HG finite-state too (C-005, proof reviewed once by a fresh agent). The proof covers any fragment grammar whose constraints have bounded carry-over: moving a continuation from one output to another output of the same input adds at most a constant number of violations. That can be decided from the grammar and does not depend on the weights. It is sufficient, not shown to be necessary. Strict ranking and contour tiers are not covered.
- Graph fragments are now the representation for tone and laryngeal data (SPEC 6), run against `evidence/` (SPEC 7). See "Evidence so far".
- A side question: when no ranking fits, how hard is it to find one believable constraint that repairs it? NP-complete if the constraint bans one natural class and the feature list is part of the input (C-009, proof reviewed once by a fresh agent). Easy for a fixed feature list or a ban on one string of segments. The hardness is known in substance from multiple-instance learning; which constraint classes make repair tractable is open.
- A second side question: which tiers and underlying forms should a grammar have? Proposal, no card: one universal measure (description length) chooses among distinctions that history supplies, and it often cannot choose between a tier, states and a lexical mark. See `lit/economy.md` and `lit/strata.md`. Tsua has been priced from published counts (`lit/tsua.md`): tone and a flag tie, an underlying nasal loses, and the rest needs an unpublished root list. Three briefs have not been run: `lit/uyghur-prompt.md`, `lit/cua-prompt.md` and `lit/khoekhoe-prompt.md`.
- The 28 forms the best listed models missed (Bemba 19, Kinyarwanda 4, Tlingit 5) can all be fitted with extra tiers, and none without, over a stated space of local constraints. The Bemba vowel loss gives a rule with support on both sides. Its two tiers are now in the Bemba model, which left 20 misses (Bemba 11); three rival Kinyarwanda grammars have since fitted its 4, for reasons the data cannot choose between. A *noun* tier and two constraints, now in the Bemba model, get those 11 too, but the noun rule is in doubt: it rested on three nouns, its label had to be narrowed after a counterexample, and of the next two nouns entered one goes against it (KB15-26a). For Tlingit's 5, a second dictionary puts *tú* with the stems that stay high and shows that *anax̱* is a short variant. With both entries changed, all 5 come out right, and each Tlingit set misses one form that it had right before: 5a in Crippen, *tú-dáx̱* in the dictionary. See `lit/remaining-20.md` for an explanation and `lit/leftovers.md` for the search.
- A third side question: what may a constraint be? Proposal, no card. Of our constraints, all but five are markedness or faithfulness in Moreton's sense. Bemba's two exceptions can be replaced by classical constraints with all 96 forms then entered still fitting (not rerun with the 11 added on 2026-12-29), and so can Kinyarwanda's two with no form lost. Uyghur `harmony` is untested. The test is too loose, though: bans on new material pass as faithfulness. The account is in `lit/meta-constraint.md` and is revised as `lit/ot-audit.md` works through the languages; Guarani, Bade, Bemba and Kinyarwanda are done. The price cannot tell a constraint from its mirror image (`lit/architecture/mirror.py`, 46 of 46), so the account does not yet say which grammars never occur (`lit/architecture.md`, `lit/architecture/mirror-pairs.md`). A leave-one-language-out test (`lit/architecture/old_stock.py`) finds that 0 of 9 languages fit completely from carried-over constraints of the other 8 (Tsonga reaches 28/29 and Uyghur 55/59, while Triqui, Fuzhou, Bemba and Kinyarwanda leave 40–52% of forms unreachable).
- A blind critic (`tools/critic.py`) was tried on Bemba, Guarani and a made-up language. It finds real problems but misses some we know. It turned up three Bemba forms that our 96 of 96 left out and the model got wrong, and a Guarani input that the model handles wrongly. The Bemba forms are now entered: two are fitted and one, BK13-9, is a miss. The Guarani input is not fixed. See `lit/critic-calibration.md`.

C-002, C-004, C-005, C-006, C-007, C-009, C-010 and C-011 have each been reviewed once, by a fresh agent and not by a person. C-001 is known. Lamont and Emerson may already have the finite-state part of C-002.

## Evidence so far

Twelve languages are entered, Tlingit from two sources: 513 forms, of which 498 can be modelled now that a slot can hold a contour (SPEC 6). Western Bade 26e and Copperbelt Bemba BK13-25d need slot loss, and Paraguayan Guarani E20-41l and E20-42c need suffix-specific allomorphy. In Uyghur, six have two attested outputs and five need a second surface tier. Western Bade, Paraguayan Guarani and Uyghur have two models each, Kinyarwanda four, Itunyoso Triqui, Tsonga, Fuzhou, Copperbelt Bemba and each Tlingit set one; San Martín Peras Mixtec, Taiwanese and Xiamen have none yet. Kinyarwanda (94 forms) is the first set to keep the source's own tone graphs, 21 of them; its inputs are constructed from the source's tables. All models agree with an independent enumeration, on the data and on at least 60 random inputs each. It covers every output graph, except that Bemba forms over 8 moras are checked only against graphs that satisfy `keep` (the winner of the listed ranking is checked against every graph), and Kinyarwanda forms only against graphs where each input H is at most one H and none is new. The random Kinyarwanda words, up to 4 moras, are checked against every graph.

**Kinyarwanda (exhaustive over the 94 forms).** The 2018 thesis grammar, whose constraints read strings, gets none of the 46 forms that change under any of its 120 rankings. A grammar whose constraints read graphs with owner links (SPEC 6) gets 90 of 94, 42 of those 46, and all 21 printed graphs link for link. It was built by looking at these forms, with 13 constraints, so this is a fit and not a prediction; `suffix_not_early` rests on two forms. The four misses are tenses in *-aga* with three object markers, which keep the H on one mora. No ranking of these constraints fits 10Hl-3 and 19Hl-3 together. Three rival grammars each add one constraint and get all 94: they blame *-aga*, three suffix moras, or the focused past tense. Our data cannot choose. Of 200 verbs built in the known tenses, up to 14 moras, 28 separate suffix moras from the other two, the shortest being *tu ra ki mu bon an ir a* (unattested). None separates *-aga* from the tense; a short argument says none can at any length, `draft` until a fresh reader checks it (`tools/rivals.py`). It has not been shown that owner links are necessary. The grammar is too large to build whole, so whether its map is finite-state is not settled.

| Western Bade analysis | Fit | Finite-state? |
|---|---|---|
| `derived-link`: only tones that changed count as badly linked | One ranking fits all 23 forms, and so do weights 128, 64, ..., 1 | Yes with those weights (3,734 cost vectors). Under strict ranking too, with 483 states (method of C-006) |
| `any-link`: every H on a voiced onset, or L on a voiceless one, counts | No ranking fits. 12b and 26d already conflict | Yes with those weights (3,750), though they miss 26d. Under strict ranking too, with 1,057 states (method of C-006) |

- The two strict-ranking results come from one program (C-006's `certify.py`, cap 1) and are not part of C-006, so nobody else has checked them. Its transducers matched the engine on about 22,000 random words each, up to length 14.
- The case against `any-link` depends on our coding. The source does not say how the cluster ɗɡ counts; we code it voiced. Coded as glottalized, `any-link` has a ranking that fits everything.
- `any-link` is a simplified relative of Lee's (2009) analysis, so this says nothing yet about Lee's own.
- The constraints were chosen with these forms in view, so a fit is a consistency check, not a prediction.

**Tsonga, `depressor`.** Seven constraints, and the first model with a contour tier. The listed ranking gets all 29 forms, and so do weights 7, ..., 1 and 64, 32, ..., 1. Drop any one constraint and no ranking fits.

- **The onset is needed.** 9b spreads and 16a is blocked, with the same tones. Without the constraint against H running on through a depressor onset, the two must come out alike. In 24 of the forms every spreading noun is all L and every blocked noun is LH, so the case rests on the five LH or LHL nouns that do spread (4b, 9a–d).
- **Finite-state with those weights**: 254 and 2,038 cost vectors.
- **Finite-state under strict ranking too** (C-006, proof reviewed once by a fresh agent): a transducer with 915 states. `closure` cannot show this. It hits its cap because relative costs grow without bound, but only their signs matter. Capping them at 2 gives a transducer, and a separate check shows it is exact for every input length. So Tsonga does not separate ranking from weighting.
- **A prediction not used in building it:** an all-L noun with a depressor onset should block too (`H L -` with a voiced second slot stays `H L L`). Lee predicts the same and has no such noun (p. 113).
- It is a simplified relative of Lee's (2009) analysis, not a copy: `spread` counts slots without H, where Lee aligns H gradiently. The constraints were chosen with the forms in view, so the fit is a consistency check.

**Fuzhou, `one-step`.** Five constraints, comparing vowels only. Inside a word, a syllable with a loose tone (MLM or MHM) moves its vowel one step towards the tight end of its series. The listed ranking gets all 23 forms (6 `blocked`), and so do weights 5, ..., 1 and 16, 8, ..., 1. Drop any one constraint and no ranking fits.

- **Finite-state** under the listed ranking and with both sets of weights: `closure` closes at 312 cost vectors each time. So Fuzhou does not separate ranking from weighting.
- **The series do much of the work.** They come from Jiang-King's (1996) table of tight and loose finals (19), pp. 39–40. The constraints are ours. So are two choices the table does not make: the glottal stop is ignored in the series, and `oi` is placed with `ɔy`.
- **What it forbids:** a move of two steps, a move away from the tight end, and any change in a last syllable or under H, HM or ML. Finals with a glottal stop are the exception to the last two: inside a word they lose it under every tone. Under a tight tone `øyʔ` then ties between `y`, `øy`, `ɔy` and `oi`, and no form tests that.
- **Some parts rest on very few forms.** The tone condition rests on 6c alone: treat every tone as loose and the other 22 forms still fit. The position condition is better supported (ten forms miss without it). The loss of the glottal stop rests on 30c.
- Output tones are not modelled. Some inputs are inferred, and phonetic symbols were read through missing fonts, so check a clean copy before resting anything on one symbol. The constraints were chosen with the forms in view, so the fit is a consistency check.

**Copperbelt Bemba, `bounded`.** Fourteen constraints over moras, with syllable, word, phrase, intonational phrase, *vowel*, *last* and *noun* tiers. The listed ranking gets 105 of the 107 usable forms, and **no ranking gets all 107**. Drop any one constraint and no ranking gets those 105. It was built by looking at these forms, so this is a fit and not a prediction.

- **Eleven forms were added on 2026-12-29**, after a blind critic found three that we had left out. With the twelve constraints we had, no ranking gave BK13-9, KB15-47b or 48b, and 29a could not be added. Three changes from Kula and Bickmore (2015) fix all but BK13-9: `cross_word` stops at the edge of an intonational phrase, `crisp_edge` bans an H across that edge (it rests on 47b and 48b), and `one_mora` bans an H of one mora (it rests on 29a).
- **BK13-9 is out of reach.** No ranking of these constraints gives it. Its H stays on one mora where the source's own rules spread it too, and the source does not comment.
- **KB15-26a goes against `noun_end`.** *Éfíí-ntú* "things" spreads to the last mora, and *Búúpè* in 26b does not. No ranking gets 26a with 26b, or with 29c. We have not narrowed the label again.
- **One rule did predict.** The condition for losing the H of an initial vowel, written down for 20 vowels, holds for all 12 in the new forms.

- **Two tiers and three constraints were added on 2026-12-28** for the 8 forms where the H of a word-initial vowel is lost. *Vowel* marks a word that starts with a vowel, and *last* the last word of the utterance. The older rows could not do it: KB15-3c and KB15-20a differ only in *vowel*, and their outputs differ. They were chosen by looking at those forms (`lit/leftovers.md`), so this is a fit and not a prediction.
- **`second_half` and `noun_end` were added later that day** for the last 11 misses, nouns and adverbs that keep a toneless mora where the sources' own rules predict H. `second_half` (4 forms) stops spreading to the second half of a long vowel before an H, and needs no new tier.
- **`noun_end` is in doubt** (8 forms, and wrong for a ninth, KB15-26a). A noun not built from a verb does not spread its own H to the last mora of the utterance. It rests on *mulámu*, *Búupe* and *shínganga*. "Nouns hold back" was **killed** by *kafúndisha* "teacher" (BK13-20a), and "not built from a verb" was added to save it. Whether *Búupe* is built from a verb was not checked.
- **Whether the listed grammar is finite-state is open.** The attempts were made before the last four constraints were added: C-006's certificate, on legal inputs, is rejected at cap 1 and too large to build at caps 2 and 3. With the *vowel* and *last* rows also restricted to well-formed ones, it is rejected at caps 1 and 2 and too large at cap 3. None of this is evidence that the map needs unbounded memory.

The next two points are about the seven-constraint grammar without those tiers, which was the listed model until then and gets 77 forms.

- **No fixed weights copy its ranking at every length** (a short argument, not reviewed). After `H . . .` in one word, the ranking stops H at the second mora. Spreading on to the end of a phrase-final word that follows costs one `nonfinal` and saves one `spread` per mora, so a long enough second word tips any weights. With `nonfinal` 10 and 100 against `spread` 1, the outputs first differ when the second word has 9 and 99 moras. Weights 200, 100, 60, 40, 20, 10, 1 do get the 77 forms; 64, 32, ..., 1 miss three of them. This separates the two maps. Both are finite-state (next point).
- **It is finite-state on legal inputs, ranked or with weights 200, ..., 1** (C-007, reviewed once by a fresh agent). The ranked map has a transducer with 150 states. C-006's method had failed at caps 2 and above only because it also covered strings that encode no graph, where H continues from a toneless mora. So Bemba does not separate ranking from weighting either. What `closure` could not settle for the weights (cap 300,000 reached) the certificate settles.
- The constraints are ours, built from Bickmore and Kula's rules with the forms in view, so the fit is a consistency check. `keep` and `bounded` each bundle several conditions. No form is `blocked`, because the first step of spreading almost always applies.

**Paraguayan Guarani, two models.** Four constraints over syllables, with onset, stress and domain tiers. Nasality spreads left from a stressed nasal vowel or a nasal onset, and a stressed oral syllable stops it.

| Model | Fit |
|---|---|
| `any-target`: every oral syllable before a trigger counts | 57 of 59. No ranking or weights get E20-44d, because another output is at least as good on every constraint. This is the known "sour grapes" problem: when spread is stopped part of the way, starting it gains nothing |
| `unstressed-target`: only unstressed oral syllables count | One ranking fits all 59, and so do weights 27, 9, 3, 1. Drop any one constraint and no ranking fits |

- **On all inputs, `unstressed-target` separates ranking from weighting.** Take b oral syllables and then n nasal ones, in one domain, with no stress and no nasal onset. The ranking changes whichever are fewer, which is majority rule, so by the argument of C-001 the ranked map is not finite-state. With weights 27, 9, 3, 1 it is finite-state (`closure`, 84 vectors). Both implementations gave majority rule on all 21 such words of 2 to 7 syllables. The argument is short and not reviewed, and majority rule itself is long known. No fixed weights copy the ranking: with these, the two first part when b and n both reach 10.
- **On inputs like the ones we have, it does not.** If an input nasal must be stressed or start a domain, as in all 59 forms, C-006's method (cap 2) certifies the ranked map as finite-state. So the split rests on inputs that Guarani is not known to have. The certificate comes from one program.
- `unstressed-target` was made after `any-target` missed two forms, so its fit is a consistency check, not a prediction.
- Input nasality is inferred. That suffixes are domains of their own is our coding of the sources' statement that they neither send nor receive nasality.
- Only 5 forms are `blocked`. The sources report variation, and Estigarribia (p. 42) says that nasality is not heard more than three syllables from its trigger. The model has no such limit.

**Tlingit, `clash`.** Two sources, kept apart because they disagree: "from inside" is tóodax̱ in Crippen's grammar and toodáx̱ in Twitchell's dictionary. The idea in both models is that a suffix cannot be H after an H. Most stems keep their H and the suffix lowers. A short list (the pronoun á, ká "top", yá "face") lowers instead, and the suffix stays H.

| Source | Ranking | Fit |
|---|---|---|
| Crippen (`tlingit`, 18 forms, none `blocked`) | stem, clash, suffix, ident | 17. Misses 5a |
| Dictionary (`tlingit-dictionary`, 40 forms, 9 `blocked`) | stem, closed, clash, suffix, ident | 39. Misses tú-dáx̱ |

- **The new constraint is `closed`**: a suffix that ends in a consonant keeps its H. The dictionary states this as a rule, and all 9 of its `blocked` forms need it (héidáx̱ "from here", against héide "towards here"). All five constraints are needed there. Crippen's set needs `stem`, `clash` and `suffix`; `ident` is kept only so that every input has one winner.
- **Whether the sources really need different models rests on two words.** Crippen's yáanax̱ (73a) and tóodax̱ (51a) are the only forms of that set that `closed` gets wrong. That source also lists yáanáx̱, and does not say what stem it is.
- **The misses cannot be fixed over these tiers.** tú-dáx̱ and tú-náx̱ have the same input rows and different outputs, and so do 5a and 14a. No ranking of the five constraints misses fewer forms in either set.
- **Two entries were changed on 2026-12-28, after the model had missed them.** *Tú* was labelled with the stems that lower, by word class, and *áa-náx̱* was entered in its short form *anax̱*. Edwards's dictionary (2009, Table 1) has *tú* keeping its H before every suffix, and Twitchell p. 33 prints the full *aanáx̱*. Before this the misses were 51a in Crippen, and *tú-g̱áa*, *tú-dé*, *tú-náx̱* and *áa-náx̱* in the dictionary.
- **The two misses left may not count against the model.** *Toodáx̱* is on p. 224 only: Edwards and five other pages of Twitchell have *tóodáx̱*, which is what the model gives. 5a may be a different noun. Both stay as printed. See `lit/leftovers.md`.
- **Finite-state, ranked or weighted.** `closure` closes with 26 cost vectors under the ranking and 22 with weights 3, 3, 3, 1, 1, which choose the same outputs on every form. This is no surprise: `clash` looks at two neighbouring slots only, so Tlingit does not test the main question.
- The stem classes are a list drawn up from the tones and confirmed by a second dictionary, not predicted from word class: *tú* is a relational noun like *ká*. The constraints were built from the forms too, so the fit is a consistency check. Vowel length changes too and is not recorded.

**Uyghur, `input-trigger` and `output-trigger` (tentative).** The first language added by the loop, whose log is `lit/language-log.md`. Suffix vowels agree in backness with the root, skipping *i* and *e*. The two grammars get 59 and 55 of 69 forms and cost the same, 267 and 265 bits. They are not the shortest: without the constraints on raising and velars, and the label for raised vowels, harmony costs 190 bits, and no harmony at all 187. No repair of the misses pays. The two published accounts of the odd roots, a label and a hidden vowel, come out within 2 bits. The constraints were chosen with the main pattern in view, so this is a fit and not a prediction. Whether the maps are finite-state was not tested.

**Entered without a model.**

- San Martín Peras Mixtec: 2 forms. A rise on one mora flattens before H (37); the same tones on two moras do not (40).
- Min tone circle: Taiwanese (10 forms) and Xiamen (4), kept apart because the numerals differ. Every non-final tone moves one step round 55 → 33 → 21 → 51 → 55, and 24 joins at 33. Mortensen (2006, p. 98), citing Moreton, says OT predicts such circles should not exist. A constraint that lists input and output pairs would fit it and show nothing, so a model must say what it forbids. Neither set has a `blocked` form, and the Xiamen step 22 → 21 is missing because its example looks misprinted.

C-005 does not cover contour tiers, so it says nothing about the Tsonga model. The contour code agrees with an independent enumeration on small cases only (SPEC 6).

**Itunyoso Triqui, `foot`.** Eight constraints. The listed ranking gets all 20 forms, and so do weights 8, 7, ..., 1 and 128, 64, ..., 1. Drop any one constraint and no ranking fits.

- **Finite-state? Yes with any positive rational weights** (C-005, Corollary 2). Not settled for the ranking. The engine's closure hits its cap either way (2,000,000 for the ranking, 3,000,000 for the weights) at input length 6, with about ten times more vectors at each length.
- The gap between any two states is 20 with weights 8, ..., 1 (two programs) and at most 170 with 128, ..., 1 (`claims/C-005-tier-local/triqui_gap.py`). The bound read off the proof for the first set is 182.
- `realize`, which keeps each input tone near where it started, is what makes it large. It is not strictly local, so C-002 does not cover this grammar. Without it, weights 7, ..., 1 close at 213,127 vectors.
- First test of `banned_on_tier`: add a ban on 1 or 2 next to 4 on the tone tier (slide 19) to that smaller grammar and it still closes, with weight 1, 3 or 8 on the new constraint (at most 250,783 vectors). That is three grammars, not evidence for a general claim. No form needs the ban.
- This is a consistency check too. The constraints were built with the forms in view, some inputs are inferred (marked in `note`), and no form is `blocked`, which SPEC 7 asks for. Tone 5 is left out because no form has it.

## Next

1. Decide the angle. The general theorem is the part most likely to be taken. The open ground is the boundary: which finite-state constraints keep HG finite-state, and can that be decided from the grammar? C-005 gives a decidable sufficient condition; whether it is close to necessary is open. C-011 (proof reviewed once by a fresh agent) answers the second half for HG with rational weights and substitution only: yes, given a published theorem on min-plus automata that we have not checked, but with no program and no running time. For OT it stays open.
2. Read the items at the end of `lit/novelty.md`.
3. Use the bounded gap in place of the missing pruning in SPEC 5, so that `closure` can settle fragment grammars like Triqui. Also find Triqui forms where spreading fails.
4. Find Schuh's Bade material to settle how ɗɡ counts.
5. Second implementation of the closure certificate, then vary the axes listed as `unvaried` in C-002.

## Dead ends

None yet.
