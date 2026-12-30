# Engine spec

The code in `src/fsot` implements this file. Change the spec first, then the code.

## 1. Grammars

- `pairs` maps `(input, output)` segment pairs to faithfulness violations. `""` on the input side is epenthesis, on the output side deletion. A pair that is missing is not available to GEN.
- Faithfulness is therefore a one-state machine. Context-sensitive faithfulness is out of scope for now.
- Each markedness constraint is a complete deterministic machine that reads only the output and adds violations. `banned(alphabet, *strings)` builds the strictly local ones: one violation per occurrence, overlaps included.
- `forbidden` lists output substrings GEN never produces. They cannot win and they cannot knock out other candidates. It may also be a machine like a markedness constraint: then an output is never produced if it takes an arc with a violation.
- Violations are non-negative integers. A cycle of cost-free epenthesis is rejected, because it would tie infinitely many outputs.

## 2. Product

The markedness machines are intersected, keeping reachable states only. Every state is final.

**Size.** If every markedness constraint is built with `banned` and `forbidden` is empty, the product has exactly one state per distinct proper prefix of the banned strings, the empty prefix included. So it has at most 1 + the sum of (length - 1) states, however many constraints there are. The reason: the longest suffix of the output that is a proper prefix of some banned string fixes the state of every machine. This is the Aho-Corasick automaton that Siewert (2026) builds directly. With `forbidden`, or with constraints not built by `banned`, the bound does not apply as stated.

The bound is on the machine used for one input. It says nothing about the size of a transducer for the whole map (section 5, claim C-004).

## 3. Contenders

`contenders(g, word)` returns each violation profile that is optimal under at least one total ranking, with every output that has that profile. This is Riggle's algorithm: carry a set of profiles per state, extend it by one input symbol, close under epenthesis until nothing changes, and drop every profile that no ranking selects (recursive constraint demotion on its comparisons).

A profile that loses under every ranking among prefixes ending in the same state also loses after any shared continuation, so dropping it early is safe.

**Violation counts are never capped.** The step above needs addition to preserve the order, and a cap breaks that. The 2018 thesis caps every count at some n (Definition 3.16, the "localized violation semiring"), but with two or more ranked constraints that is not a semiring: addition does not distribute over the minimum. With cap 10 and the first constraint ranked higher, (9, 5) beats (10, 0); add (1, 0) to both and they become (10, 5) and (10, 0), so the order flips. Uncapped profiles do form a semiring. Section 4 relies on the same fact. Relative costs, as in section 5 and C-006, are a different matter: a cap there needs its own proof.

## 4. One grammar

`optimum(g, word, score)` returns the best score and all outputs that reach it. `ot(g, ...)` scores by a total ranking (lexicographic), `hg(g, ...)` by positive integer weights (sum).

## 5. Closure certificate

Read the input left to right and keep, for each state, the cost of the cheapest way to get there, relative to the cheapest state overall. If only finitely many such vectors are reachable, the grammar's optimal map is finite-state: a transducer can track the vector, which the input fixes, choose a pair at each step and follow only cost-tight arcs.

Pruning makes this useful. For states p and q, let `bound[p, q]` be the most any single output continuation can cost from q beyond its cost from p. If p already costs more than q by more than that bound, nothing optimal passes through p, so p is dropped. The bound is left out where it is infinite, and pruning is off when `forbidden` is used, because the two states might then not allow the same continuations.

When a score is a single number, as in HG, `closure` runs the same search on plain integers, and `bound` is computed on them too. This is only a faster path: it must return exactly what the general path returns, and the tests compare the two. The two share the grammar and the reasoning behind the bounds, so this does not count as a second implementation.

- `closed = True` is a certificate for that grammar. It has one implementation so far.
- `closed = False` only means the cap was reached. It is not a proof that the map is not finite-state. The ranked Tsonga grammar never closes in practice, yet it is finite-state: C-006 certifies it another way, outside the engine. For fragment grammars, restrict to legal inputs first (C-007): `closure` and C-006's check also run over strings that encode no graph.

