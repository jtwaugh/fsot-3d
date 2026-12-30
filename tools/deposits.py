"""When each tier and constraint was deposited, and which forms forced it.

This records the order of deposit as data rather than prose comments (lit/architecture.md, "Where the
repository disagrees with itself"). Every modelled language's tiers and constraints must have an entry here,
checked by tests/test_architecture.py.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Deposit:
    date: str        # YYYY-MM-DD (from git log or working tree)
    commit: str      # short commit hash, or "working-tree" if uncommitted
    kind: str        # "initial" (entered with the language), "repair" (added for misses), or "rival"
    why: str         # forcing forms or reason


# {folder: {tier: Deposit}}
TIERS = {
    "western-bade": {
        "tone": Deposit("2026-12-23", "078a68a", "initial", "surface tier from Lee 2009"),
        "laryngeal": Deposit("2026-12-23", "078a68a", "initial", "voiced/voiceless/glottalized onsets blocking tone spread (Lee 2009)"),
        "phrase": Deposit("2026-12-23", "078a68a", "initial", "phrase edges blocking fusion (Lee 2009)"),
    },
    "itunyoso-triqui": {
        "tone": Deposit("2026-12-23", "078a68a", "initial", "surface tier from DiCanio slides"),
        "syllable": Deposit("2026-12-23", "078a68a", "initial", "final foot and weak/strong syllables (DiCanio slides)"),
    },
    "tsonga": {
        "tone": Deposit("2026-12-23", "601e05d", "initial", "surface contour tier from Lee 2009"),
        "laryngeal": Deposit("2026-12-23", "601e05d", "initial", "depressor onsets (9b vs 16a, Lee 2009)"),
    },
    "fuzhou-min": {
        "tone": Deposit("2026-12-23", "d0f69ed", "initial", "tone conditioning vowel quality (6c, Jiang-King 1996)"),
        "vowel": Deposit("2026-12-23", "d0f69ed", "initial", "surface finals series from Jiang-King 1996"),
        "word": Deposit("2026-12-23", "d0f69ed", "initial", "non-final word position (10 forms, Jiang-King 1996)"),
    },
    "copperbelt-bemba": {
        "tone": Deposit("2026-12-23", "091a740", "initial", "surface tier from Bickmore & Kula 2013 and Kula & Bickmore 2015"),
        "syllable": Deposit("2026-12-23", "091a740", "initial", "mora/syllable structure for bounded H spread"),
        "word": Deposit("2026-12-23", "091a740", "initial", "word boundaries for cross-word spreading and OCP"),
        "phrase": Deposit("2026-12-23", "091a740", "initial", "phrase edges for unbounded phrase-final spread"),
        "vowel": Deposit("2026-12-28", "49e7f5e", "repair", "8 initial-vowel H-loss forms (e.g. KB15-3c vs KB15-20a)"),
        "last": Deposit("2026-12-28", "49e7f5e", "repair", "utterance-final word exemption for initial-vowel H loss"),
        "noun": Deposit("2026-12-28", "30a8d55", "repair", "7 noun/adverb misses (mulámu, Búupe, shínganga; narrowed after BK13-20a)"),
        "iphrase": Deposit("2026-12-29", "working-tree", "repair", "intonational phrase blocking found by blind critic (KB15 p. 15, 47b)"),
    },
    "paraguayan-guarani": {
        "nasal": Deposit("2026-12-23", "3eb4f34", "initial", "surface tier from Estigarribia 2020 and Cabrera Sanchez 2023"),
        "onset": Deposit("2026-12-23", "3eb4f34", "initial", "nasal onsets triggering leftward spread"),
        "stress": Deposit("2026-12-23", "3eb4f34", "initial", "stressed syllables triggering or blocking nasal spread"),
        "domain": Deposit("2026-12-23", "3eb4f34", "initial", "root/suffix domains isolating spread"),
    },
    "uyghur": {
        "back": Deposit("2026-12-29", "fd8e616", "initial", "surface backness tier from Mayer, McCollum & Eziz (round 1)"),
        "open": Deposit("2026-12-29", "fd8e616", "initial", "alternating /A/ suffix vowels (round 1)"),
        "dorsal": Deposit("2026-12-29", "fd8e616", "initial", "fixed velar/uvular consonants conditioning suffix backness (round 1)"),
        "raised": Deposit("2026-12-29", "8ec906d", "repair", "6 roots whose low vowel surfaces raised as i/e (ruled made up, 3815e7d)"),
    },
    "tlingit": {
        "tone": Deposit("2026-12-23", "2a22413", "initial", "surface tier from Crippen 2010"),
        "morph": Deposit("2026-12-23", "2a22413", "initial", "stem lowering class and open/closed suffix class (tú relabelled 1b1e8cf)"),
    },
    "tlingit-dictionary": {
        "tone": Deposit("2026-12-23", "2a22413", "initial", "surface tier from Twitchell 2018"),
        "morph": Deposit("2026-12-23", "2a22413", "initial", "stem lowering class and open/closed suffix class (tú relabelled 1b1e8cf)"),
    },
    "kinyarwanda": {
        "tone": Deposit("2026-12-23", "beef4ac", "initial", "surface owned-tone tier from Goldsmith & Mpiranya"),
        "syllable": Deposit("2026-12-23", "beef4ac", "initial", "mora/syllable positions"),
        "morph": Deposit("2026-12-23", "beef4ac", "initial", "morpheme classes (neg, inf, sm, tm, om, root, suf)"),
        "marker": Deposit("2026-12-28", "30a8d55", "rival", "4 -aga / focused-past misses (15s-3, 15l-3, 19Hs-3, 19Hl-3)"),
    },
}

# {folder: {constraint_name: Deposit}}
CONSTRAINTS = {
    "western-bade": {
        "anchor": Deposit("2026-12-23", "078a68a", "initial", "Bade rightward tone spread"),
        "edge": Deposit("2026-12-23", "078a68a", "initial", "no fusion across phrase start"),
        "no_H_on_voiced": Deposit("2026-12-23", "078a68a", "initial", "voiced onset blocks H (derived-link vs any-link rival: 12b, 26d)"),
        "no_L_on_voiceless": Deposit("2026-12-23", "078a68a", "initial", "voiceless onset blocks L (derived-link vs any-link rival: 12b, 26d)"),
        "ocp": Deposit("2026-12-23", "078a68a", "initial", "no adjacent H starts"),
        "no_L": Deposit("2026-12-23", "078a68a", "initial", "drives H spreading over L"),
        "ident": Deposit("2026-12-23", "078a68a", "initial", "tone faithfulness"),
        "relink": Deposit("2026-12-23", "078a68a", "initial", "preserve tone element edges"),
    },
    "itunyoso-triqui": {
        "realize": Deposit("2026-12-23", "078a68a", "initial", "keep input tones in order (DiCanio slides)"),
        "no_4_outside_foot": Deposit("2026-12-23", "078a68a", "initial", "restrict tone 4 to final foot"),
        "spread_1": Deposit("2026-12-23", "078a68a", "initial", "leftward spread of tone 1"),
        "no_rise": Deposit("2026-12-23", "078a68a", "initial", "ban rising contour in final syllable"),
        "few": Deposit("2026-12-23", "078a68a", "initial", "minimise distinct tone elements"),
        "ident": Deposit("2026-12-23", "078a68a", "initial", "keep input tone labels"),
        "default": Deposit("2026-12-23", "078a68a", "initial", "prefer default tone 3"),
        "no_3": Deposit("2026-12-23", "078a68a", "initial", "spread non-3 tones over tone 3"),
    },
    "tsonga": {
        "anchor": Deposit("2026-12-23", "601e05d", "initial", "tone element anchors to matching input slot"),
        "no_fusion": Deposit("2026-12-23", "601e05d", "initial", "do not fuse distinct input tones"),
        "ocp": Deposit("2026-12-23", "601e05d", "initial", "no adjacent H elements on tone tier"),
        "no_H_through_depressor": Deposit("2026-12-23", "601e05d", "initial", "depressor onset blocks H spread (9b vs 16a)"),
        "spread": Deposit("2026-12-23", "601e05d", "initial", "spread H up to the penult"),
        "no_contour": Deposit("2026-12-23", "601e05d", "initial", "penalise contour tones"),
        "ident": Deposit("2026-12-23", "601e05d", "initial", "tone faithfulness"),
    },
    "fuzhou-min": {
        "series": Deposit("2026-12-23", "d0f69ed", "initial", "keep vowel within its Jiang-King finals series"),
        "one_step": Deposit("2026-12-23", "d0f69ed", "initial", "at most one step toward tight end"),
        "no_glottal_inside": Deposit("2026-12-23", "d0f69ed", "initial", "lose glottal stop inside word (30c)"),
        "tight_inside": Deposit("2026-12-23", "d0f69ed", "initial", "tighten non-final vowel under loose tone (6c)"),
        "ident": Deposit("2026-12-23", "d0f69ed", "initial", "vowel faithfulness"),
    },
    "copperbelt-bemba": {
        "keep": Deposit("2026-12-23", "091a740", "initial", "preserve input H anchors and slots (7-rule core)"),
        "bounded": Deposit("2026-12-23", "091a740", "initial", "ternary/bounded spread except phrase-finally (7-rule core)"),
        "cross_word": Deposit("2026-12-23", "091a740", "initial", "spread H across word edge (updated for iphrase, working-tree)"),
        "double": Deposit("2026-12-23", "091a740", "initial", "minimum two-mora H spread inside word (7-rule core)"),
        "ocp": Deposit("2026-12-23", "091a740", "initial", "word-internal H clash (7-rule core)"),
        "nonfinal": Deposit("2026-12-23", "091a740", "initial", "prefer phrase-internal spread over crossing word edge (7-rule core)"),
        "spread": Deposit("2026-12-23", "091a740", "initial", "spread H rightward (7-rule core)"),
        "initial_vowel": Deposit("2026-12-28", "49e7f5e", "repair", "8 word-initial vowel H-loss forms (KB15-3c vs KB15-20a)"),
        "late_start": Deposit("2026-12-28", "49e7f5e", "repair", "3 initial-vowel H-loss forms preventing early re-start"),
        "quiet_start": Deposit("2026-12-28", "49e7f5e", "repair", "KB15-32a initial-vowel H-loss interaction"),
        "second_half": Deposit("2026-12-28", "30a8d55", "repair", "4 misses before H on second half of long vowel"),
        "noun_end": Deposit("2026-12-28", "30a8d55", "repair", "tentative: 7 noun/adverb misses (mulámu, Búupe, shínganga; fails on new form)"),
        "crisp_edge": Deposit("2026-12-29", "working-tree", "repair", "no H spanning an intonational phrase edge (KB15 47b)"),
        "one_mora": Deposit("2026-12-29", "working-tree", "repair", "ban one-mora H (replaces/complements double on new Bemba forms)"),
    },
    "paraguayan-guarani": {
        "keep_stressed": Deposit("2026-12-23", "3eb4f34", "initial", "stressed syllables keep input nasality"),
        "spread_from_vowel": Deposit("2026-12-23", "3eb4f34", "initial", "leftward nasal spread from vowel (unstressed-target fixes CS23-26a, E20-44d)"),
        "spread_from_onset": Deposit("2026-12-23", "3eb4f34", "initial", "leftward nasal spread from nasal onset"),
        "ident": Deposit("2026-12-23", "3eb4f34", "initial", "nasality faithfulness"),
    },
    "uyghur": {
        "keep": Deposit("2026-12-29", "8ec906d", "initial", "preserve underlying non-open, non-raised vowel backness (round 1)"),
        "fill": Deposit("2026-12-29", "8ec906d", "initial", "assign backness to /A/ suffix vowels (round 1)"),
        "raise": Deposit("2026-12-29", "8ec906d", "initial", "delete backness on raised vowels (round 1)"),
        "harmony": Deposit("2026-12-29", "8ec906d", "initial", "backness harmony (input-trigger vs output-trigger rivals: 18b, 19a, 37f, 37h)"),
        "velar": Deposit("2026-12-29", "8ec906d", "initial", "fixed velar forces front suffix vowel (round 1)"),
        "no_front": Deposit("2026-12-29", "8ec906d", "initial", "default back value for neutral-only roots (round 1)"),
    },
    "tlingit": {
        "stem": Deposit("2026-12-23", "2a22413", "initial", "normal stems keep their tone (Crippen 2010)"),
        "clash": Deposit("2026-12-23", "2a22413", "initial", "no H suffix after H stem"),
        "suffix": Deposit("2026-12-23", "2a22413", "initial", "suffixes keep their tone unless clash forces lowering"),
        "ident": Deposit("2026-12-23", "2a22413", "initial", "breaks ties on remaining stems"),
    },
    "tlingit-dictionary": {
        "stem": Deposit("2026-12-23", "2a22413", "initial", "normal stems keep their tone (Twitchell 2018)"),
        "closed": Deposit("2026-12-23", "2a22413", "initial", "9 blocked closed-syllable suffix forms (héidáx̱ vs héide)"),
        "clash": Deposit("2026-12-23", "2a22413", "initial", "no H suffix after H stem"),
        "suffix": Deposit("2026-12-23", "2a22413", "initial", "suffixes keep their tone unless clash forces lowering"),
        "ident": Deposit("2026-12-23", "2a22413", "initial", "breaks ties on remaining stems"),
    },
    "kinyarwanda": {
        "one_each": Deposit("2026-12-23", "beef4ac", "initial", "at most one H per owner, no inserted H (Goldsmith & Mpiranya)"),
        "not_initial": Deposit("2026-12-23", "beef4ac", "initial", "no word-initial H"),
        "some_H": Deposit("2026-12-23", "beef4ac", "initial", "some input H survives"),
        "stay_in_stem": Deposit("2026-12-23", "beef4ac", "initial", "root/suffix H stays in om/root/suf"),
        "not_rightward": Deposit("2026-12-23", "beef4ac", "initial", "H does not shift right"),
        "keep_H": Deposit("2026-12-23", "beef4ac", "initial", "preserve each owner's H"),
        "radical_on_feet": Deposit("2026-12-23", "beef4ac", "initial", "radical H spans metrical feet (program-priced)"),
        "suffix_not_on_first_om": Deposit("2026-12-23", "beef4ac", "initial", "suffix H avoids first object marker (program-priced)"),
        "suffix_not_early": Deposit("2026-12-23", "beef4ac", "initial", "suffix H avoids first 3 moras on root (rests on 2 forms)"),
        "to_om": Deposit("2026-12-23", "beef4ac", "initial", "pull stem H leftward toward object marker"),
        "reach_radical": Deposit("2026-12-23", "beef4ac", "initial", "keep radical H linked back to root"),
        "short": Deposit("2026-12-23", "beef4ac", "initial", "prefer shorter H spans"),
        "near": Deposit("2026-12-23", "beef4ac", "initial", "keep H close to its input mora"),
        "short_with_aga": Deposit("2026-12-28", "30a8d55", "rival", "rival 1 for 4 -aga misses (15s-3, 15l-3, 19Hs-3, 19Hl-3)"),
        "short_with_three_suffix_moras": Deposit("2026-12-28", "30a8d55", "rival", "rival 2 for same 4 misses (suffix-length)"),
        "short_in_focused_past": Deposit("2026-12-28", "30a8d55", "rival", "rival 3 for same 4 misses (tense)"),
    },
}


def as_dict(dep):
    return {"date": dep.date, "commit": dep.commit, "kind": dep.kind, "why": dep.why}


def column():
    """All tier and constraint deposits ordered chronologically (date, folder, kind, name)."""
    rows = []
    for folder, ts in TIERS.items():
        for tier, dep in ts.items():
            rows.append({"date": dep.date, "commit": dep.commit, "language": folder, "item_type": "tier", "name": tier, "kind": dep.kind, "why": dep.why})
    for folder, cs in CONSTRAINTS.items():
        for cname, dep in cs.items():
            rows.append({"date": dep.date, "commit": dep.commit, "language": folder, "item_type": "constraint", "name": cname, "kind": dep.kind, "why": dep.why})
    rows.sort(key=lambda r: (r["date"], r["commit"] == "working-tree", r["language"], r["item_type"] != "tier", r["name"]))
    return rows
