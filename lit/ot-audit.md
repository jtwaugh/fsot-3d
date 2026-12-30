# How "OT" are our constraints?

Started 2026-12-29. One language is audited at a time by the loop in `.claude/skills/audit-constraints/`. This file holds the measurements and the commentary. The account they feed is `meta-constraint.md`.

"OT" here means the classical theory in Moreton's sense ([ROA-364](https://roa.rutgers.edu/files/364-1199/roa-364-moreton-1.pdf), pp. 6–8, read in part). Being less OT is not a fault. It says that a constraint relies on something the classical theory does not supply.

## What is asked of each constraint

| Question | How it is answered |
|---|---|
| **Which of the two types is it?** *Markedness* ignores the input. *Faithfulness* never charges the candidate that changes nothing. *Neither* is outside the classical theory | Computed by `tools/audit.py` over the grammar's whole alphabet. A search that hits its limit prints "unsettled" |
| **Is it violable in practice?** | Computed: in how many correct forms the winner violates it. Zero means the data would look the same if it were a hard limit on candidates |
| **Is it needed?** | Drop it and ask whether any ranking still fits the forms the grammar gets right |
| **Is it local?** | The window in `odd-constraints.md` |
| **Does it make one complaint?** | By hand, from its statement in `tools/templates.py`. Look for clauses joined by "+" and for exemptions ("unless …") |
| **Does it use names we made up?** | `tools/labels.py`. The loop reports this and does not decide it |

`tests/test_audit.py` checks the types against `checker/graphs.py` on every word of two or three slots, for Guarani, Bade, Bemba, Kinyarwanda `owned` and the Tlingit dictionary set. The other three languages rest on one program.

## All languages at a glance

Every search finished. Constraints shared by two analyses of a language are counted once, except that Bade's two voicing constraints change type between analyses and are counted in both.

| Type | How many |
|---|---|
| Markedness | 43 |
| Faithfulness | 32 |
| Neither | 5: Bemba `double` and `quiet_start`; Kinyarwanda `one_each` and `not_rightward`; Uyghur `harmony` in `input-trigger` |

Recounted 2026-12-29, after Uyghur and two more Bemba constraints were added. The two Tlingit sets are counted separately. Uyghur `harmony` is markedness in the rival analysis.

- **GEN always offers the unchanged candidate**, except in Triqui, whose inputs are underspecified. Batch 4 shows how to put it back.
- **No circular chain shifts turned up.** Moreton proves that a classical grammar cannot turn A into B and B back into A. We fed each winner back in as an input until it stopped changing. No entered input went in a circle, and the longest chain took 6 steps (Bemba). This covers entered inputs only, and follows one winner when several tie. Kinyarwanda is left out, because its outputs cannot be read as inputs.

## Progress

| Batch | Language | State |
|---|---|---|
| 1 | Paraguayan Guarani, Western Bade | done 2026-12-29 |
| 2 | Copperbelt Bemba | done 2026-12-29 |
| 3 | Kinyarwanda | done 2026-12-29 |
| 4 | Itunyoso Triqui | done 2026-12-30 |
| 5 | Tsonga | next |
| 6 | Fuzhou | |
| 7 | Tlingit, both sets | |
| 8 | Uyghur. Its `harmony` is the best candidate so far for a real third type, see `meta-constraint.md` | |
| 9 | Second pass over everything, against the account as it then stands | |

## Batch 1: Paraguayan Guarani

**Verdict: as classical as anything we have.** Two markedness constraints fight two faithfulness constraints, each looks at one or two syllables, and none can be dropped.

| Constraint | Type | Winner violates it (`any-target`, 57 right / `unstressed-target`, 59 right) | Needed | How OT |
|---|---|---|---|---|
| `keep_stressed` | faithfulness | 0 / 0 | yes | High. Ordinary faithfulness in a strong position. It is never violated, so its place at the top is all we know about it |
| `spread_from_vowel` | markedness | 1 / 0 | yes | High in `any-target`. In `unstressed-target` it gains an exemption, below |
| `spread_from_onset` | markedness | 0 / 0 | yes | As above. It differs from `spread_from_vowel` only in the trigger, so the pair is one idea with two settings |
| `ident` | faithfulness | 40 / 42 | yes | Highest. It loses in most forms, which is what a violable constraint is for |

