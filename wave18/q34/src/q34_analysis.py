#!/usr/bin/env python3
"""Q34: class-based extension of S129's 2+2 formula test + grouping-rule audit.
Reads S129 openings (codex_openings_full.csv) and writes data/q34_results.json.
Descriptive/exploratory work under the pre-registration in ../PRE-REGISTRATION.md."""
import csv, json, random, itertools, collections, os

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SRC, '..', 'data')
os.makedirs(OUT, exist_ok=True)
K_PRIMARY = 13
SEED = 20261217

def load_faces():
    rows = list(csv.DictReader(open(os.path.join(SRC, 'codex_openings_full.csv'))))
    faces = collections.defaultdict(dict)
    for r in rows:
        if r['portion'] not in ('fit', 'check') or r['hand'] != '1' or r['group'] != 'A':
            continue
        words = [w for w in r['first'].split() if w != '?']
        faces[r['source']][r['item']] = dict(words=words, missing=int(r['missing']), portion=r['portion'])
    return faces

# ---------- grouping rules ----------
def rule_label(word, rule):
    if rule == 'suf1':
        return word[-1:]
    if rule == 'suf2':
        return word[-2:] if len(word) >= 3 else word
    if rule == 'suf3':
        return word[-3:] if len(word) >= 4 else word
    if rule == 'stem2':
        return word[:-2] if len(word) > 3 else word
    if rule == 'pref2':
        return word[:2]
    if rule == 'suf2-short':
        return word[-2:] if 3 <= len(word) <= 8 else word
    raise ValueError(rule)

def edit1_components(words):
    vocab = set(words)
    alphabet = sorted({c for w in vocab for c in w})
    parent = {w: w for w in vocab}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    for w in vocab:
        for i in range(len(w)):
            d = w[:i] + w[i + 1:]
            if d in vocab:
                union(w, d)
            for c in alphabet:
                s = w[:i] + c + w[i + 1:]
                if s != w and s in vocab:
                    union(w, s)
                ins = w[:i] + c + w[i:]
                if ins in vocab:
                    union(w, ins)
    comp = collections.defaultdict(set)
    for w in vocab:
        comp[find(w)].add(w)
    lab = {}
    for root, members in comp.items():
        for w in members:
            lab[w] = ('E:' + root) if len(members) >= 2 else 'OTHER-SINGLE'
    return lab

def build_class_map(tokens, rule, K=K_PRIMARY):
    if rule == 'edit1':
        base = edit1_components(set(tokens))
        cl = collections.Counter(base[w] for w in tokens)
        order = [c for c, _ in cl.most_common() if c != 'OTHER-SINGLE']
        keep = set(order[:K - 1])
        cmap = {w: (base[w] if base[w] in keep else 'OTHER') for w in set(tokens)}
        raw = len(set(base.values()))
    else:
        cl = collections.Counter(rule_label(w, rule) for w in tokens)
        keep = set([c for c, _ in cl.most_common() if c != 'OTHER'][:K - 1])
        cmap = {w: (rule_label(w, rule) if rule_label(w, rule) in keep else 'OTHER') for w in set(tokens)}
        raw = len(cl)
    return cmap, raw

def reindex_with_other(cmap):
    """Deterministic indices, OTHER always present (possibly empty)."""
    cnt = collections.Counter(cmap.values())
    labels = [c for c, _ in cnt.most_common() if c != 'OTHER'] + ['OTHER']
    order = {c: i for i, c in enumerate(labels)}
    return {w: order[c] for w, c in cmap.items()}, cnt, order

# ---------- coverage ----------
def face_masks(faces, cmap, K):
    n = len(faces)
    UNIV = (1 << n) - 1
    masks = [0] * K
    R1 = R2 = 0
    for i, f in enumerate(faces):
        bit = 1 << i
        if f['missing'] >= 1:
            R1 |= bit
        if f['missing'] >= 2:
            R2 |= bit
        for w in set(f['words']):
            c = cmap.get(w)
            if c is not None:
                masks[c] |= bit
    return masks, R1, R2, UNIV

def covered(A, B, R1, R2, UNIV, wild):
    if not wild:
        return (A & B).bit_count()
    return ((A & B) | (A & R1 & ~B & UNIV) | (B & R1 & ~A & UNIV) | (R2 & ~A & ~B & UNIV)).bit_count()

