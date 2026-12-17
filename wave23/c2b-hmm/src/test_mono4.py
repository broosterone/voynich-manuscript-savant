import sys; sys.path.insert(0,'src')
import numpy as np, time
from common import DATA, ALPHABET23, NgramLM, clean_line
from keyclimb import KeyClimber
from collections import Counter
text = clean_line(open(DATA+'/latin_lm.txt').read())
lm = NgramLM(text, order=3)
truth = [l.strip() for l in open(DATA+'/synth_truth.txt') if l.strip()]
rng = np.random.default_rng(7)
enc = {ALPHABET23[i]: ALPHABET23[rng.permutation(23)[i]] for i in range(23)}
lines_pieces = [[(enc[c],) for c in line] for line in truth]
lat = sorted(ALPHABET23, key=lambda c: -lm.counts[1].get(c, 0))
best = (-1e18, None)
t0 = time.time()
for restart in range(6):
    kc = KeyClimber(lines_pieces, lm, ALPHABET23, order=3, dir_alpha=0, pi=None, chi2_weight=0)
    if restart == 0:
        cnt = Counter(g for line in lines_pieces for tok in line for g in tok)
        gs = sorted(cnt, key=lambda g: -cnt[g])
        for j,g in enumerate(gs):
            kc.key[kc.keys.index(('U',g))] = ALPHABET23.index(lat[min(j, 22)])
    else:
        kc.key = rng.permutation(23)
    kc.refresh()
    kc.climb(rng, sweeps=40, T0=0.4, T1=0.005, swap_frac=1.0)
    s = kc.total_score()
    acc = np.mean([kc.letters_lines[li][i]==truth[li][i] for li in range(len(truth)) for i in range(len(truth[li]))])
    print('restart', restart, 'score', round(s,1), 'acc', round(float(acc),4), 't', round(time.time()-t0,1))
    if s > best[0]: best = (s, kc.key.copy())
