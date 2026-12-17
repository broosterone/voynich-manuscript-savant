"""Study 3 (v2): context interchangeability of edit-1 near-variant pairs, both frequencies matched.
Usage: python3 src/study3_context.py <NAME>  (appends to data/study3_context_v2.json)"""
import json, random, sys, os, time
from collections import Counter, defaultdict
sys.path.insert(0, 'src')
import corpora, repertoire as rp

PROJ, VOY = corpora.PROJ, corpora.VOY

def profile(tokens):
    prof = defaultdict(Counter)
    for i, w in enumerate(tokens):
        if i > 0:
            prof[w][tokens[i-1]] += 1
        if i + 1 < len(tokens):
            prof[w][tokens[i+1]] += 1
    return prof

def analyse(name, tokens, min_freq=10, seed=1):
    t0 = time.time()
    freq = Counter(tokens)
    prof = profile(tokens)
    eligible = sorted(w for w, f in freq.items() if f >= min_freq)
    pairs = rp.edit1_pairs(eligible)
    obs = [rp.cosine(prof[u], prof[v]) for u, v in pairs]
    fs = sorted(freq[w] for w in eligible)
    edges = [fs[min(len(fs)-1, int(q*len(fs)/10))] for q in range(11)]
    def decile(f):
        for d in range(10):
            if f <= edges[d+1] or d == 9:
                return d
        return 9
    by_dec = defaultdict(list)
    for w in eligible:
        by_dec[decile(freq[w])].append(w)
    pairset = set(pairs)
    rr = random.Random(seed)
    null = []
    for (u, v) in pairs:
        f1, f2 = sorted((freq[u], freq[v]), reverse=True)
        p1, p2 = by_dec[decile(f1)], by_dec[decile(f2)]
        if len(p1) < 2 or len(p2) < 2:
            continue
        for _ in range(30):
            a, b = rr.choice(p1), rr.choice(p2)
            if a != b and (a, b) not in pairset and (b, a) not in pairset:
                null.append(rp.cosine(prof[a], prof[b]))
                break
    mo, mn = rp.median(obs), rp.median(null)
    o_lo, o_hi = rp.bootstrap_ci(obs, reps=400, seed=seed)
    n_lo, n_hi = rp.bootstrap_ci(null, reps=400, seed=seed + 1)
    return dict(corpus=name, tokens=len(tokens), types=len(freq), eligible=len(eligible),
                pairs=len(pairs), null_pairs=len(null), obs_median=mo, null_median=mn, delta=mo - mn,
                obs_ci=[o_lo, o_hi], null_ci=[n_lo, n_hi],
                delta_ci=[o_lo - n_hi, o_hi - n_lo], seconds=round(time.time() - t0, 2))

def hom(tokens, k, seed):
    """Each occurrence gets a variant: base word + one digit (k variants, independent)."""
    rr = random.Random(seed)
    return [w + str(rr.randrange(k)) for w in tokens]

def get(name):
    if name == 'ZL':
        return [t for p in rp.voynich_pages(VOY + '/ZL3b-n.txt', 'A') + rp.voynich_pages(VOY + '/ZL3b-n.txt', 'B') for t in p]
    if name == 'IT':
        return [t for p in rp.voynich_pages(VOY + '/IT2a-n.txt', 'A') + rp.voynich_pages(VOY + '/IT2a-n.txt', 'B') for t in p]
    if name == 'LATIN-AUG':
        return corpora.plain_text_tokens(PROJ + '/wave4/b7-paragraphs/data/augustine_confessiones_latin.txt')
    if name == 'ITALIAN':
        return corpora.plain_text_tokens(PROJ + '/wave3/c4-battery/data/pg45334_raw.txt')
    if name == 'TIMM':
        return corpora.plain_text_tokens(PROJ + '/wave7/g1-position-dependence/data/timm_selfcitation.txt')
    if name == 'NAIBBE-C':
        return corpora.plain_text_tokens(PROJ + '/wave1/c1-naibbe/data/naibbe_ciphertext.txt')
    if name.startswith('HOM-'):
        k = int(name.split('-')[1])
        lat9 = corpora.plain_text_tokens(PROJ + '/wave4/b7-paragraphs/data/augustine_confessiones_latin.txt')[:9000]
        return hom(lat9, k, 20 + k)
    if name.endswith('-SHUF'):
        toks = list(get(name[:-5]))
        random.Random(5).shuffle(toks)
        return toks
    raise SystemExit('unknown corpus ' + name)

name = sys.argv[1]
res = analyse(name, get(name))
path = 'data/study3_context_v2.json'
out = json.load(open(path)) if os.path.exists(path) else {}
out[name] = res
json.dump(out, open(path, 'w'), indent=1)
print(json.dumps(res))
