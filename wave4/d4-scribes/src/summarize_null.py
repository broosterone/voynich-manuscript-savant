import json, collections
import numpy as np
res=json.load(open('data/null_resampling.json'))
print('n reps', len(res))
def dist(key):
    c=collections.Counter(r[key] for r in res)
    return dict(sorted(c.items()))
for key in ('best_bic_k','best_sil_k'):
    print(key, dist(key))
for key, obs in (('max_sil',0.1461),('bic_gain',5575.0),('ari_k2_currier',0.8566),('ari_bestgmm_currier',0.2937)):
    v=np.array([r[key] for r in res])
    print('%s: null mean %.4f sd %.4f p95 %.4f max %.4f | observed %.4f | pctile %.1f' % (key, v.mean(), v.std(), np.percentile(v,95), v.max(), obs, (v<obs).mean()*100))
