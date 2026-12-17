#!/usr/bin/env python3
"""Validation: reproduce exp16's published Currier B target_ZL values.

Copies extract_subcorpus_layout from exp04 and runs the same 17-signature
evaluator on ZL Currier B odd pages with even-page vocabulary. Compares with
the target_ZL values stored in the published exp16_results.json (JF10R/voynich
commit 648004d).
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ivtff_lite import Corpus, is_clean_eva, load_ivtff  # noqa: E402
from vmetrics import SIGNATURE_KEYS, evaluate_17  # noqa: E402

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
DATA = HERE.parent / "data"

PUBLISHED_B = {
    "1_immed_rep_ratio": 1.496, "2_adj_edit12_excess_pp": 1.4,
    "3_intra_line_seam_bits": 0.2416, "4a_post_break_q_after_y": 0.0758,
    "4b_pre_break_len_diff": -0.937, "5_line_start_dys_rate": 0.4786,
    "6a_full_line_last_len_diff": -0.627, "6b_line_end_m_rate": 0.2146,
    "7_peeled_core_lag1_bits": 0.0377, "8_mean_word_len": 5.089,
    "9_char_cond_entropy_bits": 1.9863, "10_type_token_ratio": 0.2477,
    "11_hapax_type_share": 0.6716, "12a_hollow_mid_6_20_share": 0.1772,
    "12b_core_gt20_share": 0.5005, "13_hapax_mid_to_edge_ratio": 0.497,
    "14_cross_half_type_exist": 0.3976,
}


def extract_subcorpus_layout(corpus: Corpus, lang_filter: str):
    pages_map: dict[str, list[dict]] = defaultdict(list)
    order: list[str] = []
    for loc in corpus.loci:
        if not loc.is_para:
            continue
        meta = corpus.pages_meta.get(loc.page, {})
        if meta.get("L") != lang_filter:
            continue
        toks = [t for t in loc.tokens if is_clean_eva(t.word)]
        if not toks:
            continue
        if loc.page not in pages_map:
            order.append(loc.page)
        break_after = {i for i, t in enumerate(toks) if t.before_break}
        pages_map[loc.page].append({
            "words": [t.word for t in toks],
            "is_para_start": loc.is_para_start,
            "is_para_end": loc.is_para_end,
            "break_after": sorted(break_after),
        })
    even = [{"page": p, "lines": pages_map[p]} for idx, p in enumerate(order) if idx % 2 == 0]
    odd = [{"page": p, "lines": pages_map[p]} for idx, p in enumerate(order) if idx % 2 == 1]
    return even, odd


def main() -> None:
    zl = load_ivtff(SHARED / "ZL3b-n.txt")
    even, odd = extract_subcorpus_layout(zl, "B")
    even_vocab = {w for pg in even for ln in pg["lines"] for w in ln["words"]}
    pages = [{"lines": [ln["words"] for ln in pg["lines"]],
              "breaks": [ln["break_after"] for ln in pg["lines"]],
              "para_end": [ln["is_para_end"] for ln in pg["lines"]]} for pg in odd]
    mine = evaluate_17(pages, even_vocab, random.Random(20261214), line_junction_4a=False)
    out = {"odd_pages": len(odd), "n_odd_tokens": sum(len(ln["words"]) for pg in odd for ln in pg["lines"])}
    rows = []
    for k in SIGNATURE_KEYS:
        pub = PUBLISHED_B[k]
        d = mine[k] - pub
        rows.append({"signature": k, "mine": mine[k], "published": pub, "diff": round(d, 4),
                     "rel": round(abs(d) / max(1e-9, abs(pub)), 3)})
    out["rows"] = rows
    out["max_abs_diff_non_shuffle"] = max(
        (r["diff"] for r in rows
         if r["signature"] not in ("1_immed_rep_ratio", "2_adj_edit12_excess_pp",
                                   "3_intra_line_seam_bits", "7_peeled_core_lag1_bits")),
        key=abs)
    (DATA / "validation_exp16_B.json").write_text(json.dumps(out, indent=2))
    print(f"odd pages {len(odd)} tokens {out['n_odd_tokens']}")
    for r in rows:
        print(f"{r['signature']:<28} mine={r['mine']:<10} pub={r['published']:<10} diff={r['diff']}")


if __name__ == "__main__":
    main()
