# What the grammars save, and which rival is shorter

Written 2026-12-28. Labels priced 2026-12-29. Scripts: `tools/score.py`, `tools/templates.py`, `tools/labels.py`. Tests: `tests/test_score.py`. These are measurements in a code I chose, not theorems. Scoring OT grammars by description length is not new: Rasin and Katzir (2016).

A whole language here has 10 to 93 different forms, which cost 17 to 664 bits to list. No grammar is expected to beat a list that short, and none does. So this page asks two other questions: does a grammar save more on the real forms than on shuffled ones, and which of two grammars for the same forms is shorter?

## Conclusions

**Dated note, 2026-12-29.** The Bemba figures here are for 96 forms and twelve constraints. Eleven forms and two constraints were added later that day, and `cross_word` changed. The figures have not been rerun.

1. **Bemba, Kinyarwanda, Fuzhou and Guarani save about 3 to 5 bits a form more than on shuffled outputs.** Triqui, Bade and Tsonga save 1 to 3. The two Tlingit grammars save no more than chance.
2. **Kinyarwanda: any of the three rules is shorter than leaving four exceptions,** by 12 to 24 bits. The suffix-length rule comes out shortest, by 8 and 12 bits, only because the other two need a label we made up.
3. **Guarani leans to unstressed-target and Bade to any-link,** by 4 and 9 bits. Neither is safe. Guarani flips if constraints cost 1.21 times as much, and Bade if they cost 0.42 times as much.
4. **The Bemba noun rule does not pay for itself.** It removes 103 bits of misses and costs 142, of which 65 are its label. See "Repairs".

## Savings against shuffled outputs

In bits. *Saves* is the list price less the price of the forms the grammar misses, before the grammar's own cost. *Best shuffle* is the most it saves in 200 tries when outputs are handed round among forms of the same length.

| Analysis | Forms | Missed | List | Saves | Best shuffle | Above it, a form |
|---|---|---|---|---|---|---|
| Copperbelt Bemba | 86 | 0 | 664 | 657 | 202 | 5.3 |
| Kinyarwanda, *-aga*, suffix length or tense | 93 | 0 | 400 | 393 | 66 | 3.5 |
| Fuzhou | 23 | 0 | 100 | 96 | 18 | 3.4 |
| Kinyarwanda, owned | 93 | 4 | 400 | 339 | 45 | 3.2 |
| Guarani, unstressed-target | 49 | 0 | 192 | 187 | 33 | 3.1 |
| Guarani, any-target | 49 | 2 | 192 | 168 | 28 | 2.9 |
| Itunyoso Triqui | 17 | 0 | 103 | 99 | 54 | 2.7 |
| Western Bade, derived-link | 21 | 0 | 55 | 51 | 13 | 1.8 |
| Western Bade, any-link | 21 | 1 | 55 | 44 | 17 | 1.3 |
| Tsonga | 12 | 0 | 40 | 36 | 24 | 1.0 |
| Tlingit, dictionary | 10 | 1 | 17 | 7 | 6 | 0.1 |
| Tlingit | 10 | 1 | 21 | 12 | 12 | 0.0 |

Forms with the same input and output count once, so the counts are lower than in the evidence files. The grammar is not refitted to each shuffle, so this shows that its fit is specific to the real forms. It does not show that the constraints were not overfitted to them.

## Rivals

The list price is the same for both, so it cancels. What is left is constraints, ranking, misses and the labels we made up.

| Analysis | Grammar | Misses | Labels | Total | Beats the first if constraints cost |
|---|---|---|---|---|---|
| **Bade, any-link** | 181 | 11 | 0 | 192 | |
| Bade, derived-link | 197 | 4 | 0 | 201 | under 0.42 times this |
| **Guarani, unstressed-target** | 109 | 6 | 0 | 114 | |
| Guarani, any-target | 93 | 24 | 0 | 118 | over 1.21 times this |
| **Kinyarwanda, suffix length** | 2,364 | 7 | 0 | 2,370 | |
| Kinyarwanda, *-aga* | 2,362 | 7 | 10 | 2,378 | over 4.9 times this |
| Kinyarwanda, tense | 2,362 | 7 | 14 | 2,382 | over 6.8 times this |
| Kinyarwanda, owned | 2,334 | 61 | 0 | 2,394 | over 1.8 times this |

- **Only differences mean anything.** Two Kinyarwanda constraints fit no template and account for most of the 2,300 bits. All four analyses share them.
- **A grammar with no misses still pays a few bits** to say so.
- **The lead of suffix length rests on one decision.** The *-aga* label marks 1 of 29 morphemes and the tense label 2 of 29, *ára* and *aa*. We chose which, so they pay. If the morphemes counted as given, the other two rules would be 2 bits shorter than suffix length. All three fit every form we have, so only a new form can decide.

