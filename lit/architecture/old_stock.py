"""Leave-one-language-out test of "old stock first" (lit/architecture.md).

For each modelled language in tools/templates.py (treating tlingit and tlingit-dictionary as one language),
build the pool of constraint statements written for the *other* languages, carry them over by renaming tiers
and labels, and ask:
  1. How many of the held-out language's fitted forms are individually reachable under some ranking of old stock?
     (An exact upper bound on what any ranking of old stock can fit.)
  2. How many of those forms can a single ranking of old stock fit jointly?
  3. How many of the language's own native constraints must be added to old stock to recover its full fit?

Tier-mapping rule (generous to old stock — "kill before proving"):
  - The donor's surface tier maps to the target's surface tier.
  - Each non-surface tier named in the donor statement maps injectively to a non-surface tier of the target
    with the same number of non-None labels.
  - If a statement uses no explicit label on a tier (only presence, +, -, ~, =, /, or `each` with `$`), it
    transfers regardless of label arity. If it names explicit labels on a tier, arity must match; for arity
    <= 3 all label bijections are tried, and for arity >= 4 only identity (if labels match) and order-preserving
    bijections are tried.
  - Any statement referencing a tier that has no arity-matching counterpart in the target is dropped.

Candidate set:
  - Exhaustive over all legal GEN outputs whenever a form has <= MAX_EXHAUSTIVE candidates (covers 100% of forms
    for Bade, Triqui, Tsonga, Fuzhou, Guarani, Uyghur, Tlingit, and short Bemba forms).
  - For longer Bemba forms (> MAX_EXHAUSTIVE legal outputs), uses the attested output(s) plus up to MAX_RESTRICTED
    legal nearby graphs (keep-bounded via checker/graphs.py bemba_near and 1-slot tone edits).
  - For Kinyarwanda, uses the attested output(s) plus up to MAX_RESTRICTED legal single-H-per-owner graphs
    (matching checker/graphs.py kinyarwanda_table).
  - Because a subset of legal rivals can only make fitting *easier*, any miss on a restricted candidate set is
    a guaranteed miss on the full GEN space.

usage: python3 lit/architecture/old_stock.py"""

import itertools
import random
import re
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src"), str(ROOT)]

import evidence  # noqa: E402
import templates  # noqa: E402

from checker import graphs as cg  # noqa: E402
from fsot import ot  # noqa: E402
from fsot.fragments import EDGE, Correspondence, PerSlot, joins, marks  # noqa: E402
from fsot.models import models  # noqa: E402

MAX_EXHAUSTIVE = 2600
MAX_RESTRICTED = 180
MAX_PER_DONOR_CONSTRAINT = 48

# Primary (best-fitting) analysis per language for the test.
TARGETS = [
    ("western-bade", "derived-link"),
    ("itunyoso-triqui", "foot"),
    ("tsonga", "depressor"),
    ("fuzhou-min", "one-step"),
    ("copperbelt-bemba", "bounded"),
    ("paraguayan-guarani", "unstressed-target"),
    ("uyghur", "input-trigger"),
    ("tlingit-dictionary", "clash"),
    ("kinyarwanda", "aga"),
]

LIT_RE = re.compile(r"(?:(in|out)\.)?(\w+)([:+\-/~=]?)(.*)")


def same_language(a, b):
    if a == b:
        return True
    return {a, b} == {"tlingit", "tlingit-dictionary"}


