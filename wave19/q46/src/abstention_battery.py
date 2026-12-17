"""Q46 abstention battery.

Pre-registered in ../PRE-REGISTRATION.md (wave19/q46), written before this run.
Alignment engine (Aligner, dp_align, backtrack) adapted unchanged in substance
from wave16/q09/src/restart_gate.py. No threshold here was chosen after results.
"""
import argparse
import json
import re
import time
from pathlib import Path

import numpy as np

NEG = -10**9
FOLD = str.maketrans({'j': 'i', 'k': 'c', 'v': 'u', 'w': 'u', 'x': 'c', 'y': 'i', 'z': 's'})
KEEP = set('abcdefghilmnopqrstu')
FILLERS = [chr(ord('A') + k) for k in range(19)]


def zl_words(path):
    """Words of an IVTFF ZL file as lowercase EVA sign strings (letters only)."""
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
    return words


def plain_words(path):
    txt = Path(path).read_text(encoding='utf-8', errors='replace').lower()
    return re.findall(r'[a-z]+', txt)


def load_gloss(path):
    txt = Path(path).read_text(encoding='utf-8', errors='replace').lower()
    txt = re.sub(r'[^a-z]', '', txt).translate(FOLD)
    return ''.join(ch for ch in txt if ch in KEEP)


def dp_align(match):
    L, N = match.shape
    A = np.full((L + 1, N + 1), NEG, dtype=np.int32)
    A[0, :] = 0
    for i in range(1, L + 1):
        cand = A[i - 1, :N] + match[i - 1]
        A[i, 1:] = np.maximum.accumulate(cand)
    return A


def backtrack(A, match):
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


def fit_markov(words):
    """Order-2 character model with backoff, fitted on ZL words."""
    tri, bi, uni = {}, {}, {}
    for w in words:
        seq = ['^', '^'] + list(w) + ['$']
        for k in range(2, len(seq)):
            c = seq[k]
            tri.setdefault((seq[k - 2], seq[k - 1]), {})
            tri[(seq[k - 2], seq[k - 1])][c] = tri[(seq[k - 2], seq[k - 1])].get(c, 0) + 1
            bi.setdefault(seq[k - 1], {})
            bi[seq[k - 1]][c] = bi[seq[k - 1]].get(c, 0) + 1
            uni[c] = uni.get(c, 0) + 1
    lengths = [len(w) for w in words]
    return tri, bi, uni, lengths


def _draw(dist, rng):
    items = sorted(dist.items())
    cs = np.cumsum([v for _, v in items])
    u = rng.random() * cs[-1]
    k = int(np.searchsorted(cs, u))
    return items[min(k, len(items) - 1)][0]


def sample_markov(model, rng, n_words):
    tri, bi, uni, lengths = model
    out = []
    for _ in range(n_words):
        ln = int(lengths[rng.integers(0, len(lengths))])
        w = ['^', '^']
        for _ in range(ln):
            ctx = (w[-2], w[-1])
            if ctx in tri:
                c = _draw(tri[ctx], rng)
            elif w[-1] in bi:
                c = _draw(bi[w[-1]], rng)
            else:
                c = _draw(uni, rng)
            if c == '$':
                break
            w.append(c)
        out.append(''.join(w[2:]) or 'a')
    return out


def naibbe_witness(data_dir, L=300):
    """Ciphertext prefix covering exactly the first L truth letters.

    eval_truth_tokens.json holds, per line, one plaintext segment per cipher token.
    """
    cipher_lines = Path(data_dir, 'eval_cipher.txt').read_text(encoding='utf-8').splitlines()
    truth = json.loads(Path(data_dir, 'eval_truth_tokens.json').read_text(encoding='utf-8'))
    gloss, signs, n = [], [], 0
    for toks, segs in zip(cipher_lines, truth):
        toks = toks.split()
        assert len(toks) == len(segs), (len(toks), len(segs))
        for t, s in zip(toks, segs):
            gloss.append(s)
            signs.append(t)
            n += len(s)
            if n >= L:
                G = ''.join(gloss).lower().translate(FOLD)
                G = ''.join(ch for ch in G if ch in KEEP)
                S = ''.join(signs)
                return G, S
    raise RuntimeError('eval split shorter than L')


