"""Exploratory (not pre-registered): which split schemes move R, and how far."""
import sys, random, json
from collections import Counter
sys.path.insert(0, 'src')
import corpora, repertoire as rp

PROJ = corpora.PROJ
N0 = 9000
t = corpora.plain_text_tokens(PROJ + '/wave4/b7-paragraphs/data/augustine_confessiones_latin.txt')[:N0]
freq = Counter(t)
order = sorted(freq, key=lambda w: -freq[w])

def R(tokens):
    return rp.R_blocks(rp.paginate(tokens))[0]

def split_top(tokens, m, k):
    rr = random.Random(9)
    top = set(order[:m])
    return [w + '~' + str(rr.randrange(k)) if w in top else w for w in tokens]

def split_run_preserving(tokens):
    out, run, prev, idx = [], 0, None, 0
    for w in tokens:
        if w != prev:
            run += 1
        out.append(w + '~' + str(run % 2))
        prev = w
    return out

def split_weighted(tokens, p):
    rr = random.Random(11)
    return [w + '~' + ('1' if rr.random() < p else '0') for w in tokens]

res = {}
res['ID'] = dict(R=R(t), types=len(set(t)))
for m in (10, 30, 100, 300):
    for k in (2, 3):
        tt = split_top(t, m, k)
        res['SPLIT-TOP-%d-%d' % (m, k)] = dict(R=R(tt), types=len(set(tt)))
for tag, tt in [('SPLIT-RUN-PRESERVING', split_run_preserving(t)),
               ('SPLIT-WEIGHTED-0.9', split_weighted(t, 0.1)),
               ('SPLIT-WEIGHTED-0.5', split_weighted(t, 0.5))]:
    res[tag] = dict(R=R(tt), types=len(set(tt)))
json.dump(res, open('data/study2c_splits.json', 'w'), indent=1)
for k, v in res.items():
    print('%-22s R=%.3f types=%d' % (k, v['R'], v['types']))
print('Voynich reference: ZL-A R=1.042 types=2708 | ZL-B 1.149/2194 | IT-A 1.154/2762 | IT-B 1.163/2230')