- **The exemption.** `unstressed-target` stops charging stressed oral syllables. This is what gains the last two forms, CS23-26a and E20-44d. Reranking could not have done it for E20-44d: under `any-target` another output is at least as good on every constraint.
- **What it teaches.** This grammar passes every test in this file and still gives majority rule on some inputs without stress (`STATUS.md`). Being classical does not make a grammar simple.

## Batch 1: Western Bade

**Verdict: the constraints are classical one at a time, but `derived-link` gets its fit by moving a conflict out of the ranking and into a constraint.**

| Constraint | Type | Winner violates it (`any-link`, 22 right / `derived-link`, 23 right) | Needed | How OT |
|---|---|---|---|---|
| `anchor` | faithfulness | 0 / 0 | yes | Medium. A tone must start on a slot that had that tone. It never loses, so it could be a limit on candidates |
| `edge` | faithfulness | 0 / 0 | yes | Medium, for the same reason. It also names three things at once: an old edge, its loss, and the start of a phrase |
| `no_H_on_voiced` | markedness / **faithfulness** | 0 / 0 | yes | High in `any-link`. Low in `derived-link`, see below |
| `no_L_on_voiceless` | markedness / **faithfulness** | 7 / 0 | yes | The same |
| `ocp` | markedness | 2 / 2 | yes | High. Two neighbours, no input, sometimes violated |
| `no_L` | markedness | 19 / 20 | yes | High in form: one slot, no context, nearly always violated |
| `ident` | faithfulness | 9 / 9 | not alone | High |
| `relink` | faithfulness | 4 / 4 | not alone | High. Dropping `ident`, `relink` or both leaves a ranking that fits the printed tones, so these forms do not show that plain faithfulness is active in Bade |

- **What the exemption does.** `any-link` bans L on a voiceless onset, and correct winners violate that 7 times. `derived-link` bans it only when the L is new, and the violations vanish. Because it now charges only changes, the computation classes it as faithfulness.
- **Why it was needed.** With `any-link`, no ranking fits 12b and 26d together. So the exemption buys something that ranking could not.
- **What it teaches.** "Never charges the unchanged candidate" is a wide net. A markedness constraint limited to new violations slips through it, although nobody would call it faithfulness on reading it. McCarthy's comparative markedness is the obvious published relative; we have not read it for this audit.
- **Caution.** The case against `any-link` depends on coding the cluster ɗɡ as voiced (`STATUS.md`).

## Across batch 1

Both languages have a plain grammar that misses one or two forms and a second grammar that gets them all. Both times the repair was an exemption clause inside a constraint, and both times at least one missed form was out of reach of any ranking. In OT, exceptions are supposed to come from ranking, so these clauses are where our grammars are least OT. Two languages with repairs chosen by the same people is not yet a pattern.

## Batch 2: Copperbelt Bemba

**Dated note, 2026-12-29.** The Bemba figures here are for 96 forms and twelve constraints. Eleven forms and two constraints were added later that day, and `cross_word` changed. The figures have not been rerun.

**Verdict: the model as listed is not classical, but the language does not force that.** Two of its twelve constraints are neither type. Replace those two with three classical ones and all 96 forms still fit.

Counts are over the 96 forms the model gets right. Every constraint is needed: drop any one and no ranking fits.

