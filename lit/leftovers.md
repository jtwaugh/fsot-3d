# The 28 forms the listed models get wrong

Written 2026-12-28. A search over extra tiers and constraints, with a grammar for every group. No theorem, no card. Counts are from before the change below.

**Adopted the same day:** the *vowel* and *last word* tiers with their three constraints, in the Bemba model. It now gets 85 of 96, and 20 of the 28 forms are still missed. The other groups were not adopted.

**Question.** For each form that the best listed analysis misses, which extra tier would fix it, and how few new constraints would that take?

## Conclusions

1. **Every group can be fitted.** The five grammars below get all their forms right against every output, not a sample.
2. **None can be fitted without a new tier**, within the constraint space below. So these misses are about missing distinctions, not about ranking.
3. **Fitting is not explaining.** Only the Bemba vowel loss gives a rule with support on both sides. The Bemba toneless mora and Crippen's 51a come down to a mark on particular words. Kinyarwanda has 13 tiers that work equally well.
4. **One form looks like an exception: áa-náx̱.** Without it the dictionary needs two extra labels and one constraint. With it, three of each.

| Group | Missed | Extra tiers | New constraints | Right |
|---|---|---|---|---|
| Bemba, H lost from an initial vowel | 8 | *vowel*, *last word* | 3 | 85 of 85 (the next group left out) |
| Bemba, toneless mora kept | 11 | *low*: one marked mora in five words | 1 | 88 of 88 (the group above left out) |
| Bemba, both | 19 | *vowel*, *last word*, *low* | 4 | 96 of 96 |
| Kinyarwanda | 4 | one mark, 13 candidates | 1 | 94 of 94 (four of the 13 checked) |
| Tlingit, dictionary | 4 | three extra labels on stems and suffixes | 3 | 40 of 40 |
| Tlingit, Crippen | 1 | one extra label on stems | 1 | 18 of 18 |

The numbers of constraints are the fewest in the space searched, for those tiers.

## What was searched

- **Constraints.** Every pattern of one or two neighbouring slots. A slot of the pattern fixes any set of features (input rows, output tone, new marks) or is the word edge. The old constraints stay, and everything can be re-ranked. For Kinyarwanda the tier search used one-slot patterns only.
- **Tiers, Tlingit.** Every way to split stem types and suffix types into labels, by number of extra labels.
- **Tiers, Kinyarwanda.** 815 marks (263 distinct on these forms): mora counts over every set of morpheme kinds, position from either edge, and the pieces found in the missed words, alone or in pairs.
- **Tiers, Bemba.** *Vowel* (the word starts with a vowel) and 11 context marks (last, first or phrase-final word, tones of the neighbours, word size), each alone and *vowel* with each other one. For the toneless mora: the context marks, a word class, and a marked mora.

**Kind of claim.**

- "No grammar" is exhaustive over that space. Bemba and Kinyarwanda compare against a sample of rivals, which is safe here because more rivals only make a fit harder. It assumes one drawing of each attested output (the one the listed ranking prefers), since one long H and two short ones can sound alike.
- "All right" is exact. For Bemba and Tlingit the engine finds the best of all outputs, and `checker/graphs.py` recounts the winner's violations with no disagreement. For Kinyarwanda the checker lists the outputs itself, with the limit already stated in `STATUS.md`.
- The tiers were chosen with the forms in view, so every fit is a consistency check, not a prediction.

## Copperbelt Bemba: H lost from an initial vowel

BK13-30e, BK13-30f, KB15-3c, KB15-19b, KB15-22a, KB15-23b, KB15-28a, KB15-28b.

- **A tier that sees more than the rows is forced.** KB15-3b and KB15-3c have the same rows and different outputs, and so do KB15-3c and KB15-20a.
- **The pattern.** The H leaves the vowel when it covers three or more moras of its word and the word is not the last in the utterance. This holds of all 20 words with an H on an initial vowel:

| | H covers two moras of the word | three or more |
|---|---|---|
| last word | kept, 4 | kept, 4 |
| not last | kept, 4 | **lost, 8** |

- *á-ba-limi* shows it within one word: lost before another word (KB15-19b), kept at the end (KB15-30a, 30b). *Íne* keeps its H in KB15-32a although that H runs on for 12 moras, because the word itself has two.
- **Tiers.** *Vowel* alone fails, and so does every context mark alone. Of the pairs with *vowel*, only *last word* works.
- **Constraints.** No H on the initial vowel of a non-last word; no moved H right before an input H; no word-initial H after a toneless mora that is not itself continuing an H. The first does the work and the other two limit it.
- **Killed:** one three-slot constraint against an H over the vowel and two more moras. In KB15-23b spreading over two moras only is then better than losing the vowel's H.
- **To decide:** a non-last word of three or more moras with an initial vowel whose H is stopped after two moras by something other than a following H.

