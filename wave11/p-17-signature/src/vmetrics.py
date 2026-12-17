#!/usr/bin/env python3
"""17-signature battery (17 sub-metrics across 14 criteria).

Faithful port of evaluate_14_metrics from
JF10R/voynich (fork of alxbouchard/voynich-research), commit 648004d,
experiments/exp04_bimodal_scribe_benchmark.py, together with the EVA helpers
(tokenize_glyphs, split_parts, peel_skeleton, fast_edit_le2) from
src/voynich_lib.py and mi_np from experiments/exp03_layer_peeling_cryptanalysis.py.

Only the surrounding harness is adapted (see PRE-REGISTRATION.md); the 17
signature definitions are unchanged.
"""
from __future__ import annotations

import random
import re
from collections import Counter, defaultdict

import numpy as np

GLYPH_RE = re.compile(r"c[ktpf]h|ch|sh|i+|.")

PREFIXES = (("q", "o"), ("o",), ("q",), ("d",), ("y",), ("s",))

ENDINGS = tuple(sorted([
    ("e", "e", "d", "y"), ("e", "d", "y"), ("e", "e", "y"), ("e", "y"),
    ("d", "y"), ("y",), ("a", "iii", "n"), ("a", "ii", "n"),
    ("a", "i", "i", "n"), ("a", "i", "n"), ("o", "l"), ("a", "r"),
    ("o", "r"), ("a", "l"), ("a", "m"), ("n",), ("l",), ("r",),
], key=len, reverse=True))

BENCH_MAP = {"ckh": "B_k", "cth": "B_t", "cph": "B_p", "cfh": "B_f", "ch": "B", "sh": "S"}


def tokenize_glyphs(word: str) -> tuple[str, ...]:
    return tuple(GLYPH_RE.findall(word))


def split_parts(word: str) -> tuple[str, str, str]:
    glyphs = tokenize_glyphs(word)
    prefix = next((p for p in PREFIXES if glyphs[: len(p)] == p and len(glyphs) > len(p)), ())
    rest = glyphs[len(prefix):]
    ending = next((e for e in ENDINGS if rest[-len(e):] == e and len(rest) >= len(e)), ())
    core = rest[: len(rest) - len(ending)]
    return ("".join(prefix) or "-", "".join(core) or "-", "".join(ending) or "-")


def peel_skeleton(word: str, is_line_first: bool = False, is_line_last: bool = False,
                  is_para_start: bool = False) -> dict:
    w = word
    if is_para_start and len(w) >= 4 and w[0] in ("p", "t") and w[1] not in ("h",):
        w = w[1:]
    elif is_line_first and len(w) >= 4 and w[0] in ("y", "d", "s"):
        w = w[1:]
    pref, core, end = split_parts(w)

    def norm_seq(seq: str) -> str:
        if seq == "-":
            return "-"
        out = []
        for g in tokenize_glyphs(seq):
            if g in BENCH_MAP:
                if out and out[-1] == "e":
                    out.pop()
                out.append(BENCH_MAP[g])
            elif g.startswith("i"):
                out.append("I")
            elif g == "e":
                if not out or (out[-1] != "e" and not out[-1].startswith("B") and out[-1] != "S"):
                    out.append("e")
            else:
                out.append(g)
        return "".join(out)

    core_skel = norm_seq(core)
    end_skel = norm_seq(end)
    if is_line_last and end_skel in ("am", "om"):
        end_skel = end_skel[0] + "M"
    full = "|".join(p for p in (core_skel, end_skel) if p != "-") or "-"
    return {"prefix": pref, "core": core, "ending": end, "core_skel": core_skel,
            "end_skel": end_skel, "full_skel": full}


