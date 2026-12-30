# What should a constraint be allowed to be?

Version 6, 2026-12-30. **A proposal, not a theorem.** It is revised after each batch of `ot-audit.md`, and the log at the end keeps what was dropped and why. Formal limits on constraints have been proposed before (`odd-constraints.md`), so nothing here is claimed as new.

The *meta-constraint* is the condition that a constraint must meet to be available to any grammar.

## Current account

> A possible constraint makes **one local complaint**, about **the output or about a change**, and leaves **exceptions to the ranking**.

The conditions apply to what a language **needs**, not to how we first wrote it. A listed constraint that fails is a counterexample only if no constraints that pass can replace it and still fit the forms. So a failure starts a search, and only a failed search counts against the account.

**Need is relative.** Whether a constraint or a clause is needed depends on which others are allowed. A claim that something is needed must therefore name the pool it was tested against.

Three things outside the constraints can do a constraint's work, and must be declared with them: **what is drawn** (tiers, spans, links between input and output), **which inputs are allowed**, and **which outputs are on offer**. A grammar passes only if it says what it assumes about all three.

| | Condition | Test | Standing |
|---|---|---|---|
| M1 | **Local.** It charges once per place, and each place is one or two neighbouring slots | Window in `odd-constraints.md` | 45 of the 57 constraints measured there. `reach_radical` failed as listed and has a one-slot replacement that loses no form. Triqui `realize` has no window on a string, but has a local replacement if links between input and output tones are drawn. The two serious failures left are Kinyarwanda `to_om` and `near`. Both choose the *nearest* free place, and the local replacements tried so far do not fit |
| M2 | **Two types.** It reads only the output, or it charges only changes | `tools/audit.py` | All but 5 constraints as listed. The four in Bemba and Kinyarwanda can all be replaced by classical ones with no form lost (Bemba on the 96 forms then entered). Uyghur `harmony` is untested. Known to be too loose, see below |
| M3 | **One complaint.** It cannot be split into two constraints that would each do a job | By hand. Failing M2 is a warning sign | Bemba `double` and Kinyarwanda `one_each` failed and were split. Half of `one_each` was then not needed at all. Suspects: Bemba `bounded`, Kinyarwanda `radical_on_feet` |
| M4 | **Exceptions come from ranking.** An "unless …" clause is allowed only where no ranking of simpler constraints fits. The simpler constraints must include a stated pool, and not only the rest of the same grammar | Remove the clause, add the pool, and search all rankings | **It has excluded three clauses.** Two are in Fuzhou, where "unless the syllable is last" gives way to "a last syllable does not change" and no output differs. Tsonga `spread` exempts the last slot. No ranking of the listed constraints can replace that, but one can once "no tone is lost" is allowed. The four clauses that passed earlier (Bade, Guarani, Bemba `second_half` and `late_start`) were tested only against their own grammars, so they are open again |
| M5 | **Given vocabulary.** It names only what the source or the language's history supplies. A name we made up has a price | `tools/labels.py`, `tools/score.py` | It covers scales and classes too: Fuzhou's series and depths come from a table, partly the source's and partly ours, and can be replaced by the letters of the finals at the price of more constraints. Whether a name is given is for a person to decide, not the loop |
| M6 | **Nothing hidden in the inputs or the outputs on offer.** If the grammar is right only because some inputs are never tried, or because some output is not a candidate, that gap is a constraint too, and has to be stated. For inputs this is OT's richness of the base, not a new idea | Run the grammar on every short input and compare its outputs with the language's. Add plausible outputs and refit | Outputs: tried on Fuzhou only. One replacement fitted only because *yʔ* was not a candidate. The listed grammar survives the wider list. Inputs: tried on Triqui only: 55 three-mora outputs from all inputs, 16 from the kind of input we use. Whether the other 39 are really missing is not known |

M1 to M3 are about **form**. Seven languages have been audited against them so far, in one order, and M1 still has open failures (reserve "universal" for what survives replay; see `architecture.md`). M4 and M5 are about **what a grammar must pay for**. M6 is about **where a restriction may live**. Which constraints a language has is left to its history (`strata.md`), so this account does not list any.

## Where it is weak

