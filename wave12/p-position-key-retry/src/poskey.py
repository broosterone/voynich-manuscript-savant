#!/usr/bin/env python3
"""P position-key retry: frequency/EM solver for a position-dependent Caesar key.

Design and thresholds: ../PRE-REGISTRATION.md (written before any result).

Usage:
    python3 src/poskey.py --stage control
    python3 src/poskey.py --stage zl
"""
import argparse
import hashlib
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

A = 26
ALPHABET = "abcdefghijklmnopqrstuvwxyz"
SEED = 20261216
N_TEST = 2000
N_TRAIN = 5000

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PROJECT = BASE.parents[1]
LATIN_PATH = PROJECT / "wave2" / "e1-bounds" / "data" / "latin_pg218.txt"
ZL_PATH = PROJECT / "wave1" / "b1-corpus" / "data" / "tokens_zl.jsonl"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def latin_words(path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    start = 0
    for i, line in enumerate(lines):
        if line.lower().startswith("gallia est"):
            start = i
            break
    kept = [ln for ln in lines[start:] if "project gutenberg" not in ln.lower()]
    return re.findall(r"[a-z]+", "\n".join(kept).lower())


def split_latin(words):
    words = list(words)
    random.Random(SEED).shuffle(words)
    return words[:N_TEST], words[N_TEST:N_TEST + N_TRAIN]


def counts_from_words(words):
    """Per-position Counters for words given as strings or int lists."""
    maxlen = max((len(w) for w in words), default=0)
    counts = [Counter() for _ in range(maxlen)]
    for w in words:
        for p, sym in enumerate(w):
            counts[p][sym if isinstance(sym, int) else ALPHABET.index(sym)] += 1
    return counts


def unigram(words):
    c = Counter()
    for w in words:
        for ch in w:
            c[ALPHABET.index(ch)] += 1
    return c


def q_from_counts(c, smooth=0.5):
    total = sum(c.values())
    q = [(c.get(y, 0) + smooth) / (total + smooth * A) for y in range(A)]
    assert max(q) - min(q) > 1e-3, "q looks uniform: wrong count keys?"
    return q


def loglik_matrix(counts, q):
    out = []
    for c in counts:
        row = [0.0] * A
        for s in range(A):
            v = 0.0
            for x, n in c.items():
                v += n * math.log(q[(x - s) % A])
            row[s] = v
        out.append(row)
    return out


def em_key(row, iters=500, tol=1e-12):
    """EM over a 26-component shift mixture; returns (argmax w, w)."""
    w = [1.0 / A] * A
    mx = max(row)
    e = [math.exp(v - mx) for v in row]
    for _ in range(iters):
        r = [w[s] * e[s] for s in range(A)]
        z = sum(r)
        r = [v / z for v in r]
        delta = max(abs(r[s] - w[s]) for s in range(A))
        w = r
        if delta < tol:
            break
    return max(range(A), key=lambda s: w[s]), w


def ml_key(row):
    return max(range(A), key=lambda s: row[s])


def margin_bits(row):
    vals = sorted(row, reverse=True)
    return (vals[0] - vals[1]) / math.log(2)


def true_rank(row, t):
    order = sorted(range(A), key=lambda s: row[s], reverse=True)
    return order.index(t)


def evaluate(test_words, key_fn, q, qpos=None):
    ciphers = [[(ord(ch) - 97 + key_fn(p)) % A for p, ch in enumerate(w)] for w in test_words]
    counts = counts_from_words(ciphers)
    L = loglik_matrix(counts, q)
    rows = []
    for p, c in enumerate(counts):
        n = sum(c.values())
        true = key_fn(p) % A
        k1, w = em_key(L[p])
        k3 = ml_key(L[p])
        entry = {
            "p": p,
            "N_p": n,
            "true": true,
            "s1": k1,
            "s1_ok": k1 == true,
            "s1_w_true": round(w[true], 6),
            "s3_ml": k3,
            "s3_ok": k3 == true,
            "true_rank_L": true_rank(L[p], true),
            "margin_bits": round(margin_bits(L[p]), 4),
        }
        if qpos is not None:
            qp = qpos[p] if p < len(qpos) else q
            row2 = loglik_matrix([c], qp)[0]
            k2, w2 = em_key(row2)
            entry.update({
                "s2": k2,
                "s2_ok": k2 == true,
                "s2_w_true": round(w2[true], 6),
                "s2_margin_bits": round(margin_bits(row2), 4),
            })
        rows.append(entry)
    return rows


def summarize(rows):
    hi = [r for r in rows if r["N_p"] >= 100]
    mid = [r for r in rows if 30 <= r["N_p"] < 100]
    return {
        "n_positions": len(rows),
        "n_positions_N_ge_100": len(hi),
        "s1_exact_N_ge_100": sum(r["s1_ok"] for r in hi),
        "C1_pass": all(r["s1_ok"] for r in hi),
        "n_positions_30_99": len(mid),
        "s1_exact_30_99": sum(r["s1_ok"] for r in mid),
        "C2_frac_30_99": (sum(r["s1_ok"] for r in mid) / len(mid)) if mid else None,
        "s3_exact_N_ge_100": sum(r["s3_ok"] for r in hi),
        "s2_exact_N_ge_100": (sum(r["s2_ok"] for r in hi) if hi and "s2_ok" in hi[0] else None),
    }


def run_control():
    words = latin_words(LATIN_PATH)
    test, train = split_latin(words)
    q = q_from_counts(unigram(train))
    train_counts = counts_from_words(train)
    qpos = []
    for p, c in enumerate(train_counts):
        n = sum(c.values())
        qpos.append([(c.get(y, 0) + 20.0 * q[y]) / (n + 20.0) for y in range(A)])
    keys = {
        "POS_K1": lambda p: p % A,
        "POS_K2": lambda p: (5 * p + 3) % A,
        "NEG_ID": lambda p: 0,
    }
    out = {
        "meta": {
            "latin_path": str(LATIN_PATH),
            "latin_sha256": sha256(LATIN_PATH),
            "n_words_total": len(words),
            "n_test": len(test),
            "n_train": len(train),
            "seed": SEED,
            "q": [round(v, 8) for v in q],
        },
        "controls": {},
    }
    for name, kf in keys.items():
        rows = evaluate(test, kf, q, qpos)
        out["controls"][name] = {"rows": rows, "summary": summarize(rows)}
    (BASE / "data" / "control_results.json").write_text(json.dumps(out, indent=2))
    for name in keys:
        print(name, json.dumps(out["controls"][name]["summary"]))
    print("wrote", BASE / "data" / "control_results.json")


def load_zl_tokens():
    tokens = []
    for line in ZL_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        if re.match(r"^[@+=&*]P", obj["meta"]):
            tokens.extend(obj["tokens"])
    return tokens


def zl_stats(int_words, q, rng, nulls=200):
    counts = counts_from_words(int_words)
    L = loglik_matrix(counts, q)
    khat = [em_key(row)[0] for row in L]
    G = sum(max(0.0, L[p][khat[p]] - L[p][0]) for p in range(len(L))) / math.log(2)
    null = []
    for _ in range(nulls):
        sh = []
        for w in int_words:
            ww = list(w)
            rng.shuffle(ww)
            sh.append(ww)
        L2 = loglik_matrix(counts_from_words(sh), q)
        g2 = 0.0
        for row in L2:
            kk = em_key(row)[0]
            g2 += max(0.0, row[kk] - row[0])
        null.append(g2 / math.log(2))
    pval = (1 + sum(g >= G for g in null)) / (1 + len(null))
    half = len(int_words) // 2
    A_w, B_w = int_words[:half], int_words[half:]
    LA = loglik_matrix(counts_from_words(A_w), q)
    kA = [em_key(row)[0] for row in LA]
    LB = loglik_matrix(counts_from_words(B_w), q)
    npos = min(len(kA), len(LB))
    gain_B = sum(max(0.0, LB[p][kA[p]] - LB[p][0]) for p in range(npos)) / math.log(2)
    n_letters_B = sum(len(w) for w in B_w)
    return {
        "khat": khat,
        "G_bits": G,
        "null_bits": null,
        "p_value": pval,
        "heldout_gain_bits": gain_B,
        "heldout_gain_bits_per_letter": (gain_B / n_letters_B) if n_letters_B else None,
        "n_words": len(int_words),
        "n_letters": sum(len(w) for w in int_words),
    }


def run_zl(nulls=200, mapping_mode="freq"):
    ctrl_path = BASE / "data" / "control_results.json"
    if not ctrl_path.exists():
        raise SystemExit("control_results.json missing: run --stage control first")
    ctrl = json.loads(ctrl_path.read_text())
    if not ctrl["controls"]["POS_K1"]["summary"]["C1_pass"]:
        raise SystemExit("Control C1 failed: per PRE-REGISTRATION.md the ZL stage is not run.")

    words = latin_words(LATIN_PATH)
    _, train = split_latin(words)
    q = q_from_counts(unigram(train))

    tokens = load_zl_tokens()
    char_counts = Counter("".join(tokens))
    top = [ch for ch, _ in char_counts.most_common(26)]
    keep = set(top)
    total_chars = sum(len(t) for t in tokens)
    dropped_chars = sum(1 for t in tokens for ch in t if ch not in keep)
    kept_tokens = [t for t in tokens if all(ch in keep for ch in t)]
    latin_rank = sorted(range(A), key=lambda y: q[y], reverse=True)
    if mapping_mode == "freq":
        eva_sorted = sorted(keep, key=lambda ch: char_counts[ch], reverse=True)
        mapping = {ch: latin_rank[i] for i, ch in enumerate(eva_sorted)}
    else:
        eva_sorted = sorted(keep)
        mapping = {ch: i for i, ch in enumerate(eva_sorted)}
    int_words = [[mapping[ch] for ch in w] for w in kept_tokens]

    rng = random.Random(SEED)
    res = zl_stats(int_words, q, rng, nulls=nulls)
    res.update({
        "zl_path": str(ZL_PATH),
        "mapping_mode": mapping_mode,
        "zl_sha256": sha256(ZL_PATH),
        "mapping_eva_to_latin": {ch: ALPHABET[mapping[ch]] for ch in eva_sorted},
        "n_tokens_total": len(tokens),
        "n_tokens_kept": len(kept_tokens),
        "dropped_token_fraction": 1.0 - len(kept_tokens) / len(tokens),
        "dropped_char_fraction": dropped_chars / total_chars if total_chars else None,
        "nulls": nulls,
        "verdict_consistent": bool(res["p_value"] < 0.05 and (res["heldout_gain_bits_per_letter"] or 0) > 0.01),
    })
    out_path = BASE / "data" / ("zl_results.json" if mapping_mode == "freq" else "zl_results_" + mapping_mode + ".json")
    out_path.write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k not in ("null_bits", "khat")}, indent=2))
    print("wrote", out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["control", "zl"], required=True)
    ap.add_argument("--nulls", type=int, default=200)
    ap.add_argument("--mapping", choices=["freq", "alpha"], default="freq")
    args = ap.parse_args()
    if args.stage == "control":
        run_control()
    else:
        run_zl(nulls=args.nulls, mapping_mode=args.mapping)


if __name__ == "__main__":
    main()
