#!/usr/bin/env python3
"""Held-out HMM gain over unigram and first-order Markov, with controls.

Workstream P, Voynich assault wave 10. Every file is written inside
wave10/p-hmm-gain/. See PRE-REGISTRATION.md for the fixed design.
"""
import argparse
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import corpora as C  # noqa: E402
import hmm as H  # noqa: E402

DATA = HERE.parent / "data"
JOBS = DATA / "jobs"
SEED = C.SEED
K_GRID = [2, 3, 4, 6, 8, 10, 12, 16]
RESTARTS = [SEED, SEED + 1]
LAMBDAS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99, 1.0]
LN2 = math.log(2.0)


# ---------------------------------------------------------------- helpers
def fold_assign(n, n_folds=5, seed=SEED):
    rng = random.Random(seed)
    order = list(range(n))
    rng.shuffle(order)
    fold = [0] * n
    for i, idx in enumerate(order):
        fold[idx] = i % n_folds
    return fold


def build_vocab(lines, level, cap=None, min_count=2):
    cnt = Counter()
    for toks in lines:
        if level == "word":
            cnt.update(toks)
        else:
            for w in toks:
                cnt.update(w)
    items = [t for t, c in cnt.most_common() if c >= min_count]
    if cap:
        items = items[:cap]
    return {t: i for i, t in enumerate(items)}, len(items)


def encode(lines, level, vocab, unk):
    """Return (unit id arrays, unit -> line index, n lines)."""
    ids, unit_line = [], []
    for li, toks in enumerate(lines):
        seqs = [toks] if level == "word" else [list(w) for w in toks]
        for s in seqs:
            if not s:
                continue
            ids.append(np.array([vocab.get(t, unk) for t in s], dtype=np.int64))
            unit_line.append(li)
    return ids, np.array(unit_line, dtype=np.int64)


def line_tokens(lines, level):
    if level == "word":
        return np.array([len(t) for t in lines], dtype=np.float64)
    return np.array([sum(len(w) for w in t) for t in lines], dtype=np.float64)


def fit_unigram(ids, M):
    counts = np.zeros(M)
    for s in ids:
        counts += np.bincount(s, minlength=M)
    return (counts + 0.5) / (counts.sum() + 0.5 * M)


def fit_bigram(ids, M, p_uni, lam):
    Cm = np.zeros((M, M))
    for s in ids:
        if len(s) > 1:
            np.add.at(Cm, (s[:-1], s[1:]), 1.0)
    row = Cm.sum(axis=1, keepdims=True)
    p_ml = np.divide(Cm, row, out=np.zeros_like(Cm), where=row > 0)
    P = lam * p_ml + (1 - lam) * p_uni[None, :]
    empty = (row[:, 0] == 0)
    P[empty, :] = p_uni[None, :]
    return P


def unit_ll_unigram(ids, p_uni):
    logp = np.log(np.maximum(p_uni, 1e-300))
    return np.array([logp[s].sum() for s in ids])


def unit_ll_bigram(ids, P, p_uni):
    log_init = np.log(np.maximum(p_uni, 1e-300))
    log_p = np.log(np.maximum(P, 1e-300))
    out = []
    for s in ids:
        v = log_init[s[0]]
        if len(s) > 1:
            v += log_p[s[:-1], s[1:]].sum()
        out.append(v)
    return np.array(out)


def per_line(unit_ll, unit_line, n_lines):
    out = np.zeros(n_lines)
    np.add.at(out, unit_line, unit_ll)
    return out


def n_tokens(ids):
    return int(sum(len(s) for s in ids))


def bits_from_ll(ll, ntok):
    return float(-ll / LN2 / max(1, ntok))


