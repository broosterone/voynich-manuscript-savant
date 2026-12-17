
import json
d=json.load(open('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave5/b9-paragraph-chain/data/controls_results.json'))
for corp in d:
    print('=====',corp)
    for ps in ['CHAIN','FF','LL','WI','LINE','ADJ']:
        r=d[corp][ps]
        x=r['M_letter']
        print('  %-9s N=%6d M_letter obs=%.4f null=%.4f q95=%.4f excess=%+.4f NMIex=%.4f p=%.3f'%(ps,r['_N'],x['observed'],x['null_mean'],x['null_q95'],x['excess'],r['NMI_letter']['observed']-r['NMI_letter']['null_mean'],x['p']))
