# Language log

How each new language was chosen, and what came of it. One entry per round of the loop (`.claude/skills/next-language/SKILL.md`), oldest first. Entries are added to, never rewritten, and dropped languages stay. The choice is committed before any form is entered, so the git history shows what was expected beforehand.

The twelve sets entered before 2026-12-29 have no entry. Bits are explained in `score.md`.

## Round 1: Uyghur (`uyghur`)

Status: done

### Choice

Written 2026-12-29, before any form was entered.

**Why Uyghur.** Suffix vowels agree with the root in frontness or backness, across vowels that take no part. None of the sets so far has vowel harmony, a process that skips over neutral segments, or a Turkic language. Two published accounts compete: a hidden back vowel, and a mark on each odd root. The source also prints roots that break the pattern, as SPEC 7 requires.

**Candidates weighed.** Only those in SPEC 7. No search for new ones was made in this round.

| Candidate | Why not now |
|---|---|
| San Martín Peras Mixtec | Partly entered already, so it would not test the whole loop. Needs mora loss, which section 6 cannot represent |
| siSwati, Digo | Lee gives a few forms of each, and the process, spreading stopped by a depressor, is Tsonga's. A good later test of whether Tsonga's constraints carry over |
| Ngizim | No forms seen |
| Quiaviní Zapotec | Source not opened |
| Taiwanese, Xiamen | Already entered; no form where the process fails |
| Cua | The two-page abstract has one table, and the dissertation's text could not be read. The best choice if that file turns up |
| Jalapa Mazatec, Kinyarwanda consonants | Controls: nothing is expected to interact |

