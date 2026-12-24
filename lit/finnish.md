# Does a tier explain Finnish harmony more cheaply?

Written 2026-12-23. Applies the principle in `economy.md` to the 44,040 words of Goldsmith & Riggle (2012). These are measurements on one list, not theorems.

## Conclusions

1. **Yes, against having no tier.** One tier with *ä ö y* against *a o u*, and one weight against disagreement, saves 22,258 bits and costs 60.
2. **It is also cheaper than Goldsmith and Riggle's best model**, by 7,489 bits with 36 weights and by 3,484 with one. Part of that is better fitting, and leaving *i, e* off the tier was already Baker's (2009) idea.
3. **Barely, against states.** The tier is a derived stratum, so a 3-state machine makes the same predictions. Written as a bare table it costs 89 bits more, which is 0.4% of the gain and depends on the code.
4. **Sharing the tier's labels saves little too:** 89 bits over three private copies. What pays is letting all six vowels see each other. Three tiers that each see one pair (*a/ä*, *o/ö*, *u/y*) save only 9,167.
5. So the principle says which segments belong on the tier, and that exceptions should not be listed. It does **not** show that Finnish needs tiers rather than states.

## Set-up

Every model is the bigram model of the paper, with extra weights for a segment that follows a non-adjacent tier vowel. Adjacent vowels are left to the bigram, as in the paper. Probabilities are renormalised after every segment. A weight costs 16 bits, the paper's price. The labels front, back or off for 28 symbols cost 44 bits.

## Prices

| Added to the bigram | Weights | Gain | Price | Net |
|---|---|---|---|---|
| All 8 vowels on the tier, a weight per pair | 64 | 22,527 | 1,068 | 21,458 |
| *i, e* off the tier, a weight per pair | 36 | 26,823 | 620 | **26,203** |
| Same tier, a weight per class and vowel | 12 | 26,250 | 236 | 26,013 |
| Same tier, one weight | 1 | 22,258 | 60 | 22,198 |
| Same tier, no violations allowed, 4,411 words flagged as exceptions | 0 | 32,500 | 20,721 | 11,779 |

Totals to set beside the paper, adding 12,544 bits for the bigram's own parameters:

| Model | Total bits |
|---|---|
| Bigram | 1,792,805 |
| Goldsmith & Riggle's best, as published | 1,774,091 |
| 8 vowels, fitted here | 1,771,346 |
| One weight | 1,770,607 |
| *i, e* off, a weight per pair | 1,766,602 |

Of the 7,489 bits gained on their best model, 2,745 come from fitting and renormalising, and 4,744 from taking *i, e* off the tier.

**Where the choice flips.** The 36 weights beat the 12 only while a weight costs less than 24 bits, or, if gains grow in proportion to the list, only above about 30,000 words. The 12 beat the single weight up to 363 bits a weight.

## Attempts to break it

- **Other tiers.** Of all 3,025 ways to put two or more of the 8 vowels on a tier in two classes, the textbook one is best. The next best saves 20,642.
- **Any letter.** Relabelling one segment helps only slightly, by 100 bits at most, for *g, f, b, w, c, x* as back. Those are loanword letters. Larger changes that involve consonants were not searched.
- **Is it local after all?** Seeing the tier vowel only up to 2 segments back, as a trigram does, gives 10,719, under half the gain. It takes about 8 segments to get all of it.
- **Shuffling** the six vowels over the list leaves 201 to 247 bits, about 1% of the gain.
- **Held out.** Trained on half the words, the one-weight model saves 0.50 to 0.53 bits a word on the other half, and the 36-weight model 0.59 to 0.63, even when words that share their first four letters are kept on one side.
- **Arithmetic.** A separate segment-by-segment sum gives the same one-weight gain, 22,258.050.

## Other uses of the tier

- After only *i* or *e*, a back vowel is less likely: 861 bits for one weight, plus the cost of marking *i, e*. This is the known front default.
- Letting *i*, *r*, *e* or the word end depend on the tier class saves 567 to 766 bits each. These may reflect vocabulary, not grammar.

These are small beside harmony, but far above their price. They are the reuse that `economy.md` asks for, although states could be reused in the same way.

## How far to trust this

- Compounds are not marked, and harmony restarts inside them. Of the 4,411 words that break harmony, 37% split into two listed words, against 13% of the others. A boundary label, a *lexical* stratum, is the obvious next thing to price.
- The paper's Boltzmann figure was **not** reproduced: 1,764,699 here against 1,760,523, with Z = 1.0091 against 1.0177. The cause is unknown. Comparisons above use their published figure. Unigram and bigram costs match to within 6 bits.
- The bigram weights were not refitted alongside the tier weights, so gains are lower bounds for each model.
- The tier model and the state table are priced by hand-chosen codes. Trust gaps of thousands of bits, not of tens.

Data and source: `economy/finnish/README.md`. Script: `python3 -I lit/economy/finnish.py`, about 15 seconds, not in CI.
