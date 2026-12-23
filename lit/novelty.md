# Novelty table

Checked 2026-12-22. "Read" means the text was opened here; "snippet" means only a search result was seen.

| Claim | Closest published result | Verdict |
|---|---|---|
| C-001: OT with AGREE over IDENT is not finite-state | Majority rule and Frank & Satta 1998, both long known | **Known.** Kept as a control |
| C-002: HG with strictly local markedness is finite-state | Lamont says that he and Guy Emerson are pursuing a proof that HG is finite-state "given very weak restrictions" (snippet, [lingbuzz 007262](https://lingbuzz.net/lingbuzz/007262)); his [LSA 2024 slides](https://www.jeffreyheinz.net/events/lsa2024/Lamont.pdf) (read) call the string-constraint case work in preparation. For the size bound N(B + 2)^N: no published bound found in three searches (snippets only). The method, cutting relative costs at a bound, is close to determinization of weighted automata (Mohri, below) | **High scoop risk** for finite-stateness; no finished proof found. The explicit size bound may be new, but it is a routine by-product of the proof |
| C-003: HG with one three-state constraint is not finite-state | None found, but the construction is easy and may be folklore | **Unclear.** Ask Lamont or Hao |
| C-004: a transducer for an HG map can need exponentially many states, with one strictly local markedness constraint, IDENT and fixed weights | [Wilson 2021](https://par.nsf.gov/servlets/purl/10317320) (introduction read) remarks that HG/OT compilation "can produce exponentially large machines", without proof there. [Heinz, Kobele & Riggle](https://roa.rutgers.edu/files/968-0508/968-RIGGLE-0-0.PDF) (size discussion, p. 7, read) give the closest example: ten constraints *x...x intersect to 1,024 states, while ten strictly local *xy give only 11. Those are sizes of the intersected constraints, not lower bounds on a transducer. C-004 has strictly local constraints and a small intersection, and the blow-up comes from the weighted optimization | **Blow-up known, lower bound not found.** One web search and three papers so far. Ask Lamont or Hao |
| C-005: HG on graph fragments stays finite-state when constraints are local on a tier (`banned_on_tier`) | Searched 2026-12-22, two queries, snippets only: nothing found that settles it. Nearest hits are [Lamont 2021](https://aclanthology.org/2021.tacl-1.32) and [Hao 2019](https://jlm.ipipan.waw.pl/index.php/JLM/article/view/210), below | **Unclear.** Read Lamont and Hao for it before any proof |
| C-006: the strictly ranked Tsonga grammar is finite-state, certified by capping relative costs and checking the capped transducer over all lengths | [Gerdemann & van Noord 2000](https://ar5iv.labs.arxiv.org/html/cs/0006038) (section 5, read) also build a bounded approximation and then decide exactly whether it is right, one constraint at a time, by testing a transducer for ambiguity. Riggle 2004 builds a transducer directly; [Hao 2017](https://aclanthology.org/W17-4003/) (abstract) reports that it is correct exactly when the grammar is rational. Riggle himself is not read yet | **The idea is known.** Ours checks a whole ranking at once, ties included. That difference may be small. The result about this grammar is new only because the grammar is ours |
| C-007: the strictly ranked Bemba grammar is finite-state on legal inputs, by the certificate of C-006 | The same as for C-006; no new search was made. Restricting a transducer to a regular set of inputs is standard | **The method is known.** New only because the grammar is ours |
| Graph fragments as the representation (SPEC 6) | Jardine & Heinz 2015 and Yli-Jyrä 2015, below | **Known.** Not claimed as a result |

## Background

| Source | Why it matters | Seen |
|---|---|---|
| [Hao 2024](https://aclanthology.org/2024.cl-1.4.pdf) | Universal generation for OT is PSPACE-complete; covers HG too | read |
| [Siewert 2026](https://aclanthology.org/2026.scil-main.27/) | Efficient generation, grammar included in the input, for OT with banned substrings and segmental faithfulness: one Aho-Corasick machine, then a shortest path. Our product already has that size (SPEC 2). About single inputs, not finite-state maps; HG is not discussed | read (formulas partly illegible) |
| Tesar 1995 | Siewert calls his algorithm nearly identical to this one, extended to substrings longer than two | cited in Siewert |
| [Lamont 2021](https://aclanthology.org/2021.tacl-1.32.pdf) | OT with subsequence constraints gives non-context-free languages | read |
| [Lamont, Phonology squib](https://www.cambridge.org/core/product/FED28F38483DEEA3ADA5160048297D2F) | Simple OT constraints give a non-pushdown map | snippet |
| [Hao 2019](https://jlm.ipipan.waw.pl/index.php/JLM/article/view/210) | Harmonic Serialism is not rational even with strictly local markedness; conditions for OT/HG compilation to terminate are open | snippet |
| [Bane & Riggle](https://roa.rutgers.edu/files/1068-0110/1068-BANE-0-0.PDF) | HG typologies over infinite candidate sets | snippet |
| [Riggle 2009](https://roa.rutgers.edu/files/1044-0809/1044-RIGGLE-0-0.PDF) | The contenders algorithm | snippet |
| [Mohri, weighted automata](https://cs.nyu.edu/~mohri/pub/hwa.pdf) | Determinization and the twins property, close to the closure certificate | snippet |
| [Jardine & Heinz 2015](https://aclanthology.org/W15-2312.pdf) | Builds autosegmental graphs by joining primitives that merge at the seam. SPEC 6 follows the idea | read in part |
| [Yli-Jyrä 2015](https://aclanthology.org/W15-4812.pdf) | String codes for two-tier non-crossing graphs | read in part |
| [Mortensen 2006](https://escholarship.org/uc/item/0sp1b9w8) | Chain and circle shifts, with the Xiamen tone circle. Says OT predicts circle shifts should not exist, citing Moreton 2004, which we have not read | pp. 98–102 read |
| [Wee 2020](https://spilplus.journals.ac.za/pub/article/view/755/811) | An account of the Taiwanese tone circle as contrast preservation | pp. 14–16 read |
| [Jiang-King 1996](https://roa.rutgers.edu/files/266-0698/266-0698-JIANG-KING-9-0.PDF) | An OT account of Fuzhou tone and vowels | data pages read |
| [Lee 2009](https://roa.rutgers.edu/files/1027-0409/1027-LEE-0-0.PDF) | OT analysis of consonant and tone interaction. Source of the Bade forms | read in part |
| [Cabrera Sanchez 2023](https://escholarship.org/uc/item/75s541nd) | Paraguayan Guarani nasal spread. Source of the `CS23` forms | read in part |
| [Estigarribia 2020](https://discovery.ucl.ac.uk/10107709/1/A-Grammar-of-Paraguayan-Guarani.pdf) | Grammar of Paraguayan Guarani. Source of the `E20` forms | read in part |
| [Russell 2025](https://doi.org/10.1017/S095267572510016X) | Guarani nasality: variation, and suffix alternations as allomorphy | read in part |
| [McCarthy 2009](https://roa.rutgers.edu/files/1009-0109/1009-MCCARTHY-0-0.PDF) | On the "sour grapes" problem: AGREE gives no credit for spread that is stopped part of the way. Our Guarani `any-target` model fails for this reason | snippet |

## Still to read

- Lamont, "Optimality Theory with lexical insertion is not computable", UMOP 42 (2025).
- Lamont & Tebay, "Unbounded spreading in Harmonic Grammar with gradient representations" (submitted 2026).
- O'Hara 2016, cited by Lamont for "finite structures can only motivate finite processes" in HG.
- Riggle 2004 and Gerdemann & Hulden 2012 on when OT is finite-state.