**Already seen.** Section 2 examples quoted in `uyghur-prompt.md` (about 20 words), and the headings of [Mayer, McCollum & Eziz](https://sites.socsci.uci.edu/~cjmayer/papers/cmayer_amccollum_geziz_issues_uyghur_phonology_revised.pdf). So the expectations below are not blind to the main pattern.

**Expected.**

1. A few general constraints get every root with a front or back vowel, except the few where a uvular wins over the vowel.
2. Roots with only neutral vowels cannot all be right. Some with the same tiers take front suffixes and some back, so no ranking fits them without a new label.
3. A label for the odd roots will not pay for itself on this few forms.
4. The grammar still saves bits over the best shuffle, but under 1 bit a form, since each suffix is a choice between two.

**This would count against the choice:** fewer than 25 usable forms, or a grammar no better than shuffled outputs.

### Source

Written 2026-12-29, before any model.

**Read.** Mayer, McCollum & Eziz, sections 2, 5.1 and 5.2 (pages 2–9 and 18–20 of the PDF). These are the sections on backness harmony and on how vowel raising affects it. Sections 3 and 4, on rounding and raising, were left.

**Entered.** 80 forms in `evidence/uyghur/forms.toml`, 69 of them usable: every suffixed word printed as an example in those pages, the misfits included. The syllables, and which consonants count as fixed, are our coding. The file's header lists each decision.

**Left out, with reasons in the file.** 11 forms. Six are printed with two outputs, and the format holds one. Five show harmony only in a consonant, and one tier is compared. The six variable forms are where the source is least sure of the pattern, so leaving them out makes the data look tidier than it is.

**Noticed while entering.**

- Raised vowels were not in the expectations. A low vowel that surfaces as *i* or *e* still decides the suffix in most of the printed words. A constraint that sees only the output should fail there.
- Two suffixes end in a front vowel whatever the root (*-diki-gæ*, *-niŋki-gæ*). The source treats them as suffixes that impose their own value.
- *iz* 'trace' takes a back suffix as a noun and a front one in its verb, so a label on roots would have to split it.

### Result

Written 2026-12-29. Two grammars, alike in five of six constraints (`src/fsot/models.py`). In `input-trigger` a suffix agrees with the vowel the word has underlyingly, in `output-trigger` with the vowel that is heard.

| Grammar | Forms right | Saves over the best shuffle | Total |
|---|---|---|---|
| `input-trigger` | 59 of 69 | 1.8 bits a form | 267 |
| `output-trigger` | 55 of 69 | 1.3 bits a form | 265 |

- **The two are level.** `input-trigger` gets the four forms where a raised vowel still decides the suffix (18b, 19a, 37f, 37h). Stating harmony over the input costs as much as those forms save.
- **Ten forms are missed by both.** 6a–c, 7b (page 7) and 38d have only *i* and *e* and take a front suffix. In 11a–c a uvular wins over a front vowel. 15c and 15e have the front suffixes. No ranking of these constraints gets 38d.
- **Neither grammar is the shortest.** Leaving out constraints and the label for raised vowels gives shorter ones:

| Grammar | Missed | Total |
|---|---|---|
| Open vowels are back, no harmony at all | 33 | 187 |
| The same, with harmony over what is heard | 20 | 190 |
| All of `output-trigger` except raising | 16 | 200 |
| `output-trigger` as listed | 14 | 265 |

So on 69 forms, harmony only just fails to pay for itself, by 3 bits. The constraint on velars does not pay either, and raising is far from it. Much of what the grammars save over shuffles comes from the vowels that do not change.

### Repairs

Written 2026-12-29. Prices from `tools/uyghur_repairs.py`. The change is against the listed grammar, `input-trigger` first. **None pays, so none was added.**

| Tried | Misses removed | Change in bits |
|---|---|---|
| Label the five roots that take a front suffix for no visible reason | 5 | +30, +33 |
| Label the three roots where the uvular wins | 3 | +42, +43 |
| Both labels | 8 | +70, +73 |
| A velar in a suffix wins over the vowel (no label) | 2 | +15, +16 |
| A hidden back vowel in 14 roots, with front as the default and no velar constraint | 5 | +28, +31 |

The label on odd roots and the hidden vowel are the two published accounts. They come out within 2 bits of each other, so these forms do not choose between them.

**Added 2026-12-30: the search.** The five repairs above were picked by hand. `lit/leftovers/search.py uyghur` now tries every constraint of one or two neighbouring syllables, with a mark for suffix syllables and one label on roots (`lit/leftovers.md`, "Uyghur").

| Tried | Misses removed | Change in bits |
|---|---|---|
| Any such constraints, no label on roots | No grammar gets all 69, under either listed grammar | – |
| `input-trigger`, one label on 12 roots, three constraints | 10 | +90 |
| `input-trigger`, one label on 13 roots, three constraints | 10 | +76 |
| `output-trigger`, one label on roots | No grammar gets all 69, or the 65 left when its four extra misses are set aside | – |

**Neither pays, so nothing was added,** and the outcome stands. The 13-root label is close to the hidden-vowel account: it marks ten of that account's 14 roots, the ones with only *i* and *e* and no uvular, and the three where a uvular wins over a front vowel. Fitting everything costs more than either smaller label did, because a label on 13 of 62 roots is 49 bits by itself.

### Labels to rule on

- **`raised`: made up or given?** It marks a low vowel that comes out as *i* or *e*, in six of the 62 roots. The source prints both shapes of each word, which speaks for "given". But it was read off the outputs, and no rule we have states it: *jɑn* raises in *jen-i-ʁɑ* and *sɑt* does not in *sɑt-i-mæn*. It is charged as made up, 32 bits, until someone rules. Ruled free, the listed grammars cost 235 and 233, still more than those without it.
- **`open`** (a suffix vowel the source writes /A/) and **`dorsal`** (a *k g* or *q ʁ* that does not alternate) are counted as given. Both follow from what the source prints.

The labels on roots in the table above are not in any listed grammar, so they need no ruling.

### Outcome

Written 2026-12-29.

**Tentative.** The forms stay. The two grammars stay as statements of the rival accounts of raising, not as the best grammars for these forms.

| Expected | Held? |
|---|---|
| 1. A few general constraints get every root with a front or back vowel, bar the uvular ones | Mostly. The front suffixes in 15c and 15e were not foreseen |
| 2. Neutral-only roots cannot all be right | Yes. 5b and 6a have the same input and different outputs |
| 3. A label for the odd roots does not pay | Yes, by 30 bits or more |
| 4. Saves less than 1 bit a form over shuffles | No. 1.8 and 1.3 |

Nothing that would have counted against the choice happened: 69 usable forms, and both grammars beat shuffles.

**For the next choice.** Prefer a source with many forms per pattern. Here most patterns that cost a constraint have two to seven forms, too few to pay for one. More Uyghur words of the harmony kind would settle whether harmony pays; a corpus count of the neutral-only roots would test the two published accounts.

**Not tested.** Whether the maps are finite-state.

**Ruling, 2026-12-29.** James Waugh: `raised` counts as made up, for now. The prices above already charge for it, so none changes. A rule that says which vowels raise, without naming words, would reopen it.
