# Engine spec

The code in `src/fsot` implements this file. Change the spec first, then the code.

## 1. Grammars

- `pairs` maps `(input, output)` segment pairs to faithfulness violations. `""` on the input side is epenthesis, on the output side deletion. A pair that is missing is not available to GEN.
- Faithfulness is therefore a one-state machine. Context-sensitive faithfulness is out of scope for now.
- Each markedness constraint is a complete deterministic machine that reads only the output and adds violations. `banned(alphabet, *strings)` builds the strictly local ones: one violation per occurrence, overlaps included.
- `forbidden` lists output substrings GEN never produces. They cannot win and they cannot knock out other candidates.
- Violations are non-negative integers. A cycle of cost-free epenthesis is rejected, because it would tie infinitely many outputs.

## 2. Product

The markedness machines are intersected, keeping reachable states only. Every state is final.

**Size.** If every markedness constraint is built with `banned` and `forbidden` is empty, the product has exactly one state per distinct proper prefix of the banned strings, the empty prefix included. So it has at most 1 + the sum of (length - 1) states, however many constraints there are. The reason: the longest suffix of the output that is a proper prefix of some banned string fixes the state of every machine. This is the Aho-Corasick automaton that Siewert (2026) builds directly. With `forbidden`, or with constraints not built by `banned`, the bound does not apply as stated.

The bound is on the machine used for one input. It says nothing about the size of a transducer for the whole map (section 5, claim C-004).

## 3. Contenders

`contenders(g, word)` returns each violation profile that is optimal under at least one total ranking, with every output that has that profile. This is Riggle's algorithm: carry a set of profiles per state, extend it by one input symbol, close under epenthesis until nothing changes, and drop every profile that no ranking selects (recursive constraint demotion on its comparisons).

A profile that loses under every ranking among prefixes ending in the same state also loses after any shared continuation, so dropping it early is safe.

## 4. One grammar

`optimum(g, word, score)` returns the best score and all outputs that reach it. `ot(g, ...)` scores by a total ranking (lexicographic), `hg(g, ...)` by positive integer weights (sum).

## 5. Closure certificate

Read the input left to right and keep, for each state, the cost of the cheapest way to get there, relative to the cheapest state overall. If only finitely many such vectors are reachable, the grammar's optimal map is finite-state: a transducer can guess the next vector and state and follow only cost-tight arcs.

Pruning makes this useful. For states p and q, let `bound[p, q]` be the most any single output continuation can cost from q beyond its cost from p. If p already costs more than q by more than that bound, nothing optimal passes through p, so p is dropped. The bound is left out where it is infinite, and pruning is off when `forbidden` is used, because the two states might then not allow the same continuations.

When a score is a single number, as in HG, `closure` runs the same search on plain integers, and `bound` is computed on them too. This is only a faster path: it must return exactly what the general path returns, and the tests compare the two. The two share the grammar and the reasoning behind the bounds, so this does not count as a second implementation.

- `closed = True` is a certificate for that grammar. It has one implementation so far.
- `closed = False` only means the cap was reached. It is not a proof that the map is not finite-state.

## 6. Graph fragments

This module makes the multipartite graph fragment the object that constraints, inputs and outputs are written in. Strings appear only as a code for fragments, so sections 1 to 5 apply unchanged.

**Fragment.** A fragment has a timeline of `n` slots and a fixed set of tiers (tone, laryngeal, phrase, and so on). Each language says what a slot is: a mora, a syllable. A tier is an ordered list of labelled elements, and each element is linked to one or more slots. Tiers link to the timeline only, never to each other.

Version 1 is well formed when:

- every element covers a nonempty, unbroken run of slots;
- a slot has at most one element per tier;
- elements come in the same order as their slots.

So links on a tier cannot cross. A single shared timeline is needed because checking tiers in pairs is not enough once there are three.

**Open elements.** The first element on a tier may be open, meaning it continues from whatever is to the left. A fragment with no open element is a complete graph.

**Notation.** One row per tier, one cell per slot: `H` starts an element, `-` continues it, `.` is empty, and `-H` in the first cell is an open element. `H - L` is one H on two slots, then L. `H H L` has two separate H elements.

**Join.** `A + B` puts B after A. Each open element of B merges with the last element of A on that tier, which must reach A's last slot and carry the same label. Otherwise the join is undefined. Join is associative.

**Primitives.** A one-slot fragment is a primitive. Every fragment is the join of exactly one sequence of primitives, so fragments and legal primitive sequences are in one-to-one correspondence.

**Compiling to the engine.** Each primitive becomes one output symbol. Illegal neighbours go in `forbidden`. A left-edge symbol `#` stops a word from starting with an open element. Version 1 keeps the timeline: GEN may change the tiers named as `free`, but never adds or removes slots.

**Constraints.**

- `per_slot(f)`: violations from one input primitive and one output primitive. This covers faithfulness and links between tiers, such as H on a voiced onset.
- `banned_fragments(*F)`: one violation per occurrence of a fragment in the output. Tiers a fragment does not mention can hold anything.
- `banned_on_tier(tier, *patterns)`: one violation per run of labels that are consecutive on the tier, however many slots lie between or beneath them. This is local on the tier but not in the string code.

**Not modelled yet:** floating elements, two elements of one tier on one slot (contours), slot insertion and loss, links between tiers.

**What is and is not new.** Fragments that merge when joined, and string codes for non-crossing graphs, are published (`lit/novelty.md`). With only the first two kinds of constraint this is the string engine with a better alphabet. The open question is `banned_on_tier`: whether HG stays finite-state when constraints are local on a tier.

