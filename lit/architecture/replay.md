# Order-of-entry replay experiment

Written 2026-12-29. Follows `lit/architecture.md`, "History can be run again" and "What would make this wrong". Script: `lit/architecture/replay.py` (59 seconds).

**Question.** If we rewind the tape of the repository (Gould 1989) and enter the same 9 modelled languages in different orders, do the cumulative constraint stock and the meta-constraint (`lit/meta-constraint.md`) converge regardless of order, or do early founders steer what comes later (Mufwene's Founder Principle)?

## Part A: Sequential constraint-stock replay

At step *t*, language *L_t* is evaluated against the transferred pool built **only** from constraints already deposited by *L_1 … L_{t-1}* (using `old_stock.py`'s arity-based tier/label transfer and Recursive Constraint Demotion), before depositing the fewest native constraints needed to reach *L_t*'s full fit (exact minimum where combinations ≤ 80; greedy top-down upper bound marked `<=` on long Bemba/Kinyarwanda subsets).

| Entry order | Sequence | Prequential reach | Prequential old-best | Cumulative native deposits (of 75) |
|---|---|---:|---:|---:|
| **Actual git order** | Bade → Triqui → Tsonga → Fuzhou → Bemba → Guarani → Tlingit → Kinyarwanda → Uyghur | 245 / 451 (54.3%) | 210 / 451 (46.6%) | **47** |
| **Bantu-first** | Kinyarwanda → Bemba → Tsonga → Bade → Triqui → Fuzhou → Guarani → Tlingit → Uyghur | 205 / 451 (45.5%) | 163 / 451 (36.1%) | **50** |
| **Non-Bantu-first** | Guarani → Uyghur → Fuzhou → Tlingit → Triqui → Bade → Tsonga → Bemba → Kinyarwanda | 189 / 451 (41.9%) | 154 / 451 (34.1%) | **51** |
| **Reverse actual** | Uyghur → Kinyarwanda → Tlingit → Guarani → Bemba → Fuzhou → Tsonga → Triqui → Bade | 227 / 451 (50.3%) | 168 / 451 (37.3%) | **52** |

### What Part A shows

1. **Moderate convergence in total stock size (47 to 52 of 75).** Replaying the tape does not produce wildly different final sizes: every order saves roughly a third of the 75 native constraints through cross-linguistic shape transfer, and still has to deposit ~47–52 language-specific constraints.
2. **Sharp local Founder Principle effects on who pays for whom.**
   - **Bade vs. Tsonga (structural kinship beats genetic family):** In the actual order (Bade at step 1, Tsonga at step 3), Tsonga gets **21 of 29** forms prequentially and needs only **3** new deposits. In `bantu-first` (Kinyarwanda → Bemba → Tsonga, *before* Bade), Tsonga gets **0 of 29** from fellow Bantu languages and needs **6** new deposits. What transferred to Tsonga was Chadic Bade's 2-tone + 3-laryngeal blocking structure, not Bantu tone.
   - **Uyghur:** At step 9 (actual), Uyghur gets **55 of 59** from the accumulated stock and needs only **1** new deposit (`velar`). At step 2 (`non-bantu-first`, after Guarani alone), it gets **3 of 59** and needs **5** new deposits.
   - **Guarani:** At step 1 (`non-bantu-first`), it deposits 4 constraints; at step 7 (`bantu-first`), it gets 40 of 59 prequentially and needs only **1** new deposit.

## Part B: Exact meta-constraint discovery across all 9! = 362,880 orders

Using each language's measured triggers (`lit/ot-audit.md`, `lit/meta-constraint.md`, `tools/labels.py`, `tools/templates.py`, `STATUS.md`), `replay.py` computes the exact step at which each theoretical pressure or engine requirement first appears across all **362,880** permutations of the 9 languages:

| Property | Triggering languages | Actual step | Non-Bantu step | Bantu-first step | Exact mean | Median | P(step ≤ 3) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `M1_nonlocal` (distance / non-local) | 4 / 9 | 2 | 2 | 1 | 2.00 | 2 | 88.1% |
| `M5_made_label` (made-up labels) | 4 / 9 | 5 | 2 | 1 | 2.00 | 2 | 88.1% |
| `program_fallback` (untemplated rule) | 4 / 9 | 2 | 3 | 1 | 2.00 | 2 | 88.1% |
| `M2_non_moreton` (neither type) | 3 / 9 | 5 | 2 | 1 | 2.50 | 2 | 76.2% |
| `M4_exemption` ("unless …" clause) | 3 / 9 | 1 | 1 | 2 | 2.50 | 2 | 76.2% |
| `derived_only_faith` (new-only bans) | 2 / 9 | 1 | 6 | 2 | 3.33 | 3 | 58.3% |
| `contour_tier` (contours needed) | 1 / 9 | 3 | 7 | 3 | 5.00 | 5 | 33.3% |
| `owner_links` (morpheme-owned tones) | 1 / 9 | 8 | 9 | 1 | 5.00 | 5 | 33.3% |
| `majority_rule` (local OT counts) | 1 / 9 | 6 | 1 | 7 | 5.00 | 5 | 33.3% |

### What Part B shows

1. **Corrects an earlier guess in `lit/architecture.md`.** `architecture.md` predicted via Mufwene's Founder Principle that `lit/meta-constraint.md` looked the way it did mainly because Bantu tone came first. The exact $9!$ replay shows otherwise: **all five core pressures (`M1`, `M2`, `M4`, `M5`, `program_fallback`) have median discovery step 2** and appear within the first three languages in **76–88%** of all orders. Even in `non-bantu-first`, `M1`, `M2`, `M4`, and `M5` all arrive by **step 2** (via Guarani + Uyghur).
2. **A strict inclusion invariant:** `P(M2 failure discovered before M5 made-up label) = 0.0%` across all 362,880 permutations, because every language with a non-Moreton constraint (`copperbelt-bemba`, `kinyarwanda`, `uyghur`) also carries a made-up label.
3. **What *is* founder-contingent is the engine's representational apparatus and derived-only bans.** Contours (Tsonga), owner links (Kinyarwanda), and majority-rule local OT (Guarani) each rest on 1 of 9 languages (median step 5), and `derived_only_faith` shifts from step 1 (`actual`) to step 6 (`non-bantu-first`).

## Limits

- **Fixed-grammar replay, not fresh-agent replay.** Part A replays the *constraints already written* in `tools/templates.py` under arity-based transfer; it does not re-run a blind agent from scratch on each prefix (which could invent different intermediate constraints).
- Bemba and Kinyarwanda use restricted legal candidate subsets (`<= 180` nearby graphs) and greedy pruning when `C(n, k) > 80`, giving clean upper bounds on native deposits for those two languages.
