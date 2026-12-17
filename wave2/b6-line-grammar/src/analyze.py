"""B6 line-grammar analysis: position tables, effect sizes and controls.

Usage: python3 analyze.py [--quick] [--shuffle N] [--markov N] [--selfcite N]
Writes tables and summaries into ../data/.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = 20261216


def load_lines(name):
    recs = []
    with open(DATA / name, encoding="utf-8") as fh:
        for line in fh:
            recs.append(json.loads(line))
    return recs


def summarize(table):
    es = lib.chi2_table(table)
    mi, h, nmi = lib.nmi(table)
    es.update({"MI": mi, "H_suffix": h, "NMI": nmi})
    return es


def save_table(path, table, row_names, col_names):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("suffix," + ",".join(col_names) + ",total\n")
        for i, r in enumerate(row_names):
            cells = [int(x) for x in table[i]]
            fh.write(r + "," + ",".join(map(str, cells)) + "," + str(sum(cells)) + "\n")
        totals = table.sum(0)
        fh.write("total," + ",".join(str(int(x)) for x in totals) + "," +
                 str(int(table.sum())) + "\n")


def control_effects(g):
    """V of the three tables plus line-final ORs for one generated corpus."""
    t1 = lib.position_counts(g)
    t2 = lib.firstword_counts(g)
    t3 = lib.position_counts(lib.continuation_only(g))
    return {
        "V_pos": lib.chi2_table(t1)["V"],
        "V_first": lib.chi2_table(t2)["V"],
        "V_cont": lib.chi2_table(t3)["V"],
        "OR": lib.line_final_odds_ratios(t1).tolist(),
    }


def run_controls(lines, seed_words, n_shuf, n_mark, n_self):
    rng = np.random.default_rng(SEED)
    out = {"shuffle": [], "markov": [], "selfcite": []}
    for _ in range(n_shuf):
        out["shuffle"].append(control_effects(lib.gen_shuffle(lines, rng)))
    for _ in range(n_mark):
        out["markov"].append(control_effects(lib.gen_markov(lines, rng)))
    for _ in range(n_self):
        out["selfcite"].append(control_effects(lib.gen_selfcite(lines, rng, seed_words)))
    return out


def bootstrap_or(lines, n_boot=2000, seed=SEED):
    """Line-resampled bootstrap of the 10 line-final odds ratios."""
    mats = []
    for rec in lines:
        toks = rec["tokens"]
        n = len(toks)
        if n < 5:
            continue
        m = np.zeros((len(lib.CLASSES), len(lib.POSITIONS)))
        for i, w in enumerate(toks):
            if not lib.is_clean(w):
                continue
            m[lib.CIDX[lib.suffix_class(w)], lib.PIDX[lib.position_class(i, n)]] += 1
        mats.append(m)
    mats = np.array(mats)
    rng = np.random.default_rng(seed)
    L = len(mats)
    out = np.empty((n_boot, len(lib.CLASSES)))
    for b in range(n_boot):
        idx = rng.integers(0, L, L)
        out[b] = lib.line_final_odds_ratios(mats[idx].sum(0))
    return out


def range_of(runs, key, field=None):
    vals = np.array([r[key] if field is None else r[key][field] for r in runs])
    vals = vals[~np.isnan(vals)]
    if vals.size == 0:
        return {"min": float("nan"), "max": float("nan"),
                "p50": float("nan"), "p99": float("nan")}
    return {"min": float(vals.min()), "max": float(vals.max()),
            "p50": float(np.percentile(vals, 50)),
            "p99": float(np.percentile(vals, 99))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--shuffle", type=int, default=1000)
    ap.add_argument("--markov", type=int, default=200)
    ap.add_argument("--selfcite", type=int, default=200)
    ap.add_argument("--boot", type=int, default=2000)
    args = ap.parse_args()
    if args.quick:
        args.shuffle, args.markov, args.selfcite, args.boot = 20, 5, 5, 200

    lines_zl = load_lines("lines_zl.jsonl")
    lines_it = load_lines("lines_it.jsonl")

    t1 = lib.position_counts(lines_zl)
    t2 = lib.firstword_counts(lines_zl)
    t3 = lib.position_counts(lib.continuation_only(lines_zl))
    t4 = lib.position_counts(lines_it)

    save_table(DATA / "t1_position_suffix_ZL.csv", t1, lib.CLASSES, lib.POSITIONS)
    save_table(DATA / "t2_firstword_ZL.csv", t2, lib.CLASSES, ["paragraph_initial", "continuation"])
    save_table(DATA / "t3_continuation_ZL.csv", t3, lib.CLASSES, lib.POSITIONS)
    save_table(DATA / "t4_position_suffix_IT.csv", t4, lib.CLASSES, lib.POSITIONS)

    res = lib.residuals(t1)
    with open(DATA / "residuals_T1_ZL.csv", "w", encoding="utf-8") as fh:
        fh.write("suffix," + ",".join(lib.POSITIONS) + "\n")
        for i, c in enumerate(lib.CLASSES):
            fh.write(c + "," + ",".join(f"{res[i, j]:.3f}" for j in range(len(lib.POSITIONS))) + "\n")

    summary = {
        "T1_ZL": summarize(t1),
        "T2_ZL": summarize(t2),
        "T3_ZL": summarize(t3),
        "T4_IT": summarize(t4),
    }

    seed_words = []
    for r in lines_zl:
        for w in r["tokens"]:
            if lib.is_clean(w) and w not in seed_words:
                seed_words.append(w)
                if len(seed_words) == 200:
                    break
        if len(seed_words) == 200:
            break
    print("controls on ZL:", args.shuffle, "shuffle,", args.markov, "markov,",
          args.selfcite, "selfcite", flush=True)
    ctl = run_controls(lines_zl, seed_words, args.shuffle, args.markov, args.selfcite)

    with open(DATA / "controls_V.csv", "w", encoding="utf-8") as fh:
        fh.write("generator,run,V_pos,V_first,V_cont\n")
        for gen in ("shuffle", "markov", "selfcite"):
            for i, r in enumerate(ctl[gen]):
                fh.write(f"{gen},{i},{r['V_pos']:.6f},{r['V_first']:.6f},{r['V_cont']:.6f}\n")

    ctl_ranges = {gen: {k: range_of(ctl[gen], k) for k in ("V_pos", "V_first", "V_cont")}
                  for gen in ctl}

    # IT shuffle control (for T4 GRAMMAR rule)
    rng = np.random.default_rng(SEED + 1)
    it_shuf = [lib.chi2_table(lib.position_counts(lib.gen_shuffle(lines_it, rng)))["V"]
               for _ in range(args.shuffle)]
    it_shuf = np.array(it_shuf)

    # per-suffix line-final ORs with bootstrap CI and generator ranges
    boot = bootstrap_or(lines_zl, n_boot=args.boot)
    or_obs = lib.line_final_odds_ratios(t1)
    or_lo = np.percentile(boot, 0.25, axis=0)
    or_hi = np.percentile(boot, 99.75, axis=0)
    gen_or = {gen: np.array([r["OR"] for r in ctl[gen]]) for gen in ctl}
    per_suffix = []
    for i, c in enumerate(lib.CLASSES):
        row = {
            "suffix": c,
            "n_last": int(t1[i, lib.PIDX["last"]]),
            "n_middle": int(t1[i, lib.PIDX["middle"]]),
            "OR": float(or_obs[i]),
            "ci_lo": float(or_lo[i]),
            "ci_hi": float(or_hi[i]),
        }
        ok_ci = (or_lo[i] > 1) or (or_hi[i] < 1)
        out_gen = True
        for gen in ("shuffle", "markov", "selfcite"):
            vals = gen_or[gen][:, i]
            vals = vals[~np.isnan(vals)]
            row[f"{gen}_min"] = float(vals.min())
            row[f"{gen}_max"] = float(vals.max())
            if vals.min() <= or_obs[i] <= vals.max():
                out_gen = False
        row["confirmed"] = bool(ok_ci and out_gen)
        per_suffix.append(row)
    with open(DATA / "per_suffix_OR_ZL.csv", "w", encoding="utf-8") as fh:
        keys = list(per_suffix[0].keys())
        fh.write(",".join(keys) + "\n")
        for row in per_suffix:
            fh.write(",".join(str(row[k]) for k in keys) + "\n")

    # exploratory Currier A/B split
    ab = {}
    for lang in ("A", "B"):
        sub = [r for r in lines_zl if r["lang"] == lang]
        ab[lang] = {"lines": len(sub), "V_pos": lib.chi2_table(lib.position_counts(sub))["V"],
                    "N": int(lib.position_counts(sub).sum())}

    summary["controls"] = ctl_ranges
    summary["IT_shuffle_V_pos"] = {"max": float(it_shuf.max()),
                                   "p99": float(np.percentile(it_shuf, 99)),
                                   "p50": float(np.percentile(it_shuf, 50))}
    summary["per_suffix"] = per_suffix
    summary["exploratory_AB"] = ab
    summary["settings"] = vars(args)
    with open(DATA / "summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    for k in ("T1_ZL", "T2_ZL", "T3_ZL", "T4_IT"):
        s = summary[k]
        print(f"{k}: N={s['N']:.0f} V={s['V']:.4f} NMI={s['NMI']:.4f} chi2={s['chi2']:.1f} p={s['p']:.3g}")
    for gen in ("shuffle", "markov", "selfcite"):
        print(gen, {k: round(v["max"], 4) for k, v in ctl_ranges[gen].items()})
    print("IT shuffle V max", round(float(it_shuf.max()), 4))
    print("confirmed suffixes:", [r["suffix"] for r in per_suffix if r["confirmed"]])


if __name__ == "__main__":
    main()
