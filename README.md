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

Constraints, corpus (with graphs and tableaux) and citations in one page. This writes `build/dashboard.html`; run it again after a change.

```bash
python3 tools/dashboard.py
```

It also writes `build/tiers.html`, which draws each form in 3D: the slots on an axis and the tiers around it. Forms are sorted by how many tiers the data force, the fewest that tell a form apart from every form of its language with a different output. That is a lower bound for the forms as coded. To rebuild only this page:

```bash
python3 tools/tiers.py
```

## Where things are

| Path | Contents |
|---|---|
| `STATUS.md` | What is known, what is open, what to do next |
| `SPEC.md` | What the engine computes, graph fragments, the evidence format, and candidate languages |
| `evidence/` | Published forms, one folder per language |
| `claims/` | One folder per claim, with a `card.toml` |
| `lit/novelty.md` | Each claim against the closest published result |
| `dashboard/` | The pages that `tools/dashboard.py` and `tools/tiers.py` fill with data |
| `src/fsot/` | The engine, `fragments.py` and the language models in `models.py` |
| `rust/` | The Rust port of the engine, called through `src/fsot/native.py` |
| `checker/` | Brute force over strings and graphs, sharing no code with the engine |

MIT licence, copyright James Waugh.
