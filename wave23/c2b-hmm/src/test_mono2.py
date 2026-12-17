import sys; sys.path.insert(0,'src')
import numpy as np
from common import DATA, ALPHABET23, NgramLM, clean_line
from keyclimb import KeyClimber
from collections import Counter
text = clean_line(open(DATA+'/latin_lm.txt').read())
lm = NgramLM(text, order=3)
truth = [l.strip() for l in open(DATA+'/synth_truth.txt') if l.strip()]
rng = np.random.default_rng(1)
perm = rng.permutation(23)
enc = {ALPHABET23[i]: ALPHABET23[perm[i]] for i in range(23)}
lines_pieces = [[(enc[c],) for c in line] for line in truth]
kc = KeyClimber(lines_pieces, lm, ALPHABET23, order=3, dir_alpha=0, pi=None, chi2_weight=0)
lat = sorted(ALPHABET23, key=lambda c: -lm.counts[1].get(c, 0))
cnt = Counter(g for line in lines_pieces for tok in line for g in tok)
gs = sorted(cnt, key=lambda g: -cnt[g])
for j,g in enumerate(gs):
    kc.key[kc.keys.index(('U',g))] = ALPHABET23.index(lat[min(j, 22)])
kc.refresh()
acc = lambda: np.mean([kc.letters_lines[li][i]==truth[li][i] for li in range(len(truth)) for i in range(len(truth[li]))])
print('init score', round(kc.total_score(),1), 'acc', round(float(acc()),4))
# greedy: exact best swap each sweep
for sw in range(12):
    improved = False
    order = rng.permutation(kc.nkeys)
    for k in order:
        k2 = int(rng.integers(kc.nkeys))
        if k2 == k or kc.key[k2] == kc.key[k]: continue
        d = kc.move_delta(k, kc.letters[kc.key[k2]]) + kc.move_delta(k2, kc.letters[kc.key[k]])
        if d > 0:
            a,b = kc.key[k], kc.key[k2]
            kc.apply(k, b); kc.apply(k2, a)
            improved = True
    print('sweep', sw, 'exact', round(kc.total_score(),1), 'acc', round(float(acc()),4), 'improved', improved)
