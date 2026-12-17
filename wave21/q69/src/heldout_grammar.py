#!/usr/bin/env python3
"""HSG - held-out suffix grammar test for Q69 (wave21/q69).

Pre-registered in ../PRE-REGISTRATION.md. Reads the read-only corpora file of
wave 3 (already cleaned token lines) and writes data/hsg_results.json.
"""
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent  # wave21/q69/src -> project root
CORPORA = ROOT / "wave3/c4-battery/data/corpora_full.json"
OUT = HERE.parent / "data/hsg_results.json"

BLOCK = 50          # lines per split block
COHORT = 10         # lines per passage-coherence window
K_TOP = 12          # top classes + OTHER = 13
SMOOTH = 0.5
SEED = 20261217
BOOT = 100


def classes_from_training(lines, n_top=K_TOP, mode="suffix"):
    cnt = Counter()
    for line in lines:
        for w in line:
            cnt[cls(w, mode)] += 1
    top = [c for c, _ in cnt.most_common(n_top)]
    return top


def cls(w, mode):
    return w[-2:] if mode == "suffix" else w[:2]


def encode(lines, top):
    idx = {c: i for i, c in enumerate(top)}
    other = len(top)
    return [[idx.get(cls(w, "suffix"), other) for w in line] for line in lines]


def encode_mode(lines, top, mode):
    idx = {c: i for i, c in enumerate(top)}
    other = len(top)
    return [[idx.get(cls(w, mode), other) for w in line] for line in lines]


def fit(seqs, K):
    uni = [SMOOTH] * K
    bi = [[SMOOTH] * K for _ in range(K)]
    for seq in seqs:
        for c in seq:
            uni[c] += 1
        for a, b in zip(seq, seq[1:]):
            bi[a][b] += 1
    n = sum(uni)
    p_uni = [u / n for u in uni]
    p_bi = [[bi[a][b] / sum(bi[a]) for b in range(K)] for a in range(K)]
    return p_uni, p_bi


def losses(seqs, p_uni, p_bi):
    """Return per-token (loss0, loss1) and token->line mapping data."""
    out = []
    for li, seq in enumerate(seqs):
        prev = None
        for c in seq:
            l0 = -math.log2(p_uni[c])
            l1 = l0 if prev is None else -math.log2(p_bi[prev][c])
            out.append((li, l0, l1))
            prev = c
    return out


def block_deltas(tokens, n_lines, block=BLOCK):
    """Mean Delta per contiguous block of lines."""
    acc = defaultdict(lambda: [0.0, 0])
    for li, l0, l1 in tokens:
        b = li // block
        acc[b][0] += l0 - l1
        acc[b][1] += 1
    return [s / n for b, (s, n) in sorted(acc.items()) if n > 0]


def mean_se(xs):
    n = len(xs)
    m = sum(xs) / n
    if n < 2:
        return m, float("nan"), n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, sd / math.sqrt(n), n


def t_crit(df):
    # two-sided 95% t critical values, small table, linear enough for our df
    table = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447,
             7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 15: 2.131, 20: 2.086,
             30: 2.042, 60: 2.000, 120: 1.980}
    keys = sorted(table)
    for k in keys:
        if df <= k:
            return table[k]
    return 1.960


def tv_between(p1, p2):
    """Mean over rows of the total variation between conditional distributions."""
    K = len(p1)
    return sum(0.5 * sum(abs(p1[a][b] - p2[a][b]) for b in range(K))
               for a in range(K)) / K


def bootstrap_tv(seqs, p_full, K, rng, draws=BOOT):
    chunks = [seqs[i:i + BLOCK] for i in range(0, len(seqs), BLOCK)]
    tvs = []
    for _ in range(draws):
        sample = []
        for _ in range(len(chunks)):
            sample.extend(rng.choice(chunks))
        _, p = fit(sample, K)
        tvs.append(tv_between(p, p_full))
    m = sum(tvs) / len(tvs)
    sd = math.sqrt(sum((x - m) ** 2 for x in tvs) / (len(tvs) - 1))
    return m, sd


