"""Run the pre-registered Q05 experiment: R0-R3 on rings, controls and decoys."""
import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

from corpus_q05 import EDITIONS, check_inputs, corpus, extremities
from decoys_q05 import (conceal, no_message, pair_preserving, shuffle_groups, slices)
from rules_q05 import (Boundary2, Cond2, LengthRule, Reader, prepare_raw, sig, sign)
from scope_q05 import scope

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / 'data/derived'
VARIANTS = [(e, s) for e in EDITIONS for s in (False, True)]
NAMES = {'R0': Reader, 'R1': Boundary2, 'R2': Cond2, 'R3': LengthRule}
EPS = 1e-9


def vname(e, split):
    return e + ('_split' if split else '_joined')


def binom_tail(n, k):
    """One-sided P(X >= k) under 1/2."""
    if k <= 0:
        return 1.0
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def build_rules(edition, split):
    prep = prepare_raw(edition, split)
    train = prep['train']
    ext = [[extremities(x) for x in line] for line in train]
    return {'R0': Reader(ext), 'R1': Boundary2(train), 'R2': Cond2(ext), 'R3': LengthRule(train)}, prep


def positive_controls(rules, prep):
    std = slices(prep['ordinary'], 'other', True)
    near = slices(prep['local'], 'hand4', False)
    # Each rule sees exactly the same concealed blocks (same seed per rule).
    concealed = {}
    for kind, seqs in [('other', std), ('hand4', near)]:
        rng = random.Random(1590101)
        concealed[kind] = [(conceal(b['groups'], rng), b) for b in seqs]
    out = {}
    for rule_name, rule in rules.items():
        rec = {}
        for kind in ('other', 'hand4'):
            correct = ties = 0
            for (seq, target, _), b in concealed[kind]:
                got = sign(rule.score(seq))
                correct += int(got == target)
                ties += int(got == 0)
            rec[kind] = dict(total=len(concealed[kind]), correct=correct, ties=ties)
        out[rule_name] = rec
    return out, len(std), len(near)


def fabricated(rules, n=1000, seed=1590101):
    rng = random.Random(seed)
    seqs = [no_message(rng) for _ in range(n)]
    out = {}
    for rule_name, rule in rules.items():
        votes = Counter(sign(rule.score(s)) for s in seqs)
        out[rule_name] = dict(n=n, correct=votes[1], tied=votes[0], reverse=votes[-1])
    return out


def ring_scores(rules, readings, selected, edition, split):
    rows = []
    for locus in selected:
        raw = readings[edition][locus].fields(split)
        rec = dict(locus=locus, sheet=readings[edition][locus].sheet)
        for rule_name, rule in rules.items():
            rec[rule_name] = rule.score(raw)
        rows.append(rec)
    return rows


def pair_decoys(rules, readings, selected, edition, split, k=20, seed=50201):
    per_ring = []
    detail = []
    for locus in selected:
        raw = readings[edition][locus].fields(split)
        rng = random.Random(seed + sum(map(ord, locus)))
        orig = {name: rule.score(raw) for name, rule in rules.items()}
        dec = {name: [] for name in rules}
        for _ in range(k):
            d = pair_preserving(raw, rng)
            for name, rule in rules.items():
                dec[name].append(rule.score(d))
                if name == 'R0':
                    assert abs(rule.score(d) - orig[name]) < 1e-7, 'R0 must be invariant'
        rec = dict(locus=locus, sheet=readings[edition][locus].sheet)
        for name in rules:
            vals = dec[name]
            above = sum((v > orig[name] + EPS) + 0.5 * (abs(v - orig[name]) <= EPS) for v in vals) / k
            inv = sum(abs(v - orig[name]) <= EPS for v in vals) / k
            same = sum((sign(v) == sign(orig[name])) + 0.5 * (sign(v) == 0 and sign(orig[name]) == 0)
                       for v in vals) / k
            rec[name] = dict(above=above, invariant=inv, same_verdict=same)
        per_ring.append(rec)
    return per_ring


def shuffles(rules, readings, selected, edition, split, reps=199, seed=1592601):
    rng = random.Random(seed)
    out = {}
    for name, rule in rules.items():
        success = tie = 0
        for locus in selected:
            raw = readings[edition][locus].fields(split)
            for _ in range(reps):
                s = sign(rule.score(shuffle_groups(raw, rng)))
                success += int(s == 1)
                tie += int(s == 0)
        total = len(selected) * reps
        out[name] = dict(total=total, success=success, ties=tie,
                         rate=(2 * success + tie) / (2 * total))
    return out


def exchange(rules, readings, edition, split, locus='f70v1.12'):
    raw = list(readings[edition][locus].fields(split))
    out = {}
    try:
        i = raw.index('okeodal')
        j = raw.index('okeolol')
    except ValueError:
        return dict(locus=locus, found=False, groups=list(raw)[:0])
    swapped = list(raw)
    swapped[i], swapped[j] = swapped[j], swapped[i]
    for name, rule in rules.items():
        a, b = rule.score(raw), rule.score(swapped)
        out[name] = dict(original=round(a, 9), swapped=round(b, 9), delta=round(a - b, 9),
                         verdict=sign(a - b))
    out.update(locus=locus, found=True, i=i, j=j)
    return out