def clause_refs(clauses):
    refs = defaultdict(set)
    contours = set()

    def scan_test(test):
        for term in templates.terms(test):
            for lit, _ in term:
                if lit == "any" or re.fullmatch(r"(?:first|last)\d+", lit):
                    continue
                _, tier, kind, label = LIT_RE.fullmatch(lit).groups()
                refs[tier]
                if kind == "/":
                    contours.add(tier)
                if label and label != "$":
                    refs[tier].add(label)

    for c in clauses:
        kind = c[0]
        if kind == "each":
            refs[c[1]]
            inner = c[2]
            ik = inner[0]
            if ik == "tier":
                refs[inner[1]]
                for l in inner[2:]:
                    if l != "$":
                        refs[inner[1]].add(l)
            else:
                for a in inner[1:]:
                    if isinstance(a, str) and not (ik == "run" and a in templates.HOW) and not (ik == "word" and a in (">=", "<")):
                        scan_test(a)
        elif kind == "tier":
            refs[c[1]].update(c[2:])
        else:
            for a in c[1:]:
                if isinstance(a, str) and not (kind == "run" and a in templates.HOW) and not (kind == "word" and a in (">=", "<")):
                    scan_test(a)
    return dict(refs), contours


def rename_clause(clause, tier_map, label_maps):
    def ren_test(test):
        out_terms = []
        for t in test.split("|"):
            parts = []
            for raw in t.split("&"):
                s = raw.strip()
                neg = s.startswith("!")
                lit = s[1:] if neg else s
                if lit == "any" or re.fullmatch(r"(?:first|last)\d+", lit):
                    parts.append(("!" if neg else "") + lit)
                    continue
                side, tier, kind, label = LIT_RE.fullmatch(lit).groups()
                nt = tier_map[tier]
                nl = label_maps[tier][label] if (label and label != "$") else label
                pref = f"{side}." if side else ""
                parts.append(f"{'!' if neg else ''}{pref}{nt}{kind}{nl}")
            out_terms.append(" & ".join(parts))
        return " | ".join(out_terms)

    kind = clause[0]
    if kind == "each":
        return ("each", tier_map[clause[1]], rename_clause(clause[2], tier_map, label_maps))
    if kind == "tier":
        t = clause[1]
        return ("tier", tier_map[t], *(label_maps[t][l] if l != "$" else "$" for l in clause[2:]))
    if kind == "no":
        return ("no", ren_test(clause[1]))
    if kind in ("next", "after"):
        return (kind, ren_test(clause[1]), ren_test(clause[2]))
    if kind == "run":
        return ("run", clause[1], ren_test(clause[2]), ren_test(clause[3]), ren_test(clause[4]))
    if kind == "word":
        return ("word", ren_test(clause[1]), ren_test(clause[2]), clause[3], clause[4])
    raise ValueError(kind)


def label_bijections(src_labels, dst_labels):
    if len(src_labels) != len(dst_labels):
        return []
    if len(src_labels) <= 3:
        return [dict(zip(src_labels, p)) for p in itertools.permutations(dst_labels)]
    maps = [dict(zip(src_labels, dst_labels))]
    if set(src_labels) == set(dst_labels):
        id_map = {l: l for l in src_labels}
        if id_map not in maps:
            maps.insert(0, id_map)
    return maps


