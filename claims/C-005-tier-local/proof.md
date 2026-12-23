# C-005: proof

Checked on 2026-12-23 by a fresh agent, which found no error in the theorems, lemmas and corollaries. Its five wording points are fixed. No person has checked it yet.

The proof has two parts. Part 1 is the argument of C-002 in a general form: if no state can fall behind another by more than a fixed amount, the map is finite-state. Part 2 shows that graph fragments have this property, one constraint at a time. The new difficulty in part 2 is that a continuation that is legal after one output may be illegal after another. We repair it by changing its first slot only.

**Setting.** We use fragment grammars as in version 1 of SPEC 6, without contour tiers. Each output slot stands on one input slot. Fixed tiers are copied from the input. On a free tier, GEN may put any allowed cell in any slot, and whenever it may start an element labelled l it may also continue one. A cell may continue l only if the slot before carries l on that tier. Every constraint is a finite-state machine whose arcs give non-negative integer violations. Weights are positive rationals. Multiply them all by a common denominator, which changes no optimum, so that every cost below is a non-negative integer. From here on, weights are the multiplied ones.

An input is any word of input primitives. Some of these words are not graphs. The words that are graphs form a finite-state set, so restricting the theorems to them changes nothing.

## Part 1: a bounded gap is enough

Let D be the product of the machines of the constraints with the machine that remembers the last label on each tier. It has N states. Some arcs are missing, because some neighbours are illegal. A candidate for the input x is a path in D from the start state that reads x, one input symbol per step. Every state is final. For a state p and a word y of input symbols, let V(p, y) be the least cost of a path from p that reads y, or infinity if there is none.

**Theorem 1.** Suppose there is an integer B >= 0 such that, for every input x, all states p and q that can be reached by reading x, and every y with V(p, y) finite,

  V(q, y) <= V(p, y) + B.

Then the relation {(input, optimal output)} is recognised by a finite-state transducer with at most N(B + 2)^N states.

**Vectors.** A vector gives each state of D a number in {0, ..., B} or infinity, with least entry 0. For a function v from states to costs, not infinite everywhere, let low(v) be its least value, and let cut(v) be v minus low(v), with every result above B replaced by infinity.

- The first vector t_0 is 0 at the start state and infinity elsewhere.
- For a vector t and an input symbol a, let v(r) be the least t(q) + c over the arcs from q to r that read a and cost c. The next vector is cut(v). If v is infinite everywhere there is no next vector.

For an input x, let t_x be the vector reached, if there is one, and let m_x be the sum of the lows on the way.

**Claim.**

(a) If t_x(q) is finite, some path reads x from the start, ends at q and costs m_x + t_x(q).

(b) Take an optimal path for an input xy. If it is at q with cost d after reading x, then t_x exists, t_x(q) is finite and m_x + t_x(q) = d.

*Proof.* (a) Induct on x. Every finite entry comes from an actual path, and `cut` only subtracts and deletes.

