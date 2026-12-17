import sys, math, collections
import numpy as np
sys.path.insert(0, 'src')
from ivtff import parse, page_tokens


def h2_conditional_entropy(tokens):
    """Plug-in H(next char | prev char) over character bigrams inside tokens."""
    pair = collections.Counter()
    prev = collections.Counter()
    for t in tokens:
        for a, b in zip(t, t[1:]):
            pair[(a, b)] += 1
            prev[a] += 1
    n = sum(pair.values())
    if n == 0:
        return 0.0
    h = 0.0
    for (a, b), c in pair.items():
        p_ab = c / n
        p_b_given_a = c / prev[a]
        h -= p_ab * math.log2(p_b_given_a)
    return h


def suffix_vocab(pages_tokens, top2=20, top3=20):
    c2, c3 = collections.Counter(), collections.Counter()
    for toks in pages_tokens:
        for t in toks:
            if len(t) >= 2:
                c2[t[-2:]] += 1
            if len(t) >= 3:
                c3[t[-3:]] += 1
    return [s for s, _ in c2.most_common(top2)], [s for s, _ in c3.most_common(top3)]


def page_features(toks, suf2, suf3):
    n = len(toks)
    feats = {}
    for s in suf2:
        feats['suf2:' + s] = sum(1 for t in toks if t.endswith(s)) / n
    for s in suf3:
        feats['suf3:' + s] = sum(1 for t in toks if t.endswith(s)) / n
    types = len(set(toks))
    feats['h2'] = h2_conditional_entropy(toks)
    feats['ttr'] = types / n
    feats['herdan'] = math.log(types) / math.log(n) if n > 1 and types > 1 else 0.0
    lens = [len(t) for t in toks]
    feats['len_mean'] = float(np.mean(lens))
    feats['len_sd'] = float(np.std(lens))
    feats['len_short'] = sum(1 for x in lens if x <= 3) / n
    feats['len_long'] = sum(1 for x in lens if x >= 8) / n
    return feats


def build(path, min_tokens=50, require_L=False, feature_set='FS2'):
    """Return (pages, names, X, meta_subset, tokens_by_page)."""
    meta, pages = parse(path)
    toks = page_tokens(pages, 'P')
    keep = []
    for p, t in toks.items():
        if len(t) < min_tokens:
            continue
        if require_L and meta.get(p, {}).get('L') not in ('A', 'B'):
            continue
        keep.append(p)
    keep.sort()
    pooled = [toks[p] for p in keep]
    suf2, suf3 = suffix_vocab(pooled)
    rows = [page_features(toks[p], suf2, suf3) for p in keep]
    names = list(rows[0].keys())
    if feature_set == 'FS1':
        names = [n for n in names if n.startswith('suf')]
    X = np.array([[r[n] for n in names] for r in rows], dtype=float)
    X = (X - X.mean(0)) / np.where(X.std(0) > 0, X.std(0), 1.0)
    meta_sub = {p: meta.get(p, {}) for p in keep}
    return keep, names, X, meta_sub, {p: toks[p] for p in keep}
