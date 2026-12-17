"""Q60 descriptives: label inventory, page x kind structure, length and fin-r tables."""
import csv
import json
from collections import Counter, defaultdict

from q60lib import KIND_LIST, by_page, load_occurrences, mixed_pages

ROOT = '/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave21/q60'
INPUT = ROOT + '/data/input_label_occurrences.csv'


def main():
    out = {}
    inv_rows = []
    for tr in ['ZL', 'IT']:
        occ = load_occurrences(INPUT, tr)
        d = by_page(occ)
        mix = mixed_pages(occ)
        kinds = defaultdict(list)
        for o in occ:
            kinds[o['kind']].append(o)
        out[tr] = dict(
            total_occurrences=len(occ),
            pages=len(d),
            mixed_pages=len(mix),
            by_kind={k: dict(n=len(v), pages=len({o['page'] for o in v}),
                             multi_char=sum(1 for o in v if len(o['token']) > 1),
                             mean_len=round(sum(len(o['token']) for o in v) / max(1, len(v)), 2),
                             unique=len({o['token'] for o in v}))
                      for k, v in kinds.items()},
            mixed_by_contrast={
                'container_fragment': sum(1 for p, xs in mix.items()
                                         if {'container', 'fragment'} <= {x['kind'] for x in xs}),
                'nymph_tube': sum(1 for p, xs in mix.items()
                                  if {'nymph', 'tube'} <= {x['kind'] for x in xs}),
            })
        # page x kind rows (mixed pages only, for the design)
        for p in sorted(mix):
            c = Counter(x['kind'] for x in mix[p])
            for k in KIND_LIST:
                if c.get(k):
                    inv_rows.append(dict(transcription=tr, page=p, kind=k, tokens=c[k]))
        # fin-r descriptives (first and last token of each label; tokens are already words)
        for k in KIND_LIST:
            xs = kinds[k]
            n = len(xs)
            first_r = sum(1 for o in xs if o['token'].endswith('r'))
            out[tr].setdefault('fin_r', {})[k] = dict(
                n=n, final_r=first_r, rate=round(first_r / n, 3) if n else None)
    with open(ROOT + '/data/structure_inventory.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['transcription', 'page', 'kind', 'tokens'])
        w.writeheader()
        w.writerows(inv_rows)
    with open(ROOT + '/data/descriptives.json', 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
