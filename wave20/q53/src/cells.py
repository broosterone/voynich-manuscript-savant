#!/usr/bin/env python3
"""Q53 - matched-control cells, 2 plaintexts x 2 letter models, on ZL B.

Usage: cells.py <plaintext: latin|italien> <model: latin|italien>

Implements exactly the design of PRE-REGISTRATION.md (plus Addendum A):
- matched control = Codex fabriquer() (homophones of a known plaintext over the B
  section's symbol inventory, allocated by frequency and the model's unigram);
- solver = unmodified Codex solveur.cpp, seuil 20, 6 seeds, 1000 sweeps;
- oracle key = per re-segmented symbol, the most frequent true letter it covers;
- random keys = 20 draws from the model unigram (solver initialisation).
"""
import collections, json, os, random, subprocess, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Q = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(Q, "data/codex"))
from commun import LETTRES, decouper, lire_ivtff, normaliser
import essai as E

ZL = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt"
SOLVEUR = os.path.join(Q, "data/codex/solveur")
LMFILE = {lg: os.path.join(Q, "data", f"{lg}.bin") for lg in ("latin", "italien")}
SEUIL = 20
GRAINE_CONTROLE = 20261208
A = len(LETTRES)

def charger_lm(path):
    raw = np.fromfile(path, dtype=np.float32)
    return raw[:A].astype(np.float64), raw[A:].reshape(A, A, A, A, A).astype(np.float64)

def score(stream, key, lp):
    """Codex solveur note(): mean -log2 P over 5-letter windows fully inside words."""
    c = np.array(stream, dtype=np.int64)
    if len(c) < 5:
        return float("nan"), 0
    wins = np.stack([c[t:t + len(c) - 4] for t in range(5)], axis=1)
    ok = np.all(wins >= 0, axis=1)
    if not ok.any():
        return float("nan"), 0
    k = np.array(key, dtype=np.int64)
    code = np.zeros(len(wins), dtype=np.int64)
    for t in range(5):
        code = code * A + np.where(wins[:, t] >= 0, k[np.clip(wins[:, t], 0, len(k) - 1)], 0)
    s = lp.reshape(-1)[code[ok]].sum()
    return float(-s / ok.sum()), int(ok.sum())

def blocs_lignes(lignes, taille=10):
    return [[w for l in lignes[i:i + taille] for w in l] for i in range(0, len(lignes), taille)]

def partage(blocs):
    return [b for i, b in enumerate(blocs) if i % 5 != 4], [b for i, b in enumerate(blocs) if i % 5 == 4]

def melanger(blocs, graine):
    r = random.Random(graine); out = []
    for b in blocs:
        b = list(b); r.shuffle(b); out.append(b)
    return out

def fabriquer(blocs, clair, uni, graine):
    """Codex fabriquer(), extended to record which true letters each symbol covers."""
    r = random.Random(graine)
    compte = collections.Counter(w for b in blocs for w in b if w)
    ana = decouper(compte, bits_par_signe=E.BITS_PAR_SIGNE)
    freq = {c: collections.Counter() for c in "UPS"}
    for w, n in compte.items():
        a = ana[w]
        if a[1] is None: freq["U"][a[0]] += n
        else: freq["P"][a[0]] += n; freq["S"][a[1]] += n
    homo = {}
    for c in "UPS":
        tot = sum(freq[c].values()); reste = {l: uni[i] * tot for i, l in enumerate(LETTRES)}
        h = collections.defaultdict(list)
        for s, n in freq[c].most_common():
            l = max(reste, key=reste.get); reste[l] -= n; h[l].append((s, n))
        homo[c] = h
    couverture = collections.defaultdict(collections.Counter)  # symbol -> Counter(letter)
    def tirer(c, l):
        opts = homo[c][l]
        if not opts:
            s = freq[c].most_common()[-1][0]
            couverture[s][l] += 1
            return s
        s = r.choices([x for x, _ in opts], [n for _, n in opts])[0]
        couverture[s][l] += 1
        return s
    it = iter(clair); out, vrai = [], []
    for b in blocs:
        ob, vb = [], []
        for w in b:
            if w is None:
                ob.append(None); vb.append("?"); continue
            if ana[w][1] is None:
                l = next(it); ob.append(tirer("U", l)); vb.append(l)
            else:
                l1 = next(it); l2 = next(it); ob.append(tirer("P", l1) + tirer("S", l2)); vb.append(l1 + l2)
        out.append(ob); vrai.append(vb)
    return out, vrai, couverture

