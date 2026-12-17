#!/usr/bin/env python3
"""Q44 registered analysis: intercalary cycle vs regular spacing on f103r red centres.
Implements E0, T1, T2a-c, C1, T3, T4, T5, T6 of PRE-REGISTRATION.md.
"""
import csv, itertools, json, re, statistics
from pathlib import Path
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
ZL = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt')
N = 19; K = 7
M = frozenset({3, 6, 8, 11, 14, 17, 19})   # Metonic set, years 1..19
OBS = frozenset({1, 4, 6, 9, 12, 14, 17})  # f103r red ranks

results = {}
log = []
def say(*a):
    s = ' '.join(str(x) for x in a)
    log.append(s)
    print(s)

def rot(s, t):
    return frozenset((r - 1 + t) % N + 1 for r in s)

def maximally_even(vec):
    # quota condition on every circular interval of length L
    bits = [1 if i in vec else 0 for i in range(1, N + 1)]
    ext = bits * 2
    for L in range(1, N):
        lo, hi = (K * L) // N, -((-K * L) // N)  # floor, ceil
        for st in range(N):
            c = sum(ext[st:st + L])
            if not (lo <= c <= hi):
                return False
    return True

# ---------- data ----------
def parse_zl():
    lines = ZL.read_text(encoding='utf-8', errors='replace').splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith('<f103r'))
    end = next(i for i, l in enumerate(lines[start + 1:], start + 1) if l.startswith('<f103v'))
    sec = lines[start:end]
    comments, loci = [], []
    for l in sec:
        if l.startswith('#'):
            m = re.search(r'(Darkish|Dark|Lightish|Light)\s+star,\s*(\d+)\s+points', l)
            if m:
                comments.append({'dark_word': m.group(1), 'points': int(m.group(2))})
            continue
        m = re.match(r'<f103r\.(\d+)[^>]*>\s*(.*)', l)
        if m:
            loci.append({'locus': int(m.group(1)), 'text': m.group(2)})
    return comments, loci

def norm_words(text):
    text = re.sub(r'<!.*?>', ' ', text)
    text = text.replace('<%>', ' ').replace('<$>', ' ')
    text = re.sub(r'@\d+;?', ' ', text)
    text = re.sub(r'\[([^:\]]+):[^\]]*\]', r'\1', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text)
    return [w for w in re.split(r'[\s.,]+', text) if w]

comments, loci = parse_zl()
assert len(comments) == N, len(comments)

rows = [r for r in csv.DictReader(open(DATA / 'centres.csv')) if r['page'] == 'f103r']
rows.sort(key=lambda r: int(r['rank']))
assert len(rows) == N

# star-to-star text units
locus_star = [int(r['zl_next'].split('.')[1]) for r in rows]
maxloc = max(x['locus'] for x in loci)
units = []
for i in range(N):
    a = locus_star[i]
    b = locus_star[i + 1] if i + 1 < N else maxloc + 1
    ls = [x for x in loci if a <= x['locus'] < b]
    words = []
    for x in ls:
        words += norm_words(x['text'])
    units.append({'rank': i + 1, 'start_locus': a, 'n_lines': len(ls),
                  'n_words': len(words), 'n_chars': sum(len(w) for w in words),
                  'first_word': words[0] if words else ''})

stars = []
for i, r in enumerate(rows):
    stars.append({
        'rank': i + 1, 'x': int(r['x']), 'y': int(r['y']), 'visual': r['visual'],
        'zl_locus': r['zl_next'], 'zl_word': r['zl'], 'start_locus': locus_star[i],
        'points': comments[i]['points'], 'dark_word': comments[i]['dark_word'],
        'n_lines': units[i]['n_lines'], 'n_words': units[i]['n_words'],
        'n_chars': units[i]['n_chars'], 'first_word': units[i]['first_word'],
    })
