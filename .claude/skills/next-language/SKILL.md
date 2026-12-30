---
name: next-language
description: Run one round of the language loop - choose the next language, enter it, model it, price it and log every decision in lit/language-log.md. Use when asked for the next language, or for a round of the loop.
---

One round takes one language from choice to verdict. **The log is part of the round**, not a report on it: each part below is written when it happens, and `tests/test_language_log.py` fails on a modelled language whose entry is unfinished. Do one round, then stop, unless the user has asked for more.

Never rewrite an earlier entry. If one turns out wrong, add a dated line under it. A language that is dropped keeps its entry.

1. **Choose.** Read the last entries in `lit/language-log.md` and the candidates in SPEC 7. New candidates are welcome: add them to the table first. Open an entry with `Status: open` and write **Choice**: every candidate weighed, why this one, why not each of the others, and what you expect, stated so that it can turn out wrong. List what you had already seen of the data. Commit the entry **before entering any form**.
2. **Read.** Follow the data steps of the `add-language` skill. Enter every form the chosen passage gives, not only those that fit (record attested variation under `variation` rather than dropping it silently). Write **Source**: pages read, forms entered, forms left out and why. Commit before modelling. If the source fails the requirements in SPEC 7, go to step 7 with the outcome `dropped`.
3. **Old stock.** Before writing any new constraint, score the newly entered forms under the frozen constraint stock already in `tools/templates.py` (run `lit/architecture/old_stock.py` or carry over matching statements by tier arity). Write **Old stock**: how many forms are reachable and jointly fitted by old stock alone, and the prequential surprise bits before anything new is added. Commit before writing language-specific constraints.
4. **Model.** Follow the model steps of `add-language`. Start from constraints other languages here use, or that the source proposes. State each in `tools/templates.py`, declare every new tier or label in `tools/labels.py`, and record deposit dates and forcing forms in `tools/deposits.py`.
5. **Price.** `python3 tools/score.py <language> -v`. Write **Result**: forms missed, bits saved over the best shuffle, bits a form, and the total of each rival grammar. Also price the grammar with constraints left out, and without each label we made up: round 1 found much shorter ones that way.
6. **Repair.** Use the `repair-misses` skill: it searches a stated space of new tiers and constraints for the misses, confirms what fits against every output, and prices it. Repairs taken from the source's own account are priced the same way. Log each under **Repairs**, the failures too: the constraint, the misses it removes, its price with labels, and whether it pays.
   - It costs more than it saves: it is a list of exceptions. Leave it out.
   - It costs less: keep it as *tentative* until it predicts a form it was not made for.
   - **You do not decide whether a label you invented is given or made up.** Charge for it as `MADE`, and list it under **Labels to rule on** for the user.
7. **Close.** Write **Outcome**: `kept`, `tentative` or `dropped`, whether the expectation held, and what this says about the next choice. Set `Status: done`. Update SPEC 7 and `STATUS.md`, then use the `rebuild-site` and `run-checks` skills. Commit, and stop for review.
