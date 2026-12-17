"""F3: section vocabulary profiles (B5 replication) on ZL, IT, GC + page-order permutations.

Monroe informative-Dirichlet log-odds z, a0=1000; tested pairs c_w>=25 and
y_sw>=5; page-shuffle null; significant iff p<0.01 and |z|>=3 and BH q<0.05.
Permutation distribution of the significant count uses rank p-values from the
same permutation pool (no BH in the permutation count; documented).
"""
import json, os, sys, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import c6lib as L

A0 = 1000.0
B = 1000
RNG = np.random.default_rng(20261216)
SECTIONS = ['herbal', 'astronomical', 'cosmological', 'biological', 'pharmaceutical', 'recipes']

def section_map():
    m = {}
    for row in open(os.path.join(L.PROJ, 'wave3', 'b5-sections', 'data', 'section_map.csv')):
        parts = row.strip().split(',')
        if parts[0] == 'page' or len(parts) < 2: continue
        m[parts[0]] = parts[1]
    return m

def z_scores(y, c, n_s, N, alpha):
    with np.errstate(divide='ignore', invalid='ignore'):
        d = np.log((y + alpha) / (n_s - y + A0 - alpha)) - np.log((c - y + alpha) / (N - n_s - (c - y) + A0 - alpha))
        z = d / np.sqrt(1.0 / (y + alpha) + 1.0 / (c - y + alpha))
    return d, z

def analyse(name, corpus, smap):
    page_tokens = collections.defaultdict(list)
    for locus, toks in corpus.items():
        page = locus.split('.')[0]
        page_tokens[page].extend(toks)
    pages = [p for p in page_tokens if smap.get(p) in SECTIONS]
    pages.sort(key=lambda p: page_rank(p))
    sec_of = np.array([SECTIONS.index(smap[p]) for p in pages])
    vocab = collections.Counter(t for p in pages for t in page_tokens[p])
    V = len(vocab)
    N = sum(vocab.values())
    words = sorted(w for w, c in vocab.items() if c >= 25)
    widx = {w: i for i, w in enumerate(words)}
    W = len(words)
    counts = np.zeros((len(pages), W), dtype=np.int64)
    for pi, p in enumerate(pages):
        for t in page_tokens[p]:
            j = widx.get(t)
            if j is not None: counts[pi, j] += 1
    c = counts.sum(0)
    alpha = A0 * (c + 0.5) / (N + 0.5 * V)
    page_sizes = counts.sum(1)
    n_s = np.array([page_sizes[sec_of == s].sum() for s in range(len(SECTIONS))])
    Y = np.array([counts[sec_of == s].sum(0) for s in range(len(SECTIONS))])
    tested = np.zeros((len(SECTIONS), W), dtype=bool)
    delta = np.zeros((len(SECTIONS), W)); zobs = np.zeros((len(SECTIONS), W))
    for s in range(len(SECTIONS)):
        d, z = z_scores(Y[s], c, n_s[s], N, alpha)
        delta[s], zobs[s] = d, z
        tested[s] = (Y[s] >= 5)
    # permutations: random page order, label sequence preserved (sizes fixed)
    zperm = np.zeros((B, len(SECTIONS), W), dtype=np.float32)
    order0 = np.arange(len(pages))
    sizes = [int((sec_of == s).sum()) for s in range(len(SECTIONS))]
    for b in range(B):
        perm = RNG.permutation(order0)
        start = 0
        for s in range(len(SECTIONS)):
            idx = perm[start:start + sizes[s]]
            y = counts[idx].sum(0)
            _, z = z_scores(y, c, n_s[s], N, alpha)
            zperm[b, s] = z
            start += sizes[s]
    # observed p
    p = np.ones((len(SECTIONS), W))
    for s in range(len(SECTIONS)):
        m = tested[s]
        if not m.any(): continue
        zp = zperm[:, s, :][:, m]
        obs = np.abs(zobs[s, m])
        p[s, m] = (1 + (np.abs(zp) >= obs).sum(0)) / (1 + B)
    # significance with BH per section
    sig = np.zeros((len(SECTIONS), W), dtype=bool)
    for s in range(len(SECTIONS)):
        m = tested[s]
        idx = np.where(m)[0]
        q = L.bh_qvalues(p[s, idx])
        sig[s, idx] = (p[s, idx] < 0.01) & (np.abs(zobs[s, idx]) >= 3) & (q < 0.05)
    # permutation distribution of the count (rank p, |z|>=3, no BH)
    perm_counts = np.zeros(B, dtype=int); perm_frac = np.zeros(B)
    ntest = int(tested.sum())
    for s in range(len(SECTIONS)):
        m = tested[s]
        if not m.any(): continue
        zp = np.abs(zperm[:, s, :][:, m])
        ranks = np.argsort(np.argsort(zp, axis=0), axis=0) + 1  # rank among B
        pb = ranks / (B + 1.0)
        perm_counts += ((pb < 0.01) & (zp >= 3)).sum(1)
    perm_frac = perm_counts / max(ntest, 1)
    out = {'name': name, 'pages': len(pages), 'tokens': int(N), 'types': int(V),
           'tested': int(ntest), 'significant': int(sig.sum()),
           'frac_p01_obs': round(float((p[tested] < 0.01).mean()), 4),
           'perm_count_max': int(perm_counts.max()), 'perm_count_p99': float(np.percentile(perm_counts, 99)),
           'perm_count_mean': round(float(perm_counts.mean()), 2),
           'per_section': {SECTIONS[s]: {'tested': int(tested[s].sum()), 'significant': int(sig[s].sum()),
                                        'frac_p01': round(float((p[s][tested[s]] < 0.01).mean()), 4) if tested[s].any() else None}
                            for s in range(len(SECTIONS))}}
    # Spearman of delta with ZL on exact-string words tested in both
    return out, delta, tested, words

