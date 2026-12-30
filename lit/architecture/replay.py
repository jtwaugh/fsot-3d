"""Order-of-entry replay experiment (lit/architecture.md, "History can be run again").

Tests Gould's replay / Mufwene's Founder Principle on fsot in two ways:
  Part A — Sequential constraint-stock replay across 4 concrete entry orders:
    1. Actual git entry order
    2. Non-Bantu-first order
    3. Bantu-first order
    4. Reverse actual order
    At step t, language L_t is evaluated against the cumulative transferred constraint stock built
    ONLY from languages L_1..L_{t-1} (prequential transfer). We measure how many of L_t's fitted
    forms are reachable and jointly fitted by the stock so far, and how many native constraints
    must be deposited for L_t to reach its full fit (exact minimum for k <= 2, or greedy minimal
    deposit set as an explicit upper bound when k > 2).

  Part B — Exact meta-constraint & mechanism discovery replay across all 9! = 362,880 entry orders:
    Computes when each theoretical pressure (M1 non-local, M2 non-Moreton, derived-only bans,
    M4 exemptions, M5 made-up labels, untemplated programs, contours, owner links, majority rule)
    is first encountered in each named order and across all 9! permutations.

usage: python3 lit/architecture/replay.py"""

import itertools
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "lit/architecture"), str(ROOT / "tools"), str(ROOT / "src"), str(ROOT)]

import evidence  # noqa: E402
import labels  # noqa: E402
import old_stock  # noqa: E402
import templates  # noqa: E402

from fsot.models import models  # noqa: E402

PRIMARY = dict(old_stock.TARGETS)

ORDERS = {
    "actual": [
        "western-bade", "itunyoso-triqui", "tsonga", "fuzhou-min",
        "copperbelt-bemba", "paraguayan-guarani", "tlingit-dictionary",
        "kinyarwanda", "uyghur",
    ],
    "non-bantu-first": [
        "paraguayan-guarani", "uyghur", "fuzhou-min", "tlingit-dictionary",
        "itunyoso-triqui", "western-bade", "tsonga", "copperbelt-bemba",
        "kinyarwanda",
    ],
    "bantu-first": [
        "kinyarwanda", "copperbelt-bemba", "tsonga", "western-bade",
        "itunyoso-triqui", "fuzhou-min", "paraguayan-guarani",
        "tlingit-dictionary", "uyghur",
    ],
    "reverse": [
        "uyghur", "kinyarwanda", "tlingit-dictionary", "paraguayan-guarani",
        "copperbelt-bemba", "fuzhou-min", "tsonga", "itunyoso-triqui",
        "western-bade",
    ],
}

# Measured triggers per language for Part B (from lit/ot-audit.md, lit/meta-constraint.md,
# tools/labels.py, tools/templates.py, STATUS.md).
TRIGGERS = {
    "M1_nonlocal": {
        "itunyoso-triqui", "copperbelt-bemba", "uyghur", "kinyarwanda",
    },
    "M2_non_moreton": {
        "copperbelt-bemba", "kinyarwanda", "uyghur",
    },
    "derived_only_faith": {
        "western-bade", "copperbelt-bemba",
    },
    "M4_exemption": {
        "western-bade", "paraguayan-guarani", "copperbelt-bemba",
    },
    "M5_made_label": {
        "copperbelt-bemba", "kinyarwanda", "tlingit-dictionary", "uyghur",
    },
    "program_fallback": {
        "itunyoso-triqui", "fuzhou-min", "copperbelt-bemba", "kinyarwanda",
    },
    "contour_tier": {
        "tsonga",
    },
    "owner_links": {
        "kinyarwanda",
    },
    "majority_rule": {
        "paraguayan-guarani",
    },
}