# ---------------------------------------------------------------- one fold
def run_fold(train_lines, test_lines, level, k_per_fold=None, restart_per_fold=None,
             vocab_cap=None, val_frac=0.2):
    vocab, unk = build_vocab(train_lines, level, cap=vocab_cap)
    M = unk + 1
    tr_ids, tr_line = encode(train_lines, level, vocab, unk)
    te_ids, te_line = encode(test_lines, level, vocab, unk)
    n_test = len(test_lines)
    tok_test = line_tokens(test_lines, level)

    # inner validation split of the training lines
    rng = random.Random(SEED)
    idx = list(range(len(train_lines)))
    rng.shuffle(idx)
    n_val = max(1, int(round(val_frac * len(train_lines))))
    val_set = set(idx[:n_val])
    inner_tr = [train_lines[i] for i in range(len(train_lines)) if i not in val_set]
    inner_va = [train_lines[i] for i in range(len(train_lines)) if i in val_set]
    it_ids, _ = encode(inner_tr, level, vocab, unk)
    iv_ids, _ = encode(inner_va, level, vocab, unk)
    ntok_iv = n_tokens(iv_ids)

    p_uni_it = fit_unigram(it_ids, M)
    lam_records = {}
    best_lam, best_lam_bits = None, np.inf
    for lam in LAMBDAS:
        P = fit_bigram(it_ids, M, p_uni_it, lam)
        ll = unit_ll_bigram(iv_ids, P, p_uni_it).sum()
        b = bits_from_ll(ll, ntok_iv)
        lam_records[str(lam)] = round(b, 6)
        if b < best_lam_bits:
            best_lam_bits, best_lam = b, lam

    k_records = {}
    best_k, best_restart, best_k_bits = None, None, np.inf
    if k_per_fold is None:
        for K in K_GRID:
            for r in RESTARTS:
                pi, A, B, _, _ = H.fit_hmm(it_ids, M, K, p_uni_it, seed=r)
                ll = H.score_hmm_seq(iv_ids, pi, A, B).sum()
                b = bits_from_ll(ll, ntok_iv)
                k_records[f"{K}_{r}"] = round(b, 6)
                if b < best_k_bits:
                    best_k_bits, best_k, best_restart = b, K, r
    else:
        best_k = int(k_per_fold)
        best_restart = int(restart_per_fold)

    # final fits on the whole training fold
    p_uni = fit_unigram(tr_ids, M)
    P = fit_bigram(tr_ids, M, p_uni, best_lam)
    pi, A, B, _, n_iter = H.fit_hmm(tr_ids, M, best_k, p_uni, seed=best_restart)

    ll_u = per_line(unit_ll_unigram(te_ids, p_uni), te_line, n_test)
    ll_b = per_line(unit_ll_bigram(te_ids, P, p_uni), te_line, n_test)
    ll_h = per_line(H.score_hmm_seq(te_ids, pi, A, B), te_line, n_test)

    return {
        "k": int(best_k),
        "restart": int(best_restart),
        "lambda": float(best_lam),
        "n_iter": int(n_iter),
        "vocab": int(unk),
        "M": int(M),
        "ntok": int(n_tokens(te_ids)),
        "line_tokens": tok_test.tolist(),
        "ll_unigram": ll_u.tolist(),
        "ll_bigram": ll_b.tolist(),
        "ll_hmm": ll_h.tolist(),
        "k_records": k_records,
        "lambda_records": lam_records,
    }


# ---------------------------------------------------------------- bootstrap
def bootstrap_diff(ll_a, ll_b, tok, fold_id, B=2000, seed=SEED):
    """Bootstrap distribution of (ll_a - ll_b) bits/token, resampling lines by fold.

    ll_a and ll_b are per-line log-likelihood arrays; positive = model a better.
    """
    rng = np.random.default_rng(seed)
    diff = np.asarray(ll_a) - np.asarray(ll_b)
    tok = np.asarray(tok)
    fold_id = np.asarray(fold_id)
    num = np.zeros(B)
    den = np.zeros(B)
    for f in np.unique(fold_id):
        m = fold_id == f
        d, t = diff[m], tok[m]
        if len(d) == 0:
            continue
        idx = rng.integers(0, len(d), size=(B, len(d)))
        num += d[idx].sum(axis=1)
        den += t[idx].sum(axis=1)
    return num / np.maximum(den, 1e-12) / LN2


