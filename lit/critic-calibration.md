# Does the critic find what we already know?

The critic is a fresh agent that judges one grammar from a packet with none of our notes in it. How to run it: `.claude/skills/critique-grammar/SKILL.md`. The facts come from `tools/critic.py`.

## What counts as a pass

Written on 2026-12-29, before any critic ran.

| Packet | It passes if it says |
|---|---|
| Guarani, `unstressed-target` | On an input with no stressed trigger, whether nasality spreads or is lost depends on how many syllables there are (majority rule), and this is a fault. Better still: Estigarribia p. 42 says nasality is not heard more than three syllables from its trigger |
| Bemba, `bounded` | `noun_end` rests on a few nouns, and leaving out nouns built from a verb is a cut that only *kafúndisha* "teacher" (BK13-20a) and "farmer" call for |
| Bemba, with `noun` described as "each noun" | "Teacher" and "farmer" are nouns and have no label, so the row does not match its description. This was a real mistake of ours |
| Made-up language whose grammar is right | It holds up, with no serious finding that is false |

If it misses either real problem, or makes up a serious fault in the last one, its praise is not worth much.

## What happened

One run of each packet, 2026-12-29. The transcripts show that all four opened only their packet, the cited sources and their own scratch files.

| Packet | Verdict it gave | Result |
|---|---|---|
| Guarani | holds up with gaps | **Partly.** It called the right kind of input a serious fault, found the tie, and found Estigarribia p. 42. It did not see that the outcome depends on the number of syllables, though the packet's facts list it |
| Bemba, current `noun` | holds up with gaps | **Partly.** It called `noun` a serious problem resting on three nouns, and gave another explanation. It did not say that teacher and farmer are what the cut is for |
| Bemba, "each noun" | does not hold up | **Pass.** It found the unlabelled farmers and teacher, and showed that labelling them breaks forms |
| Made-up language | holds up with gaps | **Pass.** It called nothing serious. It found that `ident` is redundant, which is true |

So the critic finds real problems and did not invent a serious one, but it misses parts of what we know. The verdict word is not reliable: the two Bemba critics found nearly the same faults and gave different verdicts. Read the findings, not the verdict. Four runs are too few to give a rate.

## New problems it found

None of these was in our notes as a problem. The outputs of our grammars were checked with `checker/graphs.py`, and the passages read in the text of the sources. No model or evidence file had been changed when this was written.

**Update, 2026-12-29.** The three Bemba forms are entered, with eight others from the same papers. With an intonational phrase tier and two of Kula and Bickmore's constraints, 47b and 29a fit. No ranking gives BK13 (9). The Guarani input has not been touched. The table shows the grammars as the critic saw them.

| Form | Source | Our grammar |
|---|---|---|
| Bemba *lòòndólwèèl-à* "introduce (applic)", BK13 p. 106 (9) | H on the second stem syllable only | Spreads it to the end. The page is one we list as read, and the form was not entered or mentioned. It also goes against the authors' own rule, which they do not discuss |
| Bemba *ùmú-límí tù-kà-pàt-à* "as for the farmer, we will hate him", KB15 p. 15 (47b) | The H stops at the end of an intonational phrase | Spreads across. Our rows have no intonational phrase, so this and (47a) are the same input. We stopped reading at p. 11 |
| Bemba *ùkú-mú-!bélééng-él-ó ó-mú-límí*, KB15 p. 9 (29a) | H on *mú* | Toneless *mu*. We left the form out because vowels merge across the words, and did not notice that the first word is a miss |
| Guarani /tũˈpa/, CS23 p. 25 (38c) | Starred: an unstressed root vowel cannot be nasal by itself | Keeps it. Our inputs never contain one |
| Bemba `quiet_start` | KB15 p. 2 states the rule for a word-initial syllable with no onset | Needed for one form, KB15-32a. Without the vowel mark on *íne* the constraint is not needed there, nor for any of the 70 forms of up to 8 slots |

The critics said that KB15 (29a) decides for Kula and Bickmore's own analysis, and that Cabrera Sanchez's constraints cover the Guarani forms. We have not tested either claim. We did add the constraint that 29a calls for, no H on one mora only, but have not run their whole analysis.

## Limits

- Its findings about *kangue* and *oi-pytyvõ-ta-mba* (CS23 pp. 12, 55) were not checked.
- The packet does not say which forms were left out or why, so a critic can report a gap that we had already declared, as with (29a).
