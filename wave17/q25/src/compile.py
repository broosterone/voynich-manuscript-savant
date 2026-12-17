import json, os, glob
D = os.path.join(os.path.dirname(__file__), '..', 'data', 'blocks')
order = ['ZL_primary','ZL_S1','ZL_S2','ZL_S4','ZL_S5',
         'IT_primary','IT_S1','IT_S2','IT_S4','IT_S5']
for name in order:
    p = os.path.join(D, name + '.json')
    if not os.path.exists(p):
        print(f'{name:12s} PENDING'); continue
    d = json.load(open(p))
    parts = []
    for k in ['A','B','C']:
        if k in d:
            v = d[k]
            obs = v['obs']
            obs = round(obs,3) if isinstance(obs,float) else obs
            parts.append(f"{k}: obs={obs} p={v['p']:.4f}")
    print(f"{name:12s} n={d.get('n_labels','-')}  " + '  '.join(parts))
print()
for q in ['0.0','0.02','0.05','0.1','0.2','0.5','1.0']:
    p = os.path.join(D, f'power_q{q}.json')
    if not os.path.exists(p):
        print(f'power q={q} PENDING'); continue
    d = json.load(open(p))
    res = d['res']
    pB = [x['pB'] for x in res]; pC = [x['pC'] for x in res]
    print(f"power q={q:4s} reps={d['reps']}  B: {sum(p<0.05 for p in pB)/len(pB):.3f}  C: {sum(p<0.05 for p in pC)/len(pC):.3f}")
p = os.path.join(D, 'power_A_q1.json')
print('power A q=1:', json.load(open(p)) if os.path.exists(p) else 'PENDING')
for s in ['struct_ZL','struct_IT']:
    p = os.path.join(D, s + '.json')
    if os.path.exists(p):
        d = json.load(open(p))
        print(s, {k: d[k] for k in ['n_labels','n_tokens','n_pages','n_folios','n_multi_pages','labels_per_category','pages_per_category','distinct_texts']})
