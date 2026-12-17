"""Post-hoc robustness checks for B10, prompted by control mismatches.

These are exploratory (not pre-registered): ragged-right prose layout matched
to the Voynich character-length distribution, break-shuffle nulls, exclusion
of paragraph-final lines, and a final-word constraint measure on characters
and last-two-character classes instead of syllables.
"""
import json
import os
import sys
from collections import Counter

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import analyze as A  # noqa: E402
import lib  # noqa: E402

OUT = os.path.join(A.DATA, "explore.json")


def wrap_ragged(words, targets):
    """Greedy wrap where each line has its own character target."""
    lines, i = [], 0
    for tgt in targets:
        if i >= len(words):
            break
        cur = [words[i]]
        n = len(words[i])
        i += 1
        while i < len(words) and n + len(words[i]) + 1 <= tgt:
            cur.append(words[i])
            n += len(words[i]) + 1
            i += 1
        lines.append(cur)
    return lines


def voy_lines(name, par_end=None):
    ls = A.VOY[name]["lines"]
    if par_end is False:
        ls = [l for l in ls if not l["par_end"]]
    elif par_end is True:
        ls = [l for l in ls if l["par_end"]]
    return [l["tokens"] for l in ls]


def prose_words(name):
    return [t for p in A.LAT["prose"][name]["paragraphs"] for t in lib.latin_tokens(p)]


def verse_lines(name):
    return A.LAT["verse"][name]["lines"]


def shuffle_null(lines, syl_fn, n_iter=300, seed=11):
    rng = np.random.default_rng(seed)
    lengths = np.array([len(l) for l in lines])
    stream = np.array([syl_fn(w) for l in lines for w in l], dtype=float)
    cs = np.concatenate([[0.0], np.cumsum(stream)])
    neffs, cvs = [], []
    for _ in range(n_iter):
        rng.shuffle(lengths)
        starts = np.concatenate([[0], np.cumsum(lengths)[:-1]])
        s = cs[starts + lengths] - cs[starts]
        counts = np.bincount(s.astype(int))
        neffs.append(lib.entropy_neff(counts)[1])
        cvs.append(lib.cv(s))
    return {"neff_mean": float(np.mean(neffs)), "neff_ci": np.percentile(neffs, [2.5, 97.5]).tolist(),
            "cv_mean": float(np.mean(cvs)), "cv_ci": np.percentile(cvs, [2.5, 97.5]).tolist()}


def char_null(lines, syl_fn, n_iter=300, seed=13):
    """Layout-preserving null: same multiset of line character lengths, shuffled
    assignment, breaks greedily placed at word boundaries."""
    targets = np.array([A.line_chars(l) for l in lines], dtype=int)
    stream = [w for l in lines for w in l]
    syls = np.array([syl_fn(w) for w in stream], dtype=float)
    lens = np.array([len(w) for w in stream], dtype=int)
    rng = np.random.default_rng(seed)
    neffs = []
    for _ in range(n_iter):
        rng.shuffle(targets)
        i, sums = 0, []
        for T in targets:
            if i >= len(stream):
                break
            n, acc = lens[i], syls[i]
            i += 1
            while i < len(stream) and n + 1 + lens[i] <= T:
                n += 1 + lens[i]
                acc += syls[i]
                i += 1
            sums.append(acc)
        counts = np.bincount(np.array(sums).astype(int))
        neffs.append(lib.entropy_neff(counts)[1])
    return {"neff_mean": float(np.mean(neffs)),
            "neff_ci": np.percentile(neffs, [2.5, 97.5]).tolist()}


def cat_v(lines, catfn, top_n=12):
    """Cramer's V for final vs middle x category (categories from both)."""
    finals = [l[-1] for l in lines if len(l) >= 4]
    middles = [t for l in lines if len(l) >= 4 for t in l[2:-2]]
    cf = Counter(catfn(t) for t in finals)
    cm = Counter(catfn(t) for t in middles)
    allc = cf + cm
    cats = [c for c, _ in allc.most_common(top_n)]
    idx = {c: i for i, c in enumerate(cats)}
    k = len(cats) + 1
    tab = np.zeros((2, k))
    for t in finals:
        tab[0, idx.get(catfn(t), k - 1)] += 1
    for t in middles:
        tab[1, idx.get(catfn(t), k - 1)] += 1
    v = lib.cramers_v(tab)
    chi2, _ = lib.chi2_table(tab)
    p = float(stats.chi2.sf(chi2, (2 - 1) * (k - 1)))
    return {"V": v, "p": p, "k": k}


def charlen(t):
    return str(min(len(t), 12))


def last2(t):
    return t[-2:] if len(t) >= 2 else t


def all_metrics(lines, syl):
    b, s = A.basic(lines, syl)
    f = A.final_metrics(lines, syl, n_boot=100)
    vc = cat_v(lines, charlen)
    vl = cat_v(lines, last2)
    return {"basic": b, "final": f, "V_char": vc, "V_last2": vl}


