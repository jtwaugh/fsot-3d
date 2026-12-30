---
name: audit-constraints
description: Audit the next language's constraints for how classically "OT" they are, write the commentary, and revise the account of what a possible constraint is. Use for the audit loop, or when asked how OT a constraint is.
---

One language per run. The queue is the Progress table in `lit/ot-audit.md`.

1. Read `lit/ot-audit.md` and `lit/meta-constraint.md`. Take the first language that is not done.
2. Measure before writing:

   ```bash
   python3 tools/audit.py copperbelt-bemba
   ```

   This gives each constraint's type with a smallest counterexample, and how often winners violate it. Read each statement in `tools/templates.py` and its window in `lit/odd-constraints.md`. For "needed", drop each constraint and run `fitting_ranking` from `checker/graphs.py` on the forms the grammar gets right.
3. Write one row per constraint, with a verdict in words and a reason. Then say what the language teaches.
4. Try to break the account. Run at least one test from "What would change it" that this language can decide. Give the sizes tested. A capped search settles nothing.
5. Revise `lit/meta-constraint.md`. If a condition fails, change or drop it, raise the version, and log what killed it. If nothing changed, say so in the log. Do not add a condition only to rescue one constraint.
6. Update the Progress table, then `STATUS.md` if the account changed. Run `python3 tools/test.py Map`, plus `Classes` if `tools/audit.py` or a model changed.

Limits:

- The account is a proposal. Do not call it a theorem or new.
- Do not change a model during an audit. Test variants in a scratch script and record the result.
- Do not decide whether a label is given or made up. List it for a person.
- Do not commit unless asked.

Stop the loop when every language is done and a full second pass leaves the account unchanged. Stop earlier if the next step needs a person, and say what is needed.
