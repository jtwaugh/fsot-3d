# An economy principle for strata and states

Written 2026-12-23. Follows `odd-constraints.md`. This is a **proposal**, with a few computed checks. Nothing here is a theorem, and no proof or card exists.

**Question.** Drawing more structure on the graph can make a constraint local. So can giving its machine more states. When is each worth it?

## Conclusions

1. Some graph always makes a finite-state constraint local: write the machine's state on every slot. So "it is local on some graph" says nothing by itself. What needs justifying is the vocabulary of the graph.
2. Added strata come in two kinds. **Derived** strata can be computed from the rest of the graph, and are states under another name. **Lexical** strata carry information the graph lacked.
3. Proposed principle: choose the grammar with the smallest total of labels, states and unexplained forms, in bits. A shared stratum is paid for once, a constraint's private states each time.
4. On the four Kinyarwanda misses this rejects listing exceptions, and **cannot choose** between marking *-aga* and counting suffix moras.
5. This puts a weighted (harmonic) grammar over grammars on top of a ranked (OT) grammar over words. The guess that this explains why languages rank, because rankings are cheaper to pick out than weights, is **killed** in its general form.
6. Kinyarwanda tone cannot be stated on the tone tier alone as coded, but syllables or morphemes would each be enough to tell the forms apart. Five of the other languages (Tlingit in both datasets) also force at least one extra tier.
7. On 91,636 Finnish words a harmony tier saves about 33,500 bits for 67, but the same dependency as states costs only 101 bits more. The principle picks the harmony classes, not tiers over states. See `finnish.md`.
8. So economy justifies distinctions, and only sometimes tiers. History supplies the distinctions and economy filters them. `strata.md` states this, with languages to test it on.

## Derived and lexical strata

**Derived: the span.** `to_om` and `reach_radical` add up distance and have no window. Draw a span instead: it starts at the first object marker (or at a radical H), ends where the stem H (or the radical) begins, and each slot in it costs one mark. Every condition now looks at two neighbouring slots at most.

- Exactly one span labelling passes the local checks, and its cost equals the original, for both constraints. Tested on all 72,315 candidate outputs of the 94 forms (those with no `one_each` violation), and on every word of up to 6 moras with morphemes in order, a radical, and any placement of root and suffix H. No disagreement.
- The span label is the machine's state drawn on the graph. It saves nothing until several constraints use it.

**Lexical: *-aga*.** Leave out the `marker` row, which was added later to state this rule. Then `5L-2` and `18-2` have the same input rows, and only `18-2` ends in *-aga*. No machine reading those rows can tell them apart, however many states it has. This shows the label is new information, not that it is needed: no two of the 94 forms have the same input rows and different outputs.

So states and strata compete directly only when the stratum is derived. A lexical label competes with another generalisation, or with a list of exceptions.

## Which strata the forms force

Drop a tier from the input rows and look for two forms that become the same but have different outputs. Any grammar that sees only the remaining rows and gives one output per input must miss one of them, whatever its constraints, ranking or weights. "Must miss" is the fewest forms such a grammar can miss. This is exhaustive over the entered forms and every set of tiers, with the surface tier always kept.

| Language | Forms | Surface tier alone must miss | All tiers must miss | Smallest sets of extra tiers that do as well as all |
|---|---|---|---|---|
| Kinyarwanda | 94 | 7 | 0 | syllable, **or** morph |
| Copperbelt Bemba | 96 | 10 | 0 | syllable, vowel, and word, last **or** noun |
| Paraguayan Guarani | 59 | 21 | 0 | onset and stress |
| Tlingit, dictionary | 40 | 15 | 1 | morph |
| Tlingit, Crippen | 18 | 3 | 1 | morph |
| Tsonga | 29 | 4 | 0 | laryngeal |
| Western Bade | 23 | 4 | 0 | laryngeal |
| Triqui, Fuzhou, Taiwanese, Xiamen, Mixtec | 59 | 0 | 0 | nothing shown |

