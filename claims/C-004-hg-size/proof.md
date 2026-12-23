# C-004: proof draft

Reviewed 2026-12-22 by a fresh agent: correct as written, cosmetic changes only. The changes made since are to wording.

**Grammar G(p), p >= 2.** Alphabet {a, b}, substitution only. IDENT has weight 1. RHYTHM has weight 3 and bans a^p and b a^m b for 0 <= m <= p - 2. The proper prefixes of these strings are the empty string, a, ..., a^(p-1), and b, ba, ..., b a^(p-2), so the product has 2p - 1 states (SPEC 2).

**Letters.** For 0 <= i < p, letter i is the block a^i b a^(p-1-i). An output of length np with no RHYTHM violation has a b at every p-th position and nowhere else, so it is one letter j repeated n times. Call it R(j).

**Lemma.** Let w = 0x with x a word of n - 1 letters from 1..p-1. Then R(0) is optimal for w iff no letter occurs twice in x.

*Only if.* R(j) differs from w in two positions in every block that is not j. So R(0) costs 2(n - 1), and if j occurs twice in x, R(j) costs at most 2(n - 2).

*If.* Take any output of length np. Let B be its number of b's, V its RHYTHM violations, E those that come from a^p, and M the number of positions where w and the output both have b.

- w has n b's, so IDENT is n + B - 2M.
- The b's cut the output into B + 1 stretches of a's. A stretch of length L contains max(0, L - p + 1) copies of a^p. So np - B <= (B + 1)(p - 1) + E, which gives Bp >= np - (p - 1) - E. Hence B >= n - E (for E = 0, B >= n - 1 + 1/p, and B is an integer; for E >= 1, B >= n - 1 + (1 - E)/p >= n - E).
- Cut the b's into maximal runs in which neighbours are exactly p apart. Between two runs the stretch of a's is too short (one violation of b a^m b) or too long (at least one of a^p), so there are at most V + 1 runs. The b's of one run sit at the same place in their blocks, so they only match blocks with one letter j. Each letter occurs at most once in w, so M <= V + 1.

The cost is n + B - 2M + 3V >= 2n - E - 2(V + 1) + 3V = 2n - 2 + (V - E) >= 2n - 2, the cost of R(0). QED

**Theorem.** Every finite-state transducer, nondeterministic or not, whose relation is exactly {(input, optimal output)} for G(p) has at least 2^(p-1) states, if each arc reads at most one input symbol.

*Proof.* For a subset Z of {1, ..., p-1}, write Z also for its letters in increasing order, and Z^c for the complement. By the lemma, 0 Z Z^c has the optimal output R(0). Fix an accepting run for each Z, and let q(Z) be its state right after the arc that reads the last symbol of 0 Z, with s(Z) the length written up to that point.

Suppose q(Z) = q(Y). Following the run for Z up to that state and then the run for Y accepts the input 0 Z Y^c. Its output is a prefix of a^0 b a^(p-1) b a^(p-1) ... of length s(Z) followed by a suffix of R(0). The map preserves length, and both original pairs have length p^2, so s(Z) - s(Y) = p(|Z| - |Y|). That is a multiple of p, so the pieces fit and the output is again letter 0 repeated. By the lemma no letter occurs twice in Z Y^c, so Z is a subset of Y. By symmetry Y is a subset of Z. So the 2^(p-1) states q(Z) are distinct. QED

**What this does not say.**

- Ties matter: other R(j) are also optimal for 0 Z Z^c. The theorem is about the relation with all optima, not about a transducer that picks one optimum per input.
- The total length of the banned strings is about p^2/2, so in that measure of grammar size s the bound is 2^(about sqrt(2s)). It is 2^(p-1) against the 2p - 1 states of the product, so it is the larger from p = 4 on.
- It gives no upper bound, and does not show that G(p) is finite-state. `closure` certifies that for the p listed in the card. For all p it follows from C-002, whose proof has been reviewed once and also gives an upper bound of 2^(O(p log p)).
- It is about HG. Ranking RHYTHM over IDENT gives an unbounded count.
