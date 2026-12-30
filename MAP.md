# Map

Where things are, so that nobody has to search for them. `tests/test_map.py` fails if a path here does not exist, or if a file in `src/fsot`, `tools`, `checker`, `tests` or `dashboard`, or a note in `lit/`, is not listed.

## Start here

| Path | Contents |
|---|---|
| `STATUS.md` | What is known, what is open, what to do next, and dead ends |
| `SPEC.md` | What the engine computes (1–5), graph fragments (6), the evidence format and candidate languages (7), the Rust port (8) |
| `CLAUDE.md` | Rules for working here |
| `README.md` | What the project is, and the commands |

## To change…

| What | Where | Then |
|---|---|---|
| The look of the site | `dashboard/style.css`, `dashboard/app.js`, `dashboard/index.html` | `python3 tools/dashboard.py --look` |
| The words of the guide | `dashboard/notes.toml`; the first page is `start()` in `dashboard/app.js` | `python3 tools/dashboard.py --site` |
| The comparisons between grammars | `dashboard/choices.toml` | `python3 tools/dashboard.py --site` |
| What is said about a constraint on the site | `ABOUT` in `tools/dashboard.py` | `python3 tools/dashboard.py --site` |
| A language's data | `evidence/<language>/forms.toml` | `python3 tools/evidence.py <language>` |
| A language's constraints | `src/fsot/models.py`, one function per language, listed in `models()` | The language's class in `tests/test_fragments.py` |
| The engine | `SPEC.md` first, then `src/fsot/` and `rust/src/` | `python3 tools/test.py` |
| A claim | `claims/C-…/card.toml` and `proof.md`, and its row in `lit/novelty.md` | `python3 tools/cards.py`, then `python3 tools/dashboard.py --site` |

## Engine: `src/fsot/`

| Path | Contents |
|---|---|
| `src/fsot/grammar.py` | `Grammar`: a table of symbol pairs and constraint machines, compiled to arcs |
| `src/fsot/engine.py` | `contenders`, `optimum`, and the scores `ot` and `hg` |
| `src/fsot/rational.py` | `closure`: the certificate that a map is finite-state |
| `src/fsot/fragments.py` | Graph fragments and `FragmentGrammar`, which compiles them to the engine |
| `src/fsot/models.py` | The constraints and rankings of each language. `models()` builds a language when it is first asked for |
| `src/fsot/examples.py` | Small string grammars used by tests and claims |
| `src/fsot/native.py` | Calls the Rust port in `rust/`, with the same arguments and results |
| `src/fsot/__init__.py` | What `from fsot import …` offers |

## Independent checks: `checker/`

Must never import from `src/fsot`.

| Path | Contents |
|---|---|
| `checker/brute.py` | Brute force over strings |
| `checker/graphs.py` | Brute force over graphs, with every language's constraints written a second time: `<language>` counts violations, `<language>_table` scores every output |

## Tools and tests

| Path | Contents |
|---|---|
| `tools/test.py` | Runs the tests, several at a time |
| `tools/evidence.py` | Runs every model on every published form |
| `tools/cards.py` | Checks the claim cards |
| `tools/dashboard.py` | Builds the site: `collect` computes the data, `site` and `page` write it |
| `tools/tiers.py` | Which layers each form forces |
| `tools/score.py` | Prices every model in bits, against shuffled outputs and against its rivals |
| `tools/templates.py` | The constraint templates every language shares, their price, and each constraint stated with them |
| `tools/audit.py` | Which constraints are markedness, faithfulness or neither, and how often winners violate them |
| `tools/critic.py` | Facts about one grammar for a critic to judge, and a packet without our notes. `python3 tools/critic.py copperbelt-bemba bounded` |
| `tools/labels.py` | Which labels we made up, and the price of each. A new tier needs a line here |
| `tools/deposits.py` | Deposit date, commit, and forcing forms for every modelled tier and constraint |
| `tools/uyghur_repairs.py` | Prices the repairs and cut-down grammars tried for Uyghur |
| `tools/rivals.py` | The smallest Kinyarwanda verb that rival rules disagree on |
| `tools/push_public.sh` | Pushes to the public repository. Use it instead of `git push` |
| `tests/test_engine.py` | The engine against `checker/brute.py` |
| `tests/test_score.py` | The scorer on cases with a known answer |
| `tests/test_fragments.py` | Fragments and models against `checker/graphs.py`, one class per language |
| `tests/test_native.py` | The Rust port against the Python engine |
| `tests/test_dashboard.py` | The site's data, and that `site/` is up to date |
| `tests/test_tiers.py` | `tools/tiers.py` against the raw files |
| `tests/test_audit.py` | `tools/audit.py` against `checker/graphs.py` on short words |
| `tests/test_critic.py` | `tools/critic.py` against `checker/graphs.py`, and on a made-up language whose grammar is right |
| `tests/test_architecture.py` | Checks for the measurement scripts in `lit/architecture/` |
| `tests/test_language_log.py` | That every language added by the loop has a finished entry in the log |
| `tests/test_map.py` | This file |

