"""Q54: HMM homophone test - a more powerful design for the powerless word cuts.

Family tested: the piece sequence of a cut is a homophonic encoding of a Latin
letter sequence (many piece types may stand for one letter).

H1: 22-state HMM, transitions = Latin letter bigrams (Caesar), emissions =
    per-piece-type categorical over the 22 letters with a Dirichlet prior.
H0: one state (unigram over piece types).
Fit by MAP-EM (Baum-Welch). Score: held-out log marginal likelihood per piece.

The Codex segmentations (commun.py, decoupages.py) are reused verbatim.
No file outside wave15/q54/ is modified.
"""
import argparse
import collections
import json
import math
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from commun import LETTRES, lire_ivtff, normaliser
import decoupages as D

RACINE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ZL = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt"
LATIN_LM = os.path.join(RACINE, "wave2/e1-bounds/data/latin_pg218.txt")
PLINY = os.path.join(RACINE, "wave1/c1-naibbe/data/nathist_book16.txt")
AUGUSTIN = os.path.join(RACINE, "wave4/b7-paragraphs/data/augustine_confessiones_latin.txt")

K = len(LETTRES)
LETTRE_ID = {c: i for i, c in enumerate(LETTRES)}


def charger_texte(chemin):
    return normaliser(open(chemin, encoding="utf-8", errors="ignore").read())


def modele_lettres(texte, delta=0.5):
    ids = np.array([LETTRE_ID[c] for c in texte], dtype=np.int64)
    C = np.zeros((K, K))
    np.add.at(C, (ids[:-1], ids[1:]), 1.0)
    T = C + delta
    T /= T.sum(1, keepdims=True)
    u = np.bincount(ids, minlength=K) + 1.0
    u /= u.sum()
    return T, u


def blocs_voynich(section):
    pages = lire_ivtff(ZL)
    return [[w for l in p["lignes"] for w in l] for p in pages if p["langue"] == section]


def partage(blocs):
    return ([b for i, b in enumerate(blocs) if i % 5 != 4],
            [b for i, b in enumerate(blocs) if i % 5 == 4])


def fabriquer_pieces(blocs, clair, uni, segfn, graine):
    """Codex witness construction (decoupages.fabriquer), returning pieces and letters."""
    r = random.Random(graine)
    compte = collections.Counter(w for b in blocs for w in b if w)
    ana = segfn(compte)
    freq = collections.defaultdict(collections.Counter)
    for w, n in compte.items():
        for c, m in ana[w]:
            freq[c][m] += n
    homo = {}
    for c in freq:
        tot = sum(freq[c].values())
        reste = {l: uni[i] * tot for i, l in enumerate(LETTRES)}
        h = collections.defaultdict(list)
        for s, n in freq[c].most_common():
            l = max(reste, key=reste.get)
            reste[l] -= n
            h[l].append((s, n))
        homo[c] = h

    def tirer(c, l):
        o = homo[c][l]
        if o:
            return r.choices([s for s, _ in o], [n for _, n in o])[0]
        return freq[c].most_common()[-1][0]

    it = iter(clair)
    out, vrai = [], []
    signes = segfn is D.seg_signes
    for b in blocs:
        op, vp = [], []
        for w in b:
            if w is None:
                continue
            lettres = [next(it) for _ in ana[w]]
            for _ in range(200):
                morceaux = [tirer(c, l) for (c, _), l in zip(ana[w], lettres)]
                if not signes or D.SIGNES.findall("".join(morceaux)) == morceaux:
                    break
            op.extend(morceaux)
            vp.extend(lettres)
        out.append(op)
        vrai.append(vp)
    return out, vrai


def pieces_voynich(blocs, ana):
    return [[m for w in b if w for (c, m) in ana[w]] for b in blocs]


def preparer(blocs):
    lens = np.array([len(b) for b in blocs])
    L = int(lens.max())
    Wm = np.zeros((len(blocs), L), dtype=np.int64)
    mask = np.zeros((len(blocs), L), dtype=bool)
    for i, b in enumerate(blocs):
        Wm[i, :len(b)] = b
        mask[i, :len(b)] = True
    return Wm, mask


def avant(Wm, mask, theta, T, u):
    Bn, L = Wm.shape
    E = theta[Wm] * mask[:, :, None]
    alpha = np.zeros((Bn, L, K))
    c = np.ones((Bn, L))
    a = u[None, :] * E[:, 0, :]
    c0 = a.sum(1)
    c0[c0 == 0] = 1.0
    c[:, 0] = c0
    a /= c0[:, None]
    alpha[:, 0] = a
    for t in range(1, L):
        a = (a @ T) * E[:, t, :]
        ct = a.sum(1)
        ct[ct == 0] = 1.0
        c[:, t] = ct
        a /= ct[:, None]
        alpha[:, t] = a
    ll = np.log(c[mask]).sum()
    return ll, alpha, E, c


def posterior(Wm, mask, theta, T, u):
    ll, alpha, E, c = avant(Wm, mask, theta, T, u)
    Bn, L = Wm.shape
    beta = np.zeros((Bn, L, K))
    beta[:, -1, :] = 1.0
    for t in range(L - 2, -1, -1):
        b = (E[:, t + 1, :] * beta[:, t + 1]) @ T.T
        b /= c[:, t + 1][:, None]
        beta[:, t] = b
    gamma = alpha * beta
    s = gamma.sum(2, keepdims=True)
    s[s == 0] = 1.0
    gamma /= s
    gamma *= mask[:, :, None]
    return ll, gamma