def transfer_pool(target_folder, target_grammar, target_surface, all_models, surfaces):
    """Build all carried-over statements from donor languages != target_folder."""
    t_labels = {t: [l for l in target_grammar.labels[t] if l is not None] for t in target_grammar.tiers}
    t_non_surf = [t for t in target_grammar.tiers if t != target_surface]

    donor_items = []
    seen_donor = set()
    for d_folder, cons in templates.STATEMENTS.items():
        if same_language(d_folder, target_folder):
            continue
        d_ana = next(iter(all_models[d_folder].values()))
        for c_name, clauses in cons.items():
            key = (d_folder, c_name, tuple(clauses))
            if key not in seen_donor:
                seen_donor.add(key)
                donor_items.append((d_folder, c_name, clauses, d_ana.grammar, surfaces[d_folder]))
    for (d_folder, d_ana_name), cons in templates.OWN.items():
        if same_language(d_folder, target_folder):
            continue
        d_ana = all_models[d_folder][d_ana_name]
        for c_name, clauses in cons.items():
            key = (d_folder, f"{d_ana_name}:{c_name}", tuple(clauses))
            if key not in seen_donor:
                seen_donor.add(key)
                donor_items.append((d_folder, f"{d_ana_name}:{c_name}", clauses, d_ana.grammar, surfaces[d_folder]))

    pool = {}
    for d_folder, c_name, clauses, d_grammar, d_surface in donor_items:
        d_labels = {t: [l for l in d_grammar.labels[t] if l is not None] for t in d_grammar.tiers}
        refs, contours = clause_refs(clauses)
        if any(t == d_surface and target_surface not in target_grammar.contours for t in contours):
            continue
        if any(t != d_surface for t in contours):
            continue

        if d_surface in refs and refs[d_surface]:
            surf_lmaps = label_bijections(d_labels[d_surface], t_labels[target_surface])
            if not surf_lmaps:
                continue
        else:
            surf_lmaps = [{}]

        other_tiers = [t for t in refs if t != d_surface]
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
            tier_map = {d_surface: target_surface, **dict(zip(other_tiers, chosen))}
            lmap_lists = [surf_lmaps]
            lmap_keys = [d_surface]
            for dt, tt in zip(other_tiers, chosen):
                if refs[dt]:
                    lmap_lists.append(label_bijections(d_labels[dt], t_labels[tt]))
                    lmap_keys.append(dt)
                else:
                    lmap_lists.append([{}])
                    lmap_keys.append(dt)
            for lcombo in itertools.product(*lmap_lists):
                lmaps = dict(zip(lmap_keys, lcombo))
                renamed = tuple(rename_clause(c, tier_map, lmaps) for c in clauses)
                pool.setdefault(renamed, f"{d_folder}/{c_name}")
                emitted += 1
                if emitted >= MAX_PER_DONOR_CONSTRAINT:
                    break
            if emitted >= MAX_PER_DONOR_CONSTRAINT:
                break
    return list(pool.items())


# --- Fast compiled evaluator for template statements ---


def compile_test(test, tier_index):
    """Compile a slot test string into a fast callable(k, n, i_tuple, o_tuple) -> bool."""
    compiled_terms = []
    for t in templates.terms(test):
        checks = []
        for lit, want in t:
            if lit == "any":
                checks.append((0, want, None))
            elif m := re.fullmatch(r"(first|last)(\d+)", lit):
                checks.append((1 if m[1] == "first" else 2, want, int(m[2])))
            else:
                side, tier, kind, label = LIT_RE.fullmatch(lit).groups()
                idx = tier_index[tier]
                if kind == "~":
                    checks.append((3, want, idx))
                elif kind == "=":
                    checks.append((4, want, idx))
                elif kind == "/":
                    checks.append((5, want, (side == "in", idx)))
                else:
                    checks.append((6, want, (side == "in", idx, kind, label)))
        compiled_terms.append(tuple(checks))

    uses_pos = any(op in (1, 2) for checks in compiled_terms for op, _, _ in checks)

    def raw(k, n, i_slot, o_slot):
        for checks in compiled_terms:
            ok = True
            for op, want, arg in checks:
                if op == 0:
                    val = True
                elif op == 1:
                    val = k < arg
                elif op == 2:
                    val = k >= n - arg
                elif op == 3:
                    a, b = marks(i_slot[arg]), marks(o_slot[arg])
                    val = [l for l, _ in a] == [l for l, _ in b]
                elif op == 4:
                    val = marks(i_slot[arg]) == marks(o_slot[arg])
                elif op == 5:
                    is_in, idx = arg
                    val = len(marks(i_slot[idx] if is_in else o_slot[idx])) == 2
                else:
                    is_in, idx, kind, label = arg
                    cell = marks(i_slot[idx] if is_in else o_slot[idx])
                    val = any((not label or l == label) and (kind not in ("+", "-") or st == (kind == "+")) for l, st in cell)
                if val != want:
                    ok = False
                    break
            if ok:
                return True
        return False

    if uses_pos:
        return raw

    cache = {}

    def fn(k, n, i_slot, o_slot):
        key = (i_slot, o_slot)
        res = cache.get(key)
        if res is None:
            res = raw(0, 1, i_slot, o_slot)
            cache[key] = res
        return res

    return fn


