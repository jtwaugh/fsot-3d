# C-011: proof

Written 2026-12-23. Reviewed the same day by a fresh agent, who found no error in the Theorem or the corollaries. The Proposition is that reviewer's and was then checked here by hand; the repairs made after the review have not been re-read.

## Setting

A grammar compiles to a finite machine A (SPEC 2) with states Q, start state 0 and arcs p --a:o/c--> p'. Here a is an input symbol or empty, o is an output symbol or empty, and c is a cost in an ordered abelian group G. For HG with integer weights G is Z. For OT it is Z^n compared lexicographically. Every state may end a word. Costs of arcs are >= 0, but the proof uses only the next assumption.

An arc with a empty is an *insertion*. Assume that every cycle of insertions costs more than 0. SPEC 1 ensures this for OT and for HG with positive weights, because it rejects cycles with no violations.

A *candidate* for an input x is a path of A from 0 that reads x. It is an output together with an alignment, not only an output. Fix a regular set D of legal inputs. For x in D:

- Val(x) is the least cost of a candidate for x, undefined if there is none. The least cost exists: removing cycles of insertions only lowers the cost, and what remains is a finite set.
- P is the set of all optimal candidates of all x in D, as a set of words over the finite alphabet of arcs of A.

A *weighted automaton* U over G reads one input symbol per arc, and has start weights, arc weights and final weights in G. The value of an accepting run is the sum of its weights. U is *unambiguous* if every input has at most one accepting run, and *single-valued* if all accepting runs on the same input have the same value. U *computes* Val if x has an accepting run exactly when Val(x) is defined, and the least value of such a run is Val(x).

**Theorem.** These are equivalent.

1. P is a regular set.
2. Val is computed by an unambiguous weighted automaton over G.
3. Val is computed by a single-valued weighted automaton over G.

If U is an automaton as in (3), P has a nondeterministic automaton with at most |Q| |U| states.

(2) implies (3) at once.

## (3) implies (1)

Let U be as in (3). Every accepting run of U on x then has value Val(x). Keep only the states of U that lie on an accepting run.

For a path of A that has read x and stands at p with cost d, and a run of U that has read x and stands at s with weight u so far (start weight included), call d - u the *offset* of this visit to (p, s). Call the visit *good* if the path can be continued to an optimal candidate and the run to an accepting run, both on the same input xy.

**Lemma.** All good visits to (p, s) have the same offset.

*Proof.* Take two good visits, after inputs x and x', with path costs d, d' and run weights u, u'. In the first, let y be the rest of the input, e the remaining cost of the optimal candidate and f the remaining weight of the accepting run, final weight included. Then d + e = Val(xy) = u + f.

Now go to p along the second path and continue as in the first. This is a path that reads x'y, with cost d' + e. Go to s along the second run and continue as in the first. This is an accepting run on x'y with value u' + f. So x'y is in D, and by single-valuedness Val(x'y) = u' + f. Hence d' + e >= u' + f, that is, d' - u' >= f - e = d - u. Exchanging the two visits gives the opposite inequality. QED

Let pi(p, s) be this offset, for pairs that have a good visit. Build an automaton B over arcs of A:

