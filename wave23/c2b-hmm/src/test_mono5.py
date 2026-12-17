import sys; sys.path.insert(0,'src')
import numpy as np
from common import DATA, ALPHABET23, NgramLM, clean_line
from keyclimb import KeyClimber
text = clean_line(open(DATA+'/latin_lm.txt').read())
lm = NgramLM(text, order=3)
truth = [l.strip() for l in open(DATA+'/synth_truth.txt') if l.strip()]
rng = np.random.default_rng(1)
enc = {ALPHABET23[i]: ALPHABET23[rng.permutation(23)[i]] for i in range(23)}
lines_pieces = [[(enc[c],) for c in line] for line in truth]
kc = KeyClimber(lines_pieces, lm, ALPHABET23, order=3, dir_alpha=0, pi=None, chi2_weight=0)
# true key
for k,(st,g) in enumerate(kc.keys):
    a = [i for i in range(23) if enc[ALPHABET23[i]]==g][0]
    kc.key[k] = a
kc.refresh()
acc = np.mean([kc.letters_lines[li][i]==truth[li][i] for li in range(len(truth)) for i in range(len(truth[li]))])
print('TRUE key score', round(kc.total_score(),1), 'acc', round(float(acc),4))
print('LM score of truth text', round(sum(lm.score(l) for l in truth),1))