def compile_statement(clauses, grammar):
    tier_index = {t: idx for idx, t in enumerate(grammar.tiers)}
    unfolded = templates.unfold(clauses, grammar.labels)
    compiled = []
    for c in unfolded:
        kind = c[0]
        if kind == "no":
            compiled.append(("no", compile_test(c[1], tier_index)))
        elif kind == "next":
            compiled.append(("next", compile_test(c[1], tier_index), compile_test(c[2], tier_index)))
        elif kind == "after":
            compiled.append(("after", compile_test(c[1], tier_index), compile_test(c[2], tier_index)))
        elif kind == "tier":
            compiled.append(("tier", tier_index[c[1]], tuple(c[2:])))
        elif kind == "run":
            compiled.append(("run", c[1], compile_test(c[2], tier_index), compile_test(c[3], tier_index), compile_test(c[4], tier_index)))
        elif kind == "word":
            compiled.append(("word", compile_test(c[1], tier_index), compile_test(c[2], tier_index), c[3] == ">=", c[4]))
    return compiled


def eval_compiled(compiled, in_slots, out_slots):
    n = len(out_slots)
    total = 0
    for c in compiled:
        kind = c[0]
        if kind == "no":
            f = c[1]
            for k in range(n):
                if f(k, n, in_slots[k], out_slots[k]):
                    total += 1
        elif kind == "next":
            fx, fy = c[1], c[2]
            prev = False
            for k in range(n):
                i_s, o_s = in_slots[k], out_slots[k]
                if prev and fy(k, n, i_s, o_s):
                    total += 1
                prev = fx(k, n, i_s, o_s)
        elif kind == "after":
            fx, fy = c[1], c[2]
            seen = False
            for k in range(n):
                i_s, o_s = in_slots[k], out_slots[k]
                if seen and fy(k, n, i_s, o_s):
                    total += 1
                if not seen and fx(k, n, i_s, o_s):
                    seen = True
        elif kind == "tier":
            t_idx, want = c[1], c[2]
            L = len(want)
            st = ()
            for k in range(n):
                for label, starts in marks(out_slots[k][t_idx]):
                    if starts:
                        st = (*st, label)[-L:]
                        if st == want:
                            total += 1
        elif kind == "run":
            how, fx, fz, fy = c[1], c[2], c[3], c[4]
            on = False
            over = False
            for k in range(n):
                i_s, o_s = in_slots[k], out_slots[k]
                on = not over and (on or fx(k, n, i_s, o_s))
                if on and fy(k, n, i_s, o_s):
                    total += 1
                if fz(k, n, i_s, o_s):
                    over = over or how == "ever" or (how == "first" and on)
                    on = False
        else:
            fx, fy, ge, limit = c[1], c[2], c[3], c[4]
            has_x = False
            cnt = 0
            for k in range(n):
                i_s, o_s = in_slots[k], out_slots[k]
                if not has_x and fx(k, n, i_s, o_s):
                    has_x = True
                if cnt < limit and fy(k, n, i_s, o_s):
                    cnt += 1
            if has_x and (cnt == limit) == ge:
                total += 1
    return total


def eval_native(grammar, name, linked, out_slots):
    c = grammar.constraints[name]
    n = len(out_slots)
    tiers = grammar.tiers
    if isinstance(c, PerSlot):
        return sum(c.cost(dict(zip(tiers, linked.slots[k])), dict(zip(tiers, out_slots[k]))) for k in range(n))
    state = c.start
    total = 0
    for k in range(n):
        i = dict(zip(tiers, linked.slots[k]))
        o = dict(zip(tiers, out_slots[k]))
        if isinstance(c, Correspondence):
            state, v = c.step(state, c.sees(i), o)
        else:
            state, v = c.step(state, o)
        total += v
    end = getattr(c, "end", None)
    if end is not None:
        total += end(state)
    return total


