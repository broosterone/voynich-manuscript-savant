#!/usr/bin/env python3
"""M3 position Markov: summary, model decomposition and permutation envelope.

Reads ../data/results_*.json (never the shared corpora beyond the parser) and
writes ../data/summary.json plus printed tables.

For each state space (ZL calibration):
  - stationary distribution pi of the ZL transition matrix
  - I(W;S): word-type / state mutual information over all tokens
  - I(S_i;S_{i+1}) of the Markov chain
  - data-processing bound min(I(W;S), I(S_i;S_{i+1}))
  - calibrated raw within-line MI of the induced adjacent-word distribution
  - permutation envelope: max over state permutations of the raw within-line MI
    (exhaustive for S3/S5, hill-climbing for S8)
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import corpora  # noqa: E402
import m3lib  # noqa: E402
import vstats  # noqa: E402

DATA = HERE.parent / "data"
SEED = m3lib.SEED


def load_zl():
    lines = [ln for ln in corpora.load_corpus("ZL") if len(ln) >= 2]
    vocab = sorted({w for ln in lines for w in ln})
    vi = {w: i for i, w in enumerate(vocab)}
    lid = [np.array([vi[w] for w in ln], dtype=np.int64) for ln in lines]
    return lid, vocab


def stationary(T):
    K = T.shape[0]
    # left eigenvector of T for eigenvalue 1
    vals, vecs = np.linalg.eig(T.T)
    k = np.argmin(np.abs(vals - 1.0))
    pi = np.real(vecs[:, k])
    pi = np.abs(pi)
    return pi / pi.sum()


def mi_word_state(E, pi):
    """I(W;S) for P(W|S) rows and stationary pi."""
    pw = pi @ E
    out = 0.0
    for s in range(len(pi)):
        if pi[s] == 0:
            continue
        m = E[s] > 0
        out += pi[s] * float(np.sum(E[s][m] * np.log2(E[s][m] / pw[m])))
    return out


def chain_mi(T, pi):
    """I(S_i; S_{i+1}) for the stationary chain."""
    J = pi[:, None] * T
    ps = J.sum(axis=1)
    pt = J.sum(axis=0)
    m = J > 0
    return float(np.sum(J[m] * np.log2(J[m] / np.outer(ps, pt)[m])))


def mixture_mi(E, pi_tilde, sigma, mask):
    """Raw within-line MI of pairs (s, sigma(s)) for s in mask, weights pi_tilde."""
    idx = np.nonzero(mask)[0]
    A = (np.sqrt(pi_tilde[idx])[:, None] * E[idx]).T          # V x m
    B = (np.sqrt(pi_tilde[idx])[:, None] * E[sigma[idx]]).T   # V x m
    J = A @ B.T
    J = np.maximum(J, 0.0)
    p1 = J.sum(axis=1)
    p2 = J.sum(axis=0)
    nz = J > 0
    return float(np.sum(J[nz] * np.log2(J[nz] / np.outer(p1, p2)[nz])))


def glyph_dists(E, vocab, glyphs, vstats):
    """State-conditional distributions of a word's last and first glyph."""
    k_last, k_first = {}, {}
    for t, gs in enumerate(glyphs):
        k_last.setdefault(gs[-1], len(k_last))
        k_first.setdefault(gs[0], len(k_first))
    A = np.zeros((E.shape[0], len(k_last)))
    B = np.zeros((E.shape[0], len(k_first)))
    for t, gs in enumerate(glyphs):
        A[:, k_last[gs[-1]]] += E[:, t]
        B[:, k_first[gs[0]]] += E[:, t]
    return A, B


