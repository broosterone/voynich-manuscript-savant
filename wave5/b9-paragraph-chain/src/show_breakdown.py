
import json
d=json.load(open('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave5/b9-paragraph-chain/data/voynich_results.json'))
for tp in d:
    print('=====',tp)
    for key in ['CHAIN_by_section','CHAIN_by_lang']:
        print(' ',key)
        for g,r in d[tp][key].items():
            print('    %-14s N=%4d obs=%.4f null=%.4f q95=%.4f excess=%+.4f p=%.3f'%(g,r['N'],r['observed'],r['null_mean'],r['null_q95'],r['excess'],r['p']))