- **Kinyarwanda needs something besides tone, but not a particular tier.** Syllables alone or morphemes alone remove every clash. In five of the seven clashes the stem starts on the same mora, and the third mora is an object marker in one word and the second half of a long tense vowel in the other (`5H-2`, `19Hs-1`). Either tier shows that. Using both has to be argued from economy.
- **Bemba needs three extra tiers and Guarani two**, given the tiers on offer. For Bemba, *vowel* and *last* were added on 2026-12-28 to fit forms the model missed, and so was *noun*; *word*, *last* and *noun* can stand in for each other here. Without those three tiers the count was 1, with syllable and word.
- **Phrase (Bemba, Bade) and domain (Guarani) are not forced.** They may still make a grammar shorter.
- **The five languages with no clash show almost nothing.** Only 6 of their 59 forms, all Triqui, share a surface-tier input with another form, so the rest could not have clashed.

Limits:

- The result is about the rows as coded. A richer input on the surface tier could remove a clash without a new tier. In Guarani the nasal row leaves out nasal consonants, so part of what "onset" supplies is nasality.
- The Tlingit labels were added after the forms were read, to state a model. On 2026-12-28 *tú* was moved to the other stem label and *áa-náx̱* entered in full, which took the dictionary's row from 16 and 4 to 15 and 1.
- No clash does not mean a tier set is enough for any reasonable grammar. With all tiers only 2 of the 94 Kinyarwanda forms share an input (4 without `marker`).

## The test case

The grammar misses `15s-3`, `15l-3`, `19Hs-3` and `19Hl-3`, which keep a radical H on one mora. Each rule below adds one top-ranked constraint: a radical H covers one mora in the marked words.

| Option | Right | Rough cost in bits |
|---|---|---|
| List the four as exceptions | 90, and 4 listed | 41 to 56 |
| Mark words in *-aga* | 94 | 12 to 19 |
| Count three suffix moras with states | 94 | 15; 52 as a raw state table |

- **Exceptions lose.** Each costs 10 to 14 bits, so either rule pays for itself after about two.
- **Label against states is a tie.** The ranges overlap, and the order depends on how the rules are written down.
- **The 94 forms cannot settle it.** Both rules get all of them, and both were made after seeing the misses, so this is fit and not prediction.
- **What would settle it:** a tense without *-aga*, with a radical H, two object markers and three or more suffix moras. The label predicts that the H spreads, counting that it stays on one mora. The shortest verb `tools/rivals.py` builds is *tu ra ki mu bon an ir a*. No source gives it.
- **A third rule is harder to rule out.** Naming the focused past tense also gets all 94, and no verb in the known tenses separates it from the label (200 built, up to 14 moras).

Bits assume that a label and a state are equally dear. A label is learned once per morpheme, while a state is memory used in every word. If memory is dearer, rich graphs with simple machines win. That exchange rate is left open.

## A harmonic grammar over ranked ones

The candidates are grammars, the constraints are \*Label, \*State and \*Exception, and the exchange rates are weights.