def glyph_envelope(A, B, pi, space):
    """Within-line raw I(last glyph; first glyph) over all state permutations."""
    mask = np.ones(space.K, dtype=bool)
    mask[space.terminal] = False
    pi_t = pi / pi[mask].sum()
    best, best_sig = -1.0, None
    for perm in itertools.permutations(range(space.K)):
        sigma = np.array(perm)
        J = np.zeros((A.shape[1], B.shape[1]))
        for s in np.nonzero(mask)[0]:
            J += pi_t[s] * np.outer(A[s], B[sigma[s]])
        p1 = J.sum(axis=1)
        p2 = J.sum(axis=0)
        nz = J > 0
        v = float(np.sum(J[nz] * np.log2(J[nz] / np.outer(p1, p2)[nz])))
        if v > best:
            best, best_sig = v, sigma
    return best, best_sig


def envelope(E, pi, space, exhaustive):
    mask = np.ones(space.K, dtype=bool)
    mask[space.terminal] = False
    pi_t = pi / pi[mask].sum()
    if exhaustive:
        best, best_sig = -1.0, None
        for perm in itertools.permutations(range(space.K)):
            sigma = np.array(perm)
            v = mixture_mi(E, pi_t, sigma, mask)
            if v > best:
                best, best_sig = v, sigma
        return best, best_sig
    # hill climbing over swaps from identity and from the ZL cycle
    def climb(sigma):
        cur = mixture_mi(E, pi_t, sigma, mask)
        improved = True
        while improved:
            improved = False
            for a in range(space.K):
                for b in range(a + 1, space.K):
                    cand = sigma.copy()
                    cand[a], cand[b] = cand[b], cand[a]
                    v = mixture_mi(E, pi_t, cand, mask)
                    if v > cur + 1e-12:
                        cur, sigma, improved = v, cand, True
        return cur, sigma
    best, best_sig = climb(np.arange(space.K))
    v2, s2 = climb(np.roll(np.arange(space.K), 1))
    if v2 > best:
        best, best_sig = v2, s2
    return best, best_sig


GLYPHS_ZL = None