- **M2 is too loose.** A ban on new material in some place counts as faithfulness. Bade has two such constraints and Bemba four. The undo test was meant to tell them apart and does not (`ot-audit.md`). Either these are a legitimate kind of faithfulness, or we need another test. M4 only asks whether each is needed.
- **M2 may be cheap to satisfy.** Suppose GEN offers the unchanged candidate, and suppose a constraint never charges an output less than it charges that same output when nothing has changed. Then it is exactly the sum of one constraint of each type: what the output costs as its own input, plus the rest. So some failures of M2 can always be split away, at the price of more constraints. Bemba `double` is not one of these: its replacement charges differently and had to be refitted.
- **M1 may be too strict about "nearest".** Kinyarwanda `to_om` and `near` pick the closest free place. Nine local constraints in two sets were tried in their place, and no ranking fits (`ot-audit.md`, batch 3). That is not a proof that none exists. If none does, there are three ways out: allow distance, draw the span as part of the graph (`economy.md`), or let a tone move one step at a time.
- **Replacing is easier than refuting.** We look for replacements until one fits, so the account is protected by our own effort. For Tsonga we fixed a list of 24 single replacements before running any, but chose the combinations afterwards. For Fuzhou we fixed the first replacements beforehand and wrote the letter constraints after seeing the results. A fair test needs one pool for all languages.
- **M4 has no pool yet.** With a rich enough pool, perhaps any clause can be replaced, and M4 would then forbid them all. With an empty one it forbids few. Until the pool is fixed, M4 can fail a clause but cannot pass one.
- **M1 depends on the drawing.** Triqui `realize` fails on a string and passes with links. If any structure may be drawn, almost anything can be made local, so M1 says little unless the list of structures is fixed. So far we have used tiers, spreading and links.
- **"The unchanged candidate" may mean the wrong stage.** Fuzhou `tight_inside` counts as markedness because the tone tier never changes in our model. In the language the tone does change, and the trigger is then no longer heard. A constraint on an output vowel and an input tone would be neither type. Our format, with one surface tier, hides this, and only one form (6c) speaks to it.
- **M6 needs facts we mostly lack.** It asks which patterns a language does not have. A list of forms does not say.
- **It is not a limit on complexity.** Guarani meets every condition and still gives majority rule. If we want simple maps, that has to come from the ranking or the weights, not from the constraints.
- **It is blind to substance.** M1 to M3 are about form, and the price charges the same for every label. So a constraint and its mirror image are equally possible and equally cheap: a ban on H through a depressor costs what a ban on L does (`architecture/mirror.py`, 46 of 46). Languages are not so even-handed. The account says what shape a constraint has and nothing about which ones turn up. See `architecture.md`, "What the theory cannot see yet".
- **It was built from grammars we wrote.** Passing it shows our habits as much as anything about language.

## What would change it

| Test | If it goes one way | If it goes the other |
|---|---|---|
| Replace Uyghur `harmony`, which makes an output vowel agree with an *input* one. The version that reads only the output gets 55 forms, against 59 | Every failure of M2 so far was ours | M2 needs a third type, for vowels that agree with something no longer heard |
| Look for a local account of "nearest" in Kinyarwanda, or show there is none over a stated set | M1 stands as it is | M1 has to allow distance, spans or steps |
| Price the classical Bemba against the listed one (`tools/score.py`) | It is no dearer, so M2 costs nothing here | Being classical has a price, and M2 competes with description length |
| Split Bemba `bounded` into a limit and an exemption | M3 catches bundles that M2 misses | `bounded` really is one complaint, and M1 has to allow it |
| Count the bans on new material in the other languages | Common: give them a type of their own | Rare: treat them as repairs |
| Fix the list of what may be drawn (tiers, spreading, links) and measure every window again | Only "nearest" is left without a window: M1 means something | More fail, or the list has to keep growing: M1 is about our drawings |
| Enter more Fuzhou words with a loose-end final under a tight tone, and let output tones show | The vowel follows the tone that is heard: `tight_inside` is ordinary markedness | It follows the lost tone, as 6c suggests: a second case, beside Uyghur `harmony`, of an output that depends on something no longer heard |
| Look up which Triqui tone patterns do not occur | The extra outputs exist: the inputs hid nothing | They do not: the grammar needs another constraint, and M6 has caught its first case |
| Fix one pool for all languages ("no tone is lost", "nothing on the last slot" and the like) and test the four earlier clauses against it | They fall too: exemptions are our shorthand, and M4 is a real limit | Some survive: those languages need exemptions, and M4 has to say when |
| Put "no tone is lost" into the other tone languages | It replaces listed constraints there as well: a candidate for a shared stock | It helps only in Triqui and Tsonga |

## Log

| Version | Account | What happened to it |
|---|---|---|
| 0 | Moreton's two types are enough | **Dropped 2026-12-29.** Too strict for Bemba `double` and `quiet_start`, too loose for Bade `derived-link` |
| 1 | M1 to M5, with M2 thought too strict for Bemba and an undo test proposed to replace M4 | **Revised 2026-12-29.** M2 was not too strict: Bemba fits with classical constraints only. The undo test failed to separate anything we wanted separated, so M4 stays |
| 2 | M1 to M5. Failing M2 is now read as a sign that M3 fails too | **Revised 2026-12-29.** Half right. Kinyarwanda `one_each` was a bundle, but `not_rightward` was only badly worded. Also dropped: the suggestion that all three distance constraints cost forms to replace. `reach_radical` costs none |
| 3 | M1 to M5, applied to what a language needs and not to our first wording. "Nearest" is the open problem for M1, and Uyghur `harmony` for M2 | **Revised 2026-12-30.** It looked only at constraints. In Triqui these are all classical, yet the grammar leans on toneless inputs and on what is drawn |
| 4 | M1 to M5, plus M6, and the drawing and the inputs must be declared. The open problems of version 3 stand | **Revised 2026-12-30.** M4 was tested against each grammar's own constraints. In Tsonga that makes a clause look necessary when it is not |
| 5 | M1 to M6. Need is relative to a stated pool, which M4 must name. M4 has its first exclusion, and four earlier passes are open again | **Revised 2026-12-30.** It asked about inputs but not about outputs. In Fuzhou a replacement fitted only because a candidate was missing |
| 6 | M1 to M6. The outputs on offer must be declared too, and M6 covers them. M4 has excluded three clauses. A vowel that depends on a tone no longer heard is a new worry for M2 | Current |
