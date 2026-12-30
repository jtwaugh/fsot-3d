# The 28 forms the listed models get wrong

Written 2026-12-28. A search over extra tiers and constraints, with a grammar for every group. No theorem, no card. Counts are from before the change below.

**Adopted the same day:** the *vowel* and *last word* tiers with their three constraints, in the Bemba model. It now gets 85 of 96, and 20 of the 28 forms are still missed. The other groups were not adopted.

**Later the same day**, while writing `remaining-20.md`, which explains the 20 for a general reader:

- **Bemba, adopted:** a *noun* tier and two constraints, with no word marked. The model now gets 96 of 96. The label first tried, all nouns, was **killed** by *kafúndisha* "teacher" (BK13-20a), so it marks only nouns not built from a verb. The constraint on nouns is tentative.
- **Tlingit, adopted:** a second dictionary supports giving *tú* the label of the stems that keep their H, and *áa-náx̱* is now entered in its full form. The dictionary set goes from four misses to one, *tú-dáx̱*, which looks like a slip in the source. Crippen's one miss moves from 51a to 5a. No extra tier was needed. The tables below, and the scripts, use the earlier coding.

**Question.** For each form that the best listed analysis misses, which extra tier would fix it, and how few new constraints would that take?

## Conclusions

1. **Every group can be fitted.** The five grammars below get all their forms right against every output, not a sample.
2. **No group can be fitted without a new tier**, within the constraint space below. But the Bemba toneless mora is two groups, and its four adverb forms need only a constraint on the syllable row.
3. **Fitting is not explaining.** The Bemba vowel loss gives a rule with support on both sides. The Bemba toneless mora has a weaker one, resting on three nouns, and its label was narrowed once to save it. Crippen's 51a comes down to a mark on a particular word. Kinyarwanda has seven tiers that work equally well, and six more that are circular.
4. **One form looked like an exception: áa-náx̱.** It is now known to be a short variant (see below). Without it the dictionary needs two extra labels and one constraint. With it, three of each.

| Group | Missed | Extra tiers | New constraints | Right |
|---|---|---|---|---|
| Bemba, H lost from an initial vowel | 8 | *vowel*, *last word* | 3 | 85 of 85 (the next group left out) |
| Bemba, toneless mora kept | 11 | *low*: one marked mora in five words | 1 | 88 of 88 (the group above left out) |
| Bemba, both | 19 | *vowel*, *last word*, *low* | 4 | 96 of 96 |
| Bemba, both, no word marked | 19 | *vowel*, *last word*, *noun* | 5 | 96 of 96 |
| Kinyarwanda | 4 | one mark, 13 candidates (6 circular) | 1 | 94 of 94 (four of the 13 checked) |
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
- **Without marking words**, the group splits in two:
  - *Sáaná* and *paanóonó* (4 forms) need no new tier. The mora is the second half of a long vowel right before another H, and one constraint covers it: no spreading there. All 21 such moras in the data stay toneless, though the older constraints already keep 17 of them so.
  - *Mulámu*, *Búupe* and *shínganga* (7 forms) need a tier. The label *noun*, on nouns whose stem has its own H, works with one constraint: at the end of the utterance such a noun does not spread its H to the last mora. *Mu-kúlu* "big", which does, is an adjective.
  - **Killed: the label on every noun.** The list used in the search left out *ka-fúnd-ish-a* "teacher", which spreads to the end (BK13-20a). With it in, no ranking fits. The model's *noun* tier marks nouns not built from a verb, and leaves out *-limi* "farmer" too. Both cuts were made after seeing the forms. *Kapembuá* fits either way. Whether *Búupe* is built from a verb was not checked.
- **To decide:** more words with an H early in the stem, at the end of an utterance: plain nouns, nouns built from verbs, adjectives. `remaining-20.md` says what each account predicts.

## Kinyarwanda

15s-3, 15l-3, 19Hs-3, 19Hl-3. All four are tenses in *-aga* with three object markers, and keep a radical H on one mora.

