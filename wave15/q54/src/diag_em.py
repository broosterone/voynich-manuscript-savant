"""Diagnostic: can EM recover the signs witness at all? Compare inits/alpha."""
import os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hmm_homophone as H
import decoupages as D
from commun import LETTRES

T, u = H.modele_lettres(H.charger_texte(H.LATIN_LM))
clair = H.charger_texte(H.PLINY) + H.charger_texte(H.AUGUSTIN)
blocs = H.blocs_voynich("B")
wb, vb = H.fabriquer_pieces(blocs, clair, u, D.seg_signes, 20261213)
wtr, wte = H.partage(wb)
vtr, vte = H.partage(vb)
vocab = {}
for b in wtr:
    for p in b:
        if p not in vocab: vocab[p] = len(vocab)
tr = [[vocab[p] for p in b] for b in wtr]
te = [[vocab[p] for p in b if p in vocab] for b in wte]
vte2 = [[v for p, v in zip(b, vv) if p in vocab] for b, vv in zip(wte, vte)]
Wm, mask = H.preparer(te)

# true theta from the witness letters
W = len(vocab)
theta_true = np.full((W, H.K), 1e-6)
inv = {v: k for k, v in vocab.items()}
for b, vv in zip(wtr, vtr):
    for p, l in zip(b, vv):
        theta_true[vocab[p], H.LETTRE_ID[l]] += 1
theta_true /= theta_true.sum(1, keepdims=True)
ll_true = H.avant(Wm, mask, theta_true, T, u)[0]
print("ll_true", ll_true, "per piece", ll_true / mask.sum())

# uniform
theta_u = np.full((W, H.K), 1.0 / H.K)
print("ll_uniform", H.avant(Wm, mask, theta_u, T, u)[0] / mask.sum())

from commun import normaliser
for alpha in (0.1, 0.01):
    for init in ("dense", "sparse"):
        rng = np.random.default_rng(7)
        if init == "dense":
            theta = rng.dirichlet(np.ones(H.K), size=W)
        else:
            theta = rng.dirichlet(np.full(H.K, 0.05), size=W)
        for it in range(40):
            ll, gamma = H.posterior(Wm, mask, theta, T, u)
            counts = np.zeros((W, H.K))
            np.add.at(counts, Wm[mask], gamma[mask])
            theta = (counts + alpha) / (counts.sum(1, keepdims=True) + H.K * alpha)
        ll2, gamma = H.posterior(Wm, mask, theta, T, u)
        pred = gamma.argmax(2)
        bon = tot = 0
        for i, b in enumerate(vte2):
            for t, l in enumerate(b):
                tot += 1; bon += int(pred[i, t] == H.LETTRE_ID[l])
        print(f"alpha={alpha} init={init} ll={ll2/mask.sum():.4f} acc={bon/tot:.3f}")
