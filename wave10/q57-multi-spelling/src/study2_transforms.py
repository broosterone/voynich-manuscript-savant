"""Study 2: R under repertoire transformations of reference texts, and Voynich R."""
import json, random, sys, zlib
from collections import Counter
sys.path.insert(0, 'src')
import corpora, repertoire as rp

VOY = corpora.VOY
PROJ = corpora.PROJ
rng = random.Random(20261216)

# ---------- Voynich R, 9,000 words per language, real pages ----------
voy = {}
for tr, path in [('ZL', VOY + '/ZL3b-n.txt'), ('IT', VOY + '/IT2a-n.txt')]:
    for lang in ('A', 'B'):
        pages = rp.voynich_pages(path, lang)
        kept = rp.truncate_pages(pages, 9000)
        n = sum(len(p) for p in kept)
        r, obs, exp = rp.R_blocks(kept)
        voy[tr + '-' + lang] = dict(R=r, obs=obs, exp=exp, words=n, pages=len(kept),
                                   types=len(set(t for p in kept for t in p)))

# ---------- reference texts: 9,000 tokens, 150-word pages ----------
refs = {
    'LATIN-AUG': corpora.plain_text_tokens(PROJ + '/wave4/b7-paragraphs/data/augustine_confessiones_latin.txt'),
    'LATIN-CAE': corpora.plain_text_tokens(PROJ + '/wave4/b7-paragraphs/data/caesar_gallic_wars_latin.txt'),
    'ITALIAN': corpora.plain_text_tokens(PROJ + '/wave3/c4-battery/data/pg45334_raw.txt'),
    'TIMM': corpora.plain_text_tokens(PROJ + '/wave7/g1-position-dependence/data/timm_selfcitation.txt'),
    'NAIBBE-C': corpora.plain_text_tokens(PROJ + '/wave1/c1-naibbe/data/naibbe_ciphertext.txt'),
}
N0 = 9000

def types_of(toks):
    return len(set(toks))

base = {}
for name, toks in refs.items():
    t = toks[:N0]
    r, obs, exp = rp.R_blocks(rp.paginate(t))
    base[name] = dict(R=r, obs=obs, exp=exp, words=len(t), types=types_of(t))

# ---------- transformations on a 9,000-token text ----------
def split_rand(tokens, k, seed):
    r = random.Random(seed)
    out = []
    for w in tokens:
        out.append(w + '~' + str(r.randrange(k)))
    return out

def split_zipf(tokens, kmax):
    freq = Counter(tokens)
    order = sorted(freq, key=lambda w: -freq[w])
    T = len(order)
    k = {w: 1 + int((kmax - 1) * (i / max(T - 1, 1))) for i, w in enumerate(order)}
    rr = random.Random(777)
    return [w + '~' + str(rr.randrange(k[w])) for w in tokens]

def split_context2(tokens):
    out, prev = [], ''
    for w in tokens:
        j = zlib.crc32(prev.encode()) % 2
        out.append(w + '~' + str(j))
        prev = w
    return out

def merge_map(tokens, key):
    rep = {}
    for w in set(tokens):
        rep[w] = key(w)
    return [rep[w] for w in tokens]

def merge_edit1(tokens):
    types = sorted(set(tokens))
    parent = {w: w for w in types}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in rp.edit1_pairs(types):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    return [find(w) for w in tokens], {w: find(w) for w in types}

def merge_random_like(tokens, sizes):
    types = sorted(set(tokens))
    r = random.Random(4242)
    r.shuffle(types)
    rep, i = {}, 0
    for s in sizes:
        label = types[i] + '#'
        for w in types[i:i + s]:
            rep[w] = label
        i += s
    return [rep[w] for w in tokens]

def run_variants(name, toks):
    t = toks[:N0]
    res = {}
    def add(tag, tt):
        r, obs, exp = rp.R_blocks(rp.paginate(tt))
        res[tag] = dict(R=r, obs=obs, exp=exp, types=types_of(tt))
    add('ID', t)
    for k in (2, 3, 5):
        add('SPLIT-RAND-%d' % k, split_rand(t, k, 100 + k))
    for k in range(2, 11):
        add('SPLIT-ZIPF-%d' % k, split_zipf(t, k))
    add('SPLIT-CONTEXT-2', split_context2(t))
    merged, w2root = merge_edit1(t)
    add('MERGE-EDIT1', merged)
    comp = Counter(w2root.values())   # component sizes in types
    sizes = sorted(comp.values(), reverse=True)
    rs = []
    for _ in range(200):
        tt = merge_random_like(t, sizes)
        r, _, _ = rp.R_blocks(rp.paginate(tt))
        rs.append(r)
    rs.sort()
    res['MERGE-RANDOM'] = dict(R=rs[len(rs) // 2], R_lo=rs[10], R_hi=rs[-10],
                               types=types_of(merge_random_like(t, sizes)), reps=200)
    add('MERGE-STEM4', merge_map(t, lambda w: w[:4]))
    add('COMBINED', merge_edit1(split_zipf(t, 5))[0])
    return res

trans = {}
for name in ('LATIN-AUG', 'LATIN-CAE', 'ITALIAN'):
    trans[name] = run_variants(name, refs[name])

json.dump(dict(voynich=voy, references=base, transformations=trans),
          open('data/study2_transforms.json', 'w'), indent=1)

print('VOYNICH (9,000 words, real pages):')
for k, v in voy.items():
    print('  %-6s R=%.3f obs=%d exp=%.1f words=%d pages=%d types=%d' %
          (k, v['R'], v['obs'], v['exp'], v['words'], v['pages'], v['types']))
print('REFERENCES (9,000 tokens, 150-word pages):')
for k, v in base.items():
    print('  %-10s R=%.4f obs=%d exp=%.1f types=%d' % (k, v['R'], v['obs'], v['exp'], v['types']))
for name in trans:
    print('TRANSFORMS on', name)
    for tag, v in trans[name].items():
        extra = '' if 'R_lo' not in v else ' [%.3f, %.3f]' % (v['R_lo'], v['R_hi'])
        print('  %-18s R=%.3f%s types=%d' % (tag, v['R'], extra, v['types']))
