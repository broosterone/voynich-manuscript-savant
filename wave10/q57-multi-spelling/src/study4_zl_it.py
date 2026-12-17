"""Study 4: ZL vs IT as a real many-to-many spelling map, aligned by locus and slot."""
import json, sys
from collections import Counter
sys.path.insert(0, 'src')
import corpora, ivtff

VOY = corpora.VOY
CLEAN = corpora.CLEAN_RE

def lines(path):
    doc = ivtff.parse_file(path, path.split('/')[-1])
    out = {}
    for page in doc['page_order']:
        for ln, rec in doc['pages'][page]['lines'].items():
            if 'P' in rec['meta']:
                out[(page, ln)] = rec['tokens']
    return out

zl = lines(VOY + '/ZL3b-n.txt')
it = lines(VOY + '/IT2a-n.txt')
shared = sorted(set(zl) & set(it))
print('ZL lines', len(zl), 'IT lines', len(it), 'shared loci', len(shared))

same_len = sum(len(zl[k]) == len(it[k]) for k in shared)
pairs = []
for k in shared:
    for a, b in zip(zl[k], it[k]):
        if CLEAN.match(a) and CLEAN.match(b):
            pairs.append((a, b))
ident = sum(a == b for a, b in pairs)
print('lines with equal token count:', same_len, '/', len(shared))
print('aligned clean pairs:', len(pairs), 'identical:', ident, '= %.3f' % (ident / len(pairs)))

# Levenshtein distance distribution on aligned pairs
def lev(a, b, cap=5):
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return min(prev[-1], cap + 1)

dist = Counter(lev(a, b) for a, b in pairs)
tot = sum(dist.values())
print('edit distance distribution:', [(d, dist[d], round(dist[d] / tot, 3)) for d in sorted(dist)])

# the map is many-to-many: count ZL types with >1 IT spelling and vice versa
z2i = {}
i2z = {}
for a, b in pairs:
    z2i.setdefault(a, set()).add(b)
    i2z.setdefault(b, set()).add(a)
multi_z = sum(1 for v in z2i.values() if len(v) > 1)
multi_i = sum(1 for v in i2z.values() if len(v) > 1)
print('ZL types with >1 IT spelling:', multi_z, '/', len(z2i))
print('IT types with >1 ZL spelling:', multi_i, '/', len(i2z))

json.dump(dict(shared_loci=len(shared), equal_token_count_lines=same_len,
               aligned_clean_pairs=len(pairs), identical=ident, identity_rate=ident / len(pairs),
               edit_distance=dict((str(d), dist[d]) for d in sorted(dist)),
               zl_types_with_multiple_it_spellings=multi_z, it_types_with_multiple_zl_spellings=multi_i),
          open('data/study4_zl_it.json', 'w'), indent=1)