- Thirteen distinct marks work with one constraint ("no H on, or no radical H on, a marked slot", ranked among the others). Among them: the piece *aga*; three or more suffix moras; tone on the tense marker, or *aa*. **Six of the 13 are circular** (found while writing `remaining-20.md`): they use the pieces *mu* or *há* as printed, and the accent there is output tone. 10Hs-3 has the same marker printed *mú*. That leaves seven: *aga*, *aga* with *bi*, the tense mark, and four mora counts.
- Checked against the checker's outputs as "a radical H covers one mora in marked words": *aga*, three suffix moras, the tense mark and *mu* each give 94 of 94. This agrees with `economy.md`.
- *aga*, three suffix moras and the tense mark are now listed grammars, with a `marker` tier. `tools/rivals.py` builds verbs to separate them: *tu ra ki mu bon an ir a* separates suffix moras from the other two, and nothing in the known tenses separates those two. See `remaining-20.md`.
- **The forms cannot choose among the seven.**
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
- So *tú* behaves like an ordinary stem except before *-dáx̱*, and áa-náx̱ is a contracted form. Three labels and three constraints for four forms is close to listing exceptions.

- **A simpler change, since adopted:** label *tú* like the determiners (n, not b), with the listed ranking. Then tú-g̱áa, tú-dé and tú-náx̱ come out right and tú-dáx̱ is newly wrong, so the misses are tú-dáx̱ and áa-náx̱. The same change in Crippen's data swaps 51a for 5a. `relabel.py` shows each change separately.

**Recheck of the sources.** Edwards, *Dictionary of Tlingit* (Sealaska Heritage Institute, 2009), Table 1, PDF p. 20, read from the page image:

| Stem | -dé | -dáx̱ | -náx̱ |
|---|---|---|---|
| *á* | L H | L H | short, L L |
| *ká* | L H | L H | short, L L, or L H |
| *yá* "face" | L H | L H | short, L L, or H H |
| *tú* | H L | H H | H H |

- *Tú* is a relational noun there too, so the label had followed the word class correctly. But the class that lowers is *á, ká, yá* "face", not all relational nouns. This is a list confirmed by a second source, not a class found without the tones.
- *Tú-dáx̱* is H H, as the determiner label predicts. Twitchell has *tóodáx̱* on pp. 111, 175, 188, 306 and 341, and *toodáx̱* only on p. 224.
- *Anax̱* has company in *kanax̱* and *yanax̱*, and Twitchell prints the full *aanáx̱* (L H, what the model gives) on p. 33. Our rows have the full variant for *ká* and *yá* and the short one for *á*.
- **Adopted 2026-12-28.** *Tú* is now n and *áa-náx̱* is entered in full, so the one dictionary miss is p. 224's *toodáx̱*, kept as printed. The ranking and constraints did not change.

## Tlingit, Crippen

- **51a** conflicts with 46 when stems are not told apart. One stem label and one constraint (no H on a suffix after *tú*) fix it.
- 1,024 of 2,054 one-label splits work, all on stems. Splitting suffixes alone never does. The data separate 51a's stem from 46's and say nothing about which is special.
- In both sources *tú* is the odd stem, but the sources disagree on *tú-dáx̱*: H L in Crippen, L H in the dictionary's own entry, H H elsewhere in it and in Edwards.
- 5a may not be *tú* "inside": Twitchell lists "inner being, mind" as a separate noun (p. 225).

## Uyghur

Added 2026-12-30. The first run on a language from the loop, and the first that prices what it finds. How to do the same for another language is `.claude/skills/repair-misses/SKILL.md`.

**Missed by both listed grammars:** 6a–c, p7b, 38d, 11a–c, 15c, 15e. `output-trigger` also misses p18b, p19a, 37f and 37h.

**Space.** Constraints as above, over the four input rows, the output vowel, and whether it changed. Two kinds of tier:

- *suffix*: the syllable is in a suffix, from the source's hyphens.
- *odd*: one label on roots. Three sets of forms have the same rows and different outputs, so a label is forced. One side of each set is marked, which gives 8 choices.

