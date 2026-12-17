#!/usr/bin/env python3
'''Q59 - same tests as the Codex mots-et-couleurs study, applied to green share and drawing size.

usage: q59_tests.py <famille> <sortie.json>   famille = mot | affixe | global | calib
The test code (gain, permuter, hypergeometric statistic, affix z) is copied from
lien.py / lien_mot.py / lien_affixe.py of alxbouchard/voynich-research (see src/codex/).
'''
import json, os, re, sys
import numpy as np
from scipy.stats import hypergeom
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
sys.path.insert(0, os.path.join(HERE, 'codex'))
from commun import lire_ivtff

TRAITS = json.load(open(os.path.join(ROOT, 'data', 'trait_thresholds.json')))
N_PERM = 2000
MIN_PAGES = 5
GRAINE = 20261217

def charger(tr):
    f = os.path.join(SHARED, dict(ZL='ZL3b-n.txt', IT='IT2a-n.txt')[tr])
    meta = {}
    for l in open(f, encoding='latin-1'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', l)
        if m: meta[m.group(1)] = dict(re.findall(r'\$(\w)=(\w)', m.group(2)))
    pages = {p['folio']: {w for l in p['lignes'] for w in l if w} for p in lire_ivtff(f)}
    return meta, pages

def page_set(tr):
    meta, pages = charger(tr)
    traits = json.load(open(os.path.join(ROOT, 'data', 'traits.json')))
    fol = [f for f in meta if meta[f].get('I') == 'H' and f in traits and f in pages]
    return meta, pages, traits, fol

def binaire(traits, fol, nom):
    s = TRAITS[nom]
    return np.array([int(traits[f][nom] >= s) for f in fol])

# ---------- global classifier (copied from lien.py) ----------
def gain(X, y, groupes):
    tot = 0.0
    for g in np.unique(groupes):
        te = groupes == g; tr = ~te
        Xt, yt = X[tr], y[tr]
        garde = Xt.sum(0) >= MIN_PAGES
        n1 = yt.sum(); n0 = len(yt) - n1
        p1 = (Xt[yt == 1][:, garde].sum(0) + 0.5) / (n1 + 1); p0 = (Xt[yt == 0][:, garde].sum(0) + 0.5) / (n0 + 1)
        prior = (n1 + 0.5) / (len(yt) + 1)
        Xe = X[te][:, garde]
        l1 = np.log(prior) + Xe @ np.log(p1) + (1 - Xe) @ np.log(1 - p1)
        l0 = np.log(1 - prior) + Xe @ np.log(p0) + (1 - Xe) @ np.log(1 - p0)
        post = 1 / (1 + np.exp(np.clip(l0 - l1, -50, 50)))
        post = np.clip(post, 1e-4, 1 - 1e-4)
        ye = y[te]
        tot += np.sum(np.log2(np.where(ye == 1, post, 1 - post)) - np.log2(np.where(ye == 1, prior, 1 - prior)))
    return tot / len(y)

def permuter(y, strates, rng):
    z = y.copy()
    for s in np.unique(strates):
        i = np.where(strates == s)[0]; z[i] = y[rng.permutation(i)]
    return z

def tester_gain(X, y, bif, strates, rng, n=N_PERM):
    obs = gain(X, y, bif)
    out = dict(gain_bits=round(float(obs), 4))
    for nom, st in strates.items():
        nul = np.array([gain(X, permuter(y, st, rng), bif) for _ in range(n)])
        out['p_' + nom] = round(float((1 + (nul >= obs).sum()) / (n + 1)), 4)
        out['hasard_moyen_' + nom] = round(float(nul.mean()), 4)
    return out

# ---------- word by word (copied from lien_mot.py) ----------
def stat_mot(X, y):
    n = len(y); K = int(y.sum()); m = X.sum(0); k = X.T @ y
    p = hypergeom.sf(k - 1, n, K, m)
    i = int(np.argmin(p)); return -np.log10(p[i]), i

def tester_mot(X, y, strates, rng, n=N_PERM):
    obs, i = stat_mot(X, y); out = dict(stat=round(float(obs), 3), indice=i)
    for nom, st in strates.items():
        nul = np.array([stat_mot(X, permuter(y, st, rng))[0] for _ in range(n)])
        out['p_' + nom] = round(float((1 + (nul >= obs - 1e-12).sum()) / (n + 1)), 4)
    return out

# ---------- starts and ends (copied from lien_affixe.py) ----------
def unites(w):
    return [('debut', w[:k]) for k in (1, 2, 3) if len(w) >= k] + [('fin', w[-k:]) for k in (1, 2, 3) if len(w) >= k]

def stat_aff(R, y):
    a = R[y == 1]; b = R[y == 0]
    se = np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b)) + 1e-12
    t = (a.mean(0) - b.mean(0)) / se
    i = int(np.argmax(np.abs(t))); return abs(t[i]), i, t

