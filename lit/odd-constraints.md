# What makes a constraint odd?

Written 2026-12-23. This covers two of five questions: **form** (is the constraint built from small local pieces?) and **computation** (how much memory does checking it take?). Naming morphemes, phonetic substance and learnability are left for later, and appear here only where these sources raise them.

"Odd" is not a finding about language. It is a set of properties that people have used to rule constraints out, and this file asks which of them a program can measure.

## Short answer

1. The idea of formalising "possible constraint" is **known**. Eisner, Potts & Pullum, and Jardine & Heinz each did it. We should not claim it.
2. They agree on one exclusion: a constraint must not **add up distance** over an unbounded stretch. Most also want each mark to come from one small connected piece.
3. They do **not** support "it counts to three, so it is odd". Jardine needs pieces of up to six nodes. Only unbounded counting is excluded.
4. Our Kinyarwanda grammar uses the excluded kind. `to_om` and `reach_radical` add up distance. Swapping them for the obvious all-or-none versions takes the fit from 90 to 73 of 94 forms, and no reranking repairs it. This does not show that every local analysis fails.
5. Local constraints do not guarantee a simple grammar. Every constraint in our `unstressed-target` Guarani grammar fits in two slots, yet ranking them gives majority rule. So the oddness of a constraint and the complexity of the grammar are separate questions.

## What the sources say

"Read" and "part" mean the text was opened here. "Abstract" means only that.

