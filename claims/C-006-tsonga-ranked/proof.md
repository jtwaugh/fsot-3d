# C-006: the strictly ranked Tsonga grammar is finite-state

**Theorem.** Let G be the grammar `_tsonga()` in `src/fsot/models.py`, with the ranking anchor >> no_fusion >> ocp >> no_H_through_depressor >> spread >> no_contour >> ident. The relation that pairs each input with all its optimal outputs is rational. A transducer with 915 states computes it.

The proof is a finite computation (`certify.py`). This file says what is computed and why it is enough.

## Setting

G compiles to a finite product with states Q (17 of them), start state 0, and arcs q --a:o/c--> q', where a is an input symbol, o an output symbol and c a vector of 7 violation counts. Every arc reads one symbol and writes one symbol: there is no epenthesis and no deletion. Every state may end a word. The next state and c are determined by (q, a, o). So a candidate, an input word with an output word, is exactly one path from 0, and its cost is the sum of its vectors. Vectors are compared lexicographically, highest-ranked constraint first. This order is total and is preserved by adding a vector to both sides. An output is optimal if no output of the same input costs less.

## The capped automaton T_K

Fix K >= 1. T_K is a deterministic automaton on inputs. A state of it, called a cost map, is a partial map from Q to vectors with entries in [-K, K]. The start state is {0: 0}. To read a from state V, take every arc q --a:o/c--> q' with q in V and give it the value V(q) + c. Let N(q') be the least value over arcs into q'. An arc is *tight* if its value is N(q'). The next state sends q' to N(q') - min N, with each entry cut off to [-K, K]. There are finitely many such maps, so T_K is finite.

A path of G is *accepted* if each of its arcs is tight at its step and it ends at some q with V(q) = 0, where V is the last state of T_K. A finite-state transducer whose states are the pairs (V, q) follows exactly these paths, so the relation R_K of accepted (input, output) pairs is rational.

If an input has any output, R_K gives it at least one. Some q in the last state has V(q) = 0, because the minimum was subtracted. Every state in a map was reached by a tight arc from the map before it, so an accepted path can be traced back to 0.

Cutting off can make R_K wrong. The next step decides whether it does.

## The check

Build a finite graph P_K that follows, for the same input, an accepted path y and any path z of G. A node is (V, q, p, b): the state of T_K, the states of y and z, and whether z has used an arc that was not tight. An edge reads one a, moves y along a tight arc and z along any arc of G, and has weight (cost of z's arc) - (cost of y's arc). Keep only the pairs (V, q) from which y can still be accepted. 

The walks of P_K from (start, 0, 0, no) to nodes with V(q) = 0 are exactly the pairs (accepted path y, path z) for the same input, and the weight of a walk is cost(z) - cost(y).

If several edges join the same two nodes, the program keeps only the least. This is safe: every walk it removes weighs at least as much as a kept walk through the same nodes, so 1 and 2 below hold for all walks if they hold for the kept ones.

**Claim.** R_K is exactly the optimal relation if, for every walk ending at a node (V, q, p, b) with V(q) = 0,

1. its weight is >= 0, and
2. its weight is > 0 if b holds or V(p) is not 0.

*Proof.* By 1, no output of the same input costs less than an accepted one, so accepted outputs are optimal. Conversely let z be optimal for an input. That input has an accepted y, and y is optimal by the first part, so the walk for (y, z) has weight 0. By 2, z used only tight arcs and V(p) = 0, so z is accepted. ∎

## Deciding 1 and 2 over infinitely many walks

For each node x, compute the coordinates of a lower bound L(x) one at a time.

- Let P^1 = P_K. At stage k, let d_k(x) be the infimum of the k-th coordinate over walks in P^k from the start node to x. It is an integer, or -inf if a negative cycle can be used on the way.
- P^(k+1) keeps the nodes with finite d_k and the edges u -> x with d_k(u) + (k-th weight) = d_k(x).
- L(x) = (d_1(x), d_2(x), ...), ending at the first -inf.

**Lemma.** Let W be the weight of a walk from the start node to x. If the first nonzero coordinate of L(x) is positive, then W > 0. If L(x) has seven coordinates, all 0, then W >= 0.

*Proof.* By induction on k: if W agrees with L(x) in the coordinates before k, then the whole walk lies in P^k. For k = 1 there is nothing to show. Suppose it lies in P^k and its k-th coordinate equals a finite d_k(x). Every node u on it then has finite d_k, since otherwise d_k(x) would be -inf. Every edge on it is kept, since a walk that attains the minimum at x attains it at each node on the way. So it lies in P^(k+1). Hence at the first coordinate where W differs from L(x), W is larger, because there the walk lies in P^k and d_k(x) is an infimum over such walks. If L(x) begins with zeros and then a positive number at coordinate m, then W either differs from L(x) before or at m, and is larger there with zeros before it, or agrees up to m. Either way W > 0. If L(x) is all 0, W is 0 or larger at its first nonzero coordinate. ∎

A component that falls forever does no harm below a positive one. This happens here: at K = 2, 574 nodes have a -inf, each after a positive coordinate or at a node where y cannot stop. It is also why summing the constraints with fixed weights would not decide the question.

`certify.py` reports a failure at a node with V(q) = 0 if the first nonzero coordinate of L is negative (or -inf), or if L is all 0 and b holds or V(p) is not 0. No failures means that 1 and 2 hold.

## Result

A pair (V, q) is useful if an accepted path can pass through it. These are the states of the transducer.

| K | cost maps | useful pairs (V, q) | nodes | edges | failures |
|---|---|---|---|---|---|
| 1 | 263 | 489 | 3,866 | 426,482 | 1,324 |
| 2 | 515 | 915 | 7,274 | 814,421 | **0** |
| 3 | 936 | 1,610 | 12,834 | 1,481,256 | **0** |

So R_2 is the optimal relation on words over G's input alphabet. Legal inputs are a regular subset, and decoding symbols to graph slots is letter by letter, so the map on Tsonga inputs is rational too. ∎

## What this does not show

- A rejected K proves nothing: a larger K may pass. For majority rule (C-001), which is not finite-state, every K must be rejected, and K = 1, 2, 5, 20, 80 are.
- It is about this ranking of this grammar. It gives no general condition on constraints.
- 915 is the size of this construction, not of the smallest transducer.
