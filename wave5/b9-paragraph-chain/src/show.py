
import json
d=json.load(open('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave5/b9-paragraph-chain/data/voynich_results.json'))
for tp in d:
    print('=====',tp)
    for ps in ['CHAIN','CHAIN_ADJ','FF','LL','WI','LINE','ADJ']:
        r=d[tp][ps]
        print(ps,'N=',r['_N'])
        for s in ['M_letter','M_first','OR_G','M_type','EQ','R2','dLL']:
            if s in r:
                x=r[s]
                print('   %-8s obs=%9.4f null=%9.4f [q95=%9.4f] excess=%9.4f p=%.3f'%(s,x['observed'],x['null_mean'],x['null_q95'],x['excess'],x['p']))
    print('CHAIN nullS:', {k:round(v,4) if isinstance(v,float) else v for k,v in d[tp]['CHAIN_nullS'].items()})
