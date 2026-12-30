# What kind of object this project is

Written 2026-12-29. Follows `strata.md` and `meta-constraint.md`. This is a **reading**, with one small count. No theorem, no card. Each source in "The linguists" and "Sources" is marked *read*, *summary* or *memory*.

**Question.** The project says that a grammar's tiers and constraints are deposits of history, filtered by description length. The project is itself laid down over time, by agents and a person, one language after another, and published as it stands. Is that the same idea twice, or a coincidence? And does every part of the repository agree with it?

## The claim

> A theory of language can fix its stock or fix its measure. This one fixes the measure, charges for everything else, and dates what it charges for. So the grammars, the account of what a constraint may be, and the repository are the same kind of thing: deposits that stay while they pay.

It has three parts, and they can fail separately.

1. **About language.** Tiers, labels and constraints are left by history and kept by economy (`strata.md`).
2. **About the theory.** The account of what a constraint may be is also a deposit. It has a version log, and each version was killed by a language (`meta-constraint.md`).
3. **About the artifact.** The repository is built in an order, and the order matters. That is a property to measure, not to hide.

Part 3 is an **analogy** with part 1 until one measure governs both. Sound change in Tsua and the order in which agents read papers are different processes. What they share is the shape: contingent events supply distinctions, and a filter decides which stay. "What running it with agents adds" says what would turn the analogy into a test.

## The architecture

| Layer | Where | Fixed or deposited | What time does to it |
|---|---|---|---|
| Site | `site/` | Built from the rest. Never edited | Replaced whole at each build |
| Account | `lit/meta-constraint.md`, `lit/strata.md`, `lit/economy.md` | Deposited | Versions dropped and logged |
| Measure | `tools/score.py`, `tools/templates.py`, `tools/labels.py` | Fixed in form, dated, not to be tuned to a result | Should change rarely, and only for a reason that names no total |
| Grammars | `src/fsot/models.py`, written again in `checker/graphs.py` | Deposited. Rivals are kept side by side | A constraint or tier is added when forms are missed |
| Engine | `SPEC.md`, `src/fsot/`, `rust/` | Fixed in form: ranking, weights, finite memory | Spec first, small steps |
| Evidence | `evidence/<language>/forms.toml` | Deposited, by source, with the date it was read | One language at a time |
| Loop | `.claude/skills/`, the briefs in `lit/*-prompt.md` | Agents and one person | Enters, fits, audits, rebuilds |
| Log | git, the `killed` records, "Dead ends", the version table | Kept | Only grows |

Two things in this table do philosophical work.

- **The present state is a build product.** `MAP.md` says of `site/`: "Do not edit it." A test fails if it is out of date. Saussure's synchronic state, the language at one moment, has exactly this standing here: a snapshot computed from a process, which nobody may touch directly.
- **The fixed layers are thin and they are formal.** The engine fixes how constraints interact. The measure fixes how grammars are compared. Neither lists a feature, a tier or a constraint.

## Two ways to be universal

Chomsky (1965) separates *substantive* universals, a fixed stock of features and categories, from *formal* ones, conditions on the shape a grammar may take. (*Memory.*)

- **Fixed stock.** There is a list, and a language is a setting of it. Principles and parameters is literally feature flags. Classical OT is the same picture with a different switch: every language has the same constraints, and only the ranking differs.
- **Fixed measure.** There is no list. Any distinction may be proposed. It stays if it pays.

fsot keeps formal universals (the engine, M1 to M3) and denies substantive ones. That is the consistent position, and it should be said in those words.

**A third reading: Universal Grammar is what stratifies.** UG need not be a constraint set at all. It can be the apparatus that turns pressures into layers: what makes a tendency categorical, puts one demand above another, and keeps a distinction on a tier. Then the strata vary without a list and the stratifier is shared. In the table above it is the engine and the measure, the two layers that are fixed in form. This is the reading the project takes.

- **It is the split in Deleuze and Guattari's double articulation.** Settling and folding are general. What settles is not.
- **Mufwene says something close.** Universal Grammar names what similar minds working with similar materials have in common. It is a result, not a driver (2015, *read* by a subagent).
- **It parts from Goldsmith,** who wants UG to be an abstract object valid anywhere. An apparatus is a fact about one kind of animal.
- **It is not free.** Whatever lopsidedness the strata show across languages, the apparatus or the pressures must carry. See "What the theory cannot see yet".

**The fixed stock needs somewhere to stand outside every language.** Nobody has stood there. In practice the stock is whatever has been proposed for some language in some paper, which makes CON an archive with a theory of innateness attached. The Rutgers Optimality Archive is where it is kept. We are only admitting it.

**A count from our own grammars** (`lit/architecture/reuse.py`, 2026-12-29, statements as written in `tools/templates.py`, Tlingit counted once):

| | |
|---|---|
| Constraints with a statement, in 9 languages | 66 |
| Different names | 56 |
| Constraints whose statement an earlier language already had | 2, both `ident` |
| Names used in more than one language | 5: `anchor`, `ident`, `keep`, `ocp`, `spread` |
| Of those, names that mean the same thing everywhere | 0. `ident` has 4 statements in 6 languages, `ocp` 3 in 3, `keep`, `anchor` and `spread` 2 in 2 |

