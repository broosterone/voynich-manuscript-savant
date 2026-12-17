"""Render M4 results as markdown tables and pre-registered verdicts."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
ZL_DEP = 0.180
LATIN_DEP = 0.0318


def cond_table(rec):
    rows = ["| condition | Delta | norm | I_obs | null | H_A | H_B | V_A | V_B | p |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for name, r in rec["conditions"].items():
        rows.append(
            f"| {name} | {r['Delta']:.4f} | {r['normalised']:.4f} | {r['I_obs']:.4f} | "
            f"{r['I_perm_mean']:.4f} | {r['H_A']:.2f} | {r['H_B']:.2f} | {r['units_A']} | "
            f"{r['units_B']} | {r['p_perm']:.3f} |")
    return "\n".join(rows)


def main():
    merged = json.loads((DATA / "results.json").read_text())
    out = []
    ka = merged["known_answers"]
    out.append("### Known answers\n")
    out.append("| corpus | Delta | norm | pairs | p | expected | pass |")
    out.append("|---|---|---|---|---|---|---|")
    out.append(f"| ZL | {ka['ZL']['Delta']:.4f} | {ka['ZL']['normalised']:.4f} | {ka['ZL']['pairs']} | {ka['ZL']['p_perm']:.3f} | 0.180 | {ka['pass_ZL']} |")
    out.append(f"| Latin raw | {ka['LATIN_RAW']['Delta']:.4f} | {ka['LATIN_RAW']['normalised']:.4f} | {ka['LATIN_RAW']['pairs']} | {ka['LATIN_RAW']['p_perm']:.3f} | 0.032 | {ka['pass_LATIN']} |")
    out.append(f"| Timm | {ka['TIMM']['Delta']:.4f} | {ka['TIMM']['normalised']:.4f} | {ka['TIMM']['pairs']} | {ka['TIMM']['p_perm']:.3f} | ~0.005 | - |")
    verdict = {}
    for cname, rec in merged["corpora"].items():
        c = rec["conditions"]
        out.append(f"\n### {cname} ({rec['n_words']} words, {rec['n_lines']} lines)\n")
        out.append(cond_table(rec))
        v4 = [c[f"V4_seed{s}_ALPHA-B"]["Delta"] for s in range(10) if f"V4_seed{s}_ALPHA-B" in c]
        v4_20 = [c[f"V4_seed{s}_ALPHA-20"]["Delta"] for s in range(10) if f"V4_seed{s}_ALPHA-20" in c]
        d_ab = c["V1_ALPHA-B"]["Delta"] - c["V0_ALPHA-B"]["Delta"]
        d_20 = c["V1_ALPHA-20"]["Delta"] - c["V0_ALPHA-20"]["Delta"]
        d_v3 = c["V3_ALPHA-B"]["Delta"] - c["V1_ALPHA-B"]["Delta"]
        boot = rec["bootstrap"].get("V1-V0", {})
        k1 = (d_ab >= 0.02) and boot.get("ci99_lo", -1) > 0
        k2 = c["V1_ALPHA-B"]["Delta"] >= 0.106
        k3 = c["V1_ALPHA-B"]["Delta"] >= 0.148
        spec = c["V1_ALPHA-B"]["Delta"] > float(np.percentile(v4, 99)) if v4 else None
        v = {"D_V1-V0_ALPHA-B": round(d_ab, 4), "boot_ci99": [boot.get("ci99_lo"), boot.get("ci99_hi")],
             "K1_raises": bool(k1), "K2_half_gap": bool(k2), "K3_80pct_gap": bool(k3),
             "V1_gt_V4_99pct": bool(spec) if spec is not None else None,
             "V4_ALPHA-B_range": [round(min(v4), 4), round(max(v4), 4)] if v4 else None,
             "V4_ALPHA-B_mean": round(float(np.mean(v4)), 4) if v4 else None,
             "V4_ALPHA-20_range": [round(min(v4_20), 4), round(max(v4_20), 4)] if v4_20 else None,
             "D_V1-V0_ALPHA-20": round(d_20, 4),
             "robust_ALPHA-20": bool(d_20 >= 0.01 and d_20 > 0),
             "D_V3-V1": round(d_v3, 4),
             "boot_V2-V0": rec["bootstrap"].get("V2-V0"),
             "boot_V3-V1": rec["bootstrap"].get("V3-V1"),
             "gap_fraction_V1": round((c["V1_ALPHA-B"]["Delta"] - LATIN_DEP) / (ZL_DEP - LATIN_DEP), 3)}
        verdict[cname] = v
        out.append("\nVerdicts:\n")
        for k, val in v.items():
            out.append(f"- {k}: {val}")
    out.append("\n### Overall\n")
    ca, au = verdict.get("CAESAR", {}), verdict.get("AUGUSTINE", {})
    supported = bool(ca.get("K1_raises")) and bool(ca.get("robust_ALPHA-20")) and bool(au.get("K1_raises"))
    out.append(f"- Primary supported (K1 CAESAR + ALPHA-20 robustness + AUGUSTINE replication): {supported}")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