def proba_aff(R, y, st, rng, n):
    obs = stat_aff(R, y)[0]
    nul = np.array([stat_aff(R, permuter(y, st, rng))[0] for _ in range(n)])
    return float((1 + (nul >= obs - 1e-12).sum()) / (n + 1))

# ---------- families ----------
def fam_mot(rng, res):
    for tr in ('ZL', 'IT'):
        meta, pages, traits, fol = page_set(tr)
        voc = sorted({w for f in fol for w in pages[f]})
        X = np.array([[w in pages[f] for w in voc] for f in fol], dtype=float)
        g = X.sum(0) >= MIN_PAGES; X = X[:, g]; voc = [w for w, k in zip(voc, g) if k]
        bif = np.array([meta[f]['Q'] + '-' + meta[f]['B'] for f in fol])
        cahier = np.array([meta[f]['Q'] + '-' + meta[f].get('L', '?') for f in fol])
        strates = dict(cahier_langue=cahier, bifeuillet=bif)
        for trait in TRAITS:
            y = binaire(traits, fol, trait)
            r = tester_mot(X, y, strates, rng)
            i = r.pop('indice'); r['mot_en_tete'] = voc[i]
            r['pages_du_mot'] = int(X[:, i].sum()); r['dont_avec_trait'] = int(X[:, i] @ y); r['pages_avec_trait'] = int(y.sum()); r['pages'] = len(y)
            n = len(y); K = int(y.sum()); p = hypergeom.sf(X.T @ y - 1, n, K, X.sum(0))
            r['cinq_premiers'] = [(voc[j], int(X[:, j].sum()), int(X[:, j] @ y), round(float(p[j]), 5)) for j in np.argsort(p)[:5]]
            if tr == 'ZL':
                pu = {}
                for p1, p0 in ((0.6, 0.1), (0.4, 0.1), (0.3, 0.05)):
                    det = 0
                    for _ in range(100):
                        col = (rng.random(n) < np.where(y == 1, p1, p0)).astype(float)
                        X2 = np.hstack([X, col[:, None]]); obs = stat_mot(X2, y)[0]
                        nul = np.array([stat_mot(X2, permuter(y, cahier, rng))[0] for _ in range(200)])
                        det += (1 + (nul >= obs - 1e-12).sum()) / 201 < 0.025
                    pu['%s/%s' % (p1, p0)] = det / 100
                r['puissance'] = pu
            res['%s|%s' % (tr, trait)] = r
            print(tr, trait, r, flush=True)

def fam_affixe(rng, res):
    for tr in ('ZL', 'IT'):
        meta, pages, traits, fol = page_set(tr)
        pages_mots = {p['folio']: [w for l in p['lignes'] for w in l if w] for p in lire_ivtff(os.path.join(SHARED, dict(ZL='ZL3b-n.txt', IT='IT2a-n.txt')[tr]))}
        fol = [f for f in fol if f in pages_mots]
        voc = sorted({u for f in fol for w in pages_mots[f] for u in unites(w)}); ix = {u: i for i, u in enumerate(voc)}
        C = np.zeros((len(fol), len(voc))); n = np.array([len(pages_mots[f]) for f in fol], dtype=float)
        for i, f in enumerate(fol):
            for w in pages_mots[f]:
                for u in unites(w): C[i, ix[u]] += 1
        g = (C > 0).sum(0) >= 10; C = C[:, g]; voc = [u for u, k in zip(voc, g) if k]
        R = C / n[:, None]
        bif = np.array([meta[f]['Q'] + '-' + meta[f]['B'] for f in fol])
        cahier = np.array([meta[f]['Q'] + '-' + meta[f].get('L', '?') for f in fol])
        for trait in TRAITS:
            y = binaire(traits, fol, trait)
            obs, i, t = stat_aff(R, y)
            r = dict(pages=len(fol), unites=len(voc), ecart_max=round(float(obs), 3), unite_en_tete=' '.join(voc[i]),
                     part_moyenne_avec=round(float(R[y == 1, i].mean()), 4), part_moyenne_sans=round(float(R[y == 0, i].mean()), 4),
                     p_cahier_langue=round(proba_aff(R, y, cahier, rng, N_PERM), 4), p_bifeuillet=round(proba_aff(R, y, bif, rng, N_PERM), 4),
                     cinq_premiers=[(' '.join(voc[j]), round(float(t[j]), 2)) for j in np.argsort(-np.abs(t))[:5]])
            if tr == 'ZL':
                pu = {}
                for q, q0 in ((0.05, 0.01), (0.03, 0.01), (0.02, 0.005)):
                    det = 0
                    for _ in range(100):
                        col = rng.binomial(n.astype(int), np.where(y == 1, q, q0)) / n
                        det += proba_aff(np.hstack([R, col[:, None]]), y, cahier, rng, 200) < 0.025
                    pu['%s/%s' % (q, q0)] = det / 100
                r['puissance'] = pu
            res['%s|%s' % (tr, trait)] = r
            print(tr, trait, r, flush=True)

