# Prompt: what does the literature say an exception should cost?

Written 2026-12-30. Not run yet. Paste everything below the line into a new session in this repository. The reasons behind it are in `lit/language-log.md` (round 1) and `lit/leftovers.md` ("Uyghur").

---

Work in the `fsot` repository. Read `CLAUDE.md`, `STATUS.md`, `lit/score.md`, round 1 of `lit/language-log.md` and the "Uyghur" section of `lit/leftovers.md` first. This is a literature review. Change no code, no price and no model.

## The question

We score a grammar in bits: the cost of stating its constraints and labels, plus the cost of the forms it gets wrong. On small data this favours giving up. **What does published work say the exchange rate between a rule and an exception should be, where does each answer get its rate from, and does anyone treat the case where the data are a linguist's printed examples and not a corpus?**

"Nobody settles it" is a real answer, if you can say who tried and what each one assumed.

## The case that raised it

Uyghur backness harmony, 69 forms on 62 roots, from one paper's examples (`evidence/uyghur/forms.toml`).

| Grammar | Constraints and labels, bits | Forms missed | Bits for the misses | Total |
|---|---|---|---|---|
| No harmony at all | 57 | 33 | 130 | 187 |
| Harmony over what is heard | 82 | 20 | 108 | 190 |
| `input-trigger`, as listed | 203 | 10 | 65 | 267 |
| One label on 13 roots and three more constraints | about 337 | 0 | 6 | 343 |

- A constraint costs 20 to 28 bits and a missed form 4 to 6.5, because a suffix vowel is a choice between two. So harmony saves 22 bits for a price of 25, and the grammar with no harmony is the shortest.
- `lit/score.md` already says that no grammar here beats a plain list of the forms, in any language. So far we have compared grammars only with shuffled data or with a real rival.
- **A proposal made in conversation:** charge each missed form as much as one constraint. From the same parts the four totals become roughly 717, 482, 403 and 337, so the grammar that marks 13 roots wins. Any label that fixes two forms then pays. Bemba `noun_end` is the warning: it rested on three nouns and then met a counterexample (KB15-26a).
- Charging a miss k times is the same as saying each form stands for k forms. That is true of a harmony example and false of one odd root.

## What to find out

1. **The rate.** Who derives how many exceptions a rule may carry, or what an exception costs next to a rule, and from what: the coding, a prior, processing time, a confidence limit? Give each formula.
2. **Small samples.** Is it stated in print that description-length or Bayesian scoring picks the empty grammar when data are few? What do people do about it: a minimum amount of data, a rate per form, a break-even point, held-out forms, coding each form before it is read?
3. **What a datum stands for.** Types against tokens. Examples chosen by a teacher against examples sampled. Has anyone scored a grammar on the examples printed in a grammar or a paper, and how did they weight them?
4. **Exceptions that follow a rate.** The Hungarian neutral-vowel stems and the Uyghur ones. Do these accounts keep a rule, a list, or a proportion, and how is a mark on a word paid for?
5. **Is the proposal above in print,** under any name? What is the nearest thing?
6. **For every formula you find, apply it to the table above** and to the Uyghur counts below. This is a comparison only.

Uyghur counts for question 6: 62 roots, of which 8 go against harmony (5 take a front suffix with only *i* and *e*, and in 3 a uvular wins over a front vowel). Of the 19 roots with only *i* and *e*, 14 take back suffixes and 5 front.

## Leads, all from memory and none checked

Treat each as a claim to test, not as the answer. Say which held, which did not, and what is missing from the list. Look hardest for work that disagrees with these.

| Lead | What it is said to say |
|---|---|
| Rasin & Katzir 2016, "On evaluation metrics in Optimality Theory" | Grammar length plus data length; little data favours the short grammar. Our source for the score |
| Rasin, Berger, Lan & Katzir, on learning phonology by description length | How much data a generalisation needs before it pays |
| Chomsky & Halle 1968; Lakoff 1970 | An exception costs a feature on its lexical entry; minor rules |
| Yang 2005, 2016, the Tolerance Principle | A rule over N items survives at most N / ln N exceptions, counted in types |
| Albright & Hayes 2003 | A rule's reliability is discounted by a lower confidence limit, so few supporting forms count for less |
| Hayes & Londe 2006; Hayes, Zuraw, Siptár & Londe 2009 | Hungarian speakers match the rate in the lexicon |
| Pater 2010; Becker 2009; Becker, Ketrez & Nevins 2011; Zuraw 2000 | Constraints indexed to marked words; which lexical trends are learned |
| Mayer 2021 (UCLA dissertation), chapter 4; Mayer, Major & Yakup 2022 | Corpus counts and experiments on the Uyghur roots |
| Hayes & Wilson 2008; Wilson 2006 | In MaxEnt the rate is a prior set by hand |
| Bybee 1995; Goldwater, Griffiths & Johnson 2006 | Productivity follows types; a model that slides between types and tokens |
| Shafto, Goodman & Griffiths 2014; Tenenbaum & Griffiths 2001 | An example chosen by a teacher licenses more than a sampled one |
| Goldsmith 2001; O'Donnell 2015; Perfors, Tenenbaum & Regier 2011 | Store or compute, in description length and in Bayesian terms |

By our own back-of-envelope use of Yang's formula, harmony tolerates 15 exceptions and has 8, and "back is the default" tolerates 6 and has 5. Check the formula and the arithmetic.

## Rules

- **Mark every source** as *read* (give pages), *summary* (say whose) or *not opened*, as `lit/architecture.md` does. A claim about a paper needs a page or a section.
- **"Not found" needs the search:** the queries, where they were run, and the date. A search that came back thin settles nothing.
- If a site refuses, do not work around it. Say so and list the file for the user.
- Do not quote more than a sentence from any source.
- Do not decide what the price should be. Say what each option would do to the numbers, and what it assumes.
- Do not call anything of ours new. Put the closest published result beside it.
- Do not commit unless asked.

## What to write

`lit/exception-price.md`, for a reader who has not seen this prompt:

1. The answer to the question, in a paragraph, then one section for each of the six questions.
2. A table of formulas: source, the rate it gives, what it counts (bits, types, tokens), what it assumes, and what it says about the Uyghur numbers.
3. The leads: which held, which were wrong, and what was added.
4. Three moves we are considering, each with its closest published relative: report a break-even point in place of a verdict; a threshold on types such as Yang's; weight each form by the number of words it stands for.
5. A table of sources with their reading status.

Then add a row for the note to `MAP.md`, put the sources you did not open under "Still to read" in `lit/novelty.md`, and run `python3 tools/test.py Map`. Stop there and report.