- **The levels do different jobs.** The outer one sums over a corpus, so exceptions should gang up. The inner one judges one word, where OT says violations do not.
- **More data makes the outer level look ranked, one comparison at a time.** Take two fixed grammars that leave different shares of the forms unexplained. Fit beats size once the corpus is large enough, at any fixed exchange rate. How large depends on the pair. This is like [Biró's (2018)](https://www.birot.hu/publications/KK120-Biro.pdf) result for weights that approach a ranking, where the threshold depends on the input. Size decides only when fit ties, as for *-aga*.
- **It is never truly ranked.** By C-008, rescaling one constraint never changes a comparison only if the order is a ranking, and finite positive weights fail that. So asking whether *our* comparisons survive every exchange rate is a question about a finite list of grammars, not about the principle.

### Killed: rankings are always cheaper to pick out

The guess was that if a ranking fits, picking it out takes no more bits than picking out weights that fit, so an MDL learner would end up ranking.

There are two ways to count, and neither supports it:

- **Count distinct grammars.** On finite data weights can copy every ranking, so there are at least as many weighted grammars. Rankings then win by construction, which tests nothing.
- **Count the share that fits** (bits = -log2 of the share). This can fail, and does.

Smallest counterexample found: three constraints, where the loser violates A and B once each and the winner violates C once. A ranking fits if A or B is above C, which is 4 of 6 (0.58 bits). Weights fit if A + B > C, which is 3/4 of the simplex (0.42 bits). Ganging up helps.

It also fails on real models. Forms the models are known to miss are left out.

| Model | Ranking | Weights, uniform on the simplex | Weights, log-uniform 1 to 1000 | Cheaper |
|---|---|---|---|---|
| Tsonga | 6.98 | 4.92 | 5.99 | weights |
| Tlingit, dictionary | 4.91 | 4.17 | 4.64 | weights |
| Fuzhou | 2.58 | 2.58 | 2.59 | tie |
| Tlingit, Crippen | 2.26 | 2.59 | 2.36 | ranking |
| Western Bade, `derived-link` | 7.98 | 8.52 | 8.51 | ranking |
| Triqui | 8.24 | 9.11 | 8.32 | ranking |
| Guarani, `unstressed-target` | 2.00 | 3.58 | 3.14 | ranking |

Every ranking was tried. Weights are 300,000 random draws per cell; the rarest cell had 543 hits. Bemba and Kinyarwanda were not run.

What is left is a question: **which data make ranking the cheaper choice?** In the toy case it is cheaper when the winner is the one with more kinds of violation, and dearer when the loser is. Whether that explains the table has not been checked.

## How far to trust this

- The 12 to 56 bit figures come from codes chosen by hand. Trust the gap to the exceptions, not the order of the two rules.
- The state-annotation fact in conclusion 1 is textbook automata theory, stated from memory.
- The spans were checked against the independent checker's costs, with one program. They are not in the engine or `SPEC.md`.
- Scripts: `economy/drop.py`, `economy/span.py`, `economy/price.py` and `economy/weigh.py`, each under half a minute. They are not in CI.

## Known already

Two searches, summaries and snippets only.

- Scoring OT grammars by total description length is **known**: [Rasin & Katzir 2016](https://dspace.mit.edu/handle/1721.1/106917).
- Phonologically active classes as "historical residues" (**known**, without a bit price): Mielke 2008. Borrowed strata counting only where they do synchronic work in the grammar (**known**, for Japanese, without a bit price): Itô & Mester 1999 (see `architecture.md`).
- That richer representation buys simpler computation is **known**: discussed in [work on multi-input strict locality](https://lingbuzz.net/lingbuzz/005582/current.pdf). [Burness's thesis](https://ruor.uottawa.ca/bitstreams/3e080c5c-1c98-4d78-8533-0ca91218a1d7/download) warns that unrestricted tiers are too powerful.
- Not found, but barely searched: pricing strata and states in one currency, and the split between derived and lexical strata. No novelty claim until there is a proper search and a row in `novelty.md`.

## Next

1. Look in published work, or ask a speaker, for the Kinyarwanda verb that separates *-aga* from suffix counting (named above).
2. Test reuse: does one span or foot stratum serve constraints in more than one language?
3. Compute, for each pair of rival analyses we have, the exchange rate at which the choice flips.
4. Say which data favour ranking over weights.
5. Price a compound boundary, a lexical stratum, on the Finnish list.
6. Finish the Tsua depression exceptions. Priced from counts in `tsua.md`: tone and a flag tie, a nasal loses, and 11 of 41 are predictable. Whether the other 30 are needs an unpublished root list.
7. Do the same for Uyghur neutral roots, the fourth tone height in Cua, and lost voicing in Khoekhoe. The briefs are `uyghur-prompt.md`, `cua-prompt.md` and `khoekhoe-prompt.md`. Only Uyghur has a public corpus.
