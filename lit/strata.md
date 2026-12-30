# Where strata come from, and what economy decides

Written 2026-12-23. Follows `economy.md`. This is a **proposal** from a discussion. No model was run for it, and there is no theorem or card.

**Question.** Tiers and underlying forms seem unavoidable, but the choice among them should not be fixed language by language. Can one universal measure pick them, and can tiers then be historical deposits, with no fixed list of tier types?

## The proposal

> The measure is universal; the strata are not. History deposits distinctions, and a grammar keeps those that pay for themselves. Whether a distinction is kept as a tier, a state or a lexical mark is a further question, which economy sometimes leaves open.

Two limits come with it:

- **Economy justifies distinctions, and only sometimes tiers.** Finnish picks the two harmony classes clearly, but tier against states differs by 101 bits (`finnish.md`). In Kinyarwanda syllables or morphemes would each do, and *-aga* against counting suffix moras is a tie (`economy.md`). The same should hold for underlying forms.
- **Economy filters; it is not a source.** It sees only present-day forms. History supplies the differences. Economy decides which are kept. (Related prior work checked on 2026-12-29 in `architecture.md`: Mielke 2008 calls phonologically active classes "historical residues" without a bit-length metric, and Itô & Mester 1999 state for Japanese that historically borrowed strata earn synchronic recognition only as far as they do work in the grammar.)

This does not say what the universal constraints are.

## Would Goldsmith agree?

Probably with most of it. **His chapter has not been opened here**, so this rests on search excerpts and general knowledge. (Opened on 2026-12-29 by a subagent: see `architecture.md`. The objection below is his, under the name "Universal Grammar is free grammar". The essay says nothing about history.)

- **Likely yes:** one universal measure, language-particular tiers, and no fixed list of tier types.
- **Likely objection:** "any tier is allowed" is not free. A grammar's length depends on the machine it is written for, and a rich stock of possible tiers can be hidden in that choice. It is the point of conclusion 1 in `economy.md`: some graph makes any finite-state constraint local, so the vocabulary has to be paid for.

## The link to Deleuze

The first wording was that tiers let us see active difference. The better wording is that **tiers are what active difference leaves behind**.

