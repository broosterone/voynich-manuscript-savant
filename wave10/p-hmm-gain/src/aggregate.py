#!/usr/bin/env python3
"""Aggregate the job JSONs into tables and the pre-registered decisions.

Writes data/summary.json and data/tables.md inside wave10/p-hmm-gain/.
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
JOBS = DATA / "jobs"

VOYNICH = ["ZL", "IT"]
TEXT = ["LATIN", "ITALIAN", "NAIBBE", "TIMM"]
ALL = VOYNICH + TEXT


def load(name):
    p = JOBS / f"{name}.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def s(name, key):
    j = load(name)
    return None if j is None else j["summary"][key]


def table_rows(prefix):
    rows = []
    for c in ALL:
        j = load(f"{prefix}-{c}")
        if j is None:
            rows.append((c, None))
            continue
        sm = j["summary"]
        rows.append((c, {
            "tokens": sm["tokens"],
            "uni": sm["bits_unigram"],
            "big": sm["bits_bigram"],
            "hmm": sm["bits_hmm"],
            "G1": sm["G1"],
            "dU": sm["dU"],
            "dB": sm["dB"],
            "dU99": sm["dU_ci99"],
            "dB99": sm["dB_ci99"],
            "K": sm["k_per_fold"],
        }))
    return rows


def md_table(rows, title):
    out = [f"### {title}", "",
           "| corpus | tokens | unigram | bigram | HMM | G1 | dU (99% CI) | dB (99% CI) | K per fold |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for c, r in rows:
        if r is None:
            out.append(f"| {c} | - | - | - | - | - | - | - | - |")
            continue
        out.append("| {c} | {t} | {u:.3f} | {b:.3f} | {h:.3f} | {g:+.4f} | {d:+.4f} [{l:+.4f}, {hi:+.4f}] | {db:+.4f} [{dbl:+.4f}, {dbh:+.4f}] | {K} |".format(
            c=c, t=int(r["tokens"]), u=r["uni"], b=r["big"], h=r["hmm"], g=r["G1"],
            d=r["dU"], l=r["dU99"][0], hi=r["dU99"][1],
            db=r["dB"], dbl=r["dB99"][0], dbh=r["dB99"][1], K=r["K"]))
    return "\n".join(out)


def classify(dU_v, dus):
    """Pre-registered D2 rule. dus = {corpus: dU}."""
    dist = {c: abs(dU_v - dus[c]) for c in dus}
    order = sorted(dist, key=dist.get)
    closest = order[0]
    second = order[1]
    if closest in ("LATIN", "ITALIAN") and dist[closest] + 0.005 < min(
            dist[c] for c in ("NAIBBE", "TIMM")):
        return "language-like", closest, dist
    if closest == "NAIBBE" and dist["NAIBBE"] + 0.005 < dist[second]:
        return "cipher-like", closest, dist
    if closest == "TIMM" and dist["TIMM"] + 0.005 < dist[second]:
        return "generator-like", closest, dist
    return "undecided", closest, dist


def k_selection_stats(name):
    """How flat is the validation surface that selects K? (from stored k_records)"""
    j = load(name)
    if not j:
        return None
    gaps_second, gaps_k2, chosen = [], [], []
    for f in j["fold_results"]:
        byk = {}
        for key, v in f["k_records"].items():
            K = int(key.split("_")[0])
            byk.setdefault(K, []).append(v)
        if not byk:
            continue
        mins = {K: min(v) for K, v in byk.items()}
        bestK = min(mins, key=mins.get)
        chosen.append(bestK)
        second = sorted(v for K, v in mins.items() if K != bestK)[0]
        gaps_second.append(second - mins[bestK])
        if 2 in mins:
            gaps_k2.append(mins[2] - mins[bestK])
    return {"chosen_K": chosen,
            "median_gap_to_second_best": float(np.median(gaps_second)) if gaps_second else None,
            "median_gap_to_K2": float(np.median(gaps_k2)) if gaps_k2 else None}


def boot_diff(a, b):
    A = np.array(load(a)["summary"]["dU_boot"])
    B = np.array(load(b)["summary"]["dU_boot"])
    d = A - B
    return float(d.mean()), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def main():
    summary = {}
    md = ["# P HMM gain - tables", ""]

    for level, prefix in (("word", "word"), ("glyph", "glyph")):
        rows = table_rows(prefix)
        md.append(md_table(rows, f"{level}-level main runs"))
        md.append("")
        summary[level] = {c: (None if r is None else r) for c, r in rows}
        summary[f"{level}_k_selection"] = {c: k_selection_stats(f"{prefix}-{c}") for c in ALL}

    # shuffle controls
    for level, prefix, label in (("word", "word-Sword", "word level, words shuffled within lines"),
                                ("glyph", "glyph-Sglyph", "glyph level, letters shuffled within words"),
                                ("glyph", "glyph-Sword", "glyph level, words shuffled within lines")):
        rows = table_rows(prefix)
        md.append(md_table(rows, f"{level}-level shuffle control: {label}"))
        md.append("")
        summary[f"{prefix}"] = {c: (None if r is None else r) for c, r in rows}

    # synthetics
    syn = {}
    for name in ("word-SYN-iid", "word-SYN-bigram", "word-SYN-hmm",
                 "glyph-SYN-letters-iid", "glyph-SYN-letters-hmm"):
        j = load(name)
        if j:
            sm = j["summary"]
            syn[name] = {k: sm[k] for k in ("dU", "dB", "G1", "dU_ci99")}
            syn[name]["K"] = sm["k_per_fold"]
    summary["synthetics"] = syn
    md.append("### Known-answer synthetics")
    md.append("")
    for k, v in syn.items():
        md.append(f"- {k}: dU={v['dU']:+.4f} dB={v['dB']:+.4f} G1={v['G1']:+.4f} "
                  f"dU99=[{v['dU_ci99'][0]:+.4f}, {v['dU_ci99'][1]:+.4f}] K={v['K']}")
    md.append("")

    # descriptive runs
    for prefix, title in (("word-cap250", "word level, vocabulary capped at 250 (reference-style)"),
                         ("word-Currier", "word level, Currier split (descriptive)")):
        rows = []
        names = [f"{prefix}-{c}" for c in ALL] if prefix == "word-cap250" else [f"word-CurrierA-ZL", f"word-CurrierB-ZL"]
        for nm in names:
            j = load(nm)
            if j is None:
                continue
            sm = j["summary"]
            rows.append((nm.replace(prefix + "-", ""), {
                "tokens": sm["tokens"], "uni": sm["bits_unigram"], "big": sm["bits_bigram"],
                "hmm": sm["bits_hmm"], "G1": sm["G1"], "dU": sm["dU"], "dB": sm["dB"],
                "dU99": sm["dU_ci99"], "dB99": sm["dB_ci99"], "K": sm["k_per_fold"]}))
        md.append(md_table(rows, title))
        md.append("")
        summary[prefix] = {c: r for c, r in rows}

    # equal-letter sensitivity
    rows = table_rows("glyph-letter90k")
    md.append(md_table(rows, "glyph level, equal-letter matching (90,000 letters)"))
    md.append("")
    summary["glyph-letter90k"] = {c: r for c, r in rows}

    # ---------------------------------------------------------------- decisions
    decisions = {}

    # D0
    d0_word = {
        "abs_dU_iid": abs(syn["word-SYN-iid"]["dU"]) if "word-SYN-iid" in syn else None,
        "dU_hmm": syn["word-SYN-hmm"]["dU"] if "word-SYN-hmm" in syn else None,
        "abs_dB_bigram": abs(syn["word-SYN-bigram"]["dB"]) if "word-SYN-bigram" in syn else None,
    }
    d0_word["pass"] = (d0_word["abs_dU_iid"] is not None and d0_word["abs_dU_iid"] <= 0.01
                       and d0_word["dU_hmm"] >= 0.05 and d0_word["abs_dB_bigram"] <= 0.01)
    d0_glyph = {
        "abs_dU_iid": abs(syn["glyph-SYN-letters-iid"]["dU"]) if "glyph-SYN-letters-iid" in syn else None,
        "dU_hmm": syn["glyph-SYN-letters-hmm"]["dU"] if "glyph-SYN-letters-hmm" in syn else None,
    }
    d0_glyph["pass"] = (d0_glyph["abs_dU_iid"] is not None and d0_glyph["abs_dU_iid"] <= 0.01
                        and d0_glyph["dU_hmm"] >= 0.05)
    decisions["D0"] = {"word": d0_word, "glyph": d0_glyph}

    for level in ("word", "glyph"):
        d = {}
        zl = summary[level].get("ZL")
        it = summary[level].get("IT")
        if zl or it:
            d["D1"] = {
                "ZL_dU": None if zl is None else zl["dU"],
                "ZL_ci99": None if zl is None else zl["dU99"],
                "IT_dU": None if it is None else it["dU"],
                "IT_ci99": None if it is None else it["dU99"],
            }
            d["D1"]["pass"] = bool(zl and it and zl["dU"] > 0.01 and zl["dU99"][0] > 0
                                  and it["dU"] > 0.01 and it["dU99"][0] > 0)
            dus = {c: summary[level][c]["dU"] for c in TEXT if summary[level].get(c)}
            if len(dus) == 4 and zl is not None:
                cls, closest, dist = classify(zl["dU"], dus)
                cls_it, closest_it, _ = classify(it["dU"], dus) if it else (None, None, None)
                d["D2"] = {"class_ZL": cls, "closest_ZL": closest,
                           "distances": {k: round(v, 4) for k, v in dist.items()},
                           "class_IT": cls_it, "closest_IT": closest_it,
                           "final": cls if cls == cls_it else "transcription-dependent"}
            # D3 shuffle gate
            sh = summary["word-Sword"].get("ZL") if level == "word" else summary["glyph-Sglyph"].get("ZL")
            if sh and zl:
                d["D3"] = {"dU_shuffle": sh["dU"], "dU_real": zl["dU"],
                           "ratio": sh["dU"] / zl["dU"] if zl["dU"] else None,
                           "pass": bool(sh["dU"] <= 0.01 and zl["dU"] and sh["dU"] <= 0.25 * zl["dU"])}
            d["D4"] = {
                "ZL_dB": None if zl is None else zl["dB"],
                "ZL_dB_ci99": None if zl is None else zl["dB99"],
                "pass": bool(zl and zl["dB"] > 0 and zl["dB99"][0] > 0),
            }
        decisions[level] = d

    # cross-corpus differences (ZL vs each control)
    diffs = {}
    for level, prefix in (("word", "word"), ("glyph", "glyph")):
        if not load(f"{prefix}-ZL"):
            continue
        for c in TEXT:
            if load(f"{prefix}-{c}"):
                m, lo, hi = boot_diff(f"{prefix}-ZL", f"{prefix}-{c}")
                diffs[f"{level}:{c}"] = {"mean": m, "ci95": [lo, hi]}
    decisions["cross_corpus_dU"] = diffs
    summary["decisions"] = decisions

    (DATA / "summary.json").write_text(json.dumps(summary, indent=1))
    (DATA / "tables.md").write_text("\n".join(md))
    print("\n".join(md[-60:]))
    print(json.dumps(decisions, indent=1)[:4000])


if __name__ == "__main__":
    main()