def run_corpus(name, lines, mode="suffix", do_boot=True):
    n_lines = len(lines)
    blocks = [lines[i:i + BLOCK] for i in range(0, n_lines, BLOCK)]
    A = [ln for b in blocks[0::2] for ln in b]
    B = [ln for b in blocks[1::2] for ln in b]
    res = {}
    if len(A) < BLOCK or len(B) < BLOCK:
        return {"error": "too few lines", "n_lines": n_lines}
    pooled = []
    per_dir = {}
    for tag, train, test in (("A_to_B", A, B), ("B_to_A", B, A)):
        top = classes_from_training(train, mode=mode)
        K = len(top) + 1
        tr = encode_mode(train, top, mode)
        te = encode_mode(test, top, mode)
        p_uni, p_bi = fit(tr, K)
        toks = losses(te, p_uni, p_bi)
        n_tok = len(toks)
        d = sum(l0 - l1 for _, l0, l1 in toks) / n_tok
        bd = block_deltas(toks, len(te))
        m, se, nb = mean_se(bd)
        per_dir[tag] = {"delta": d, "block_mean": m, "se": se,
                        "n_blocks": nb, "n_test_tokens": n_tok,
                        "n_train_tokens": sum(len(s) for s in tr),
                        "K": K, "tcrit": t_crit(nb - 1)}
        pooled.extend(bd)
    # pooled SE over the union of blocks (directions are separate tokens)
    pm = sum(pooled) / len(pooled)
    psd = math.sqrt(sum((x - pm) ** 2 for x in pooled) / (len(pooled) - 1))
    pse = psd / math.sqrt(len(pooled))
    # passage coherence on 10-line windows, both directions pooled
    coh = []
    for tag, train, test in (("A_to_B", A, B), ("B_to_A", B, A)):
        top = classes_from_training(train, mode=mode)
        K = len(top) + 1
        tr = encode_mode(train, top, mode)
        te = encode_mode(test, top, mode)
        p_uni, p_bi = fit(tr, K)
        toks = losses(te, p_uni, p_bi)
        acc = defaultdict(lambda: [0.0, 0])
        for li, l0, l1 in toks:
            w = li // COHORT
            acc[w][0] += l0 - l1
            acc[w][1] += 1
        coh.extend(s / n for s, n in acc.values() if n >= 20)
    frac_pos = sum(1 for x in coh if x > 0) / len(coh) if coh else float("nan")
    npos = sum(1 for x in coh if x > 0)
    n = len(coh)
    # Wilson interval
    z = 1.96
    if n:
        phat = npos / n
        den = 1 + z * z / n
        centre = (phat + z * z / (2 * n)) / den
        half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / den
        wilson = [centre - half, centre + half]
    else:
        wilson = [float("nan")] * 2
    # stability (suffix mode only)
    stab = None
    if do_boot and mode == "suffix":
        top = classes_from_training(lines, mode=mode)
        K = len(top) + 1
        enc = encode_mode(lines, top, mode)
        halfA = [ln for b in blocks[0::2] for ln in b]
        halfB = [ln for b in blocks[1::2] for ln in b]
        encA = encode_mode(halfA, top, mode)
        encB = encode_mode(halfB, top, mode)
        _, pA = fit(encA, K)
        _, pB = fit(encB, K)
        observed = tv_between(pA, pB)
        rng = random.Random(SEED)
        _, sdA = bootstrap_tv(encA, pA, K, rng)
        rng = random.Random(SEED + 1)
        _, sdB = bootstrap_tv(encB, pB, K, rng)
        stab = {"tv_observed": observed, "boot_sd_A": sdA, "boot_sd_B": sdB,
                "bound_2sd": 2 * max(sdA, sdB),
                "stable": observed <= 2 * max(sdA, sdB)}
    penalty = None
    for tag, v in per_dir.items():
        penalty = (13 * 12) / 2 * math.log2(v["n_train_tokens"]) / v["n_test_tokens"]
    return {"n_lines": n_lines, "n_A": len(A), "n_B": len(B),
            "directions": per_dir, "pooled": {"delta": pm, "se": pse,
            "n_blocks": len(pooled), "tcrit": t_crit(len(pooled) - 1)},
            "passage_coherence": {"n": n, "n_positive": npos,
                                   "fraction_positive": frac_pos,
                                   "wilson95": wilson,
                                   "median_delta": sorted(coh)[n // 2] if n else None},
            "stability": stab, "mdl_penalty": penalty}


def main():
    data = json.loads(CORPORA.read_text())
    rng_names = ["LATIN", "ITALIAN", "NAIBBE", "TIMM", "SHUF_V", "ZL", "IT"]
    out = {"block": BLOCK, "cohort": COHORT, "k_top": K_TOP, "seed": SEED,
           "corpora": {}}
    for name in rng_names:
        lines = data[name]
        out["corpora"][name] = run_corpus(name, lines, mode="suffix")
        print(name, "done", flush=True)
    # secondary prefix-class sensitivity for the Voynich corpora and controls
    out["prefix_sensitivity"] = {}
    for name in ["ZL", "LATIN", "TIMM", "SHUF_V"]:
        out["prefix_sensitivity"][name] = run_corpus(name, data[name], mode="prefix")
    OUT.write_text(json.dumps(out, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