def page_rank(page):
    import re
    m = re.match(r'f(\d+)([rv]?)(\d*)$', page)
    if m:
        return (int(m.group(1)), m.group(2), int(m.group(3) or 0))
    return (999, page, 0)

def main():
    corpora, meta, raw = L.get_corpora()
    smap = section_map()
    print('section map values:', collections.Counter(smap.values()))
    results = {}; deltas = {}; testeds = {}; wordsets = {}
    for name in ('ZL', 'IT', 'GCmapped', 'GCnative'):
        out, delta, tested, words = analyse(name, corpora[name], smap)
        results[name] = out; deltas[name] = delta; testeds[name] = tested; wordsets[name] = words
        print(name, json.dumps({k: out[k] for k in ('pages', 'tokens', 'types', 'tested', 'significant', 'frac_p01_obs', 'perm_count_max', 'perm_count_mean')}))
    # Spearman replication vs ZL
    from scipy.stats import spearmanr
    rep = {}
    for other in ('IT', 'GCmapped', 'GCnative'):
        zi = {w: i for i, w in enumerate(wordsets['ZL'])}
        oi = {w: i for i, w in enumerate(wordsets[other])}
        common = [w for w in wordsets['ZL'] if w in oi]
        rhos = {}
        for s, sec in enumerate(SECTIONS):
            xs = [deltas['ZL'][s, zi[w]] for w in common if testeds['ZL'][s, zi[w]] and testeds[other][s, oi[w]]]
            ys = [deltas[other][s, oi[w]] for w in common if testeds['ZL'][s, zi[w]] and testeds[other][s, oi[w]]]
            rhos[sec] = (round(float(spearmanr(xs, ys)[0]), 4), len(xs)) if len(xs) >= 5 else (None, len(xs))
        rep[other] = rhos
        print('Spearman ZL vs', other, rhos)
    json.dump({'results': results, 'spearman_vs_ZL': rep}, open(os.path.join(L.DATA, 'f3_sections.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
