# Prompt: does Khoekhoe still need its lost voicing?

Written 2026-12-23. Not run yet. Paste everything below the line into a new session in this repository. The reasons behind it are in `strata.md`.

---

Work in the `fsot` repository. Read `CLAUDE.md`, `STATUS.md`, `lit/strata.md` and `lit/economy.md` first.

## The question

In Khoekhoe (Namibia; clicks) voiced consonants are said to have lowered the tone of the root, and then to have lost their voicing. The consonants now sound alike and the tones differ. This looks like the end point of the change that Tsua and Cua are part-way through.

**When a learner sees only present-day Khoekhoe, does a hidden voicing contrast ever pay for itself, or is the tone simply stored?**

This is the **control case**. The expected answer is that tone wins. Hidden voicing can win only if one stored difference predicts at least two things. If it wins easily, suspect the code. A tie is a real answer.

## Step 1: get the data

| Source | What it is for | Seen |
|---|---|---|
| [Haacke 1993](https://discovery.ucl.ac.uk/id/eprint/10104476/), *The Tonology of Khoekhoe*, UCL thesis, open access (book: Köppe 1999) | Melodies, sandhi, and "residual melodies" from former depressors. **Read this first** | search excerpts only; the site refused an automated check (403), so the user may have to fetch it |
| [Brugman 2009](https://ecommons.cornell.edu/bitstream/1813/13921/1/Brugman,%20Johanna.pdf), Cornell thesis | Which onsets go with which melodies | not read; the site refused an earlier request |
| Haacke & Eiseb 2002, *A Khoekhoegowab Dictionary* | A word list with tones | not seen |
| Haacke 1999, "Tonogenesis in Khoekhoe" | The history | not seen |
| Haacke & Snyman 2019, on Xri, *Studies in African Linguistics* | A close relative said to keep the voicing | search excerpt only |
| [Wikipedia, "Khoekhoe language"](https://en.wikipedia.org/wiki/Khoekhoe_language) | The two tables below, credited there to Haacke & Eiseb | tables read |
| [The Kora book, chapter 3](https://sahistory.org.za/archive/kora-lost-khoisan-language-chapter-3-sounds-kora) | Quotes Haacke on the change | read by a subagent |

If a site refuses, do not work around it. Say so and ask the user for the file. Ask before downloading, giving the file, source and size.

**If no word list with tones can be found, do step 2 on the table below, then stop** and report. Do not invent forms.

**Wikipedia is a starting point, not a source.** Replace every form below with one from Haacke before it goes into a data file.

## What we have so far

**Six main melodies, all after the same onset** (glottalized nasal click plus *om*, with a suffix *-s*). Marks: ȍ lowest, ò low, ó high, ő highest.

| Melody | Alone | In sandhi | Gloss |
|---|---|---|---|
| Low | ȍm̀ | òm̏ | butting |
| Low rising | ȍḿ | the same | an udder |
| Mid | òm̀ | the same | forcing out of a burrow |
| High rising | òm̋ | òm̀ | a pollard |
| Low falling | óm̀ | òm̏ | coagulating, prizing out |
| High falling | őḿ | óm̀ | a fist |

So sandhi reduces six melodies to four:

- low and low falling merge as òm̏;
- high rising becomes the same as mid;
- high falling takes the shape that low falling has alone.

**When sandhi applies:** the leftmost member of a phrase keeps its own melody, and later members take the sandhi one. Haacke has the exact conditions.

**The history, by Haacke** (quoted in the Kora book): lowering "caused by especially voiced consonants and subsequent devoicing", which added a "double low" tone and two new melodies. The authors of the Kora book reportedly find the evidence too fragile.

**Spelling:**

| Spelled | Said | Gloss |
|---|---|---|
| gao | kȁó | rule |
| kao | kàő | be dumbfounded |
| ǀhubu | ǀʰȕwú | to stop hurting |
| ǀhupu | ǀʰùwű | to get out of breath |

## Traps

- **The spelling is circular.** *b d g* are written for the lower melodies and *p t k* for the higher ones, and they are pronounced the same. Spelled *g* is not evidence of a voiced consonant. Convert every form to its pronunciation first, and never let a script see the spelling.
- **"No residue" is not established.** `strata.md` says there may be nothing to price. But a search excerpt of Haacke's thesis mentions residual melodies due to former depressors, and sandhi is a real alternation. Correct `strata.md` once you know.
- **Descriptions differ.** Some sources have three tone heights and some four. The melodies are also listed as HH, MH, LH, HM, MM, LM. Pick one system, say which, and never mix them.
- **A root with one onset and six melodies** shows that this onset does not fix the melody. It does not show that onsets and melodies are unrelated across the lexicon.
- **The learner must not see history.** Xri, Kora and reconstructed voicing may *explain* a result. They may not pick or price an analysis.

## Step 2: the rival analyses

| Name | What is stored | What the grammar needs |
|---|---|---|
| Tone, listed | one of six melodies per root | a table giving the sandhi form of each |
| Tone, by rule | one of six melodies per root | sandhi stated on tone heights |
| Hidden voicing | voiced or voiceless onset, and one of fewer melodies | lowering after voiced onsets, loss of voicing, then sandhi |
| Flag | a mark "lowered", and one of fewer melodies | the same without any claim about consonants |
| Class | less than a melody per root | rules from onset, vowel or root shape to melody |

**Try to kill hidden voicing first, on the table above.** It needs the six melodies to pair up as lowered and plain, and sandhi to respect the pairs.

1. List every way of pairing the six melodies, or of pairing four and leaving two alone.
2. For each, ask whether one rule turns the plain member into the lowered one, both alone and in sandhi.
3. The spellings suggest one pair, low rising with high rising. Low rising does not change in sandhi and high rising does. So for this pair hidden voicing must also explain why sandhi treats the two differently.

If no pairing gives a shorter table than plain listing, hidden voicing is dead on this evidence. Say so and record why.

**Hidden voicing against a flag.** Both store one yes-or-no choice per root, at the same price. Voicing wins only if it explains something about consonants too, such as a melody missing after sonorants or after certain clicks. Look for such gaps in Brugman's tables.

## Step 3: price them

Write `lit/economy/khoekhoe.py` in the style of `lit/economy/price.py`: standard library only, under a minute, codes stated in the docstring. Put the data in `lit/economy/khoekhoe.toml`, with page, gloss, pronunciation and a note for anything inferred.

- Price everything with one code: labels, rules, melodies and per-root marks, in bits. Fix the code before looking at any total.
- Every analysis must give the onset, the melody alone and the sandhi melody of every root.
- With melodies equally common, six cost log2 6 = 2.585 bits per root. Three plus a yes-or-no choice cost the same. **So hidden voicing saves nothing per root by itself.** With four plain melodies, two of which can be lowered, the choice must be charged only where it exists.
- With a word list, price melodies by their real counts, first overall and then within each onset class. The drop between the two is what onsets still say about tone.
- Test that drop by shuffling melodies across roots at least 1,000 times. It counts only if it beats nearly all shuffles.
- Use a second code, chosen differently, and report whether the order of the analyses survives.

## Step 4: say what it means

1. **Tone wins.** The old difference has fully moved, and nothing pays for keeping its source. This is what `strata.md` expects.
2. **Hidden voicing wins**, by more than the choice of code can explain. A lost contrast still organizes the grammar. Check it twice.
3. **Voicing and a flag tie, and both beat plain tone.** There is a lowered class, but nothing says it is about consonants.
4. **Not enough data.**

Outcome 1 also gives the comparison that Tsua and Cua need: what a finished change looks like under the same code.

## Done when

- `lit/khoekhoe.md` gives the short answer, the pairing table from step 2, prices if there is a word list, what was read and what was not, and how far to trust it.
- Any script reruns from a clean checkout, and its sums have been checked a second way.
- `lit/strata.md`, `lit/economy.md` (Next) and `lit/novelty.md` agree with the result.
- Anything killed is recorded with its counterexample.

Do not change the engine, `checker/` or `SPEC.md`, do not claim novelty, and do not commit unless asked.
