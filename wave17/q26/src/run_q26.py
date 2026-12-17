"""Q26 runner: controls A1-C3 and the pre-registered statistics A2-A5."""
import csv
import json
import random
from collections import Counter, defaultdict
from math import prod
from pathlib import Path

from q26_lib import DATA, HOME, build_law, it_pages, posteriors, row_marginal, summarize

random.seed(20261217)
OUT = HOME / 'data'


def read_pairs(edition):
    with open(DATA / 'resultats_paires.csv', newline='') as fh:
        return [r for r in csv.DictReader(fh) if r['edition'] == edition]


def page_match(w, page, q, pages):
    """P(no shared row between label w and any word of page) under the null."""
    if w not in q:
        return None, 0
    qw = q[w]
    p0 = 1.0
    lam = 0.0
    for u in pages.get(page, []):
        if u not in q:
            continue
        dot = sum(v * q[u].get(r, 0.0) for r, v in qw.items())
        lam += dot
        p0 *= (1.0 - dot)
    return p0, lam


def poisson_binomial(probs):
    dist = [1.0]
    for p in probs:
        nxt = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            nxt[k] += v * (1 - p)
            nxt[k + 1] += v * p
        dist = nxt
    return dist


def tail(dist, m):
    return sum(dist[m:])


def main():
    res = {}
    J, rows, row_pages, subs = build_law()
    q, total = posteriors(J)
    summ, p_row = summarize(J, total)
    res['summary'] = summ

    # ---- A1 control: published scalars ----
    pub = json.loads((DATA / 'resultats_inverse.json').read_text())
    checks = {
        'rows': (summ['rows'], pub['rows']),
        'forms': (summ['forms'], pub['outcomes']),
        'by_preimages_1': (summ['by_preimages'].get(1, 0), pub['outputs_by_preimages']['1']),
        'by_preimages_2': (summ['by_preimages'].get(2, 0), pub['outputs_by_preimages']['2']),
        'by_preimages_3': (summ['by_preimages'].get(3, 0), pub['outputs_by_preimages']['3']),
        'best_rate': (summ['best_rate'], pub['best_rate']),
        'unique_mass': (summ['unique_mass'], pub['unique_rate']),
        'entropy_rows': (summ['entropy_rows'], pub['entropy']),
        'mutual_info': (summ['mutual_info'], pub['mutual']),
        'weight_total': (summ['weight_total'], pub['weight']),
    }
    descriptive = {
        'published_prior_rate': pub['prior_rate'],
        'max_row_marginal': max(p_row.values()),
        'prior_rate_is_max_marginal': abs(max(p_row.values()) - pub['prior_rate']) <= 1e-12,
    }
    ok = True
    table = []
    for name, (mine, theirs) in checks.items():
        rel = abs(mine - theirs) / max(1e-300, abs(theirs))
        good = rel <= 1e-9
        ok &= good
        table.append(dict(check=name, mine=mine, published=theirs, rel_err=rel, pass_=good))
    res['A1_control'] = dict(pass_=ok, checks=table, descriptive=descriptive)
    if not ok:
        (OUT / 'q26_results.json').write_text(json.dumps(res, indent=2))
        print(json.dumps(res['A1_control'], indent=2))
        raise SystemExit('A1 reconstruction failed; stopping per pre-registration.')

    # ---- A2: collision baseline ----
    c = summ['prior_rate']
    # exact word-pair share probability with multi-row forms (inclusion-exclusion
    # over the rows present in each form; presence marginals, not row marginals)
    presence = Counter()
    pair_mass = Counter()
    triple_mass = Counter()
    for w, cnt in J.items():
        pw = sum(cnt.values()) / total
        rs = sorted(cnt)
        for r in rs:
            presence[r] += pw
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                pair_mass[(rs[i], rs[j])] += pw
                for kk in range(j + 1, len(rs)):
                    triple_mass[(rs[i], rs[j], rs[kk])] += pw
    share_exact = (sum(v * v for v in presence.values())
                   - sum(v * v for v in pair_mass.values())
                   + sum(v * v for v in triple_mass.values()))
    res['A2'] = dict(collision=c, effective_rows=1 / c, share_exact=share_exact,
                     max_row_marginal=max(p_row.values()),
                     equals_published_prior_rate=abs(c - pub['prior_rate']) <= 1e-12)

    # ---- pages and pair table ----
    pages = it_pages()
    pairs_it = read_pairs('IT_separe')
    pairs_zl = read_pairs('ZL_separe')
    res['pair_counts'] = dict(IT=len(pairs_it), ZL=len(pairs_zl),
                              target_pages_missing=[r['target'] for r in pairs_it if r['target'] not in pages])

    # ---- C3: row_n reproduction ----
    c3 = []
    for r in pairs_it:
        w = r['label']
        mine = len(q.get(w, {}))
        c3.append(dict(label=w, mine=mine, published=int(r['row_n']),
                       mine_rows=sorted('|'.join(x) for x in q.get(w, {})),
                       published_rows=r['rows']))
    res['C3'] = dict(pass_=all(z['mine'] == z['published'] for z in c3), rows=c3)

    # ---- A3: nominated-page recurrence ----
    probs = []
    per_label = []
    for r in pairs_it:
        w, target = r['label'], r['target']
        p0, lam = page_match(w, target, q, pages)
        if p0 is None:
            per_label.append(dict(label=w, target=target, in_model=False))
            continue
        probs.append(1 - p0)
        per_label.append(dict(label=w, target=target, in_model=True,
                              row_n=len(q[w]), expected_lambda=lam,
                              p_at_least_one=1 - p0, p_none=p0))
    dist = poisson_binomial(probs)
    M_obs = 0  # published matches column, IT_separe
    m_star = next(m for m in range(len(dist)) if tail(dist, m) <= 0.05)
    res['A3'] = dict(M_observed=M_obs, p_M_ge_1=1 - dist[0], m_star_05=m_star,
                     p_M_ge_2=tail(dist, 2), per_label=per_label)

    # ---- A4: off-target intersections on competitor pages ----
    blocks = defaultdict(list)
    for r in pairs_it:
        blocks[(r['quire'], r['lang'])].append(r)
    comp_probs = []
    comp_detail = []
    for r in pairs_it:
        w = r['label']
        others = {x['target'] for x in blocks[(r['quire'], r['lang'])] if x is not r}
        others.discard(r['target'])
        if w not in q or not others:
            continue
        p_none = 1.0
        hits = []
        for pg in sorted(others):
            p0, _ = page_match(w, pg, q, pages)
            if p0 is None:
                continue
            p_none *= p0
            if p0 < 1:
                hits.append(pg)
        comp_probs.append(1 - p_none)
        comp_detail.append(dict(label=w, competitor_pages=sorted(others),
                                p_any=1 - p_none, hit_pages=hits))
    cdist = poisson_binomial(comp_probs)
    k_obs = 1  # opchor only
    cdf = lambda k: sum(cdist[:k + 1])
    k_low = max(k for k in range(len(cdist)) if cdf(k) <= 0.025)
    k_high = min(k for k in range(len(cdist)) if tail(cdist, k) <= 0.025)
    res['A4'] = dict(expected_labels_with_hit=sum(comp_probs), observed=k_obs,
                     central95=[k_low, k_high], per_label=comp_detail)

    # ---- A5: what would be needed ----
    kmax = 200
    k_nominal = next(k for k in range(1, kmax + 1) if c ** k <= 0.05)
    power_table = []
    k80 = None
    for k in range(1, 61):
        null = [1.0]
        for _ in range(k):
            nxt = [0.0] * (len(null) + 1)
            for m, v in enumerate(null):
                nxt[m] += v * (1 - c)
                nxt[m + 1] += v * c
            null = nxt
        mcrit = next(m for m in range(len(null)) if tail(null, m) <= 0.05)
        # alternative: half the pairs true (share=1), half null (share=c)
        true_pairs, false_pairs = k // 2, k - k // 2
        alt = [1.0]
        for p in [1.0] * true_pairs + [c] * false_pairs:
            nxt = [0.0] * (len(alt) + 1)
            for m, v in enumerate(alt):
                nxt[m] += v * (1 - p)
                nxt[m + 1] += v * p
            alt = nxt
        pw = tail(alt, mcrit)
        power_table.append(dict(k=k, mcrit=mcrit, power=pw))
        if k80 is None and pw >= 0.8:
            k80 = k
    res['A5'] = dict(k_nominal=k_nominal, k_80power_half_true=k80,
                     power_table=power_table[:40])

    # ---- C1: calibration of the share rate ----
    forms = list(J)
    wts = [sum(J[w].values()) for w in forms]
    tot = sum(wts)
    cum = []
    acc = 0
    for v in wts:
        acc += v
        cum.append(acc)
    def draw():
        x = random.random() * tot
        lo, hi = 0, len(cum) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if cum[mid] < x:
                lo = mid + 1
            else:
                hi = mid
        return forms[lo]
    N = 100000
    shared = 0
    for _ in range(N):
        a, b = draw(), draw()
        if set(J[a]) & set(J[b]):
            shared += 1
    share_rate = shared / N
    se = (c * (1 - c) / N) ** 0.5
    se2 = (share_exact * (1 - share_exact) / N) ** 0.5
    res['C1'] = dict(share_rate=share_rate, c=c, share_exact=share_exact,
                     z_vs_c=(share_rate - c) / se, z_vs_exact=(share_rate - share_exact) / se2,
                     pass_vs_c=abs(share_rate - c) <= 3 * se,
                     pass_vs_exact=abs(share_rate - share_exact) <= 3 * se2)

    # ---- C2: positive control, two outputs from one row ----
    pr = list(p_row.items())
    failed = 0
    for _ in range(1000):
        x = random.random()
        acc = 0
        row = None
        for r, v in pr:
            acc += v
            if acc >= x:
                row = r
                break
        outs = [(w, cnt[row]) for w, cnt in J.items() if row in cnt]
        tw = sum(v for _, v in outs)
        picks = []
        for _ in range(2):
            y = random.random() * tw
            acc = 0
            for w, v in outs:
                acc += v
                if acc >= y:
                    picks.append(w)
                    break
        if not set(J[picks[0]]) & set(J[picks[1]]):
            failed += 1
    res['C2'] = dict(trials=1000, failed=failed, pass_=failed == 0)

    # ---- C4: Monte-Carlo calibration of the A3 analytic formula ----
    mc = []
    for r in pairs_it:
        w, target = r['label'], r['target']
        if w not in q or target not in pages:
            continue
        qw = q[w]
        rr = list(qw.items())
        no = 0
        for _ in range(5000):
            x = random.random()
            acc = 0
            row = None
            for rw, v in rr:
                acc += v
                if acc >= x:
                    row = rw
                    break
            hit = False
            for u in pages[target]:
                qu = q.get(u)
                if qu and row in qu:
                    hit = True
                    break
            if not hit:
                no += 1
        mc.append(dict(label=w, mc_p_none=no / 5000, analytic_p_none=page_match(w, target, q, pages)[0]))
    res['C4'] = mc

    (OUT / 'q26_results.json').write_text(json.dumps(res, indent=2))
    print(json.dumps({k: res[k] for k in ('A1_control', 'A2', 'A3', 'A4', 'A5', 'C1', 'C2', 'C3')}, indent=2)[:6000])


if __name__ == '__main__':
    main()
