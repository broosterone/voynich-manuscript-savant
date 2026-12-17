#!/usr/bin/env python3
"""Q32 analysis: absence-of-duplicates control and boundary-annotation independence.

Reads only shared/read-only data; writes only inside wave14/q32/data/.
Implements the pre-registered tests A-D of PRE-REGISTRATION.md.
"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data")
ROOT = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16"
CODEX = os.path.join(ROOT, "codex-src", "encre-seule")

sys.path.insert(0, HERE)
from ivtff import parse_file  # noqa: E402

os.makedirs(OUT, exist_ok=True)


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def auc(pos, neg):
    """Mann-Whitney AUC, ties counted 1/2. Returns None if a class is empty."""
    if not pos or not neg:
        return None
    allv = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg])
    # average ranks
    ranks = {}
    i = 0
    rank_sum_pos = 0.0
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1][0] == allv[i][0]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            if allv[k][1] == 1:
                rank_sum_pos += avg
        i = j + 1
    n1, n0 = len(pos), len(neg)
    return (rank_sum_pos - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def band(a):
    if a is None:
        return "undefined"
    if a < 0.60:
        return "no discrimination"
    if a < 0.70:
        return "weak"
    if a <= 0.85:
        return "moderate"
    return "strong"


def clean_token(t):
    if not t or "?" in t or t.startswith("@"):
        return False
    return len(t) >= 3


def hamming1(a, b):
    if len(a) != len(b):
        return False
    d = 0
    for x, y in zip(a, b):
        if x != y:
            d += 1
            if d > 1:
                return False
    return d == 1


def dup_stats(tokens_by_line):
    """Per page: existence and counts of exact / near pairs, line and page level."""
    exact_line = near_line = exact_page = near_page = 0
    exact_line_pairs = near_line_pairs = 0
    page_tokens = []
    for line in sorted(tokens_by_line):
        toks = [t for t in tokens_by_line[line] if clean_token(t)]
        page_tokens.extend(toks)
        c = Counter(toks)
        for v in c.values():
            if v >= 2:
                exact_line = 1
                exact_line_pairs += v * (v - 1) // 2
        for i in range(len(toks)):
            for j in range(i + 1, len(toks)):
                if hamming1(toks[i], toks[j]):
                    near_line = 1
                    near_line_pairs += 1
    c = Counter(page_tokens)
    for v in c.values():
        if v >= 2:
            exact_page = 1
    for i in range(len(page_tokens)):
        for j in range(i + 1, len(page_tokens)):
            if hamming1(page_tokens[i], page_tokens[j]):
                near_page = 1
                break
        if near_page:
            break
    return dict(exact_line=exact_line, near_line=near_line,
                exact_page=exact_page, near_page=near_page,
                exact_line_pairs=exact_line_pairs,
                near_line_pairs=near_line_pairs,
                n_tokens=len(page_tokens))


def boundary_positions(tokens):
    pos = set()
    acc = 0
    for t in tokens[:-1]:
        acc += len(t)
        pos.add(acc)
    return pos


def merge_split(bzl, bit):
    """Net merges/splits between two boundary sets over a common string."""
    common = sorted(bzl & bit)
    edges = [0] + common + [None]  # None = end
    merges = splits = 0
    affected = 0
    for a, b in zip(edges[:-1], edges[1:]):
        # interval (a, b): count ZL and IT boundaries strictly inside
        if b is None:
            hi = 10 ** 18
        else:
            hi = b
        k = sum(1 for x in bzl if a < x < hi) + 1
        m = sum(1 for x in bit if a < x < hi) + 1
        if k != m:
            affected += 1
        merges += max(0, k - m)
        splits += max(0, m - k)
    return merges, splits, affected


def main():
    summary = {}

    # ---------- load Codex tables ----------
    inv = read_csv(os.path.join(CODEX, "inventory.csv"))
    transfer = [r for r in inv if r["subset"] == "transfer"]
    inv_by_page = {r["page"]: r for r in inv}
    cases = [r for r in read_csv(os.path.join(CODEX, "resultats", "cases.csv"))
             if r["subset"] == "transfer"]
    calib = read_csv(os.path.join(CODEX, "resultats", "calibration.csv"))
    with open(os.path.join(CODEX, "resultats", "transfer.json"), encoding="utf-8") as fh:
        transfer_json = json.load(fh)

    summary["inventory"] = {
        n: sum(1 for r in inv if r["subset"] == n)
        for n in sorted({r["subset"] for r in inv})}
    summary["transfer_views"] = len(transfer)
    summary["cases_transfer_rows"] = len(cases)
    summary["reference_possible_transfer_json"] = transfer_json["reference_possible"]

    # ---------- A. Omniglot calibration replication ----------
    A = {}
    for cond in ("unique", "new_trace", "same_trace"):
        rows = [r for r in calib if r["condition"] == cond]
        A[cond] = {
            "n_alphabets": len(rows),
            "prediction": dict(Counter(r["prediction"] for r in rows)),
            "geometry": dict(Counter(r["geometry"] for r in rows)),
        }
    summary["A_calibration"] = A

    # ---------- B. absence-control audit ----------
    ref = [int(r["reference_pairs"]) for r in cases]
    B = {}
    B["n_views"] = len(cases)
    B["n_ref_positive"] = sum(1 for x in ref if x > 0)
    B["n_ref_zero"] = sum(1 for x in ref if x == 0)
    B["reference_pairs_sum"] = sum(ref)
    B["ref_zero_pair_outcomes"] = dict(Counter(r["pair"] for r in cases if int(r["reference_pairs"]) == 0))
    B["ref_zero_geometry_outcomes"] = dict(Counter(r["geometry"] for r in cases if int(r["reference_pairs"]) == 0))
    B["ref_pos_pair_outcomes"] = dict(Counter(r["pair"] for r in cases if int(r["reference_pairs"]) > 0))
    for metric in ("score", "similarity"):
        pos = [float(r[metric]) for r in cases if int(r["reference_pairs"]) > 0]
        neg = [float(r[metric]) for r in cases if int(r["reference_pairs"]) == 0]
        a = auc(pos, neg)
        B[f"auc_ref_{metric}"] = {"auc": a, "band": band(a), "n_pos": len(pos), "n_neg": len(neg)}
    adj = [r for r in cases if r["pair"] in ("exact", "different")]
    for metric in ("score", "similarity"):
        pos = [float(r[metric]) for r in adj if r["pair"] == "exact"]
        neg = [float(r[metric]) for r in adj if r["pair"] == "different"]
        a = auc(pos, neg)
        B[f"auc_exact_vs_different_{metric}"] = {"auc": a, "band": band(a),
                                                 "n_exact": len(pos), "n_different": len(neg)}
    # reading-pair identity vs outcome, from cases.csv positions/readings
    B["pair_outcome_counts"] = dict(Counter(r["pair"] for r in cases))
    summary["B_absence_audit"] = B

    # ---------- C/D. shared transcriptions ----------
    zl = parse_file(os.path.join(ROOT, "ZL3b-n.txt"), "ZL", lowercase=True)
    it = parse_file(os.path.join(ROOT, "IT2a-n.txt"), "IT", lowercase=True)
    gc = parse_file(os.path.join(ROOT, "GC2a-n.txt"), "GC", lowercase=False)

    pages = [r["page"] for r in transfer]
    unmatched = [p for p in pages if p not in zl["pages"] or p not in it["pages"]]
    pages_ok = [p for p in pages if p not in unmatched]

    # C. duplicate reference
    per_view = []
    for p in pages_ok:
        z = dup_stats({ln: rec["tokens"] for ln, rec in zl["pages"][p]["lines"].items()})
        i = dup_stats({ln: rec["tokens"] for ln, rec in it["pages"][p]["lines"].items()})
        g = None
        if p in gc["pages"]:
            g = dup_stats({ln: rec["tokens"] for ln, rec in gc["pages"][p]["lines"].items()})
        per_view.append(dict(page=p, **{f"zl_{k}": v for k, v in z.items()},
                            **{f"it_{k}": v for k, v in i.items()},
                            **({f"gc_{k}": v for k, v in g.items()} if g else {})))
    with open(os.path.join(OUT, "duplicates_per_view.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(per_view[0].keys()))
        w.writeheader()
        w.writerows(per_view)

    def both(level, kind):
        return sum(1 for r in per_view if r[f"zl_{kind}_{level}"] and r[f"it_{kind}_{level}"])

    C = {
        "n_views_matched": len(pages_ok),
        "unmatched_pages": unmatched,
        "exact_line_both": both("line", "exact"),
        "exact_page_both": both("page", "exact"),
        "near_line_both": both("line", "near"),
        "near_page_both": both("page", "near"),
        "exact_line_zl": sum(1 for r in per_view if r["zl_exact_line"]),
        "exact_line_it": sum(1 for r in per_view if r["it_exact_line"]),
        "exact_page_zl": sum(1 for r in per_view if r["zl_exact_page"]),
        "exact_page_it": sum(1 for r in per_view if r["it_exact_page"]),
        "reference_possible": transfer_json["reference_possible"],
    }
    pure_absent = [r["page"] for r in per_view
                   if not r["zl_exact_page"] and not r["it_exact_page"]
                   and not r["zl_near_page"] and not r["it_near_page"]]
    C["text_pure_absence_views"] = len(pure_absent)
    C["text_pure_absence_pages"] = pure_absent
    case_by_page = {r["page"]: r for r in cases}
    C["text_pure_absence_pair_outcomes"] = dict(Counter(
        case_by_page[p]["pair"] for p in pure_absent if p in case_by_page))
    # C2/C3 cross-tab: reference stratum (cases.csv) x transcription duplicate status
    dup_by_page = {r["page"]: r for r in per_view}
    cross = {}
    for stratum in ("ref_zero", "ref_pos"):
        rows = [r for r in cases
                if ((int(r["reference_pairs"]) == 0) == (stratum == "ref_zero"))
                and r["page"] in dup_by_page]
        cross[stratum] = {
            "n_matched": len(rows),
            "exact_line_both": sum(1 for r in rows if dup_by_page[r["page"]]["zl_exact_line"] and dup_by_page[r["page"]]["it_exact_line"]),
            "exact_page_both": sum(1 for r in rows if dup_by_page[r["page"]]["zl_exact_page"] and dup_by_page[r["page"]]["it_exact_page"]),
            "near_page_both": sum(1 for r in rows if dup_by_page[r["page"]]["zl_near_page"] and dup_by_page[r["page"]]["it_near_page"]),
            "pure_absent": sum(1 for r in rows if not dup_by_page[r["page"]]["zl_exact_page"] and not dup_by_page[r["page"]]["it_exact_page"]
                               and not dup_by_page[r["page"]]["zl_near_page"] and not dup_by_page[r["page"]]["it_near_page"]),
        }
    C["ref_strata_vs_duplicates"] = cross
    summary["C_duplicates"] = C

    # D. boundary independence ZL vs IT
    lines = []
    n_paired = 0
    for p in pages_ok:
        zlines = zl["pages"][p]["lines"]
        ilines = it["pages"][p]["lines"]
        for ln in sorted(set(zlines) & set(ilines)):
            zt = zlines[ln]["tokens"]
            itk = ilines[ln]["tokens"]
            if len(zt) < 2 or len(itk) < 2:
                continue
            n_paired += 1
            zs = "".join(zt)
            is_ = "".join(itk)
            if zs != is_:
                continue
            bz = boundary_positions(zt)
            bi = boundary_positions(itk)
            m, s, aff = merge_split(bz, bi)
            union = bz | bi
            jac = 1.0 - (len(bz & bi) / len(union)) if union else 0.0
            lines.append(dict(page=p, line=ln, n_zl=len(zt), n_it=len(itk),
                              jaccard_distance=jac, merges=m, splits=s,
                              intervals_affected=aff,
                              identical=0 if bz != bi else 1))
    with open(os.path.join(OUT, "boundary_lines.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lines[0].keys()))
        w.writeheader()
        w.writerows(lines)

    n = len(lines)
    diff = sum(1 for r in lines if not r["identical"])
    D = {
        "n_paired_lines_ge2_tokens": n_paired,
        "n_char_identical_paired_lines": n,
        "frac_char_identical": n / n_paired if n_paired else None,
        "n_identical_boundaries": n - diff,
        "n_different_boundaries": diff,
        "frac_different": diff / n if n else None,
        "mean_jaccard_distance": sum(r["jaccard_distance"] for r in lines) / n if n else None,
        "lines_with_merge": sum(1 for r in lines if r["merges"] > 0),
        "lines_with_split": sum(1 for r in lines if r["splits"] > 0),
        "total_merges": sum(r["merges"] for r in lines),
        "total_splits": sum(r["splits"] for r in lines),
        "total_tokens_zl": sum(r["n_zl"] for r in lines),
        "total_tokens_it": sum(r["n_it"] for r in lines),
    }
    # D3: GC token counts per shared locus line
    gc_ratio = []
    for p in pages_ok:
        if p not in gc["pages"]:
            continue
        zlines = zl["pages"][p]["lines"]
        ilines = it["pages"][p]["lines"]
        glines = gc["pages"][p]["lines"]
        for ln in sorted(set(zlines) & set(glines)):
            gc_ratio.append((len(glines[ln]["tokens"]), len(zlines[ln]["tokens"])))
    D["gc_vs_zl_lines"] = len(gc_ratio)
    D["gc_tokens_total"] = sum(a for a, b in gc_ratio)
    D["zl_tokens_total"] = sum(b for a, b in gc_ratio)
    D["gc_zl_token_ratio"] = (sum(a for a, b in gc_ratio) / sum(b for a, b in gc_ratio)) if gc_ratio else None
    zl_tok = sum(len(r["tokens"]) for p in zl["pages"].values() for r in p["lines"].values())
    it_tok = sum(len(r["tokens"]) for p in it["pages"].values() for r in p["lines"].values())
    gc_tok = sum(len(r["tokens"]) for p in gc["pages"].values() for r in p["lines"].values())
    zl_ln = sum(1 for p in zl["pages"].values() for r in p["lines"].values())
    it_ln = sum(1 for p in it["pages"].values() for r in p["lines"].values())
    gc_ln = sum(1 for p in gc["pages"].values() for r in p["lines"].values())
    D["mean_tokens_per_line"] = {"ZL": zl_tok / zl_ln, "IT": it_tok / it_ln, "GC": gc_tok / gc_ln}
    summary["D_boundaries"] = D

    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