## 7. Evidence

`evidence/<language>/forms.toml` holds published data, never analyses. Models live in `src/fsot/models.py`. `tools/evidence.py` finds every language folder and runs each model for it.

**File.** `[language]` gives `name`, `family`, `slot`, `surface` (the tier that is compared), `source`, `read` and `[language.tiers]` (the labels allowed on each tier). Each `[[form]]` has:

| Field | Meaning |
|---|---|
| `id`, `page`, `gloss` | Where the form is and what it means |
| `printed` | Input and output as the source prints them |
| one row per tier | The input fragment, in the notation above |
| `out` | The attested label of each slot on the surface tier |
| `kind` | `applies` (the surface tier changes), `blocked` (a process could apply and does not) or `control` |
| `needs` | Anything version 1 cannot represent, such as `["contour"]`. The rows are then left out |
| `note` | Coding choices that the source does not settle |

`out` records labels only. Whether two adjacent H slots share one element is analysis, so any graph with the right labels counts as a match. If a ranking leaves several outputs tied, all of them must match.

**Runner.** For each form and analysis it reports pass, fail, or not modelled. For each analysis it also asks whether any ranking of the constraints fits every modelled form, and if none does, prints a conflicting set of forms from which none can be dropped. A model lists the forms it is known to miss. The runner exits with an error on malformed data, or when the misses differ from that list, so a new form that breaks a model shows up at once.

### Candidate languages

| Order | Language | Tiers that interact | Why | Source, and how it was seen |
|---|---|---|---|---|
| 1 | Western Bade (Chadic, Nigeria) | tone, laryngeal, phrase | Voiced onsets block H spreading and voiceless ones block L spreading. Many blocked forms | [Lee 2009, ROA 1027](https://roa.rutgers.edu/files/1027-0409/1027-LEE-0-0.PDF), citing Schuh 2002. Read. **Entered** |
| 2 | Itunyoso Triqui (Otomanguean, Mexico) | tone, mora | Leftward spreading over any distance. No contours if slots are moras | [DiCanio slides](https://www.acsu.buffalo.edu/~cdicanio/pdfs/Week3_syllables_tone.pdf). Read. **Entered, no model** |
| 3 | San Martín Peras Mixtec (Otomanguean, Mexico) | tone, mora, laryngeal | Breathy and glottalized vowels interact with tone; mora loss; opacity. Needs contours | [Eischens](https://beneischens.humspace.ucla.edu/PDFs/EischensPDA.pdf) (key passages read); [Eischens & Hedding 2024](https://www.cambridge.org/core/product/AB8020D3C5795E2C1E3C1FBB89F476B3/core-reader) (summary only). **Started, no model** |
| 4 | Tsonga (Bantu) | tone, laryngeal, prosodic edge | H spreads to the penult and is stopped by voiced, breathy and aspirated onsets | Lee 2009, section 4.2. Read |
| 5 | siSwati, Digo (Bantu) | tone, laryngeal | Depressor blocking; Digo also needs contours | Lee 2009, pp. 28–31. Read |
| 6 | Ngizim (Chadic) | tone, laryngeal, phrase | Close to Bade, but glottalized onsets block lowering too. Tests one changed constraint | Lee 2009, p. 120 n. 12. Read, no forms seen |
| 7 | Quiaviní Zapotec (Otomanguean, Mexico) | tone, laryngeal | Breathy voice goes with low and falling tone | [Chávez-Peón](https://ailla-legacy.lib.utexas.edu/sites/default/files/documents/Chavez_CILLA_V.pdf). Snippet |
| Control | Jalapa Mazatec (Otomanguean, Mexico) | none expected | Tone and phonation combine freely | [Garellek & Keating](https://pages.ucsd.edu/~mgarellek/files/Garellek_Keating_WPP_108.pdf). Snippet |
| Control | Kinyarwanda (Bantu) | none found | Has tone and a voicing process (Dahl's law), but no published interaction found | [Bennett](https://assets.cambridge.org/97811070/73630/excerpt/9781107073630_excerpt.pdf), excerpt read |

### Choosing more languages

A language must have all of these:

1. A categorical alternation in which one tier conditions another. A phonetic tendency is not enough. Controls are the exception: there the tiers must be shown to be independent.
2. Published input and output forms, with page or example numbers.
3. Forms where the process fails to apply. Without them almost any spreading rule fits.
4. A source someone here has opened. Search snippets can nominate a language but not supply data.
5. Inputs that the source gives or that other forms of the same word show. An input we infer is marked in `note`.

Among those, prefer a language that:

- tests something no entered language does: a third interacting tier, contours, floating tones, tone changing the laryngeal tier, unbounded spreading, mora loss, opacity;
- has a published constraint analysis to compare against;
- comes from a family not yet entered, or is a near relative that differs in one respect;
- would tell two current models apart.

Leave a language out if its key forms rest on one unpublished handout that cannot be checked elsewhere, unless nothing else covers that gap. Western Bade is such an exception: Lee cites Schuh's handout, which has not been seen here.

**Adding a language.** Create `evidence/<language>/forms.toml` and run `python3 tools/evidence.py`. It checks the file and says "no model yet" until `src/fsot/models.py` has one.

## Changes from the 2018 code

- Epenthesis closure runs to a fixed point. The old matrix power dropped the remainder when halving, and lost contenders for machines with 6 or 7 states in a chain.
- The Kinyarwanda shape filter was hardcoded in the pruning step and applied to every grammar, leaving profiles with no outputs. It is now the `forbidden` option.
- Importing the library no longer starts an interactive prompt.
