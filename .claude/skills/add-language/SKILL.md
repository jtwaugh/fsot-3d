---
name: add-language
description: Add a language's published forms to fsot, or a constraint model for one, with its independent check. Use when entering evidence, writing or changing a model in models.py, or adding a constraint.
---

Read SPEC 6 (notation) and 7 (file format, and what a language must have) first. Published data go in `evidence/`, analysis in `models.py`, never the other way round.

**Data**
1. Write `evidence/<language>/forms.toml`. Every form needs its page, and `note` for any coding choice the source does not settle.
2. `python3 tools/evidence.py <language>` checks the file. "No model yet" is fine.
3. Update the language's row in SPEC 7.

**Model**
1. `src/fsot/models.py`: a function that builds the grammar, its ranking, and an entry in `models()`. List the forms it misses in `misses`.
2. `checker/graphs.py`: count the same constraints again from the description, without importing or copying from `src/fsot`. Add a `<language>_table`.
3. `tests/test_fragments.py`: a class like `Tsonga`: every form and random inputs against enumeration, the listed ranking, and no ranking fitting without any one constraint.
4. `tools/dashboard.py`: a line in `ABOUT` for each constraint. The build fails without one.
5. `python3 tools/evidence.py <language>`, then the `rebuild-site` and `run-checks` skills.
6. Say in `STATUS.md` what was found, including what fails.
