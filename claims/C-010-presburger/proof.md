# C-010: proof

Written 2026-12-23. Checked the same day by a fresh reader, who found it correct; three clarifications were added afterwards.

**Setting.** Fix n constraints and a total preorder <= on Z^n that is preserved by adding the same vector to both sides, with 0 <= e_i for every unit vector e_i. Let N = {v : v ~ 0}. It is a subgroup, and G = Z^n / N is an ordered abelian group. Write c_i >= 0 for the image of e_i, the cost of one violation of constraint i. Constraint i is *active* if c_i > 0. Assume at least one is.

A *local grammar* over the order makes each constraint either a strictly local markedness constraint (it counts occurrences of finitely many banned strings) or a faithfulness constraint (a table giving each available input-output pair a number of violations). The order does not say which constraints are of which kind: the grammar chooses. A constraint may be vacuous, with no banned strings or an all-zero table. Nothing else is forbidden, and there is no epenthesis cycle of cost 0. Cost is measured in G, so a cycle that violates only inactive constraints counts as cost 0. (SPEC 1 is looser: it rejects only cycles with no violations.) Its map relates an input to every candidate of least cost.

**Theorem.** These are equivalent.

1. Every local grammar over the order has a rational map.
2. There is c > 0 in G such that every c_i is an integer multiple of c. That is, the order is HG with rational weights, inactive constraints having weight 0.
3. G is a model of Presburger arithmetic, the first-order theory of the ordered group of integers.

If they fail, one markedness constraint with banned strings of length at most 2 and one faithfulness constraint, with substitution only, already give a map that is not rational.

## (2) implies (1)

Inactive constraints change no comparison, so drop them. With costs divided by c, the grammar is one with positive integer weights, and C-002 applies. C-002's proof does not use the condition on epenthesis cycles, so this direction also holds for the grammars that SPEC 1 allows and this setting does not.

## (2) if and only if (3)

The c_i generate G. If (2) holds, G is a non-zero subgroup of the ordered group Zc, so it is isomorphic to Z, and (3) holds.

Suppose (3). G is finitely generated, and it is torsion-free because it is ordered, so as a group it is Z^r for some r. Presburger arithmetic says that there is a least positive element 1 and that exactly one of x, x + 1 is divisible by 2. So G/2G has two elements. It also has 2^r, so r = 1. Then G is Z with one of its two orders, and every c_i is a multiple of the positive generator. QED

## (1) implies (2)

Suppose (2) fails.

**Two independent costs.** There are active i and j such that m c_i = k c_j for no positive integers m, k. Otherwise fix an active i; every c_j has a positive multiple in Z c_i, so G has rank 1. Being finitely generated and torsion-free it is infinite cyclic, which gives (2). Call the larger of the two costs p and the smaller q, so p > q > 0, and mp + kq = 0 only if m = k = 0.

**The grammar.** Let M, with cost p, be a markedness constraint and F, with cost q, a faithfulness constraint. All other constraints are vacuous. Outputs are in two tracks, {A, a} and {B, b}. M bans a, b, and every two-symbol string that changes track. Each input symbol has one output on each track:

| Input | Track A | Cost | Track B | Cost | B minus A |
|---|---|---|---|---|---|
| z | A | 0 | B, one F | q | +q |
| w | A, one F | q | B | 0 | -q |
| u | A, one F | q | b | p | p - q |
| y | a | p | B, one F | q | q - p |

So a candidate is a choice of track for each input symbol, and it pays p for each change of track.

**The gap.** For a non-empty input x, let d(x) be the least cost of a candidate ending on track B minus the least cost of one ending on track A. Let t be the last column. For one symbol s, d(s) = t(s). After x, the best way to be about to write on a track is to be there already or to change at cost p, so

  d(xs) = clip(d(x)) + t(s), where clip cuts to the interval [-p, p].

Put d(empty) = 0; the formula then holds for all x. Some optimal candidate ends on track A if and only if d(x) >= 0. Let L be the set of non-empty inputs with this property.

**L is regular if the map is rational.** L is the set of inputs related to some output in the regular set of strings ending in A or a, and rational relations take regular sets back to regular sets.

**Climbing.** On the interval I = {g in G : 0 <= g < p} define

- T(g) = g - q if g >= q (read w), and g + p - q if g < q (read u);
- S(g) = g + q if g < p - q (read z), and g + q - p if g >= p - q (read y).

Both map I to itself, and S undoes T: the first case of T lands below p - q, the second at or above it. Let g_k = T^k(0), and let x_k be the word of length k read on the way. No value on the way leaves [-p, p], so clip does nothing and d(x_k) = g_k. Each g_k has the form mp - kq, so by independence the g_k are all different.

**Separating.** Take j and k with g_j > g_k. Let v be the word read while applying S to g_j exactly j times, which ends at 0. From g_j every value on the way is in I. From g_k, reading the same v, each value is the corresponding one minus delta, where delta = g_j - g_k and 0 < delta < p. So it lies strictly between -p and p, and again clip does nothing. Hence d(x_j v) = 0 and d(x_k v) = -delta < 0. For j >= 1 the word x_j v is in L and x_k v is not. (g_j > g_k >= 0 gives j >= 1, so v is not empty.)

So the words x_0, x_1, x_2, ... are pairwise inequivalent for L. By Myhill-Nerode L is not regular, and the map is not rational. QED

**Remarks.**

- The argument does not ask why the order fails (2). Strict ranking, an irrational ratio of weights, and ties broken by a lower scale (costs 1 + e and 1) are all covered by p > q > 0 with no relation between them.
- If p = rq/s in lowest terms, the g_k take only r values and the argument stops there. This is the control in kill.py.
- (1) is about every grammar over the order. A particular ranked grammar can still be finite-state, as in C-006 and C-007.
- (3) uses that G is finitely generated. Q x Z in lexicographic order is a model of Presburger arithmetic too, but no finite constraint set gives it.
- Any finite set of comparisons made by an irrational weighting is also made by a rational one. The difference shows only in the whole map.
