# Prompt: price the fourth tone height in Cua

Written 2026-12-23. Not run yet. Paste everything below the line into a new session in this repository. The reasons behind it are in `strata.md`.

---

Work in the `fsot` repository. Read `CLAUDE.md`, `STATUS.md`, `lit/strata.md`, `lit/economy.md` and `SPEC.md` section 7 first.

## The question

Cua (Kalahari Khoe, Botswana) has clicks and at least eight tone patterns on roots. Wellstood argues that certain consonants, the depressors, once lowered the start of the tone. The lowering then became a stored low tone, L, and the old low tone rose to a new height, written ꜛL. On that account the language now has four heights: H, M, ꜛL, L.

**When a learner sees only present-day Cua, what is the cheapest way to store the low start: as a fourth tone height, as a live lowering rule with marked exceptions, or as something predictable from the onset and the rest of the melody?**

A tie is a real answer. Do not break one by adjusting the code.

Cua matters because, unlike Tsua, its roots **alternate**: a verb has one tone alone and another in its "juncture" form. An underlying form can then be tested, not only inferred.

## Step 1: get the data

What we have is a two-page abstract with one table. It has no root list, and no count of roots or exceptions.

| Source | What it is for | Seen |
|---|---|---|
| [Wellstood, LSA 2027 abstract](https://zachwellstood.com/assets/pdfs/wellstood_lsa2027_abstract.pdf) | All facts below are from it | both pages read, Table 1 from the page image |
| [Wellstood 2026](https://escholarship.org/uc/item/2ss4m3zn), *Aspects of Tone in Cua*, Berkeley dissertation | Root list, exceptions, juncture paradigms. **Get this first** | abstract only; the full text came back empty |
| Collins & Wellstood 2025, *A Grammatical Sketch of Cua*, Peter Lang, DOI 10.3726/b22557 | Word list, glosses | not seen |
| Mathes 2015 (Tsua), Nakagawa 2006 (Gǀui), Collins 2023 (Kuasi) | Comparison only | not seen |

If a site refuses, do not work around it. Say so and ask the user for the file.

**If no root list can be found, do step 2 on Table 1, then stop** and report. Do not invent forms, fill in the `?` cells or guess glosses.

Check every form below against the abstract before using it. The tone marks are small and easy to misread.

## What the abstract gives

**Depressors:** voiced obstruents, voiceless aspirated obstruents, nasal aspirated clicks and /h/. The author unites them with a feature [+slack], called tentative.

**The two changes:**

1. \*∅ → L at the start of a root, after a depressor.
2. \*L → ꜛL at the start of a root.

**Exceptions exist**, and are the author's reason for saying that L and ꜛL cannot be derived from the onset. How many there are is not stated.

**Near-minimal set:** /ɡáé/ 'pass', /ɡāò/ 'bury', /ꜛɡàm̀/ 'korhaan', /ɡǎī/ 'adder'.

**Position:** four heights on the first mora only. Elsewhere only M and L.

**Table 1, juncture forms by the tone of the root.** `?` marks a gap in the source.

| Root tone | CVV, high V | CVCV, high V | CVN | CVV, other V | CVCV, other V | Juncture tone |
|---|---|---|---|---|---|---|
| /H/ | ǂʔúũ̯-ā | t͡s'ídi̯-ā | cúm-ā | káē | c'órō | HM |
| /HM/ | ʔáu̯-ā | kánu̯-ā | q͡χán-ā | ʔá\<n\>ã̄ | sárā-nā | HM |
| /ML/ | kūũ̯-ā | ? | c'ōm-ā | ǁʔāē | ʔābā | MM |
| /MM/ | kāu̯-ā | t'ūni̯-ā | t'ūm-ā | ǁʔā\<l\>ē | k'ārē-nā | MM |
| /ꜛLL/ | ǂùũ̯-ā | kàbi̯-ā | ? | ǁ͡qòō | kàrō | ꜛLM |
| /ꜛLM/ | kʰài̯-ā | d͡zàdu̯-ā | ɡǁàm-ā | ǀò\<r\>ō | kàrē-nā | ꜛLM |
| /LML/ | cʰǔi̯-ā | ɡǁàbu̯-ā | ɡàm-ā | d͡zèē | ɡǁàlā | ꜛLM |
| /LH/ (marginal) | ɡǁǎũ̯-ā | ? | ? | ǁʰǎā | ? | LHM |
| /LHM/ | kʰǔi̯-ā | ɡǂǔni̯-ā | ɡǒn-ā | ǁʰǎ\<l\>ā | dǒrō-nā | LHM |

The author calls the last three rows "depressed". The first /LML/ form, cʰǔi̯-ā, is printed with a rising mark (seen in the page image) although its column has the tone ꜛLM. It may be a misprint. Check it against the dissertation.

**The key alternation:** /LML/ verbs begin with L alone and with ꜛL in juncture (Figure 3).

## Traps

- **Table 1 shows juncture forms, not citation forms.** The row label gives the root tone. Do not read the root tone off the printed word.
- **Two sets of labels.** The figures use HH, HL, LL, dHM, dHL. The table uses /H/, /ML/, /ꜛLL/, /LHM/, /LML/. They look like the same categories renamed. Confirm this, then use the table's labels only.
- **A depressor onset without a low start is not always an exception.** kʰài̯-ā, d͡zàdu̯-ā, ɡǁàm-ā and 'korhaan' have depressor onsets, but their melodies begin with ꜛL. If only H and M were ever lowered, these are regular. The clear candidates are H and M after a depressor, such as 'pass' and 'bury'. Say which definition the dissertation uses.
- **Printed forms are examples chosen by the author.** Never estimate a rate from them.
- **The learner must not see history.** Proto-Kalahari Khoe and cognates may *explain* a result. They may not pick or price an analysis.
- **All of this is one author's recent analysis.** Keep what was measured apart from what was argued.

## Step 2: the rival analyses

| Name | What is stored | What the grammar needs |
|---|---|---|
| Four heights | one of nine melodies per root | juncture rule; nothing says why L follows depressors |
| Rule plus flag | H, M or L; a mark on each exception | lowering after depressors, and a height difference that follows from it |
| Floating low | an extra L in lowered roots, on its own tier | where it docks, and when it is lost |
| Onset feature | a hidden consonant difference in the exceptions | lowering, then loss of the difference |
| Melody only | H, M or L; the height of L follows from the tones after it | one spelling-out rule |
| Class plus flag | a mark on what a rule from the present-day root misses | both |

**Try to kill the fourth height first.** In the nine melodies above, L is followed by H or by M and then L (LH, LHM, LML). ꜛL is followed by L or by a final M (ꜛLL, ꜛLM). So one low tone may be enough, with its height set by what follows. No melody pair here differs in *nothing but* L against ꜛL. This was worked out by hand from the table, and may fail on the full data:

- Look for \*ꜛLH, \*ꜛLHM, \*ꜛLML, or an /LM/ or /LL/ with the lower L. One clear root kills the idea.
- Check the short grammatical words, where the abstract reports M against L.
- If it survives, the fourth height is predictable from the melody. That would be a finding about the analysis, so check it twice.

**Then use the alternation.** Before pricing, write down what each analysis predicts for the juncture form of:

- an /LML/ root. The juncture forms suggest a final M is added, which would give LMM. The attested tone is ꜛLM.
- an exceptional root with H or M after a depressor. If lowering is live, does anything reappear in juncture?
- an /LHM/ root, which keeps its low start.

An analysis that gets one of these wrong pays for a repair.

## Step 3: price them

Only with a root list. Write `lit/economy/cua.py` in the style of `lit/economy/price.py`: standard library only, under a minute, codes stated in the docstring. Put the data in `lit/economy/cua.toml`, with page, gloss, printed form and a note for anything inferred.

- Price everything with one code: labels, rules, melodies and per-root marks, in bits. Fix the code before looking at any total.
- Every analysis must give the onset, the citation tone **and** the juncture tone of every root.
- Marking *k* of *n* roots costs log2 C(*n*, *k*), plus log2(*n* + 1) for *k*. Check the function against the Tsua table in `lit/tsua-prompt.md`.
- Storing one of nine melodies costs at most 3.17 bits per root, and less if the melodies are uneven. Price them by their counts.
- Use a second code, chosen differently, and report whether the order of the analyses survives.
- For rules that predict the exceptions, shuffle the exceptions within each onset class at least 1,000 times and rerun the search each time. A rule counts only if it saves more than nearly all shuffles do.

## Step 4: say what it means

1. **A fourth height is cheaper.** A phonetic side effect has become a unit of the system, which is the best case for `strata.md`.
2. **Rule plus flag is cheaper.** The lowering is still a process, with leftovers.
3. **The height is predictable** from the melody or the onset. Then there is no fourth height to store, and `strata.md` must drop that example.
4. **Tie**, or **not enough data.**

## The evidence folder

If the dissertation gives full forms with inputs and page numbers, check them against each requirement in SPEC 7. Say in the report whether Cua qualifies for `evidence/cua/`. **Do not create that folder** without asking the user.

## Done when

- `lit/cua.md` gives the short answer, what happened to the "melody only" idea, a table of prices if there is a root list, what was read and what was not, and how far to trust it.
- Any script reruns from a clean checkout, and its sums have been checked a second way.
- `lit/strata.md`, `lit/economy.md` (Next) and `lit/novelty.md` agree with the result.
- Anything killed is recorded with its counterexample.

Do not change the engine, `checker/` or `SPEC.md`, do not claim novelty, and do not commit unless asked.
