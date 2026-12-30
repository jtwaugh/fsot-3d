"""Build the dashboard from the models, evidence/, claims/ and lit/.

usage: dashboard.py [output file]     (default: build/dashboard.html, one self-contained page)
       dashboard.py --site            (the same page as separate files in site/, which is what gets deployed)
       dashboard.py --look            (only the HTML, CSS and JavaScript in site/; the data there is left as it is)
Everything shown is computed or read here at build time, so rebuild after a change. The prose records are written by
hand in dashboard/choices.toml and dashboard/notes.toml. Each language is worked out in one process, four at a time.
"""

import importlib.util
import json
import re
import sys
import tomllib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools")]

import deposits  # noqa: E402
import evidence  # noqa: E402
import rivals  # noqa: E402
import tiers  # noqa: E402
from fsot import examples, ot  # noqa: E402
from fsot.fragments import EDGE, LINK, PerSlot, marks  # noqa: E402
from fsot.models import models  # noqa: E402

# One line per constraint. A test fails if a constraint has no line here.
ABOUT = {
    "itunyoso-triqui": {
        "realize": "Each input tone is still there, between the start of the input tone before it and its own start.",
        "no_4_outside_foot": "No 4 on a slot before the final foot.",
        "spread_1": "The tone before a 1 keeps only one slot.",
        "no_rise": "No higher tone starting on the second mora of the final syllable.",
        "few": "One violation per tone element.",
        "ident": "A slot keeps its input tone label.",
        "default": "One violation per tone element other than 3.",
        "no_3": "No 3. One violation per slot.",
    },
    "tsonga": {
        "anchor": "A tone element may start only on a slot that had the same label in the input.",
        "no_fusion": "Two input tone elements must not be fused into one.",
        "ocp": "No two H elements next to each other on the tone tier.",
        "no_H_through_depressor": "No H continuing from the left onto a slot with a depressor onset.",
        "spread": "An H on every slot but the last. One violation per slot without one.",
        "no_contour": "No slot with two tones.",
        "ident": "A slot keeps its input tone label. A contour that includes it is fine.",
    },
    "fuzhou-min": {
        "series": "A final stays in its own series of tight and loose finals.",
        "one_step": "A final moves at most one step along its series.",
        "no_glottal_inside": "No final ending in a glottal stop, except in the last syllable of a word.",
        "tight_inside": "Before another syllable of the word, a loose tone (MLM, MHM) wants the tightest final. "
        "One violation per step away from it.",
        "ident": "A slot keeps its input final.",
    },
    "copperbelt-bemba": {
        "keep": "Every input H keeps its slots and its left edge, and no other H appears.",
        "bounded": "In a word, H goes no further than the first mora of the syllable after the next mora, "
        "unless it is the last H of a word that ends its phrase.",
        "cross_word": "No H on the last mora of a word before a toneless first mora of the next word, unless a new "
        "intonational phrase starts there.",
        "crisp_edge": "No H that covers both sides of the edge of an intonational phrase.",
        "one_mora": "No H on one mora only.",
        "double": "An input H also covers the next mora of its word.",
        "second_half": "No H spread to the second half of a long vowel right before an input H.",
        "noun_end": "Tentative, and wrong for one of the four nouns that test it. In a noun that is not built from a "
        "verb and has an input H, no H spread to the last mora of the utterance.",
        "quiet_start": "No H on the first mora of a word after a mora that is toneless in the input, unless that "
        "mora continues an H.",
        "late_start": "No H starting on a mora that is toneless in the input right before an input H.",
        "initial_vowel": "No H on the initial vowel of a word, except the last word of the utterance.",
        "ocp": "No two H elements on neighbouring moras of one word.",
        "nonfinal": "No H spread onto the last mora of a word that does not end its phrase.",
        "spread": "An H on every mora. One violation per toneless mora.",
    },
    "uyghur": {
        "keep": "A vowel keeps its backness, unless it is an open suffix vowel or was raised.",
        "fill": "An open suffix vowel comes out front or back.",
        "raise": "A raised vowel comes out as i or e, which are neither front nor back here.",
        "harmony": "A vowel agrees with the last front or back vowel of the input, its own slot included. i and e are "
        "skipped.",
        "velar": "No back vowel after a syllable with a fixed k or g.",
        "no_front": "No front vowel, so an open vowel is back if nothing else decides.",
    },
    "uyghur/output-trigger": {
        "harmony": "No front and back vowel next to each other on the backness tier. i and e are not on it.",
    },
    "paraguayan-guarani/unstressed-target": {
        "spread_from_vowel": "No unstressed oral syllable before a nasal vowel in the same word or suffix.",
        "spread_from_onset": "No unstressed oral syllable before a nasal consonant in the same word or suffix.",
    },
    "paraguayan-guarani": {
        "keep_stressed": "A syllable with lexical stress stays nasal or oral, as in the input.",
        "spread_from_vowel": "No oral syllable before a nasal vowel in the same word or suffix.",
        "spread_from_onset": "No oral syllable before a nasal consonant in the same word or suffix.",
        "ident": "No syllable changes between oral and nasal.",
    },
    "tlingit": {
        "stem": "A stem keeps its tone, unless it is one of the few that give way to a suffix.",
        "clash": "No H on a suffix right after an H.",
        "suffix": "A suffix keeps its tone.",
        "ident": "Every slot keeps its tone. The forms do not show that this is needed.",
    },
    "tlingit-dictionary": {
        "stem": "A stem keeps its tone, unless it is one of the few that give way to a suffix.",
        "closed": "A suffix that ends in a consonant keeps its tone.",
        "clash": "No H on a suffix right after an H.",
        "suffix": "A suffix keeps its tone.",
        "ident": "Every slot keeps its tone.",
    },
    "western-bade/derived-link": {
        "no_H_on_voiced": "No H on a slot with a voiced onset, unless it was H in the input.",
        "no_L_on_voiceless": "No L on a slot with a voiceless onset, unless it was L in the input.",
    },
    "western-bade": {
        "anchor": "A tone element may start only on a slot that had the same label in the input.",
        "edge": "Two input tone elements must not be fused across the start of a phrase.",
        "no_H_on_voiced": "No H on a slot with a voiced onset.",
        "no_L_on_voiceless": "No L on a slot with a voiceless onset.",
        "ocp": "No two separate H elements on neighbouring slots.",
        "no_L": "No L. One violation per slot.",
        "ident": "A slot keeps its input tone label.",
        "relink": "A slot that keeps its label also keeps whether it starts an element.",
    },
    "thesis_ab": {
        "dep": "No insertion.",
        "max": "No deletion.",
        "no_aa": "No AA in the output.",
        "no_abab": "No ABAB in the output.",
    },
    "kinyarwanda/owned": {
        "one_each": "Each input H is at most one H, and no H is new.",
        "not_initial": "No H on the first mora of the word.",
        "some_H": "A word that had an H still has one.",
        "stay_in_stem": "An H that belongs to the radical or a suffix is only on object markers, radical and suffixes.",
        "not_rightward": "No H on a mora after the one it came from.",
        "keep_H": "No H is lost.",
        "radical_on_feet": "The radical's H begins and ends on the first mora of a foot. Feet are pairs of moras "
        "from the start of the word, leaving out an initial nti-.",
        "suffix_not_on_first_om": "A suffix's H is not on the first object marker.",
        "suffix_not_early": "A suffix's H is not on the radical within the first three moras of the word.",
        "to_om": "One for each mora from the first object marker up to the start of the first stem H.",
        "reach_radical": "One for each mora that a radical's H leaves uncovered up to the first mora of the radical.",
        "short": "One for each mora with an H.",
        "near": "One for each mora between where an H was and where it begins now.",
    },
    "kinyarwanda/aga": {"short_with_aga": "In a word that ends in -aga, the radical's H covers one mora only."},
    "kinyarwanda/suffix-length": {
        "short_with_three_suffix_moras": "In a word whose suffixes have three moras or more, the radical's H covers one mora only."
    },
    "kinyarwanda/tense": {
        "short_in_focused_past": "In the two focused past tenses (tense marker ára or aa), the radical's H covers one mora only."
    },
    "kinyarwanda": {
        "max": "No deletion.",
        "dep": "No inserted tone.",
        "tf": "Keep the input tone. H to L (or back) costs 2, H or L to M costs 1.",
        "pfl": "No H or M right before <.",
        "ar": "No L then H, whether adjacent or across one . or #.",
    },
    "ot_majority": {"agree": "Neighbouring segments agree: no ab, no ba.", "id": "Keep each input segment."},
    "mode_majority": {
        "mode": "Every segment matches the first one, at any distance.",
        "id": "Keep each input segment.",
    },
    "rhythm": {
        "rhythm": "A b at exactly every p-th position. Bans a^p and b a^m b for m < p - 1. Shown for p = 3.",
        "id": "Keep each input segment.",
    },
}