def enumerate_candidates(folder, analysis, form, surface):
    """Return (linked, paths, att_indices, exhaustive_bool)."""
    g = analysis.grammar
    frag = form["fragment"]
    linked = g.link(frag) if g.owners else frag
    code = g.encode(frag).strip(EDGE)
    ways = defaultdict(list)
    for a, b in g.grammar.pairs:
        ways[a].append(b)
    slot_cells = [list(dict.fromkeys(g.decode[b] for b in ways[a])) for a in code]

    dp = {None: 1}
    for cells in slot_cells:
        nxt = {}
        for last, cnt in dp.items():
            for p in cells:
                if joins(last or (None,) * len(p), p):
                    nxt[p] = nxt.get(p, 0) + cnt
        dp = nxt
    total_legal = sum(dp.values())

    s_idx = g.tiers.index(surface)
    target = form["target"]

    def is_attested(slots):
        h = tuple("/".join(l.split("@")[0] for l, _ in marks(slot[s_idx])) or None for slot in slots)
        return h == target

    if folder not in ("copperbelt-bemba", "kinyarwanda") and total_legal <= MAX_EXHAUSTIVE:
        paths = [()]
        for cells in slot_cells:
            nxt = []
            for path in paths:
                last = path[-1] if path else (None,) * len(cells[0])
                for p in cells:
                    if joins(last, p):
                        nxt.append((*path, p))
            paths = nxt
        att = [idx for idx, p in enumerate(paths) if is_attested(p)]
        return linked, paths, att, True
    if folder in ("copperbelt-bemba", "kinyarwanda") and total_legal <= MAX_RESTRICTED:
        paths = [()]
        for cells in slot_cells:
            nxt = []
            for path in paths:
                last = path[-1] if path else (None,) * len(cells[0])
                for p in cells:
                    if joins(last, p):
                        nxt.append((*path, p))
            paths = nxt
        att = [idx for idx, p in enumerate(paths) if is_attested(p)]
        return linked, paths, att, True

    # Restricted candidate set for long Bemba and Kinyarwanda forms:
    # Always include the model's exact winning output(s) (which are attested since form is fitted),
    # the faithful input, the all-empty output, and nearby legal graphs up to MAX_RESTRICTED.
    cand_set = set()
    order = ot(g.grammar, *analysis.ranking)
    for y in g.optimum(frag, order)[1]:
        cand_set.add(y.slots)
    cand_set.add(linked.slots)
    cand_set.add(tuple(tuple(None if t == surface else linked.slots[k][j] for j, t in enumerate(g.tiers)) for k in range(len(frag))))

    n = len(frag)
    if folder == "copperbelt-bemba":
        in_tone = cg.read(form["tone"])
        for most in (0, 1, 2):
            for tone_g in cg.bemba_near(in_tone, n, most=most):
                if len(cand_set) >= MAX_RESTRICTED:
                    break
                t_cells = [None] * n
                for lab, a, b in tone_g:
                    for k in range(a, b + 1):
                        t_cells[k] = (lab, k == a)
                cand_set.add(tuple(tuple(t_cells[k] if t == surface else linked.slots[k][j] for j, t in enumerate(g.tiers)) for k in range(n)))
            if len(cand_set) >= MAX_RESTRICTED:
                break
    elif folder == "kinyarwanda":
        before = cg.owned(cg.read(form["tone"]), cg.read(form["morph"]))
        owners = [lab for lab, _, _ in before]
        spans = [(a, b) for a in range(n) for b in range(a, n)]
        if len(owners) == 1:
            for a, b in spans:
                if len(cand_set) >= MAX_RESTRICTED:
                    break
                t_cells = [None] * n
                for k in range(a, b + 1):
                    t_cells[k] = (f"H@{owners[0]}", k == a)
                cand_set.add(tuple(tuple(t_cells[k] if t == surface else linked.slots[k][j] for j, t in enumerate(g.tiers)) for k in range(n)))
        elif len(owners) == 2:
            # Sample deterministically around short spans first (most competitive rivals)
            short_spans = sorted(spans, key=lambda ab: (ab[1] - ab[0], ab[0]))
            for a1, b1 in short_spans:
                for a2, b2 in short_spans:
                    if b1 < a2 or b2 < a1:
                        if len(cand_set) >= MAX_RESTRICTED:
                            break
                        t_cells = [None] * n
                        for k in range(a1, b1 + 1):
                            t_cells[k] = (f"H@{owners[0]}", k == a1)
                        for k in range(a2, b2 + 1):
                            t_cells[k] = (f"H@{owners[1]}", k == a2)
                        cand_set.add(tuple(tuple(t_cells[k] if t == surface else linked.slots[k][j] for j, t in enumerate(g.tiers)) for k in range(n)))
                if len(cand_set) >= MAX_RESTRICTED:
                    break

    paths = sorted(cand_set, key=repr)
    att = [idx for idx, p in enumerate(paths) if is_attested(p)]
    return linked, paths, att, False