## Copperbelt Bemba: a toneless mora is kept

BK13-24a, BK13-24b, BK13-30c, BK13-30d, BK13-31a, BK13-31b, BK13-31c, BK13-33b, KB15-20b, KB15-29b, KB15-29c.

- All eleven contain one of five words: *mulámu*, *Búupe*, *shínganga*, *sáaná*, *paanóonó*. Each keeps its toneless mora in the same place in every form.
- **No context mark works**, so where the word stands does not explain it. *Mulámu* (H H .) and *mu-kúlu* (H H H, BK13-31d) have the same tones and differ.
- **A marked mora** needs one constraint: no H on it. In effect this is an underlying L. **A word class** without the position needs two.
- The marks were read off these outputs, so this restates the exception compactly. The sources do not comment on it (KB15-20b).
- **Both groups at once:** the word class also gets all 96, with five new constraints. Whether four would do was not settled.
- **To decide:** the same five words in new contexts, or a source that writes an L on them.

## Kinyarwanda

15s-3, 15l-3, 19Hs-3, 19Hl-3. All four are tenses in *-aga* with three object markers, and keep a radical H on one mora.

- Thirteen distinct marks work with one constraint ("no H on, or no radical H on, a marked slot", ranked among the others). Among them: the piece *aga*; three or more suffix moras; tone on the tense marker, or *aa*; and accidents such as the object marker *mu*.
- Checked against the checker's outputs as "a radical H covers one mora in marked words": *aga*, three suffix moras, the tense mark and *mu* each give 94 of 94. This agrees with `economy.md`.
- **The forms cannot choose among them.** That *mu* works shows how little four forms settle.
- **To decide:** a tense without *-aga* that has a radical H, three object markers and three or more suffix moras.

## Tlingit, dictionary

| Form | Output | Note |
|---|---|---|
| tú-g̱áa, tú-dé | H L | *Tú* keeps its H and the suffix lowers, as after an ordinary stem or a determiner |
| tú-náx̱ | H H | Keeps its H too, but the suffix does not lower |
| áa-náx̱ | L L | Both lower. Compare the short toneless variants *-kanax̱* and *-yanax̱* |

- No grammar with one extra label (0 of 62 labellings) or two (0 of 1,141). With three, 432 of 5,710 work.
- **The one checked:** *áa*; *tú*; all other stems; and *-dáx̱* apart from the other suffixes.
- Its constraints: no H before a low suffix; *tú* is not L before a suffix other than *-dáx̱*; no H on a suffix other than *-dáx̱* after *áa*.
- **Without áa-náx̱**, two labels and only the second constraint cover the other three misses (128 of 1,141 labellings; checked in the engine, 39 of 39). Leaving out tú-náx̱ instead saves nothing.
- So *tú* behaves like an ordinary stem except before *-dáx̱*, and áa-náx̱ may be a contracted form listed on its own. Three labels and three constraints for four forms is close to listing exceptions.

## Tlingit, Crippen

- **51a** conflicts with 46 when stems are not told apart. One stem label and one constraint (no H on a suffix after *tú*) fix it.
- 1,024 of 2,054 one-label splits work, all on stems. Splitting suffixes alone never does. The data separate 51a's stem from 46's and say nothing about which is special.
- In both sources *tú* is the odd stem, but the sources disagree on *tú-dáx̱*: H L in Crippen, L H in the dictionary.

## Running it

| Command | Time | What it does |
|---|---|---|
| `python3 lit/leftovers/search.py tlingit dictionary kinyarwanda bemba` | up to about 1.5 minutes each | The search. Name one or more |
| `python3 lit/leftovers/verify.py` | about 1 minute | The grammars above against every output |
| `python3 lit/leftovers/refine.py loss vowel last` | about 40 seconds | Search, check, add the wrong winners, repeat |
| `python3 lit/leftovers/refine.py all vowel last low` | about 9 minutes | The same for all 96 Bemba forms |

An earlier, smaller sample of rivals gave grammars for Bemba that failed against all outputs. The rivals it lacked add an H or fuse two. That is why `verify.py` exists.
