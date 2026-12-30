# Language log

How each new language was chosen, and what came of it. One entry per round of the loop (`.claude/skills/next-language/SKILL.md`), oldest first. Entries are added to, never rewritten, and dropped languages stay. The choice is committed before any form is entered, so the git history shows what was expected beforehand.

The twelve sets entered before 2026-12-29 have no entry. Bits are explained in `score.md`.

## Round 1: Uyghur (`uyghur`)

Status: open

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