The number of vectors can be exponential in the size of the product, and for some grammars so is every transducer for the map (C-004). So a grammar that is finite-state can still hit the cap, and raising the cap may not be practical.

## 6. Graph fragments

This module makes the multipartite graph fragment the object that constraints, inputs and outputs are written in. Strings appear only as a code for fragments, so sections 1 to 5 apply unchanged.

**Fragment.** A fragment has a timeline of `n` slots and a fixed set of tiers (tone, laryngeal, phrase, and so on). Each language says what a slot is: a mora, a syllable. A tier is an ordered list of labelled elements, and each element is linked to one or more slots. Tiers link to the timeline only, except that an element may also carry a link to its owner (see Owner links).

Version 1 is well formed when:

- every element covers a nonempty, unbroken run of slots;
- a slot has at most one element per tier;
- elements come in the same order as their slots.

So links on a tier cannot cross. A single shared timeline is needed because checking tiers in pairs is not enough once there are three.

**Open elements.** The first element on a tier may be open, meaning it continues from whatever is to the left. A fragment with no open element is a complete graph.

**Notation.** One row per tier, one cell per slot: `H` starts an element, `-` continues it, `.` is empty, and `-H` in the first cell is an open element. `H - L` is one H on two slots, then L. `H H L` has two separate H elements.

**Join.** `A + B` puts B after A. Each open element of B merges with the last element of A on that tier, which must reach A's last slot and carry the same label. Otherwise the join is undefined. Join is associative.

**Primitives.** A one-slot fragment is a primitive. Every fragment is the join of exactly one sequence of primitives, so fragments and legal primitive sequences are in one-to-one correspondence.

**Compiling to the engine.** Each primitive becomes one output symbol. Illegal neighbours go in `forbidden`, as a machine that remembers only the last label on each tier. A left-edge symbol `#` stops a word from starting with an open element. Version 1 keeps the timeline: GEN may change the tiers named as `free`, but never adds or removes slots.

**Large grammars.** With many constraints the product of section 2 can be too large to build, although one word uses little of it. `whole=False` leaves it out. `contenders` and `optimum` then compute arcs only when a word reaches them, and `optimum` does no pruning. The results are the same. `closure`, and anything else that needs every state, is not available for such a grammar, so nothing is known about its whole map.

**Constraints.**

- `per_slot(f)`: violations from one input primitive and one output primitive. This covers faithfulness and links between tiers, such as H on a voiced onset.
- `banned_fragments(*F)`: one violation per occurrence of a fragment in the output. Tiers a fragment does not mention can hold anything.
- `banned_on_tier(tier, *patterns)`: one violation per run of labels that are consecutive on the tier, however many slots lie between or beneath them. This is local on the tier but not in the string code.
- `correspondence(start, step, sees, end=None)`: a finite-state machine that reads the output together with a summary `sees(i)` of the input slot. It is needed when an output is judged against input material that may have moved, as in "each input tone must still be present somewhere". The summary becomes part of the output symbol. This is exact because every output slot stands on exactly one input slot, but it multiplies the alphabet by the number of summaries, so `sees` should keep as little as possible.

**Not modelled yet:** floating elements, more than two elements of one tier on one slot, slot insertion and loss, links between tiers other than owner links (below).

**What is and is not new.** Fragments that merge when joined, and string codes for non-crossing graphs, are published (`lit/novelty.md`). With only `per_slot` and `banned_fragments` this is the string engine with a better alphabet. What may be new is `banned_on_tier`: C-005 (reviewed) says that HG stays finite-state with it. Section 5 does not prune fragment grammars, so `closure` often hits its cap on them even when the map is finite-state.

### Owner links

Two elements that share a slot are related through that slot. When a tone moves, the relation to its morpheme is lost, and some constraints need it: a radical's H and a suffix's H may land in different places. A grammar may therefore name owner tiers, as in `owners = {"tone": "morph"}`. Each element on the first tier then has one extra link, to an element of the second tier, that does not go through the timeline and does not change when the element moves.

**Input.** The evidence does not change. An input element belongs to the element of the owner tier on the slot where it starts. There must be one.