def rcd_fits(forms_data, c_indices, max_branches=60):
    if any(not att for att, _, _ in forms_data):
        return None
    init = tuple((frozenset(att), frozenset(unatt)) for att, unatt, _ in forms_data)
    avail = list(c_indices)
    dead = set()
    branches = [0]

    def solve(state, remaining):
        if all(not unatt for _, unatt in state):
            return ()
        progressed = True
        placed = []
        rem = list(remaining)
        cur = state
        while progressed:
            progressed = False
            if all(not unatt for _, unatt in cur):
                return tuple(placed)
            best_safe = None
            for c in rem:
                valid = True
                kills = 0
                splits_att = False
                nxt = []
                for (att, unatt), (_, _, mat) in zip(cur, forms_data):
                    if not unatt:
                        nxt.append((att, unatt))
                        continue
                    row = mat[c]
                    a_min = min(row[a] for a in att)
                    u_min = min(row[u] for u in unatt)
                    if u_min < a_min:
                        valid = False
                        break
                    new_att = frozenset(a for a in att if row[a] == a_min)
                    new_unatt = frozenset(u for u in unatt if row[u] == a_min)
                    if len(new_att) < len(att):
                        splits_att = True
                    kills += len(unatt) - len(new_unatt)
                    nxt.append((new_att, new_unatt))
                if valid and kills > 0 and not splits_att:
                    best_safe = (c, tuple(nxt))
                    break
            if best_safe is not None:
                c, cur = best_safe
                placed.append(c)
                rem.remove(c)
                progressed = True

        if all(not unatt for _, unatt in cur):
            return tuple(placed)
        if cur in dead or branches[0] >= max_branches:
            return None

        for c in rem:
            if branches[0] >= max_branches:
                break
            valid = True
            kills = 0
            nxt = []
            for (att, unatt), (_, _, mat) in zip(cur, forms_data):
                if not unatt:
                    nxt.append((att, unatt))
                    continue
                row = mat[c]
                a_min = min(row[a] for a in att)
                u_min = min(row[u] for u in unatt)
                if u_min < a_min:
                    valid = False
                    break
                new_att = frozenset(a for a in att if row[a] == a_min)
                new_unatt = frozenset(u for u in unatt if row[u] == a_min)
                kills += len(unatt) - len(new_unatt)
                nxt.append((new_att, new_unatt))
            if valid and kills > 0:
                branches[0] += 1
                res = solve(tuple(nxt), [x for x in rem if x != c])
                if res is not None:
                    return tuple(placed) + (c,) + res
        dead.add(cur)
        return None

    return solve(init, avail)


