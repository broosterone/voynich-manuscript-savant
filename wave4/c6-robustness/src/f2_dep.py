"""F2: within-line word dependency (E1 S_dep replication) on ZL, IT, GC,
plus Latin, Naibbe and Timm-style generator controls.

S_dep: for adjacent word pairs in a line, A = last glyph of w_i, B = first
glyph of w_{i+1}. Delta = I(A;B)_obs - mean I(A;B)_perm over 999 within-line
permutations of B. Normalised coupling Delta/min(H_A,H_B).
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import c6lib as L

RNG = np.random.default_rng(20261216)
PERM = 999
E1DIR = os.path.join(L.PROJ, 'wave2', 'e1-bounds', 'data')

def units_for(corpus_name, tok):
    if corpus_name == 'GCnative':
        return list(tok)
    return L.eva_units(tok)

def latin_lines():
    import re
    lines = []
    for ln in open(os.path.join(E1DIR, 'latin_pg218.txt'), encoding='utf-8', errors='replace'):
        toks = re.findall(r'[a-z]+', ln.lower())
        if toks: lines.append(toks)
    return lines

def tokfile_lines(name):
    lines = []
    for ln in open(os.path.join(E1DIR, name), encoding='utf-8', errors='replace'):
        toks = [t for t in ln.split() if t]
        if toks: lines.append(toks)
    return lines

def pair_arrays(lines, name, keep=lambda t: True):
    A, B, line_id = [], [], []
    n_lines = 0
    for li, toks in enumerate(lines):
        toks = [t for t in toks if keep(t)]
        if len(toks) < 2: continue
        n_lines += 1
        firsts = [units_for(name, t)[0] for t in toks]
        lasts = [units_for(name, t)[-1] for t in toks]
        for i in range(len(toks) - 1):
            A.append(lasts[i]); B.append(firsts[i+1]); line_id.append(li)
    return np.array(A), np.array(B), np.array(line_id), n_lines

def mi_idx(a, b, va, vb):
    joint = np.bincount(a * vb + b, minlength=va * vb).reshape(va, vb).astype(float)
    return L.mutual_info_bits(joint)

def analyse(name, lines, keep=lambda t: True):
    A, B, lid, n_lines = pair_arrays(lines, name, keep)
    assert len(A) > 0
    vocab = {g: i for i, g in enumerate(sorted(set(A) | set(B)))}
    a = np.array([vocab[x] for x in A]); b = np.array([vocab[x] for x in B])
    V = len(vocab)
    i_obs = mi_idx(a, b, V, V)
    hA = L.entropy_bits(np.bincount(a, minlength=V))
    hB = L.entropy_bits(np.bincount(b, minlength=V))
    perms = np.empty(PERM)
    order = np.argsort(lid, kind='stable')
    a_s, b_s, lid_s = a[order], b[order], lid[order]
    for k in range(PERM):
        r = RNG.random(len(b_s))
        idx = np.lexsort((r, lid_s))
        perms[k] = mi_idx(a_s, b_s[idx], V, V)
    delta = i_obs - perms.mean()
    return {'name': name, 'pairs': int(len(A)), 'lines': int(n_lines),
            'units_A': int(len(set(A))), 'units_B': int(len(set(B))),
            'I_obs': round(float(i_obs), 6), 'I_perm_mean': round(float(perms.mean()), 6),
            'Delta': round(float(delta), 6),
            'norm': round(float(delta / min(hA, hB)), 6) if min(hA, hB) else None,
            'perm_99pct': round(float(np.percentile(perms, 99)), 6),
            'p_perm': round(float((1 + (perms >= i_obs).sum()) / (1 + PERM)), 5)}

def main():
    corpora, meta, raw = L.get_corpora()
    out = {}
    for name in ('ZL', 'IT', 'GCmapped', 'GCnative'):
        lines = [t for t in corpora[name].values() if t]
        out[name] = analyse(name, lines)
        print(name, json.dumps(out[name]))
    for nm, loader in (('LATIN', latin_lines), ('NAIBBE', lambda: tokfile_lines('naibbe_ciphertext.txt')),
                       ('TIMM', lambda: tokfile_lines('timm_selfcitation.txt'))):
        out[nm] = analyse(nm, loader())
        print(nm, json.dumps(out[nm]))
    json.dump(out, open(os.path.join(L.DATA, 'f2_dep.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
