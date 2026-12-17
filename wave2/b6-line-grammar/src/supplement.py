"""B6 supplementary analyses: IT replication of per-suffix ORs, T2 residuals,
and the ending breakdown inside the 'other' class.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def load(name):
    with open(DATA / name, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def main():
    zl = load("lines_zl.jsonl")
    it = load("lines_it.jsonl")
    t1 = lib.position_counts(zl)
    t4 = lib.position_counts(it)
    or_zl = lib.line_final_odds_ratios(t1)
    or_it = lib.line_final_odds_ratios(t4)

    from scipy.stats import spearmanr
    rho, p = spearmanr(np.log(or_zl), np.log(or_it))
    with open(DATA / "replication_OR.csv", "w", encoding="utf-8") as fh:
        fh.write("suffix,OR_ZL,OR_IT,log_ratio\n")
        for i, c in enumerate(lib.CLASSES):
            fh.write(f"{c},{or_zl[i]:.6f},{or_it[i]:.6f},{np.log(or_it[i]/or_zl[i]):.6f}\n")
        fh.write(f"# spearman rho={rho:.4f} p={p:.4g}\n")
    print(f"Spearman log OR ZL vs IT: rho={rho:.4f} p={p:.4g}")

    t2 = lib.firstword_counts(zl)
    res2 = lib.residuals(t2)
    with open(DATA / "t2_residuals_ZL.csv", "w", encoding="utf-8") as fh:
        fh.write("suffix,paragraph_initial,continuation\n")
        for i, c in enumerate(lib.CLASSES):
            fh.write(f"{c},{res2[i, 0]:.3f},{res2[i, 1]:.3f}\n")
    print("T2 residuals (initial):")
    for i, c in enumerate(lib.CLASSES):
        print(f"  {c:6s} init={t2[i,0]:4d} cont={t2[i,1]:4d} r_init={res2[i,0]:6.2f}")

    # ending breakdown inside 'other', position last vs middle
    last_c = Counter()
    mid_c = Counter()
    all_c = Counter()
    n_last = n_mid = n_all = 0
    len_last = len_mid = 0
    for rec in zl:
        toks = rec["tokens"]
        n = len(toks)
        if n < 5:
            continue
        for i, w in enumerate(toks):
            if not lib.is_clean(w):
                continue
            if i == n - 1:
                n_last += 1
                len_last += len(w)
            if i == n - 2:
                pass
            if i == 2 or (i >= 2 and i <= n - 3):
                n_mid += 1
                len_mid += len(w)
            if lib.suffix_class(w) != "other":
                continue
            e = w[-2:] if len(w) >= 2 else w
            all_c[e] += 1
            if i == n - 1:
                last_c[e] += 1
            if 2 <= i <= n - 3:
                mid_c[e] += 1
    rows = []
    for e, c in all_c.most_common(40):
        exp_last = c * n_last / (n_last + n_mid)
        rows.append((e, c, last_c[e], mid_c[e], last_c[e] / exp_last if exp_last else float("nan")))
    with open(DATA / "other_endings_ZL.csv", "w", encoding="utf-8") as fh:
        fh.write("ending2,count_all,count_last,count_middle,last_over_expected\n")
        for r in rows:
            fh.write(",".join(str(x) if not isinstance(x, float) else f"{x:.3f}" for x in r) + "\n")
    print("top 'other' endings (ending, all, last, middle, last/expected):")
    for r in rows[:15]:
        print("  " + ", ".join(str(x) if not isinstance(x, float) else f"{x:.2f}" for x in r))
    print(f"mean word length: last={len_last/n_last:.3f} middle={len_mid/n_mid:.3f}")

    # exploratory Currier A/B split (page header $L)
    ab_rows = []
    for lang in ("A", "B"):
        sub = [r for r in zl if r["lang"] == lang]
        tab = lib.position_counts(sub)
        es = lib.chi2_table(tab)
        ab_rows.append((lang, len(sub), int(tab.sum()), es["V"]))
    with open(DATA / "exploratory_AB.csv", "w", encoding="utf-8") as fh:
        fh.write("language,lines,words,V_pos\n")
        for row in ab_rows:
            fh.write(",".join(str(x) if not isinstance(x, float) else f"{x:.6f}" for x in row) + "\n")
    print("Currier A/B (exploratory):", ab_rows)

    # where does the position effect live? partition the T1 columns
    j = {p: lib.PIDX[p] for p in lib.POSITIONS}
    parts = {
        "all5": t1,
        "no_last": t1[:, [j["first"], j["second"], j["middle"], j["penultimate"]]],
        "no_first": t1[:, [j["second"], j["middle"], j["penultimate"], j["last"]]],
        "last_vs_middle": t1[:, [j["middle"], j["last"]]],
        "first_vs_middle": t1[:, [j["first"], j["middle"]]],
        "second_vs_middle": t1[:, [j["second"], j["middle"]]],
        "penult_vs_middle": t1[:, [j["penultimate"], j["middle"]]],
    }
    with open(DATA / "effect_partition_ZL.csv", "w", encoding="utf-8") as fh:
        fh.write("subset,V,NMI,N\n")
        for name, tab in parts.items():
            es = lib.chi2_table(tab)
            mi, h, nmi = lib.nmi(tab)
            fh.write(f"{name},{es['V']:.6f},{nmi:.6f},{int(tab.sum())}\n")
            print(f"  partition {name:16s} V={es['V']:.4f} NMI={nmi:.4f}")


if __name__ == "__main__":
    main()