def _prep_language(folder):
    """Precompute candidates, native evaluation matrix, and transferred donor evaluation rows
    tagged by donor language, so any prefix of donor languages can be sliced instantly."""
    all_models = models()
    surfaces = {f: evidence.load(ROOT / "evidence" / f / "forms.toml")[0]["surface"] for f in templates.STATEMENTS}
    ana_name = PRIMARY[folder]
    lang, forms = evidence.load(ROOT / "evidence" / folder / "forms.toml")
    surface = lang["surface"]
    ana = all_models[folder][ana_name]
    g = ana.grammar
    usable = [f for f in forms if "fragment" in f and f["id"] not in ana.misses]

    cands_info = [old_stock.enumerate_candidates(folder, ana, f, surface) for f in usable]
    native_names = list(ana.ranking)
    native_mats = [
        [tuple(old_stock.eval_native(g, cn, l, p) for p in paths) for l, paths, _, _ in cands_info]
        for cn in native_names
    ]

    # Build transferred statements separately per donor language (keeping donor tag for each)
    raw_pool = old_stock.transfer_pool(folder, g, surface, all_models, surfaces)
    # Wait: transfer_pool deduplicates across donors by renamed clauses, keeping only the FIRST donor.
    # For accurate prefix slicing in replay, collect per-donor statements explicitly!
    donor_rows = {}  # donor_folder -> list of (clauses, per_form_costs)
    for d_folder in PRIMARY:
        if old_stock.same_language(d_folder, folder):
            continue
        # Filter donor_items to just d_folder by passing a 1-language subset? Simpler: call helper below.
        donor_rows[d_folder] = []

    # Build per-donor transferred statements directly
    t_labels = {t: [l for l in g.labels[t] if l is not None] for t in g.tiers}
    t_non_surf = [t for t in g.tiers if t != surface]

    for d_folder in PRIMARY:
        if old_stock.same_language(d_folder, folder):
            continue
        d_surf = surfaces[d_folder]
        d_items = []
        d_ana0 = next(iter(all_models[d_folder].values()))
        for cn, cl in templates.STATEMENTS.get(d_folder, {}).items():
            d_items.append((cn, cl, d_ana0.grammar))
        for (df, da), cons in templates.OWN.items():
            if df == d_folder:
                for cn, cl in cons.items():
                    d_items.append((f"{da}:{cn}", cl, all_models[df][da].grammar))

        local_pool = {}
        for cn, clauses, d_g in d_items:
            d_labels = {t: [l for l in d_g.labels[t] if l is not None] for t in d_g.tiers}
            refs, contours = old_stock.clause_refs(clauses)
            if any(t == d_surf and surface not in g.contours for t in contours):
                continue
            if any(t != d_surf for t in contours):
                continue
            if d_surf in refs and refs[d_surf]:
                surf_lmaps = old_stock.label_bijections(d_labels[d_surf], t_labels[surface])
                if not surf_lmaps:
                    continue
            else:
                surf_lmaps = [{}]
            other_tiers = [t for t in refs if t != d_surf]
            tier_choices = []
            ok = True
            for dt in other_tiers:
                opts = [tt for tt in t_non_surf if len(t_labels[tt]) == len(d_labels[dt])]
                if not opts:
                    ok = False
                    break
                tier_choices.append(opts)
            if not ok:
                continue
            emitted = 0
            for chosen in itertools.product(*tier_choices):
                if len(set(chosen)) != len(chosen):
                    continue
                tier_map = {d_surf: surface, **dict(zip(other_tiers, chosen))}
                lmap_lists = [surf_lmaps]
                lmap_keys = [d_surf]
                for dt, tt in zip(other_tiers, chosen):
                    lmap_lists.append(old_stock.label_bijections(d_labels[dt], t_labels[tt]) if refs[dt] else [{}])
                    lmap_keys.append(dt)
                for lcombo in itertools.product(*lmap_lists):
                    lmaps = dict(zip(lmap_keys, lcombo))
                    renamed = tuple(old_stock.rename_clause(c, tier_map, lmaps) for c in clauses)
                    local_pool.setdefault(renamed, cn)
                    emitted += 1
                    if emitted >= old_stock.MAX_PER_DONOR_CONSTRAINT:
                        break
                if emitted >= old_stock.MAX_PER_DONOR_CONSTRAINT:
                    break

        # Evaluate and deduplicate within this donor
        seen_sig = set()
        for clauses in local_pool:
            comp = old_stock.compile_statement(clauses, g)
            pf = []
            useful = False
            for linked, paths, _, _ in cands_info:
                row = tuple(old_stock.eval_compiled(comp, linked.slots, p) for p in paths)
                pf.append(row)
                if len(set(row)) > 1:
                    useful = True
            if useful:
                sig = tuple(pf)
                if sig not in seen_sig:
                    seen_sig.add(sig)
                    donor_rows[d_folder].append(pf)

    att_unatt = []
    for _, paths, att, _ in cands_info:
        att_set = set(att)
        unatt = [i for i in range(len(paths)) if i not in att_set]
        att_unatt.append((att, unatt))

    return {
        "folder": folder,
        "fitted": len(usable),
        "native_names": native_names,
        "native_mats": native_mats,
        "donor_rows": donor_rows,
        "att_unatt": att_unatt,
    }