for _name in rivals.RIVALS:
    ABOUT[f"kinyarwanda/{_name}"] |= ABOUT["kinyarwanda/owned"]


def cell_name(cell):
    return "/".join(("" if starts else "-") + label for label, starts in marks(cell)) or "empty"


def factor(cases):
    """cases: [({coordinate: value}, outcome)] over a full product of values.
    Returns (coordinates that matter, {outcome: [one list of values per such coordinate]}).
    Values of a coordinate are lumped together when swapping them never changes the outcome."""
    lumps = {}
    for c in cases[0][0]:
        effect = {}
        for case, outcome in cases:
            rest = tuple(v for k, v in case.items() if k != c)
            effect.setdefault(case[c], set()).add((rest, outcome))
        groups = {}
        for v, e in effect.items():
            groups.setdefault(frozenset(e), []).append(v)
        if len(groups) > 1:
            lumps[c] = {v: tuple(vs) for vs in groups.values() for v in vs}
    rows = {}
    for case, outcome in cases:
        rows.setdefault(outcome, {})[tuple(lumps[c][case[c]] for c in lumps)] = None
    return list(lumps), {o: [list(map(list, r)) for r in rs] for o, rs in rows.items()}


def machine(states, start, arcs):
    """arcs: [(state, next, labels, violations)], already grouped. States become 0, 1, ..."""
    ids = {s: i for i, s in enumerate(states)}
    return {
        "states": [s if isinstance(s, str) else f"q{i}" for s, i in ids.items()],
        "start": ids[start],
        "arcs": [{"from": ids[a], "to": ids[b], "labels": ls, "cost": v} for a, b, ls, v in arcs],
    }


