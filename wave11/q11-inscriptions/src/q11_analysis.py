"""Q11 confirmatory analysis, exactly as pre-registered in PRE-REGISTRATION.md.

Families A (9 isolated signs, f76r) and B (20 label words, f75v) on ZL and IT.
No phonetic value is assigned to any sign.
"""
import sys, json, random, collections, itertools
sys.path.insert(0, 'src')
from parse_ivtff import read_ivtff, page_loci

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
IT = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt'
SIGNS = ['s', 'd', 'q', 's', 'o', 'l', 'k', 'r', 's']
POOL_PAGES = ['f77r', 'f77v', 'f80r', 'f82r', 'f82v', 'f83v', 'f84r']
SEED = 20261216


def lcsubstr(a, b):
    best = 0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            v = prev[j] + 1 if x == y else 0
            cur.append(v)
            if v > best:
                best = v
        prev = cur
    return best


def substring_set(words, maxlen=12):
    s = set()
    for w in words:
        for i in range(len(w)):
            for j in range(i + 1, min(len(w), i + maxlen) + 1):
                s.add(w[i:j])
    return s


def best_match(w, sub):
    """Longest substring of w present in the precomputed substring set."""
    for L in range(min(len(w), 12), 0, -1):
        for i in range(len(w) - L + 1):
            if w[i:i + L] in sub:
                return L
    return 0


def prose_loci(loci, page):
    return [l for l in page_loci(loci, page) if l['klass'].startswith('P')]


def prose_words(loci, page):
    return [w for l in prose_loci(loci, page) for w in l['words']]


def label_pairs(loci, page):
    ls = [l for l in page_loci(loci, page) if l['klass'] == 'Ln']
    pairs = []
    for a, b in zip(ls[0::2], ls[1::2]):
        pairs.append((''.join(a['words']), ''.join(b['words'])))
    return pairs


def sign_sequence(loci, page):
    return [''.join(l['words']) for l in page_loci(loci, page) if l['klass'] == 'L0']


def neighbour_words(loci, page, direction):
    pl = page_loci(loci, page)
    out = []
    for i, l in enumerate(pl):
        if l['klass'] != 'L0':
            continue
        rng = range(i + 1, len(pl)) if direction == 'next' else range(i - 1, -1, -1)
        found = ''
        for j in rng:
            if pl[j]['words']:
                found = pl[j]['words'][0] if direction == 'next' else pl[j]['words'][-1]
                break
        out.append(found)
    return out


def poisson_binomial(pvals):
    pmf = [1.0]
    for p in pvals:
        new = [0.0] * (len(pmf) + 1)
        for i, v in enumerate(pmf):
            new[i] += v * (1 - p)
            new[i + 1] += v * p
        pmf = new
    return pmf


def markov_null(text_words, first, length, ndraw, rng):
    alphabet = sorted({g for w in text_words for g in w})
    trans = collections.defaultdict(collections.Counter)
    for w in text_words:
        for a, b in zip(w, w[1:]):
            trans[a][b] += 1
    alpha = len(alphabet)
    out = []
    for _ in range(ndraw):
        w = first
        while len(w) < length:
            c = trans[w[-1]] if w[-1] in trans else collections.Counter()
            tot = sum(c.values()) + 0.5 * alpha
            x = rng.random() * tot
            acc = 0.0
            for g in alphabet:
                acc += c[g] + 0.5
                if x <= acc:
                    w += g
                    break
            else:
                w += alphabet[-1]
        out.append(w)
    return out