def fast_edit_le2(a: str, b: str) -> int:
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if abs(la - lb) > 2:
        return 3
    inf = 99
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        curr = [inf] * (lb + 1)
        lo, hi = max(1, i - 2), min(lb, i + 2)
        if i <= 2:
            curr[0] = i
        ca = a[i - 1]
        row_min = curr[0]
        for j in range(lo, hi + 1):
            cost = 0 if ca == b[j - 1] else 1
            v = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
            curr[j] = v
            if v < row_min:
                row_min = v
        if row_min > 2:
            return 3
        prev = curr
    return prev[lb] if prev[lb] <= 2 else 3


def mi_np(xs: np.ndarray, ys: np.ndarray, k_dim: int) -> float:
    n = len(xs)
    if n == 0:
        return 0.0
    cx = np.bincount(xs, minlength=k_dim)
    cy = np.bincount(ys, minlength=k_dim)
    cxy = np.bincount(xs * k_dim + ys, minlength=k_dim * k_dim)
    nz = cxy > 0
    if not np.any(nz):
        return 0.0
    ix = np.arange(k_dim * k_dim)[nz] // k_dim
    iy = np.arange(k_dim * k_dim)[nz] % k_dim
    c_nz = cxy[nz].astype(np.float64)
    p_xy = c_nz / n
    denom = cx[ix].astype(np.float64) * cy[iy].astype(np.float64)
    return float(np.sum(p_xy * np.log2((c_nz * n) / denom)))


SIGNATURE_KEYS = [
    "1_immed_rep_ratio", "2_adj_edit12_excess_pp", "3_intra_line_seam_bits",
    "4a_post_break_q_after_y", "4b_pre_break_len_diff", "5_line_start_dys_rate",
    "6a_full_line_last_len_diff", "6b_line_end_m_rate", "7_peeled_core_lag1_bits",
    "8_mean_word_len", "9_char_cond_entropy_bits", "10_type_token_ratio",
    "11_hapax_type_share", "12a_hollow_mid_6_20_share", "12b_core_gt20_share",
    "13_hapax_mid_to_edge_ratio", "14_cross_half_type_exist",
]