(b) Induct on the length of x. For the empty word, d = 0 and q is the start state. Now let x = x'a, let the path be at q' with cost d' after x', and let its next step cost c. By induction m_x' + t_x'(q') = d'. So v is finite at q, and m_x' + v(q) <= d' + c = d. By (a) for x', the number m_x' + v(q) is the cost of an actual path that reads x and ends at q. If it were less than d, that path could replace the start of the optimal one. So it equals d, and m_x + (v(q) - low(v)) = d.

It remains to see that q is not cut. Suppose d > m_x + B. Some state q* has t_x(q*) = 0, so by (a) some path reads x, ends at q* and costs m_x. The rest of the optimal path costs V(q, y), which is therefore finite. By hypothesis V(q*, y) <= V(q, y) + B. So some path reads xy and costs at most m_x + V(q, y) + B < d + V(q, y), which is the cost of the optimal path. This is a contradiction. QED

**The transducer.** Its states are the pairs (t, q) with t a reachable vector and t(q) finite, starting at t_0 and the start state. There is an arc from (t, q) to (t', r) reading a and writing o when t' = cut(v) is the next vector after t on a, some arc of D from q to r reads a, writes o and costs c, and t(q) + c = low(v) + t'(r). The final states are those with t(q) = 0.

*Every accepted output is optimal.* Along any path from the start the cost so far is m_x + t_x(q). So an accepted path for x costs m_x. By (b) an optimal path for x ends at some state q with cost m_x + t_x(q) >= m_x.

*Every optimal output is accepted.* By (b) every point of an optimal path has a finite entry that gives its exact cost, so each of its steps is an arc of the transducer. At its end the entry is 0, because by (a) the state with entry 0 gives a candidate of cost m_x.

There are at most (B + 2)^N vectors and at most N states for each. QED

## Part 2: fragment grammars have a bounded gap

**The repair.** Let u and u' be two outputs for the same input x, both legal. Let w be a legal continuation of u, standing on the input y. We want to continue u' in nearly the same way.

For example, take one free tone tier, u = `H`, u' = `L`, and let w continue the H and then start an L. After u this gives `H - L`, but after u' there is no H to continue. So we start one: u' is followed by `H L`, which gives `L H L`.

In general, let w' be w with this change in its first slot: wherever that slot continues an element l on some tier and u' does not end in l on that tier, the element l is started instead. If w is empty, so is w'.

**Lemma 1.** The repaired continuation w' is legal after u', and it stands on the same input y. It differs from w only in the first slot, only on free tiers, and only by starting elements that w continues. In particular w and w' have the same label on every tier in every slot.

*Proof.* On a fixed tier u and u' are both copies of x, so they end in the same label. Hence whatever w continues there can be continued after u', and nothing changes. On a free tier the changed cell is one that GEN allows, and a started element is legal after anything. So the first slot is legal after u'. Every later slot is legal after the one before it, because legality depends only on the labels before it, and those are the same in w and w'. QED

**Carry-over.** For a constraint C, write C(w | u) for the number of violations that w adds after u, that is, the violations of uw minus those of u. We say that C has *carry-over at most K* if

  C(w' | u') <= C(w | u) + K

for all x, y, u, u', w as above. So K bounds how much worse the repaired continuation can be, however long it is.

**Theorem 2.** If every constraint C of a fragment grammar has carry-over at most some finite K_C, then the relation {(input, optimal output)} is rational. Theorem 1 applies with B = sum of weight(C) * K_C.

*Proof.* Let p and q be states reached by reading x, along outputs u and u'. Let w be a cheapest continuation from p that reads y. By Lemma 1, w' can be followed from q and reads y. Its cost is the weighted sum of the numbers C(w' | u'), which is at most V(p, y) + B. So V(q, y) <= V(p, y) + B. QED

**Lemma 2.** These constraints have finite carry-over.

1. `per_slot(f)`: K is the largest amount by which f can rise when some continuing cells of the output primitive on free tiers are changed into started ones, with the same input primitive (0 if it never rises). If f looks only at the labels of the output cells, whatever it reads in the input, K = 0.
2. `banned_fragments(F_1, ..., F_m)`: K = |F_1| + ... + |F_m|, where |F| is the number of slots.
3. `banned_on_tier(t, s_1, ..., s_m)`: K = |s_1| + ... + |s_m|, where |s| is the number of labels. If t is a fixed tier, K = 0.

*Proof.* 1. Only the first slot changes, and Lemma 1 says how.

2. C(w' | u') counts the occurrences in u'w' that end inside w'. One that uses only slots after the first slot of w' also occurs at the same place in uw, and is counted in C(w | u). An occurrence of F that uses the first slot of w' or an earlier one ends in one of the first |F| slots of w'. Each slot ends at most one occurrence of F, so there are at most |F| of these.

3. If t is fixed, u and u' have the same elements on t, and so do w and w'. Now let t be free, and let S be the sequence of elements that w starts on t. By Lemma 1, w' starts either S or one more element followed by S. An occurrence is counted at the slot that starts its last element. One that lies wholly in S is counted in C(w | u) too. Any other occurrence of s ends at the extra element or at one of the first |s| - 1 elements of S. Each element ends at most one occurrence of s, so there are at most |s| of these. QED

**Corollary 1.** If every constraint of a fragment grammar is `per_slot`, `banned_fragments` or `banned_on_tier`, then for all positive rational weights the map from an input to its optimal outputs is a rational relation.

**Corollary 2 (Itunyoso Triqui).** The same holds for the grammar `_triqui` in `src/fsot/models.py`, for all positive rational weights.

*Proof.* The only constraint not covered by Lemma 2 is `realize`. It keeps the set of tone labels seen on output slots since the last slot where an input tone started, that slot included, or since the left edge if none has started yet. At the next slot where an input tone starts, it gives one violation if that tone's label is neither in the set nor on the slot itself. Then the set becomes the label on that slot alone.

By Lemma 1, w and w' have the same labels, and they stand on the same input. So the two sets can differ only up to the first input tone that starts in y. There the violations differ by at most 1, and from then on the sets are equal. So `realize` has carry-over at most 1. QED

With the weights 8, 7, ..., 1 in the order the model lists its constraints, B = 8 * 1 + 6 * 8 + 5 * 24 + 4 * 1 + 2 * 1 = 182. The terms are `realize`, `spread_1` (4 fragments of 2 slots), `no_rise` (12 fragments of 2 slots), `few` and `default`. The other three constraints look only at output labels.

## Remarks

- **Where locality is used.** Only in Lemma 2. Take the constraint MODE, which gives one violation for each element unlike the first one on its tier. Let u = `H`, u' = `L`, and let w start n new H's. Then w' = w, and MODE(w' | u') - MODE(w | u) = n. So MODE has no finite carry-over and Theorem 2 does not apply. This does not show that a grammar with MODE is not finite-state.
- **Carry-over can be computed.** Suppose C is given as a finite-state machine, as in the engine. Follow u and u' at once, then w and w'. While following u and u', let both read the same input, and remember the last label on each tier, so that only legal outputs are followed. After the first slot of w both copies read the same symbols, so from there the excess is the weight of a walk in a finite graph of pairs of states. It is bounded exactly when no cycle that can be reached in this second phase has positive weight. So the condition of Theorem 2 can be decided from the grammar, and it does not depend on the weights. It is sufficient; nothing here says that it is necessary.
- **Where the free tiers are used.** Lemma 1 needs GEN to allow a started l wherever it allows a continued l. SPEC 6 always does.
- **Where weighting is used.** B is one number. Under strict ranking, two states can be close on the top constraint and arbitrarily far apart on a lower one. For example, take one free tier with labels H and L. Let the top constraint charge each started L and the lower one each slot with H. After n slots the best output ending in L has violations (1, 0), and the best one ending in H has (0, n). So the proof says nothing about OT.
- **Contour tiers** (SPEC 6, draft) are not covered. With two elements on a slot, Lemma 2 needs new counts.
- **Size.** B is a bound that is easy to read off, not the true gap. For Triqui with the weights above the computed gap is 20 (`triqui_gap.py`, and the reviewer's own program). The exact carry-overs, computed as in the second remark, already give 25.
