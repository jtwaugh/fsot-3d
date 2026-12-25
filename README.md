# fsot

Finite-state tools for Optimality Theory (OT) and Harmonic Grammar (HG), and a small research project on where the two differ in computational power.

It continues [jtwaugh/fsot](https://github.com/jtwaugh/fsot) (2018, Python 2), rewritten for Python 3 with no dependencies.

## Try it

```python
from fsot import contenders, hg, optimum, ot
from fsot.examples import ot_majority, thesis_ab

contenders(thesis_ab(), "AAA")           # every profile some ranking selects, with its outputs

g = ot_majority()
optimum(g, "aabbb", ot(g, "agree", "id"))    # strict ranking: the majority value wins
optimum(g, "aabbb", hg(g, agree=1, id=1))    # weights: keep both runs
```

Run it with `PYTHONPATH=src python3`. Python 3.11 or later.

## Faster: the Rust engine

`fsot.native` has the same `closure`, `optimum` and `contenders`, run by the Rust port in `rust/` (SPEC 8). Build it once, and again after changing `rust/`:

```bash
cargo build --release --manifest-path rust/Cargo.toml
```

The Python engine stays the reference. `tests/test_native.py` compares the two, and is skipped if the library is not built.

## Checks

```bash
python3 -m unittest discover tests
```

```bash
python3 tools/evidence.py
```

```bash
python3 tools/cards.py
```

```bash
python3 claims/C-002-hg-local/kill.py 3
```

```bash
python3 claims/C-002-hg-local/kill_bound.py
```

```bash
python3 claims/C-002-hg-local/kill_random.py
```

## Dashboard

One page with a list on the left and a record on the right: a guide for readers new to the subject, then the words, grammars, rules, choices, claims and sources, linked to each other. This writes `build/dashboard.html`; run it again after a change.

```bash
python3 tools/dashboard.py
```

The site at [fsot.jtwaugh.com](https://fsot.jtwaugh.com) is the same page as separate HTML, CSS and JavaScript files in `site/`. A test fails if they are out of date. To rebuild them:

```bash
python3 tools/dashboard.py --site
```

`tools/push_public.sh` pushes `main` to the public repository, and Vercel deploys `site/` from there. Use it instead of `git push`: it leaves out an old Finnish word list, which has no licence and is no longer used.

Each word has its tableaux, its layers drawn flat and in 3D, and how many layers the data force: the fewest that tell it apart from every form of its language with a different output. That is a lower bound for the forms as coded. `tools/tiers.py` works it out.

The guide's essays are in `dashboard/notes.toml`. The comparisons between grammars are in `dashboard/choices.toml`, with their numbers copied from the files they name.

## Where things are

| Path | Contents |
|---|---|
| `STATUS.md` | What is known, what is open, what to do next |
| `SPEC.md` | What the engine computes, graph fragments, the evidence format, and candidate languages |
| `evidence/` | Published forms, one folder per language |
| `claims/` | One folder per claim, with a `card.toml` |
| `lit/novelty.md` | Each claim against the closest published result |
| `dashboard/` | The page that `tools/dashboard.py` fills with data, and the text of its guide and choices |
| `site/` | The built page that is deployed; do not edit it by hand |
| `src/fsot/` | The engine, `fragments.py` and the language models in `models.py` |
| `rust/` | The Rust port of the engine, called through `src/fsot/native.py` |
| `checker/` | Brute force over strings and graphs, sharing no code with the engine |

MIT licence, copyright James Waugh. The Finnish word list in `lit/economy/kotus/` is from Kotus, under the GNU LGPL.