## Repairs

Nothing in the repo bans a constraint made to fit a few forms. `remaining-20.md` gives three tests for one, and they are applied by hand. Price is a fourth. `tools/score.py -v` drops each constraint, keeps the others in order, and compares what the new misses would cost with the price of the constraint.

| Repair | Forms it is needed for | Worth | Price of the rule | Price of its label | Pays? |
|---|---|---|---|---|---|
| Kinyarwanda, suffix length | 4 | 54 | 30 | none | Yes |
| Kinyarwanda, *-aga* | 4 | 54 | 28 | 10 | Yes |
| Kinyarwanda, tense | 4 | 54 | 28 | 14 | Yes |
| Bemba `late_start` | 3 | 42 | 34 | none | Yes |
| Bemba `initial_vowel` | 7 | 91 | 34 | none | Yes |
| Bemba `noun_end` | 7 | 103 | 78 | 65 | **No** |
| Bemba `quiet_start` | 1 | 14 | 42 | none | No |
| Bemba `second_half` | 3 | 32 | 42 | none | No |

The price of a rule includes its place in the ranking.

**The label is where an exception list can hide.** A constraint cannot name a word, only labels and positions. But a new tier can mark exactly the words that go wrong. So the scorer now charges for labels:

- **Free:** a label the source gives, or one that a general rule gives without naming any item, such as "starts with a vowel".
- **Paid for:** a label where we chose the items. It costs what it takes to say which items have it, in the code used for missed forms. A label is paid for once.

`tools/labels.py` gives the reason for each label, and the scorer stops at a tier or label that has none.

**The Bemba noun label** marks 15 of 101 different words, which costs 65 bits. The rule would pay if the label cost under 25. That could happen: if a dictionary said which words are nouns, the only choice left to us would be to leave out the few built from a verb, at about 14 bits. For now both steps are our own reading of the glosses.

**The Tlingit stem labels** cost 12 bits in the dictionary forms and 14 in the others, and the constraint that uses them saves 4 and 9. *tú* moved from one label to the other on 2026-12-28 after the model had missed it. A second dictionary supports the move, but the labels are still read off the tones, not predicted.

"Does not pay" means that the forms are too few to justify the rule on length. It does not mean the rule is false. Several older constraints that nobody doubts, such as Triqui `no_rise`, do not pay either, because one or two forms need them. A few more plain nouns would test `noun_end`: it predicts that their last mora is low (`remaining-20.md`).

## The code

A constraint is stated with one of six templates that every language shares, such as "no slot that is X" or "no Y right after an X". It pays for its choice of template and for each label it names. The templates themselves are paid for once and never separate two grammars. Seven constraints fit none and are priced as programs instead: one in Triqui, three in Fuzhou, one in Bemba and two in Kinyarwanda.

- **The templates were fixed before any total was run with them, but not blind.** I had seen the grammars and their totals in the two older codes, and could tell roughly how the rivals would fall. Nothing was changed after the totals were seen.
- **The rule for labels was fixed before its prices were run, but not blind either.** I already had a rough price for the Bemba label, and could tell that the *-aga* and tense rules would fall behind suffix length.
- **Each statement says what the model says.** `tools/templates.py` compares the two on every output GEN allows for every entered input. All 107 agree. Other inputs are not covered.

## Calibration

| Known result | Outcome |
|---|---|
| Tsua marks, 141.5 bits (`tsua.md`) | Matches |
| Missed forms, against `tools/evidence.py`'s lists | Match on six analyses |
| Kinyarwanda: four exceptions cost 41–56 bits (`economy.md`) | Agrees: 54 |
| Kinyarwanda: an *-aga* rule is cheaper than those exceptions (`economy.md`) | Agrees: 38 with its label, against 54. `economy.md` has 12 to 19 for the rule |

The last check **failed** in both older codes, which spell every constraint out from nothing. They are still there under `--old`: the machine code (fewest-state machines) and the program code (Python source at 5 bits a symbol). The rule cost 92 bits in the first and over 600 in the second.

## Limits

- Every grammar was built with its forms in view, so a saving is fit, not prediction.
- Inputs are free, and so are labels from the source or from a general rule. That favours the grammars. Whether a label counts as made up is a judgement, written down in `tools/labels.py`.
- Dropping a constraint without reranking the rest can make it look more necessary than it is.
- Prices are upper bounds. A shorter statement may exist.

## For a loop that adds languages

Rank languages by bits a form above the best shuffle, and grammars for one language by total. When the loop proposes a repair, charge it for the rule **and** for any label it invents, and call it an exception list if it costs more than the misses it removes. If it costs less, keep it tentative until it predicts a form it was not made for. The scorer does both, but someone still has to say whether a new label is given or made up. The loop should not decide that for its own labels.
