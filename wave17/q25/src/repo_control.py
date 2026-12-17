"""C0: reproduce the published 445-label category test from resultats.json."""
import json, random, collections, os

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, '..', 'data')
R = json.load(open(os.path.join(DATA, 'research_2026-11-18-legendes-repetitions_categories_resultats.json')))
lieux = R['principal']['lieux']

# evidence: word -> category -> folios attesting it
def build_evidence(entries):
    ev = collections.defaultdict(lambda: collections.defaultdict(set))
    for e in entries:
        ev[e['mot']][e['attendu']].add(e['feuillet'])
    return ev

def outcomes(entries):
    ev = build_evidence(entries)
    res = []
    for e in entries:
        f = e['feuillet']
        voices = collections.Counter()
        for cat, folios in ev[e['mot']].items():
            for q in folios:
                if q != f:
                    voices[cat] += 1
        if voices:
            best = voices.most_common()
            if len(best) > 1 and best[0][1] == best[1][1]:
                pred = None
            else:
                pred = best[0][0]
        else:
            pred = None
        if pred is None:
            issue = 'egalite' if voices else 'absent'
        elif pred == e['attendu']:
            issue = 'juste'
        else:
            issue = 'faux'
        res.append((e['lieu'], pred, issue))
    return res

res = outcomes(lieux)
cnt = collections.Counter(x[2] for x in res)
print('recomputed:', dict(cnt))
print('published: ', R['principal']['total'])
# compare per-location with published
pub = {e['lieu']: (e['prediction'], e['issue']) for e in lieux}
mismatch = [(l, p, i, pub[l]) for l, p, i in res if pub[l] != (p, i)]
print('location mismatches:', len(mismatch), mismatch[:5])

# permutation of categories within folio, seed 68075, 999 perms
rng = random.Random(68075)
by_folio = collections.defaultdict(list)
for idx, e in enumerate(lieux):
    by_folio[e['feuillet']].append(idx)
obs = sum(1 for x in res if x[2] == 'juste')
hits = []
for _ in range(999):
    cats = [e['attendu'] for e in lieux]
    for f, idxs in by_folio.items():
        vals = [cats[i] for i in idxs]
        rng.shuffle(vals)
        for i, v in zip(idxs, vals):
            cats[i] = v
    perm = [{**e, 'attendu': cats[i]} for i, e in enumerate(lieux)]
    hits.append(sum(1 for x in outcomes(perm) if x[2] == 'juste'))
print('observed correct:', obs)
print('null mean:', round(sum(hits)/len(hits), 3), 'min/max:', min(hits), max(hits))
print('perms >= obs:', sum(1 for h in hits if h >= obs), '/999')