- A stratum captures and fixes a process. The process (sound change, contact, the pull of voicing on pitch) is the active part. The tier is its sediment.
- A contrast is not yet active difference. A plus/minus opposition is close to what Deleuze objects to: [Andrade 2021](https://doi.org/10.31977/grirfi.v21i2.2397) reports that in *Difference and Repetition* he credits Saussure with discovering difference in language, but faults reading it as opposition, and treats opposition as derived.
- So the evidence to look for is not a contrast sitting on a tier. It is **a difference that moves from one layer to another**, and outlives the layer it came from.

*A Thousand Plateaus*, chapter 3, was not read for this. Andrade was read in part, in Portuguese, and argues that Deleuze is unfair to Saussure.

## The case: Tsua

Tsua is a click language of Botswana (Kalahari Khoe). A root-initial H starts low after voiced and aspirated consonants and /h/, but not after nasals.

| Gǀui | Kua | Tsua | |
|---|---|---|---|
| ŋǁóē | ŋǁóē | ɡǁóē 'moon' | was nasal: H is **not** lowered |
| ɡǁuu, H-M | ɡǁuu, H-M | ɡǁuu 'chest', DH-M | was voiced: H is lowered |

The two Tsua onsets are now the same. The old nasal difference has left the consonant and survives as tone. In [Mathes 2014](https://www.isca-archive.org/tal_2014/mathes14_tal.pdf), 41 of the 214 roots where lowering is expected do not have it. Mathes links many of these, not all, to lost nasals or loans, and leaves open why lowering did not apply later.

**What the counts show.** Marking the exceptions costs 125.5 bits if each onset class has its own rate, and 147.0 with one rate for all (142.7 and 154.7 when the counts themselves are paid for). So the present-day onset helps. The counts do not say *what* the mark is: calling it a nasal, a tone or a flag costs the same per root. (The 2015 dissertation counts 212 roots, not 214, and gives 124.5 and 146.4.)

**What the test found** (`tsua.md`). Tone and a flag tie. An underlying nasal loses: it stores the same choice per root and needs an extra rule to remove the nasal. 11 of the 41 exceptions are predictable, since HH roots are never lowered. Whether the other 30 follow from the rest of the root is open, because the full root list is unpublished.

Uyghur, Cua and Khoekhoe have briefs of their own (`uyghur-prompt.md`, `cua-prompt.md`, `khoekhoe-prompt.md`), not run.

## Other languages that might qualify

What is wanted: a difference that has moved between layers and left a residue in present-day words, with published forms.

| Rank | Language | What moved | For | Against | Seen |
|---|---|---|---|---|---|
| 1 | **Cua** (Kalahari Khoe, Botswana; clicks) | Onset type into tone. Lowering became an inserted L, and the old L rose to a fourth height | Has exceptions **and** real alternations, which Tsua lacks | Very new, from one author; full data unread | [2027 LSA abstract](https://zachwellstood.com/assets/pdfs/wellstood_lsa2027_abstract.pdf) read; [2026 dissertation](https://escholarship.org/uc/item/2ss4m3zn), abstract only |
| 2 | **Uyghur** (Turkic) | A lost vowel contrast, \*/i/ against \*/ɯ/, into which suffixes a root takes | The rival analyses are already argued over: an abstract /ɯ/ or lexical marking. Parsed corpora are [public](https://github.com/connormayer/uyghur_corpora). Back suffixes became the default, and many rarer front roots have gone over to it | No clicks or tone; the vowel tier already has a known home | [Mayer, McCollum & Eziz](https://sites.socsci.uci.edu/~cjmayer/papers/cmayer_amccollum_geziz_issues_uyghur_phonology_revised.pdf), passages read |
| 3 | **Tsua** (Kalahari Khoe, Botswana; clicks) | Nasality into tone | Clearest cognate sets | No alternations; root list unpublished; 11 of 41 exceptions predictable | Mathes 2014, pp. 2–4, and parts of Mathes 2015 read |
| 4 | **Hungarian** *híd* stems | Probably a lost back vowel, into suffix choice | Well counted: about 7.8% of one-syllable neutral-vowel stems in a Google sample | The history was not checked here | [Hayes & Londe 2006](https://brucehayes.org/papers/HayesAndLonde2006_Hungarian.pdf), passages read |
| 5 | **Khoekhoe** (Khoe, Namibia; clicks) | Voicing into tone, apparently completely | The end point: consonant difference gone, tone difference kept | There may be nothing to price. But it has tone sandhi, and a search excerpt of Haacke's thesis mentions residual melodies; neither has been studied here | Haacke, as quoted in a book on Kora, read by a subagent |
| 6 | **siSwati** (Bantu; clicks) | Lowering without a lowering consonant | The mirror image of Tsua. Already in SPEC 7 | Traill 1990 refused access | snippet |

Kmhmu', Kurtöp, Afrikaans, Malagasy and Juǀ'hoansi came up in searches and were seen as snippets only.

**Order of work.** Cua best fits the entry rules in SPEC 7, if the dissertation gives full forms. Uyghur is the best place for a corpus-sized count. Tsua is the best illustration, but fails SPEC 7 as it stands, because its roots do not alternate. Khoekhoe is the control: if the change is finished, plain stored tone should win.

## What would make this wrong

- **Languages that keep costly distinctions which save nothing.** Then economy is not what keeps them.
- **The same few tiers turning up more often than economy, shared phonetics and shared history predict.** That would point to a universal list of tier types.
- **Residues that vanish as fast when they pay as when they do not.** Uyghur is a place to look, since the most frequent front roots kept their suffixes while many rarer ones did not.
- **For Tsua:** the exceptions turn out to be predictable from the present-day root. Then no difference has been stored, and the example fails. This holds for the 11 HH roots and is untested for the other 30 (`tsua.md`).

The second is the serious one, and no measurement here bears on it yet.

## How far to trust this

- The Tsua costs come from published counts by onset class and melody, not from a word list.
- The Deleuze and Goldsmith sections interpret texts that were mostly not opened.
- "Moved from nasality to tone" is Mathes's reconstruction. The tone did not change: these roots kept their H while others were lowered.
- No search was made for earlier versions of the proposal. No novelty claim.
