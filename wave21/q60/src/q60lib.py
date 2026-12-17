"""Q60 library: label-object association with two designs.

D1: pairwise similarity contrast (within page; Jaccard of char-bigrams by default).
D2: held-out kind prediction across pages (leave-one-page-out char n-gram models).

All inputs are frozen; no file outside wave21/q60 is written.
"""
import csv
from collections import Counter, defaultdict

import numpy as np

KIND = {'c': 'container', 'f': 'fragment', 's': 'star',
        'n': 'nymph', 't': 'tube', 'z': 'zodiac'}
KIND_LIST = ['container', 'fragment', 'star', 'nymph', 'tube', 'zodiac']
CONTRASTS = [('container', 'fragment'), ('nymph', 'tube')]
SEED = 20261217
B_MAIN = 10000
B_CONTROL = 999


def load_occurrences(path, transcription):
    """All label occurrences with an object qualifier, in file order."""
    rows = list(csv.DictReader(open(path)))
    return [dict(page=r['page'], token=r['token'], kind=KIND[r['qual']],
                 qual=r['qual'], section=r['section_range'])
            for r in rows if r['transcription'] == transcription and r['qual'] in KIND]


def by_page(occ):
    d = defaultdict(list)
    for o in occ:
        d[o['page']].append(o)
    return d


def mixed_pages(occ, min_tokens=2):
    """Pages with >= 2 kinds carrying >= min_tokens tokens each."""
    d = by_page(occ)
    out = {}
    for p, xs in d.items():
        cnt = Counter(x['kind'] for x in xs)
        if sum(1 for v in cnt.values() if v >= min_tokens) >= 2:
            out[p] = xs
    return out


def bigram_set(t):
    s = '^' + t + '$'
    return {s[i:i + 2] for i in range(len(s) - 1)}


def jaccard_sets(a, b):
    A, B = bigram_set(a), bigram_set(b)
    if not A or not B:
        return 0.0
    return len(A & B) / len(A | B)