def streams(seg_train, seg_test, seuil):
    compte = collections.Counter(w for s in seg_train + seg_test for w in s if w)
    ana = decouper(compte, bits_par_signe=E.BITS_PAR_SIGNE)
    ids = {}
    tr = E.flux(seg_train, ana, ids)
    te = E.flux(seg_test, ana, ids, figer=True)
    occ = collections.Counter(x for x in tr if x >= 0)
    gardes = {i for i, n in occ.items() if n >= seuil}
    if seuil > 1:
        tr = [x if x in gardes else -1 for x in tr]
        te = [x if x in gardes or x < 0 else -1 for x in te]
    return ana, ids, tr, te, gardes

def main():
    P, L = sys.argv[1], sys.argv[2]
    t0 = time.time()
    uni, lp = charger_lm(LMFILE[L])
    clair = open(os.path.join(Q, "data", f"plain_{P}.txt")).read()
    pages = lire_ivtff(ZL)
    lignes = [l for p in pages if p["langue"] == "B" for l in p["lignes"]]
    blocs = blocs_lignes(lignes)
    out = {"cell": f"{P}|{L}", "seuil": SEUIL, "section": "ZL_B", "n_blocks": len(blocs)}
    for etiq, bb in (("reel", blocs), ("melange1", melanger(blocs, 1))):
        ctrl, vrai, couv = fabriquer(bb, clair, uni, GRAINE_CONTROLE)
        tr_s, te_s = partage(ctrl)
        ana, ids, tr, te, gardes = streams(tr_s, te_s, SEUIL)
        if etiq == "reel":
            inv = {v: k for k, v in ids.items()}
            amb = {s: dict(c) for s, c in couv.items() if len(c) > 1}
            oracle = {}
            for s, c in couv.items():
                if s in ids:
                    oracle[ids[s]] = LETTRES.index(max(c, key=c.get))
            cle_o = [oracle.get(i, 0) for i in range(len(ids))]
            o_bits, o_win = score(te, cle_o, lp)
            rng = np.random.default_rng(20261217)
            rk = []
            for _ in range(20):
                k = rng.choice(A, size=len(ids), p=uni / uni.sum())
                rk.append(score(te, list(k), lp)[0])
            _, vte = partage(vrai)
            plat = []
            for bloc in vte:
                for w in bloc:
                    if w == "?":
                        plat.append(-1); continue
                    plat.extend([LETTRES.index(ch) for ch in w] + [-1])
            p_bits, p_win = score(plat, list(range(A)), lp)
            out.update(oracle_bits=o_bits, oracle_windows=o_win,
                       plaintext_bits=p_bits, plaintext_windows=p_win,
                       random_key_bits_mean=float(np.mean(rk)), random_key_bits_min=float(np.min(rk)),
                       random_key_bits_max=float(np.max(rk)),
                       n_symboles=len(ids), n_gardes=len(gardes),
                       n_symboles_ambigus=len(amb),
                       lettres_par_symbole=round(sum(1 for x in tr if x >= 0) / max(1, len(gardes)), 2))
        res = E.resoudre(SOLVEUR, LMFILE[L], tr, te)
        best = res[0]
        d = E.decoder(te_s, ana, ids, best["cle"], gardes)
        if etiq == "reel":
            _, vte2 = partage(vrai)
            paires = [(a, v) for x, y in zip(d, vte2) for a, v in zip(x, y) if v != "?"]
            lus = [(a, v) for a, v in paires if "?" not in a]
            out.update(test_bits=best["test_bits"], train_bits=best["train_bits"],
                       mots_exacts_parmi_lus=round(sum(a == v for a, v in lus) / max(1, len(lus)), 4),
                       lettres_lues=len(lus), lettres_connues=len(paires),
                       fenetres_test=best["test_fenetres"], graines=[(j["graine"], j["train_bits"], j["test_bits"]) for j in res])
        else:
            out["test_bits_melange1"] = best["test_bits"]
            out["gain_ordre"] = round(best["test_bits"] - out["test_bits"], 4) if "test_bits" in out else None
    out["secondes"] = round(time.time() - t0, 1)
    path = os.path.join(Q, "data", f"cell_{P}_{L}.json")
    json.dump(out, open(path, "w"), indent=1)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
