"""Tlingit: what the listed grammars miss if the stem tú is labelled n (determiner or noun) instead of b.

    python3 lit/leftovers/relabel.py"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("src", "tools")]

import evidence  # noqa: E402

from fsot import ot  # noqa: E402
from fsot.fragments import Fragment  # noqa: E402
from fsot.models import models  # noqa: E402

for folder, changed in (("tlingit-dictionary", ["tú-g̱áa", "tú-dáx̱", "tú-dé", "tú-náx̱", "tú-wu"]), ("tlingit", ["5a", "51a"])):
    lang, forms = evidence.load(ROOT / "evidence" / folder / "forms.toml")
    a = models()[folder]["clash"]
    assert set(changed) <= {f["id"] for f in forms}
    for f in forms:
        if f["id"] in changed:
            assert f["morph"].startswith("b "), f["id"]
            rows = {**{t: f[t] for t in lang["tiers"]}, "morph": "n" + f["morph"][1:]}
            f["fragment"] = Fragment.parse(rows)
    score = ot(a.grammar.grammar, *a.ranking)
    heard = {f["id"]: a.grammar.optimum(f["fragment"], score)[1] for f in forms}
    wrong = [f for f in forms if not evidence.attested(heard[f["id"]], f, "tone")]
    print(f"{folder}: listed misses {sorted(a.misses)}")
    for f in wrong:
        said = {" ".join(c or "." for c in y.heard("tone")) for y in heard[f["id"]]}
        print(f"  with tú as n, misses {f['id']}: source {f['out']}, model {' or '.join(sorted(said))}")