def prefix_sim(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    m = max(len(a), len(b))
    return n / m if m else 0.0


# ---------------------------------------------------------------- D1
def d1_pages(mixed, ka, kb):
    return sorted(p for p, xs in mixed.items()
                  if ka in {x['kind'] for x in xs} and kb in {x['kind'] for x in xs})


def d1_prepare(occ, pages, ka, kb, sim=jaccard_sets):
    """Per page: similarity matrix S over the two contrast kinds and a 0/1 kind vector."""
    d = by_page(occ)
    prepped = []
    for p in pages:
        xs = [x for x in d[p] if x['kind'] in (ka, kb)]
        if len(xs) < 2:
            continue
        kinds = np.array([0 if x['kind'] == ka else 1 for x in xs])
        texts = [x['token'] for x in xs]
        n = len(xs)
        S = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                v = sim(texts[i], texts[j])
                S[i, j] = S[j, i] = v
        prepped.append(dict(page=p, n=n, S=S, kinds=kinds, texts=texts))
    return prepped


def _onehot(P, K):
    return (P[:, :, None] == np.arange(K)[None, None, :]).astype(np.float64)


def _pair_counts(kind_vec):
    n1 = int(kind_vec.sum())
    n0 = len(kind_vec) - n1
    return n1 * (n1 - 1) / 2 + n0 * (n0 - 1) / 2, n1 * n0


def d1_stat(prepped, B=B_MAIN, seed=SEED, length_matched=False):
    """Delta = mean same-kind similarity - mean different-kind similarity.

    Permutation: kind labels shuffled within each page. Pair counts are
    recomputed per permutation (they are invariant unless length matching).
    """
    rng = np.random.default_rng(seed)
    same_obs = diff_obs = 0.0
    ns_obs = nd_obs = 0.0
    perm_same = np.zeros(B)
    perm_diff = np.zeros(B)
    perm_ns = np.zeros(B)
    perm_nd = np.zeros(B)
    for pg in prepped:
        S, kinds, n = pg['S'], pg['kinds'], pg['n']
        iu = np.triu_indices(n, 1)
        if length_matched:
            lens = np.array([len(t) for t in pg['texts']])
            keep = np.abs(lens[iu[0]] - lens[iu[1]]) <= 1
            M = np.zeros((n, n))
            M[iu[0][keep], iu[1][keep]] = 1
            M = M + M.T
        else:
            M = np.ones((n, n))
            np.fill_diagonal(M, 0.0)
        Si = S * M
        total = Si[iu].sum()
        x1 = (kinds == 1).astype(float)
        x0 = 1 - x1
        so = 0.5 * (x1 @ Si @ x1 + x0 @ Si @ x0)
        ns, nd = _pair_counts(kinds)
        same_obs += so
        diff_obs += total - so
        ns_obs += ns
        nd_obs += nd
        P = np.argsort(rng.random((B, n)), axis=1)
        K = kinds[P]
        A = _onehot(K, 2)
        perm_same += 0.5 * np.einsum('bik,ij,bjk->b', A, Si, A)
        perm_ns += 0.5 * np.einsum('bik,ij,bjk->b', A, M, A)
        perm_diff += total - 0.5 * np.einsum('bik,ij,bjk->b', A, Si, A)
        perm_nd += M[iu].sum() - 0.5 * np.einsum('bik,ij,bjk->b', A, M, A)
    delta_obs = same_obs / ns_obs - diff_obs / nd_obs
    perm_delta = perm_same / perm_ns - perm_diff / perm_nd
    p = (1 + int(np.sum(perm_delta >= delta_obs))) / (1 + B)
    return dict(delta_obs=float(delta_obs), null_mean=float(perm_delta.mean()),
                null_q=[float(np.quantile(perm_delta, 0.025)),
                        float(np.quantile(perm_delta, 0.975))],
                p_greater=p, B=B, n_pages=len(prepped),
                n_same_pairs=int(ns_obs), n_diff_pairs=int(nd_obs))


# ---------------------------------------------------------------- D2
def _bigram_counts(tokens):
    c = {k: Counter() for k in KIND_LIST}
    for kind, tok in tokens:
        s = '^' + tok + '$'
        for i in range(len(s) - 1):
            c[kind][(s[i], s[i + 1])] += 1
    return c


def _char_counts(tokens):
    c = {k: Counter() for k in KIND_LIST}
    for kind, tok in tokens:
        for ch in tok:
            c[kind][ch] += 1
    return c


def _unigram_counts(tokens):
    c = {k: Counter() for k in KIND_LIST}
    for kind, tok in tokens:
        s = '^' + tok + '$'
        for ch in s:
            c[kind][ch] += 1
    return c


def _logprob_bigram(counter, vocab, alpha=0.5):
    V = len(vocab)
    idx = {ch: i for i, ch in enumerate(vocab)}
    C = np.zeros((V, V))
    for (a, b), n in counter.items():
        C[idx[a], idx[b]] = n
    tot = C.sum(axis=1)
    L = np.full((V, V), np.log(1.0 / V))
    for ia in range(V):
        if tot[ia] > 0:
            L[ia] = np.log((C[ia] + alpha) / (tot[ia] + alpha * V))
    return L, idx


def _logprob_unigram(counter, vocab, alpha=0.5):
    V = len(vocab)
    idx = {ch: i for i, ch in enumerate(vocab)}
    C = np.zeros(V)
    for a, n in counter.items():
        C[idx[a]] = n
    tot = C.sum()
    return np.log((C + alpha) / (tot + alpha * V)), idx


def d2_test(occ, pages, B=B_MAIN, seed=SEED, order=2, use_all_pages=False):
    """Held-out kind prediction.

    For each page P: kind models trained on all tokens of that kind on other
    pages; each token ranked among the 6 kinds (every kind keeps >= 8 training
    tokens in every fold). Normalised rank r=(rank-1)/5, average ties.
    T = mean r; smaller is better. Null: kinds shuffled within page.
    """
    rng = np.random.default_rng(seed)
    d = by_page(occ)
    pages = sorted(d.keys()) if use_all_pages else sorted(pages)
    vocab = sorted({ch for xs in d.values() for x in xs for ch in x['token']} | {'^', '$'})
    K = len(KIND_LIST)

    all_tokens = [(x['kind'], x['token']) for xs in d.values() for x in xs]
    if order == 2:
        counts_kind = _bigram_counts(all_tokens)
        counts_page = {p: _bigram_counts([(x['kind'], x['token']) for x in d[p]]) for p in pages}
    else:
        counts_kind = _unigram_counts(all_tokens)
        counts_page = {p: _unigram_counts([(x['kind'], x['token']) for x in d[p]]) for p in pages}

    R_all = {}
    for p in pages:
        models = []
        for k in KIND_LIST:
            cnt = counts_kind[k].copy()
            for key, v in counts_page[p][k].items():
                cnt[key] -= v
            if order == 2:
                models.append(_logprob_bigram(cnt, vocab))
            else:
                models.append(_logprob_unigram(cnt, vocab))
        xs = d[p]
        n = len(xs)
        R = np.zeros((n, K))
        for i, x in enumerate(xs):
            s = '^' + x['token'] + '$'
            if order == 2:
                units = [(s[j], s[j + 1]) for j in range(len(s) - 1)]
            else:
                units = list(s)
            scores = []
            for k in range(K):
                L, idx = models[k]
                if order == 2:
                    sc = sum(L[idx[a], idx[b]] for a, b in units)
                else:
                    sc = sum(L[idx[a]] for a in units)
                scores.append(sc)
            scores = np.array(scores)
            order_ix = np.argsort(-scores, kind='stable')
            ranks = np.empty(K)
            ranks[order_ix] = np.arange(1, K + 1)
            for v in np.unique(scores):
                m = scores == v
                if m.sum() > 1:
                    ranks[m] = ranks[m].mean()
            R[i] = (ranks - 1) / (K - 1)
        R_all[p] = (R, np.array([KIND_LIST.index(x['kind']) for x in xs]))

    N = sum(len(k) for _, k in R_all.values())
    r_true = np.concatenate([R[np.arange(len(k)), k] for R, k in R_all.values()])
    T_obs = float(r_true.mean())

    T_perm = np.zeros(B)
    for p, (R, kinds) in R_all.items():
        n = len(kinds)
        if n < 2:
            T_perm += R.mean(axis=1).sum() / N
            continue
        Pm = np.argsort(rng.random((B, n)), axis=1)
        Kp = kinds[Pm]
        Rb = np.broadcast_to(R, (B, n, R.shape[1]))
        vals = np.take_along_axis(Rb, Kp[:, :, None], axis=2)[:, :, 0]
        T_perm += vals.sum(axis=1) / N
    p_val = (1 + int(np.sum(T_perm <= T_obs))) / (1 + B)
    return dict(T_obs=T_obs, null_mean=float(T_perm.mean()),
                null_q=[float(np.quantile(T_perm, 0.025)),
                        float(np.quantile(T_perm, 0.975))],
                p_less=p_val, B=B, n_tokens=int(N), n_pages=len(pages))
