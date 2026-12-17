
import json
d=json.load(open('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave5/b9-paragraph-chain/data/voynich_results.json'))
for tp in d:
    print('=====',tp)
    for g,r in d[tp]['CHAIN_by_lang'].items():
        print('  lang %-6s obs=%.4f null=%.4f excess=%+.4f p=%.3f'%(g,r['observed'],r['null_mean'],r['excess'],r['p']))
    for ps in ['WI','LINE','ADJ','FF','LL','CHAIN_ADJ']:
        r=d[tp][ps]['NMI_letter']
        print('  %-9s NMIex=%+.5f p=%.3f'%(ps,r['observed']-r['null_mean'],r['p']))
