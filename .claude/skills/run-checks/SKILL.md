---
name: run-checks
description: Run fsot's tests and checks, all of them or only those a change touches. Use before saying a change works, and before a commit.
---

While working, run only what the change touches. The words are matched against test names:

```bash
python3 tools/test.py Bemba Fuzhou
```

Before saying it is done, run all three. They do not depend on each other:

```bash
python3 tools/test.py
```

```bash
python3 tools/evidence.py
```

```bash
python3 tools/cards.py
```

- The last line of `tools/test.py` must say `N of N tests`, 0 failed and 0 skipped. Skipped tests mean the Rust library is not built: `cargo build --release --manifest-path rust/Cargo.toml`.
- After changing the Python engine, compare it with the Rust port (`python3 tools/test.py Native`) as well as the checker.
- After changing a model that a claim names, run that claim's `kill.py` too. Its card says with which arguments.
- `site/` being stale is fixed with the `rebuild-site` skill, not by editing `site/`.