def run(seed0=20261216, reps=100, perms=99, rounds=4, L=300, delta=30,
        shared=None, gloss_path=None, timm_path=None, c2_dir=None, quick=False):
    if quick:
        reps, perms = 2, 5
    zw = zl_words(shared + '/ZL3b-n.txt')
    zstream = ''.join(zw)
    timm = ''.join(plain_words(timm_path))
    gloss_all = load_gloss(gloss_path)
    N = L + delta
    vals, cnts = np.unique(np.array(list(zstream)), return_counts=True)
    order = np.argsort(-cnts, kind='stable')
    inventory = list(vals[order][:20])
    markov = fit_markov(zw)

    def witness(kind, rng):
        if kind == 'null_real':
            o = int(rng.integers(0, len(zstream) - N))
            return zstream[o:o + N]
        if kind == 'null_shuffled':
            o = int(rng.integers(0, len(zstream) - N))
            return ''.join(rng.permutation(list(zstream[o:o + N])))
        if kind == 'adv_words':
            w = list(zw)
            rng.shuffle(w)
            s = ''.join(w)
            o = int(rng.integers(0, len(s) - N))
            return s[o:o + N]
        if kind == 'adv_markov':
            s = ''.join(sample_markov(markov, rng, 4000))
            o = int(rng.integers(0, len(s) - N))
            return s[o:o + N]
        if kind == 'adv_timm':
            o = int(rng.integers(0, len(timm) - N))
            return timm[o:o + N]
        raise ValueError(kind)

    conditions = ['null_real', 'null_shuffled', 'adv_words', 'adv_markov', 'adv_timm',
                  'true_sub', 'true_naibbe']
    res = {c: [] for c in conditions}
    t0 = time.time()
    for ci, c in enumerate(conditions):
        for r in range(reps):
            rng = np.random.default_rng(seed0 + 1000 * (ci + 1) + r)
            if c == 'true_naibbe':
                G, S = naibbe_witness(c2_dir, L=L)
            else:
                goff = int(rng.integers(0, len(gloss_all) - L))
                G = gloss_all[goff:goff + L]
                if c == 'true_sub':
                    perm = rng.permutation(20)
                    ftrue = {g: inventory[perm[k]] for k, g in enumerate(sorted(KEEP))}
                    stream = [ftrue[g] for g in G]
                    for _ in range(delta):
                        stream.insert(int(rng.integers(0, len(stream) + 1)),
                                      FILLERS[int(rng.integers(0, len(FILLERS)))])
                    S = ''.join(stream)
                else:
                    S = witness(c, rng)
            al = Aligner(inventory)
            f, lidx, frac = al.fit(G, S, rounds=rounds)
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
            ge = 0
            perm_S = np.array(list(S))
            for _ in range(perms):
                Sp = ''.join(rng.permutation(perm_S))
                _, _, frac_p = al.fit(G, Sp, rounds=rounds)
                if frac_p >= frac:
                    ge += 1
            p_l2 = (1 + ge) / (perms + 1)
            half = L // 2
            half_s = int(round(half * len(S) / L))
            fh, lidxh, _ = al.fit(G[:half], S[:half_s], rounds=rounds)
            frac_h = al.match_frozen(fh, lidxh, G[half:], S[half_s:])
            S2 = np.array(list(S[half_s:]))
            ge = 0
            for _ in range(perms):
                Sp = ''.join(rng.permutation(S2))
                if al.match_frozen(fh, lidxh, G[half:], Sp) >= frac_h:
                    ge += 1
            p_l3 = (1 + ge) / (perms + 1)
            res[c].append({'rep': r, 'L': len(G), 'N': len(S), 'frac_in': frac,
                           'p_L1': p_l1, 'p_L2': p_l2, 'frac_ho': frac_h, 'p_L3': p_l3})
        print(f'{c}: done in {time.time() - t0:.1f}s', flush=True)

    def rate(rows, key, cut, strict=True):
        vals_ = [x[key] for x in rows]
        return float(np.mean([(v < cut) if strict else (v <= cut) for v in vals_]))

    summary = {}
    for c in conditions:
        rows = res[c]
        summary[c] = {
            'n': len(rows),
            'median_frac_in': float(np.median([x['frac_in'] for x in rows])),
            'median_frac_ho': float(np.median([x['frac_ho'] for x in rows])),
            'median_p_L3': float(np.median([x['p_L3'] for x in rows])),
            'rate_pL1_lt_001': rate(rows, 'p_L1', 0.01),
            'rate_pL2_lt_005': rate(rows, 'p_L2', 0.05),
            'rate_pL3_lt_005': rate(rows, 'p_L3', 0.05),
            'rate_pL3_le_001': rate(rows, 'p_L3', 0.01, strict=False),
            'n_pL3_lt_005': int(sum(x['p_L3'] < 0.05 for x in rows)),
        }
    return {'inventory': inventory, 'L': L, 'delta': delta, 'reps': reps,
            'perms': perms, 'summary': summary, 'per_replicate': res}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shared', default='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
    ap.add_argument('--gloss', default='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave2/c2-solver/data/latin_plain.txt')
    ap.add_argument('--timm', default='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave2/e1-bounds/data/timm_selfcitation.txt')
    ap.add_argument('--c2', default='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave2/c2-solver/data')
    ap.add_argument('--out', default='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave19/q46/data/results.json')
    ap.add_argument('--quick', action='store_true')
    args = ap.parse_args()
    out = run(shared=args.shared, gloss_path=args.gloss, timm_path=args.timm,
              c2_dir=args.c2, quick=args.quick)
    Path(args.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out['summary'], indent=1))


if __name__ == '__main__':
    main()