| Constraint | Type | Winner violates it | How OT |
|---|---|---|---|
| `bounded` | faithfulness | 0 | Low. No template can state it, and it has no window. It bundles a limit on spreading with an exemption at the end of a phrase |
| `cross_word` | markedness | 0 | High. Two neighbouring slots, output only |
| `second_half` | faithfulness | 0 | Medium. It bans a *new* H in one place. Drop the word "new" and no ranking fits |
| `noun_end` | faithfulness | 0 | Low. The same kind of ban, but it needs our own *noun* label and looks across a whole word |
| `double` | **neither** | 9 | Low as written, because it charges an input H for doing nothing. It is two classical constraints in one, see below |
| `quiet_start` | **neither** | 0 | Low as written. A classical constraint can replace it, see below |
| `late_start` | faithfulness | 0 | Medium. Another ban on a new H in one place |
| `initial_vowel` | markedness | 4 | High. One slot, output only |
| `keep` | faithfulness | 8 | High. Ordinary faithfulness, sometimes violated |
| `ocp` | markedness | 24 | High |
| `nonfinal` | markedness | 9 | High |
| `spread` | markedness | 76 | Highest. Nearly always violated, and still needed |

**`double` does two jobs.** It makes a one-mora H spread to the next mora, and it stops an H from being deleted. Two simple rewordings as markedness failed on KB15-3c and KB15-23b. The first was tried again with the second job added back:

| In place of `double` | Type | Fits the 96 forms |
|---|---|---|
| No one-mora H before a toneless mora of the same word | markedness | no |
| No H before a toneless mora of the same word | markedness | no |
| An input H must be heard on its own moras or on the next one | faithfulness | no |
| The first and the third together | one of each | **yes** |

**`quiet_start` is replaceable.** Three rewordings as markedness failed. This one, which is faithfulness, fits: *a new H may not start right before a word that begins with H*.

**The classical version** has 13 constraints: the ten others, the pair that replaces `double`, and the new `quiet_start`. One ranking fits all 96 forms, and all 13 are needed. `src/fsot` and a separate count built on `checker/graphs.py` agree on both points. The separate count lists every output graph up to 11 moras, and also for KB15-32a (12 moras). For the other eight longer forms it lists only graphs with at most two `keep` violations. The model in `models.py` has not been changed, and the new version has not been priced.

**What it teaches**

- **"Neither type" was a sign of bundling, not of a third type.** One constraint split into one of each. The other was replaced outright.
- **Six of the twelve are never violated by a winner.** Half of this grammar could be hard limits on candidates.
- **Four of the five faithfulness constraints say where a new H may not go.** `bounded`, `second_half`, `noun_end` and `late_start` all have this shape, and so does the new `quiet_start`. Bade's voicing pair has it too. This is now the commonest way our grammars depart from textbook faithfulness.

## Batch 3: Kinyarwanda

**Verdict: the least OT grammar as listed, and most of that was our wording.** Two of its thirteen constraints are neither type, and three add up distance. Both "neither" constraints can be made classical, and one of the three distance constraints can be made local, with no form lost. The other two distance constraints resisted what we tried.

Counts are over the 90 forms that `owned` gets right. Every listed constraint is needed: drop any one and no ranking fits. (For eleven of them this was computed in the reworded grammar below, before `reach_radical` was replaced.)

| Constraint | Type | Winner violates it | How OT |
|---|---|---|---|
| `one_each` | **neither** | 0 | Low as written. It is two constraints added together, see below |
| `not_initial` | markedness | 0 | High. One place, output only |
| `some_H` | faithfulness | 0 | Medium. It asks whether anything is left of the tone, not whether a piece was lost |
| `stay_in_stem` | markedness | 0 | Medium. One slot, but it has to know which morpheme an H came from |
| `not_rightward` | **neither** | 4 | Low as written, by a slip of wording. See below |
| `keep_H` | faithfulness | 23 | High. Ordinary faithfulness, often violated |
| `radical_on_feet` | markedness | 9 | Low. No template can state it, and it asks for both the start and the end of an H to fall on a foot. Splitting it has not been tried |
| `suffix_not_on_first_om` | markedness | 0 | Low. It names one morpheme's H and one position of another morpheme |
| `suffix_not_early` | markedness | 0 | Low. It counts to three |
| `to_om` | markedness | 55 | Low. It adds up distance |
| `reach_radical` | markedness | 10 | Low as written, because it adds up distance. It can be replaced, see below |
| `short` | markedness | 69 | Highest. One slot, no context, usually violated |
| `near` | faithfulness | 42 | Low. It adds up distance between input and output |