def analyse(name, path):
    loci = read_ivtff(path)
    rng = random.Random(SEED)
    res = {'transcription': name}

    # ---------- Family A ----------
    signs = sign_sequence(loci, 'f76r')
    words76 = prose_words(loci, 'f76r')
    initials = [w[0] for w in words76 if w]
    freq = collections.Counter(initials)
    n = len(initials)
    a1 = []
    for s, nxt in zip(signs, neighbour_words(loci, 'f76r', 'next')):
        a1.append({'sign': s, 'next_word': nxt, 'match': bool(nxt) and s == nxt[0],
                   'p_null': freq.get(s, 0) / n})
    K = sum(x['match'] for x in a1)
    pmf = poisson_binomial([x['p_null'] for x in a1])
    res['A1'] = {'signs': signs, 'items': a1, 'K': K, 'p_poisson_binomial': sum(pmf[K:]),
                 'criterion': 'K>=5'}
    a3 = []
    for s, prv in zip(signs, neighbour_words(loci, 'f76r', 'prev')):
        a3.append({'sign': s, 'prev_word': prv, 'match': bool(prv) and s == prv[0],
                   'p_null': freq.get(s, 0) / n})
    res['A3'] = {'items': a3, 'K': sum(x['match'] for x in a3)}
    ini_str = ''.join(initials)
    obs2 = lcsubstr(''.join(SIGNS), ini_str)
    cnt = collections.Counter()
    N = 20000
    for _ in range(N):
        perm = SIGNS[:]
        rng.shuffle(perm)
        cnt[lcsubstr(''.join(perm), ini_str)] += 1
    p2 = sum(v for k, v in cnt.items() if k >= obs2) / N
    res['A2'] = {'lcsubstr': obs2, 'p_perm': p2, 'threshold': 6,
                 'null_tail': {str(k): sum(v for kk, v in cnt.items() if kk >= k) / N for k in range(3, 8)}}

    # ---------- Family B ----------
    pairs = label_pairs(loci, 'f75v')
    labels = [w for p in pairs for w in p]
    words75 = prose_words(loci, 'f75v')
    sub_all = substring_set(words75)
    S = {w: best_match(w, sub_all) for w in labels}
    adj_words = [w for l in page_loci(loci, 'f75v') if l['locus'] in (17, 38) and l['klass'].startswith('P') for w in l['words']]
    dist_words = [w for l in page_loci(loci, 'f75v') if 1 <= l['locus'] <= 12 or 43 <= l['locus'] <= 49 for w in (l['words'] if l['klass'].startswith('P') else [])]
    sub_adj, sub_dist = substring_set(adj_words), substring_set(dist_words)
    S_adj = {w: best_match(w, sub_adj) for w in labels}
    S_dist = {w: best_match(w, sub_dist) for w in labels}
    # foreign pool from Ln words of other M pages
    pool = []
    for p in POOL_PAGES:
        for l in page_loci(loci, p):
            if l['klass'] == 'Ln' and l['words']:
                pool.append(''.join(l['words']))
    pool = [w for w in pool if w.isalpha()]
    S_pool = {w: best_match(w, sub_all) for w in pool}
    S_pool_adj = {w: best_match(w, sub_adj) for w in pool}
    S_pool_dist = {w: best_match(w, sub_dist) for w in pool}
    by_len = collections.defaultdict(list)
    for w in pool:
        by_len[len(w)].append(w)
    all_pool = pool

    def draw_sets(nsets):
        sets = []
        for _ in range(nsets):
            cur = []
            for w in labels:
                cand = by_len.get(len(w)) or all_pool
                cur.append(rng.choice(cand))
            sets.append(cur)
        return sets

    N2 = 10000
    sets = draw_sets(N2)
    M = sum(S.values()) / len(labels)
    nullM = [sum(S_pool[w] for w in st) / len(st) for st in sets]
    pM = (1 + sum(1 for x in nullM if x >= M)) / (1 + N2)
    rec = sum(1 for w in labels if w in set(words75))
    nullrec = [sum(1 for w in st if w in set(words75)) for st in sets]
    prec = (1 + sum(1 for x in nullrec if x >= rec)) / (1 + N2)
    D = sum(S_adj[w] - S_dist[w] for w in labels) / len(labels)
    nullD = [sum(S_pool_adj[w] - S_pool_dist[w] for w in st) / len(st) for st in sets]
    pD = (1 + sum(1 for x in nullD if x >= D)) / (1 + N2)
    # B2 per-inscription Markov null
    b2 = []
    for w in labels:
        draws = markov_null(words75, w[0], len(w), 2000, rng)
        sd = [best_match(x, sub_all) for x in draws]
        pi = (1 + sum(1 for x in sd if x >= S[w])) / 2001
        b2.append({'label': w, 'S': S[w], 'p_markov': pi, 'linked': S[w] >= 4 and pi <= 0.0025})
    res['B'] = {
        'pairs': pairs, 'labels': labels, 'n_text_words': len(words75), 'pool': pool,
        'S': S, 'B1': {'M': M, 'p': pM, 'null_mean': sum(nullM) / N2, 'criterion': 'p<=0.01'},
        'B2': b2, 'B2_linked': [x['label'] for x in b2 if x['linked']],
        'B3': {'recurrence': rec, 'p': prec, 'null_mean': sum(nullrec) / N2},
        'B4': {'D': D, 'p': pD, 'null_mean': sum(nullD) / N2},
        'recurrent_labels': [w for w in labels if w in set(words75)],
    }
    return res


if __name__ == '__main__':
    out = {}
    for name, path in (('ZL', ZL), ('IT', IT)):
        out[name] = analyse(name, path)
    with open('data/results.json', 'w') as fh:
        json.dump(out, fh, indent=1)
    for name in ('ZL', 'IT'):
        r = out[name]
        print('=====', name)
        print('A1 K=%d p=%.5f' % (r['A1']['K'], r['A1']['p_poisson_binomial']), [(x['sign'], x['next_word'], x['match']) for x in r['A1']['items']])
        print('A2 lcsubstr=%d p=%.5f' % (r['A2']['lcsubstr'], r['A2']['p_perm']))
        print('A3 K=%d (descriptive)' % r['A3']['K'])
        b = r['B']
        print('B1 M=%.3f p=%.5f (null mean %.3f)' % (b['B1']['M'], b['B1']['p'], b['B1']['null_mean']))
        print('B2 linked:', b['B2_linked'], [(x['label'], x['S'], round(x['p_markov'], 4)) for x in b['B2']])
        print('B3 recurrence=%d p=%.5f (null mean %.2f)' % (b['B3']['recurrence'], b['B3']['p'], b['B3']['null_mean']))
        print('B4 D=%.3f p=%.5f (null mean %.3f)' % (b['B4']['D'], b['B4']['p'], b['B4']['null_mean']))
        print('recurrent labels:', b['recurrent_labels'])
        print('S:', b['S'])