with open(DATA / 'f103r_stars.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(stars[0]))
    w.writeheader(); w.writerows(stars)
say('data table written: data/f103r_stars.csv')
say('loci of stars:', locus_star)
say('points:', [s['points'] for s in stars])
say('visual:', ''.join(s['visual'] for s in stars))
say('line counts:', [s['n_lines'] for s in stars])
say('word counts:', [s['n_words'] for s in stars])

ys = np.array([s['y'] for s in stars], float)
lines_at_star = np.array([s['start_locus'] for s in stars], float)
red = np.array([s['visual'] == 'R' for s in stars])

# ---------- E0 ----------
all_sets = [frozenset(c) for c in itertools.combinations(range(1, N + 1), K)]
me = [s for s in all_sets if maximally_even(s)]
rot_m = {rot(M, t) for t in range(N)}
rot_o = {rot(OBS, t) for t in range(N)}
say('\nE0: total 7-subsets', len(all_sets), '| maximally even', len(me),
    '| rotations of Metonic', len(rot_m), '| rotations of observed', len(rot_o))
say('E0: all three families equal:', set(me) == rot_m == rot_o)
say('E0: observed is maximally even:', OBS in me)
results['E0'] = {'n_subsets': len(all_sets), 'n_max_even': len(me),
                 'families_equal': set(me) == rot_m == rot_o}

# ---------- T1 ----------
def matches(a, b):
    return len(a & b)

M_obs = matches(OBS, M)
null_m = [matches(rot(M, t), M) for t in range(N)]
p1 = np.mean([c >= M_obs for c in null_m])
say('\nT1: M(observed, Metonic, year1=top) =', M_obs)
say('T1: match distribution over rotations:', sorted(null_m))
say('T1: one-sided p =', p1)
pc1 = matches(M, M), np.mean([c >= 7 for c in null_m])
say('T1 PC1 (observed := Metonic): M =', pc1[0], 'p =', pc1[1])
# secondary post hoc
rev = frozenset(N + 1 - r for r in OBS)
M_rev = matches(rev, M)
p_rev = np.mean([c >= M_rev for c in null_m])
say('T1 secondary (post hoc, bottom-up): M =', M_rev, 'p =', p_rev)
results['T1'] = {'M_obs': M_obs, 'p': float(p1), 'null_dist': sorted(null_m),
                 'posthoc_bottom_up_M': M_rev, 'posthoc_bottom_up_p': float(p_rev)}

# ---------- T2 ----------
def rms_even(vals):
    k = np.arange(len(vals))
    A = np.vstack([np.ones_like(k), k]).T
    coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    res = vals - A @ coef
    return float(np.sqrt(np.mean(res ** 2)))

def y_of(rank_set):
    return np.array([ys[r - 1] for r in sorted(rank_set)])

rotations = [rot(OBS, t) for t in range(N)]
S = {r: rms_even(y_of(r)) for r in rotations}
S_obs = S[OBS]
order = sorted(S.values())
rank_obs = order.index(S_obs) + 1
p2a = rank_obs / N
say('\nT2a: S(observed) = %.2f  rank = %d/19  p = %.4f' % (S_obs, rank_obs, p2a))
say('T2a: best rotation S = %.2f at %s' % (order[0], sorted(S, key=S.get)[0]))
say('T2a: S values by rotation:', ['%d:%.1f' % (t, S[rot(OBS, t)]) for t in range(N)])
results['T2a'] = {'S_obs': S_obs, 'rank': rank_obs, 'p': p2a,
                  'best': sorted(sorted(S, key=S.get)[0]), 'S_all': {str(t): S[rot(OBS, t)] for t in range(N)}}

# T2b over all subsets
S_all = {}
for s in all_sets:
    S_all[s] = rms_even(y_of(s))
minS = min(S_all.values())
argmins = [s for s, v in S_all.items() if v <= minS + 1e-9]
pct = 100.0 * np.mean([v <= S_obs + 1e-9 for v in S_all.values()])
say('T2b: min RMS over all 50388 = %.2f, argmin(s) = %s' % (minS, [sorted(a) for a in argmins]))
say('T2b: observed RMS percentile among all subsets = %.1f%%' % pct)
say('T2b: observed is argmin:', OBS in argmins)
results['T2b'] = {'minS': minS, 'argmins': [sorted(a) for a in argmins],
                  'percentile_obs': float(pct), 'is_argmin': OBS in argmins}

# T2c line space
def rms_even_vals(vals): return rms_even(np.asarray(vals, float))
l_of = lambda rs: np.array([lines_at_star[r - 1] for r in sorted(rs)])
SL = {r: rms_even(l_of(r)) for r in rotations}
rank_L = sorted(SL.values()).index(SL[OBS]) + 1
say('T2c: line-space S(observed) = %.2f rank = %d/19 p = %.4f' % (SL[OBS], rank_L, rank_L / N))
results['T2c'] = {'S_obs': SL[OBS], 'rank': rank_L, 'p': rank_L / N}

# C1: permuted geometry
rng = np.random.default_rng(20261217)
ranks_perm = []
for _ in range(10000):
    yp = rng.permutation(ys)
    Sp = {r: rms_even(np.array([yp[r - 1] for r in sorted(r)])) for r in rotations}
    ranks_perm.append(sorted(Sp.values()).index(Sp[OBS]) + 1)
ranks_perm = np.array(ranks_perm)
say('C1: permuted-geometry rank of observed: mean %.2f, P(rank<=3) = %.3f, P(rank=1) = %.3f'
    % (ranks_perm.mean(), np.mean(ranks_perm <= 3), np.mean(ranks_perm == 1)))
results['C1'] = {'mean_rank': float(ranks_perm.mean()), 'p_rank_le3': float(np.mean(ranks_perm <= 3)),
                 'p_rank1': float(np.mean(ranks_perm == 1))}

# ---------- T3 ----------
pts = np.array([s['points'] for s in stars])
keep = pts != 6
tab = [[int(np.sum(red & keep & (pts == 7))), int(np.sum(red & keep & (pts == 8)))],
       [int(np.sum(~red & keep & (pts == 7))), int(np.sum(~red & keep & (pts == 8)))]]
odds, pf = stats.fisher_exact(tab)
say('\nT3: table [[red7,red8],[clear7,clear8]] =', tab, 'Fisher two-sided p = %.4f' % pf)
# permutation of mean point difference
obs_diff = pts[red].mean() - pts[~red].mean()
cnt = 0
for _ in range(10000):
    lab = rng.permutation(red)
    if abs(pts[lab].mean() - pts[~lab].mean()) >= abs(obs_diff) - 1e-12:
        cnt += 1
say('T3: mean points red %.2f clear %.2f diff %.2f, permutation two-sided p = %.4f'
    % (pts[red].mean(), pts[~red].mean(), obs_diff, cnt / 10000))
rho, prho = stats.spearmanr(pts, np.arange(1, N + 1))
say('T3: Spearman(points, rank) rho = %.3f p = %.3f' % (rho, prho))
results['T3'] = {'table': tab, 'fisher_p': float(pf), 'mean_red': float(pts[red].mean()),
                 'mean_clear': float(pts[~red].mean()), 'perm_p': cnt / 10000,
                 'spearman_rho': float(rho), 'spearman_p': float(prho)}

# ---------- T4 ----------
def mw(feature):
    a = np.array([s[feature] for s in stars if s['visual'] == 'R'])
    b = np.array([s[feature] for s in stars if s['visual'] == 'C'])
    u, p = stats.mannwhitneyu(a, b, alternative='two-sided', method='exact')
    return float(a.mean()), float(b.mean()), float(u), float(p)

for ft in ['n_lines', 'n_words']:
    ma, mb, u, p = mw(ft)
    say('T4: %s red mean %.2f clear mean %.2f U = %.1f exact two-sided p = %.4f' % (ft, ma, mb, u, p))
    results.setdefault('T4', {})[ft] = {'mean_red': ma, 'mean_clear': mb, 'U': u, 'p': p}

# ---------- T5 ----------
pages = {}
for r in csv.DictReader(open(DATA / 'centres.csv')):
    if r['visual'] not in ('R', 'C'):
        continue
    pages.setdefault(r['page'], []).append((int(r['rank']), r['visual'] == 'R'))
order_pages = ['f103r', 'f103v', 'f104r', 'f104v', 'f105r', 'f105v', 'f106r', 'f106v', 'f107r',
               'f107v', 'f108r', 'f108v', 'f111r', 'f111v', 'f112r', 'f112v', 'f113r', 'f113v',
               'f114r', 'f114v', 'f115r', 'f115v', 'f116r']
seq = []
page_index = []
for pg in order_pages:
    rr = sorted(pages[pg])
    for _, c in rr:
        seq.append(c); page_index.append(pg)
seq = np.array(seq); page_index = np.array(page_index)
others = np.array([pg != 'f103r' for pg in page_index])
say('\nT5: pages', len(pages), 'stars total', len(seq), 'main stars on other pages', int(others.sum()))

def err_continuous(seq, mask, direction):
    best = None; bestph = None
    s = seq if direction > 0 else seq[::-1]
    m = mask if direction > 0 else mask[::-1]
    cyc = [1 if (i % N + 1) in M else 0 for i in range(len(s))]
    for ph in range(N):
        pred = np.array([cyc[(i + ph) % N] for i in range(len(s))])
        e = int(np.sum(((pred == 1) != s)[m]))
        if best is None or e < best:
            best = e; bestph = ph
    return best, bestph

def err_reset(seq, mask):
    tot = 0; pages_err = {}
    for pg in order_pages:
        sel = np.where(page_index == pg)[0]
        s = seq[sel]
        if not len(s):
            continue
        b = None
        for ph in range(N):
            pred = np.array([1 if ((i + ph) % N + 1) in M else 0 for i in range(len(s))])
            e = int(np.sum(pred != s))
            b = e if b is None else min(b, e)
        tot += b; pages_err[pg] = b
    return tot, pages_err

def err_alt(seq, mask):
    tot = 0
    for pg in order_pages:
        sel = np.where(page_index == pg)[0]
        s = seq[sel]
        if not len(s): continue
        e0 = int(np.sum((np.arange(len(s)) % 2 == 0) != s))
        e1 = len(s) - e0
        tot += min(e0, e1)
    return tot

best_fwd, ph_fwd = err_continuous(seq, others, +1)
best_rev, ph_rev = err_continuous(seq, others, -1)
best_cont = min(best_fwd, best_rev)
reset_tot, per_page = err_reset(seq, others)
alt_tot = err_alt(seq, others)
say('T5: continuous best error = %d (phase %d, direction %s)'
    % (best_cont, ph_fwd if best_fwd <= best_rev else ph_rev, '+' if best_fwd <= best_rev else '-'))
say('T5: per-page reset best error = %d' % reset_tot)
say('T5: alternation error = %d' % alt_tot)
say('T5: decision (continuous>2*alt and reset>2*alt):', best_cont > 2 * alt_tot and reset_tot > 2 * alt_tot)
n_alt_exact = 0
alt_page_err = {}
for pg in order_pages:
    sel = np.where(page_index == pg)[0]
    s = seq[sel]
    e0 = int(np.sum((np.arange(len(s)) % 2 == 0) != s))
    e = min(e0, len(s) - e0)
    alt_page_err[pg] = e
    if pg != 'f103r' and e == 0:
        n_alt_exact += 1
say('T5: pages exactly matching alternation (excluding f103r):', n_alt_exact)
n19 = [(pg, int(len(pages[pg])), int(sum(c for _, c in pages[pg]))) for pg in order_pages if len(pages[pg]) == 19]
say('T5: pages with 19 stars (page, n, red):', n19)
results['T5'] = {'continuous_best': best_cont, 'reset_best': reset_tot, 'alternation': alt_tot,
                 'rejected': bool(best_cont > 2 * alt_tot and reset_tot > 2 * alt_tot),
                 'pages_exact_alternation_excl_f103r': n_alt_exact, 'pages19': n19,
                 'n_stars_other_pages': int(others.sum())}

# ---------- T6 ----------
say('\nT6: k=7 on n=19. P under alternation = 0; P under uniform k = 1/18 = %.4f; P under Metonic = 1'
    % (1 / 18))
say('T6: likelihood ratios (Metonic : alternation) = infinite; (Metonic : uniform k) = 18; (uniform k : alternation) = infinite')
results['T6'] = {'p_alternation': 0.0, 'p_uniform_k': 1 / 18, 'p_metonic': 1.0}

(DATA / 'results.json').write_text(json.dumps(results, indent=2))
(ROOT / 'data' / 'analysis_log.txt').write_text('\n'.join(log))
say('\nresults.json and analysis_log.txt written')
