
import json
d=json.load(open('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave5/b9-paragraph-chain/data/voynich_results.json'))
for tp in d:
    print('=====',tp)
    r=d[tp]['CHAIN']
    print('CHAIN N=',r['_N'])
    for s in ['M_letter','NMI_letter','M_first','NMI_first','OR_G','M_type','NMI_type','EQ','R2','dLL']:
        x=r[s]
        print('  %-10s obs=%9.4f null=%9.4f q95=%9.4f q99=%9.4f excess=%9.4f p=%.4f'%(s,x['observed'],x['null_mean'],x['null_q95'],x['null_q99'],x['excess'],x['p']))
    print('  nullS:', {k:(round(v,4) if isinstance(v,float) else v) for k,v in d[tp]['CHAIN_nullS'].items()})
