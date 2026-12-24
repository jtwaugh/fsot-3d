# Prompt: price the Tsua depression exceptions

Written 2026-12-23. Run 2026-12-23 as far as step 3; the result is in `tsua.md`, and the root list is still missing. To run it again, paste everything below the line into a new session in this repository. The reasons behind it are in `strata.md`.

---

Work in the `fsot` repository. Read `CLAUDE.md`, `STATUS.md`, `lit/strata.md` and `lit/economy.md` first.

## The question

In Tsua (Kalahari Khoe, Botswana) a root-initial H starts low after certain consonants, the depressors. About a fifth of the roots that should show this do not. Comparison with related languages suggests that many of these exceptions once began with a nasal. The nasality is gone, and the unlowered tone is what is left of it.

**When a learner sees only present-day Tsua, what is the cheapest way to store that leftover difference: as an underlying nasal, as tone, as an exception mark, or as something predictable from the rest of the root?**

A tie is a real answer. Do not break one by adjusting the code.

## Step 1: get the data

What we have is a four-page paper with counts and a few dozen forms. That is not enough to answer the question. Look first for:

1. **Mathes 2015**, *Consonant-Tone Interaction in the Khoisan Language Tsua*, NYU dissertation. Not seen here. It may have the full root list.
2. Chebanne & Collins, *Kua Lexicon* (2012), and Nakagawa 2006 on Gǀui, for cognates. Not seen here.

If a site refuses, do not work around it. Say so and ask the user for the file.

**If no root list can be found, stop after step 3** and report what the counts and the printed forms allow. Do not invent forms or fill in the missing roots.

Sources already opened:

