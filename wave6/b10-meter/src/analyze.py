"""B10 meter: line-length statistics for the Voynich text vs Latin prose and
hexameter verse. Implements the pre-registered tests in PRE-REGISTRATION.md."""
import json
import os
import sys
from collections import Counter

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import lib  # noqa: E402

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data")
VOY = json.load(open(os.path.join(DATA, "voynich_lines.json"), encoding="utf-8"))
LAT = json.load(open(os.path.join(DATA, "latin_lines.json"), encoding="utf-8"))

SYL_LAT = lib.latin_vowel_groups
EN_STOP = set()


def syl_voy(y_vowel=False):
    return lambda t: lib.voy_vowel_groups(t, y_vowel)


def wrap(words, width):
    lines, cur, n = [], [], 0
    for w in words:
        add = len(w) if not cur else len(w) + 1
        if cur and n + add > width:
            lines.append(cur)
            cur, n = [w], len(w)
        else:
            cur.append(w)
            n += add
    if cur:
        lines.append(cur)
    return lines


def line_chars(line):
    return sum(len(w) for w in line) + max(0, len(line) - 1)


def match_width(words, target_mean):
    """Greedy wrap width so that mean characters per line equals target_mean."""
    lo, hi = 4.0, 160.0
    for _ in range(80):
        mid = (lo + hi) / 2
        ls = wrap(words, mid)
        m = np.mean([line_chars(l) for l in ls])
        if m < target_mean:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def desc(x):
    x = np.asarray(x, dtype=float)
    return {
        "mean": float(x.mean()), "sd": float(x.std(ddof=1)), "cv": lib.cv(x),
        "min": float(x.min()), "q25": float(np.percentile(x, 25)),
        "median": float(np.median(x)), "q75": float(np.percentile(x, 75)),
        "max": float(x.max()),
    }


def basic(lines, syl):
    w = np.array([len(l) for l in lines], dtype=float)
    c = np.array([line_chars(l) for l in lines], dtype=float)
    s = np.array([sum(syl(x) for x in l) for l in lines], dtype=float)
    counts = np.bincount(s.astype(int))
    h, neff = lib.entropy_neff(counts)
    order = np.argsort(counts)[::-1]
    top3 = counts[order[:3]].sum() / counts.sum()
    return {
        "n": len(lines), "words": desc(w), "chars": desc(c), "syll": desc(s),
        "syll_entropy": h, "syll_neff": neff,
        "syll_top3": float(top3), "syll_mode": int(order[0]),
        "syll_counts": counts.tolist(),
    }, s


def final_metrics(lines, syl, max_syl=7, n_boot=1000, seed=3):
    lines = [l for l in lines if len(l) >= 4]
    tab = lib.final_middle_table(lines, syl, max_syl)
    v = lib.cramers_v(tab)
    chi2, exp = lib.chi2_table(tab)
    df = (tab.shape[0] - 1) * (tab.shape[1] - 1)
    p = float(stats.chi2.sf(chi2, df))
    mats = []
    for toks in lines:
        m = np.zeros((2, max_syl))
        for pos, tok in enumerate(toks):
            s = min(syl(tok), max_syl) - 1
            if pos == len(toks) - 1:
                m[0, s] += 1
            elif 2 <= pos <= len(toks) - 3:
                m[1, s] += 1
        mats.append(m)
    mats = np.asarray(mats)
    rng = np.random.default_rng(seed)
    vs = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, len(mats), len(mats))
        vs[b] = lib.cramers_v(mats[idx].sum(axis=0))
    ci = np.percentile(vs, [2.5, 97.5]).tolist()
    finals = [toks[-1] for toks in lines]
    middles = [t for toks in lines for t in toks[2:-2]]
    fs = np.array([syl(t) for t in finals], dtype=float)
    ms = np.array([syl(t) for t in middles], dtype=float)
    cf = Counter(finals)
    p_f = np.array(list(cf.values()), dtype=float) / len(finals)
    h_f = float(-(p_f * np.log(p_f)).sum())
    hnorm = h_f / np.log(len(cf)) if len(cf) > 1 else float("nan")
    top10 = sum(c for _, c in cf.most_common(10)) / len(finals)
    rest = np.array([sum(syl(t) for t in toks[:-1]) for toks in lines], dtype=float)
    tot = np.array([sum(syl(t) for t in toks) for toks in lines], dtype=float)
    fin = np.array([syl(toks[-1]) for toks in lines], dtype=float)
    return {
        "n_lines": len(lines), "V": v, "V_ci": ci, "chi2": chi2, "df": df,
        "p": p, "table": tab.tolist(),
        "final_syll_mean": float(fs.mean()), "middle_syll_mean": float(ms.mean()),
        "final_types": len(cf), "final_tokens": len(finals),
        "final_type_hnorm": hnorm, "final_top10_share": float(top10),
        "r_final_rest": float(np.corrcoef(fin, rest)[0, 1]),
        "r_final_total": float(np.corrcoef(fin, tot)[0, 1]),
    }