def summarise(folds):
    tok = np.concatenate([np.array(f["line_tokens"]) for f in folds])
    fold_id = np.concatenate([np.full(len(f["line_tokens"]), i) for i, f in enumerate(folds)])
    ll_u = np.concatenate([np.array(f["ll_unigram"]) for f in folds])
    ll_b = np.concatenate([np.array(f["ll_bigram"]) for f in folds])
    ll_h = np.concatenate([np.array(f["ll_hmm"]) for f in folds])
    N = tok.sum()
    b_u = bits_from_ll(ll_u.sum(), N)
    b_b = bits_from_ll(ll_b.sum(), N)
    b_h = bits_from_ll(ll_h.sum(), N)
    out = {
        "tokens": float(N),
        "bits_unigram": b_u,
        "bits_bigram": b_b,
        "bits_hmm": b_h,
        "G1": b_u - b_b,
        "dU": b_u - b_h,
        "dB": b_b - b_h,
        "k_per_fold": [f["k"] for f in folds],
        "restart_per_fold": [f["restart"] for f in folds],
        "lambda_per_fold": [f["lambda"] for f in folds],
        "vocab_per_fold": [f["vocab"] for f in folds],
        "fold_bits_unigram": [bits_from_ll(np.array(f["ll_unigram"]).sum(),
                                          np.array(f["line_tokens"]).sum()) for f in folds],
        "fold_bits_hmm": [bits_from_ll(np.array(f["ll_hmm"]).sum(),
                                      np.array(f["line_tokens"]).sum()) for f in folds],
    }
    for name, a, b in (("dU", ll_h, ll_u), ("dB", ll_h, ll_b), ("G1", ll_b, ll_u)):
        boot = bootstrap_diff(a, b, tok, fold_id)
        out[name + "_ci95"] = [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]
        out[name + "_ci99"] = [float(np.percentile(boot, 0.5)), float(np.percentile(boot, 99.5))]
        out[name + "_boot"] = [round(float(x), 6) for x in boot]
    return out


# ---------------------------------------------------------------- job runner
def load_lines(corpus, target=20000, target_letters=False):
    lines = C.load_corpus(corpus)
    if target_letters:
        out, n = [], 0
        rng = random.Random(SEED)
        order = list(range(len(lines)))
        rng.shuffle(order)
        for i in order:
            out.append(lines[i])
            n += sum(len(w) for w in lines[i][1])
            if n >= target:
                break
        return out
    return C.take_sample(lines, target=target)


def apply_shuffle(lines, mode, seed=SEED):
    rng = random.Random(seed)
    out = []
    for page, toks in lines:
        toks = list(toks)
        if mode == "sword":
            rng.shuffle(toks)
        elif mode == "sglyph":
            toks = ["".join(rng.sample(list(w), len(w))) for w in toks]
        out.append((page, toks))
    return out


def run_job(name, lines, level, k_from=None, vocab_cap=None, n_folds=5):
    lines = [toks for _, toks in lines]
    n = len(lines)
    folds = fold_assign(n, n_folds=n_folds)
    k_list = None
    r_list = None
    if k_from:
        ref = json.loads(Path(k_from).read_text())
        k_list = ref["summary"]["k_per_fold"]
        r_list = ref["summary"]["restart_per_fold"]
    results = []
    for f in range(n_folds):
        train = [lines[i] for i in range(n) if folds[i] != f]
        test = [lines[i] for i in range(n) if folds[i] == f]
        kp = k_list[f] if k_list else None
        rp = r_list[f] if r_list else None
        results.append(run_fold(train, test, level, k_per_fold=kp, restart_per_fold=rp,
                                vocab_cap=vocab_cap))
    summ = summarise(results)
    job = {
        "name": name,
        "level": level,
        "lines": n,
        "folds": n_folds,
        "vocab_cap": vocab_cap,
        "k_from": k_from,
        "summary": summ,
        "fold_results": [{k: v for k, v in r.items()} for r in results],
    }
    return job


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--level", choices=["word", "glyph"], required=True)
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--shuffle", default="none", choices=["none", "sword", "sglyph"])
    ap.add_argument("--target", type=int, default=20000)
    ap.add_argument("--target-letters", action="store_true")
    ap.add_argument("--vocab-cap", type=int, default=None)
    ap.add_argument("--k-from", default=None)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--synthetic", default=None,
                    choices=[None, "iid", "bigram", "hmm", "letters_iid", "letters_hmm"])
    ap.add_argument("--currier", default=None, choices=[None, "A", "B"])
    args = ap.parse_args()

    JOBS.mkdir(parents=True, exist_ok=True)
    lines = load_lines(args.corpus, target=args.target, target_letters=args.target_letters)
    if args.currier:
        labels = C.currier_labels()
        lines = [ln for ln in lines if labels.get(ln[0]) == args.currier]
    if args.shuffle != "none":
        lines = apply_shuffle(lines, args.shuffle)
    if args.synthetic:
        lines = make_synthetic(lines, args.synthetic)
    job = run_job(args.name, lines, args.level, k_from=args.k_from,
                  vocab_cap=args.vocab_cap, n_folds=args.folds)
    job["args"] = vars(args)
    out = JOBS / f"{args.name}.json"
    out.write_text(json.dumps(job))
    print(f"wrote {out}  dU={job['summary']['dU']:+.4f} dB={job['summary']['dB']:+.4f} "
          f"G1={job['summary']['G1']:+.4f} K={job['summary']['k_per_fold']}")


