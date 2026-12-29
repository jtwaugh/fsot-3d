# Do the grammars beat a plain list?

Written 2026-12-28. Script: `tools/score.py`. Tests: `tests/test_score.py`. These are measurements in two codes I chose, not theorems, and nothing here is claimed as new: scoring OT grammars by description length is Rasin and Katzir (2016).

## Conclusions

1. **No grammar beats the list in both codes.** 13 of the 14 listed analyses lose in both. Guarani any-target wins in one, by 24 bits, and it is the analysis that gets two forms wrong.
2. **The data are small.** The outputs of a whole language cost 21 to 664 bits to list. That is all a grammar can save.
3. **Bemba and Guarani are close** in the cheaper code. Bemba costs 740 bits and saves 657, so it would need about 97 forms like these and has 86.
4. **The two Tlingit grammars save no more than they do on shuffled outputs.** Tlingit saves 12 bits and 15 on the best of 200 shuffles; the dictionary list saves 3 and 6.
5. **The scorer fails one of its checks**, so do not use it to choose between rival constraints. See Calibration.

This does not say the grammars are wrong. It says these forms are too few to justify them on length alone.

## Scores

In bits. *Saves* is before the grammar's own cost. *Room* is the most a constraint may cost on average before the list is shorter; it depends on neither constraint code.

| Analysis | Forms | Missed | List | Saves | Best shuffle | Room | Machine | Program |
|---|---|---|---|---|---|---|---|---|
| Western Bade, any-link | 21 | 1 | 55 | 44 | 17 | 3.6 | 162 | 1,530 |
| Western Bade, derived-link | 21 | 0 | 55 | 51 | 13 | 4.4 | 177 | 1,530 |
| Itunyoso Triqui | 17 | 0 | 103 | 99 | 54 | 10.5 | 2,645 | 2,915 |
| Tsonga | 12 | 0 | 40 | 36 | 24 | 3.4 | 322 | 1,837 |
| Fuzhou | 23 | 0 | 100 | 96 | 18 | 17.7 | 8,198 | 1,542 |
| Copperbelt Bemba, working copy | 86 | 0 | 664 | 657 | 202 | 52.4 | 740 | 5,854 |
| Copperbelt Bemba, commit f8cca61 | 82 | 10 | 628 | 490 | 173 | 46.8 | 556 | 5,162 |
| Guarani, any-target | 49 | 2 | 192 | 168 | 28 | 40.8 | **144** | 1,670 |
| Guarani, unstressed-target | 49 | 0 | 192 | 187 | 33 | 45.5 | 224 | 3,500 |
| Tlingit | 10 | 1 | 21 | 12 | 15 | 1.8 | 100 | 600 |
| Tlingit, dictionary | 12 | 3 | 22 | 3 | 6 | −0.8 | 119 | 622 |
| Kinyarwanda, owned | 93 | 4 | 400 | 339 | 45 | 23.6 | 100,031 | 4,498 |
| Kinyarwanda, *-aga* | 93 | 0 | 400 | 393 | 66 | 25.5 | 100,123 | 5,141 |
| Kinyarwanda, suffix length | 93 | 0 | 400 | 393 | 66 | 25.5 | 100,275 | 4,991 |
| Kinyarwanda, tense | 93 | 0 | 400 | 393 | 66 | 25.5 | 100,123 | 5,141 |

- **Forms with the same input and output count once,** so the counts are lower than in the evidence files. Tsonga's 29 forms are 12 different ones.
- **Bemba was being edited during the run.** The first row is the uncommitted file, which gained two constraints that day, one of them marked tentative.

## What the room column says

It is the safest column, because it needs no price for a constraint.

- **Tlingit, Tsonga and Bade have under 5 bits a constraint.** That is about enough to name one of 32 symbols, so no realistic code would let them win.
- **Kinyarwanda, Bemba and Guarani have 24 to 52.** `economy.md` prices its hand-written rules at 12 to 19 bits, so a code with ready-made parts such as "one H per word" could let these win. That would move the cost into the parts, which would need pricing too.

## The two codes

Both were written into the script before any total was run, and neither was changed after the scores were seen. Two bugs in the program code were fixed before that: a table or a helper used twice was charged twice. The room column was added after.

- **Machine.** Each constraint as a finite-state machine with the fewest states, each state a decision tree over the slot.
- **Program.** Each constraint as its Python source, 5 bits per syntax node and per name.

Both give upper bounds. The machine code is hopeless for constraints that remember sets of owners: `one_each` and `near` in Kinyarwanda have 256 states and cost 90,000 bits between them. The program code pays for Python's wordiness.

## Calibration

| Known result | Outcome |
|---|---|
| Tsua marks, 141.5 bits (`tsua.md`) | Matches |
| State counts known by hand for three constraints | Match |
| Missed forms, against `tools/evidence.py`'s lists | Match on six analyses |
| Four grammars on 600 forms they made themselves | All win in the machine code |
| The same forms with outputs shuffled | All lose, in both codes |
| Kinyarwanda: four exceptions cost 41–56 bits (`economy.md`) | Agrees: 54 |
| Kinyarwanda: an *-aga* rule is cheaper than those exceptions (`economy.md`) | **Fails.** The rule costs 38 bits more than it saves by machine, and 589 by program |

- **Why the last one fails.** `economy.md` priced the rule at 12 to 19 bits by naming a ready-made shape. Here the whole constraint is spelled out, at 88 bits or more. The exceptions agree, so the gap is all in the rule. Neither price is the true one.
- **600 forms do not repay the program code** for Bade or Guarani. My first version of that test expected them to, and I limited it to the machine code. Those random forms cost less than a bit each to list, against 4 for the published ones, so Guarani would need about 4,500 of them.

## Limits

- Every grammar was built with its forms in view, so a saving is fit, not prediction.
- Inputs, tiers and labels are given to both sides free. That favours the grammars.
- Decision trees are built greedily, and a better one may exist. This matters only where the result is close: Bemba and Guarani.

## What would change the answer

More forms per language helps more than a better code: Bemba and Guarani are each about 10 forms short in the machine code (Guarani any-target is already past it). A loop that adds languages with 20 forms each will keep returning "does not compress", so it should rank them by saving above shuffles and by room, not by this verdict.
