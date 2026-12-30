---
name: repair-misses
description: Search a stated, finite space of new tiers and constraints for the forms a listed grammar gets wrong, confirm what fits against every output, and price it. Use for step 6 of the language loop, or when asked to invent, find or try new constraints for a language's misses.
---

One language per run. The search is `lit/leftovers/search.py`, and `lit/leftovers.md` records every run so far. Run it in the session that is doing the work: the space is written down and searched in full, so a fresh agent would find the same things.

1. **List the misses.** `python3 tools/evidence.py <language>`. Read what was already tried: the language's **Repairs** in `lit/language-log.md`, or its section in `lit/leftovers.md`.
2. **State the space before running anything**, in the docstring of the language's function in `search.py`.
   - Constraints are fixed for every language: each pattern of one or two neighbouring slots, where a slot fixes any set of input labels, output labels and new marks, or is the word edge. The old constraints stay and everything may be re-ranked.
   - Tiers are yours to list. A mark must be decidable from the input alone: the source's morpheme division, position, counts, word class. Never read one off the output. Six of the thirteen Kinyarwanda marks that worked were circular in that way.
   - A label on particular words is the last resort. Offer it only where forms have the same rows and different outputs, and mark one side of each such set.
3. **Give the language a function** in `search.py` if it has none. `uyghur()` is the shortest model to copy. It builds one row per candidate output: form id, slots as `{feature: {values}}`, the old violations from `checker/graphs.py`, and whether it is the attested one. Sampling the rivals is allowed and must be said.
4. **Run it**, plainest first: no new tier, then each mark, then labels.

   ```bash
   python3 lit/leftovers/search.py uyghur
   ```

   - "NO grammar" is exhaustive over the stated space, and a sample of rivals cannot make it wrong.
   - "Yes, with more than N" is a cap. It settles nothing.
   - A fit on sampled rivals is not a result until `confirm` has checked it against every output. An earlier Bemba sample gave grammars that failed there.
5. **Check it in the engine and price it.** Write each new constraint as a `Machine` or `per_slot` with a statement in the templates, rank them as `confirm` prints, and score the grammar. `tools/uyghur_repairs.py` shows how, without touching `models.py`. The engine must get the same forms right as the search did. Charge every label you invented as made up.
6. **Give a verdict for each repair**, by the rule in step 6 of `next-language`:
   - It costs more bits than it saves: it is a list of exceptions. Leave it out.
   - It costs less: tentative, until it predicts a form it was not made for.
   - Either way, name the form that would decide, as `lit/leftovers.md` does under "To decide".
7. **Record it**, the failures too. Add the rows to **Repairs** in the language log, as a dated line if the entry is already done. Add a section to `lit/leftovers.md` with the space, the sizes and the command. Change `STATUS.md` only if a verdict changed. Then use the `run-checks` skill.

Limits:

- Fitting is not explaining. A mark chosen with the misses in view restates them, and the write-up must say so.
- Do not widen the space to rescue a fit. If you do widen it, say why, and run every earlier stage again in the new space.
- A repair enters `models.py` only if it pays, and then through the model steps of `add-language`.
- Do not decide whether a label is given or made up. List it for a person.
- Stop when nothing in the space fits, or nothing that fits pays. Say which further forms would change that. More inventing will not.
