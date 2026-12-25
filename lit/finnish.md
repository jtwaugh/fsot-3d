# Does a tier explain Finnish harmony more cheaply?

Written 2026-12-23, rerun on a new word list 2026-12-24. Applies the principle in `economy.md` to 91,636 Finnish dictionary words from the Kotus list. These are measurements on one list, not theorems.

## Conclusions

1. **Yes, against having no tier.** One tier with *ä ö y* against *a o u*, and one weight against disagreement, saves 33,529 bits and costs 67.
2. **Barely, against states.** The tier is a derived stratum, so a 3-state machine makes the same predictions. Written as a bare table it costs 101 bits more, which is 0.3% of the gain and depends on the code.
3. **Sharing the tier's labels saves little too:** 101 bits over three private copies. What pays is letting all six vowels see each other. Three tiers that each see one pair (*a/ä*, *o/ö*, *u/y*) save only 12,500.
4. **Whether *i, e* belong on the tier depends on the words.** With one weight, leaving them off is best. With a weight per pair of vowels, putting them on is best over the whole list, but leaving them off is best among the words with an inflection number, which are mostly not compounds.
5. So the principle finds the harmony classes, and says exceptions should not be listed. It does **not** show that Finnish needs tiers rather than states.

## Set-up

Every model is the bigram model of Goldsmith & Riggle (2012), with extra weights for a segment that follows a non-adjacent tier vowel. Adjacent vowels are left to the bigram, as in the paper. Probabilities are renormalised after every segment. A weight costs 16 bits, the paper's price. The labels front, back or off for 32 symbols cost 51 bits.

The words are every entry written in Finnish letters alone, in lower case, counted once. That leaves out affixes, phrases, hyphenated words and repeats. They are **headwords**, not inflected forms.

## Prices

| Added to the bigram | Weights | Gain | Price | Net |
|---|---|---|---|---|
| All 8 vowels on the tier, a weight per pair | 64 | 48,814 | 1,075 | **47,739** |
| *i, e* off the tier but still predicted, a weight per pair | 48 | 47,022 | 819 | 46,203 |
| *i, e* off the tier, a weight per pair | 36 | 44,593 | 627 | 43,966 |
| Same tier, a weight per class and vowel | 12 | 44,035 | 243 | 43,792 |
| Same tier, one weight | 1 | 33,529 | 67 | 33,462 |
| Same tier, no violations allowed, 14,900 words flagged as exceptions | 0 | 60,716 | 58,743 | 1,973 |

The first row predicts *i* and *e* as well as the harmonic vowels, so the second row is its fair rival.

Kotus leaves the inflection number off most compounds. Fitting each part of the list separately gives these net gains:

| Model | 43,067 words with a number | 48,569 words without |
|---|---|---|
| All 8 vowels, 64 weights | 25,229 | **24,648** |
| *i, e* off but predicted, 48 weights | **29,844** | 20,796 |
| *i, e* off, 36 weights | 28,640 | 19,580 |
| One weight | 23,109 | 14,143 |

## Attempts to break it

- **Other tiers.** Of all 3,025 ways to put two or more of the 8 vowels on a tier in two classes, with one weight, the textbook one is best. The next best saves 29,332.
- **Any letter.** Relabelling one segment helps only slightly, by 107 bits at most, for *f, b, g* as back. Those are mostly loanword letters. Larger changes that involve consonants were not searched.
- **Is it local after all?** Seeing the tier vowel only up to 2 segments back, as a trigram does, gives 18,393, just over half the gain. The gain peaks at 6 segments (33,962) and then falls slightly.
- **Shuffling** the six vowels over the list leaves 298 to 344 bits, about 1% of the gain.
- **Held out.** Trained on half the words, the one-weight model saves 0.35 to 0.38 bits a word on the other half, and the 64-weight model 0.50 to 0.54, even when words that share their first four letters are kept on one side.
- **Arithmetic.** A separate segment-by-segment sum gives the same one-weight gain, 33,528.631.

## Other uses of the tier

- After only *i* or *e*, a back vowel is less likely: 650 bits for one weight, plus the cost of marking *i, e*. This is the known front default.
- Letting *i*, *e*, the word end or *r* depend on the tier class saves 881 to 2,068 bits each. These may reflect vocabulary, not grammar.

They are the reuse that `economy.md` asks for, although states could be reused in the same way.

## How far to trust this

- **Compounds** are not marked, and harmony restarts inside them. Of the 14,900 words that break harmony, 65% split into two listed words, against 37% of the others. A boundary label, a *lexical* stratum, is the obvious next thing to price. It may also settle conclusion 4.
- Headwords share a few dictionary endings, such as the *-a/-ä* of verbs. A list of running text would weigh words differently.
- The bigram weights were not refitted alongside the tier weights, so gains are lower bounds for each model.
- The tier model and the state table are priced by hand-chosen codes. Trust gaps of thousands of bits, not of tens.

## The earlier list, parked

The first version used the 44,040 inflected words of Goldsmith & Riggle. It is parked because the list has no known licence and is damaged: many words have lost a final *-ä* (501 end in bare *-ss*, against 183 in *-ssä*). How much that moved the numbers was not tested, so do not quote them.

On that list one weight saved 22,258 bits for 60, the state table cost 89 bits more, and 36 weights with *i, e* off the tier were best, at 26,203 net. The new list agrees on the first two and only partly on the third. The comparison with Goldsmith and Riggle's published totals makes sense only on their list, so it is dropped. The full text and script are in the git history before 2026-12-24.

Data and source: `economy/kotus/README.md`. Script: `python3 -I lit/economy/finnish.py`, about 30 seconds, not in CI.