def axis_lists(masks, per_axis):
    out = []
    for combo in itertools.combinations(range(len(masks)), per_axis):
        m = 0
        for c in combo:
            m |= masks[c]
        if m:
            out.append((combo, m))
    return out

def max_coverage(masks, R1, R2, UNIV, per_axis, wild):
    lists = axis_lists(masks, per_axis)
    best, wit, nopt = -1, None, 0
    for i in range(len(lists)):
        ci, mi = lists[i]
        for j in range(i + 1, len(lists)):
            cj, mj = lists[j]
            if set(ci) & set(cj):
                continue
            v = covered(mi, mj, R1, R2, UNIV, wild)
            if v > best:
                best, wit, nopt = v, (ci, cj), 1
            elif v == best:
                nopt += 1
    return best, wit, nopt

def null_max(sizes, faces, per_axis, wild, draws, seed):
    rng = random.Random(seed)
    words = sorted({w for f in faces for w in f['words']})
    vals = []
    for d in range(draws):
        pool = words[:]
        rng.shuffle(pool)
        blocks, i = [], 0
        for s in sizes:
            blocks.append(pool[i:i + s]); i += s
        if i < len(pool):
            blocks[-1] = blocks[-1] + pool[i:]
        blocks = [b for b in blocks if b]
        cmap = {}
        for bi, b in enumerate(blocks):
            for w in b:
                cmap[w] = bi
        masks, R1, R2, UNIV = face_masks(faces, cmap, len(blocks))
        v, _, _ = max_coverage(masks, R1, R2, UNIV, per_axis, wild)
        vals.append(v)
    return vals

# ---------- predictive protocol ----------
def predictive(faces_all, rule, draws, seed):
    fit = [f for f in faces_all if f['portion'] == 'fit']
    check = [f for f in faces_all if f['portion'] == 'check']
    def pipeline(fit_faces, check_faces):
        tokens = [w for f in fit_faces for w in f['words']]
        cmap0, _ = build_class_map(tokens, rule)
        cmap, cnt, order = reindex_with_other(cmap0)
        K = len(order)
        masks_f, R1f, R2f, Uf = face_masks(fit_faces, cmap, K)
        best, wit, _ = max_coverage(masks_f, R1f, R2f, Uf, 2, 1)
        if wit is None:
            return best, None, None
        check_map = {}
        for w in {w for f in check_faces for w in f['words']}:
            check_map[w] = cmap.get(w, order['OTHER'])
        masks_c, R1c, R2c, Uc = face_masks(check_faces, check_map, K)
        A = masks_c[wit[0][0]] | masks_c[wit[0][1]]
        B = masks_c[wit[1][0]] | masks_c[wit[1][1]]
        return best, covered(A, B, R1c, R2c, Uc, 1), wit
    obs_fit, obs_check, obs_wit = pipeline(fit, check)
    rng = random.Random(seed)
    null = []
    maxlen = max(len(f['words']) for f in faces_all)
    for d in range(draws):
        rank_cols = [[f['words'][r] for f in faces_all if len(f['words']) > r] for r in range(maxlen)]
        for col in rank_cols:
            rng.shuffle(col)
        ptr = [0] * maxlen
        new_faces = []
        for f in faces_all:
            nf = []
            for r in range(len(f['words'])):
                nf.append(rank_cols[r][ptr[r]]); ptr[r] += 1
            new_faces.append(dict(item=f['item'], portion=f['portion'], missing=f['missing'], words=nf))
        _, cv, _ = pipeline([f for f in new_faces if f['portion'] == 'fit'],
                            [f for f in new_faces if f['portion'] == 'check'])
        null.append(cv if cv is not None else -1)
    return dict(fit_max=obs_fit, check_cov=obs_check,
                witness=[list(c) for c in obs_wit] if obs_wit else None,
                null_mean=round(sum(null) / len(null), 2), null_max=max(null),
                p_check=(1 + sum(x >= obs_check for x in null)) / (draws + 1), draws=draws)

