# C-009: proof draft

Reviewed 2026-12-23 by a fresh agent: correct, with small repairs to the wording, made since. The section "Shorter words" came out of that review and has been checked only by its author and one reader.

**Problem (REPAIR).** Given: a finite list of features; a finite list of inputs, each with a finite list of candidates, one of them observed; each candidate's violations of a finite constraint set C; and the segments of each candidate, each segment given by the features it has. A *bundle* S is a set of features. A segment matches S if it has every feature in S. The constraint *[S] counts matching segments. Question: is there a bundle S such that some ranking of C and *[S] makes every observed candidate strictly beat all its rivals? (A tie counts as a failure.)

In the *binary* version a bundle may also require features to be absent, but not the same feature both present and absent.

**Theorem.** REPAIR is NP-complete, in both versions, even when C is one constraint, each input has two candidates and no word is longer than three segments.

*In NP.* The bundle S is a certificate. Given S, Recursive Constraint Demotion (RCD) decides in polynomial time whether a ranking exists.

*Hardness.* Reduce from 3-SAT. Take a formula with variables x_1, ..., x_n and m >= 1 clauses of at most three literals each. There is one feature for each of the 2n literals; write F for the set of them all, and l' for the negation of l. C = {MPARSE}. Each input has two candidates: the word itself, and the null output, which has no segments and violates MPARSE once.

- For each variable x: a word with the one segment F minus {x, x'}, observed pronounced.
- For each clause: a word with one segment F minus {l'} for each literal l in it, observed as null.

MPARSE alone cannot give both kinds of output, so the data do need a repair. There are 2n features and at most n + 3m segments, so the construction is polynomial.

*What a repair must do.* A clause word is null only if *[S] outranks MPARSE and S matches a segment of it. With that ranking, a clause word is null iff S matches one of its segments, and a variable word is pronounced iff S does not match its segment. So S repairs the data iff (1) it matches no variable word's segment and (2) it matches some segment of every clause word. In the first version, (1) says that S contains x or x' for every x, and (2) says that every clause has a literal l with l' not in S.

*From an assignment to S.* Let S be the set of true literals. It contains x or x' for every x. Each clause has a true literal l; then l' is false, so it is not in S.

*From S to an assignment.* Make x true iff x' is not in S. Take a clause and its literal l with l' not in S. If l = x, then x is true. If l = x', then x is not in S, so by (1) x' is in S, x is false and l is true. So every clause holds.

*Binary version.* The first direction is unchanged. For the second, if S requires no feature to be absent, use the argument above. If S requires a feature g to be absent, then every segment that S matches lacks g. The only clause-word segments lacking g are those for the literal l = g'. By (2) every clause contains g', so making g' true satisfies the formula. QED

**Lemma (repair criterion).** Let R be the winner-loser pairs left when RCD on C gets stuck, with R not empty, and let c be any new constraint. Then C + c has a ranking that fits iff (i) c prefers no loser in R, and (ii) the pairs of R in which c does not prefer the winner can be ranked by C.

*Proof.* Call a constraint *installed* if RCD placed it before getting stuck. Installed constraints prefer neither side in any pair of R. Every other constraint of C that prefers a side in R prefers a loser in some pair of R, since otherwise RCD could have placed it and removed a pair.

*Only if.* Take a ranking that fits. In every pair of R some constraint prefers a side. Among the constraints that prefer a side in some pair of R, the highest can prefer no loser in R. By the remark above it is not in C, so it is c. That is (i). In the pairs where c does not prefer the winner, c is then neutral, so the ranking without c fits them. That is (ii).

*If.* Rank the installed constraints first, in RCD's order, then c, then the rest of C in the order that (ii) gives. The installed constraints decide every pair outside R. They are neutral on R, where c decides correctly or is neutral, and the rest then decide correctly. QED

**Two easy cases.** - *c bans one string of adjacent segments.* If c preferred the winner in no pair of R, then by (ii) C could rank all of R, but RCD was stuck. So the string occurs in some loser in R, and there are only polynomially many to try.
- *The feature set is fixed.* Try every bundle with RCD. There are at most 2^f bundles for f features, or 3^f in the binary version. That is a constant, but a large one.

**Shorter words.** Three segments are not needed.

- *Two segments, C = {MPARSE}.* For each variable x, a word with the segments F minus {x} and F minus {x'}, observed as null. For each clause, a word with the one segment F minus the clause's literals, observed pronounced. The null words say that S does not contain both x and x'. The pronounced words say that S contains a literal of every clause. Such an S exists iff the formula is satisfiable. In the binary version take n >= 2: if S requires g to be absent, it matches no segment of the null word of any other variable.
- *One segment, larger C.* Split each null word into two inputs with one segment each, and for each variable v add constraints A_v and B_v. On the first input A_v prefers the winner and B_v the loser; on the second they swap. RCD is stuck on everything. By the lemma, S must match at least one of the two segments, since otherwise A_v and B_v conflict. That is the same condition as before.
- *One segment, C = {MPARSE}, null rivals.* This case is easy. S must match every unpronounced segment, so the most specific bundle they share is the only one worth trying.

**What this does not say.**

- Nothing about fixed, realistic feature sets, except that they are polynomial. The hardness needs the number of features to grow.
- Nothing about natural phonological inventories. The words in the proof are built for it.
- Nothing about adding several constraints, or about constraints on sequences of bundles. Finding the best repair is at least as hard as deciding whether there is one, but nothing is said about what best should mean.
- One input with two observed outputs is outside REPAIR, and no added constraint helps there. Bemba KB15-3c and KB15-20a are such a pair on the tone, syllable, word and phrase tiers. The vowel tier, added later, tells them apart.