The three rival grammars each add one markedness constraint at the top, and with it get all 94 forms. No winner violates it, and two of the three need a marker that we made up.

**`one_each` splits exactly.** Its cost is a sum: extra Hs from one owner (markedness), plus Hs whose owner had none in the input (faithfulness).

**`not_rightward` charges a tone for staying put.** It charges every mora of an H after the first mora it had in the input, even when the H was that long to begin with. Skip the moras that already had the H and it is faithfulness. No entered input has an H longer than one mora, so no entered form can tell the two wordings apart.

**`reach_radical` need not measure distance.** Replacements tried, with everything else classical as above:

| In place of | Constraints tried | Result on the 90 forms |
|---|---|---|
| `reach_radical` | An object-marker mora must carry the radical's H (one slot) | **all fit** |
| `reach_radical` | A radical H may not stop before the radical (two slots) | no ranking gets 5H-3 or 6H-3 |
| `to_om` | Seven one- or two-slot constraints together, on where a stem H starts and which object markers are bare | no ranking gets 8s-3, F4-3, 23s-3 or 23l-3 |
| `near` | "No tone lost from a slot" and "no new tone on a slot" | no ranking gets 24-0, 24-1, 24-2 or 24-3 |
| `to_om` and `reach_radical` | The first three rows together | each form can win alone, but no ranking gets both 23l-3 and 24-3 |

**The reworded version** has 13 constraints, as many as the listed one: `one_each` becomes its faithfulness half, `not_rightward` skips old moras, and the one-slot constraint takes the place of `reach_radical`. The markedness half of `one_each` turns out not to be needed. One ranking fits the 90 forms. With the rule about three suffix moras on top, one ranking fits all 94, and each of the 13 is then needed. `src/fsot` finds both rankings, and a separate count built on `checker/graphs.py` picks the right winners with them. That count leaves out graphs that violate `one_each`; that none of those can win rests on `src/fsot` alone. The scripts are not in the repository, and `models.py` has not been changed.

**It is also cheaper to state.** Written in our templates, the three new constraints cost 79 bits and the three they replace cost 112. This counts the statements only. The match between these template statements and the scripts was checked by reading, not by computation.

**What it teaches**

- **Failing the two-type test was our doing again.** That is now all four we have examined: two bundles, one slip of wording and one bad choice. Uyghur `harmony` has not been examined.
- **"The obvious local version fails" is weak evidence.** The first local version of `reach_radical` lost two forms. The second loses none. It says something different, though: it asks object markers to carry the radical's H and does not ask the H to get anywhere. The two may part on inputs we have not entered.
- **What is left is a preference for the nearest place.** `to_om` and `near` both choose the closest slot that is still free. A local constraint can say that a place is bad, but not which of several bad places is least bad.
- **Six of the thirteen are never violated by a winner,** the same share as in Bemba.
- **Five constraints name both an H's owner and the morpheme it sits on or heads for:** `stay_in_stem`, `suffix_not_on_first_om`, `suffix_not_early`, `to_om` and `reach_radical`. The replacement for `reach_radical` does too. This is where the grammar is most tied to one language, and neither the type nor the window shows it.

## Batch 4: Itunyoso Triqui

**Verdict: classical constraints, on a stage that is not.** Six markedness constraints fight two faithfulness constraints, and seven of the eight look at one or two moras. What is unusual lies outside the constraints: inputs leave moras toneless and outputs may not, so the unchanged candidate is often missing.

All 20 forms are right, and every constraint is needed: drop any one and no ranking fits (recomputed with `checker/graphs.py`).

| Constraint | Type | Winner violates it | How OT |
|---|---|---|---|
| `realize` | faithfulness | 0 | Medium as written. It asks whether each input tone survives, but it searches a stretch of any length. Local once links are drawn, see below |
| `no_4_outside_foot` | markedness | 0 | High. A tone banned in a weak position |
| `spread_1` | markedness | 0 | Medium. Two moras, output only. It is a local stand-in for "align tone 1 to the left", and it names one tone |
| `no_rise` | markedness | 1 | High. It is violated when `realize` leaves no choice (10c) |
| `few` | markedness | 20 | High. Every winner violates it |
| `ident` | faithfulness | 5 | Highest |
| `default` | markedness | 18 | High. It penalizes starting any tone but 3 |
| `no_3` | markedness | 17 | High. It pulls against `default`: 3 is the tone to insert and also the tone to keep short. Letting ranking settle that is what OT is for |