def conditional_information(edition, split):
    """Held-out predictive gain of a trigram over a bigram on signatures."""
    prep = prepare_raw(edition, split)
    old = json.load((ROOT / 'data/codex-src/split.json').open())
    fit, test = set(old['fit']), set(old['test'])
    train = [[sig(x) for x in line] for line in prep['train']]
    big = Counter(); tri = Counter(); ctx = Counter(); bctx = Counter()
    for line in train:
        for b, c in zip(line, line[1:]):
            if b and c:
                big[b, c] += 1; bctx[b] += 1
        for a, b, c in zip(line, line[1:], line[2:]):
            if a and b and c:
                tri[a, b, c] += 1; ctx[b, a] += 1
    # test lines: P0 prose on test sheets
    test_lines = []
    for line in corpus(edition, 'prose').values():
        if line.sheet in test and line.kind == 'P0':
            test_lines.append([sig(x) for x in line.fields(split)])
    n = 676
    ll_b = ll_t = 0.0; count = 0
    for line in test_lines:
        for b, c in zip(line, line[1:]):
            if not (b and c):
                continue
            pb = (big[b, c] + .5) / (bctx[b] + n / 2)
            n_abc = tri[b if False else b, c] if False else None
            ll_b += math.log2(pb)
            count += 1
        for a, b, c in zip(line, line[1:], line[2:]):
            if not (a and b and c):
                continue
            n_abc = tri[a, b, c]
            lam = n_abc / (n_abc + 10)
            pbig = (big[b, c] + .5) / (bctx[b] + n / 2)
            pml = n_abc / ctx[b, a] if ctx[b, a] else 0.
            ll_t += math.log2(lam * pml + (1 - lam) * pbig)
    return dict(test_edges=count, bigram_bits=round(ll_b, 3), trigram_bits=round(ll_t, 3),
                gain_bits=round(ll_t - ll_b, 3), gain_per_edge=round((ll_t - ll_b) / count, 6) if count else None)


if __name__ == '__main__':
    check_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    readings = {e: corpus(e, 'ring') for e in EDITIONS}
    selected, _ = scope(readings)
    results = dict(rings=selected, variants={})
    score_rows = []
    pair_rows = []
    info = {}
    for edition, split in VARIANTS:
        key = vname(edition, split)
        rules, prep = build_rules(edition, split)
        rows = ring_scores(rules, readings, selected, edition, split)
        for r in rows:
            for name in rules:
                score_rows.append(dict(variant=key, locus=r['locus'], sheet=r['sheet'], rule=name,
                                       score=round(r[name], 9), verdict=sign(r[name])))
        wins = {name: sum(sign(r[name]) == 1 for r in rows) for name in rules}
        names = list(rules)
        agree = {}
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                same = sum(sign(r[a]) == sign(r[b]) for r in rows)
                agree[a + '_' + b] = same
        ties = {name: sum(sign(r[name]) == 0 for r in rows) for name in rules}
        sheets = {name: {sh: round(math.fsum(r[name] for r in rows if r['sheet'] == sh), 6)
                         for sh in sorted({r['sheet'] for r in rows})} for name in rules}
        pos, nstd, nnear = positive_controls(rules, prep)
        fab = fabricated(rules)
        shuf = shuffles(rules, readings, selected, edition, split)
        results['variants'][key] = dict(
            wins=wins, ties=ties, n=len(rows), agree=agree, p_coin={k: binom_tail(len(rows) - ties[k], wins[k]) for k in rules},
            sheets=sheets, positive=pos, n_std=nstd, n_near=nnear, fabricated=fab, shuffles=shuf)
        print(key, 'wins', wins, 'fab', {k: v['correct'] for k, v in fab.items()},
              'shuf', {k: round(v['rate'], 4) for k, v in shuf.items()}, flush=True)
        pr = pair_decoys(rules, readings, selected, edition, split)
        for r in pr:
            for name in rules:
                pair_rows.append(dict(variant=key, locus=r['locus'], sheet=r['sheet'], rule=name, **r[name]))
        for name in rules:
            vals = [r[name] for r in pr]
            below = sum(v['above'] < 0.5 for v in vals)
            above = sum(v['above'] > 0.5 for v in vals)
            results['variants'][key].setdefault('pair_decoys', {})[name] = dict(
                mean_above=round(sum(v['above'] for v in vals) / len(vals), 4),
                mean_invariant=round(sum(v['invariant'] for v in vals) / len(vals), 4),
                mean_same=round(sum(v['same_verdict'] for v in vals) / len(vals), 4),
                rings_below=below, rings_above=above,
                p_below=round(binom_tail(len(vals), below), 6))
        ex = exchange(rules, readings, edition, split)
        results['variants'][key]['exchange'] = ex
        if key == 'ZL_joined':
            info['ZL_joined'] = conditional_information(edition, split)
        if key == 'IT_joined':
            info['IT_joined'] = conditional_information(edition, split)
    results['conditional_information'] = info
    with (OUT / 'results.json').open('w') as fp:
        json.dump(results, fp, indent=1)
    with (OUT / 'scores_rings.csv').open('w', newline='') as fp:
        w = csv.DictWriter(fp, fieldnames=list(score_rows[0]), lineterminator='\n')
        w.writeheader(); w.writerows(score_rows)
    with (OUT / 'pair_decoys.csv').open('w', newline='') as fp:
        w = csv.DictWriter(fp, fieldnames=list(pair_rows[0]), lineterminator='\n')
        w.writeheader(); w.writerows(pair_rows)
    print('saved', OUT / 'results.json')