def evaluate_17(pages: list[dict], even_vocab: set[str], rng: random.Random,
                shuffles: int = 6, line_junction_4a: bool = True) -> dict:
    """pages: [{'lines': [[w, ...], ...], 'breaks': [[i, ...], ...],
                'para_end': [bool, ...]}, ...]."""
    all_words = [w for pg in pages for ln in pg["lines"] for w in ln]
    n_tok = len(all_words)
    freq = Counter(all_words)
    types = len(freq)

    edit_cache: dict[tuple[str, str], bool] = {}

    def is_e12(a: str, b: str) -> bool:
        if a == b:
            return False
        k = (a, b) if a < b else (b, a)
        v = edit_cache.get(k)
        if v is None:
            v = fast_edit_le2(a, b) <= 2
            edit_cache[k] = v
        return v

    obs_imm = 0
    obs_e12 = 0
    obs_pairs = 0
    seam_obs_l, seam_obs_r = [], []
    char_map: dict[str, int] = {"^": 0, "$": 1}

    def cid(c: str) -> int:
        v = char_map.get(c)
        if v is None:
            v = len(char_map)
            char_map[c] = v
        return v

    c_prev, c_next = [], []
    y_brk_tot, y_brk_q = 0, 0
    pre_lens, mid_lens, last_lens = [], [], []
    start_dys, start_tot = 0, 0
    end_m, end_tot = 0, 0
    pos_counts = {"start": [0, 0], "mid": [0, 0], "end": [0, 0]}
    skel_items = []
    sk_cnt: Counter[str] = Counter()

    for pg in pages:
        for li, ws in enumerate(pg["lines"]):
            L = len(ws)
            bset = set(pg["breaks"][li])
            para_end = pg["para_end"][li]
            for i, w in enumerate(ws):
                is_h = 1 if freq[w] == 1 else 0
                if i == 0:
                    pos_counts["start"][0] += is_h
                    pos_counts["start"][1] += 1
                    start_tot += 1
                    if w[0] in ("d", "y", "s"):
                        start_dys += 1
                elif i == L - 1:
                    pos_counts["end"][0] += is_h
                    pos_counts["end"][1] += 1
                    if not para_end and L >= 4:
                        last_lens.append(len(w))
                        end_tot += 1
                        if w.endswith("m"):
                            end_m += 1
                else:
                    pos_counts["mid"][0] += is_h
                    pos_counts["mid"][1] += 1
                    if i in bset:
                        pre_lens.append(len(w))
                    elif (i - 1) not in bset:
                        mid_lens.append(len(w))

                pw = f"^{w}$"
                for k in range(len(pw) - 1):
                    c_prev.append(cid(pw[k]))
                    c_next.append(cid(pw[k + 1]))

                sk = peel_skeleton(w, is_line_first=(i == 0), is_line_last=(i == L - 1))
                sk_str = sk["full_skel"] or "-"
                sk_cnt[sk_str] += 1
                skel_items.append((sk_str, w[0] if w else "-", w[-1] if w else "-"))

            for i in range(L - 1):
                a, b = ws[i], ws[i + 1]
                if i in bset:
                    if a.endswith("y"):
                        y_brk_tot += 1
                        if b.startswith("q"):
                            y_brk_q += 1
                    continue
                obs_pairs += 1
                if a == b:
                    obs_imm += 1
                elif is_e12(a, b):
                    obs_e12 += 1
                seam_obs_l.append(cid(a[-1]))
                seam_obs_r.append(cid(b[0]))
            # line junction: last word of this line -> first word of next line
            if line_junction_4a and li + 1 < len(pg["lines"]) and ws and pg["lines"][li + 1]:
                a, b = ws[-1], pg["lines"][li + 1][0]
                if a.endswith("y"):
                    y_brk_tot += 1
                    if b.startswith("q"):
                        y_brk_q += 1

    shuf_imm, shuf_e12 = 0.0, 0.0
    shuf_seam_mi = 0.0
    k_c = len(char_map)
    obs_seam_mi = mi_np(np.array(seam_obs_l, dtype=np.int64), np.array(seam_obs_r, dtype=np.int64), k_c)
    for _ in range(shuffles):
        sl, sr = [], []
        for pg in pages:
            flat = [w for ln in pg["lines"] for w in ln]
            rng.shuffle(flat)
            pos = 0
            for li, ln in enumerate(pg["lines"]):
                L = len(ln)
                bset = set(pg["breaks"][li])
                sw = flat[pos: pos + L]
                pos += L
                for i in range(L - 1):
                    if i in bset:
                        continue
                    a, b = sw[i], sw[i + 1]
                    if a == b:
                        shuf_imm += 1
                    elif is_e12(a, b):
                        shuf_e12 += 1
                    sl.append(cid(a[-1]))
                    sr.append(cid(b[0]))
        shuf_seam_mi += mi_np(np.array(sl, dtype=np.int64), np.array(sr, dtype=np.int64), k_c)

    cp_arr = np.array(c_prev, dtype=np.int64)
    cn_arr = np.array(c_next, dtype=np.int64)
    tot_c = len(cp_arr)
    c_x = np.bincount(cp_arr, minlength=k_c)
    c_xy = np.bincount(cp_arr * k_c + cn_arr, minlength=k_c * k_c)
    nz = c_xy > 0
    ix = np.arange(k_c * k_c)[nz] // k_c
    char_cond_h = -float(np.sum((c_xy[nz] / tot_c) * np.log2(c_xy[nz] / c_x[ix])))

    top16 = {k: i for i, (k, _) in enumerate(sk_cnt.most_common(16))}
    sids_l, sids_r = [], []
    sb_pools: dict[tuple[str, str], list[int]] = defaultdict(list)
    idx_ptr = 0
    line_ranges = []
    for pg in pages:
        for li, ln in enumerate(pg["lines"]):
            L = len(ln)
            bset = set(pg["breaks"][li])
            st = idx_ptr
            for i in range(L):
                sk_str, fg, lg = skel_items[idx_ptr]
                sb_pools[(fg, lg)].append(top16.get(sk_str, 16))
                idx_ptr += 1
            for i in range(L - 1):
                if i not in bset:
                    sids_l.append(top16.get(skel_items[st + i][0], 16))
                    sids_r.append(top16.get(skel_items[st + i + 1][0], 16))
            line_ranges.append((st, L, bset))

    obs_core_mi = mi_np(np.array(sids_l, dtype=np.int64), np.array(sids_r, dtype=np.int64), 17)
    null_core_mi = 0.0
    for _ in range(shuffles):
        sh_pools = {}
        for sb, pool in sb_pools.items():
            sp = pool[:]
            rng.shuffle(sp)
            sh_pools[sb] = sp
        ptrs = {sb: 0 for sb in sb_pools}
        mapped = []
        for _, fg, lg in skel_items:
            sb = (fg, lg)
            mapped.append(sh_pools[sb][ptrs[sb]])
            ptrs[sb] += 1
        nl, nr = [], []
        for st, L, bset in line_ranges:
            for i in range(L - 1):
                if i not in bset:
                    nl.append(mapped[st + i])
                    nr.append(mapped[st + i + 1])
        null_core_mi += mi_np(np.array(nl, dtype=np.int64), np.array(nr, dtype=np.int64), 17)

    hapax_types = sum(1 for c in freq.values() if c == 1)
    mid_6_20_toks = sum(c for c in freq.values() if 6 <= c <= 20)
    gt20_toks = sum(c for c in freq.values() if c > 20)
    h_start = pos_counts["start"][0] / max(1, pos_counts["start"][1])
    h_mid = pos_counts["mid"][0] / max(1, pos_counts["mid"][1])
    h_end = pos_counts["end"][0] / max(1, pos_counts["end"][1])

    exp_imm = shuf_imm / shuffles
    exp_e12 = shuf_e12 / shuffles
    return {
        "1_immed_rep_ratio": round(obs_imm / exp_imm, 3) if exp_imm else 0.0,
        "2_adj_edit12_excess_pp": round(100.0 * (obs_e12 - exp_e12) / max(1, obs_pairs), 2),
        "3_intra_line_seam_bits": round(obs_seam_mi - (shuf_seam_mi / shuffles), 4),
        "4a_post_break_q_after_y": round(y_brk_q / max(1, y_brk_tot), 4),
        "4b_pre_break_len_diff": round((sum(pre_lens) / max(1, len(pre_lens))) - (sum(mid_lens) / max(1, len(mid_lens))), 3),
        "5_line_start_dys_rate": round(start_dys / max(1, start_tot), 4),
        "6a_full_line_last_len_diff": round((sum(last_lens) / max(1, len(last_lens))) - (sum(mid_lens) / max(1, len(mid_lens))), 3),
        "6b_line_end_m_rate": round(end_m / max(1, end_tot), 4),
        "7_peeled_core_lag1_bits": round(obs_core_mi - (null_core_mi / shuffles), 4),
        "8_mean_word_len": round(sum(len(w) for w in all_words) / max(1, n_tok), 3),
        "9_char_cond_entropy_bits": round(char_cond_h, 4),
        "10_type_token_ratio": round(types / max(1, n_tok), 4),
        "11_hapax_type_share": round(hapax_types / max(1, types), 4),
        "12a_hollow_mid_6_20_share": round(mid_6_20_toks / max(1, n_tok), 4),
        "12b_core_gt20_share": round(gt20_toks / max(1, n_tok), 4),
        "13_hapax_mid_to_edge_ratio": round(h_mid / max(1e-6, 0.5 * (h_start + h_end)), 3),
        "14_cross_half_type_exist": round(sum(1 for w in freq if w in even_vocab) / max(1, types), 4),
    }