No constraint has an "unless" clause, and none looks like two complaints joined.

**The missing candidate can be put back.** Let outputs have toneless moras too, and add one markedness constraint, "every mora has a tone". The unchanged candidate is then always there, all nine constraints are classical, one ranking fits the 20 forms, and each of the nine is needed.

**`realize` can be made local by drawing links.** Let each output tone be linked to the input tones it comes from. Then "no input tone is lost" can replace `realize`, and nothing else changes: one ranking fits the 20 forms and each of the eight is needed. Off the entered forms the two are different grammars. Under the listed ranking, on every input of up to four moras:

| In place of `realize` | Words of 2 moras (29) | 3 moras (169) | 4 moras (985) |
|---|---|---|---|
| No input tone is lost | same | same | 191 differ |
| Also: where an input tone started, no earlier tone lingers; and no unlinked tone sits where the input had a tone | same | same | 5 differ |

The five are inputs such as `. 3 3 1`, with two equal tones side by side before tone 1. `realize` gives 3 3 3 1. The linked version lets the two 3s merge and gives 3 1 1 1. No entered form decides.

**Two constraints are wider than their evidence.** `spread_1` lists all four tones before 1, and `no_rise` lists all six rises. The forms need only 3 before 1 and the rise 1 3. With the narrow versions, the linked grammar still fits, but it differs from the wide one on 180 of the 985 four-mora inputs. The wide versions are the natural guess and have not been tested.

**The inputs do hidden work.** Every entered output of three or four moras can be had from an input with tones on the last syllable only. Allow tones anywhere in the input, as OT asks (richness of the base), and the same grammar gives many more patterns:

| Shape | Outputs entered | From inputs toned only on the last syllable | From all inputs |
|---|---|---|---|
| `w s -` | 9 | 16 | 55 |
| `x w s -` | 4 | 18 | 202 |

If the language lacks those extra patterns, our grammar does not say so; our choice of inputs does. We have not checked the source for which patterns are missing, and 20 forms are too few to tell.

**What it teaches**

- **Locality depends on what is drawn.** The same demand has no window on a string of slots and a window of one tone when links are drawn. The links must then be paid for as part of the representation.
- **A restriction can hide in the inputs.** The type test, the window and the count of complaints all look at constraints, so none of them can see it.
- **No chain shifts.** Each winner fed back in as an input comes out unchanged.

The scripts are not in the repository, and `models.py` has not been changed. The linked version was enumerated by one program only.

## The undo test

The idea was that true faithfulness should never charge more when a change is taken back, while a markedness constraint that applies "only when new" might. **It does not separate them.**

One output lies between the input and another output if, at every slot, its label and whether an element starts there each match one of the two. The test asks whether such an output is ever charged more. Counted with `checker/graphs.py`:

| Grammar | Longest word | Never charged more | Sometimes charged more |
|---|---|---|---|
| Guarani | 4 | `keep_stressed`, `ident` | none |
| Bade `derived-link` | 3 | `no_H_on_voiced`, `no_L_on_voiceless`, `ident` | `anchor`, `edge`, `relink` |
| Tlingit | 3 | `stem`, `closed`, `suffix`, `ident` | none |
| Bemba | 4 | `bounded`, `second_half`, `noun_end`, `late_start`, `keep` | none |

The constraints we suspected all pass. The three that fail do so on words of two slots, and they are about where a tone starts, not about new violations. Passing covers only these lengths. For Bemba, no word had an initial-vowel mark, and the last-word and noun marks covered the whole word or were absent. A first version of the test put one slot back at a time and failed even `ident`, because a slot put back as "continues" joined the wrong tone. It was discarded.
