"""Q09 restart-gate: three-level alignment test and frozen-rule power table.

Pre-registered in ../PRE-REGISTRATION.md (wave16/q09), including AMENDMENT 1.
No threshold here was chosen after seeing results.
"""
import argparse
import json
import math
import re
import time
from pathlib import Path

import numpy as np

NEG = -10**9
FOLD = str.maketrans({'j': 'i', 'k': 'c', 'v': 'u', 'w': 'u', 'x': 'c', 'y': 'i', 'z': 's'})
KEEP = set('abcdefghilmnopqrstu')  # 20 letters after folding
FILLERS = [chr(ord('A') + k) for k in range(19)]  # disjoint from EVA lowercase signs


def clean_zl(path):
    """Return the cleaned ZL sign stream (letters only, word separators dropped)."""
    words = []
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            if line.startswith('#'):
                continue
            text = line
            if line.lstrip().startswith('<'):
                k = line.find('>')
                if k < 0:
                    continue
                text = line[k + 1:]
            text = re.sub(r'\[[^\]]*\]', '', text)
            text = re.sub(r'\{[^}]*\}', '', text)
            text = re.sub(r'<[^>]*>', '', text)
            text = re.sub(r'@\d+;', '', text)
            text = re.sub(r'[^a-z.,]', '', text)
            for w in re.split(r'[.,]', text):
                if w:
                    words.append(w)
    return ''.join(words)


def load_gloss(path):
    txt = Path(path).read_text(encoding='utf-8', errors='replace').lower()
    txt = re.sub(r'[^a-z]', '', txt).translate(FOLD)
    return ''.join(ch for ch in txt if ch in KEEP)


def dp_align(match):
    """Monotone alignment of all gloss letters to a subsequence of signs.

    A[i, j] = max matches aligning the first i letters to a subsequence of the
    first j signs, every letter matched. A[i, j] = max(A[i, j-1], A[i-1, j-1] + m).
    """
    L, N = match.shape
    A = np.full((L + 1, N + 1), NEG, dtype=np.int32)
    A[0, :] = 0
    for i in range(1, L + 1):
        cand = A[i - 1, :N] + match[i - 1]
        A[i, 1:] = np.maximum.accumulate(cand)
    return A


def backtrack(A, match):
    """Deterministic path; prefers the match when both branches are optimal."""
    L, N = match.shape
    i, j = L, N
    pairs = []
    while i > 0:
        if j > 0 and A[i, j] == A[i - 1, j - 1] + match[i - 1, j - 1]:
            pairs.append((i - 1, j - 1))
            i -= 1
            j -= 1
        else:
            j -= 1
            if j < 0:
                raise RuntimeError('backtrack stuck')
    return pairs[::-1]


class Aligner:
    """Mapping f (gloss letter -> sign) fitted by proportional init + DP rounds."""

    def __init__(self, inventory):
        self.inv = list(inventory)
        self.idx = {s: k for k, s in enumerate(self.inv)}

    def _encode(self, G, S):
        letters = sorted(set(G))
        lidx = {g: k for k, g in enumerate(letters)}
        Gi = np.array([lidx[g] for g in G], dtype=int)
        Si = np.array([self.idx.get(s, -1) for s in S], dtype=int)
        return letters, lidx, Gi, Si

    def fit(self, G, S, rounds=4):
        L, N = len(G), len(S)
        letters, lidx, Gi, Si = self._encode(G, S)
        counts = np.zeros((len(letters), len(self.inv)), dtype=int)
        for i in range(L):
            j = min(int(round(i * N / L)), N - 1)
            if Si[j] >= 0:
                counts[Gi[i], Si[j]] += 1
        f = counts.argmax(axis=1)
        for _ in range(rounds):
            match = (Si[None, :] == f[Gi][:, None]).astype(np.int32)
            A = dp_align(match)
            pairs = backtrack(A, match)
            counts[:] = 0
            for i, j in pairs:
                if Si[j] >= 0:
                    counts[Gi[i], Si[j]] += 1
            newf = counts.argmax(axis=1)
            empty = counts.sum(axis=1) == 0
            newf[empty] = f[empty]
            f = newf
        match = (Si[None, :] == f[Gi][:, None]).astype(np.int32)
        A = dp_align(match)
        return f, lidx, A[L, N] / L

    def match_frozen(self, f, lidx, G, S):
        L, N = len(G), len(S)
        Gi = np.array([lidx.get(g, -1) for g in G], dtype=int)
        Si = np.array([self.idx.get(s, -1) for s in S], dtype=int)
        fg = np.where(Gi >= 0, f[np.clip(Gi, 0, None)], -1)
        match = (Si[None, :] == fg[:, None]).astype(np.int32)
        A = dp_align(match)
        return A[L, N] / L


def binom_tail(m, h, p):
    return sum(math.comb(m, k) * p**k * (1 - p)**(m - k) for k in range(h, m + 1))


def min_h(m, p0, alpha):
    # smallest h whose one-sided binomial tail is at most alpha
    for h in range(0, m + 1):
        if binom_tail(m, h, p0) <= alpha:
            return h
    return None


def power_table(ms=range(3, 41), ps=(0.5, 0.25, 1 / 26), alphas=(0.01, 0.0005),
                qs=(0.5, 0.6, 0.7, 0.8, 0.9)):
    out = {}
    for p0 in ps:
        for alpha in alphas:
            key = f'p0={p0:.6g};alpha={alpha:g}'
            entry = {'per_m': {}, 'min_m_power80': {}}
            for m in ms:
                h = min_h(m, p0, alpha)
                if h is None:
                    continue
                entry['per_m'][str(m)] = {
                    'h': h,
                    'power': {str(q): round(binom_tail(m, h, q), 4) for q in qs},
                }
            for q in qs:
                for m in ms:
                    h = min_h(m, p0, alpha)
                    if h is not None and binom_tail(m, h, q) >= 0.8:
                        entry['min_m_power80'][str(q)] = m
                        break
            out[key] = entry
    return out