- Its states are the pairs with a good visit.
- (0, s) is a start state if s has a start weight w and pi(0, s) = -w.
- An insertion p --/c--> p' gives (p, s) -> (p', s) if pi(p', s) = pi(p, s) + c.
- An arc p --a/c--> p' and an arc s --a/w--> s' of U give (p, s) -> (p', s') if pi(p', s') = pi(p, s) + c - w.
- (p, s) accepts if s has a final weight w and pi(p, s) = w.

*Every optimal candidate is accepted.* Let the candidate be optimal for x. Then Val(x) is defined, so U has an accepting run on x. Every visit along the two is good, so by the Lemma the offsets are pi. They satisfy all the conditions, the last because d = Val(x) = u + w.

*Every accepted path is optimal.* An accepted path comes with a run of U on the same input x, and by induction d - u = pi(p, s) at each step. At the end d = u + w, which is the value of an accepting run, so d = Val(x) and x is in D.

So B accepts exactly P. ∎

## (1) implies (2)

An optimal candidate never passes through the same state twice while only inserting. Otherwise, cutting out that cycle would give a cheaper candidate for the same input. So it has at most |Q| - 1 insertions in a row.

Cut each candidate in P into blocks: first the insertions before any input is read, then one block per input symbol, consisting of the arc that reads it and the insertions after it. Only finitely many blocks occur, and a candidate for x is a word of |x| + 1 blocks. Let P' be the set of these words. It is regular because P is.

Fix a linear order on blocks. Let K be the set of words in P' that are lexicographically least among the words in P' for the same input. Two words for the same input have the same length, and one automaton can read them in step, comparing their inputs and their order. So the set of words that have a lesser word in P' for the same input is regular, being a projection of a regular set of pairs. K is the rest of P', so it is regular too. It has exactly one word for each x where Val is defined.

Take a deterministic automaton for K. On each arc, replace the block by the input symbol it reads and give the arc the cost of the block. Turn the first block into a start state with that cost as its start weight; if several first blocks lead to the same state, make a copy of the state for each. All final weights are 0. An accepting run on x is the same thing as a word of K for x, because the automaton was deterministic. So there is exactly one accepting run if Val(x) is defined and none if not. Its value is the cost of an optimal candidate, which is Val(x). ∎

## From candidates to the map

Let R be the relation between inputs in D and their optimal outputs.

- **If P is regular, R is rational.** Replace each arc by its input and output symbols.
- **If GEN only substitutes, the converse holds.** Every arc then reads one symbol and writes one. A candidate is determined by its input and output, because the state of A depends only on the output. A rational relation between strings of equal length is a regular set of words over pairs of symbols, which is a standard fact. So if R is rational, P is regular.

**Corollary 1.** With substitution only, the map is rational if and only if Val has an unambiguous automaton.

With insertion and deletion, one output can have several alignments with different costs, and a transducer for R need not follow a cheapest one. So "substitution only" cannot simply be dropped:

**Proposition.** There is a grammar with deletion and one constraint I, and a regular set D of legal inputs, for which R is rational and P is not regular.

*Proof.* The pairs with cost 0 are r:R, s:c, s:(deleted), a:c, b:d, e:c, e:(deleted) and f:F. The pairs a:d and b:c cost one violation of I. The strings cc, dd, Rd and dF are banned from outputs. D is the set of inputs r s x e f with x in {a, b}* of even length 2k > 0.

The output is R, a middle in {c, d}*, then F. The bans make the middle empty or c(dc)^m, which has odd length. If s and e are both deleted, or neither is, the middle has length 2k or 2k + 2, which is even and positive. So exactly one of them is deleted, and the only possible output is R (cd)^k c F. Hence R is rational.

Let H be the number of positions where x differs from (ab)^k. If s is deleted, x is spelled (cd)^k, at cost H. If e is deleted, x is spelled (dc)^k, at cost 2k - H. So some optimal candidate deletes s exactly when H <= k.

Suppose P is regular. Then so is the set of x for which some optimal candidate deletes s. Intersect it with the words (ab)^i (ba)^j, i + j > 0. There H = 2j and k = i + j, so what is left are the words with j <= i. That set is not regular. ∎

With a single constraint HG and OT agree, so this covers both. D matters: on inputs with x of odd length the same grammar has two outputs that compete by majority. Whether there is an example in which every input is legal is open.

## Decidability for HG

**Theorem ([Almagor, Arbel & Sheinvald](https://arxiv.org/abs/2512.09484), ICALP 2026, Corollary 9, with Lemma 12 for start and final weights; not proved here).** Given a weighted automaton over Z with minimum as its sum, it is decidable whether some unambiguous automaton computes the same partial function.

**Corollary 2.** Given an HG grammar with positive rational weights and a regular set D of legal inputs, it is decidable whether P is regular. With substitution only, it is decidable whether the map is rational.

*Proof.* Scaling the weights to integers changes no comparison. Fold insertions into the arcs before them, or into the start weights, using the least cost of an insertion path between two states. This cost exists, because costs are >= 0, and is computable. Take the product with a deterministic automaton for D. The result is a weighted automaton over Z that computes Val. Apply their theorem, then the Theorem above, then Corollary 1. ∎

There is no locality condition on the constraints. C-003's grammar is a case where the answer is no, if C-003 (still a draft) is right.

**Corollary 3.** An HG grammar with positive rational weights and only one input symbol has a regular set P, so its map is rational.

*Proof.* Every min-plus rational series over a one-letter alphabet is unambiguous, for real weights. [Lombardy & Mairesse](https://arxiv.org/pdf/0709.3257) (p. 11, read by the reviewer) recall this without proof and credit Bonnier-Rigny & Krob, and Moller. ∎

## What this does not show

- **Nothing is decided for OT.** The Theorem holds for OT, but the decidability theorem is about integer weights, not lexicographic ones. Gerdemann & Hulden (2012) call the OT question open.
- Corollary 2 comes with no running time and no program. `closure` does not implement it.
- `closure` tests something stronger than (2): that relative costs, read from left to right, take finitely many values. A grammar can fail that and still satisfy (2). In `kill.py`, the grammar whose last input symbol chooses the track is such a case on its legal inputs: after a^i b^j, track A has cost j and track B has cost i (at weights 1 : 1), so the relative cost takes infinitely many values.
