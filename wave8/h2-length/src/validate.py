"""H2 length control - known-answer validation.

Builds three synthetic corpora from ZL's own line structure and vocabulary:

  SYN-LEN      lengths i.i.d. from ZL's marginal length distribution, words
               i.i.d. from the empirical P(W | length).  Dependence between
               neighbours is length-mediated by construction -> LENGTH ARTIFACT.
  SYN-POS-LEN  lengths from a first-order Markov chain fitted on ZL lengths,
               words i.i.d. from P(W | length).  Length chaining, nothing else
               -> LENGTH ARTIFACT (conditioning on the length pair must absorb it).
  SYN-COPY     words i.i.d. from the ZL unigram, but with probability 0.10 the
               previous word is copied.  Not length-mediated
               -> NOT LENGTH-MEDIATED.

Usage: python3 validate.py  (writes data/validate.json and a log)
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from h2lib import Corpus, LEN_CAP  # noqa: E402
from analyze import analyze, build_corpora  # noqa: E402

DATA = HERE.parent / "data"
SEED = 20261216


def fitted_tables(corp, min_n=5):
    slots = corp.clean_slots(min_n)
    wid = corp.slot_w[slots]
    L = np.minimum(corp.wlen[wid], LEN_CAP)
    K = LEN_CAP + 1   # length values are 1..10; state 0 is unused
    p_l = np.bincount(L, minlength=K).astype(float)
    p_l /= p_l.sum()
    pw_l = []
    for l in range(K):
        cnt = np.bincount(wid[L == l], minlength=len(corp.vocab)).astype(float)
        if cnt.sum() > 0:
            pw_l.append(cnt / cnt.sum())
        else:  # length never observed: never sampled, any distribution works
            pw_l.append(np.ones(len(corp.vocab)) / len(corp.vocab))
    # first-order transition on consecutive slots inside lines
    trans = np.zeros((K, K))
    starts = np.zeros(K)
    for li in range(corp.n_lines):
        off, n = corp.offsets[li], corp.lengths[li]
        if n < min_n:
            continue
        w = corp.slot_w[off:off + n]
        ok = w >= 0
        if not ok.any():
            continue
        ls = np.minimum(corp.wlen[w[ok]], LEN_CAP)
        starts[ls[0]] += 1
        for a, b in zip(ls[:-1], ls[1:]):
            trans[a, b] += 1
    starts /= starts.sum()
    rowsum = trans.sum(axis=1, keepdims=True)
    trans = np.divide(trans, rowsum, out=np.zeros_like(trans), where=rowsum > 0)
    return p_l, pw_l, starts, trans


def sample(corp, mode, p_l, pw_l, starts, trans, rng):
    K = trans.shape[0]
    p_uni = np.bincount(corp.slot_w[corp.slot_w >= 0],
                       minlength=len(corp.vocab)).astype(float)
    p_uni /= p_uni.sum()
    lines = []
    for li in range(corp.n_lines):
        off, n = corp.offsets[li], corp.lengths[li]
        w = corp.slot_w[off:off + n]
        toks = []
        prev = None
        lprev = None
        for i in range(n):
            if w[i] < 0:
                continue
            if mode == "len":
                l = int(rng.choice(K, p=p_l))
            else:  # poslen
                l = int(rng.choice(K, p=trans[lprev] if lprev is not None else starts))
            if mode == "copy" and prev is not None and rng.random() < 0.10:
                wid = prev
            else:
                p = p_uni if mode == "copy" else pw_l[l]
                wid = int(rng.choice(len(corp.vocab), p=p))
            toks.append(corp.vocab[wid])
            prev = wid
            lprev = l if mode != "copy" else None
        lines.append(toks)
    return lines


def main():
    rng = np.random.default_rng(SEED)
    zl = build_corpora()["ZL"]
    p_l, pw_l, starts, trans = fitted_tables(zl)
    out = {}
    log = []
    for mode, expect in (("len", "LENGTH ARTIFACT"), ("poslen", "LENGTH ARTIFACT"),
                         ("copy", "NOT LENGTH-MEDIATED")):
        lines = sample(zl, mode, p_l, pw_l, starts, trans, rng)
        corp = Corpus(lines, "SYN-" + mode.upper())
        res = analyze(corp, 5, 199, 99, rng)
        out[mode] = {"expect": expect, "result": res}
        w, g = res["word"], res["glyph"]
        log.append("%s: expect %s" % (mode, expect))
        log.append("  word  Delta_MI %.4f  CMIc r %.3f  CMIe r %.3f" % (
            w["Delta"], w["CMI_coarse_share_residual"], w["CMI_exact_share_residual"]))
        log.append("  glyph Delta_dep %.4f  CMIe r %.3f  CMIc r %.3f" % (
            g["Delta"], g["CMI_exact_share_residual"], g["CMI_coarse_share_residual"]))
        print("\n".join(log[-3:]), flush=True)
    with open(DATA / "validate.json", "w") as fh:
        json.dump(out, fh, indent=1)
    (DATA / "validate.log").write_text("\n".join(log) + "\n")
    print("written data/validate.json")


if __name__ == "__main__":
    main()