**Notation.** The link is written on the label: `H@root` is an H that belongs to a root. In `H@root - -` over `om om root`, the H covers three slots and its owner is the third. The label names the owner's label only. If a word has two elements with that label, the link does not say which one is meant, so a grammar should give owner links only to labels that carry at most one tone per word.

**Compiling.** Linked labels are ordinary labels of the tier, so sections 1 to 5 apply unchanged. This is bookkeeping over a finite set, and adds no power to `correspondence`. What it adds is that a constraint can be stated on the link.

**Comparison.** `heard(tier)` gives the labels without their links. The evidence runner compares that with `out`.

**End of word.** `correspondence(start, step, sees, end)` may charge `end(state)` violations when the word ends. It is needed for "this tone was lost": until the word ends, the tone may still turn up. When a grammar has such a constraint, an input is coded with `#` at both ends.

### Contours

A grammar may name some tiers as contour tiers. On every other tier nothing changes, and with no contour tiers this is version 1. An input must name the same contour tiers as the grammar.

**Well formed.** A slot has at most two elements on a contour tier, in order, and their labels differ. The other two conditions stay. So only the first of the two can continue from the left, only the second can continue to the right, and links still cannot cross.

**Notation.** `/` separates the two elements in a cell. `H/L` starts both. `-/L` ends the element from the left here and starts L. `-H/L` in the first cell is the same with an open H. `H -/L H` is one H on slots 1 and 2, an L on slot 2, and another H on slot 3.

**Join and primitives.** An open element of B merges with the *last* element on A's last slot, under the same conditions as before. The state in `forbidden` is still one label per tier: the last one on the slot. Every fragment is still the join of exactly one sequence of primitives.

**Constraints.**

- `per_slot` and `correspondence` receive a contour tier's cell as a tuple of zero, one or two `(label, starts)` pairs in order.
- `banned_fragments` compares whole cells, so `H` does not match `H/L`. A ban that should also cover contours lists them.
- `banned_on_tier` reads both elements of a slot in order, so a pattern can be completed inside one slot.

**Evidence.** `[language]` gains an optional `contours`, a list of tier names. On those tiers a cell of a form's row, or of `out` on the surface tier, may be a contour. `out` still records labels only: `H/L`, never `-/L`.

**Cost.** With `k` labels, a contour tier has `2k²` nonempty cells instead of `2k`: 8 instead of 4 for two labels, 32 instead of 8 for four. This multiplies the output alphabet, so `closure` will hit its cap sooner.

**Checks.** `checker/` enumerates graphs with shared slots on its own, one element at a time. `tests/test_fragments.py` compares it with the primitives for all graphs up to 4 slots over two labels and 3 slots over three, and compares the winners under one of each kind of constraint on up to 25 sampled inputs of each length from 1 to 3 slots. C-005 was argued and tested for version 1 only, and does not cover contour tiers until its argument is redone and its kill tests are run on them.

## 7. Evidence

`evidence/<source>/forms.toml` holds published data, never analyses. The unit is a **source** (not a single idealized "language": where two sources disagree or print different forms, as in Tlingit and Min, each gets its own folder). Models live in `src/fsot/models.py`. `tools/evidence.py` finds every folder and runs each model for it.

**File.** `[language]` gives `name`, `family`, `slot`, `surface` (the tier that is compared), `source`, `read`, optional `entry_kind` (`model` by default, or `cline` for a diachronic cline entry; see below), and `[language.tiers]` (the labels allowed on each tier). Each `[[form]]` has:

| Field | Meaning |
|---|---|
| `id`, `page`, `gloss` | Where the form is and what it means |
| `printed` | Input and output as the source prints them |
| one row per tier | The input fragment, in the notation above |
| `out` | The attested label of each slot on the surface tier |
| `linked` | Optional. The surface tier of the output as a graph, in the notation above. Given only where the source prints the association lines. Its labels must equal `out` |
| `variation` | Optional. Alternate outputs or free variation reported by the source (a list of label strings or a short note). Not used by the single-winner engine, but recorded so attested variation is not dropped |
| `kind` | `applies` (the surface tier changes), `blocked` (a process could apply and does not) or `control` |
| `needs` | Anything section 6 cannot represent, such as `["slot loss"]`. The rows are then left out |
| `note` | Coding choices that the source does not settle |