def eval_step(prep, prior_donors):
    """Evaluate one language given only the donor languages in prior_donors."""
    n_native = len(prep["native_names"])
    # Deduplicate pool across prior_donors
    seen = set()
    pool_mats = []
    for d in prior_donors:
        for pf in prep["donor_rows"].get(d, ()):
            sig = tuple(pf)
            if sig not in seen:
                seen.add(sig)
                pool_mats.append(pf)

    all_mats = prep["native_mats"] + pool_mats
    forms_data = [(att, unatt, [m[fi] for m in all_mats]) for fi, (att, unatt) in enumerate(prep["att_unatt"])]
    pool_idx = list(range(n_native, n_native + len(pool_mats)))

    if not pool_idx:
        # Step 1 (empty stock): 0 reachable, all native constraints needed
        return 0, 0, n_native, True, 0

    best_old, reach_old, _, reachable = old_stock.max_forms_old_stock(forms_data, pool_idx, time_budget=1.2)
    unreach = [i for i in range(len(forms_data)) if i not in set(reachable)]

    # Exact minimum native additions for k = 0, 1, 2 (or up to n_native when C(n, k) <= 80)
    min_add = None
    exact = True
    for k in range(n_native + 1):
        if k == 0:
            if not unreach and old_stock.rcd_fits(forms_data, pool_idx, max_branches=15) is not None:
                min_add = 0
                break
            continue
        combos = list(itertools.combinations(range(n_native), k))
        if len(combos) > 80:
            exact = False
            break
        for sub in combos:
            cset = list(sub) + pool_idx
            if any(old_stock.rcd_fits([forms_data[i]], cset, max_branches=6) is None for i in unreach):
                continue
            if old_stock.rcd_fits(forms_data, cset, max_branches=15) is not None:
                min_add = k
                break
        if min_add is not None:
            break

    if min_add is None:
        # Greedy top-down pruning from full native set to get a clean upper bound
        kept = list(range(n_native))
        for c in list(kept):
            trial = [x for x in kept if x != c]
            if old_stock.rcd_fits(forms_data, trial + pool_idx, max_branches=15) is not None:
                kept = trial
        min_add = len(kept)

    return reach_old, best_old, min_add, exact, len(pool_mats)