# ---------- main ----------
def main():
    faces_by_src = load_faces()
    sources = ['IT-strict', 'ZL-strict', 'ZL-join', 'ZL-split']
    rules = ['suf1', 'suf2', 'suf3', 'stem2', 'pref2', 'edit1', 'suf2-short']
    res = dict(sources={}, sensitivity_K20={}, predictive={})
    draws = 200
    for src in sources:
        faces = [dict(item=it, **faces_by_src[src][it]) for it in sorted(faces_by_src[src])]
        res['sources'][src] = dict(n_main=len(faces), rules={})
        for rule in rules:
            tokens = [w for f in faces for w in f['words']]
            cmap0, raw = build_class_map(tokens, rule)
            other_tokens = sum(1 for w in tokens if cmap0[w] == 'OTHER')
            cmap, cnt, order = reindex_with_other(cmap0)
            K = len(order)
            masks, R1, R2, UNIV = face_masks(faces, cmap, K)
            sizes = [len({w for w, c in cmap.items() if c == k}) for k in range(K)]
            entry = dict(K=K, n_classes_raw=raw, other_share=round(other_tokens / len(tokens), 4),
                         class_labels=[c for c, _ in cnt.most_common()] + ([] if 'OTHER' in cnt else ['OTHER']),
                         class_sizes=[s for _, s in cnt.most_common()],
                         M1=max(m.bit_count() for m in masks))
            for per_axis, name in [(1, 'M11'), (2, 'M22'), (3, 'M33')]:
                for wild in (0, 1):
                    v, wit, nopt = max_coverage(masks, R1, R2, UNIV, per_axis, wild)
                    entry[f'{name}_wild{wild}'] = v
                    entry[f'{name}_wild{wild}_nopt'] = nopt
                    if per_axis == 2:
                        entry[f'{name}_wild{wild}_witness'] = [list(c) for c in wit] if wit else None
                    vals = null_max(sizes, faces, per_axis, wild, draws, SEED + 17 * per_axis + wild)
                    entry[f'{name}_wild{wild}_null_mean'] = round(sum(vals) / len(vals), 2)
                    entry[f'{name}_wild{wild}_null_max'] = max(vals)
                    entry[f'{name}_wild{wild}_p'] = (1 + sum(x >= v for x in vals)) / (draws + 1)
            res['sources'][src]['rules'][rule] = entry
            print(src, rule, 'K', K, 'M22', entry['M22_wild0'], entry['M22_wild1'],
                  'null', entry['M22_wild1_null_mean'], 'p', entry['M22_wild1_p'], flush=True)
    for src in ['IT-strict', 'ZL-strict']:
        faces = [dict(item=it, **faces_by_src[src][it]) for it in sorted(faces_by_src[src])]
        res['sensitivity_K20'][src] = {}
        for rule in ['suf2', 'stem2', 'edit1']:
            tokens = [w for f in faces for w in f['words']]
            cmap0, _ = build_class_map(tokens, rule, K=20)
            cmap, cnt, order = reindex_with_other(cmap0)
            K = len(order)
            masks, R1, R2, UNIV = face_masks(faces, cmap, K)
            sizes = [len({w for w, c in cmap.items() if c == k}) for k in range(K)]
            e = {}
            for wild in (0, 1):
                v, wit, _ = max_coverage(masks, R1, R2, UNIV, 2, wild)
                vals = null_max(sizes, faces, 2, wild, draws, SEED + 99 + wild)
                e[f'M22_wild{wild}'] = v
                e[f'M22_wild{wild}_p'] = (1 + sum(x >= v for x in vals)) / (draws + 1)
                e[f'M22_wild{wild}_null_mean'] = round(sum(vals) / len(vals), 2)
                e[f'M22_wild{wild}_witness'] = [list(c) for c in wit] if wit else None
            res['sensitivity_K20'][src][rule] = e
            print('K20', src, rule, e, flush=True)
    for src in sources:
        faces = [dict(item=it, **faces_by_src[src][it]) for it in sorted(faces_by_src[src])]
        res['predictive'][src] = {}
        for k, rule in enumerate(rules):
            pr = predictive(faces, rule, 199, SEED + k)
            res['predictive'][src][rule] = pr
            print('PRED', src, rule, pr, flush=True)
    json.dump(res, open(os.path.join(OUT, 'q34_results.json'), 'w'), indent=1)
    print('saved')

if __name__ == '__main__':
    main()