| Same rows | One output | The other |
|---|---|---|
| `. A` | back: *din hejt iz sir tip* | front: *biz* |
| `. . A` | back: *deŋiz etiz peʔil semiz zemin* | front: *bilim ʃehit* |
| `F .Q A` | front: *mæntiq æqil* | back: *tæstiq tætqiq tæʃwiq* |

Rivals are sampled: every output that leaves the fixed vowels alone, 198 in all. Each grammar found was then checked against every output of every form.

| Grammar | No new tier | *suffix* | *suffix* and *odd* |
|---|---|---|---|
| `input-trigger` | no grammar | no grammar | 2 of the 8 choices, 3 new constraints each, 69 of 69 |
| `output-trigger` | no grammar | no grammar | no grammar for any of the 8 |

The two that work, with the ranking found. A pattern bans the second syllable right after the first.

| *Odd* marks | New constraints | Bits against `input-trigger` (267) |
|---|---|---|
| 12 roots: the ten that take a back suffix with only *i* and *e*, and *mæntiq*, *æqil* | no front vowel after an unmarked syllable that has a uvular and no front or back vowel in the input; no back vowel after a velar in a suffix; no back vowel after an unmarked syllable | 357, +90 |
| 13 roots: the same ten, and *tæstiq*, *tætqiq*, *tæʃwiq* | no front vowel after a marked syllable; no back vowel after a velar in a suffix; no back vowel after a syllable with no velar or uvular | 343, +76 |

Both rank the first two new constraints at the top with `keep`, `fill` and `raise`, then `harmony`, then `velar` and the third, then `no_front`.

- **Neither pays.** The engine gets all 69 forms with each (`tools/uyghur_repairs.py`), and each costs more than the ten misses it removes. The label is 47 or 49 bits of that.
- **Kind of claim.** "No grammar" is exhaustive over this space, for one label placed as described. "69 of 69" is exact, from two programs. The label and *suffix* were chosen with the misses in view.
- **`output-trigger` is not saved by a label, and its four known misses are not the reason.** Without p18b, p19a, 37f and 37h it is still 0 of 8, on 65 forms. Dropping stuck forms one at a time gives a grammar after six (12 roots) or eight (13 roots) are gone. Three of them are 37b, 37d and p19a, where the raised vowel is two syllables before the suffix, out of reach of a two-slot pattern. That removal is greedy, so the six are not the only set that would do. Not followed further; it bears on the audit of `harmony` (`ot-audit.md`, batch 8).
- **A slip in the search was fixed first.** When the longest word had 6, 14, … slots, a two-slot pattern could match the end of one word with the start of the next. Uyghur's longest has 6. The fix adds a spare bit; see "Running it" for the earlier languages.
- **To decide:** more roots, not more constraints. A label on 13 of 62 roots costs 49 bits; the same share of 300 roots would have to be paid for by many more forms. A corpus count of neutral-only roots (`uyghur-prompt.md`) is the test.

## Running it

| Command | Time | What it does |
|---|---|---|
| `python3 lit/leftovers/search.py tlingit dictionary kinyarwanda bemba` | up to about 1.5 minutes each, Bemba nearly 3 | The search. Name one or more |
| `python3 lit/leftovers/search.py uyghur` | two seconds | The Uyghur search |
| `python3 tools/uyghur_repairs.py` | under a minute | Prices every Uyghur repair, the two from the search included |
| `python3 lit/leftovers/relabel.py` | a second | Tlingit misses before and after each of the two changes |
| `python3 lit/leftovers/verify.py` | about 2 minutes | The grammars above against every output |
| `python3 lit/leftovers/refine.py loss vowel last` | about 40 seconds | Search, check, add the wrong winners, repeat |
| `python3 lit/leftovers/refine.py all vowel last low` | about 9 minutes | The same for all 96 Bemba forms |

An earlier, smaller sample of rivals gave grammars for Bemba that failed against all outputs. The rivals it lacked add an H or fuse two. That is why `verify.py` exists.
