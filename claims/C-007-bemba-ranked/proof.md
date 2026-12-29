# C-007: the strictly ranked seven-constraint Bemba grammar is finite-state

**Theorem.** Let G be the grammar `_bemba()` in `src/fsot/models.py`, with the ranking keep >> bounded >> cross_word >> double >> ocp >> nonfinal >> spread. The relation that pairs each legal input with all its optimal outputs is rational. A transducer with 150 states computes it.

The method is the one in C-006's `proof.md`, and that file's claim and lemma are used here. The new step is that the grammar is first restricted to legal inputs. Without that step the certificate fails at caps 1, 2 and 3 (276, 464 and 758 failures).

## Legal inputs

G compiles to a finite product with 23 states. Its arcs read one input symbol and write one output symbol; there is no epenthesis or deletion. An input symbol other than # gives, for each tier, either nothing or a label with a mark that says whether its element starts on this slot or continues. A string over these symbols is *legal* if

1. the edge symbol # is its first symbol and occurs nowhere else, and
2. on every tier, an element that continues has the same label on the slot before.

By 2, no element continues on the first slot. The encoding of every input graph is legal, because an input may not begin with an open element. An illegal string such as "toneless, then H continuing" is not the encoding of any graph.

The legal strings and their prefixes are read by a finite deterministic automaton. Its state is "nothing read yet", or the label on each tier of the last slot. `legal(fg)` in `certificate.py` builds the product G' of G with this automaton: a state is (state of G, state of the automaton), and an arc of G is kept if the automaton can read its input symbol. G' has 24 states. Each candidate of a legal input is exactly one path of G' with the same cost, because the automaton is deterministic and looks only at the input. An illegal string that is not a prefix of a legal one has no path.

## Why C-006's argument applies to G'

That argument uses these facts, and all hold for G'.

- Each arc reads one symbol and writes one symbol. 
- The next state and the cost are determined by the state, the input symbol and the output symbol. So a candidate is one path, and its cost is the sum along it.
- Every state may end a word.
- Every legal input has a candidate, namely itself, since GEN may leave every slot unchanged.
- Costs are integer vectors compared lexicographically. The order is total and is preserved by addition. (C-006's lemma speaks of seven coordinates. Its proof works for any number.)

Some symbols cannot be read in some states of G'. This changes nothing. All states in one cost map have the same automaton part, since they were reached by the same input. If no arc can be taken, the capped automaton has no move, and the input is not legal.

So the claim and the lemma of C-006 hold for G': if `check` reports no failures at a cap K, the capped transducer accepts exactly the optimal outputs of every string that G' reads.

## Result

`python3 claims/C-007-bemba-ranked/certificate.py`

| Inputs | K | cost maps | useful pairs | nodes | edges | failures |
|---|---|---|---|---|---|---|
| legal | 1 | 78 | 95 | 576 | 13,481 | 158 |
| legal | 2 | 131 | 150 | 918 | 22,561 | **0** |
| legal | 3 | 217 | 243 | 1,508 | 37,369 | **0** |
| legal | 5 | 514 | 554 | 3,474 | 87,657 | **0** |
| every string | 2 | 193 | 272 | 1,678 | 45,220 | 464 |

A useful pair is (cost map, state of G') that an accepted output can pass through. These pairs are the states of the transducer. The start state must be made non-final, or the machine would also accept the empty string, which is not legal. No arc returns to the start state, so this changes nothing else. So at K = 2 it has 150 states and gives exactly the optimal outputs of legal strings. The strings that also satisfy extra conditions, such as words that nest inside phrases, are a regular subset, so the map is rational on them too. ∎

## Why the unrestricted check fails

At cap 1 the check fails on legal inputs too, so that cap is simply too small. At caps 2 and 3 only illegal strings can be to blame, because the check on G' has no failures there.

On illegal strings the costs of two outputs can cancel in a way that legal strings do not allow. Suppose H continues on a slot but the slot before is toneless. Leaving that slot toneless costs one `keep`. So does letting an H start earlier, on some toneless slot, and run on into it. When the constraints between `keep` and `spread` tie as well, the two outputs differ only in `spread` and below, and the `spread` gap can be any size. A cap that forgets the size can then choose wrongly. All the witnesses that random search found at caps 2 and 3 contained such a slot. This section explains the failures; the proof does not use it.

## The weighted version

With weights 200, 100, 60, 40, 20, 10, 1 the same check on G', with one cost per arc, has no failures at caps 200 and 400 (3,708 and 5,703 useful pairs). It fails at cap 120. The argument is unchanged, since integers are vectors of length 1. So this weighted grammar has a finite-state map on legal inputs as well.

## What this does not show

- Nothing is claimed about G on illegal strings. Failure at some caps does not show that the map there is not finite-state.
- It is about this ranking and these weights only. The Bemba model listed since 2026-12-28 has two more tiers and three more constraints, and is not covered.
- It says nothing about the 19 forms that the grammar gets wrong.
- 150 is the size of this construction, not of the smallest transducer.