def position_profile(lines, syl):
    acc = {k: [] for k in ["first", "second", "middle", "penult", "last"]}
    for toks in lines:
        n = len(toks)
        for i, t in enumerate(toks):
            s = syl(t)
            if i == 0:
                acc["first"].append(s)
            elif i == 1:
                acc["second"].append(s)
            elif i == n - 1:
                acc["last"].append(s)
            elif i == n - 2:
                acc["penult"].append(s)
            else:
                acc["middle"].append(s)
    return {k: float(np.mean(v)) if v else float("nan") for k, v in acc.items()}


def cv_ci(s, n_boot=10000, seed=5):
    rng = np.random.default_rng(seed)
    out = np.empty(n_boot)
    for b in range(n_boot):
        x = s[rng.integers(0, len(s), len(s))]
        out[b] = x.std(ddof=1) / x.mean()
    return np.percentile(out, [2.5, 97.5]).tolist()


def verdict_s1(cv_prose, cv_verse, cv_voy, ci_voy):
    if cv_prose < cv_verse + 0.01:
        return {"status": "inconclusive", "r": None}
    r = (cv_prose - cv_voy) / (cv_prose - cv_verse)
    if r >= 0.5 and ci_voy[1] < cv_prose:
        v = "verse-like"
    elif r <= 0.2:
        v = "prose-like"
    else:
        v = "intermediate"
    return {"status": v, "r": float(r)}


def verdict_s2(neff_voy, neff_null, neff_verse):
    p = neff_voy / neff_null
    if p <= 0.85 and neff_voy <= 1.25 * neff_verse:
        v = "verse-like"
    elif p >= 0.95:
        v = "prose-like"
    else:
        v = "intermediate"
    return {"status": v, "ratio": float(p)}


def verdict_s3(v_voy, v_prose, v_verse, p_voy):
    if v_verse < v_prose + 0.02:
        return {"status": "inconclusive", "r": None}
    r = (v_voy - v_prose) / (v_verse - v_prose)
    if r >= 0.5 and p_voy < 0.0167:
        v = "verse-like"
    elif r <= 0.2:
        v = "prose-like"
    else:
        v = "intermediate"
    return {"status": v, "r": float(r)}


def composite(s1, s2, s3):
    calls = [s1["status"], s2["status"], s3["status"]]
    if calls.count("verse-like") >= 2:
        return "verse-like"
    if calls.count("prose-like") >= 2:
        return "prose-like"
    return "mixed/intermediate"


def analyze_voy(name, y_vowel=False):
    syl = syl_voy(y_vowel)
    lines = [l["tokens"] for l in VOY[name]["lines"]]
    words = [w for l in lines for w in l]
    b, s = basic(lines, syl)
    target = b["chars"]["mean"]
    width = match_width(words, target)
    null_lines = wrap(words, width)
    bn, _ = basic(null_lines, syl)
    fm = final_metrics(lines, syl)
    prof = position_profile(lines, syl)
    return {"name": name, "basic": b, "width": width, "null": bn,
            "null_width": width, "final": fm, "profile": prof,
            "cv_ci": cv_ci(s), "lines": lines}


def analyze_latin_prose(name, width, syl=SYL_LAT):
    words = [t for p in LAT["prose"][name]["paragraphs"] for t in lib.latin_tokens(p)]
    lines = wrap(words, width)
    b, s = basic(lines, syl)
    fm = final_metrics(lines, syl)
    return {"name": name, "basic": b, "final": fm, "width": width,
            "profile": position_profile(lines, syl), "cv_ci": cv_ci(s)}


def analyze_latin_verse(name, syl=SYL_LAT):
    lines = LAT["verse"][name]["lines"]
    b, s = basic(lines, syl)
    fm = final_metrics(lines, syl)
    return {"name": name, "basic": b, "final": fm,
            "profile": position_profile(lines, syl), "cv_ci": cv_ci(s)}


def pool_prose(width):
    lines = []
    for name in LAT["prose"]:
        words = [t for p in LAT["prose"][name]["paragraphs"] for t in lib.latin_tokens(p)]
        lines.extend(wrap(words, width))
    b, s = basic(lines, SYL_LAT)
    fm = final_metrics(lines, SYL_LAT)
    return {"name": "Prose_pooled", "basic": b, "final": fm, "width": width,
            "profile": position_profile(lines, SYL_LAT), "cv_ci": cv_ci(s)}


