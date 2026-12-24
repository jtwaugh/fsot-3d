# Pricing the Tsua depression exceptions

Written 2026-12-23. Runs the brief in `tsua-prompt.md`. The data are in `economy/tsua.toml` and the script is `economy/tsua.py`. No theorem and no card.

**Question.** In Tsua a root-initial H is lowered after voiced and aspirated obstruents and /h/. About a fifth of the roots do not do this. What is the cheapest way for a learner to store that?

## Short answer

- **Tone against a flag: a tie.** Both store the same choice for each root. They differ only in how the rule is written, by 20 bits in one code and 1 in the other.
- **An underlying nasal loses,** by 30 bits in one code and 12 in the other, even in its best case. It stores the same choice as the flag and needs an extra rule to remove the nasal.
- **11 of the 41 exceptions are predictable.** They are the HH roots, and no HH root is ever lowered. The other 30 are not predicted by onset class or melody.
- **Not enough data to say whether the other 30 follow from the rest of the root.** That needs the root list, which is unpublished.

In the brief's terms this is outcome 2 for the kind of mark, a little of outcome 3, and outcome 4 for the question the brief called the interesting one. The run stopped after step 3, as the brief asks when there is no root list.

## Prices

In bits, from the 2015 counts (41 of 212). Code A writes rules as strings of symbols. Code B writes them as feature matrices, and marks as pointers or as one bit per root, whichever is shorter; here one bit per root always is. Each root's melody is stored in every analysis and is left out.

| Analysis | Rules, A | Marks, A | Total, A | Rules, B | Marks, B | Total, B |
|---|---|---|---|---|---|---|
| List | 0 | 141.5 | 141.5 | 0 | 212 | 212 |
| Flag | 95 | 141.5 | 236.5 | 32 | 212 | 244 |
| Tone, on the lowered roots | 75 | 141.5 | 216.5 | 31 | 212 | 243 |
| Tone, on the exceptions | 120 | 141.5 | 261.5 | 40 | 212 | 252 |
| Nasal, best case | 125 | 141.5 | 266.5 | 44 | 212 | 256 |
| Nasal, with lost ones marked | 130 | 141.5 | 271.5 | 48 | 212 | 260 |
| Nasal, a kind of its own | 140 | 141.5 | 281.5 | 49 | 212 | 261 |

- **The order is the same in both codes, but only the marks are measured.** The rule lengths follow from how I wrote each rule.
- **List is a lower bound, not the winner.** With no rule, every H root *without* a depressor must also be stored as "not lowered". No count of those was found. In code A, List costs more than Flag once there are 51 of them. The dissertation's appendix, a sample of cognates, prints 29.
- **Tone on the lowered roots** stores them as LHM and LHL. It has no lowering rule, but needs a ban saying LH- occurs only after depressors, which is about as long. I did not charge it for allowing three tones on two moras, so its lead in code A is flattered.
- **Best case for the nasal** supposes that which nasals are lost comes free. This row was added after the first run; the codes were not changed.

The brief's own figures, from the 2014 counts, reproduce exactly: 94.4 / 101.2, 21.2 / 27.6, 10.0 / 13.9, 125.5 / 142.7 and 147.0 / 154.7.

## Why the nasal loses

The argument does not need the totals. Choosing "nasal" or "voiced" for each root is the same yes-or-no choice as the flag. The nasal analysis then needs a rule that removes the nasal, where the flag needs only "unless marked". So the nasal loses in any code where that rule is longer than those two words. A condition saying which nasals are lost would make the rule longer still.

This also covers what the brief hoped to settle by looking for such a condition. The printed forms cannot settle it:

- Tsua keeps some nasal clicks before H: ŋǁáḿ 'to scrape', ŋǁúm̄ 'nighthawk', ŋǁáù 'to spray liquid', ŋǁaa 'horn'. Eight lateral exceptions have nasal cognates.
- No single property (melody, first vowel, second sound, last sound, shape) separates the two groups. Four pairs of properties do.
- Those pairs mean nothing. If the same 12 forms are split at random, 255 of the 495 splits also have a separating pair.

The prices favour the nasal in one more way. Eight exceptions follow aspirates or /h/. They would need nasal aspirates that Tsua does not have, or a second device, and neither was charged.

## What is predictable

| Unlowered, of all where lowering is expected | HH | HM | HL |
|---|---|---|---|
| Voiced | 8 of 8 | 13 of 59 | 12 of 45 |
| Aspirated | 1 of 1 | 3 of 59 | 0 of 28 |
| /h/ | 2 of 2 | 1 of 5 | 1 of 5 |

- **"No lowering in HH" saves 7.6 bits** in code A after paying for itself. None of 10,000 shuffles within the onset classes saved as much; the best saved 3.9. The exact chance, over every possible placement, is 2 in 10 million.
- **This is partly built into the counting.** Mathes's own rule (his 42) lowers H only before M or L, so HH roots are exceptions only in his table. If lowered HH roots exist but are heard as something else, they are missing from the count. He raises the possibility that they merged with MH.
- **With HH left out, no rule from onset class and melody pays for itself.** HM and HL have similar rates, 17 of 123 and 13 of 78.
- **The onset class helps without deciding.** Separate rates for the three classes save 12.6 bits over one rate. Every analysis gains this equally.

**Killed: a rule from the segments alone.** ɡóō 'to be silent' is not lowered and ɡoo 'aardvark' is, with the same segments. They differ in melody (HM against DH-L).

**Killed on the printed forms: any exact rule from one or two of** onset, melody, first vowel, second sound, last sound and shape. This is exhaustive over those pairs for 21 exceptions and 15 lowered roots, all after voiced obstruents. A rule from three or more properties, or one with a few exceptions, is not ruled out.

## What was read

| Source | Seen |
|---|---|
| [Mathes 2014](https://www.isca-archive.org/tal_2014/mathes14_tal.pdf) | pp. 2–4, from page images. Every form in the brief matches |
| [Mathes 2015](https://ling.auf.net/lingbuzz/002725), dissertation | Tables 22–28 and nearby pages from page images; the rest searched as text, not read through |
| Mathes & Chebanne 2018 | Text read by a subagent; no root list or counts |
| Mathes & Chebanne 2013, *Tsua Lexicon* | **Not seen.** Unpublished manuscript; this is the root list |
| Chebanne & Collins, *Kua Lexicon* | Not seen. Unpublished manuscript |
| Nakagawa 2006 | Not looked for; the cognates came from Mathes |

**The two counts differ.** 2014 has 14 /h/ roots and 214 in all; 2015 has 12 and 212. The 2015 figures are used because they add up (41 unlowered and 171 lowered). Melody labels are those of 2015.

**Mathes reaches the same tie.** Section 5.5.3 compares a rule with marked exceptions against no rule and extra contours, and says the data "cannot conclusively distinguish" them.

## How far to trust this

- **The codes are mine.** They were fixed before any total was run, but another way of writing the rules would move the rule columns by tens of bits. Only the shared marks and the extra nasal rule are safe.
- **The sums were checked a second way:** binomials against log-gamma, main totals by a separate short script, and the shuffles against an exact count. The script gives the same output from a clean copy of the last commit with the two new files added.
- **The printed forms are examples chosen by the author.** No rate comes from them.
- **Nothing here alternates.** Every underlying form is inferred, so this is not evidence under SPEC 7.

## What would settle it

The *Tsua Lexicon* manuscript, or any list of the 212 roots with onset, vowels, melody and word class. The search and the shuffle test could then be extended to segments and word class.