def main():
    global GLYPHS_ZL
    decisions_only = "--decisions-only" in sys.argv
    lid, vocab = load_zl()
    GLYPHS_ZL = [vstats.split_glyphs(w) for w in vocab]
    V = len(vocab)
    out = {}
    if decisions_only:
        prev = json.loads((DATA / "summary.json").read_text())
        out = {k: prev[k] for k in ("S3", "S5", "S8") if k in prev}
    for name in (() if decisions_only else ("S3", "S5", "S8")):
        space = m3lib.SPACES[name]
        T = m3lib.transition_matrix(space, lid)
        E = m3lib.emission_matrices(space, lid, V)
        pi = stationary(T)
        i_ws = mi_word_state(E, pi)
        i_ss = chain_mi(T, pi)
        mask = np.ones(space.K, dtype=bool)
        mask[space.terminal] = False
        pi_t = pi / pi[mask].sum()
        raw_cal = mixture_mi(E, pi_t, np.arange(space.K), mask)
        A, B = glyph_dists(E, vocab, GLYPHS_ZL, vstats)
        i_as = mi_word_state(A, pi)
        i_bs = mi_word_state(B, pi)
        genv, gsig = glyph_envelope(A, B, pi, space)
        # calibrated within-line glyph-level raw MI
        J = np.zeros((A.shape[1], B.shape[1]))
        Tw = T.copy()
        Tw[space.terminal, :] = 0.0
        for s in np.nonzero(mask)[0]:
            row = Tw[s] / Tw[s].sum()
            for t in np.nonzero(row)[0]:
                J += pi_t[s] * row[t] * np.outer(A[s], B[t])
        p1 = J.sum(axis=1); p2 = J.sum(axis=0); nz = J > 0
        gcal = float(np.sum(J[nz] * np.log2(J[nz] / np.outer(p1, p2)[nz])))
        env, env_sig = envelope(E, pi, space, exhaustive=(name != "S8"))
        # terminating envelope: permutations that keep the terminal state
        # terminal, so generated lines always end.
        others = [s for s in range(space.K) if s != space.terminal]
        best_t, best_ts = -1.0, None
        if space.K <= 5:
            for perm in itertools.permutations(others):
                sigma = np.arange(space.K)
                sigma[others] = perm
                v = mixture_mi(E, pi_t, sigma, mask)
                if v > best_t:
                    best_t, best_ts = v, sigma
        else:
            sigma = np.arange(space.K)
            cur = mixture_mi(E, pi_t, sigma, mask)
            improved = True
            while improved:
                improved = False
                for a in others:
                    for b in others:
                        if b <= a:
                            continue
                        cand = sigma.copy()
                        cand[a], cand[b] = cand[b], cand[a]
                        v = mixture_mi(E, pi_t, cand, mask)
                        if v > cur + 1e-12:
                            cur, sigma, improved = v, cand, True
            best_t, best_ts = cur, sigma
        out[name] = {"pi": pi.tolist(), "I_W_S": i_ws, "I_S_S": i_ss,
                     "I_lastglyph_S": i_as, "I_firstglyph_S": i_bs,
                     "glyph_bound": min(i_as, i_bs, i_ss),
                     "glyph_raw_mi_calibrated": gcal,
                     "glyph_raw_mi_envelope": genv,
                     "glyph_envelope_sigma": None if gsig is None else gsig.tolist(),
                     "bound": min(i_ws, i_ss), "raw_mi_calibrated": raw_cal,
                     "raw_mi_permutation_envelope": env,
                     "envelope_sigma": None if env_sig is None else env_sig.tolist(),
                     "raw_mi_terminating_envelope": best_t,
                     "terminating_sigma": None if best_ts is None else best_ts.tolist()}
        print(f"{name}: pi {np.round(pi, 3)}  I(W;S) {i_ws:.4f}  I(S;S') {i_ss:.4f}  "
              f"bound {min(i_ws, i_ss):.4f}  raw calibrated {raw_cal:.4f}  "
              f"envelope {env:.4f}  sigma {env_sig}  terminating {best_t:.4f}  sigma {best_ts}")
        print(f"      glyph: I(A;S) {i_as:.4f}  I(B;S) {i_bs:.4f}  bound {min(i_as, i_bs, i_ss):.4f}  "
              f"raw calibrated {gcal:.4f}  envelope {genv:.4f}  sigma {gsig}")

    # summary of the decision tables from results_ZL.json
    rz = json.loads((DATA / "results_ZL.json").read_text()) if (DATA / "results_ZL.json").exists() else None
    if rz is not None:
        obs = rz["observed"]
        marg = 0.01
        decisions = {}
        for tag, entry in rz["psm"].items():
            m = entry["summary"]["sdep_delta"]["mean"]
            lo, hi = entry["summary"]["sdep_delta"]["q025"], entry["summary"]["sdep_delta"]["q975"]
            verdict = ("EXPLAINED" if abs(m - obs["sdep_delta"]) <= marg else
                       ("UNDER-EXPLAINED" if m < obs["sdep_delta"] - marg else "OVERSHOOT"))
            val = {}
            for stat in ("NMI3", "LR_MI"):
                iv = entry["summary"][stat]
                val[stat] = bool(iv["q025"] <= obs[stat] <= iv["q975"])
            decisions[tag] = {"sdep_mean": m, "sdep_q025": lo, "sdep_q975": hi,
                              "gap_to_observed": obs["sdep_delta"] - m, "verdict": verdict,
                              "validation": val}
            print(f"{tag:10s}: sdep {m:+.4f} [{lo:+.4f}, {hi:+.4f}]  "
                  f"verdict {verdict}  validation {val}")
        out["decisions"] = decisions
        out["observed"] = {k: obs[k] for k in ("sdep_delta", "NMI3", "NMI5", "LR_MI", "LR_JSD")}
    with open(DATA / "summary.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("wrote data/summary.json")


if __name__ == "__main__":
    main()
