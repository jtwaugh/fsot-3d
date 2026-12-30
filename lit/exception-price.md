# What the literature says an exception should cost

Written 2026-12-30. A literature review, with no changes to the scorer, the models, or the code. Every source in the final table is marked *read* (with pages), *summary* (saying whose), or *not opened*.

## The problem that raised this

`tools/score.py` scores a grammar in bits: the cost of stating its constraints, ranking and made-up labels, plus the cost of the forms it misses (`lit/score.md`). On small published example sets this favours giving up. In round 1 of `lit/language-log.md` (Uyghur backness harmony: 69 usable forms on 62 roots from Mayer, McCollum & Eziz, `evidence/uyghur/forms.toml`), a constraint costs 20 to 28 bits while a missed form costs 4 to 6.5 bits, because a suffix vowel is a binary choice:

| Grammar | Constraints and labels, bits | Forms missed | Bits for the misses | Total |
|---|---:|---:|---:|---:|
| No harmony at all (`G0`) | 57 | 33 | 130 | 187 |
| Harmony over what is heard (`G1`) | 82 | 20 | 108 | 190 |
| `input-trigger`, as listed (`G2`) | 203 | 10 | 65 | 267* |
| One label on 13 roots and three more constraints (`G3`) | about 337 | 0 | 6 | 343 |

*\*`G2` sums to 268 from the rounded columns; `tools/uyghur_repairs.py` reports 267 from unrounded floats. The ratios below use the rounded table numbers so every calculation can be checked by hand.*

Harmony saves 22 bits of misses for 25 bits of grammar, so "no harmony at all" is the shortest description. A proposal made in conversation was to charge each missed form as much as one constraint (about 20 bits). That flips the four totals to roughly 717, 482, 403 and 337, making the 13-root labelled grammar win — but then any label that rescues two forms pays for itself, which is the exact trap Copperbelt Bemba `noun_end` fell into (built on three nouns, narrowed after *kafúndisha*, and contradicted by the next noun entered, KB15-26a; `lit/leftovers.md`). Charging a miss `k` times is algebraically the same as saying each printed form stands for `k` forms in the language — true of a regular harmony example, false of an isolated exception.

## Short answer

**Nobody in the published literature settles a single universal exchange rate between a rule and an exception, and nobody has a formal weighting rule for scoring grammars on a linguist's printed examples.** Instead, published work divides into five distinct sources of the rate: (1) coding length in two-part Minimum Description Length (MDL) or Bayesian priors, where the exchange rate is fixed by the encoding scheme and **is known in print to favour memorization or an empty/trivial grammar when samples are small**; (2) real-time lexical-search processing cost (Yang's Tolerance Principle, `e <= N / ln N`), which assumes a Zipfian type lexicon and gives a sharp type-count cutoff; (3) statistical confidence limits (Albright & Hayes 2003; Hayes & Wilson 2008), which discount small samples by a user-chosen confidence level `alpha`; (4) hand-tuned L2 / Gaussian regularization priors in Maximum Entropy grammars (Wilson 2006; Hayes & Wilson 2008; Hayes et al. 2009), where the trade-off between weight and fit is set by the prior variance `sigma^2`; and (5) exact-fit hard constraints on textbook problem sets (Ellis et al. 2022), which effectively set the cost of a missed form to infinity. When computational phonologists apply MDL to small, textbook-sized datasets, they do not derive a principled rate for linguist-curated examples: Rasin, Berger, Lan, Shefi & Katzir (2021, pp. 42, 44) literally multiply the data-given-grammar length `|D : G|` by `10` (or `50`) to "simulate a larger corpus", and Mayer's (2021, ch. 4) real Uyghur corpus proves why uniform scaling is dangerous on printed examples — the paper prints all 3 of the language's 43 exceptional front-vowel + uvular roots alongside only 2 regular ones, inflating that exception rate nearly ninefold (from 7% to 60%).

---

## 1. The rate: who derives it, and from what?

Published frameworks derive the exchange rate between a rule (or constraint) and an exception from five different mechanisms.

### 1.1 Coding length / two-part MDL and Bayesian MAP

- **Source:** Rasin & Katzir (2016, *summary*); Rasin, Berger, Lan, Shefi & Katzir (2021, §3.1, pp. 24–33, *read*); Goldsmith (2001, *summary*); Perfors, Tenenbaum & Regier (2011, pp. 22, 34–36, 71–76, *read*); Grünwald (2005, §1.3–1.4, pp. 11–12, *read*).
- **Formula:** Minimize `|G| + |D : G|` (equivalently maximize `log P(G) + log P(D | G)`), where `|G|` is the bit length of the rules/constraints and lexicon under a fixed encoding, and `|D : G| = -log2 P(D | G)` is the bit length of the data (or derivations/exceptions) given `G`.
- **Where the rate comes from:** Information theory (Shannon–Fano coding) fixes `|D : G|` once the generative model is chosen, **but `|G|` depends on the analyst's encoding scheme**. Grünwald (2005, §1.4, p. 12, *read*) calls this the core problem of "crude two-part MDL": the bit price of a fixed hypothesis `H` can be large under one code and short under another, so on small samples the coding convention sets the exchange rate.
- **Standard asymptotic cousins (AIC and BIC):** In parametric statistics (Akaike 1974; Schwarz 1978; discussed in Grünwald 2005, *read* in part), dividing the usual `-2 ln L` scale by `2 ln 2` gives a cost per continuous free parameter of `1 / ln 2 ≈ 1.44 bits` (AIC) or `(1/2) log2 N` bits (BIC; at `N = 69`, `3.05 bits`). Those penalties are much smaller than a discrete phonological constraint in `tools/templates.py` (20–28 bits) because AIC/BIC assume a fixed low-dimensional parameter space and do not pay to pick a rule out of a large discrete hypothesis space or to pick a subset of roots.

### 1.2 Processing time under Zipfian serial search (Tolerance Principle)

- **Source:** Yang (2005, *summary*; 2016, *summary*); Belth, Payne, Beser, Kodner & Yang (2021, p. 2, *read*).
- **Formula:** A rule `R` applying over `N` lexical **types** survives as productive if and only if the number of exceptions `e` satisfies:
  - Exact serial-search inequality: `T(N, e) < T(N, N)`, where `T(N, N) = N / H_N`, `T(N, e) = (e / N) * (e / H_e) + (1 - e / N) * e`, and `H_k = sum_{i=1}^k 1/i` is the `k`-th Harmonic number.
  - Standard asymptotic approximation: `e <= theta_N = N / ln N`.
- **Where the rate comes from:** Real-time lexical access time under the Elsewhere Condition: items are stored by frequency following Zipf's law (`p_r = 1 / (r H_N)`), exceptions must be scanned serially before applying the default rule, and a rule is adopted iff expected access time with the rule is shorter than serial scanning of all `N` listed items.
- **Disagreements:** Andreae & Kuiper (2018, *summary*) challenge both the serial-search architecture (scanning every irregular verb before applying regular `-ed`) and the continuous approximation `H_N ≈ ln N`, noting that binary-search / information-theoretic derivations yield `N / log2 N` (stricter by a factor of `ln 2 ≈ 0.693`). Goldberg (2018, *summary*) and Kapatsinski (2018, *summary*) object to the strict binary tipping point, arguing that productivity is gradient and semantically/analogically structured rather than an all-or-none cutoff on type counts.

### 1.3 Statistical confidence limits (binomial discounting)

- **Source:** Albright & Hayes (2003, §2.3.4, pp. 126–127, *read*), adopting Mikheev (1997, *summary*); also Hayes & Wilson (2008, §4.2.1, p. 393 & fn. 9, *read*).
- **Formula (Albright & Hayes 2003):** A rule with `x` hits in scope `n` has raw reliability `p_hat = x / n`, smoothed to `p* = (x + 0.5) / (n + 1)`, and discounted to its lower confidence limit:
  `pi_L = p* - t_{alpha, n-1} * sqrt(p*(1 - p*) / n)`.
  *(Verified numerically against Albright & Hayes 2003, p. 127: at `alpha = 0.75`, `5/5` gives `0.8251` vs printed `0.825`, and `1000/1000` gives `0.9990` vs printed `0.999`.)*
