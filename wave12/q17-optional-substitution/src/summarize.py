"""Render data/results_{ZL,IT}.json into markdown tables (data/summary.md)."""
import json

FAM = 'ktpf'


def load(c):
    with open(f'data/results_{c}.json') as fh:
        return json.load(fh)


out = []
for c in ('ZL', 'IT'):
    try:
        r = load(c)
    except FileNotFoundError:
        continue
    out.append(f'## {c}')
    out.append(f"sites {r['sites']} on {r['pages']} pages; family total {r['family_total']}; "
               f"shares {r['shares']}; covered/clear chars {r['bucket'][0]}/{r['bucket'][1]}")
    out.append('')
    out.append('| pair (+ = first gains) | dLL |')
    out.append('|---|---:|')
    for k, v in sorted(r['real']['pairs'].items(), key=lambda kv: -kv[1]):
        out.append(f'| {k} | {v} |')
    out.append(f"decision: {r['real']['decision']} gainer {r['real']['gainer']} loser "
               f"{r['real']['loser']} dLL {r['real']['dLL']}")
    out.append('')
    for key in ('C1_placebo', 'C2_permutation', 'C4_hand3', 'C6_token_level', 'C5_margins', 'S16_label_permuted'):
        if key in r:
            out.append(f'- {key}: {r[key]}')
    out.append('')
    out.append('| scenario | correct | wrong | abstain | mean dLL of true pair | chosen |')
    out.append('|---|---:|---:|---:|---:|---|')
    for name, v in r['sims'].items():
        if name.startswith('G'):
            continue
        top = ', '.join(f'{k}:{n}' for k, n in sorted(v['chosen'].items(), key=lambda kv: -kv[1])[:3])
        out.append(f"| {name} | {v['correct']} | {v['wrong']} | {v['abstain']} | "
                   f"{v['dLL_true_mean']} | {top} |")
    out.append('')
    out.append('Grid (descriptive, 300 reps): odds -> correct/300 for each directed pair')
    out.append('')
    grid = {}
    for name, v in r['sims'].items():
        if not name.startswith('G'):
            continue
        o, rest = name[1:].split('_', 1)
        grid.setdefault(rest, {})[o] = v['correct']
    out.append('| pair | ' + ' | '.join(sorted({o for d in grid.values() for o in d}, key=float)) + ' |')
    out.append('|---|' + '---|' * len({o for d in grid.values() for o in d}))
    for pair, d in sorted(grid.items()):
        out.append(f'| {pair} | ' + ' | '.join(str(d.get(o, '')) for o in sorted(d, key=float)) + ' |')
    out.append('')

open('data/summary.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[:40]))
print('...')
print('wrote data/summary.md')