| Source | What is a possible constraint | Can a program check it? | What it excludes | Seen |
|---|---|---|---|---|
| [Eisner 1997, LSA handout](https://www.cs.jhu.edu/~jason/papers/eisner.lsa97.handout.large.pdf) | Two families on a timeline of labelled brackets: "every α coincides with some β" and "no α coincides with any β", one mark per bad moment | Yes | Measuring distance, so gradient alignment (pp. 15–16). Lists as clearly bad: palindromes, five-syllable feet, membership in a word list, matching the output of a rule grammar (p. 1) | read |
| [Eisner 1997, ACL](https://aclanthology.org/P97-1040.pdf) | The same, as weighted automata with at most two states (p. 317) | Yes | Generalized Alignment is not finite-state (p. 318, proof omitted there) | read to the start of §4.2 |
| [Potts & Pullum 2002](https://web.stanford.edu/~cgpotts/papers/potts-pullum-phono.pdf), *Phonology* | Formulas of a modal logic evaluated at each node, so marks are counted per node | Yes | Alignment, which adds over an unbounded domain (p. 371). Output–output and sympathy constraints, which look at other forms (§7) | part |
| [Jardine 2016, draft](https://adamjardine.net/files/jardine16localtone.pdf), "The local nature of tone association patterns" | A ban on a **connected** piece of an autosegmental graph. The largest needed had six nodes, most four or five | Yes | Centring a tone, and ALIGN. The bans are inviolable and language-specific | part |
| [Jardine 2016, dissertation](https://adamjardine.net/files/jardine2016dissertation.pdf) | The same. Suggests a further limit to pieces without cycles (ch. 5) | Yes | ALIGN as counting over a domain (pp. 60–61) | part |
| [Jardine & Heinz, CLS 51](https://adamjardine.net/files/CLS51_JardineHeinz.pdf) | A "constraint definition language" (the term is de Lacy's) that contains only bans on pieces | Yes | Positive statements such as "if there is a nasal, there is a voiceless segment somewhere" | part |
| [Chandlee & Jardine 2019](https://aclanthology.org/Q19-1010.pdf), *TACL* | About maps, not constraints: local functions on graphs | Yes | Unbounded spreading is not local even on graphs, so graphs do not make everything local | part |
| McCarthy 2003, *Phonology* | Constraints are categorical, never gradient | – | Distance measured in marks | abstract |

Three points matter for us.

- **Local is relative to the representation.** In Jardine's dissertation (§6.3.2), one Japanese pattern is local only if the morpheme boundary is drawn on the tone tier. Adding structure can buy locality, so a claim of locality must say what is drawn. The same goes for our owner links.
- **Naming a kind of morpheme is not excluded by form.** Eisner's handout includes constraints on Stem, Affix and Plural. The case against naming *-aga* has to come from question 3, reference, not from these sources.
- **Natural is a separate axis.** Jardine & Heinz point out that a ban on voiced nasals is formally fine and still unnatural.

Not reached: Heinz 2018, Rogers et al. 2013, Jardine 2019, de Lacy 2011, Zoll 2003.

## Working definition

A profile, not one number, because the sources exclude things for different reasons. It was drafted before our constraints were scored.

| Property | Values, least odd first |
|---|---|
| **Window**: the fewest neighbouring slots k such that the cost is a sum over stretches of k slots, word edges included | 1, 2, 3, … / none, but finite-state / not finite-state |
| **Marking** | one mark per bad piece / marks add up distance |
| **Names** | nothing / a class of morphemes / one morpheme |
| **Looks at** | this input and output / other forms or candidates |

The window is computed on our slot code, not on the graph. "None" there can still be a small connected piece on a graph with more structure drawn, such as feet or input–output links. That second reading is by hand below.

### Does it sort known cases correctly?

| Constraint | Field's view | Profile | Agrees? |
|---|---|---|---|
| ONSET, OCP on neighbours | fine | window 2 | yes |
| NONFINALITY | fine | window 2 | yes |
| "A nasal needs a voiceless segment somewhere" | bad (Jardine & Heinz) | no window | yes |
| Gradient ALIGN | disputed; bad for Eisner, Potts & Pullum, Jardine, McCarthy | adds up distance | yes |
| Palindromes | bad (Eisner) | not finite-state (by hand) | yes |
| Match the output of a rule grammar | bad (Eisner) | looks at other forms (by hand) | yes |
| Two-syllable feet | questionable (Eisner) | window 2 | unclear |
| Five-syllable feet | bad (Eisner) | window 5 | **no**: only bigger, not different in kind |
| Membership in a word list | bad (Eisner) | window = longest word | **no**: needs the number of pieces too |
| "The word has an H" (culminativity, half of it) | commonly accepted | no window | **no**: accepted but scored odd |

So the profile is useful but not a verdict. It needs a cap on window size and a count of pieces, and neither has a principled value yet. Jardine's six nodes is an observed maximum, not a derived one.

## Our constraints

Computed for every constraint in `src/fsot/models.py`, counting one that appears in two analyses of a language once: 57 in all.

| Window | How many | Which |
|---|---|---|
| 1 | 30 | all the per-slot constraints |
| 2 | 15 | Bade `ocp`; Triqui `spread_1`, `no_rise`; Tsonga `ocp`, `spread`; Fuzhou `no_glottal_inside`, `tight_inside`; Bemba `cross_word`, `double`, `ocp`, `nonfinal`; Guarani `spread_from_vowel`, `spread_from_onset`; Tlingit `clash`; Kinyarwanda `not_initial` |
| 4 | 1 | Kinyarwanda `suffix_not_early` |
| none | 11 | Triqui `realize`; Bemba `bounded`; Kinyarwanda, nine of its 13 |

The eleven with no window are not equally odd. This column is judged by hand.

| Constraint | Why there is no window | On a graph |
|---|---|---|
| `suffix_not_on_first_om` | An object marker can be any length in our alphabet | Local. With morphemes of at most two moras the window is 3 (computed) |
| `one_each`, `keep_H` | They match an H with its owner anywhere in the word | Probably local if input and output elements are linked |
| `realize` | The same, for Triqui tones | Local with those links, on the 20 entered forms (2026-12-30). See `ot-audit.md`, batch 4 |
| `radical_on_feet` | It tracks odd and even moras from the word's start | Local if feet are drawn. We do not draw them |
| `some_H` | It asks whether anything exists | Not a ban on a piece |
| `bounded` | One constraint bundles several conditions | Should be split before it is judged |
| `not_rightward` | It compares positions at any distance | Not a small piece |
| `to_om`, `reach_radical`, `near` | **They add up distance** | Not local: gradient alignment and its input–output cousin |

Kinyarwanda is the outlier: 9 of its 13 constraints have no window, against 2 of 44 elsewhere. It was built to fit the forms, so this is a warning about our grammar, not a fact about the language.

### Can the distance-adding constraints be replaced?

`to_om` became "the first mora of the first object marker has no stem H". `reach_radical` became "a radical H stops before its radical". Both have window 2. Everything else stayed the same. Tested on all 94 forms with the independent checker.

| Version | Right with our ranking | Forms no ranking can get, beyond the four known misses |
|---|---|---|
| As it is | 90 of 94 | 0 |
| `reach_radical` all-or-none | 88 | 2 |
| `to_om` all-or-none | 75 | 15 |
| Both all-or-none | 73 | 17 |

**Later, 2026-12-29:** a different local constraint does replace `reach_radical` with no form lost: *an object-marker mora must carry the radical's H*. `to_om` still resists. See `ot-audit.md`, batch 3.

McCarthy's claim is that categorical constraints are enough. This tests one replacement for each constraint, not all of them, so it does not refute him. It does say where to look: `to_om` carries most of the load, and `8s-1` shows why. Its suffixal H is kept off the only object marker, so it lands on the very next mora. An all-or-none constraint is already violated there and cannot say "the nearest one left".

### The two candidates for the four missing forms

By hand.

| Candidate | Window | Names |
|---|---|---|
| A radical H covers one mora before *-aga* | none if other suffixes can come between | **one morpheme** |
| A radical H covers one mora before three or more suffix moras | bounded if the radical is bounded | a class (suffixes) |

An earlier note scored the second as odd because it counts to three. That was wrong by these sources. It is the less odd of the two, though it still has no independent support.

## How far to trust the numbers

- The window is worked out from each constraint's own machine, over its whole alphabet and all word lengths. It is a computation, not a proof that has been checked by a fresh reader.
- A second method compared whole-word costs directly. For every window above 1, it found words showing that a smaller window fails. Random search found no counterexample to the claimed window. For "none", it found failures with seven slots in between, which rules out windows up to 8 only.
- That second method uses the same constraint definitions, so it tests the window calculation, not the constraints.
- The scripts are not in the repository yet.

## Is any of this new?

Two searches, snippets only, so this is weak evidence. Nothing found gives:

- a graded profile for **violable, counting** constraints, faithfulness included, on graphs with owner links, computed by a program; or
- a link from that profile to when the **optimisation** stays finite-state.

The second is the better question for this project. C-005 already gives a sufficient condition (bounded carry-over), and Guarani shows that local pieces alone are not enough under strict ranking. A row in `novelty.md` and a proper search come before any claim.

## Next

1. Look for a local replacement for `to_om`. This tests the definition on something that matters: if one exists, the exclusion costs nothing here.
2. Split `bounded` and draw feet for `radical_on_feet`, then score again.
3. Read for question 3, reference, before deciding anything about *-aga*: Inkelas & Zoll 2007, Pater, Sande 2020, Zoll 2003.