def run(seed0=20261216, reps=100, perms=99, rounds=4, L=300, delta=30,
        zl_path=None, gloss_path=None, quick=False):
    if quick:
        reps, perms = 1, 2
    corpus = clean_zl(zl_path)
    gloss_all = load_gloss(gloss_path)
    N = L + delta
    vals, cnts = np.unique(np.array(list(corpus)), return_counts=True)
    order = np.argsort(-cnts, kind='stable')
    inventory = list(vals[order][:20])

    conditions = ['null_real', 'null_shuffled', 'true_sub']
    res = {c: [] for c in conditions}
    t0 = time.time()
    for ci, c in enumerate(conditions):
        for r in range(reps):
            rng = np.random.default_rng(seed0 + 1000 * (ci + 1) + r)
            goff = int(rng.integers(0, len(gloss_all) - L))
            G = gloss_all[goff:goff + L]
            soff = int(rng.integers(0, len(corpus) - N))
            span = corpus[soff:soff + N]
            if c == 'null_real':
                S = span
            elif c == 'null_shuffled':
                S = ''.join(rng.permutation(list(span)))
            else:
                perm = rng.permutation(20)
                ftrue = {g: inventory[perm[k]] for k, g in enumerate(sorted(KEEP))}
                stream = [ftrue[g] for g in G]
                for _ in range(delta):
                    stream.insert(int(rng.integers(0, len(stream) + 1)),
                                  FILLERS[int(rng.integers(0, len(FILLERS)))])
                S = ''.join(stream)
            al = Aligner(inventory)
            f, lidx, frac = al.fit(G, S, rounds=rounds)
            # L1: random mappings on the fixed alignment
            letters, lidx2, Gi, Si = al._encode(G, S)
            match = (Si[None, :] == f[Gi][:, None]).astype(np.int32)
            A = dp_align(match)
            pairs = backtrack(A, match)
            obs = sum(1 for i, j in pairs if Si[j] == f[Gi[i]])
            ge = 0
            for _ in range(199):
                fr = rng.integers(0, len(inventory), size=len(letters))
                cnt = sum(1 for i, j in pairs if Si[j] == fr[Gi[i]])
                if cnt >= obs:
                    ge += 1
            p_l1 = (1 + ge) / 200
            # L2: full refit under sign permutation
            ge = 0
            perm_S = np.array(list(S))
            for _ in range(perms):
                Sp = ''.join(rng.permutation(perm_S))
                _, _, frac_p = al.fit(G, Sp, rounds=rounds)
                if frac_p >= frac:
                    ge += 1
            p_l2 = (1 + ge) / (perms + 1)
            # L3: held out, mapping frozen
            half = L // 2
            half_s = int(round(half * N / L))
            fh, lidxh, _ = al.fit(G[:half], S[:half_s], rounds=rounds)
            frac_h = al.match_frozen(fh, lidxh, G[half:], S[half_s:])
            S2 = np.array(list(S[half_s:]))
            ge = 0
            for _ in range(perms):
                Sp = ''.join(rng.permutation(S2))
                if al.match_frozen(fh, lidxh, G[half:], Sp) >= frac_h:
                    ge += 1
            p_l3 = (1 + ge) / (perms + 1)
            res[c].append({'rep': r, 'frac_in': frac, 'p_L1': p_l1,
                           'p_L2': p_l2, 'frac_ho': frac_h, 'p_L3': p_l3})
        print(f'{c}: done in {time.time() - t0:.1f}s', flush=True)

    summary = {}
    for c in conditions:
        rows = res[c]
        summary[c] = {
            'n': len(rows),
            'median_frac_in': float(np.median([x['frac_in'] for x in rows])),
            'median_frac_ho': float(np.median([x['frac_ho'] for x in rows])),
            'P1_rate_pL1_lt_001': float(np.mean([x['p_L1'] < 0.01 for x in rows])),
            'P2_rate_pL2_lt_005': float(np.mean([x['p_L2'] < 0.05 for x in rows])),
            'P3_rate_pL3_lt_005': float(np.mean([x['p_L3'] < 0.05 for x in rows])),
            'P4_rate_pL3_lt_001': float(np.mean([x['p_L3'] < 0.01 for x in rows])),
        }
    return {'inventory': inventory, 'L': L, 'delta': delta, 'reps': reps,
            'perms': perms, 'summary': summary, 'per_replicate': res}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shared', default='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
    ap.add_argument('--gloss', default='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave2/c2-solver/data/latin_plain.txt')
    ap.add_argument('--out', default='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave16/q09/data/results.json')
    ap.add_argument('--quick', action='store_true')
    args = ap.parse_args()
    out = {'primary_delta30': run(delta=30, zl_path=args.shared + '/ZL3b-n.txt',
                                  gloss_path=args.gloss, quick=args.quick),
           'robustness_delta0': run(delta=0, zl_path=args.shared + '/ZL3b-n.txt',
                                    gloss_path=args.gloss, quick=args.quick),
           'power_table': power_table()}
    Path(args.out).write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v['summary'] for k, v in out.items() if 'summary' in v}, indent=1))


if __name__ == '__main__':
    main()
