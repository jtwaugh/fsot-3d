# Prompt: price the Uyghur neutral roots

Written 2026-12-23. Not run yet. Paste everything below the line into a new session in this repository. The reasons behind it are in `strata.md`.

---

Work in the `fsot` repository. Read `CLAUDE.md`, `STATUS.md`, `lit/strata.md`, `lit/economy.md` and `lit/finnish.md` first.

## The question

Uyghur suffixes agree with the root in frontness or backness. The vowels /i e/ do not take part, so a root with only these vowels gives no clue. Most such roots take back suffixes, and a minority take front ones. Turkic once had two vowels here, \*/i/ and \*/ɯ/. They merged, and the choice of suffix is part of what is left.

**When a learner sees only present-day Uyghur, what is the cheapest way to store that choice: as a hidden back vowel /ɯ/, as a default plus a list of exceptions, or as something predictable from the rest of the root?**

A tie is a real answer. Do not break one by adjusting the code.

## Step 1: get the data

| Source | What it is for | Seen |
|---|---|---|
| [Mayer 2021](https://sites.socsci.uci.edu/~cjmayer/papers/cmayer_dissertation_final_2021.pdf), UCLA dissertation, chapter 4 | Corpus counts for each type of root. **Read this first** | not read |
| [`uyghur_corpora`](https://github.com/connormayer/uyghur_corpora), GPL-3.0 | Three parsed corpora | README and file list only |
| [Mayer, McCollum & Eziz](https://sites.socsci.uci.edu/~cjmayer/papers/cmayer_amccollum_geziz_issues_uyghur_phonology_revised.pdf) | The pattern and both analyses. All forms below are from it | §§2.1–2.3 read |
| Mayer, Major & Yakup 2022, "Are neutral roots in Uyghur really neutral?", Proc. AMP 9 | The case against a hidden vowel | only as reported in the row above |
| Lindblad 1990; Hahn 1991a, b | The case for one | not seen |

**Which corpus file.** By the README, `full_data_maxent.zip` and `raising_candidates.zip` hold only roots of types BB, BF, FB and FF. That seems to leave out the neutral roots. Use `corpora/*/output/conservative_parses.zip` instead:

| Corpus | Size of the parses |
|---|---|
| `akademiye` | 11.7 MB |
| `awazi` | 14.7 MB |
| `rfa` | 46.7 MB |

Start with `akademiye`. **Ask the user before downloading**, giving the file, source and size. Keep corpus files out of the repository, and commit only derived counts with their source.

If a site refuses, do not work around it. Say so and ask the user for the file. If neither the dissertation nor the corpus can be had, stop after step 2. Do not invent roots or counts.

Check every form below against the paper before using it.

## What the paper gives

**Triggers:** front /y ø æ/, back /u o ɑ/; the last one in the root decides. Dorsals also count: front /k g/ (weak), back /q ʁ/ (strong). **Suffixes:** locative -DA, plural -lAr, dative -GA.

| Root type | Takes | Examples |
|---|---|---|
| Neutral: only /i e/, none of /k g q ʁ/ | mostly back | sir-lɑr 'secret-PL', din-ʁɑ 'religion-DAT', hejt-tɑ 'festival-LOC', peʔil-lɑr 'verb-PL', tip-qɑ 'type-DAT' |
| | some front | biz-gæ 'us-DAT', bilim-gæ 'knowledge-DAT', welsipit-lær 'bicycle-PL' |
| /i e/ with /q ʁ/ | always back | qiz-lɑr 'girl-PL', jiʁin-dɑ 'meeting-LOC' |
| /i e/ with /k g/ | mostly front | kishi-lær 'person-PL', negiz-gæ 'basis-DAT' |
| | variable, more back than usual | rentigen-ʁɑ/-gæ 'x-ray-DAT', gips-qɑ/-kæ 'plaster-DAT' |
| Front vowel, then uvular | the vowel usually wins | mæntiq-qæ 'logic-DAT' |
| | sometimes the uvular | tæstiq-qɑ 'approval-DAT', tæʃwiq-lɑr 'publicity-PL', tætqiq-lɑr 'research-PL' |

**The hidden-vowel analysis** (Lindblad, Hahn): store /ɯ/ and /ɤ/ beside /i/ and /e/, apply harmony, then front them. Dorsals inside a root are stored without backness and agree with the vowel:

| | 'dirt-DAT' | 'girl-DAT' |
|---|---|---|
| Stored | /Kir-GA/ | /Kɯz-GA/ |
| Harmony | kirgæ | qɯzʁɑ |
| Fronting | kirgæ | qizʁɑ |

**Against it:** the vowels of front-taking and back-taking neutral roots showed no clear acoustic difference (Mayer, Major & Yakup).

**Frequency** (Lindblad, as reported): the commonest roots with old \*/i/ still take front suffixes, while many rarer ones moved to back.

**Size:** a search excerpt from the authors' slides gives 69 stems with no harmonizing elements, 75% of them back. This is **not checked**. Do not use it for a result.

## Traps

- **Back is the default, front is the minority.** It is easy to write this the wrong way round. The paper also calls the evidence for a back default inconclusive, so price both defaults.
- **Do not judge the hidden vowel on neutral roots alone.** There it is one yes-or-no choice per root, the same price as a list. Its possible gain is elsewhere: one stored vowel also gives the k/q and g/ʁ of the root. Price all roots with only /i e/, dorsals included.
- **The hidden vowel has failures of its own.** Roots with /k g/ that take back suffixes need a repair. So do roots like tæstiq. Charge for them.
- **Dative -qæ after a uvular is local assimilation**, by the paper's account. Prefer the plural and the locative for deciding which class a root belongs to.
- **Some roots vary.** Use token counts for each root and say how a class is assigned. Report the result for at least two cut-offs.
- **The parses come from a dictionary-based parser**, which may have its own opinion on a root's class. Count the suffix as spelled, never the parser's label. Hand-check 50 parses.
- **Raising makes new /i/s.** Some surface /i/ comes from a low vowel. Classify roots by a form that has not been raised.
- **The learner must not see history.** Loan status, older Turkic forms and cognates may *explain* a result. They may not pick or price an analysis.

## Step 2: the rival analyses

| Name | What is stored | What the grammar needs |
|---|---|---|
| List | front or back for every root | agreement with the mark |
| Default back | a mark on front-takers | a default, plus the dorsal rules |
| Default front | a mark on back-takers | the same, reversed |
| Hidden vowel | /ɯ/ or /i/ (/ɤ/ or /e/); dorsals without backness | harmony, dorsal agreement, fronting, and marks for its failures |
| Class | nothing per root | a rule from consonants, length, syllable shape or the choice of /i/ or /e/ |
| Class plus mark | a mark on what the class rule misses | both |

**Try to kill the hidden vowel first.** Look for roots that mix k or g with q or ʁ, and roots whose dorsal and suffix disagree. Report the count of each before pricing.

## Step 3: price them

Write `lit/economy/uyghur.py` in the style of `lit/economy/price.py`: standard library only, under a minute, codes stated in the docstring. It should read a small derived table, `lit/economy/uyghur.toml` (root, counts of front and back suffixes, source), not the corpus.

- Price everything with one code: labels, rules and per-root marks, in bits. Fix the code before looking at any total.
- Marking *k* of *n* roots costs log2 C(*n*, *k*), plus log2(*n* + 1) for *k*. As a check of the function only: 17 of 69 costs 52.4 bits, or 58.5 with the count.
- Every analysis must describe the same thing: the root's segments **and** its suffix class. Otherwise the hidden vowel gets no credit for the dorsals, or gets it for nothing.
- Use a second code, chosen differently, and report whether the order of the analyses survives.
- For class rules, shuffle the suffix classes within each root type at least 1,000 times and rerun the search each time. A rule counts only if it saves more than nearly all shuffles do.
- Repeat on a second corpus, if the user agrees to the download.

**Then the frequency question.** `strata.md` says its proposal would be wrong if residues vanish as fast when they pay as when they do not. Compare how often common and rare neutral roots take front suffixes. Frequent words are also easier to remember whatever economy says, so a frequency effect alone does **not** support the proposal. Say what pattern would tell the two apart, or say that none here can.

## Step 4: say what it means

1. **The hidden vowel is cheaper**, by more than the choice of code can explain. Economy then picks an underlying form that is never heard.
2. **The list is cheaper.** The difference is kept, but as a mark.
3. **Tie.** Economy keeps the distinction and does not choose its form.
4. **Predictable.** Present-day properties give the class, so nothing is stored root by root.
5. **Not enough data.**

`strata.md` makes no firm prediction here. Write yours down before running the script.

## Done when

- `lit/uyghur.md` gives the short answer, a table of prices, what was read and what was not, and how far to trust it.
- The script reruns from a clean checkout, and its sums have been checked a second way.
- `lit/strata.md`, `lit/economy.md` (Next) and `lit/novelty.md` agree with the result.
- Anything killed is recorded with its counterexample.

Do not change the engine, `checker/` or `SPEC.md`, do not claim novelty, and do not commit unless asked.