`out` records labels only. Whether two adjacent H slots share one element is analysis, so any graph with the right labels counts as a match. `linked` keeps the source's own graph where it prints one, but the runner does not compare models with it. If a ranking leaves several outputs tied, all of them must match.

**Runner.** For each form and analysis it reports pass, fail, or not modelled. For each analysis it also asks whether any ranking of the constraints fits every modelled form, and if none does, prints a conflicting set of forms from which none can be dropped. A model lists the forms it is known to miss. The runner exits with an error on malformed data, or when the misses differ from that list, so a new form that breaks a model shows up at once.

### Candidate languages

| Order | Language | Tiers that interact | Why | Source, and how it was seen |
|---|---|---|---|---|
| 1 | Western Bade (Chadic, Nigeria) | tone, laryngeal, phrase | Voiced onsets block H spreading and voiceless ones block L spreading. Many blocked forms | [Lee 2009, ROA 1027](https://roa.rutgers.edu/files/1027-0409/1027-LEE-0-0.PDF), citing Schuh 2002. Read. **Entered** |
| 2 | Itunyoso Triqui (Otomanguean, Mexico) | tone, syllable | Leftward spreading over any distance. No contours if slots are moras | [DiCanio slides](https://www.acsu.buffalo.edu/~cdicanio/pdfs/Week3_syllables_tone.pdf). Read. **Entered** |
| 3 | San Martín Peras Mixtec (Otomanguean, Mexico) | tone, mora, laryngeal | Breathy and glottalized vowels interact with tone; mora loss; opacity. Needs contours | [Eischens](https://beneischens.humspace.ucla.edu/PDFs/EischensPDA.pdf) (key passages read); [Eischens & Hedding 2024](https://www.cambridge.org/core/product/AB8020D3C5795E2C1E3C1FBB89F476B3/core-reader) (summary only). **Started, no model** |
| 4 | Tsonga (Bantu) | tone, laryngeal, prosodic edge | H spreads to the penult and is stopped by voiced, breathy and aspirated onsets | Lee 2009, section 4.2, citing Baumbach 1987. Read. **Entered** |
| 5 | siSwati, Digo (Bantu) | tone, laryngeal | Depressor blocking; Digo also needs contours | Lee 2009, pp. 28–31. Read |
| 6 | Ngizim (Chadic) | tone, laryngeal, phrase | Close to Bade, but glottalized onsets block lowering too. Tests one changed constraint | Lee 2009, p. 120 n. 12. Read, no forms seen |
| 7 | Quiaviní Zapotec (Otomanguean, Mexico) | tone, laryngeal | Breathy voice goes with low and falling tone | [Chávez-Peón](https://ailla-legacy.lib.utexas.edu/sites/default/files/documents/Chavez_CILLA_V.pdf). Snippet |
| 8 | Tlingit (Na-Dene, Alaska and Canada) | tone, morph (class of stem and suffix) | An inflectional suffix takes the tone opposite to the last stem vowel, unless the stem is of a class that lowers instead. A test of tone acting on tone. The second tier holds classes of stem and suffix, not sounds, and which stems lower is a list, so it meets the first requirement below only loosely. `blocked` forms come from the dictionary only | [Crippen 2010 draft](https://tlingitlanguage.com/wp-content/uploads/2015/01/Grammar-of-Tlingit-Language.pdf); [Twitchell 2018 dictionary](https://tlingitlanguage.com/wp-content/uploads/2018/07/dictionary.pdf). Both read in part. **Entered** |
| 9 | Copperbelt Bemba (Bantu, Zambia) | tone, syllable, word, phrase, iphrase (intonational phrase), vowel (starts the word), last (last word), noun (a noun not built from a verb) | H spreads two or three moras. Syllable, word and phrase edges decide how far, and a following H can stop it. An initial vowel can lose its H when another word follows. No fully unchanged `blocked` form was found, because the first step of spreading almost always applies | [Bickmore & Kula 2013](https://repository.essex.ac.uk/11417/1/3736-7438-1-PB.pdf); [Kula & Bickmore 2015](https://repository.essex.ac.uk/14769/1/Kula___Bickmore_2015_Phonology.pdf), manuscript. Data sections read. **Entered** |
| 10 | Taiwanese and Xiamen Southern Min (Sinitic) | tone, phrase | The Min tone circle: before another syllable 55 → 33 → 21 → 51 → 55 and 24 → 33. The standard hard case for OT, because each output is itself an input that changes. The second tier is only phrase position, and no `blocked` form is entered | [Wee 2020](https://spilplus.journals.ac.za/pub/article/view/755/811); [Mortensen 2006](https://escholarship.org/uc/item/0sp1b9w8) for Xiamen. Data pages read. **Entered, no model** |
| 11 | Fuzhou (Sinitic, Min) | tone, vowel, word | Tone conditions the vowel: a non-final syllable with a rising-falling or falling-rising tone changes its vowel, others do not. Output tones are not compared, since a set has one surface tier | [Jiang-King 1996, ROA 266](https://roa.rutgers.edu/files/266-0698/266-0698-JIANG-KING-9-0.PDF). Data pages read, with phonetic symbols lost in the PDF. **Entered** |
| 12 | Paraguayan Guarani (Tupian) | nasal, onset, stress, domain | Nasality spreads left from a nasal vowel and from a nasal consonant. A stressed oral syllable stops it, and it does not leave or enter a suffix. First set with no tone | [Estigarribia 2020](https://discovery.ucl.ac.uk/10107709/1/A-Grammar-of-Paraguayan-Guarani.pdf); [Cabrera Sanchez 2023](https://escholarship.org/uc/item/75s541nd). Data pages read. **Entered** |
| 13 | Kinyarwanda verbs (Bantu) | tone, syllable, morph (kind of morpheme), marker (the ending *-aga*, or a focused past tense marker) | A radical or suffixal H moves left on to an object marker, by a count of moras and markers, and may cover three moras. The language of the 2018 thesis grammar, and the first set with the source's own graphs (`linked`). The third tier holds morpheme classes, as in Tlingit. The fourth is there to state rival rules, which `tools/rivals.py` compares. The inputs are constructed from the source's tables | [Goldsmith & Mpiranya](https://people.cs.uchicago.edu/~jagoldsm/Papers/kinyarwanda.pdf). Read. **Entered, one model, with owner links** |
| 14 | Cua (Kalahari Khoe, Botswana) | tone, laryngeal, morph (root class) | Clicks. Voiced and aspirated onsets and /h/ lower a following tone, with lexical exceptions, and the juncture morpheme changes the root's tone. Whether the tone change depends on the onset has to be checked before entering | [Wellstood 2027 abstract](https://zachwellstood.com/assets/pdfs/wellstood_lsa2027_abstract.pdf), read; [2026 dissertation](https://escholarship.org/uc/item/2ss4m3zn), abstract only |
| 15 | Uyghur (Turkic, China) | back (vowel), open (suffix vowel to fill), dorsal, raised (low vowel that comes out as *i* or *e*) | Backness harmony. Roots with only neutral vowels split since \*/i/ and \*/ɯ/ merged: most take back suffixes, some frequent ones front. An abstract vowel and a lexical mark are rival published accounts | [Mayer, McCollum & Eziz](https://sites.socsci.uci.edu/~cjmayer/papers/cmayer_amccollum_geziz_issues_uyghur_phonology_revised.pdf), sections 2, 5.1 and 5.2 read. **Entered** (forms with two attested outputs left out) |
| Cline | Tsua (Kalahari Khoe, Botswana) | tone, onset | Phonemicized stage of consonant-tone depression: nasal clicks merged into voiced clicks while high pitch survived on former nasal roots (`ɡǁóē` 'moon' vs `ɡǁuu` 'chest'). No synchronic alternation; entered with `entry_kind = "cline"` | [Mathes 2014](https://www.isca-archive.org/tal_2014/mathes14_tal.pdf) pp. 2–4 and [Mathes 2015](https://ling.auf.net/lingbuzz/002725) Tables 22–28, read from page images. **Entered (cline)** |
| Control | Jalapa Mazatec (Otomanguean, Mexico) | none expected | Tone and phonation combine freely | [Garellek & Keating](https://pages.ucsd.edu/~mgarellek/files/Garellek_Keating_WPP_108.pdf). Snippet |
| Control | Kinyarwanda consonants (Bantu) | none found | Has tone and a voicing process (Dahl's law), but no published interaction found | [Bennett](https://assets.cambridge.org/97811070/73630/excerpt/9781107073630_excerpt.pdf), excerpt read |

### Choosing more languages

A modelled source (`entry_kind = "model"`, the default) must have all of these:

1. A categorical alternation in which one tier conditions another. A phonetic tendency is not enough. Controls are the exception: there the tiers must be shown to be independent.
2. Published input and output forms, with page or example numbers.
3. Forms where the process fails to apply. Without them almost any spreading rule fits.
4. A source someone here has opened. Search snippets can nominate a language but not supply data.
5. Inputs that the source gives or that other forms of the same word show. An input we infer is marked in `note`.

**Diachronic clines (`entry_kind = "cline"`).** Rule 1 admits only finished strata. A source whose interest is a stage in a historical cline (such as Khoe: Bade/Tsonga with live triggers → Tsua with vanished triggers → Khoekhoe) may still be entered with `entry_kind = "cline"` under rules 2, 4 and 5, even without synchronic alternations or `blocked` forms, so the stages can be priced alongside modelled sources.

Among those, prefer a language that:

- tests something no entered language does: a third interacting tier, contours, floating tones, tone changing the laryngeal tier, unbounded spreading, mora loss, opacity;
- has a published constraint analysis to compare against;
- comes from a family not yet entered, or is a near relative that differs in one respect;
- would tell two current models apart.

Leave a language out if its key forms rest on one unpublished handout that cannot be checked elsewhere, unless nothing else covers that gap. Western Bade is such an exception: Lee cites Schuh's handout, which has not been seen here.

**Adding a language.** Create `evidence/<language>/forms.toml` and run `python3 tools/evidence.py`. It checks the file and says "no model yet" until `src/fsot/models.py` has one.

## 8. Rust port

`rust/` is a port of sections 1 to 5 with no dependencies. `fsot.native` calls it through `ctypes`, with the same arguments and results as `closure`, `optimum` and `contenders`. Constraints on fragments are Python functions, so section 6 stays in Python and hands over its compiled grammar.

The Python engine is the reference: the port must return exactly what it returns, `by_length` at a cap hit included, and the tests compare the two. The port follows the same reasoning, so **it is not a second implementation** in the sense of `CLAUDE.md`. It does not replace a check in `checker/`.

What it does differently, none of which may change a result:

- **Epenthesis is folded in.** The cheapest epenthesis between each two states is computed once and composed with the arcs of each input symbol. One input symbol is then one min-plus product.
- **Rankings become single integers.** A score of `d` numbers is packed into one integer, `w` bits per number, highest-ranked first. If every number stays within `2^(w-2)` in size, packed scores add, subtract and compare like the originals. The search bounds the numbers by (input length + 1) x (largest number on a composed arc) + (largest number in a pruning bound). When that no longer fits, it starts again with wider integers, and finally with one 64-bit integer per number.
- **Lengths are searched in parallel.** All vectors of one input length are expanded before the next, so the counts do not depend on the number of threads.

Scores must be linear in the violations, as those of `ot` and `hg` are: the port reads a score from its values on single violations. At most 16 numbers per score.

## Changes from the 2018 code

- Epenthesis closure runs to a fixed point. The old matrix power dropped the remainder when halving, and lost contenders for machines with 6 or 7 states in a chain.
- The Kinyarwanda shape filter was hardcoded in the pruning step and applied to every grammar, leaving profiles with no outputs. It is now the `forbidden` option.
- Importing the library no longer starts an interactive prompt.
