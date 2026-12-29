# Working on fsot

Read `STATUS.md` first, then `SPEC.md` if you will touch the engine. `MAP.md` says where everything is and what to edit for each kind of change: look there before searching. Update it when you add a file.

## Rules

- **Kill before proving.** Try to break a claim with a script before writing a proof. Record what was tested, the largest size reached, and the smallest size at which a violation could show up.
- **Novelty before proving.** `lit/novelty.md` needs a row for the claim, with the closest published result, before any proof is polished.
- **Two implementations.** `checker/` must never import from `src/fsot`. Any new engine output that a claim rests on is checked against it.
- **A cap hit is not a proof.** `closure(...).closed == False` means "not settled".
- **Say what kind of claim it is.** Theorem, exhaustive over a stated finite set, or conjecture. A theorem stays `draft` until a fresh reader has checked the proof.
- **Killed means done.** Record the counterexample in the card and move on.
- **Spec first.** Change `SPEC.md` before engine behaviour. Keep changes small enough to review in one sitting.
- Python standard library only. Checks should finish in about a minute.

## Left out on purpose

No planner, ticket queue, steward or role agents. Add one when the lack of it has cost something.