| Source | Seen |
|---|---|
| [Mathes 2014](https://www.isca-archive.org/tal_2014/mathes14_tal.pdf), TAL | pp. 2–4 read from page images. All forms below are from it |
| [Mathes & Chebanne 2018](https://www.scielo.org.za/scielo.php?script=sci_arttext&pid=S2224-33802018000100002), DOI 10.5842/54-0-772 | text read by a subagent; figures and Table 1 not seen |

Check every form below against the paper before using it.

## What the 2014 paper gives

**Depressors:** b d dz ɟ ɡ ɢ, the aspirates, h, and clicks with voicing or aspiration. **Not depressors:** nasals and nasalized clicks, and plain, ejective and uvular-fricated consonants, s χ w r l j.

**Melodies:** H-H, H-M, H-L, M-M, L-H, L-L. After a depressor H-M and H-L become DH-M and DH-L. H-H does not occur after a depressor in the data.

**Exceptions (Table 2).** "Environments" are the roots where lowering is expected, exceptions included.

| | Voiced | Aspirated | /h/ | Total |
|---|---|---|---|---|
| Exceptions | 33 | 4 | 4 | 41 |
| Environments | 112 | 88 | 14 | 214 |

**Not lowered, with nasal cognates (Table 3, a subset):**

| Gǀui | Kua | Tsua | Gloss |
|---|---|---|---|
| ŋǁúì | ŋǁúì | ɡǁúì | oil |
| ŋǁóē | ŋǁóē | ɡǁóē | moon |
| ŋǃárò | ŋárò | ɡárò | chameleon |
| ŋǃáò | ŋáò | ɡáò | to hide |
| ŋǂórō | ŋǂórō | ɟórō | backbone |
| ŋǃúū | ŋúū | dzúū | hut |

**Lowered, with voiced cognates (Table 4):**

| Gǀui | Kua | Tsua | Gloss |
|---|---|---|---|
| ɡǃãĩ H-M | ɡãĩ H-M | ɡãĩ DH-M | steenbok |
| ɡǃoo H-L | ɡuo H-L | ɡoo DH-L | aardvark |
| ɡǃui H-M | ɡui H-M | ɡui DH-M | rope |
| ɡǃum H-L | ɡum H-L | ɡum DH-L | to blow |
| ɡǁuu H-M | ɡǁuu H-M | ɡǁuu DH-M | chest |

**More lowered roots.** DH-L (5): ǁʰana 'split wood', ɡǀaa 'Silver tree', kʰan 'to crawl', ɡam 'to throw', ǁʰaba 'to stumble', ǁʰobe 'to creep toward', ǁqʰam 'spiderweb silk'. DH-M (6): kʰae 'to stab', dam 'tongue', ɡǁam 'thorn', tsʰaa 'water', tʰoro 'to pluck', ǂqʰuru 'dirt', tsʰao 'to dig'.

**Loans, not lowered:** débēdù 'dewlap', díā 'to delay', húmà 'to become rich', from Setswana.

**A surviving nasal click:** ŋǁaa 'horn', H-L, in list (3).

**The author's predictions:** voiced clicks in the cognates go with lowering; lowered roots never have nasal cognates (no counterexample in the data); later loans are not lowered.

## Traps

- **The two papers disagree on melodies.** 2014 has L-H and L-L. 2018 has HH, HM, HL, MM, MH, ML and says there is no LL, LM or LH. Pick one labelling, say which, and never mix them. 2018 treats lowering as inserting an L, so DH-L is LH-L and DH-M is LH-M.
- **The printed forms are examples chosen by the author**, not a sample. Never estimate a rate from them. Rates come from Table 2 or a full list.
- **The learner must not see history.** Cognates, loan status and reconstructed nasals may be used to *explain* a result. They may not be used to pick or price an analysis.
- **Only "many" exceptions are explained by lost nasals.** Do not write that all 41 are.
- **These are not alternations.** Each root has one tone pattern, so the underlying form is inferred. That fails requirements 1 and 5 of SPEC 7. Keep the data out of `evidence/` and put it in `lit/economy/tsua.toml`, with the page, the gloss, the printed form and a note for anything inferred.

## Step 2: the rival analyses

| Name | What is stored | What the grammar needs |
|---|---|---|
| List | the lowered or unlowered tone of every root | no rule |
| Flag | a mark on each exception | lowering after depressors, unless marked |
| Tone | a different underlying melody for the exceptions, or for the lowered roots | say which, and why the lowered melody occurs only after depressors |
| Nasal | an underlying nasal in the exceptions | lowering, then loss of nasality |
| Class | nothing per root | a rule from the present-day onset, vowel, root shape or word class |
| Class plus flag | a mark on what the class rule misses | both |

**Try to kill the nasal analysis first.** Tsua still has nasal clicks on the surface. 'horn' ŋǁaa keeps its nasal and 'oil' ɡǁúì would lose it, both before H-L. Unless something in the present-day roots says which nasals are lost, this analysis needs a second mark and costs more than the flag. One pair of words is a hint, not a proof: look for a conditioning factor across the whole list.

Aspirated and /h/ exceptions (8 of 41) need their own answer under the nasal analysis.

## Step 3: price them

Write `lit/economy/tsua.py` in the style of `lit/economy/price.py`: standard library only, under a minute, codes stated in the docstring.

- Price everything with one code: labels, rules and per-root marks, in bits. Fix the code before looking at any total.
- Marking *k* of *n* roots costs log2 C(*n*, *k*), plus log2(*n* + 1) for *k*. Reproduce these first:

| Marks | Without the count | With it |
|---|---|---|
| Voiced, 33 of 112 | 94.4 | 101.2 |
| Aspirated, 4 of 88 | 21.2 | 27.6 |
| /h/, 4 of 14 | 10.0 | 13.9 |
| The three classes, summed | 125.5 | 142.7 |
| All together, 41 of 214 | 147.0 | 154.7 |

- **Counts alone cannot separate the analyses.** Each needs one yes-or-no choice per root, at the same price whatever the mark is called. Only the rules and labels differ. So the full list is needed for the interesting question: **can the exceptions be predicted from anything else in the present-day root?**
- The summed rows are rounded after adding.
- Use a second code, chosen differently, and report whether the order of the analyses survives.
- Shuffle the exceptions within each onset class at least 1,000 times, and rerun the search for class rules each time. A class rule counts only if it saves more than nearly all shuffles do.

## Step 4: say what it means

Report which of these happened:

1. **The mark is cheaper as one kind of thing than another**, by more than the choice of code can explain. Say which and why.
2. **Tie.** Economy keeps the distinction and does not choose its form.
3. **Predictable.** Some present-day property gives the exceptions, so no mark is needed.
4. **Not enough data.**

The proposal in `strata.md` expects 2. **Outcome 3 counts against using Tsua as its example**, since nothing would then be stored root by root.

## Done when

- `lit/tsua.md` gives the short answer, a table of prices, what was read and what was not, and how far to trust it.
- The script reruns from a clean checkout, and its sums have been checked a second way.
- `lit/strata.md`, `lit/economy.md` (Next, item 6) and `lit/novelty.md` agree with the result.
- Anything killed is recorded with its counterexample.

Do not change the engine, `checker/` or `SPEC.md`, do not claim novelty, and do not commit unless asked.
