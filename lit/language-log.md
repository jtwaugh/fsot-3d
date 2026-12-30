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