def main():
    syl = A.syl_voy(False)
    out = {"ragged_prose": {}, "noparfinal": {}, "shuffle": {}, "final_char": {}}
    for name in ["ZL", "IT"]:
        lines = voy_lines(name)
        obs_b, obs_s = A.basic(lines, syl)
        chars = [A.line_chars(l) for l in lines]
        rng = np.random.default_rng(7)
        targets_all = rng.permutation(chars)
        # ragged-right prose controls at the same character-length distribution
        rag = {}
        for pname in A.LAT["prose"]:
            words = prose_words(pname)
            rl = wrap_ragged(words, targets_all)
            rb, _ = A.basic(rl, A.SYL_LAT)
            rf = A.final_metrics(rl, A.SYL_LAT, n_boot=100)
            rag[pname] = {"basic": rb, "final": rf}
        out["ragged_prose"][name] = rag
        # non-paragraph-final subset
        lines_nf = voy_lines(name, par_end=False)
        nf = all_metrics(lines_nf, syl)
        rag_nf = {}
        chars_nf = [A.line_chars(l) for l in lines_nf]
        targets_nf = np.random.default_rng(8).permutation(chars_nf)
        for pname in A.LAT["prose"]:
            rl = wrap_ragged(prose_words(pname), targets_nf)
            rb, _ = A.basic(rl, A.SYL_LAT)
            rag_nf[pname] = {"basic": rb}
        out["noparfinal"][name] = {"voy": nf, "ragged_prose": rag_nf}
        # break-shuffle null
        sh = shuffle_null(lines, syl)
        cn = char_null(lines, syl)
        out["shuffle"][name] = {"obs_neff": obs_b["syll_neff"], "obs_cv": obs_b["syll"]["cv"],
                               "null": sh, "char_null": cn}
        # final constraint on characters and last2
        out["final_char"][name] = {"V_char": cat_v(lines, charlen), "V_last2": cat_v(lines, last2)}
    # controls for the same measures
    width = A.match_width([w for l in voy_lines("ZL") for w in l], A.basic(voy_lines("ZL"), syl)[0]["chars"]["mean"])
    ctrl = {}
    for pname in A.LAT["prose"]:
        rl = A.wrap(prose_words(pname), width)
        ctrl[pname] = {"V_char": cat_v(rl, charlen), "V_last2": cat_v(rl, last2),
                       "shuffle": shuffle_null(rl, A.SYL_LAT, n_iter=100),
                       "char_null": char_null(rl, A.SYL_LAT, n_iter=100),
                       "obs_neff": A.basic(rl, A.SYL_LAT)[0]["syll_neff"]}
    for vname in A.LAT["verse"]:
        vl = verse_lines(vname)
        ctrl[vname] = {"V_char": cat_v(vl, charlen), "V_last2": cat_v(vl, last2),
                       "shuffle": shuffle_null(vl, A.SYL_LAT, n_iter=100),
                       "char_null": char_null(vl, A.SYL_LAT, n_iter=100),
                       "obs_neff": A.basic(vl, A.SYL_LAT)[0]["syll_neff"]}
    out["controls"] = ctrl
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, default=float)
    # print summary
    for name in ["ZL", "IT"]:
        print("==", name)
        b = out["noparfinal"][name]["voy"]["basic"]
        print(" non-par-final: n", b["n"], "syll mean", round(b["syll"]["mean"], 2), "CV", round(b["syll"]["cv"], 3),
              "Neff", round(b["syll_neff"], 2), "V", round(out["noparfinal"][name]["voy"]["final"]["V"], 3))
        for pname, v in out["ragged_prose"][name].items():
            print(f" ragged prose {pname}: CV {v['basic']['syll']['cv']:.3f} Neff {v['basic']['syll_neff']:.2f} V {v['final']['V']:.3f}")
        sh = out["shuffle"][name]
        print(f" shuffle null: obs Neff {sh['obs_neff']:.2f} vs {sh['null']['neff_mean']:.2f} {[round(x,2) for x in sh['null']['neff_ci']]}; obs CV {sh['obs_cv']:.3f} vs {sh['null']['cv_mean']:.3f}")
        print(f" char-target null: obs Neff {sh['obs_neff']:.2f} vs {sh['char_null']['neff_mean']:.2f} {[round(x,2) for x in sh['char_null']['neff_ci']]}")
        print(" final char:", out["final_char"][name])
    print("== controls")
    for k, v in ctrl.items():
        print(f"{k}: obs Neff {v['obs_neff']:.2f}; char null {v['char_null']['neff_mean']:.2f} {[round(x,2) for x in v['char_null']['neff_ci']]}; word-shuffle null {v['shuffle']['neff_mean']:.2f}; V_char {v['V_char']['V']:.3f}; V_last2 {v['V_last2']['V']:.3f}")


if __name__ == "__main__":
    main()