def fam_global(rng, res):
    for tr in ('ZL', 'IT'):
        meta, pages, traits, fol = page_set(tr)
        voc = sorted({w for f in fol for w in pages[f]}); ix = {w: i for i, w in enumerate(voc)}
        X = np.zeros((len(fol), len(voc)))
        for i, f in enumerate(fol):
            for w in pages[f]: X[i, ix[w]] = 1
        bif = np.array([meta[f]['Q'] + '-' + meta[f]['B'] for f in fol])
        cahier = np.array([meta[f]['Q'] + '-' + meta[f].get('L', '?') for f in fol])
        strates = dict(cahier_langue=cahier, bifeuillet=bif)
        for trait in TRAITS:
            y = binaire(traits, fol, trait)
            r = tester_gain(X, y, bif, strates, rng); r['pages_avec_trait'] = int(y.sum())
            if tr == 'ZL':
                pu = {}
                for p1, p0 in ((0.6, 0.1), (0.4, 0.1), (0.3, 0.05)):
                    det = 0
                    for _ in range(40):
                        col = (rng.random(len(y)) < np.where(y == 1, p1, p0)).astype(float)
                        X2 = np.hstack([X, col[:, None]]); obs = gain(X2, y, bif)
                        nul = np.array([gain(X2, permuter(y, cahier, rng), bif) for _ in range(200)])
                        det += (1 + (nul >= obs).sum()) / 201 < 0.025
                    pu['%s/%s' % (p1, p0)] = det / 40
                r['puissance'] = pu
            res['%s|%s' % (tr, trait)] = r
            print(tr, trait, r, flush=True)
        yL = np.array([int(meta[f].get('L') == 'B') for f in fol])
        res['controle_langue_currier'] = tester_gain(X, yL, bif, dict(toutes_pages=np.zeros(len(fol))), rng, 500)
        res['controle_langue_currier']['pages_B'] = int(yL.sum())
        print('langue', res['controle_langue_currier'], flush=True)

def fam_calib(rng, res):
    tr = 'ZL'
    meta, pages, traits, fol = page_set(tr)
    voc = sorted({w for f in fol for w in pages[f]})
    X = np.array([[w in pages[f] for w in voc] for f in fol], dtype=float)
    g = X.sum(0) >= MIN_PAGES; X = X[:, g]
    bif = np.array([meta[f]['Q'] + '-' + meta[f]['B'] for f in fol])
    cahier = np.array([meta[f]['Q'] + '-' + meta[f].get('L', '?') for f in fol])
    strates = dict(cahier_langue=cahier, bifeuillet=bif)
    k = int(binaire(traits, fol, 'vert').sum())
    ps = []
    for t in range(10):
        y = np.zeros(len(fol), dtype=int); y[rng.choice(len(fol), k, replace=False)] = 1
        r = tester_mot(X, y, strates, rng)
        ps.append((r['p_cahier_langue'], r['p_bifeuillet']))
        print('calib', t, r, flush=True)
    res['calib'] = ps

if __name__ == '__main__':
    fam = sys.argv[1]; sortie = sys.argv[2]
    rng = np.random.default_rng(GRAINE)
    res = {}
    {'mot': fam_mot, 'affixe': fam_affixe, 'global': fam_global, 'calib': fam_calib}[fam](rng, res)
    json.dump(res, open(sortie, 'w'), ensure_ascii=False, indent=1)
    print('saved', sortie, flush=True)