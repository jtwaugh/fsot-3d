"""The gap test of kill.py on the Itunyoso Triqui grammar, whose closure does not finish.

`realize` is a correspondence constraint, so C-005 does not cover this grammar: the gap is computed, not argued.
"""

import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kill import dropped, gap  # noqa: E402
from fsot.models import models  # noqa: E402


def run(weights):
    model = models()["itunyoso-triqui"]["foot"]
    g = model.grammar.grammar
    w = dict(zip(model.ranking, weights))
    gaps, rng = gap(g, w, 5000), random.Random(5)
    if gaps is None:
        return f"{weights}: gap above 5000"
    lost = sum(dropped(g, w, gaps, rng.choices(g.inputs, k=rng.randint(1, 10))) for _ in range(40))
    return f"{weights}: {len(g.step)} states, largest gap {max(gaps.values())}, needed states dropped on 40 inputs: {lost}"


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        print(*pool.map(run, [(8, 7, 6, 5, 4, 3, 2, 1), (128, 64, 32, 16, 8, 4, 2, 1)]), sep="\n")
