# C-002: proof

Reviewed 2026-12-23 by a fresh agent: the theorem and its proof are correct as written. Four remarks were corrected afterwards.

**Setting.** A grammar as in SPEC 1, with `forbidden` empty. Every markedness constraint is strictly local: it counts occurrences of finitely many banned strings. Weights are positive rationals. Multiply them all by a common denominator, which changes no optimum, so that every cost below is a non-negative integer. Let D be the product machine of SPEC 2, with N states. If a string is banned by several constraints, count it once for each. Let

  B = sum over banned strings s of weight(s) * (|s| - 1).

**Theorem.** The relation {(input, optimal output)} is recognised by a finite-state transducer with at most N(B + 2)^N states, each arc reading at most one input symbol.

**Paths.** A candidate is a path in D from the start state. Each step uses a pair (i, o) of the table, reads i, writes o and moves D by o. Its cost is the faithfulness cost of the pair plus the markedness cost of writing o. Two facts are used:

1. The table has no states, D is complete and nothing is forbidden. So any sequence of pairs that can be followed from one state can be followed from every state, with the same faithfulness cost.
2. Every state is final, so every path is a complete candidate for the input it has read.

**Lemma (gap).** For any states p, q and any output u, writing u from q costs at most B more than writing it from p.

*Proof.* Let y and z be outputs that lead to p and q. Writing u from q costs the weighted number of occurrences of banned strings in zu that end inside u. Those that lie wholly inside u are counted equally from p. Any other starts in z and ends in u. An occurrence of s of that kind ends at one of the first |s| - 1 positions of u, so there are at most |s| - 1 of them. Their total cost is at most B, and from p the corresponding total is at least 0. QED

**Vectors.** A vector t gives each state of D a number in {0, ..., B} or infinity, with least entry 0. For a function v from states to costs, not all infinite, let cut(v) be the vector obtained by subtracting the least value low(v) and replacing every result above B by infinity. Let close(v)(r) be the least v(q) + c over paths from q to r that read nothing and cost c.

- The first vector is t_0 = cut(close(v_0)), where v_0 is 0 at the start state and infinity elsewhere. Costs are not negative, so its low is 0 and t_0(start) = 0.
- For a vector t and an input symbol a, let v(r) be the least t(q) + c over arcs from q to r that read a and cost c. The next vector is cut(close(v)). If v is infinite everywhere, no pair reads a, no input containing a has a candidate, and there is no next vector.

For an input x, let t_x be the vector reached and m_x the sum of the lows on the way.

**Claim.**

(a) If t_x(q) is finite, some path reads x, ends at q and costs m_x + t_x(q).

(b) Take an optimal path for an input xy, and a point on it where exactly x has been read. If the path is at q there and has cost d so far, then t_x(q) is finite and m_x + t_x(q) = d.

*Proof.* (a) holds by induction on x, because every finite entry comes from an actual path and `cut` only subtracts and deletes.

(b) Induct on the number of steps before the point. At the start, d = 0, t_0(start) = 0 and m = 0. Otherwise let the previous point be at q' with cost d', and let the step cost c. By induction the value at q' is exactly d'. If the step reads a symbol, then before the cut the new value at q is at most d' + c = d. If it reads nothing, q' and q belong to the same vector, which was closed before the cut, so again the value at q before the cut was at most d. It is not less than d, because it is the cost of an actual path to q, and a cheaper one could replace the start of the optimal path.

It remains to see that q is not cut. Suppose d > m_x + B. Some state q* has t_x(q*) = 0, so by (a) some path reads x, ends at q* and costs m_x. Continue it with the same pairs that the optimal path uses after the point (fact 1). By the gap lemma this costs at most B more than the original continuation. The new path reads xy and costs less than the optimal one, a contradiction. QED

**The transducer.** Its states are the pairs (t, q) with t a reachable vector and t(q) finite, starting at (t_0, start). Keep only cost-tight arcs:

- From (t, q) to (t', r), reading a and writing o, when t' is the next vector after t on a, with low m, the pair (a, o) takes q to r at cost c, and t(q) + c = m + t'(r).
- From (t, q) to (t, r), reading nothing and writing o, when the pair ("", o) takes q to r at cost c, and t(q) + c = t(r).

The final states are those with t(q) = 0.

*It accepts only optimal outputs.* Along any path from the start, the cost so far is m_x + t_x(q). So an accepted path for x costs m_x. By (b), an optimal path for x costs m_x + t_x(q) >= m_x at its end. So the accepted path is optimal.

*It accepts every optimal output.* By (b), every point of an optimal path has a finite entry equal to its cost, so every arc of the path is tight. At its end t_x(q) = 0, because by (a) the state with entry 0 gives a candidate for x of cost m_x.

There are at most (B + 2)^N vectors, and at most N states for each. QED

**Remarks.**

- Tightness only involves two neighbouring vectors, and t' is determined by t and a. So the vectors need no guessing. The only choice at each step is which pair to use, including whether to epenthesise before reading on.
- Once all weights are integers, the sizes of the faithfulness costs do not appear in the bound, and neither does the number of input symbols. Faithfulness weights still matter through the common denominator, which multiplies B.
- Epenthesis cycles of cost 0 do no harm to this argument. Some inputs, the empty one among them, then have infinitely many optimal outputs, but the relation is still rational. SPEC 1 rejects them for the engine's sake.
- B depends on the weights after scaling all of them, faithfulness included, to integers. Whether a dependence on the weights is needed is not settled here.
- Where strict locality is used: the gap lemma. For the three-state constraint of C-003 the gap is infinite. Where weighting is used: B is one number. Under strict ranking, two states can differ by a bounded amount in the top constraint while their accumulated costs on lower constraints differ without limit, so cutting does not leave finitely many vectors.
- `closure` drops states using the exact gap between each pair of states, not B, so its vector counts are not the ones here.

**With C-004.** G(p) has N = 2p - 1 and B = 3(p - 1) + 3p(p - 1)/2 = 3(p - 1)(p + 2)/2. So its map has a transducer with 2^(O(p log p)) states, and by C-004 it has none with fewer than 2^(p-1). An exponential size is sometimes needed, and for this family the two bounds differ only by a factor of order log p in the exponent.