- **Where the rate comes from:** Classical binomial confidence intervals, with the confidence level `alpha` fit empirically as a free parameter (`alpha = 0.55` gave the best fit to English past-tense wug ratings; p. 127). This does not give a binary rule-vs-exception cutoff; instead it ranks rival rules continuously so small-scope rules lose to larger-scope ones unless their reliability gap is large.
- **Hayes & Wilson's (2008, p. 393 & fn. 9, *read*) parallel device:** During constraint selection, candidate phonotactic constraints are scored by observed/expected violations `O / E`, adjusted upward to an upper confidence limit at `alpha = 0.975`, so `0 / 10` becomes `0.22` while `0 / 1000` becomes `0.002`. Constraints are added only if they pass a hand-set stepwise accuracy schedule (e.g. `[.001, .01, .1, .2, .3]`, p. 396).

### 1.4 Hand-set Gaussian prior in Maximum Entropy (MaxEnt)

- **Source:** Goldwater & Johnson (2003, cited in Hayes & Wilson 2008); Wilson (2006, *summary*); Hayes & Wilson (2008, §3.3.2, p. 386 fn. 4, *read*); Hayes, Zuraw, Siptár & Londe (2009, §9.5, p. 848 fn. 32, *read*); Mayer (2021, §4.7.1, pp. 105–106 [PDF pp. 133–134], *read*).
- **Formula:** Maximize penalized log-likelihood (in nats):
  `LL'(w) = sum_{i=1}^n log P(y_i | x_i; w) - sum_{j=1}^m (w_j - mu_j)^2 / (2 * sigma_j^2)`.
- **Where the rate comes from:** A Gaussian prior over constraint weights, whose spread `sigma_j` is chosen by hand (or fitted to experimental bias). Hayes & Wilson (2008, p. 386 fn. 4) set `mu = 0, sigma = 1`; Hayes et al. (2009, p. 848 fn. 32) set `sigma = 100,000` ("weak enough ... to have almost nil effect on the weights"); Wilson (2006, *summary*) varies `sigma_j` by constraint to encode substantive phonetic bias; Mayer (2021, p. 106 [PDF p. 134], *read*) explicitly notes that `sigma` is sensitive to sample size `n`: as observed tokens grow, `sigma` must shrink to keep the prior's strength constant.

### 1.5 Feature counting vs. hard exact fit