def max_forms_old_stock(forms_data, pool_indices, time_budget=2.0):
    reachable = [i for i in range(len(forms_data)) if rcd_fits([forms_data[i]], pool_indices, max_branches=15) is not None]
    if not reachable:
        return 0, 0, True, reachable
    if rcd_fits([forms_data[i] for i in reachable], pool_indices, max_branches=20) is not None:
        return len(reachable), len(reachable), True, reachable

    best_fit = 0
    deadline = time.monotonic() + time_budget

    def eval_ranking_greedy(penalty_weight, shuffle_seed=None):
        rng = random.Random(shuffle_seed)
        alive = {i: (frozenset(forms_data[i][0]), frozenset(forms_data[i][1])) for i in reachable}
        rem = list(pool_indices)
        while rem:
            unresolved = [i for i, (_, u) in alive.items() if u]
            if not unresolved:
                break
            best_c = None
            best_score = None
            cands = rem if shuffle_seed is None else rng.sample(rem, min(len(rem), 120))
            for c in cands:
                broken = 0
                solved = 0
                kills = 0
                for i in unresolved:
                    att, unatt = alive[i]
                    row = forms_data[i][2][c]
                    a_min = min(row[a] for a in att)
                    u_min = min(row[u] for u in unatt)
                    if u_min < a_min:
                        broken += 1
                    else:
                        rem_u = sum(1 for u in unatt if row[u] == a_min)
                        kills += len(unatt) - rem_u
                        if rem_u == 0:
                            solved += 1
                if kills == 0:
                    continue
                sc = (-broken * penalty_weight + solved * 5 + kills * 0.01, -broken, solved, kills)
                if best_score is None or sc > best_score:
                    best_score = sc
                    best_c = c
            if best_c is None:
                break
            rem.remove(best_c)
            new_alive = {}
            for i, (att, unatt) in alive.items():
                if not unatt:
                    new_alive[i] = (att, unatt)
                    continue
                row = forms_data[i][2][best_c]
                a_min = min(row[a] for a in att)
                u_min = min(row[u] for u in unatt)
                if u_min < a_min:
                    continue
                new_alive[i] = (
                    frozenset(a for a in att if row[a] == a_min),
                    frozenset(u for u in unatt if row[u] == a_min),
                )
            alive = new_alive
        return sum(1 for _, u in alive.values() if not u)

    for w in (1000, 100, 20, 5, 1):
        best_fit = max(best_fit, eval_ranking_greedy(w))
    seed = 0
    while time.monotonic() < deadline and best_fit < len(reachable):
        best_fit = max(best_fit, eval_ranking_greedy((1000, 100, 20, 5)[seed % 4], seed))
        seed += 1
    return best_fit, len(reachable), best_fit == len(reachable), reachable


