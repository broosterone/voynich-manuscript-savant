"""Diagnostic: does the soft HMM prefer a non-family solution to the TRUE witness key?"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hmm_homophone as H
import decoupages as D

cut = sys.argv[1] if len(sys.argv) > 1 else "signes"
alpha = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
iters = int(sys.argv[3]) if len(sys.argv) > 3 else 40

T, u = H.modele_lettres(H.charger_texte(H.LATIN_LM))
clair = H.charger_texte(H.PLINY) + H.charger_texte(H.AUGUSTIN)
blocs = H.blocs_voynich("B")
wb, vb = H.fabriquer_pieces(blocs, clair, u, D.SEG[cut], 20261213)
wtr, wte = H.partage(wb)
vtr, vte = H.partage(vb)
vocab = {}
for b in wtr:
    for p in b:
        if p not in vocab:
            vocab[p] = len(vocab)
te = [[vocab[p] for p in b if p in vocab] for b in wte]
vte2 = [[v for p, v in zip(b, vv) if p in vocab] for b, vv in zip(wte, vte)]
Wm, mask = H.preparer(te)
W = len(vocab)

theta_true = np.full((W, H.K), 1e-9)
for b, vv in zip(wtr, vtr):
    for p, l in zip(b, vv):
        theta_true[vocab[p], H.LETTRE_ID[l]] += 1
theta_true /= theta_true.sum(1, keepdims=True)
ll_true = H.avant(Wm, mask, theta_true, T, u)[0] / mask.sum()
print(f"cut={cut} W={W} n_test={int(mask.sum())} ll_true={ll_true:.4f}", flush=True)

rng = np.random.default_rng(7)
theta = rng.dirichlet(np.ones(H.K), size=W)
for it in range(iters):
    ll, gamma = H.posterior(Wm, mask, theta, T, u)
    counts = np.zeros((W, H.K))
    np.add.at(counts, Wm[mask], gamma[mask])
    theta = (counts + alpha) / (counts.sum(1, keepdims=True) + H.K * alpha)
ll_soft, gamma = H.posterior(Wm, mask, theta, T, u)
pred = gamma.argmax(2)
bon = tot = 0
for i, b in enumerate(vte2):
    for t, l in enumerate(b):
        tot += 1
        bon += int(pred[i, t] == H.LETTRE_ID[l])
print(f"ll_soft={ll_soft/mask.sum():.4f} acc={bon/tot:.3f} delta={ll_true-ll_soft/mask.sum():.4f}")