def em(blocs, T, u, alpha=0.1, restarts=5, iters=30, seed=1):
    Wm, mask = preparer(blocs)
    W = int(Wm.max()) + 1
    best = None
    for r in range(restarts):
        rng = np.random.default_rng(seed + r)
        theta = rng.dirichlet(np.ones(K), size=W)
        ll_prev = -np.inf
        for it in range(iters):
            ll, gamma = posterior(Wm, mask, theta, T, u)
            counts = np.zeros((W, K))
            np.add.at(counts, Wm[mask], gamma[mask])
            theta = (counts + alpha) / (counts.sum(1, keepdims=True) + K * alpha)
            if it > 3 and abs(ll - ll_prev) < 1e-7 * abs(ll):
                break
            ll_prev = ll
        ll_final, _ = posterior(Wm, mask, theta, T, u)
        if best is None or ll_final > best[0]:
            best = (ll_final, theta, r, it)
    return best


def evaluer(tr, te, T, u, alpha=0.1, restarts=5, iters=30, seed=1, vrai_te=None):
    vocab = {}
    for b in tr:
        for p in b:
            if p not in vocab:
                vocab[p] = len(vocab)
    tr_ids = [[vocab[p] for p in b] for b in tr]
    te_ids = [[vocab[p] for p in b if p in vocab] for b in te]
    va_ids = None
    if vrai_te is not None:
        va_ids = [[v for p, v in zip(b, vb) if p in vocab] for b, vb in zip(te, vrai_te)]
    ll, theta, r, it = em(tr_ids, T, u, alpha, restarts, iters, seed)
    Wm, mask = preparer(te_ids)
    ll1 = avant(Wm, mask, theta, T, u)[0]
    compte = collections.Counter(p for b in tr_ids for p in b)
    n_tr = sum(compte.values())
    Wv = len(vocab)
    ll0 = sum(math.log((compte[p] + 0.5) / (n_tr + 0.5 * Wv)) for b in te_ids for p in b)
    n_te = int(mask.sum())
    accuse = None
    if va_ids is not None:
        _, gamma = posterior(Wm, mask, theta, T, u)
        pred = gamma.argmax(2)
        bon = tot = 0
        for i, b in enumerate(va_ids):
            for t, v in enumerate(b):
                tot += 1
                bon += int(pred[i, t] == LETTRE_ID[v])
        accuse = bon / max(1, tot)
    return dict(gain=round((ll1 - ll0) / max(1, n_te) / math.log(2), 5),
                ll1=round(float(ll1), 2), ll0=round(float(ll0), 2), n_te=n_te,
                n_types=Wv, accuracy=accuse, restart=r, iters=it,
                theta_freq=float(np.sort(theta.sum(1))[::-1][:20].sum() / theta.sum()))


def melanger_mots(blocs, graine):
    r = random.Random(graine)
    out = []
    for b in blocs:
        b = list(b)
        r.shuffle(b)
        out.append(b)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cut", choices=["mot", "deux", "trois", "signes"])
    ap.add_argument("--section", default="B")
    ap.add_argument("--alpha", type=float, default=0.1)
    ap.add_argument("--restarts", type=int, default=5)
    ap.add_argument("--iters", type=int, default=30)
    ap.add_argument("--ops", default="temoin,melange,voynich,voynich_melange")
    args = ap.parse_args()
    ops = set(args.ops.split(","))

    t0 = time.time()
    T, u = modele_lettres(charger_texte(LATIN_LM))
    pliny = charger_texte(PLINY) + charger_texte(AUGUSTIN)
    blocs = blocs_voynich(args.section)
    tr, te = partage(blocs)
    compte = collections.Counter(w for b in blocs for w in b if w)
    ana = D.SEG[args.cut](compte)

    res = dict(cut=args.cut, section=args.section, alpha=args.alpha,
               restarts=args.restarts, iters=args.iters,
               n_blocs=len(blocs), n_tr=len(tr), n_te=len(te))

    wb, vb = fabriquer_pieces(blocs, pliny, u, D.SEG[args.cut], 20261213)
    wtr, wte = partage(wb)
    vtr, vte = partage(vb)
    if "temoin" in ops:
        res["temoin"] = evaluer(wtr, wte, T, u, args.alpha, args.restarts, args.iters, 1, vte)
    if "melange" in ops:
        wm = melanger_mots(wb, 1)
        mtr, mte = partage(wm)
        res["temoin_melange"] = evaluer(mtr, mte, T, u, args.alpha, args.restarts, args.iters, 1)
    vb_tr = pieces_voynich(tr, ana)
    vb_te = pieces_voynich(te, ana)
    if "voynich" in ops:
        res["voynich_ZL"] = evaluer(vb_tr, vb_te, T, u, args.alpha, args.restarts, args.iters, 1)
    if "voynich_melange" in ops:
        bm = melanger_mots(blocs, 1)
        trm, tem = partage(bm)
        res["voynich_melange"] = evaluer(pieces_voynich(trm, ana), pieces_voynich(tem, ana),
                                         T, u, args.alpha, args.restarts, args.iters, 1)
    res["secondes"] = round(time.time() - t0, 1)
    os.makedirs(os.path.join(HERE, "..", "data"), exist_ok=True)
    out = os.path.join(HERE, "..", "data", f"hmm_{args.cut}_{args.section}.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