- **SPE and Lakoff (Chomsky & Halle 1968, ch. 8, *summary*; Lakoff 1970, chs. 2 & 4, *summary*):** A rule costs the number of distinctive features needed to state it; an exception costs one lexical rule feature (`[-Rule R]` for an exception to a major rule; `[+Rule R]` for a word undergoing a minor rule). Thus a rule of `f` features pays once it eliminates more than `f` lexical feature specifications — a rate derived purely from symbol counting, which Chomsky & Halle themselves criticized in chapter 9 (*summary*) as blind to feature content, and which Rasin et al. (2021, pp. 24–27, *read*) show overgeneralizes on optional rules because minimizing `|G|` alone ignores `|D : G|`.
- **Exact-fit Bayesian program induction (Ellis, Albright, Solar-Lezama, Tenenbaum & O'Donnell 2022, Eq. 1 p. 3 & Eq. 3 p. 10, *read*):** Maximize `P(T, L | UG) * prod_{<f,m> in X} 1[f = Phonology(Morphology(m))]`. Every datum carries an exact hard indicator `1[...]`: a missed form has probability `0` (infinite bit cost), so no form may be left unexplained; the trade-off is strictly between rule complexity and lexicon size (`P(T, L | UG)`).

---

## 2. Small samples: does the literature admit MDL/Bayes picks the empty grammar, and what do people do?

**Yes — it is explicitly documented in print**, both as a theoretical property of two-part MDL and as an empirical result on small corpora.

1. **Grünwald (2005, §1.4 & §1.5, pp. 12, 17, *read*):** Explicitly explains that on small samples, MDL is designed to pick simpler models ("choose simple models at small sample sizes", p. 17) because complex models cannot amortize their description length, and warns (§1.4, p. 12; §2.4, pp. 35–36) that in crude two-part MDL, small-sample choices are sensitive to the arbitrary code chosen for `L(H)`, whereas consistency guarantees hold only for sufficiently large `n > n_0`.
2. **Perfors, Tenenbaum & Regier (2011, pp. 26, 34–37, Table 2 p. 80, *read*):** Test Bayesian PCFG selection on six nested subsets of child-directed English (Levels 1–6: 8, 37, 67, 268, 465, and 2,336 sentence types). On **Level 1 (8 types)**, the pure memorization grammar `FLAT` wins (log posterior `-116` vs `-130` for `1-ST` and `-182` for `CFG-S`). On **Levels 2 and 3 (37 and 67 types)**, the trivial **one-state grammar `1-ST`** — which accepts any sequence of categories — beats every regular and context-free grammar (`-476` vs `-551` at Level 2; `-764` vs `-856` at Level 3; p. 36: "Though this minimal model never fits the data well, it doesn't fit the smaller corpora so poorly as to overcome the advantage due to the prior"). Only at **Level 4 (268 types)** does a hierarchical grammar (`CFG-S`) finally beat the trivial grammar. Notice that 67 types (Level 3, where the empty/trivial grammar still wins) is almost identical to our Uyghur dataset (62 roots / 69 forms).
3. **Rasin, Berger, Lan, Shefi & Katzir (2021, §4, pp. 42–48, *read*):** Working with small artificial corpora (e.g. 91 words for French optional *L*-deletion, 250 stem+suffix words for English `-z`), they explicitly report that unscaled `|D : G|` is too small relative to `|G|`. Their workaround is to **multiply `|D : G|` by 10** in Sections 4.2–4.5 ("To simulate a larger corpus, we multiply `|D : G|` by 10 in the simulations reported below", p. 42), and in Section 4.1 (91 words) to multiply `|D : G|` by **50** and the HMM length by **20** (p. 44).

**What published work actually does about small samples:**

| Strategy | Who uses it | What it assumes / risks |
|---|---|---|
| **Multiply `|D : G|` by a constant `k`** | Rasin et al. (2021, pp. 42, 44, 48, *read*) | Assumes the small sample has the same distribution as a corpus `k` times larger. Rasin et al. (p. 48) show that if `k` is too large on gapped data (`k > 1,039` when 5 of 250 words are omitted), memorization beats the general rule again |
| **Report the corpus-size / multiplier break-even point** | Perfors et al. (2011, Table 2, *read*); Rasin et al. (2021, p. 48, *read*) | Avoids committing to a single verdict on too-small data; reveals whether the rule would pay if the pattern scales |
| **Require exact fit (infinite miss penalty)** | Ellis et al. (2022, Eq. 1 & 3, *read*) | Works for clean textbook problem sets engineered to be exceptionless; breaks if genuine lexical exceptions are included without a lexical-marking mechanism |
| **Confidence-limit discounting (`alpha`)** | Albright & Hayes (2003, p. 127, *read*); Hayes & Wilson (2008, p. 393 fn. 9, *read*) | Penalizes small-scope rules smoothly without picking an empty grammar, but requires choosing `alpha` |
| **Held-out generalization / wug testing** | Albright & Hayes (2003); Hayes & Londe (2006); Becker et al. (2011); Mayer (2021); Ellis et al. (2022, Eq. 8–9) | Separates memorizing attested forms from generalizing to unseen stems; requires either held-out words or speaker experiments |
| **Refined / one-part / prequential MDL (NML, Bayes, Dawid 1984)** | Grünwald (2005, §1.4, §2.5–2.6, pp. 12–14, 42, 51–52, *read*) | Eliminates the arbitrary discrete coding constant of two-part MDL by coding each datum sequentially given previous data (or integrating over parameters); still requires smoothing so the first surprise is finite, and depends on data order (`lit/architecture.md`) |

---

## 3. What a datum stands for: types, tokens, teachers, and printed examples

### 3.1 Types against tokens

Phonologists and morphologists overwhelmingly count **types** (unique roots/stems) rather than raw **tokens** when modelling lexical generalizations:

- **Bybee (1995, *summary*; cited in Hayes & Wilson 2008, p. 395 fn. 10, *read*):** High *type* frequency drives rule productivity, whereas high *token* frequency entrenches individual irregulars (helping exceptional forms resist regularization — exactly what Mayer 2021, §3.5.2, p. 47 [PDF p. 75], *read*, finds for Uyghur opaque and neutral roots).
- **Hayes & Wilson (2008, p. 395 fn. 10, *read*) and Hayes, Zuraw, Siptár & Londe (2009, p. 848, *read*):** Both report that training MaxEnt on type frequencies fits human experimental judgments better than token frequencies.
- **Goldwater, Griffiths & Johnson (2006, *summary*; detailed and implemented in Perfors et al. 2011, pp. 38–40, 76–78, *read*):** Show that pure token-based Bayesian models overweight frequent items (in Perfors et al. 2011, p. 38, switching from 2,336 types to 21,671 tokens multiplies the likelihood ~10× relative to the prior and flips the winner from context-free to linear!). Their two-component **Pitman–Yor adaptor** interpolates smoothly between types and tokens via discount `a` (`0 <= a < 1`) and strength `b` (`b > -a`): a new token reuses an existing table `k` with probability `(n_k - a) / (N + b)` and starts a new table from the grammar `G_0` with probability `(aK + b) / (N + b)`. As `a -> 0, b -> 0`, every repeated token is cached (type-like); as `b -> infinity`, every token is drawn fresh from `G_0` (token-like).
- **Why this does not rescue a printed word list:** On a linguist's example list where each root appears roughly once (69 forms on 62 roots), every root has token count ~1 (`n_k = 1`). There is no token-frequency repetition from which a Pitman–Yor adaptor can estimate `(a, b)`.

### 3.2 Teacher-chosen examples against sampled examples

- **Tenenbaum & Griffiths (2001, *summary*):** Distinguish **weak sampling** (items drawn independently of the target concept) from **strong sampling** (items drawn uniformly at random from inside the target concept `h`, giving likelihood `P(d | h) = 1 / |h|` per datum — the **size principle**, which favours the smallest consistent hypothesis exponentially in sample size).
- **Shafto, Goodman & Griffiths (2014, *summary*):** Formalize **pedagogical sampling**, where a helpful teacher selects examples to maximize the learner's posterior on the target concept `c`:
  `P_L(c | d) ∝ P_T(d | c) P_L(c)`, with `P_T(d | c) ∝ [P_L(c | d)]^alpha`.
  Because a teacher chooses diagnostic boundary examples rather than redundant typical ones, a few pedagogical examples license much stronger generalization than the same number of random draws.
- **Why a phonology paper is NOT simple strong or pedagogical sampling:** A linguist writing a descriptive paper *is* choosing examples pedagogically, but with a crucial twist: they print **2 to 5 illustrative examples of a regular class that has thousands of words, and then print almost every known exception** so the reader sees the edge cases. Mayer (2021, ch. 4, pp. 71–79 [PDF pp. 99–107], *read*) gives a direct empirical measurement of this distortion for Uyghur itself:

| Root class in Uyghur | Printed in Mayer, McCollum & Eziz (`forms.toml`) | Real Uyghur newspaper corpus (Mayer 2021, ch. 4, pp. 71–78) | Implicit multiplier (corpus / printed) |
|---|---:|---:|---:|
| Harmonizing vowel roots (F + B, excl. FQ/BK) | ~31 roots | 1,875 F + 3,146 B = **5,021 roots** (~1.87M tokens) | **~160×** |
| Neutral-only roots (N) | 19 roots (14 B, 5 F) | **389 roots** (~165k tokens) | **~20×** |
| Front-vowel + uvular (FQ): regular (vowel wins) | 2 roots (`mæntiq`, `æqil`) | **40 roots** | **20×** |
| Front-vowel + uvular (FQ): exceptional (uvular wins) | **3 roots** (`tæstiq`, `tætqiq`, `tæʃwiq`) | **3 roots** (the exact same 3!) | **1×** |

Every single FQ exception in the corpus is in our 62-root file, while only 1 in ~160 ordinary harmonizing roots is. Treating every printed example as having equal weight `k` therefore overcounts exceptions relative to regular forms by one to two orders of magnitude.

### 3.3 Has anyone scored a grammar on a linguist's printed examples, and how did they weight them?

- **Ellis, Albright, Solar-Lezama, Tenenbaum & O'Donnell (2022, *Nature Communications* 13:5024, pp. 2–4, 10, *read*):** The closest published study. They score Bayesian/MDL morphophonological rule grammars on **70 datasets from 58 languages taken directly from phonology textbooks** (Odden 2005; Roca & Johnson 1991; Halle & Clements 1983), with "tens to hundreds of words at most" (p. 2). How did they weight the examples? **Uniformly, with an exact-fit indicator likelihood (`Eq. 1`, p. 3)** — no exception allowance and no corpus-frequency weights. That works only because textbook exercises are curated to be nearly exceptionless.
- **Rasin, Berger, Lan, Shefi & Katzir (2021, §4, pp. 42, 44, *read*):** Score MDL grammars on small textbook-inspired datasets (e.g. 91 words) and weight every word uniformly by `k = 10` (or `50`) to simulate a larger corpus.
- **Not found:** A formal method that scores a grammar in MDL/Bayesian bits on the **mixed regular-and-exception examples printed in a descriptive grammar or journal paper** by assigning unequal weights to regular examples vs. printed exceptions.
  - *Search log (2026-12-30, Google web search via `search_web` tool):*
    1. `"printed examples" OR "reference grammar" OR "textbook problems" "description length" OR "Bayesian" phonology weighting OR weight` — returned generic overviews of MDL/OT; no paper weighting printed grammar examples differentially.
    2. `"textbook" phonology "evaluation metric" OR "description length" "examples" OR "problem set" "how many" OR "weight"` — returned general SPE evaluation-metric summaries; no differential weighting of printed examples.
    3. `"Ellis" "Albright" "Tenenbaum" "O'Donnell" 2022 phonology "exact fit" OR "exceptions" OR "likelihood" OR "weighting" textbook` — confirmed Ellis et al. (2022) (subsequently read in full).
    *(Thin search: three targeted queries plus reading Ellis et al. 2022 and Rasin et al. 2021; cannot rule out a workshop paper or dissertation appendix not indexed under these terms.)*

---

## 4. Exceptions that follow a rate: Hungarian, Uyghur, and Turkish

How do published analyses of gradient / semi-regular exceptionality represent the pattern (rule, list, or proportion), and how is a mark on a word paid for?

### 4.1 Hungarian neutral-vowel stems

- **Hayes & Londe (2006, *Phonology* 23, pp. 83–87, *read*):** Keep **all three**: (a) categorical harmony rules (`LOCAL[F]`, `LOCAL[B]`, `DISTAL[F]`) ranked with probability 1 above faithfulness so impossible stems are ruled out (p. 87); (b) a **stochastic constraint grammar** ranked below `IDENT-IO[back]` that encodes the gradient Height Effect and Count Effect across `...BN` and `...BNN` stems and matches lexical proportions in wug tests ("Law of Frequency Matching", e.g. 7.8% *híd*-type back-taking monosyllabic `N` stems in Google data vs 6.3% in wug responses, p. 72 [PDF p. 14]); and (c) **full lexical listing** of attested inflected stems (following Zuraw 2000, with `USELISTED` + `IDENT-IO[back]`, pp. 84–85), including double listing with lexical strength for vacillators (p. 86). They compare diacritics, floating autosegments, and full listing (p. 84) and prefer full listing because some stems (e.g. *férfi* 'man') vacillate in the dative yet take only back in the plural (p. 86). **Cost of a mark:** none — Hayes & Londe do not charge bits or prior penalties for listing a stem; they restrict overgeneration only by ranking categorical markedness above `IDENT-IO[back]` (pp. 86–87).
- **Hayes, Zuraw, Siptár & Londe (2009, *Language* 85, pp. 848–852, *read*):** Replace Stochastic OT with a **MaxEnt grammar** trained on type frequencies (`r = .892` on the lexical variation zones, `r = .546` against wug responses), using a Gaussian prior set to `sigma = 100,000` ("almost nil effect", p. 848 fn. 32) and a temperature parameter `T = 1.5` (Eq. 15, p. 852) to soften predicted probabilities toward human wug rates. Again, there is no description-length charge per marked stem; the paper tests whether speakers underlearn *unnatural* lexical trends relative to *natural* ones.

### 4.2 Uyghur neutral and opaque roots

- **Mayer (2021, UCLA dissertation, chs. 3–5, *read*) and Mayer, Major & Yakup (2022, *AMP* 9, *read*):** Evaluate the classic covert-contrast / abstract-vowel account (Lindblad 1990; Hahn 1991a,b — underlying `/ɯ/` vs `/i/` neutralized post-lexically) against **lexically indexed constraints** (`HARMONIZE FRONT_i >> *FRONT SUFFIX`, Mayer et al. 2022, p. 10, *read*).
  - **Empirical evidence against covert `/ɯ/`:** (1) No minimal homophone pairs among neutral roots, only diachronically split noun/verb pairs like *iz-lar* 'traces' vs *iz-li-mæk* 'to search' (Mayer et al. 2022, p. 4); (2) Acoustic study of 29 neutral roots finds no significant F2 difference by suffix backness (`beta = -15.01, t = -0.299, p = 0.77`, p. 9; Mayer 2021, ch. 5, pp. 135–139 [PDF pp. 163–167]); (3) Corpus data in Mayer (2021, ch. 3 §3.5 & ch. 4 §4.2, *read*) show that lexical exceptionality is needed independently across four corners of Uyghur harmony (neutral roots, 29+22 irregular `K` roots out of 151, the 3 `FQ` roots out of 43, and token-frequency-dependent opaque raising in ch. 3).
  - **How a mark is paid for:** In Mayer (2021, §4.7, pp. 105–107 [PDF pp. 133–135], *read*), the MaxEnt learner uses an L2/Gaussian regularization penalty (`sum (w_i - mu_i)^2 / (2 sigma_i^2)`) plus pairwise ratio biases (`sigma = 0.05`) on harmony weights; for attested exceptional roots, Mayer et al. (2022, p. 10–11) appeal to **lexically indexed constraints** in MaxEnt (citing Pater and Moore-Cantwell 2018), where frequency determines how strongly a root maintains its lexical index, not a discrete bit-cost comparison against an abstract segment.

### 4.3 Indexed constraints and filtered lexical trends (Pater, Zuraw, Becker)

- **Pater (2004 handout, *read*; published as Pater 2010, *summary*):** Uses **Constraint Cloning and Indexation** triggered strictly by **inconsistency** in Recursive Constraint Demotion (pp. 10–12): as soon as mark-data pairs conflict (e.g. *pak* deletes coda, *tok* keeps it), RCD stalls and clones a constraint (`MAX-L`) indexed to the items with "Fewest W's" (preferring markedness over faithfulness on ties, p. 11). There is **no quantitative exception threshold** — even a single conflicting form triggers cloning — though Pater notes (p. 15) that learners show a bias against lexically specific constraints ("eliminate all lexically specific constraints" when new data arrive, or child regularization).
- **Zuraw (2000, *summary* via Hayes & Londe 2006, pp. 84–86):** Keeps **both** full lexical listing of attested words (protected by `USELISTED` + faithfulness) and a stochastic phonological grammar encoding the lexical proportion for novel words.
- **Becker (2009, *read* in part) and Becker, Ketrez & Nevins (2011, *Language* 87, pp. 84–86, 119–120, *read*):** Push back against unconstrained frequency matching (Hayes & Londe 2006). In Turkish stem-final stop voicing alternations, the lexicon shows strong statistical correlations with stop place, word length, *and* preceding vowel quality — yet in wug tests speakers extend place and length while ignoring preceding vowel quality ("surfeit of the stimulus"). Their conclusion: statistical fit to the lexicon is filtered by analytic/substantive biases, not merely by data count or code length.

---

## 5. Is the proposal ("charge each missed form as much as one constraint") in print?

**No published source was found that sets the cost of one missed form equal to the cost of one constraint or rule.**

- *Search log (2026-12-30, Google web search via `search_web` tool):*
  1. `"missed form" OR "exception" "same cost as a constraint" OR "same cost as a rule" OR "cost of one constraint" OR "cost of a rule" phonology` — returned general SPE/MDL/OT overviews; no rule equating one miss with one constraint.
  2. `"each exception" "cost" "constraint" OR "rule" phonology "description length" OR "evaluation metric"` — returned standard MDL cost-benefit discussions (Rasin & Katzir 2016; Rasin et al. 2021); no fixed 1-miss = 1-constraint price.
  3. `"Minimum Description Length" "weighted" OR "temperature" OR "multiplier" "L(G) + " "L(D|G)" "small sample" OR "overfitting" OR "underfitting"` — returned weighted MDL / temperature regularization `L(G) + lambda * L(D | G)`.
  4. `"Grünwald" "van Ommen" 2017 SafeBayes OR "power likelihood" OR "generalized Bayes" OR "likelihood tempering" MDL eta` — confirmed Grünwald & van Ommen (2017) (read in full).

**What are the closest published relatives?**

1. **Multiplying `|D : G|` by a constant `k` in phonological MDL (Rasin, Berger, Lan, Shefi & Katzir 2021, §4, pp. 42, 44, 48, *read*):** Literally minimizes `|G| + k * |D : G|` with `k = 10` (and `k = 50` in §4.1) to simulate a `k`-times larger corpus on small datasets. On our Uyghur table, charging 20 bits per miss instead of ~4–6.5 bits is roughly `k ≈ 3` to `5` on the miss bits.
2. **Generalized Bayes / power-likelihood / likelihood tempering (Grünwald & van Ommen 2017, *Bayesian Analysis* 12(4), pp. 1–4, *read*):** Minimizes `L(G) + eta * L(D | G)` (posterior proportional to `P(G) * P(D | G)^eta`). Note the **opposite direction**: under model misspecification, SafeBayes uses **`eta < 1`** ("warm" posterior, downweighting data so complex models do not overfit), whereas charging each miss `k` times uses **`eta > 1`** ("cold" posterior, upweighting data so rules and labels win on small samples).
3. **Exact-fit hard constraints (Ellis et al. 2022, Eq. 1 & 3, pp. 3, 10, *read*):** The `k -> infinity` limit, where any missed form is infinitely expensive so only zero-miss grammars are admissible.

**Why the conversation's proposal (`1 miss = 1 constraint ≈ 20 bits`) backfires on Uyghur and Bemba:** Setting `c = 20` bits/miss makes any constraint pay as soon as it fixes **two** forms — and makes a 13-root label (49 bits) plus 3 constraints (85 bits) pay when it fixes 10 forms (`134 < 200`). Because it scales *every* missed form equally, it treats an accidental single-root quirk (like Bemba's 3-noun `noun_end` or Uyghur's 3 `FQ` exceptions) as if it stood for 20 independent words.

---

## 6. Every formula applied to the Uyghur numbers

We apply each published formula to (A) the four-grammar Uyghur bit table above (`G0`–`G3`, 69 forms / 62 roots), and (B) the Uyghur root counts: **62 roots**, of which **8 go against harmony** (5 neutral-only roots taking front suffixes, 3 front-vowel + uvular roots where the uvular wins), and **19 neutral-only roots** (14 back, 5 front). Where informative, we contrast the printed counts with Mayer's (2021, ch. 4) corpus counts.

### 6.1 Applied to the 4-grammar table (`G0`, `G1`, `G2`, `G3`)

- **Unweighted two-part MDL (`G + M`, `k = 1`; Rasin & Katzir 2016; `tools/score.py`):**
  `G0 = 187`, `G1 = 190`, `G2 = 267 (268)`, `G3 = 343`. **Winner: `G0` (no harmony)** by 3 bits.
- **Data-multiplied MDL (`G + k * M`; Rasin et al. 2021; generalized Bayes `eta = k`):**
  Pairwise break-even multipliers `k* = (G_j - G_i) / (M_i - M_j)`:
  - `G1` beats `G0` at `k > 25 / 22 = 1.136` (only 14% more data!)
  - `G3` beats `G1` at `k > 255 / 102 = 2.500`
  - `G2` beats `G1` at `k > 121 / 43 = 2.814`
  - `G3` beats `G2` at `k > 134 / 59 = 2.271`
  - **Phase diagram in `k`:** `G0` wins for `k < 1.14`; `G1` (heard harmony) wins for `1.14 < k < 2.50`; `G3` (13-root label + 3 constraints) wins for `k > 2.50`. **`G2` (`input-trigger`) never wins for any `k`.** At Rasin et al.'s `k = 10`: `G0 = 1357`, `G1 = 1162`, `G2 = 853`, `G3 = 397` -> **`G3` wins**.
  - **Crucial catch — repeating tokens vs. adding roots:** Scaling `M` by `k` assumes the same 62 roots recur `k` times (so the 13-root label stays 49 bits). If instead we add *new roots* at the same 13/62 exception share (1.11 forms/root), the 13-root label grows by `~46–49` bits per 62 roots while saving only 59 miss bits per 62 roots (net `+10` bits per 62 roots against 85 fixed constraint bits), so `G3` does not overtake `G2` until `~8.5×` the lexicon (`~527` roots).
- **Flat per-miss charge (`G + c * missed`; conversation proposal):**
  Pairwise break-even `c* = (G_j - G_i) / (m_i - m_j)`:
  - `G1` beats `G0` at `c > 25 / 13 = 1.92 bits/miss`
  - `G2` beats `G1` at `c > 121 / 10 = 12.10 bits/miss`
  - `G3` beats `G2` at `c > 134 / 10 = 13.40 bits/miss`
  - **Phase diagram in `c`:** `G0` wins for `c < 1.92`; `G1` wins for `1.92 < c < 12.10`; `G2` wins only in the narrow slice `12.10 < c < 13.40`; **`G3` wins for all `c > 13.40`** (at `c = 20`: `717, 482, 403, 337`; at `c = 25`: `882, 582, 453, 337`).
- **Exact-fit BPL (Ellis et al. 2022, Eq. 1):** `G0`, `G1`, `G2` all fail the exact-fit indicator (`cost = infinity`); only **`G3` (337 bits)** survives.

### 6.2 Applied to the Uyghur root counts (62 roots / 8 exceptions; 19 neutral roots / 14 back / 5 front)

1. **Yang's Tolerance Principle (`e <= N / ln N`, and exact `T(N, e) < T(N, N)`):**
   - **Check of the prompt's arithmetic:**
     - Harmony over 62 roots (`e = 8`): `62 / ln(62) = 62 / 4.1271 = 15.02` (floor `15`), `8 <= 15` -> **passes**. Exact Zipfian serial search: `T(62, 8) = 7.35 < T(62, 62) = 13.16` (exact max `e = 16`) -> **passes**.
     - "Back is the default" over 19 neutral-only roots (`e = 5`): `19 / ln(19) = 19 / 2.9444 = 6.45` (floor `6`), `5 <= 6` -> **passes** (with 1 exception to spare). Exact serial search: `T(19, 5) = 4.26 < T(19, 19) = 5.36` (exact max `e = 6`) -> **passes**. (Front default has `e = 14 > 6` -> **fails**.)
   - **Three catches when applying Yang to Uyghur:**
     - Under Andreae & Kuiper's (2018) `N / log2 N` variant, harmony still passes (`8 <= 10.41`), **but the neutral-root back default fails (`5 > 4.47`)**.
     - Scope sensitivity & small-`N` failure: Restricting harmony to the 43 non-neutral roots gives `e = 3 <= 43 / ln(43) = 11.43` (passes easily). Narrowing to the 5 printed `FQ` roots gives `N = 5, e = 3` — yet `5 / ln(5) = 3.11 >= 3` (and even exact `T(5, 3) = 2.18 < T(5, 5) = 2.19`!), so Yang's formula absurdly licenses a *minority* rule with 2 hits and 3 exceptions at `N = 5`. (On Mayer 2021's real corpus of 43 `FQ` roots, `e = 3 <= 11.43`, cleanly productive; on Mayer's 151 `K` roots, `151 / ln(151) = 30.10`, so 29 categorical back exceptions barely pass while 29 + 22 vacillators = 51 fail.)
     - Yang requires `N` to be a Zipfian type lexicon, not a linguist's curated sample.
2. **Albright & Hayes (2003) / Mikheev (1997) Lower Confidence Limit (`t_{alpha, n-1}`):**
   - Harmony on 62 roots (`54/62`, raw `0.871`): `LCL(0.75) = 0.836`, `LCL(0.55) = 0.860`.
   - Harmony on 43 non-neutral roots (`40/43`, raw `0.930`): `LCL(0.75) = 0.892`, `LCL(0.55) = 0.915`.
   - Neutral back default (`14/19`, raw `0.737`): `LCL(0.75) = 0.654`, `LCL(0.55) = 0.712` (vs front default `5/19`: `0.204` / `0.262`).
   - Printed `FQ` roots: vowel-wins `2/5` (`LCL(0.75) = 0.253`) loses to uvular-wins `3/5` (`0.420`) on the printed examples, **reversing** Mayer's real corpus `40/43` (`0.892`).
   - *(Comparison: Bemba `noun_end` at `3/3` is discounted from `1.000` to `0.719` at `alpha = 0.75`, and after KB15-26a (`3/4`) drops to `0.525`.)*
3. **MaxEnt with Gaussian prior (Hayes & Wilson 2008, `mu = 0`), single binary constraint against 50/50 baseline (`-N ln 2`):**
   - Harmony (`54/62`): at `sigma = 1`, `w* = 1.687`, `P = 0.844`, net posterior gain `+17.53 nats (+25.29 bits)`; at `sigma = 0.5`, `+20.56 bits`; at `sigma = 10`, `+27.58 bits`. **Harmony wins strongly under every standard `sigma`.**
   - Neutral back default (`14/19`): at `sigma = 1`, `w* = 0.818`, `P = 0.694`, gain `+1.80 nats (+2.60 bits)`. **Positive gain, though small** (far below a 20–28 bit discrete constraint price).
   - One root-indexed constraint on 1 exceptional root (`1/1`): at `sigma = 1`, `w* = 0.401`, `P = 0.599`, gain only `+0.10 nats (+0.14 bits)`; on 3 `FQ` roots (`3/3`), `w* = 0.880`, gain `+0.65 nats (+0.94 bits)`. Because the Gaussian prior pays `w^2 / (2 sigma^2)` with no fixed discrete start-up cost, *every* nonzero bias gets some small positive weight — MaxEnt shrinks weak rules toward 0 rather than deleting them.
4. **AIC / BIC on the binary counts:**
   - Harmony (`54/62`): log-likelihood gain `27.60 bits` >> AIC penalty (`1.44 bits`) and BIC penalty (`2.98 bits`) -> **harmony wins easily**.
   - Neutral back default (`14/19`): log-likelihood gain `3.20 bits` > AIC (`1.44 bits`) and BIC (`2.12 bits`) -> **back default wins narrowly**.
5. **SPE / Lakoff feature counting:** A backness-harmony rule costs ~3–5 feature specifications and saves ~54 root-suffix backness specifications (minus 8 lexical `[-Harmony]` exception features) -> **harmony wins easily**; for neutral roots, a back-default rule (~2–3 features) plus 5 `[-BackDefault]` features beats 19 individual lexical markings -> **back default wins**.

---

## Summary table of formulas

| Source | Formula / rate | What it counts | What it assumes | Verdict on Uyghur |
|---|---|---|---|---|
| **Two-part MDL** (`tools/score.py`; Rasin & Katzir 2016) | Minimize `|G| + |D : G|` (1 bit of grammar = 1 bit of data) | Bits (code length of constraints, labels, missed forms) | Fixed encoding for `G`; sample `D` is the full evidence | **No harmony wins** (`187 < 190 < 267 < 343`); `G1` misses by 3 bits |
| **Multiplied MDL / Generalized Bayes** (Rasin et al. 2021, pp. 42, 44; Grünwald & van Ommen 2017) | Minimize `|G| + k * |D : G|` (`k = 10` or `50` in Rasin et al.; `eta < 1` in SafeBayes) | Bits, with data weighted `k×` | Each datum stands for `k` identical data points (homogeneous scaling) | `G0` for `k < 1.14`; **`G1` for `1.14 < k < 2.50`**; **`G3` (13-root label) for `k > 2.50`** (including `k = 10`); `G2` never wins |
| **Conversation proposal** (not found in print) | Minimize `|G| + c * misses` (`c ≈ 20` bits/miss = 1 constraint) | Grammar bits vs. count of missed forms | Every missed form is as costly as a constraint | **`G3` wins** (`337 < 403 < 482 < 717`); `G2` wins only in `12.1 < c < 13.4` |
| **Exact-fit BPL** (Ellis et al. 2022, Eq. 1 & 3) | Maximize `P(T, L | UG)` subject to `100%` exact fit (`k = infinity`) | Program prior probability; zero misses allowed | Clean, exceptionless textbook paradigms | **Only `G3` survives** (`G0`–`G2` get prob. `0`) |
| **Tolerance Principle** (Yang 2005, 2016; Belth et al. 2021) | Rule productive iff `e <= N / ln N` (exact: `T(N, e) < T(N, N)`) | **Types** (`N` in scope, `e` exceptions) | Zipfian frequency distribution; serial Elsewhere search; unbiased type lexicon | **Harmony passes** (`8 <= 15.02`); **back default passes** (`5 <= 6.45`, fails under `N / log2 N = 4.47`); small-`N` breaks on printed `FQ` (`3 <= 3.11`) |
| **Lower Confidence Limit** (Albright & Hayes 2003, p. 127; Mikheev 1997) | `pi_L = p* - t_{alpha, n-1} sqrt(p*(1 - p*) / n)`, `p* = (x + 0.5)/(n + 1)` | **Types** (hits `x` / scope `n`) | Binomial sampling of types; `alpha` fitted empirically (`0.55` or `0.75`) | Continuous ranking: harmony `0.836` (`0.892` non-neutral) > back default `0.654` > printed `FQ` uvular `0.420` > `FQ` vowel `0.253` (at `alpha = 0.75`) |
| **MaxEnt + Gaussian prior** (Wilson 2006; Hayes & Wilson 2008, p. 386 fn. 4) | Maximize `sum log P(y_i | x_i) - sum (w_j - mu_j)^2 / (2 sigma_j^2)` | Types (preferred) or tokens; log-likelihood in nats | Prior spread `sigma` chosen by hand (`sigma = 1` or `100,000`); no fixed discrete rule cost | At `sigma = 1`: **harmony gains `+25.3 bits`** (`w* = 1.69`); **back default gains `+2.6 bits`** (`w* = 0.82`); 1-root index gets `w* = 0.40` (`+0.14 bits`) |
| **AIC / BIC** (Akaike 1974; Schwarz 1978) | Penalize each parameter by `1 / ln 2 ≈ 1.44` bits (AIC) or `0.5 log2 N` bits (BIC) | Log-likelihood (bits) and parameter count | Fixed low-dimensional model family (no discrete search cost) | **Harmony wins** (`27.6 >> 3.0 bits`); **back default wins narrowly** (`3.20 > 2.12 bits` BIC) |
| **SPE / Lakoff** (Chomsky & Halle 1968; Lakoff 1970) | Rule features vs. `1` lexical feature `[-Rule]` per exception | Distinctive feature symbols | Flat symbol counting; no data-likelihood term (`|D : G|`) | **Harmony wins** (~3–5 rule features + 8 marks vs ~54); **back default wins** (~2–3 + 5 vs 19) |
| **Pitman–Yor Adaptor / Fragment Grammars** (Goldwater et al. 2006; O'Donnell 2015) | Existing table `(n_k - a)/(N + b)`; new table `(aK + b)/(N + b) G_0(x)` | Interpolates tokens (`n_k`) and types (`K`) | Power-law token frequencies in a running corpus | **Not identifiable on 69 forms / 62 roots** (nearly all `n_k = 1`; collapses to base grammar prior) |
| **Size Principle / Pedagogical Sampling** (Tenenbaum & Griffiths 2001; Shafto et al. 2014) | Strong: `P(d | h) = 1 / |h|`; Pedagogical: `P_T(d | c) ∝ P_L(c | d)^alpha` | Examples under sampling model | Uniform draws from `h` (strong) or cooperative teacher (pedagogical) | Strong sampling gives ~1 bit/form (too weak at `N = 62`); pedagogical sampling needs a teacher model that accounts for exception over-sampling |

---

## Audit of the leads (and what was added)

| Lead | Verdict | Notes |
|---|---|---|
| **Rasin & Katzir 2016** | **Held (via secondary)** | *Linguistic Inquiry* 47(2):235–282 (not *Phonology*); source of OT-MDL `|G| + |D : G|`. Primary PDF paywalled/403; confirmed via Rasin et al. (2021, pp. 39, 57–58, *read*) |
| **Rasin, Berger, Lan, Shefi & Katzir 2021** | **Held, with a major surprise** | Published in *JLM* 9(1):17–66 (*read*). Does NOT solve small samples organically — **multiplies `|D : G|` by 10 (and 50 in §4.1)** to simulate larger corpora, and computes a break-even multiplier (`k = 1,039`) where memorization beats generalization on gapped data (p. 48) |
| **Chomsky & Halle 1968; Lakoff 1970** | **Held** | SPE ch. 8 (*summary*) introduces rule features `[-Rule R]`; Lakoff 1970 ch. 4 (*summary*) introduces minor rules `[+Rule R]`. SPE ch. 9 itself notes flat feature counting is blind to substance, and Rasin et al. (2021, pp. 24–27) show minimizing `|G|` alone fails on optionality |
| **Yang 2005, 2016** | **Held, with sharp critiques** | `e <= N / ln N` on types held; back-of-envelope arithmetic for Uyghur (`15` and `6`) held. **Missing from leads:** critics Andreae & Kuiper (2018, challenging serial search and `ln` vs `log2`), Goldberg (2018), Kapatsinski (2018), plus the small-`N` failure (`N = 5` tolerates `3/5` exceptions) |
| **Albright & Hayes 2003** | **Held** | *Cognition* 90:119–161 (*read* pp. 126–127). Uses Mikheev (1997) lower confidence limit (`5/5 -> 0.825` at `alpha = 0.75`; best experimental fit `alpha = 0.55`). Ranks rules continuously rather than giving a binary cutoff |
| **Hayes & Londe 2006; Hayes et al. 2009** | **Held, with nuance** | Both *read*. Speakers match lexical proportions in Hungarian neutral stems, **and** attested stems are fully lexically listed (`USELISTED` + `IDENT-IO[back]`, 2006 pp. 84–87) with no bit charge; 2009 adds MaxEnt (`sigma = 100,000`) + temperature `T = 1.5` and finds unnatural constraints are *underlearned* relative to natural ones |
| **Pater 2010; Becker 2009; Becker, Ketrez & Nevins 2011; Zuraw 2000** | **Held** | Pater (2004 handout, *read*) clones indexed constraints on *any* inconsistency with no numerical threshold; Zuraw (2000, *summary* in Hayes & Londe 2006) combines full listing with stochastic grammar; Becker et al. (2011, *read*) show speakers **filter out** phonologically unnatural lexical trends ("surfeit of the stimulus"), directly pushing back against pure frequency matching |
| **Mayer 2021 ch. 4; Mayer, Major & Yakup 2022** | **Held — crucial corpus numbers** | Both *read*. Mayer (2021, pp. 71–79) gives exact Uyghur newspaper corpus counts (5,021 F/B roots, 389 N roots, 151 K roots with 29+22 irregulars, 43 FQ roots with the exact 3 exceptions from our file); Mayer et al. (2022) rule out acoustic covert `/ɯ/` (`p = 0.77`) and adopt lexically indexed constraints in MaxEnt |
| **Hayes & Wilson 2008; Wilson 2006** | **Held, with second mechanism** | Hayes & Wilson (2008, *read*) use **two** hand-set knobs: a Gaussian prior (`mu = 0, sigma = 1`, p. 386 fn. 4) on weights **and** an `O/E` upper confidence limit (`alpha = 0.975`, p. 393 fn. 9) plus accuracy schedule during constraint selection |
| **Bybee 1995; Goldwater, Griffiths & Johnson 2006** | **Held** | Productivity follows types; Pitman–Yor adaptor interpolates types and tokens (confirmed in detail via Perfors et al. 2011, pp. 38–40, *read*). Does not solve a 1-token-per-root printed word list |
| **Shafto, Goodman & Griffiths 2014; Tenenbaum & Griffiths 2001** | **Held in theory, complicated in print** | Both *summary*. Strong and pedagogical sampling explain why teacher-chosen examples license faster generalization, **but** phonology papers over-sample exceptions rather than typical examples, breaking naive strong sampling |
| **Goldsmith 2001; O'Donnell 2015; Perfors, Tenenbaum & Regier 2011** | **Held — Perfors 2011 is a direct hit** | Perfors et al. (2011, *read*) explicitly show Bayesian scoring picks `FLAT` (memorization) at 8 types and `1-ST` (empty/trivial grammar) at 37 and 67 types, only switching to CFG at 268 types! |
| **Added: Ellis, Albright, Solar-Lezama, Tenenbaum & O'Donnell 2022** | **Added (*read*)** | *Nature Communications* 13:5024. The closest published system scoring phonological grammars on textbook example sets (70 datasets, 58 languages); enforces exact hard fit (`k = infinity`) |
| **Added: Grünwald 2005; Grünwald & van Ommen 2017** | **Added (*read*)** | Foundational MDL critique of crude two-part code arbitrariness on small samples (2005, pp. 12, 17, 35–36), prequential MDL, and generalized Bayes / likelihood tempering `L(G) + eta L(D | G)` (2017, pp. 1–4) |
| **Added: Belth, Payne, Beser, Kodner & Yang 2021** | **Added (*read*)** | Recursive application of the Tolerance Principle (ATP) that automatically subdivides scopes when a broad rule fails |
| **Added: Critics of Yang (Andreae & Kuiper 2018; Goldberg 2018; Kapatsinski 2018)** | **Added (*summary*)** | Challenge Yang's serial-search assumption, `ln` vs `log2` base, and categorical binary tipping point |

---

## Three moves we are considering

None of these three moves is novel. Below is each move beside its closest published relative, what it does to the Uyghur numbers, and what it assumes.

### Move 1: Report a break-even point in place of a verdict

- **Closest published relatives:** Rasin et al. (2021, §4.2, p. 48, *read*) computing the exact `|D : G|` multiplier (`k = 1,039`) at which memorization overtakes a generalizing grammar on gapped data; Perfors et al. (2011, Table 2, p. 80, *read*) reporting how posterior rankings cross over across corpus sizes (Levels 1–6); Bayesian sensitivity analysis (Bayes-factor tipping points); and our own `lit/score.md`, which already reports constraint-price flip ratios (`0.42×` for Bade, `1.21×` for Guarani).
- **What it does to Uyghur:** Instead of declaring "no harmony wins" (at `k = 1`), it reports the exact phase boundaries: heard harmony (`G1`) overtakes no harmony (`G0`) at **`k* = 1.14×`** the miss bits (or `1.92 bits/miss`), and the 13-root label (`G3`) overtakes `G1` at **`k* = 2.50×`** under token scaling — **but not until `~8.5×` (~527 roots)** if new roots carry the same exception rate so the label grows too. That immediately distinguishes a near-tie (`1.14×`, harmony) from a label that only wins if you pretend exceptions repeat like regular roots.
- **What it assumes:** That the ratio of miss rates stays constant as the sample grows. On linguist-curated examples, where exceptions are over-sampled (3/5 vs 3/43 for Uyghur `FQ`), the true break-even on a real lexicon is much lower for general rules and much higher for exception labels than a uniform `k*` suggests.

### Move 2: A threshold on types, such as Yang's Tolerance Principle

- **Closest published relatives:** Yang (2005; 2016) Tolerance Principle (`e <= N / ln N`), Belth et al.'s (2021, *read*) recursive ATP, and continuous statistical cousins like Albright & Hayes's (2003, *read*) lower confidence limit and Hayes & Wilson's (2008, *read*) `O/E` upper confidence limit.
- **What it does to Uyghur:** On the printed root counts, harmony passes cleanly (`8 <= 15` on 62 roots; `3 <= 11` on 43 non-neutral roots) and the neutral-root back default passes by one root (`5 <= 6` on 19 roots — though it fails under `N / log2 N = 4.47`). On the 5 printed `FQ` roots, however, `e = 3 <= 3.11` passes even though the exceptions are a majority (`3/5`), and on Bemba `noun_end` (`N = 3, e = 0`, then `N = 4, e = 1`), Yang's formula accepts both (`0 <= 2.73` and `1 <= 2.89`), failing to catch the fragile 3-noun rule.
- **What it assumes:** That the input is an unbiased sample of lexical types whose token frequencies are Zipfian, that rules are judged one at a time in a known scope `N` (rather than comparing full interacting constraint grammars), and that `N` is large enough that `N / ln N < N / 2` (which fails for `N <= 5`).

### Move 3: Weight each form by the number of words it stands for

- **Closest published relatives:** Rasin et al. (2021, pp. 42, 44, *read*) multiplying `|D : G|` by a uniform `k` (10 or 50); type-weighted corpus counts in Hayes & Wilson (2008, *read*) and Hayes et al. (2009, *read*); Horvitz–Thompson / post-stratification inverse-probability weighting in survey statistics (correcting a non-random sample back to population strata); and pedagogical sampling models (Shafto et al. 2014, *summary*).
- **What it does to Uyghur:**
  - **Uniform weighting (`w_i = k` for all forms):** Equivalent to Move 1's `k`. For `k > 2.50`, it hands victory to the 13-root labelled grammar (`G3`), because it multiplies the 3 `FQ` exceptions and 5 front neutral roots by `k` right alongside regular harmony.
  - **Non-uniform corpus-stratum weighting (using Mayer 2021, ch. 4):** Weighting regular harmonizing roots by `~160×`, neutral roots by `~20×`, regular `FQ` roots by `20×`, and the 3 exceptional `FQ` roots by **`1×`** makes general harmony (`G1`/`G2`) save thousands of bits for 25–150 bits of constraints — winning overwhelmingly — while preventing a label on the 3 `FQ` roots from pretending those 3 words stand for 60.
- **What it assumes:** Uniform weighting assumes the printed examples are a random sample of the lexicon (false for Uyghur `FQ` by a factor of ~9×). Non-uniform weighting requires **external corpus or dictionary counts** (like Mayer 2021 for Uyghur or Kotus for Finnish), because a descriptive paper's examples do not record how many words each pattern represents — and when a paper gives counts only for some classes, the weights become an extra analyst judgment that must be logged and audited like `tools/labels.py`.

---

## Sources and reading status

Checked 2026-12-30. Sites that refused automated fetching were not worked around; each is listed below and added to "Still to read" in `lit/novelty.md`.

| Source | Status | Details / pages read or reason not opened |
|---|---|---|
| Albright & Hayes (2003), *Cognition* 90:119–161 | *read* | pp. 126–127 (§2.3.4–2.3.6) and pp. 157–158, from `brucehayes.org` PDF |
| Albright & Hayes (2006), in *Gradience in Phonology* | *read* (in part) | pp. 189–192, 199, from `brucehayes.org` PDF |
| Becker (2009), UMass dissertation (*Phonological Trends in the Lexicon*) | *read* (in part) | Abstract and Ch. 1 intro (PDF pp. 4–5, 13–14), from `becker.phonologist.org` PDF |
| Becker, Ketrez & Nevins (2011), *Language* 87(1):84–125 | *read* | pp. 84–86, 119–120, from `becker.phonologist.org` PDF |
| Belth, Payne, Beser, Kodner & Yang (2021), *CogSci* / arXiv:2105.05790 | *read* | pp. 1–2 (Tolerance Principle and recursive ATP), from `arxiv.org` PDF |
| Ellis, Albright, Solar-Lezama, Tenenbaum & O'Donnell (2022), *Nature Communications* 13:5024 | *read* | pp. 2–4, 9–12 (Model, Eq. 1, Methods, Eq. 3–13), from `nature.com` open-access PDF |
| Grünwald (2005), *A tutorial introduction to the MDL principle*, arXiv:math/0406077 | *read* | pp. 11–12, 16–17, 35–36, 51–52 (§1.3–1.5, §2.4, §2.6.4), from `arxiv.org` PDF |
| Grünwald & van Ommen (2017), *Bayesian Analysis* 12(4):1069–1103 (arXiv:1412.3730) | *read* | pp. 1–4 (§1 Introduction, generalized Bayes `eta` and SafeBayes), from `arxiv.org` PDF |
| Hayes & Londe (2006), *Phonology* 23:59–104 | *read* | pp. 72, 83–87 (§5.8–5.11, lexical listing vs diacritics vs ranking), from `brucehayes.org` PDF |
| Hayes & Wilson (2008), *Linguistic Inquiry* 39:379–440 | *read* | pp. 386–389 (§3.3, fn. 4 Gaussian prior), pp. 392–396 (§4.1–4.3, fn. 9 `O/E` UCL, fn. 10 types), from `brucehayes.org` PDF |
| Hayes, Zuraw, Siptár & Londe (2009), *Language* 85(4):822–863 | *read* | pp. 848–852 (§9.4–9.6, fn. 32 `sigma = 100,000`, Eq. 15 temperature `T = 1.5`), from `brucehayes.org` PDF |
| Mayer (2021), UCLA PhD dissertation (*Issues in Uyghur backness harmony*) | *read* | Ch. 1 (pp. 3–5), Ch. 3 §3.5 (pp. 45–47), Ch. 4 §4.2 (pp. 71–79, corpus counts) & §4.7 (pp. 105–107, MaxEnt prior), Ch. 5 (pp. 131–140), from `sites.socsci.uci.edu/~cjmayer` PDF (note: `lingbuzz.net/lingbuzz/005995/current.pdf` returned HTTP 403 Forbidden) |
| Mayer, Major & Yakup (2022), *AMP* 9 | *read* | pp. 1–11 (full paper: covert contrast vs lexical diacritics, acoustic study), from `sites.socsci.uci.edu/~cjmayer` PDF |
| Pater (2004), NYU handout (*Exceptions in OT: Typology and Learnability*; precursor to Pater 2010) | *read* | pp. 1–3, 10–16 (constraint cloning, inconsistency resolution, Fewest W's), from `people.umass.edu/pater/exceptions.pdf` (note: `people.umass.edu/pater/locus.pdf` returned HTTP 403 Forbidden) |
| Perfors, Tenenbaum & Regier (2011), *Cognition* 118(3):306–338 (author MS PDF) | *read* | MS pp. 26, 34–41, Table 2 p. 80 (small-corpus `FLAT`/`1-ST` wins and type/token adaptor), from `perfors.net` PDF |
| Rasin, Berger, Lan, Shefi & Katzir (2021), *JLM* 9(1):17–66 | *read* | pp. 24–33 (§3.1 MDL), pp. 39–40 (§3.2.3), pp. 42–48 (§4.1–4.2, `10×`/`50×` multipliers and `k = 1,039` break-even), pp. 57–60 (§5–6), from `jlm.ipipan.waw.pl` PDF |
| Rasin & Katzir (2016), *Linguistic Inquiry* 47(2):235–282 | *summary* (Rasin et al. 2021, pp. 39, 57–58; web search) | MIT Press / Project MUSE paywalled; `lingbuzz.net/lingbuzz/001934/current.pdf` and `tau.ac.il/~rkatzir/` both returned HTTP 403 Forbidden |
| Pater (2010), in *Phonological Argumentation*, pp. 123–154 | *summary* (Pater 2004 handout; web search) | Book chapter not opened; `people.umass.edu/pater/locus.pdf` returned HTTP 403 Forbidden |
| Zuraw (2000), UCLA dissertation (*Patterned Exceptions in Phonology*) | *summary* (Hayes & Londe 2006, pp. 84–86; web search) | `linguistics.ucla.edu/people/zuraw/dnldpaps/diss.pdf` returned an HTML department page rather than the PDF |
| Chomsky & Halle (1968), *The Sound Pattern of English*, chs. 8–9 | *summary* (web search; Rasin et al. 2021) | Book not opened |
| Lakoff (1970), *Irregularity in Syntax*, chs. 2 & 4 | *summary* (web search) | Book not opened |
| Yang (2005), *Linguistic Variation Yearbook* 5:265–302; Yang (2016), *The Price of Linguistic Productivity* | *summary* (Belth et al. 2021, p. 2; web search) | Paywalled journal / MIT Press book not opened |
| Schuler, Yang & Newport (2016), *CogSci* 38 | *not opened* | `childlanguagelab.com` PDF returned HTTP 404; `escholarship.org/uc/item/1cn5n52p` returned empty HTTP 202 |
| Andreae & Kuiper (2018), *Charles Yang's Tolerance Principle*; Goldberg (2018) & Kapatsinski (2018), *LAB* | *summary* (web search) | ResearchGate / John Benjamins paywalled; not opened |
| Wilson (2006), *Cognitive Science* 30(5):945–982 | *summary* (Hayes & Wilson 2008; Mayer 2021, p. 106; web search) | Wiley paywalled; not opened |
| Bybee (1995), *Language and Cognitive Processes* 10:425–455 | *summary* (Hayes & Wilson 2008, p. 395 fn. 10; web search) | Paywalled; not opened |
| Goldwater, Griffiths & Johnson (2006), *NIPS* 18 | *summary* (Perfors et al. 2011, pp. 38–40; web search) | Both NeurIPS URLs checked (`proceedings.neurips.cc` and `books.nips.cc`) returned HTTP 404 |
| Shafto, Goodman & Griffiths (2014), *Cognitive Psychology* 71:55–89 | *summary* (web search) | Elsevier paywalled; `stanford.edu/~ngoodman/...` returned HTTP 404 |
| Tenenbaum & Griffiths (2001), *Behavioral and Brain Sciences* 24(4):629–640 | *summary* (web search) | CUP paywalled; NYU mirror URL returned HTTP 404 |
| Goldsmith (2001), *Computational Linguistics* 27(2):153–198 | *summary* (Rasin et al. 2021, p. 58; web search) | Not opened (`J01-2002.pdf` was fetched by mistake and is van Halteren et al.; Goldsmith 2001 is `J01-2001.pdf`) |
| O'Donnell (2015), *Productivity and Reuse in Language*; O'Donnell et al. (2009), MIT-CSAIL-TR-2009-013 | *summary* (web search) | MIT Press book not opened; `dspace.mit.edu` PDF for the 2009 TR returned HTTP 429 Too Many Requests |
| Mikheev (1997), *Computational Linguistics* 23(3):405–423 | *summary* (Albright & Hayes 2003, p. 127; web search) | Not opened directly; formula verified numerically against Albright & Hayes (2003, p. 127) |
| Akaike (1974); Schwarz (1978) | *not opened* (standard formulas via Grünwald 2005) | Textbooks/original articles not opened |
