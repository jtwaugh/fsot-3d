"""Tlingit: what the listed grammars missed before tú was relabelled and áa-náx̱ was entered in full.

    python3 lit/leftovers/relabel.py

Both changes were made on 2026-12-28. This undoes them one at a time and together."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("src", "tools", "lit/leftovers")]

import evidence  # noqa: E402
import search  # noqa: E402

from fsot import ot  # noqa: E402
from fsot.fragments import Fragment  # noqa: E402
from fsot.models import models  # noqa: E402

for folder in ("tlingit-dictionary", "tlingit"):
    lang, now = evidence.load(ROOT / "evidence" / folder / "forms.toml")
    then = search.as_searched(folder, [dict(f) for f in now])
    a = models()[folder]["clash"]
    score = ot(a.grammar.grammar, *a.ranking)
    print(folder)
    for name, morph, out in (
        ("as entered now", now, now),
        ("tú relabelled only", now, then),
        ("áa-náx̱ in full only", then, now),
        ("as first entered", then, then),
    ):
        missed = []
        for m, o in zip(morph, out):
            rows = {**{t: m[t] for t in lang["tiers"]}}
            heard = a.grammar.optimum(Fragment.parse(rows), score)[1]
            if not evidence.attested(heard, o, "tone"):
                said = {" ".join(c or "." for c in y.heard("tone")) for y in heard}
                missed.append(f"{o['id']} ({o['out']}, model {' or '.join(sorted(said))})")
        print(f"  {name}: {len(missed)} missed: {', '.join(missed)}")
