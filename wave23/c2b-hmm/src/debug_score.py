import sys, math, json
sys.path.insert(0,'src')
import numpy as np
from common import DATA, ALPHABET23, NgramLM, clean_line, read_cipher, read_truth_tokens, bigram_matrix
from keyclimb import KeyClimber
def alt_lines_lexicon(lines, lex):
    def norm(d):
        tot = sum(d.values()) or 1.0
        return {g: c / tot for g, c in d.items()}
    pu, pp, ps = norm(lex["U"]), norm(lex["P"]), norm(lex["S"])
    U, P, S = set(pu), set(pp), set(ps)
    out = []
    for line_toks in lines:
        line = []
        for tok in line_toks:
            alts = []
            if tok in U: alts.append(((tok,), math.log(pu[tok])))
            for i in range(1, len(tok)):
                g1, g2 = tok[:i], tok[i:]
                if g1 in P and g2 in S: alts.append(((g1, g2), math.log(pp[g1]) + math.log(ps[g2])))
            if not alts: alts = [((tok,), -12.0)]
            alts.sort(key=lambda x: -x[1])
            line.append(alts[:8])
        out.append(line)
    return out
text = clean_line(open(DATA+'/latin_lm.txt').read())
lm = NgramLM(text, order=3)
T_lat, pi_lat = bigram_matrix(text, ALPHABET23, alpha=0.5)
lines = read_cipher(DATA+'/dev_cipher.txt')
lex = json.load(open(DATA+'/lexicon_cap150.json'))
alt_lines = alt_lines_lexicon(lines, lex)
lines_pieces = [ [max(alts, key=lambda x: x[1])[0] for alts in line] for line in alt_lines]
kc = KeyClimber(lines_pieces, lm, ALPHABET23, order=3, dir_alpha=0, pi=pi_lat, chi2_weight=1.0)
lat = sorted(ALPHABET23, key=lambda c: -lm.counts[1].get(c, 0))
from collections import Counter
cnt = Counter()
for line in lines_pieces:
    for tok in line:
        for j,g in enumerate(tok):
            st = 'U' if len(tok)==1 else ('P' if j==0 else 'S')
            cnt[(st,g)] += 1
for st in 'UPS':
    gs = sorted([g for (s2,g) in cnt if s2==st], key=lambda g: -cnt[(st,g)])
    for j,g in enumerate(gs):
        kc.key[kc.keys.index((st,g))] = ALPHABET23.index(lat[min(j//6, 22)])
kc.refresh()
print('counts sum', kc.counts.sum(), 'target sum', kc.target.sum() if kc.target is not None else None)
print('init total', round(kc.total_score(),1), 'prior', round(kc.prior_total(),1))
rng = np.random.default_rng(0)
kc.climb(rng, sweeps=5, T0=1.0, T1=0.5, swap_frac=0.9)
print('after total', round(kc.total_score(),1), 'prior', round(kc.prior_total(),1), 'sum', round(kc.total_score()+kc.prior_total(),1))
print('counts sum', kc.counts.sum(), 'min count', kc.counts.min(), 'max', kc.counts.max())
print('negative key?', (kc.key < 0).any())