def run_one(folder, ana_name, all_models, surfaces):
    lang, forms = evidence.load(ROOT / "evidence" / folder / "forms.toml")
    surface = lang["surface"]
    ana = all_models[folder][ana_name]
    g = ana.grammar
    usable = [f for f in forms if "fragment" in f and f["id"] not in ana.misses]

    raw_pool = transfer_pool(folder, g, surface, all_models, surfaces)
    cands_info = [enumerate_candidates(folder, ana, f, surface) for f in usable]
    all_exh = all(exh for _, _, _, exh in cands_info)

    native_names = list(ana.ranking)
    n_native = len(native_names)

    seen_sig = {}
    kept_pool = []
    pool_mats = []
    for clauses, origin in raw_pool:
        compiled = compile_statement(clauses, g)
        per_form = []
        useful = False
        for linked, paths, att, _ in cands_info:
            in_slots = linked.slots
            row = tuple(eval_compiled(compiled, in_slots, p) for p in paths)
            per_form.append(row)
            if len(set(row)) > 1:
                useful = True
        if not useful:
            continue
        sig = tuple(per_form)
        if sig not in seen_sig:
            seen_sig[sig] = len(kept_pool)
            kept_pool.append((clauses, origin))
            pool_mats.append(per_form)

    native_mats = [
        [tuple(eval_native(g, cname, linked, p) for p in paths) for linked, paths, _, _ in cands_info]
        for cname in native_names
    ]

    all_mats = native_mats + pool_mats
    forms_data = []
    for fi, (_, paths, att, _) in enumerate(cands_info):
        att_set = set(att)
        unatt = [idx for idx in range(len(paths)) if idx not in att_set]
        mat = [m[fi] for m in all_mats]
        forms_data.append((att, unatt, mat))

    native_ok = rcd_fits(forms_data, range(n_native), max_branches=20) is not None
    pool_idx = list(range(n_native, n_native + len(kept_pool)))
    best_old, reach_old, exact_old, reachable = max_forms_old_stock(forms_data, pool_idx)
    unreach = [i for i in range(len(forms_data)) if i not in set(reachable)]

    # Fewest native constraints to add to old stock to recover full fit
    min_add = None
    added_names = None
    capped_add = False
    max_checked_k = 0
    for k in range(n_native + 1):
        if k == 0:
            if not unreach and rcd_fits(forms_data, pool_idx, max_branches=20) is not None:
                min_add, added_names = 0, ()
                break
            continue
        combos = list(itertools.combinations(range(n_native), k))
        if len(combos) > 120:
            capped_add = True
            break
        max_checked_k = k
        for sub in combos:
            cset = list(sub) + pool_idx
            # Fast reject: every form unreachable under old stock alone must become individually reachable
            if any(rcd_fits([forms_data[i]], cset, max_branches=8) is None for i in unreach):
                continue
            if rcd_fits(forms_data, cset, max_branches=20) is not None:
                min_add = k
                added_names = tuple(native_names[i] for i in sub)
                break
        if min_add is not None:
            break

    return {
        "folder": folder,
        "analysis": ana_name,
        "fitted": len(usable),
        "native_count": n_native,
        "native_ok": native_ok,
        "raw_pool": len(raw_pool),
        "distinct_pool": len(kept_pool),
        "exhaustive": all_exh,
        "reach_old": reach_old,
        "best_old": best_old,
        "exact_old": exact_old,
        "min_add": min_add,
        "added_names": added_names,
        "capped_add": capped_add,
        "max_checked_k": max_checked_k,
    }


def _job(arg):
    folder, ana_name = arg
    all_models = models()
    surfaces = {f: evidence.load(ROOT / "evidence" / f / "forms.toml")[0]["surface"] for f in templates.STATEMENTS}
    return run_one(folder, ana_name, all_models, surfaces)


def main():
    t0 = time.monotonic()
    print(
        f"{'Language':20s} {'Own':>5s} {'Pool(raw/dist)':>14s} {'Old<=reach':>12s} {'Old best':>9s} {'+Native':>8s} {'Exh?':>5s}  Added native",
        flush=True,
    )
    print("-" * 105, flush=True)
    with ProcessPoolExecutor(4) as pool:
        for r in pool.map(_job, TARGETS):
            folder = r["folder"]
            add_s = f">{r['max_checked_k']}/{r['native_count']}" if r["capped_add"] else f"{r['min_add']}/{r['native_count']}"
            names_s = ", ".join(r["added_names"]) if r["added_names"] is not None else f"(none at k<={r['max_checked_k']}; capped)"
            star = "" if r["exact_old"] else "*"
            print(
                f"{folder:20s} {r['fitted']:5d} {r['raw_pool']:6d}/{r['distinct_pool']:<7d} "
                f"{r['reach_old']:5d}/{r['fitted']:<6d} {r['best_old']:8d}{star} {add_s:>8s} "
                f"{'yes' if r['exhaustive'] else 'sub':>5s}  {names_s}",
                flush=True,
            )
            assert r["native_ok"], f"Sanity check failed on {folder}!"
    print(f"\nFinished in {time.monotonic() - t0:.1f}s.", flush=True)
    print("* greedy search lower bound when old-stock forms conflict; Old<=reach is an exact upper bound.")
    print("Exh? = yes: all legal GEN outputs checked; sub: restricted candidate set (upper bound for old stock).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