## Site

| Path | Contents |
|---|---|
| `dashboard/index.html` | The empty page |
| `dashboard/style.css` | All styles. Colours are variables at the top |
| `dashboard/app.js` | Everything drawn in the browser. One function per kind of record: `wordRecord`, `grammarRecord`, `ruleRecord`, `choiceRecord`, `claimRecord`, `sourceRecord` |
| `dashboard/notes.toml` | The guide's essays, and the plain wording of each claim |
| `dashboard/choices.toml` | The comparisons between grammars |
| `site/` | Built from the above and deployed. Do not edit it. `site/data.js` is about 1.7 MB: do not read it whole |

## Research

| Path | Contents |
|---|---|
| `evidence/` | Published forms, one `forms.toml` per language |
| `claims/` | One folder per claim: `card.toml`, usually `kill.py`, and `proof.md` if there is a proof |
| `lit/novelty.md` | Each claim against the closest published result |
| `lit/odd-constraints.md` | What makes a constraint odd |
| `lit/ot-audit.md` | How classically OT each constraint is, one language at a time. The loop is `.claude/skills/audit-constraints/SKILL.md` |
| `lit/critic-calibration.md` | Whether the blind critic finds what we already know. How to run it is `.claude/skills/critique-grammar/SKILL.md` |
| `lit/meta-constraint.md` | Our current account of what a constraint may be, with a log of dropped versions |
| `lit/economy.md` | The economy principle. Its scripts are in `lit/economy/` |
| `lit/strata.md` | Where strata come from |
| `lit/architecture.md` | What kind of object the project is: a fixed measure over dated deposits, the linguists it sides with, what it cannot see yet, and where the repository disagrees with itself. Its script is in `lit/architecture/` |
| `lit/finnish.md` | The principle applied to Finnish harmony |
| `lit/tsua.md` | The principle applied to Tsua depression |
| `lit/score.md` | How much each grammar saves over shuffled outputs, and which rival is shorter |
| `lit/language-log.md` | How each new language was chosen and what came of it, one entry per round of the `next-language` skill. Its repair step is the `repair-misses` skill |
| `lit/remaining-20.md` | The last 20 forms missed, explained for a general reader |
| `lit/leftovers.md` | The forms the listed models get wrong, and the search for tiers and constraints that fix them. Its scripts are in `lit/leftovers/`. How to run it on a language is `.claude/skills/repair-misses/SKILL.md` |
| `lit/cua-prompt.md` | Brief for a new session: Cua. Not run |
| `lit/khoekhoe-prompt.md` | Brief for a new session: Khoekhoe. Not run |
| `lit/uyghur-prompt.md` | Brief for a new session: Uyghur. Not run |
| `lit/exception-price.md` | Literature review on what an exception should cost next to a rule, small-sample MDL, printed examples, and formulas applied to Uyghur |
| `lit/exception-price-prompt.md` | Brief for a new session: a literature review on what an exception should cost next to a rule. Run 2026-12-30 |
| `lit/tsua-prompt.md` | Brief for a new session: Tsua. Run in part |