def pool_verse():
    lines = []
    for name in LAT["verse"]:
        lines.extend(LAT["verse"][name]["lines"])
    b, s = basic(lines, SYL_LAT)
    fm = final_metrics(lines, SYL_LAT)
    return {"name": "Verse_pooled", "basic": b, "final": fm,
            "profile": position_profile(lines, SYL_LAT), "cv_ci": cv_ci(s)}


def fmt(x, nd=3):
    return f"{x:.{nd}f}"


def metric_row(r):
    b = r["basic"]
    return (f"| {r['name']} | {b['n']} | {fmt(b['words']['mean'],2)} | {fmt(b['words']['cv'])} "
            f"| {fmt(b['syll']['mean'],2)} | {fmt(b['syll']['cv'])} | {fmt(b['syll_neff'],2)} "
            f"| {fmt(b['syll_top3'],2)} | {b['syll_mode']} |")


def main():
    yv = "--y-vowel" in sys.argv
    results = {"voy": {}, "prose": {}, "verse": {}, "pool": {}}
    print("== Voynich ==")
    for name in ["ZL", "IT", "GC"]:
        try:
            r = analyze_voy(name, yv)
        except Exception as e:  # noqa: BLE001
            print(name, "failed:", e)
            continue
        results["voy"][name] = r
        b = r["basic"]
        print(f"{name}: n={b['n']} words/line {b['words']['mean']:.2f} CV {b['words']['cv']:.3f}; "
              f"syll/line {b['syll']['mean']:.2f} CV {b['syll']['cv']:.3f}; Neff {b['syll_neff']:.2f}; "
              f"width {r['width']:.1f}; null Neff {r['null']['syll_neff']:.2f}; V {r['final']['V']:.3f} "
              f"CI {[round(x,3) for x in r['final']['V_ci']]} p={r['final']['p']:.2g}")
    # Latin controls: use ZL width as the layout match (and IT in sensitivity)
    width_zl = results["voy"]["ZL"]["width"] if "ZL" in results["voy"] else 50
    print("== Latin prose (wrapped at ZL width) ==")
    for name in LAT["prose"]:
        r = analyze_latin_prose(name, width_zl)
        results["prose"][name] = r
        print(f"{name}: n={r['basic']['n']} words/line {r['basic']['words']['mean']:.2f} "
              f"CV {r['basic']['words']['cv']:.3f}; syll/line {r['basic']['syll']['mean']:.2f} "
              f"CV {r['basic']['syll']['cv']:.3f}; Neff {r['basic']['syll_neff']:.2f}; V {r['final']['V']:.3f}")
    r = pool_prose(width_zl)
    results["pool"]["prose_ZLwidth"] = r
    print(f"pooled prose: CV {r['basic']['syll']['cv']:.3f} Neff {r['basic']['syll_neff']:.2f} V {r['final']['V']:.3f}")
    print("== Latin hexameter ==")
    for name in LAT["verse"]:
        r = analyze_latin_verse(name)
        results["verse"][name] = r
        print(f"{name}: n={r['basic']['n']} words/line {r['basic']['words']['mean']:.2f} "
              f"CV {r['basic']['words']['cv']:.3f}; syll/line {r['basic']['syll']['mean']:.2f} "
              f"CV {r['basic']['syll']['cv']:.3f}; Neff {r['basic']['syll_neff']:.2f}; V {r['final']['V']:.3f}")
    r = pool_verse()
    results["pool"]["verse"] = r
    print(f"pooled verse: CV {r['basic']['syll']['cv']:.3f} Neff {r['basic']['syll_neff']:.2f} V {r['final']['V']:.3f}")

    # verdicts for each Voynich transcription against controls
    print("== Verdicts ==")
    verdicts = {}
    for name, rv in results["voy"].items():
        w = rv["width"]
        pr = pool_prose(w) if abs(w - width_zl) > 0.01 else results["pool"]["prose_ZLwidth"]
        ve = results["pool"]["verse"]
        s1 = verdict_s1(pr["basic"]["syll"]["cv"], ve["basic"]["syll"]["cv"],
                        rv["basic"]["syll"]["cv"], rv["cv_ci"])
        s2 = verdict_s2(rv["basic"]["syll_neff"], rv["null"]["syll_neff"], ve["basic"]["syll_neff"])
        s3 = verdict_s3(rv["final"]["V"], pr["final"]["V"], ve["final"]["V"], rv["final"]["p"])
        verdicts[name] = {"S1": s1, "S2": s2, "S3": s3, "composite": composite(s1, s2, s3)}
        print(name, json.dumps(verdicts[name], ensure_ascii=False))
    results["verdicts"] = verdicts
    out_name = "results_y.json" if yv else "results.json"
    with open(os.path.join(DATA, out_name), "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, default=float)
    print("wrote data/results.json")


if __name__ == "__main__":
    main()
