#!/usr/bin/env python3
"""H1: render results.json into data/summary.md with pre-registered verdicts."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
MARGIN = {"sdep": 0.01, "register": 0.02, "nmi3": 0.003, "h2": 0.05}


def verdict(obs, gen, margin):
    d = gen - obs
    if abs(d) <= margin:
        return "REPRODUCED", d
    return ("UNDER-EXPLAINED" if d < 0 else "OVERSHOOT"), d


def get(d, *keys, default=np.nan):
    for k in keys:
        if not isinstance(d, dict) or k not in d:
            return default
        d = d[k]
    return d


def spearman(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)

    def rank(v):
        o = np.argsort(v, kind="stable")
        r = np.empty(len(v))
        r[o] = np.arange(len(v))
        # average ties
        for val in np.unique(v):
            idx = np.flatnonzero(v == val)
            if len(idx) > 1:
                r[idx] = r[idx].mean()
        return r

    rx, ry = rank(x), rank(y)
    return float(np.corrcoef(rx, ry)[0, 1])


def main():
    res = json.load(open(DATA / "results.json"))
    out = []
    w = out.append
    w(f"# H1 results summary\n")
    w(f"R = {res['meta']['R']} replicates; seed {res['meta']['seed']}; "
      f"{res['meta']['nperm_gen']} permutations per generated replicate, "
      f"{res['meta']['nperm_obs']} for observed texts.\n")

    for name in ("ZL", "IT"):
        obs = res["observed"][name]
        w(f"## {name}\n")
        w("| statistic | observed | generator | mean | 95% interval | diff | verdict |")
        w("|---|---|---|---|---|---|---|")
        rows = [
            ("register V", get(obs, "register", "V"), "register_V", MARGIN["register"]),
            ("register NMI", get(obs, "register", "NMI"), "register_NMI", None),
            ("last-vs-middle V", get(obs, "register", "V_last_middle"), "register_V_last_middle", None),
            ("pos NMI (3 cl.)", get(obs, "pos_nmi3", "NMI"), "pos_nmi3", MARGIN["nmi3"]),
            ("S_dep (bits)", get(obs, "sdep", "delta"), "sdep_delta", MARGIN["sdep"]),
            ("h2 (bits)", get(obs, "h2"), "h2", MARGIN["h2"]),
        ]
        for label, o, key, margin in rows:
            for mode, gen in res["generated"][name].items():
                m = gen[key]["mean"]
                lo, hi = gen[key]["p2.5"], gen[key]["p97.5"]
                if margin is not None:
                    v, d = verdict(o, m, margin)
                    dtxt = f"{d:+.4f}"
                else:
                    v, dtxt = "-", f"{m - o:+.4f}"
                w(f"| {label} | {o:.4f} | {mode} | {m:.4f} | [{lo:.4f}, {hi:.4f}] | {dtxt} | {v} |")
        w("")

        # register pattern
        obs_or = obs["register"]["OR_last_middle"]
        w("| suffix | observed OR | " + " | ".join(res["generated"][name]) + " |")
        w("|---|---|" + "---|" * len(res["generated"][name]))
        for suf in obs_or:
            cells = []
            for mode, gen in res["generated"][name].items():
                cells.append(f"{gen['OR_last_middle'][suf]['mean']:.2f}")
            w(f"| {suf} | {obs_or[suf]:.2f} | " + " | ".join(cells) + " |")
        w("")
        w("Spearman rho of log ORs (generated mean vs observed):")
        for mode, gen in res["generated"][name].items():
            x = [np.log(obs_or[s]) for s in obs_or]
            y = [np.log(gen["OR_last_middle"][s]["mean"]) for s in obs_or]
            rho = spearman(x, y)
            pat = "PATTERN-REPRODUCED" if rho >= 0.7 else ("PARTIAL" if rho >= 0.4 else "NOT")
            w(f"- {mode}: rho = {rho:+.3f} ({pat})")
        w("")

        # mean word length by position
        ml = obs["mean_len_by_pos"]
        w("Mean word length by position (observed / generated cut): " +
          ", ".join(f"{p} {ml[p]:.2f}" for p in ml) + "\n")

        if "robustness" in res and name in res["robustness"]:
            w("### Robustness\n")
            w("| run | register V | pos NMI | S_dep | h2 | words/line |")
            w("|---|---|---|---|---|---|")
            for key, val in res["robustness"][name].items():
                if key == "cut_register_no_end":
                    v = val["register_V_no_end"]
                    w(f"| {key} | {v['mean']:.4f} [{v['p2.5']:.4f},{v['p97.5']:.4f}] | | | |")
                    continue
                w(f"| {key} | {val['register_V']['mean']:.4f} | {val['pos_nmi3']['mean']:.4f} | "
                  f"{val['sdep_delta']['mean']:.4f} | {val['h2']['mean']:.4f} | {val['words_per_line']['mean']:.2f} |")
            w("")
        val = res["validation"][name]
        w(f"Validation: unigram TV (1M draws) = {val['uni_unigram_TV_1M']:.4f} "
          f"(top-100 types: {val['uni_unigram_TV_1M_top100']:.4f}); "
          f"SYN-LINK positive control S_dep = {val['syn_link_sdep']['mean']:.4f} "
          f"[{val['syn_link_sdep']['p2.5']:.4f}, {val['syn_link_sdep']['p97.5']:.4f}].\n")

    (DATA / "summary.md").write_text("\n".join(out))
    print("wrote data/summary.md")


if __name__ == "__main__":
    main()