def reachable(m):
    order, seen = [m.start], {m.start}
    for s in order:
        for to, _ in m.delta[s].values():
            if to not in seen:
                seen.add(to)
                order.append(to)
    return order


def string_constraint(g, name):
    if name in g.marked:
        m = g.marked[name]
        arcs = {}
        for s in reachable(m):
            for c, (to, v) in sorted(m.delta[s].items()):
                arcs.setdefault((s, to, v), []).append(c)
        return {
            "kind": "markedness",
            "machine": machine(reachable(m), m.start, [(a, b, ls, v) for (a, b, v), ls in arcs.items()]),
        }
    rows = [[[i or "nothing"], [o or "nothing"], cost[name]] for (i, o), cost in g.pairs.items() if cost.get(name)]
    return {"kind": "faithfulness", "columns": ["input", "output"], "rows": rows}


def fragment_constraint(fg, name):
    """The same, with each code symbol read back as a primitive and split into its tiers."""
    g = fg.grammar
    if not fg.whole and not isinstance(fg.constraints[name], PerSlot):
        return {"kind": "markedness", "unbuilt": True}
    if fg.whole and name in g.marked:
        m = g.marked[name]

        def sees(c):
            sight = fg.sight.get(c, {})
            return {"input": f"(input {sight[name] or 'none'})"} if name in sight else {}

        cases = [
            (dict(zip(fg.tiers, map(cell_name, fg.decode[c]))) | sees(c) | {"state": s}, (to, v))
            for s in reachable(m)
            for c, (to, v) in m.delta[s].items()
            if c != EDGE
        ]
        tiers, _ = factor(cases)
        arcs = {}
        for case, (to, v) in cases:
            label = " ".join(case[t] for t in tiers if t != "state")
            arcs.setdefault((case["state"], to, v), {})[label] = None
        return {
            "kind": "markedness",
            "reads": [t for t in tiers if t in fg.tiers],
            "seesInput": "input" in tiers,
            "machine": machine(reachable(m), m.start, [(a, b, list(ls), v) for (a, b, v), ls in arcs.items()]),
        }
    coded = [(fg.decode[i], fg.decode[o]) for i, o in g.pairs if i != EDGE]
    fixed = {t for k, t in enumerate(fg.tiers) if all(x[k] == y[k] for x, y in coded)}
    cases = []
    for (i, o), cost in g.pairs.items():
        if i == EDGE:
            continue
        case = {}
        for t, x, y in zip(fg.tiers, fg.decode[i], fg.decode[o]):
            if t in fixed:
                case[t] = cell_name(x)
            else:
                case[f"input {t}"], case[f"output {t}"] = cell_name(x), cell_name(y)
        cases.append((case, cost.get(name, 0)))
    columns, by_cost = factor(cases)
    return {
        "kind": "per slot",
        "columns": columns,
        "rows": [[*r, v] for v, rs in sorted(by_cost.items()) if v for r in rs],
    }


