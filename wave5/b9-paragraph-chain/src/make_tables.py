
import json, csv, sys
from pathlib import Path
sys.path.insert(0,'src')
import common as C

ROOT = Path('.')
res = json.load(open('data/voynich_results.json'))
ctl = json.load(open('data/controls_results.json'))
mat = json.load(open('data/matched_comparison.json'))

# N per section/lang for CHAIN
pages = C.load_voynich_pages(Path('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave4/b7-paragraphs/data/paragraphs_zl.jsonl'))
sec_n = {}
for page, paras in pages.items():
    if len(paras) >= 2:
        sec_n[paras[0]['section']] = sec_n.get(paras[0]['section'], 0) + len(paras) - 1
print('CHAIN pairs by section (ZL):', sec_n)

rows = []
for tp in res:
    for ps in ['CHAIN','CHAIN_ADJ','FF','LL','WI','LINE','ADJ']:
        r = res[tp][ps]
        for s in ['M_letter','NMI_letter','M_first','OR_G','M_type','EQ','R2','dLL']:
            if s in r:
                x = r[s]
                nmi_ex = (x['observed']-x['null_mean'])/r['NMI_letter']['null_mean']*r['NMI_letter']['null_mean'] if False else ''
                rows.append([tp, ps, r['_N'], s, x['observed'], x['null_mean'], x['null_q95'], x['excess'], '', x['p']])
        if 'NMI_letter' in r:
            rows.append([tp, ps, r['_N'], 'NMIex_letter', r['NMI_letter']['observed']-r['NMI_letter']['null_mean'], '', '', '', '', r['NMI_letter']['p']])
for corp in ctl:
    for ps in ctl[corp]:
        r = ctl[corp][ps]
        x = r['M_letter']
        rows.append([corp, ps, r['_N'], 'M_letter', x['observed'], x['null_mean'], x['null_q95'], x['excess'], '', x['p']])
        rows.append([corp, ps, r['_N'], 'NMIex_letter', r['NMI_letter']['observed']-r['NMI_letter']['null_mean'], '', '', '', '', r['NMI_letter']['p']])
for corp in mat:
    for ps in mat[corp]:
        r = mat[corp][ps]
        rows.append([corp+' matched', ps, r['N'], 'excess_nmi_mean', r['excess_nmi_mean'], '', '', r['excess_mean'], '', r['detect_rate_p05']])
with open('data/main_results.csv','w',newline='') as f:
    w = csv.writer(f)
    w.writerow(['corpus','pair_set','N','statistic','observed','null_mean','null_q95','excess','extra','p_or_detect_rate'])
    w.writerows(rows)
print('rows', len(rows))
