"""Apply the pre-registered pass criteria to data/derived/results.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
res = json.load((ROOT / 'data/derived/results.json').open())
RULES = ['R0', 'R1', 'R2', 'R3']

for rule in RULES:
    p1 = all(v['wins'][rule] >= 28 for v in res['variants'].values())
    p3 = all(v['positive'][rule]['other']['correct'] * 3 >= 2 * v['positive'][rule]['other']['total']
             and v['positive'][rule]['hand4']['correct'] * 3 >= 2 * v['positive'][rule]['hand4']['total']
             for v in res['variants'].values())
    d1 = all(450 <= v['fabricated'][rule]['correct'] <= 550 for v in res['variants'].values())
    d2 = all(v['pair_decoys'][rule]['mean_invariant'] < 0.5 and v['pair_decoys'][rule]['mean_above'] <= 0.5
             for v in res['variants'].values())
    d3 = all(0.45 <= v['shuffles'][rule]['rate'] <= 0.55 for v in res['variants'].values())
    p2 = d1 and d2 and d3
    print(rule, 'P1', p1, 'P2', p2, '(D1', d1, 'D2', d2, 'D3', d3, ') P3', p3,
          '=> PASS' if (p1 and p2 and p3) else '=> fail')
    for k, v in res['variants'].items():
        print('   ', k, 'wins', v['wins'][rule], 'fab', v['fabricated'][rule]['correct'],
              'ties', v['fabricated'][rule]['tied'],
              'pair inv', v['pair_decoys'][rule]['mean_invariant'],
              'above', v['pair_decoys'][rule]['mean_above'],
              'shuf', round(v['shuffles'][rule]['rate'], 4),
              'sheets', v['sheets'][rule])
