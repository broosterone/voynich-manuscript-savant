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
print('init accuracy', round(float(acc()),4))
s = kc.climb(rng, sweeps=25, T0=0.5, T1=0.01, swap_frac=1.0)
print('after climb', round(float(acc()),4), 'score', round(s,1))
