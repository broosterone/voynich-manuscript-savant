"""Extract label loci with figure qualifiers from ZL/IT and cross-check
against the published category-test locations (resultats.json).
Data assembly only: no test statistic is computed here."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from ivtff_ext import parse_ivtff, label_loci

SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
FIG = {'Lf','Ln','Ls','Lz','Lt','Lc'}

def load(path):
    pages = parse_ivtff(path)
    out = []
    for loc in label_loci(pages):
        q = 'L' + loc['qual'][0]
        if q in FIG:
            out.append(dict(page=loc['page'], num=loc['num'], prefix=loc['prefix'],
                            qual=q, tokens=loc['tokens'], text=loc['text']))
    return out

for name, fn in [('ZL','ZL3b-n.txt'), ('IT','IT2a-n.txt')]:
    labs = load(os.path.join(SHARED, fn))
    print(name, 'figure labels:', len(labs), 'tokens:', sum(len(l['tokens']) for l in labs))
    from collections import Counter
    print('  by qual:', dict(sorted(Counter(l['qual'] for l in labs).items())))
    print('  by page (top 12):', Counter(l['page'] for l in labs).most_common(12))
    print('  multi-word labels:', sum(1 for l in labs if len(l['tokens'])>1))
    print('  empty labels:', sum(1 for l in labs if not l['tokens']))

# cross-check ZL loci against the repo's 445 admissible locations
repo = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data',
        'research_2026-11-18-legendes-repetitions_categories_resultats.json')))
repo_loci = {(x['lieu'], x['mot'], x['attendu']) for x in repo['principal']['lieux']}
zl = load(os.path.join(SHARED, 'ZL3b-n.txt'))
zl_single = {(f"{l['page']}.{l['num']}", l['tokens'][0] if l['tokens'] else '', l['qual'])
             for l in zl if len(l['tokens']) == 1}
print('repo loci:', len(repo_loci), ' ZL single-word loci:', len(zl_single))
print('repo loci found in ZL single-word:', len(repo_loci & zl_single))
print('repo loci missing:', sorted(repo_loci - zl_single)[:10])
