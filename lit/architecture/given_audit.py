"""Audit every GIVEN tier in tools/labels.py: is it forced by minimal pairs, and does it pay in bits?

In tools/labels.py, labels from the source or from a general rule are currently free (M5).
lit/architecture.md notes a tension: the thesis says inherited distinctions must pay to stay, so
tradition-supplied tiers should be checked too.

For each modelled language and each non-surface tier listed in labels.GIVEN:
  - Forced misses: extra unavoidable misses if that tier alone is removed from the input rows (any grammar).
  - Constraints using it: which constraints of the best model read that tier.
  - Drop misses & bits: if those constraints are dropped from the ranking, how many forms are lost and how many
    data bits that costs, versus the bits of those constraints themselves (net bits saved).

usage: python3 lit/architecture/given_audit.py"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

import evidence  # noqa: E402
import labels  # noqa: E402
import score  # noqa: E402
import templates  # noqa: E402

from fsot import ot  # noqa: E402
from fsot.models import models  # noqa: E402


def forced_by_tier(forms, surface, tiers, drop_tier):
    """Minimum misses forced by input clashes with all tiers vs without drop_tier."""
    def clash_floor(kept):
        by_in = {}
        for f in forms:
            key = tuple(tuple(f[t].split()) for t in kept)
            by_in.setdefault(key, []).append(f["target"])
        miss = 0
        for outs in by_in.values():
            best = max(outs.count(o) for o in set(outs))
            miss += len(outs) - best
        return miss

    all_floor = clash_floor(tiers)
    without_floor = clash_floor([t for t in tiers if t != drop_tier])
    return without_floor - all_floor


def uses_tier(folder, ana_name, cname, grammar, tier):
    clauses = templates.statement(folder, ana_name, cname)
    if clauses is not None:
        return any(t == tier for c in clauses for t, _ in labels._named(c))
    return tier in score.strings(grammar.constraints[cname])


def audit_all():
    all_models = models()
    rows = []
    for folder, anas in all_models.items():
        if folder == "tlingit-dictionary":
            # include both Tlingit sets separately since sources disagree
            pass
        lang, forms = evidence.load(ROOT / "evidence" / folder / "forms.toml")
        usable = [f for f in forms if "fragment" in f]
        surface = lang["surface"]
        tiers = list(lang["tiers"])
        best_name, ana = min(anas.items(), key=lambda kv: len(kv[1].misses))
        g = ana.grammar
        distinct_forms = score.distinct(usable)
        values = score.slot_values(g, surface)
        inputs = [score.heard(f["fragment"], surface) for f in distinct_forms]
        targets = [f["target"] for f in distinct_forms]
        pairs = list(zip(inputs, targets))

        def eval_order(ranking):
            idx = [g.grammar.names.index(x) for x in ranking]
            order = lambda p: tuple(p[k] for k in idx)  # noqa: E731
            right = []
            for f in distinct_forms:
                ys = g.optimum(f["fragment"], order)[1]
                sounds = {score.heard(y, surface) for y in ys}
                right.append(len(sounds) == 1 and next(iter(sounds)) == f["target"])
            return right

        base_right = eval_order(ana.ranking)
        base_data = score.data_bits(pairs, base_right, values)
        given_map = labels.GIVEN.get(folder, {})
        made_tiers = {m.tier for m in labels.MADE.get(folder, ())}

        for tier in tiers:
            if tier == surface:
                continue
            is_given = tier in given_map or any(k.startswith(f"{tier}:") for k in given_map)
            if not is_given:
                continue
            forced = forced_by_tier(usable, surface, tiers, tier)
            users = [c for c in ana.ranking if uses_tier(folder, best_name, c, g, tier)]
            if users:
                rem_rank = [c for c in ana.ranking if c not in users]
                drop_right = eval_order(rem_rank) if rem_rank else [a == b for a, b in pairs]
                drop_data = score.data_bits(pairs, drop_right, values)
                extra_misses = drop_right.count(False) - base_right.count(False)
                worth_bits = drop_data - base_data
            else:
                extra_misses = 0
                worth_bits = 0.0
            status = "forced" if forced > 0 else ("saves" if worth_bits > 0 else "idle/untested")
            if tier in made_tiers:
                status += " (mixed GIVEN/MADE)"
            rows.append({
                "folder": folder,
                "analysis": best_name,
                "tier": tier,
                "forced": forced,
                "users": users,
                "drop_misses": extra_misses,
                "worth_bits": worth_bits,
                "status": status,
            })
    return rows


def main():
    rows = audit_all()
    print(f"{'Source':20s} {'Tier':11s} {'Forced':>6s} {'Users':>5s} {'DropMiss':>8s} {'WorthBits':>10s}  Status")
    print("-" * 82)
    for r in rows:
        print(
            f"{r['folder']:20s} {r['tier']:11s} {r['forced']:6d} {len(r['users']):5d} "
            f"{r['drop_misses']:8d} {r['worth_bits']:10.1f}  {r['status']}"
        )
    forced_n = sum(1 for r in rows if r["forced"] > 0)
    saves_n = sum(1 for r in rows if r["forced"] == 0 and r["worth_bits"] > 0)
    idle_n = sum(1 for r in rows if r["forced"] == 0 and r["worth_bits"] <= 0)
    print(f"\nTotal GIVEN non-surface tiers: {len(rows)} ({forced_n} forced by minimal pairs, {saves_n} not forced but save bits in model, {idle_n} neither).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