def part_b_permutations():
    """Exact statistics over all 9! = 362,880 entry orders."""
    langs = list(PRIMARY)
    n = len(langs)
    # Closed-form exact expected step of first appearance for k triggers among n items is (n + 1) / (k + 1).
    # We also compute exact medians and pairwise precedence probabilities across all 9! = 362,880 orders.
    pos_counts = {prop: [0] * n for prop in TRIGGERS}
    m2_before_m5 = 0
    bantu_first_3 = 0
    bantu = {"tsonga", "copperbelt-bemba", "kinyarwanda"}
    total = 0

    for perm in itertools.permutations(langs):
        total += 1
        idx = {l: i for i, l in enumerate(perm)}
        for prop, ts in TRIGGERS.items():
            first = min(idx[l] for l in ts)
            pos_counts[prop][first] += 1
        if min(idx[l] for l in TRIGGERS["M2_non_moreton"]) < min(idx[l] for l in TRIGGERS["M5_made_label"]):
            m2_before_m5 += 1
        if any(perm[i] in bantu for i in range(3)):
            bantu_first_3 += 1

    stats = {}
    for prop, counts in pos_counts.items():
        mean = sum((i + 1) * c for i, c in enumerate(counts)) / total
        acc = 0
        median = n
        for i, c in enumerate(counts):
            acc += c
            if acc * 2 >= total:
                median = i + 1
                break
        stats[prop] = {
            "k": len(TRIGGERS[prop]),
            "mean": mean,
            "median": median,
            "p_first3": sum(counts[:3]) / total,
            "actual": min(ORDERS["actual"].index(l) for l in TRIGGERS[prop]) + 1,
            "non_bantu": min(ORDERS["non-bantu-first"].index(l) for l in TRIGGERS[prop]) + 1,
            "bantu_first": min(ORDERS["bantu-first"].index(l) for l in TRIGGERS[prop]) + 1,
        }
    return stats, m2_before_m5 / total, bantu_first_3 / total, total


def main():
    t0 = time.monotonic()
    with ProcessPoolExecutor(4) as pool:
        preps = {p["folder"]: p for p in pool.map(_prep_language, list(PRIMARY))}
    print(f"Prepped all 9 languages in {time.monotonic() - t0:.1f}s.\n", flush=True)

    print("=== PART A: SEQUENTIAL CONSTRAINT-STOCK REPLAY ===")
    summary = []
    for name, order in ORDERS.items():
        print(f"\nOrder: {name}")
        print(f"  {'Step':>4s} {'Language':20s} {'Pool':>5s} {'Reach':>9s} {'OldBest':>8s} {'NewDeps':>9s} {'CumDeps':>8s}")
        cum = 0
        tot_reach = 0
        tot_best = 0
        tot_forms = 0
        for step_i, folder in enumerate(order, 1):
            prior = order[: step_i - 1]
            reach, best, add, exact, psize = eval_step(preps[folder], prior)
            cum += add
            tot_reach += reach
            tot_best += best
            tot_forms += preps[folder]["fitted"]
            tag = "" if exact else "<="
            print(
                f"  {step_i:4d} {folder:20s} {psize:5d} {reach:4d}/{preps[folder]['fitted']:<4d} "
                f"{best:8d} {tag + str(add):>9s} {cum:8d}",
                flush=True,
            )
        summary.append((name, tot_reach, tot_best, tot_forms, cum))

    print("\nSummary across orders (total native deposits required vs 75 total native constraints across 9 languages):")
    for name, tr, tb, tf, cum in summary:
        print(f"  {name:18s}: prequential reach={tr:3d}/{tf} ({100*tr/tf:.1f}%), old-best={tb:3d}/{tf} ({100*tb/tf:.1f}%), cumulative deposits={cum}")

    print("\n=== PART B: EXACT META-CONSTRAINT DISCOVERY REPLAY (9! = 362,880 ORDERS) ===")
    stats, p_m2_m5, p_bantu3, total = part_b_permutations()
    print(f"Checked all {total:,} permutations.\n")
    print(f"{'Property':20s} {'k/9':>4s} {'Actual':>7s} {'NonBantu':>9s} {'Bantu1st':>9s} {'Mean':>6s} {'Median':>7s} {'P(<=3)':>7s}")
    print("-" * 76)
    for prop, s in stats.items():
        print(
            f"{prop:20s} {s['k']:>2d}/9 {s['actual']:7d} {s['non_bantu']:9d} {s['bantu_first']:9d} "
            f"{s['mean']:6.2f} {s['median']:7d} {100*s['p_first3']:6.1f}%"
        )
    print(f"\nP(M2 failure discovered before M5 made-up label) = {100*p_m2_m5:.1f}%")
    print(f"P(at least one Bantu language in first 3)        = {100*p_bantu3:.1f}%")
    print(f"\nTotal elapsed: {time.monotonic() - t0:.1f}s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
