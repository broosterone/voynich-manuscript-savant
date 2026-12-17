
import json
v=json.load(open('data/voynich_results.json'))
c=json.load(open('data/controls_results.json'))
m=json.load(open('data/matched_comparison.json'))
checks = [
 ('ZL CHAIN M_letter obs', v['ZL']['CHAIN']['M_letter']['observed'], 0.13750860684370103),
 ('ZL CHAIN M_letter p', v['ZL']['CHAIN']['M_letter']['p'], 0.22977),
 ('ZL CHAIN NMIex', v['ZL']['CHAIN']['NMI_letter']['observed']-v['ZL']['CHAIN']['NMI_letter']['null_mean'], 0.004749),
 ('IT CHAIN M_letter p', v['IT']['CHAIN']['M_letter']['p'], 0.54446),
 ('ZL nullS p', v['ZL']['CHAIN_nullS']['p'], 0.4635),
 ('IT nullS p', v['IT']['CHAIN_nullS']['p'], 0.6454),
 ('Caesar CHAIN p', c['Caesar_pooled']['CHAIN']['M_letter']['p'], 0.052),
 ('Caesar CHAIN_ADJ p', c['Caesar_pooled']['CHAIN_ADJ']['M_letter']['p'], None),
 ('Augustine LL p', c['Augustine']['LL']['M_letter']['p'], 0.001),
 ('TIMM CHAIN p', c['TIMM_voynich_skeleton']['CHAIN']['M_letter']['p'], 0.016),
 ('ZL WI p', v['ZL']['WI']['M_letter']['p'], 0.037),
 ('ZL ADJ p', v['ZL']['ADJ']['M_letter']['p'], 0.001),
 ('matched Caesar CHAIN nmi', m['Caesar']['CHAIN']['excess_nmi_mean'], 0.0206),
 ('matched ZL CHAIN nmi', m['ZL']['CHAIN']['excess_nmi_mean'], 0.0003),
]
for name, got, exp in checks:
    if exp is None:
        print('%-28s = %s' % (name, got))
    else:
        ok = abs(got-exp) <= max(1e-3, abs(exp)*0.02)
        print('%-28s %s (got %s, expected %s)' % (name, 'OK' if ok else 'MISMATCH', round(got,6), exp))