def rhythm():
    path = ROOT / "claims/C-004-hg-size/kill.py"
    spec = importlib.util.spec_from_file_location("c004_kill", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.grammar(3)[0]


def string_grammars():
    """(id, title, about, claim or None, grammar)"""
    return [
        ("ot_majority", "AGREE over IDENT", "Majority rule. A ranking makes it count.", "C-001", examples.ot_majority()),
        ("mode_majority", "MODE over IDENT", "Not strictly local, so weights count too.", "C-003", examples.mode_majority()),
        ("rhythm", "RHYTHM and IDENT", "The family behind the size lower bound.", "C-004", rhythm()),
        ("thesis_ab", "2018 thesis, {A, B}", "Insertion and deletion over two symbols.", None, examples.thesis_ab()),
        ("kinyarwanda", "2018 thesis, Kinyarwanda", "The thesis tone grammar.", None, examples.kinyarwanda()),
    ]


def graph(fragment):
    """Elements are [label, first, last, open], and then the owner if the element is linked to one."""
    tiers = {
        t: [[label.split(LINK)[0], *rest, *label.split(LINK)[1:]] for label, *rest in fragment.elements(t)]
        for t in fragment.tiers
    }
    return {"slots": len(fragment), "tiers": tiers}


def tableau(analysis, form, surface):
    """Every contender, best first under the listed ranking. Profiles are in ranking order."""
    g = analysis.grammar.grammar
    score = ot(g, *analysis.ranking)
    table = analysis.grammar.contenders(form["fragment"])
    return [
        {
            "profile": score(p),
            "attested": evidence.attested(table[p], form, surface),
            "outputs": [graph(y) for y in sorted(table[p], key=str)],
        }
        for p in sorted(table, key=score)
    ]


def publications(source):
    """[{key, name, text, unit}]: the publications behind a word list. key is the start of the ids of its words.

    Several are separated by "; " and each then ends in its key and page unit, such as (KB15, manuscript page).
    """
    parts = re.split(r"(?<=\)); ", source)
    out = []
    for text in parts:
        tag = re.search(r"\((\w+), ([^)]*page)\)$", text)
        if len(parts) > 1 and not tag:
            raise ValueError(f"no key and page unit: {text}")
        unit = "slide" if "(page = slide)" in source else "manuscript p." if tag and "manuscript" in tag[2] else "p."
        out.append({"key": tag and tag[1], "name": re.split(r",? https:", text)[0], "text": text, "unit": unit})
    return out


def language(name):
    """One language, with its tableaux and the tiers its forms force."""
    folder, analyses = ROOT / "evidence" / name, models().get(name, {})
    lang, forms = evidence.load(folder / "forms.toml")
    usable = [f for f in forms if "fragment" in f]
    need = {f["id"]: f for f in tiers.language(name)["forms"]}
    out = {
        "id": folder.name,
        **{k: lang[k] for k in ("name", "family", "slot", "surface", "source", "read", "tiers")},
        "publications": publications(lang["source"]),
        "analyses": [],
        "forms": [],
        "undecided": rivals.undecided(usable) if name == rivals.LANGUAGE else None,
    }
    for key, a in analyses.items():
        out["analyses"].append(
            {
                "id": key,
                "about": a.about,
                "ranking": a.ranking,
                "misses": evidence.misses(a, usable, lang["surface"]),
                "conflict": evidence.conflict(evidence.comparisons(a, usable, lang["surface"])),
            }
        )
    for f in forms:
        row = {k: f.get(k) for k in ("id", "page", "gloss", "printed", "kind", "needs", "note")}
        if "fragment" in f:
            row["input"], row["target"] = graph(f["fragment"]), f["target"]
            row["tableaux"] = {key: tableau(a, f, lang["surface"]) for key, a in analyses.items()}
            row |= {k: need[f["id"]][k] for k in ("out", "how", "need", "rivals", "stuck", "alike")}
        out["forms"].append(row)
    return out


def language_grammars(folder):
    out = []
    for name, a in models().get(folder, {}).items():
        notes = ABOUT[folder] | ABOUT.get(f"{folder}/{name}", {})
        out.append(
            {
                "id": f"{folder}/{name}",
                "title": f"{folder.replace('-', ' ').title()}, {name}",
                "about": a.about + ".",
                "claim": None,
                "origin": "language",
                "language": folder,
                "analysis": name,
                "constraints": [
                    {
                        "name": n,
                        "about": notes[n],
                        "deposit": deposits.as_dict(deposits.CONSTRAINTS[folder][n]),
                        **fragment_constraint(a.grammar, n),
                    }
                    for n in a.ranking
                ],
            }
        )
    return out


def other_grammars():
    out = []
    for id_, title, about, claim, g in string_grammars():
        out.append(
            {
                "id": id_,
                "title": title,
                "about": about,
                "claim": claim,
                "origin": "claim" if claim else "thesis",
                "forbidden": g.forbidden,
                "constraints": [{"name": n, "about": ABOUT[id_][n], **string_constraint(g, n)} for n in g.names],
            }
        )
    return out


def markdown_tables(text):
    """[(heading above the table, header, rows)]. Cells are split on ' | '."""
    out, heading, block = [], "", []
    for line in [*text.splitlines(), ""]:
        if line.startswith("|"):
            block.append([c.strip() for c in line.strip().strip("|").split(" | ")])
            continue
        if block:
            out.append((heading, block[0], block[2:]))
            block = []
        if line.startswith("#"):
            heading = line.lstrip("# ")
    for heading, header, rows in out:
        for r in rows:
            if len(r) != len(header):
                raise ValueError(f"{heading}: a row has {len(r)} cells, the header has {len(header)}")
    return out


def blocks(text):
    """A proof as [(kind, content)], for the shapes the proofs use. Its first line, the title, is left out."""
    out = []
    for line in text.splitlines()[1:]:
        kind, words = "p", line.strip()
        if not words:
            out.append(("gap", None))
            continue
        if line.startswith("|"):
            kind, words = "table", [line]
        elif line.startswith("## "):
            kind, words = "heading", line[3:]
        elif m := re.match(r"(-|\d+\.) (.*)", line):
            kind, words = "ul" if m[1] == "-" else "ol", [m[2]]
        elif line.startswith("  "):
            kind = "formula"
        elif re.match(r"\s|#|>|```", line) or out and out[-1][0] not in ("gap", "heading"):
            raise ValueError(f"a proof has a line of a kind the site cannot draw: {line[:60]}")
        if out and out[-1][0] == kind and isinstance(words, list):
            out[-1][1].extend(words)
        else:
            out.append((kind, words))
    shown = [b for b in out if b[0] != "gap"]
    tables = [{"header": h, "rows": r} for k, b in shown if k == "table" for _, h, r in markdown_tables("\n".join(b))]
    return [(k, tables.pop(0) if k == "table" else b) for k, b in shown]


def claim(path, plain):
    """A claim card with its proof, as the site shows it."""
    c, proof = tomllib.loads(path.read_text(encoding="utf-8")), path.parent / "proof.md"
    dated = lambda rows, *keys: [{"date": str(r["date"]), **{k: r.get(k) for k in keys}} for r in rows]  # noqa: E731
    return {
        **{k: c[k] for k in ("title", "kind", "status", "statement", "hypotheses", "novelty")},
        **{k: c.get(k) for k in ("outside_test", "unvaried", "notes")},
        "plain": plain,
        "argument": re.sub(r"^proof\.md\. | See proof\.md\.$", "", c.get("argument", "")),
        "proof": blocks(proof.read_text(encoding="utf-8")) if proof.exists() else None,
        "reviews": dated(c["reviews"], "by", "result"),
        "tests": dated(c["kill_runs"], "result", "tested", "tested_to", "violation_from"),
    }


def table(path, heading):
    found = [t for t in markdown_tables((ROOT / path).read_text(encoding="utf-8")) if t[0] == heading]
    if len(found) != 1:
        raise ValueError(f"{path}: expected one table under '{heading}', found {len(found)}")
    return {"header": found[0][1], "rows": found[0][2]}


def script(path):
    """A script outside tools/ as a module."""
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def deletions(folders):
    """What lit/economy/drop.py finds: words any grammar must miss with only the surface tier, and with every tier."""
    drop = script(ROOT / "lit" / "economy" / "drop.py")
    rows = []
    for folder in folders:
        m = drop.measure(folder)
        rows.append({"lang": folder.name, "name": m["name"], "forms": m["forms"], "alone": m["miss"][m["kept"][0]],
                     "all": m["floor"], "least": [list(k[1:]) for k in m["least"]]})  # fmt: skip
    return sorted(rows, key=lambda r: -(r["alone"] - r["all"]))


def prose(name):
    return tomllib.loads((ROOT / "dashboard" / name).read_text(encoding="utf-8"))


def slugs(languages):
    """Give every form an address of ASCII letters, digits and hyphens: the only kind a published page passes on."""
    taken = set()
    for l in languages:
        for f in l["forms"]:
            base = slug = "word-" + re.sub(r"[^A-Za-z0-9]+", "-", f"{l['id']}-{f['id']}").strip("-")
            n = 1
            while slug in taken:
                n += 1
                slug = f"{base}-{n}"
            taken.add(slug)
            f["slug"] = slug


def work(name):
    return language(name), language_grammars(name)


def parts(folders):
    """(languages, language and string grammars). A language's grammars are built once, in the process that uses them."""
    with ProcessPoolExecutor(4) as pool:
        strings = pool.submit(other_grammars)
        done = {l["id"]: (l, gs) for l, gs in pool.map(work, [p.name for p in folders])}
        return [l for l, _ in done.values()], [g for name in models() for g in done[name][1]] + strings.result()


def collect():
    folders = sorted(p for p in (ROOT / "evidence").iterdir() if p.is_dir())
    languages, machines = parts(folders)
    languages.sort(key=lambda l: -len(l["forms"]))
    slugs(languages)
    notes = prose("notes.toml")
    paths = sorted(ROOT.glob("claims/*/card.toml"))
    return {
        "grammars": machines,
        "languages": languages,
        "claims": {
            p.parent.name[:5]: claim(p, notes["plain"][p.parent.name[:5]]) for p in paths
        },
        "choices": prose("choices.toml")["choice"],
        "notes": notes["note"],
        "plural": notes["plural"],
        "deposits": deposits.column(),
        "deletions": deletions(folders),
        "novelty": table("lit/novelty.md", "Novelty table"),
        "background": table("lit/novelty.md", "Background"),
        "candidates": table("SPEC.md", "Candidate languages"),
    }


def page(data):
    parts = {p: (ROOT / "dashboard" / p).read_text(encoding="utf-8") for p in ("index.html", "style.css", "app.js")}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = parts["index.html"]
    for mark, value in (("/*STYLE*/", parts["style.css"]), ("/*DATA*/", text), ("/*APP*/", parts["app.js"])):
        before, after = html.split(mark)
        html = before + value + after
    return html


def look():
    """The files of the site that hold no data, by name."""
    html = (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8")
    for old, new in (
        ("<style>/*STYLE*/</style>", '<link rel="stylesheet" href="style.css">'),
        ('<script id="data" type="application/json">/*DATA*/</script>', '<script src="data.js"></script>'),
        ("<script>/*APP*/</script>", '<script src="app.js"></script>'),
    ):
        before, after = html.split(old)
        html = before + new + after
    files = {name: (ROOT / "dashboard" / name).read_text(encoding="utf-8") for name in ("style.css", "app.js")}
    return files | {"index.html": html}


def site(data):
    """The same page as separate files, by name."""
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return look() | {"data.js": f"window.FSOT = {text};\n"}


def main(args):
    if args in (["--site"], ["--look"]):
        (ROOT / "site").mkdir(exist_ok=True)
        for name, text in (look() if args == ["--look"] else site(collect())).items():
            (ROOT / "site" / name).write_text(text, encoding="utf-8")
        print(ROOT / "site")
        return 0
    out = Path(args[0]) if args else ROOT / "build" / "dashboard.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(collect()), encoding="utf-8")
    print(f"{out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
