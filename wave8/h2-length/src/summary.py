"""H2 length control - summary tables from data/*.json."""
import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / "data"
NAMES = ["ZL", "IT", "LATIN", "ITALIAN", "NAIBBE", "TIMM"]


def fmt(x, nd=4):
    return "n/a" if x is None else ("%." + str(nd) + "f") % x


def main():
    rows = []
    for n in NAMES:
        d = json.load(open(DATA / ("res_%s_5.json" % n)))
        w, g, L = d["word"], d["glyph"], d["length"]
        rows.append({
            "corpus": n, "pairs": d["n_pairs"], "V": d["V_pooled"],
            "wMI": w["MI"], "wDM": w["Delta"],
            "wcCMI": w["CMI_coarse"], "wcNull": w["CMI_coarse_null_mean"],
            "wcD": w["CMI_coarse_Delta"], "wcr": w["CMI_coarse_share_residual"],
            "wcP": w["CMI_coarse_p"],
            "weCMI": w["CMI_exact"], "weNull": w["CMI_exact_null_mean"],
            "weD": w["CMI_exact_Delta"], "wer": w["CMI_exact_share_residual"],
            "weP": w["CMI_exact_p"],
            "gS": g["S_dep"], "gDM": g["Delta"],
            "gcCMI": g["CMI_coarse"], "gcNull": g["CMI_coarse_null_mean"],
            "gcD": g["CMI_coarse_Delta"], "gcr": g["CMI_coarse_share_residual"],
            "gcP": g["CMI_coarse_p"],
            "geCMI": g["CMI_exact"], "geNull": g["CMI_exact_null_mean"],
            "geD": g["CMI_exact_Delta"], "ger": g["CMI_exact_share_residual"],
            "geP": g["CMI_exact_p"],
            "iLL": L["I_LxLy_exact"], "iLLnull": L["null_mean"], "iLLD": L["Delta"],
            "HL": L["H_Lx"],
        })
    lines = []
    lines.append("## Word level (X = word i, Y = word i+1, pooled V)")
    lines.append("| corpus | pairs | V | MI | Delta_MI | CMI coarse | cell null | Delta_CMI | r | p | CMI exact | cell null | Delta_CMI | r | p |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        lines.append("| %s | %d | %d | %.4f | %.4f | %.4f | %.4f | %.4f | %.3f | %.3f | %.4f | %.4f | %.4f | %.3f | %.3f |" % (
            r["corpus"], r["pairs"], r["V"], r["wMI"], r["wDM"],
            r["wcCMI"], r["wcNull"], r["wcD"], r["wcr"], r["wcP"],
            r["weCMI"], r["weNull"], r["weD"], r["wer"], r["weP"]))
    lines.append("")
    lines.append("## Glyph-boundary level (A = last glyph of word i, B = first glyph of word i+1; E1 S_dep)")
    lines.append("| corpus | S_dep | Delta_dep | CMI exact | cell null | Delta_CMI | r | p | CMI coarse | cell null | Delta_CMI | r | p |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        lines.append("| %s | %.4f | %.4f | %.4f | %.4f | %.4f | %.3f | %.3f | %.4f | %.4f | %.4f | %.3f | %.3f |" % (
            r["corpus"], r["gS"], r["gDM"],
            r["geCMI"], r["geNull"], r["geD"], r["ger"], r["geP"],
            r["gcCMI"], r["gcNull"], r["gcD"], r["gcr"], r["gcP"]))
    lines.append("")
    lines.append("## Adjacent-length dependence")
    lines.append("| corpus | H(L) | I(L_i; L_i+1) | shuffle null | Delta |")
    lines.append("|---|---|---|---|---|")
    for r in rows:
        lines.append("| %s | %.3f | %.4f | %.4f | %.4f |" % (
            r["corpus"], r["HL"], r["iLL"], r["iLLnull"], r["iLLD"]))
    # secondary
    sec = json.load(open(DATA / "secondary_5.json"))
    lines.append("")
    lines.append("## Secondary: length vs suffix / edge glyphs (slots, n>=5)")
    lines.append("| corpus | slots | H(L) | I(L;S2) | Delta | NMI | I(L;first) | I(L;last) | H(w|L)/H(w) |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for n in NAMES:
        v = sec[n]
        s, f, l, q = v["suffix2"], v["first_glyph"], v["last_glyph"], v["vocab"]
        lines.append("| %s | %d | %.3f | %.4f | %.4f | %.4f | %.4f | %.4f | %.3f |" % (
            n, v["n_slots"], v["H_L"], s["MI"], s["Delta"], s["NMI_H_S"],
            f["MI"], l["MI"], q["ratio"]))
    lines.append("")
    lines.append("Pair-level length information at the boundary (data-processing bound on what length can explain):")
    for n in NAMES:
        v = sec[n]
        lines.append("- %s: I(A;Lx) Delta %.4f, I(B;Ly) Delta %.4f" % (
            n, v["pair_last_vs_Lx"]["Delta"], v["pair_first_vs_Ly"]["Delta"]))
    lines.append("")
    lines.append("B6 EVA suffix classes (ZL/IT):")
    for n in ("ZL", "IT"):
        b = sec[n]["suffix_B6"]
        lines.append("- %s: I(L;S_B6) = %.4f bits, Delta %.4f, NMI %.4f, H(S) %.3f" % (
            n, b["MI"], b["Delta"], b["NMI_H_S"], b["H_S"]))
    val = json.load(open(DATA / "validate.json"))
    lines.append("")
    lines.append("## Known-answer validation")
    lines.append("| synthetic | expected | word Delta_MI | word Delta_CMI c | word Delta_CMI e | word r c | word r e | glyph Delta_dep | glyph Delta_CMI e |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for k, v in val.items():
        w = v["result"]["word"]
        g = v["result"]["glyph"]
        lines.append("| %s | %s | %.4f | %.4f | %.4f | %.3f | %.3f | %.4f | %.4f |" % (
            k, v["expect"], w["Delta"], w["CMI_coarse_Delta"], w["CMI_exact_Delta"],
            w["CMI_coarse_share_residual"], w["CMI_exact_share_residual"],
            g["Delta"], g["CMI_exact_Delta"]))
    text = "\n".join(lines)
    (DATA / "summary.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
