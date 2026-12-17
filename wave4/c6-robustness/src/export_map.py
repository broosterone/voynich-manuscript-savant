"""Export the learned v101 -> EVA table as CSV plus validation numbers."""
import csv, json, os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
import c6lib as L
import learn_v101_map as LV

def main():
    corpora, gcalpha = LV.load_clean()
    pairs = LV.token_pairs(corpora['ZL'], corpora['GC'], 3)
    table = LV.learn(pairs)
    json.dump(table, open(os.path.join(L.DATA, 'v101_map_raw.json'), 'w'), indent=1)
    with open(os.path.join(L.DATA, 'v101_equivalence_table.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['v101_char', 'eva_equivalent', 'support', 'aligned', 'frac_dominant', 'runners', 'status'])
        for g in sorted(table, key=lambda x: -table[x]['aligned']):
            t = table[g]
            status = 'confident' if t['frac'] >= 0.9 and t['aligned'] >= 20 else ('ambiguous' if t['aligned'] >= 20 else 'rare')
            w.writerow([g, t['eva'], t['support'], t['aligned'], t['frac'],
                        '; '.join(f'{s}:{v}' for s, v in t['runners']), status])
    val = {}
    def dice(a, b):
        if not a and not b: return 1.0
        if not a or not b: return 0.0
        common = sum((collections.Counter(a) & collections.Counter(b)).values())
        return 2 * common / (len(a) + len(b))
    def compare(src, ref):
        shared = [k for k in src if k in ref and src[k] and ref[k]]
        exact = sum(1 for k in shared if [LV.convert(t, table) for t in src[k]] == ref[k]) if src is corpora['GC'] else sum(1 for k in shared if src[k] == ref[k])
        ds = [dice(LV.convert(t, table) if src is corpora['GC'] else t, z) for k in shared for t, z in zip(src[k], ref[k]) if z]
        return {'shared_loci': len(shared), 'exact_token_list': exact, 'exact_rate': round(exact / len(shared), 4), 'mean_token_dice': round(sum(ds) / len(ds), 4)}
    val['ZL_vs_IT_baseline'] = compare(corpora['ZL'], corpora['IT'])
    val['GCmapped_vs_ZL'] = compare(corpora['GC'], corpora['ZL'])
    val['GCmapped_vs_IT'] = compare(corpora['GC'], corpora['IT'])
    val['n_mapping_entries'] = len(table)
    val['n_pairs_used'] = len(pairs)
    json.dump(val, open(os.path.join(L.DATA, 'v101_map_validation.json'), 'w'), indent=1)
    print(json.dumps(val, indent=1))

if __name__ == '__main__':
    main()