def make_synthetic(zl_lines, kind):
    """Known-answer synthetic corpora from the ZL sampled lines."""
    lengths = [len(t) for _, t in zl_lines]
    words = [w for _, t in zl_lines for w in t]
    rng = np.random.default_rng(SEED)
    if kind in ("iid", "letters_iid"):
        if kind == "iid":
            vocab = sorted(set(words))
            p = np.array([words.count(w) for w in vocab], dtype=float)
            p /= p.sum()
            out = []
            for L in lengths:
                out.append(("syn", list(rng.choice(vocab, size=L, p=p))))
            return out
        letters = [c for w in words for c in w]
        alpha = sorted(set(letters))
        p = np.array([letters.count(c) for c in alpha], dtype=float)
        p /= p.sum()
        out = []
        for _, toks in zl_lines:
            out.append(("syn", ["".join(rng.choice(alpha, size=len(w), p=p)) for w in toks]))
        return out
    if kind == "bigram":
        vocab = sorted(set(words))
        v = {w: i for i, w in enumerate(vocab)}
        M = len(vocab) + 1
        seqs = [np.array([v[w] for w in t]) for _, t in zl_lines]
        # 80/20 split for lambda
        idx = list(range(len(seqs)))
        rng.shuffle(idx)
        cut = int(0.8 * len(idx))
        tr = [seqs[i] for i in idx[:cut]]
        va = [seqs[i] for i in idx[cut:]]
        p_uni = fit_unigram(tr, M)
        best_lam, best_bits = None, np.inf
        for lam in LAMBDAS:
            P = fit_bigram(tr, M, p_uni, lam)
            ll = unit_ll_bigram(va, P, p_uni).sum()
            b = bits_from_ll(ll, n_tokens(va))
            if b < best_bits:
                best_bits, best_lam = b, lam
        P = fit_bigram(seqs, M, p_uni, best_lam)
        out = []
        for L in lengths:
            s = [int(rng.choice(M, p=p_uni))]
            for _ in range(L - 1):
                s.append(int(rng.choice(M, p=P[s[-1]])))
            out.append(("syn", [vocab[i] if i < len(vocab) else "unk" for i in s]))
        return out
    if kind == "hmm":
        vocab = sorted(set(words))
        v = {w: i for i, w in enumerate(vocab)}
        M = len(vocab) + 1
        seqs = [np.array([v[w] for w in t]) for _, t in zl_lines]
        p_uni = fit_unigram(seqs, M)
        pi, A, B, _, _ = H.fit_hmm(seqs, M, 3, p_uni, seed=SEED)
        out = []
        for L in lengths:
            state = int(rng.choice(3, p=pi))
            s = []
            for _ in range(L):
                s.append(int(rng.choice(M, p=B[state])))
                state = int(rng.choice(3, p=A[state]))
            out.append(("syn", [vocab[i] if i < len(vocab) else "unk" for i in s]))
        return out
    if kind == "letters_hmm":
        all_words = []
        for _, toks in zl_lines:
            all_words.extend(toks)
        alpha = sorted({c for w in all_words for c in w})
        a = {c: i for i, c in enumerate(alpha)}
        M = len(alpha) + 1
        seqs = [np.array([a[c] for c in w]) for w in all_words]
        p_uni = fit_unigram(seqs, M)
        pi, A, B, _, _ = H.fit_hmm(seqs, M, 3, p_uni, seed=SEED)
        out = []
        for _, toks in zl_lines:
            ws = []
            for w in toks:
                state = int(rng.choice(3, p=pi))
                s = []
                for _ in range(len(w)):
                    s.append(int(rng.choice(M, p=B[state])))
                    state = int(rng.choice(3, p=A[state]))
                ws.append("".join(alpha[i] if i < len(alpha) else "x" for i in s))
            out.append(("syn", ws))
        return out
    raise ValueError(kind)


if __name__ == "__main__":
    main()