- **We share names and not constraints.** `ocp` in Bade bans an H starting right after an H. In Tsonga it bans two H elements side by side on the tone tier. In Bemba it bans any tone starting after a tone inside a word. This is Haspelmath's distinction in our own files: "OCP" is a *comparative concept*, a label the analyst uses to compare, and each language's `ocp` is a *descriptive category* of that language.
- **This is not evidence about language yet.** Each grammar was written fresh, with its forms in view, and nobody tried the old constraints first. The count shows our habit at least as much as it shows that languages differ.
- **Leave-one-language-out kill test** (`lit/architecture/old_stock.py`, 2026-12-29, 29 seconds). For each modelled language (Tlingit counted once via `tlingit-dictionary`), carry over every template statement from the other 8 languages by mapping donor surface tier to target surface tier and non-surface tiers injectively by label arity (trying all label bijections up to arity 3). Exhaustive over all legal GEN outputs for 7 languages; restricted candidate subsets (`<= 180` legal nearby graphs, giving an upper bound for old stock) for long Bemba and Kinyarwanda forms.

| Held-out language | Own fit | Pool (raw / distinct) | Old ≤ reach | Old best | Fewest native added | Candidates |
|---|---:|---:|---:|---:|---:|---|
| Western Bade (`derived-link`) | 23 | 38 / 23 | 23 / 23 | 17* | 3 / 8 (`edge`, `no_H_on_voiced`, `no_L_on_voiceless`) | exhaustive |
| Itunyoso Triqui (`foot`) | 20 | 19 / 14 | 12 / 20 | 10* | 6 / 8 | exhaustive |
| Tsonga (`depressor`) | 29 | 36 / 29 | 28 / 29 | 28 | 3 / 7 (`no_fusion`, `ocp`, `spread`) | exhaustive |
| Fuzhou (`one-step`) | 23 | 30 / 12 | 11 / 23 | 11 | 4 / 5 (all except `ident`) | exhaustive |
| Copperbelt Bemba (`bounded`) | 105 | 261 / 71 | 55 / 105 | 32* | > 2 / 14 (capped at k ≤ 2) | restricted |
| Paraguayan Guarani (`unstressed-target`) | 59 | 75 / 49 | 56 / 59 | 43* | 2 / 4 (`spread_from_vowel`, `spread_from_onset`) | exhaustive |
| Uyghur (`input-trigger`) | 59 | 56 / 36 | 59 / 59 | 55* | 1 / 6 (`velar`) | exhaustive |
| Tlingit, dictionary (`clash`) | 39 | 31 / 19 | 39 / 39 | 24* | 2 / 5 (`stem`, `closed`) | exhaustive |
| Kinyarwanda (`aga`) | 94 | 27 / 21 | 50 / 94 | 48* | > 2 / 14 (capped at k ≤ 2) | restricted |

  (*\* = greedy ranking lower bound when old-stock forms conflict; "Old ≤ reach" is an exact upper bound via Recursive Constraint Demotion on each form.*)
  **Verdict:** Mixed, and useful. The raw 2-of-66 reuse count *did* overstate independence: with arity-based renaming, old stock fits 28 of 29 Tsonga forms (Bade's voicing/faithfulness transfers directly) and 55* of 59 Uyghur forms (needing only `velar` to recover all 59). Yet **0 of 9 languages** are fitted completely by old stock alone, and the four structurally distinct systems (Triqui, Fuzhou, Bemba, Kinyarwanda) leave 40–52% of forms unreachable even individually. Generic faithfulness and local markedness transfer across languages; the language-specific processes driving each alternation still have to be deposited.
- **What the two views predict.** With a fixed stock, the number of different constraints levels off as languages are added, and a new language costs only a ranking. With deposits, it keeps growing. The growth curve is the measurable difference between the two philosophies.

## "Archimedean" cuts the other way

An *Archimedean point* is a place outside the world from which to move it. The fixed-stock view claims one.

In mathematics the word has a second meaning. An ordered group is *Archimedean* if enough of the smaller thing always outweighs the larger. Weights are Archimedean. Strict ranking is not: no number of violations of a lower constraint outweighs one of a higher. So no fixed weights reproduce a ranking on words of every length, though weights can copy it on any finite list (Prince 2007, Tesar 2007, both *read*; the point goes back to Prince and Smolensky). This is the project's main technical subject (C-001, C-008, C-010).

| Where | Kind of order | In the repository |
|---|---|---|
| Inside a word, ranked | Not Archimedean | OT. C-001, C-008 |
| Inside a word, weighted | Archimedean | HG. C-002, C-010 |
| Between grammars | Archimedean | Bits add up, so enough exceptions buy a rule (`economy.md`, "A harmonic grammar over ranked ones") |
| Between a fixed stock and the data | Not Archimedean | No number of forms buys a new feature |

- **So the view that claims the Archimedean point runs the non-Archimedean theory of evidence,** and ours is the reverse. Everything here has a finite price, including the labels we made up. The last row is a figure of speech with a precise core, not a theorem.
- **A stratum is a place where something has stopped being for sale.** That is the proposal in `novelty.md` that strict ranking is the formal mark of phonologization: pressures of speech trade off at finite rates, and a constraint that has come loose from its cause no longer trades.
- **Blocks are the general case.** Hahn's embedding theorem (*summary*) says that every totally ordered abelian group sits inside a stack of copies of the real numbers, one for each of its Archimedean classes, compared like words in a dictionary. Pure ranking and pure weighting are the two ends: every constraint its own layer, or all in one. Weighted inside a block and ranked between blocks is everything in the middle. The layers of the order are strata in the plainest sense.
- **The classification is Magri's, not ours.** His 2025 poster (*read*) shows that an order on violation vectors meets one natural axiom exactly when it is given by several weight vectors compared in dictionary order, with HG as one vector and OT as one per constraint. That is Hahn's theorem in content, without the name. Nobody was found calling strict ranking non-Archimedean, or citing Hahn, in the OT literature (five searches). The word is the only thing we add.

## What "Kantian" can mean here

On the usual reading Kant belongs to the other side: innate categories are the a priori, and Chomsky calls himself a rationalist. The sense that fits fsot is the *critical* one, and it has three parts.

1. **Reflecting, not determining.** In the third *Critique* (Introduction IV, *read*) a determining judgment has its universal already and files the case under it. A reflecting judgment has only the case and must find the universal. Setting parameters is determining. Finding the shortest grammar for the forms is reflecting.
2. **A rule judgment gives itself, not a law it gives to nature.** Section V (*read*) lists three maxims: nature takes the shortest way, it makes no leaps, and its many laws come under few principles. Kant calls the principle behind them transcendental, because no inquiry could start without it, and says in the same breath that it ascribes nothing to the object. It tells us how we ought to judge. Economy has that standing here. The guide says that economy did not build the grammars. Nothing in the repository says that a speaker minimises bits.
3. **A thin a priori, with a date.** What comes before the data is the measure, the machine and M1 to M3. All three are written down, and M1 to M3 have a version log. Reichenbach (1920) split Kant's a priori into "necessarily true" and "what makes the object of knowledge possible", and kept only the second, which can be replaced. Friedman (2001) calls the result a *relativized* a priori. (Both *summary*.)

The first *Critique* already has the pair that our files keep tripping over. Its three maxims of reason are to seek sameness under higher kinds, variety under lower ones, and continuity between them. Kant says that the quarrel between those who love unity and those who love variety is a conflict of maxims, not of facts (*read* in part). Fixed stock against deposits is that quarrel.

Two warnings come with it.

- **The measure is not innocent.** A grammar's length depends on the machine it is written for. `strata.md` guessed that Goldsmith would say so. He does, and he refuses the usual comfort that any machine will do in the long run. His answer is a procedure: groups propose machines, one is agreed, and the choice is revised as knowledge changes. That is an a priori with a date, reached from the other direction. At our sizes the choice of code is most of the answer: `score.md` has the Bade and Guarani verdicts flip at 0.42 and 1.21 times the price of a constraint. Only Finnish, with 91,636 words, is large enough for the code to wash out.
- **Deleuze's complaint against Kant is our own caveat.** He says that Kant traces the conditions of experience from experience and then calls them prior, and asks for conditions that generate what they condition (*summary*, from the Stanford Encyclopedia). `meta-constraint.md` says: "It was built from grammars we wrote."

## History lives in the ties

If economy always decided, history would not matter. Any learner would arrive at the same grammar from the same forms, and the path would leave no trace. So the thesis that a grammar is historical has a precise form:

> A fact about a grammar is historical to the extent that the measure is indifferent to it and languages differ on it.

The repository already has the two kinds of result.

| Result | Bits | Reading |
|---|---|---|
| Finnish: harmony classes against none | 33,500 saved for 67 | Decided. Any path gets there |
| Finnish: tier against states | 101 apart | Tie. The measure does not care which |
| Kinyarwanda: *-aga* against suffix length against tense | 8 to 12 apart, and it turns on one labelling decision | Tie |
| Tsua: a stored tone against a flag | Equal per root | Tie |
| Bemba: *word*, *last* or *noun* | Each can stand in for the others | Tie |

- **A tie is a finding.** It marks the room in which a language can simply keep what it was handed.
- **This places the Blevins and Kiparsky dispute.** Blevins: recurrent sound patterns come from recurrent sound change, so a synchronic constraint that restates them explains nothing. Kiparsky: some patterns never occur although change could produce them, so the grammar does some of the work. Where the measure decides sharply is Kiparsky's part. The ties are Blevins's.
- **The pun is free.** Deleuze and Guattari take "plateau" from Bateson (*read*): a stretch of sustained intensity that avoids any high point. A tie is a plateau in description length. Nothing rests on this.

## What the theory cannot see yet

**The price is blind to substance.** `tools/templates.py` charges the same for every label. So a constraint and its mirror image cost the same number of bits.

- **Checked** (`lit/architecture/mirror.py`, also in `tests/test_architecture.py`). Move every label to the next label of its tier and price the result. Of the 121 constraints stated in 16 analyses, 46 name a label and so change. All 46 keep their price exactly. This follows from the code, which pays log2 of the number of literals for a literal whichever one it is. It is exhaustive over our statements and says nothing about another code.
- **Example.** Tsonga `no_H_through_depressor` bans an H that runs on through a depressor onset: 20.40 bits. The same ban on an L: 20.40 bits.

**What that leaves out.** Given forms, the measure does choose, since the mirror constraint gets the Tsonga forms wrong. What it cannot say is which forms no language will ever supply. Kiparsky's fact is of that second kind: devoicing at the end of a word is common, voicing there is unknown, and the two constraints are mirror images. So this is a theory of how to choose a grammar for given forms. It is not yet a theory of which languages occur. **That is a shortcoming and not a feature.**

**It corrects "History lives in the ties".** A constraint and its mirror image are an exact tie. If languages went both ways, the direction would be historical. Where every language goes the same way, the tie is a hole in the measure. Our own files have the case: voiced onsets go with low pitch in Bade, in Tsonga and in Tsua. To the theory as it stands that agreement is a coincidence, which nobody believes. Hence the second clause in the statement above.

**The hole is old, and the list was invented to fill it.** The last chapter of *The Sound Pattern of English* (1968), "Epilogue and Prologue: The Intrinsic Content of Features", says that counting symbols cannot tell an expected rule from a bizarre one, because the count ignores what the features are. Chomsky and Halle's repair was markedness: a universal statement of which values are expected. OT's universal markedness constraints descend from it. So the stock we refuse is the standard patch for the hole we have just measured. Refusing it means owing another. (*Summary*: the chapter's title and Halle's 1967 account of it, from search results. The chapter was not opened.)

**Repairs that need no list.** Each puts the lopsidedness somewhere other than in a stock of constraints.

| Where | What it says | What it costs us |
|---|---|---|
| In speech | The pressures arrive lopsided. Voicing is hard to keep up at the end of an utterance, and a voiced onset lowers pitch. The stratifier fixes what it is given (Ohala, Blevins) | Kiparsky's objection stands: ordinary changes could still produce final voicing. And our evidence holds no pressures, only their sediment |
| In the stratifier | Some tendencies are easier to make categorical than others. A weak bias is enough, because transmission amplifies it (Culbertson and Kirby) | The price can no longer be flat. Each departure has to be stated, given a reason that names no total, paid for and dated. Goldsmith's rule applies: the apparatus is not free |
| In both | Kiparsky's own position, without his universals being a list | Both costs |

None of these is yet active in `tools/score.py`'s baseline, but a first minimal departure has been measured in `lit/architecture/mirror-pairs.md` and `lit/architecture/nonflat.py`: cataloging five classic typological mirror pairs and testing a dated, paid-for 1-bit (2:1) aerodynamic/perceptual polarity tilt. It cleanly breaks exact 0-bit ties before data (`no_H_on_voiced` 20.28 vs 21.28 bits; `no_H_through_depressor` 19.98 vs 20.98 bits) while leaving every existing rival-grammar verdict unchanged—though across only two tagged languages it saves 1.66 bits against ~77 bits of compiler cost, so flat pricing stays the baseline until a broader corpus justifies the prior.

## The linguists

| Who | What they say | What it does here | Where they would push back | Seen |
|---|---|---|---|---|
| **Goldsmith**, "Towards a new empiricism" (2007 draft, 2015 chapter) | The best grammar is the most probable one, which is the shortest in bits. Universal Grammar is a compiler for grammars, and its own length is paid for: he calls forgetting this the "Universal Grammar is free grammar" fallacy. Rival UGs compete on total bits over shared corpora, on one machine that the groups agree on. The winner is expected to change | The measure. The charge for templates. Indexing the result to the present state of knowledge | We have one set of templates and no rival, so nothing competes. And the essay calls its question the central one of *synchronic* analysis, and wants UG to be an abstract object valid anywhere. It cannot be cited for grammar as a historical product | *read*, both versions, by a subagent |
| **Goldsmith**, "Theory, Kernels, Data, Methods" (2010); **Goldsmith and Laks**, *Battle in the Mind Fields* (2019) | Phonology keeps "kernels": generalisations about particular languages that pile up, outlive frameworks and test each new one. In ideas, continuity is the rule; the ruptures are social | `evidence/` and the log. This is where his historical side is, and it is about the discipline, not about languages | | *read*: the paper, and the preface and chapter 1 in proof |
| **Mufwene**, *The Ecology of Language Evolution* (2001) and papers of 2002 and 2005 | A language is a species whose individuals are idiolects. Speakers rebuild a grammar from a pool of competing features. What the founders spoke leaves the most lasting mark, unless numbers or economics override it. A communal language is the observer's extrapolation. Markedness is relative to the options actually in competition | Rival grammars kept alive; evidence kept by source; the order of entry as something to measure; "old stock first" | "A language" has one file and one winner per input here. He rejects the view of a language as a set of forms, which is what `evidence/` holds. A volume he co-edited says description-length measures depend on the linguist's description and do not help when descriptions compete (about how complex a language is, not about choosing grammars) | *read* in part: the book's pp. 1–10 and index, the two papers; the 2008 book from a review |
| **Blevins**, *Evolutionary Phonology* (2004) and "Natural and Unnatural Sound Patterns" (2008) | Recurrent sound patterns come from recurrent sound change, by way of the listener. Phonetic explanation should be segregated from grammatical description (2008, pp. 1, 20); grammars make no formal difference between natural and unnatural patterns, and she cites Lezgian final voicing (Yu 2004; 2008, p. 16) against universal bans | `strata.md`: history supplies, economy filters | A markedness constraint that restates a sound change puts phonetics inside the grammar. Most of ours could be that. Unlike Kiparsky, she would treat our flat price as a virtue rather than a hole | 2008 *read* in full (pp. 1–5, 16–20); 2004 book *summary* |
| **Kiparsky**, "The amphichronic program vs. Evolutionary Phonology" (2006) | Explanation runs both ways. Several ordinary changes could produce voicing at the end of a word, and no language has it, so a grammar must be ruling it out | The sharp verdicts | He names revived historicism, which gives history priority in explanation, as his opponent. That is us, and the ties are not an answer to final voicing. See "What the theory cannot see yet" | *read*, preprint |
| **Hyman**, "Phonologization" (1976); **Ohala**, "The listener as a source of sound change" (1981) | Hyman: a by-product of speech that every language has, such as lower pitch after a voiced consonant, becomes a rule of one language. Outliving the trigger is a second step, which he calls phonemicization. Ohala: change starts when a listener takes a by-product at face value | Bade and Tsonga are the first step, with the trigger still there. Tsua is the second. Khoekhoe may be the end | SPEC 7 admits only categorical alternations, so we see the sediment and never the settling. And `novelty.md` says "phonologization" where Hyman's second step is meant | Hyman *summary* (his own 2008 retrospective); Ohala *read* in part |
| **Mielke**, *The Emergence of Distinctive Features* (2008) | Features are learned from sound patterns. Of 6,077 classes in 549 languages, about a quarter cannot be stated in any of three feature theories. He calls classes "historical residues" in so many words | M5. **And the residue half of `strata.md` is his**, without a price | Our "given" labels are a linguist's classes | *read* |
| **Haspelmath**, "Pre-established categories don't exist" (2007); on comparative concepts (2010) | Categories have to be set up language by language. What crosses languages is a yardstick the analyst builds | The count above: shared names, no shared constraints | He argues that categories are particular, not that they are historical. And he would ask why our templates, which are yardsticks, are priced as if real | 2007 *read*; 2010 *summary* |
| **Hopper**, "Emergent Grammar" (1987) | Grammar is never a finished system. It is always provisional and comes out of talk | The site as a build product | He says plainly that he does not mean origins or history. His claim is about real time. Cite him for "never finished" only | *read*, pp. 139–142 |
| **Coseriu**, *Sincronía, diacronía e historia* (1958) | A language is a historical object. The state is not what comes first, and change does not need a special cause | `site/` against `git log` | | *summary* (López Serena 2023) |
| **Lass**, "How to do things with junk" (1990) | Material left without a job when its system collapses can be put to a new one | Tsua: nasality gone, the split kept as tone | | *summary*, first page |
| **Weinreich, Labov and Herzog** (1968) | Structure is not the same as uniformity. Orderly variation is part of what a speaker knows | Tlingit's two sources kept apart | The engine gives one winner. Guarani's reported variation is not modelled | *read*, through a summariser |
| **Itô and Mester**, "The phonological lexicon" (1999) | The layers of the Japanese lexicon come from borrowing. They say that as a record of etymology the layers would be of little interest, and count only as far as they do work in the grammar | **The closest published statement of "kept while they pay"**, for one language and without a price. Not cited in `economy.md` or `strata.md` | Their layers are nested, core to periphery. Ours are whatever pays | *read*, pp. 63–65 |
| **Kirby and others** (2015); **Culbertson and Kirby** (2016) | Structure comes from a trade between being compressible, which learning imposes, and being expressive, which use imposes. Weak biases are enough, because transmission amplifies them | The mechanism `strata.md` lacks: how a filter on present-day forms acts through time | Compression alone gives degenerate languages. Our measure has no term for expressiveness | 2015 *summary*; 2016 *read*, through a summariser |

**"The Mufwene and Goldsmith camp" is ours to argue. Nobody has published it.** No joint work was found, neither cites the other in the texts opened, and no one groups them in print. They disagree on a point that matters here. Goldsmith defends a linguistics of the forms themselves, which takes no stand on psychology. Mufwene rejects that conception outright and builds on idiolects. What they share is an attitude: the data come first, an abstract entity carries the burden of proof, and a rich inborn grammar explains little. They do not share a method. Goldsmith measures and Mufwene counts populations.

**fsot needs both, and each supplies what the other lacks.** A measure with nothing to choose among is idle, and a population with no measure has no selection. Goldsmith has no history of languages and Mufwene has no price. The project's claim is the join, and neither of them makes it.

## What running it with agents adds

**1. Discovery and evaluation come apart, and that is Chomsky's own doctrine.** *Syntactic Structures* (pp. 50–53, *read*) calls it unreasonable to ask a theory for a procedure that finds the grammar from the data, and asks only for one that says which of two grammars is better. So the standing of a grammar does not depend on who or what proposed it. He adds that neither the theory nor a grammar is fixed for all time, and that if grammars were measured by length, evaluation would be trivial. We have handed discovery to a machine he says tells us nothing about language, and kept his evaluation procedure. Goldsmith's morphology learner (2001) is built the same way: heuristics propose, and a change is kept only if the description gets shorter. He says the weight rests on the measure and not on the heuristic, and in 2015 that with a good measure the discovery device matters less.

**2. The proposer is not neutral.** A language model is a deposit of what linguists have written. When an agent reaches for `ocp`, the tradition is speaking. This fits the thesis, since no analyst stands outside history. But the measure cannot see it, and M5 lets it in free: a label the source gives costs nothing. The repository treats the analyst as the theory treats the learner, handed distinctions and charged only for new ones. The theory also says that a handed distinction must pay to stay. So should a given label.

**3. Fit turns into prediction only through time.** `STATUS.md` says "a fit and not a prediction" of every model, correctly. A project that runs in time has a way out that a finished analysis does not. Code each new form with the grammar as it stood before the form was read, then update. The total is still a description length: the *prequential* or predictive form of MDL, due to Dawid and to Rissanen in 1984 (Grünwald's tutorial, section 2.6.4, *read*). It is a prediction at every step. Two cautions from the same source: the estimate must be smoothed or one surprise costs infinitely many bits, and the guarantees assume data that the model class can produce. A third, from *memory*: the total depends on the order of the data. For us that is the point, since it is how the order of entry gets a price. Call the rule **old stock first**: a new language is priced under the frozen constraints and templates before anything is added, and the surprise is recorded.

**4. History can be run again.** Gould asked what would happen if the tape of life were replayed, and held that it would come out differently each time (*summary*). The standard reply, Conway Morris's, is that evolution converges. Linguistics cannot do that with a language. We can do it with the analysis: enter the same languages in another order and see what the constraint stock and the meta-constraint look like at the end. This gives "universal" a meaning that needs no faith:

> Universal is what survives every order of entry. Historical is what depends on the order.

Mufwene's Founder Principle predicted that Bantu coming first shaped the meta-constraint. **Tested** (`lit/architecture/replay.py`, `lit/architecture/replay.md`, 2026-12-29):
- **Constraint stock replay (4 orders):** Total cumulative native deposits converge within a narrow band — **47** (actual), **50** (Bantu-first), **51** (non-Bantu-first), **52** (reverse), out of 75 — while local transfer shows sharp Founder Principle effects: Bade before Tsonga gives Tsonga 21/29 prequential reach and 3 new deposits, whereas Bantu-first (Kinyarwanda + Bemba before Tsonga) gives Tsonga **0/29** and 6 new deposits. Structural kinship (Bade's 2-tone + 3-laryngeal structure) beats genetic family.
- **Exact meta-constraint replay (all $9! = 362{,}880$ permutations):** Corrects the Bantu-first guess. All five core pressures (`M1`, `M2`, `M4`, `M5`, `program_fallback`) have median discovery step **2** (`P(step <= 3) = 76–88%`), and even in non-Bantu-first order all arrive by step 2 (Guarani + Uyghur). Moreover, `P(M2 before M5) = 0.0%` across all 362,880 orders because every non-Moreton language also carries a made-up label. What *is* founder-contingent is the engine apparatus (`contour_tier`, `owner_links`, `majority_rule`: median step 5) and `derived_only_faith` (step 1 actual vs. step 6 non-Bantu).

**5. One principle at three levels.**

| Level | Cheap repair | What polices it |
|---|---|---|
| A word list | List the exception | Bits: a rule beats two or more exceptions (`economy.md`) |
| A grammar | Add "unless …" to a constraint | M4, and the price of the clause |
| The account | Add a condition to rescue one constraint | The skill's rule: do not |

Lakatos has names for the cheap repairs (*summary*). *Exception-barring* narrows a claim until the counterexample falls outside it. *Monster-barring* redefines a term so that the counterexample no longer counts. Bemba `noun_end` is the first: "nouns hold back" was killed by *kafúndisha*, and "not built from a verb" was added. `STATUS.md` says so and calls the rule tentative. Lakatos also complains that the finished deductive style hides the conjectures and refutations by which a theorem and its concepts were reached. The version log is his heuristic style, kept on purpose.

## Deleuze and Guattari, revised

The guide's note stands. Four things to add.

- **We use chapter 3 against chapter 4.** "The Geology of Morals" gives us strata. "Postulates of Linguistics" rejects four things: that language is informational, that its abstract machine needs nothing outside it, that it has constants which make it one system, and that it can be studied only as a standard language (*read*). Our measure is information theory, and our engine is a machine of constants. The defence on the first: the bits measure the deposit, not the message. They say how much structure a stratum has, and nothing about what speech is for. There is no defence on the third, only a smaller target: we have constants of form and none of stock.
- **We are turning their word.** For them a stratum is a capture, something to be loosened. We use it with approval, for what a grammar keeps. The guide's note half says this.
- **Their linguist is Labov.** Under the third postulate they take his side against Chomsky: variation is systematic and belongs inside the grammar, not in a pragmatics outside it. Then they go further than he did, to continuous variation. On that point they would side with Mufwene against our engine.
- **Their other linguist is Hjelmslev,** for the grid of expression and content, form and substance. Double articulation is their own account of how any stratum forms, by settling and then folding, and they do not credit it to him. An earlier draft of this note did.
- **Minor languages, major sources.** Every form here comes from a printed grammar, the most standardising thing that can happen to a language. Keeping the two Tlingit sources apart is the one place we refuse it.

## Where the repository disagrees with itself

Audit of 2026-12-29, updated with repairs applied the same day:

| Place | What it said or did | Why that clashed | Smallest repair | Status |
|---|---|---|---|---|
| `meta-constraint.md` | M1 to M3 "are meant to be universal" | The same file logs dropped versions and says the account was built from our grammars | Say "have survived 9 languages in one order". Keep "universal" for what survives replay | **Done** (`meta-constraint.md`) |
| `tools/labels.py`, M5 | A label the source gives is free | History's distinctions must pay to stay; the tradition's should too | Report for each given tier whether it is forced or saves bits (`lit/architecture/given_audit.py`: of 21 `GIVEN` non-surface tiers, 10 are forced, 10 save bits, and 1—`kinyarwanda/syllable`—is completely idle in the model) | **Done** (`given_audit.py`) |
| `tools/templates.py` | One set of templates, "paid for once", so it never decides anything | Then the vocabulary is outside the economy, which is the fixed-stock position in small, and Goldsmith's "free grammar" fallacy | Compare against a leaner Moreton-local 3-template set (`lit/architecture/rival_templates.py`): the leaner set saves 3–8 bits on the 5 simpler languages, but the 6-template set wins overall by 9,301 bits (including +105 bits compiler overhead) because 17 constraints otherwise fall back to program pricing | **Done** (`rival_templates.py`) |
| `models.py`, `STATUS.md` | When a constraint was added, and for which forms, is in prose and comments | The order of deposit is the main fact about a deposit | Structured deposit registry in `tools/deposits.py` (tested in `tests/test_architecture.py`), wired into `tools/dashboard.py` | **Done** (`tools/deposits.py`) |
| `STATUS.md`, `next-language` | Every fit is "a consistency check" | A project in time can predict; we did not use it | Added **Old stock** prequential step to `.claude/skills/next-language/SKILL.md` and `tests/test_language_log.py` (Round 2+), plus leave-one-language-out test (`old_stock.py`) | **Done** (`next-language`, `old_stock.py`) |
| SPEC 7, rule 1 | "A phonetic tendency is not enough" | Only finished strata get in. The stage the thesis is about is shut out | Kept rule 1 for `entry_kind = "model"` and opened `entry_kind = "cline"` for diachronic clines in `SPEC.md` and `tools/evidence.py` | **Done** (`SPEC.md`, `evidence.py`) |
| The engine | One winner per input | Variation is the normal state (Labov, Mufwene). Guarani's and Uyghur's are dropped | Added optional `variation` field in `SPEC.md` and `tools/evidence.py` so reported variation is recorded (no engine change yet) | **Done** (`SPEC.md`, `evidence.py`) |
| `evidence/` | One folder per language | The unit that the sources give is the source. Tlingit and Min already split | Stated in `SPEC.md` §7 that each folder is a source | **Done** (`SPEC.md`) |
| `tools/templates.py` | Every label costs the same | Then a constraint and its mirror image are equally expected, and they are not equally found | Catalogued 5 mirror pairs and priced a dated 1-bit polarity tilt (`lit/architecture/mirror-pairs.md`, `nonflat.py`); flat pricing kept as baseline because 2 tagged languages do not yet pay the ~77-bit compiler cost | **Measured; open** |
| The site | Showed only the present state | The thesis is that the present state is the least of it | Added interactive architecture diagram, `note-architecture` essay, stratigraphic deposit column, and per-rule deposit dates on grammar pages | **Done** (`dashboard/`) |
| The guide, "Deleuze" note | Admitted divergence on Chomsky | Did not say that postulate 1 rejects information as such or that we turn "strata" | Updated `deleuze` note in `dashboard/notes.toml` | **Done** (`notes.toml`) |

None of these was a bug. Each was a place where the code was more Archimedean than the prose. The **order-of-entry replay** (`lit/architecture/replay.py`, `lit/architecture/replay.md`) and the first **`cline` dataset** (`evidence/tsua/forms.toml`, 40 forms from Mathes 2014/2015 showing 15 unavoidable clashes even with every present-day tier) are now in the repository. What remains open is primary-source reading of the paywalled *summary*/*memory* references in `lit/novelty.md` and testing a non-flat prior once more languages carry tagged polarity constraints.

## Known already

Searched on 2026-12-29 by a subagent. "Not found" is a search result with the number of queries, not proof.

| Part of the claim | Closest published work | Standing |
|---|---|---|
| Classes and features are residues of history | Mielke 2008 (*read*), in those words. Bach and Harms 1972, "How do languages get crazy rules?" (*summary*), is the oldest form: history leaves it and a simplicity-seeking learner keeps it | **Known** |
| A layer left by history counts only if it does work now | Itô and Mester 1999 (*read*) | **Known**, for Japanese, without a price |
| Tiers found from data, with no list of tier types | Gouskova and Gallagher 2020; Jardine and McMullin 2017 (*summary*) | **Known**, without history or price |
| Grammars and constraint sets chosen by description length | Rasin and Katzir 2016; Goldsmith and Riggle 2012 | **Known**, without history |
| All of these together: tiers priced in bits against the attested history of real languages, with no list of tier types | Not found after 11 queries | **No claim yet.** This is the row to search properly |
| Deleuze and Guattari's strata applied to phonology, OT or constraints | Not found after 9 queries. DeLanda 1997, part 3 (*summary*, from reading notes), treats a thousand years of language history as a material process, leaning on Labov and Zellig Harris, with no formal grammar. Lecercle 2002 (*summary*) is about pragmatics and style | **No claim yet** |
| Agents that write and revise OT or HG analyses from published data, kept running | Not found after 8 queries. Nearest: an agent that codes Grambank features from 25 grammars, once (AutoTypologist, EMNLP 2026, *summary*). Grambank, WALS, PHOIBLE, Glottolog and the Grammar Matrix have fixed or hand-built categories. None revises its own category set as evidence comes in | **No claim yet** |
| A resource whose own revision history is part of what it claims | Living reviews and versioned catalogues keep versions as bookkeeping. Chang's "epistemic iteration" (2004, *summary*) is the nearest idea in philosophy of science: knowledge that corrects its own starting points. Not found as a claim about a database, after 4 queries | **No claim yet.** Thin search |

## What would make this wrong

- **Replay converges.** If every order of entry ends with the same constraints and the same meta-constraint, the artifact is not historical in any interesting sense, and part 3 of the claim is decoration.
- **Old stock suffices.** If a new language can be fitted from constraints already in the repository at little extra cost, the count above was our habit, and the fixed stock looks better than we say.
- **The mirror pairs go both ways.** If languages turn out to split on final voicing, or on which onsets lower pitch, the price is right to be flat and the shortcoming above is not one. Kiparsky looked for final voicing and found none.
- **The ties break.** If more data or a better code decides tier against states, or *-aga* against counting, then economy does more than filter and "history lives in the ties" loses its examples.
- **The measure is the theory.** If verdicts keep turning on the code, as Bade and Guarani do now, then "fixed measure" names a choice we have not made yet.

The second can be tested this week, on Cua or Uyghur.

## How far to trust this

- The count is one script, not in CI, over statements that we wrote. It was not checked by a second program. The same goes for `lit/architecture/mirror.py`.
- That languages agree on which onsets lower pitch rests on three of ours. That final voicing is unknown is Kiparsky's claim, and Blevins disputes his readings of the cases.
- "Seen" in the table of linguists is what was opened on 2026-12-29, by subagents, not by a person. Nothing marked *summary* or *memory* should be quoted.
- The Kant is three ideas used as a frame, not exegesis. "Regulative" is his word in the first *Critique* and in section IX of the third, not in the sections cited.
- "Read through a summariser" means a subagent's fetch tool condensed the page. Treat it as a summary.
- No search was made for earlier statements of "history lives in the ties", old stock first as a rule for grammar writing, or replay as a test for universals. No novelty claim for those.
- The Archimedean table's last row is rhetoric. The first three are the content of C-001, C-002, C-008 and C-010.

## Sources other than the linguists

Checked on 2026-12-29 by a subagent. Page numbers are from the copies it opened.

| Source | Used for | Seen |
|---|---|---|
| Kant, *Critique of Judgement*, Introduction IV and V (Bernard's translation, 1892) | Reflecting judgment; the three maxims | *read* |
| Kant, *Critique of Pure Reason*, Appendix to the Transcendental Dialectic | Maxims of reason; unity against variety | *read* in part |
| Reichenbach 1920; Friedman, *Dynamics of Reason* (2001) | The relativized a priori | *summary* |
| Deleuze, *Difference and Repetition* | Tracing the transcendental from the empirical | *summary* |
| Deleuze and Guattari, *A Thousand Plateaus*, chapters 1, 3 and 4 (Massumi's translation, an online copy) | Plateau; strata and Hjelmslev; the four postulates and Labov | *read* |
| Chomsky, *Syntactic Structures* (1957), pp. 49–56 | Discovery, decision and evaluation procedures | *read* |
| Chomsky, *Aspects* (1965) | Substantive and formal universals | *memory* |
| Chomsky and Halle, *The Sound Pattern of English* (1968), chapter 9 | The symbol count ignores what features are | *summary* |
| Lakatos, *Proofs and Refutations*, chapter 1 and appendix 2 | Exception-barring, monster-barring, the deductivist style | *summary* |
| Dawid 1984; Grünwald, "A tutorial introduction to the MDL principle", section 2.6.4 | Prequential coding | *read*: Dawid's first pages, the tutorial section |
| Hahn's embedding theorem | Ordered groups as stacks of Archimedean layers | *summary* (an encyclopedia) |
| Magri 2025, SCiL poster; Prince 2007 (ROA-943); Tesar 2007 (ROA-939) | Orders between OT and HG; weights cannot copy ranking exactly | *read* |
| Gould, *Wonderful Life* (1989) | Replaying the tape | *summary* |
