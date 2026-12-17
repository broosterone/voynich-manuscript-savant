"""Q50: exhaustive inventory of okchdy occurrences in ZL and IT.

Read-only inputs from the shared corpus. Outputs data/okchdy_occurrences.csv
and data/okchdy_summary.json.
"""
import csv, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ivtff import parse

CORPUS = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
OUT = Path(__file__).resolve().parents[1] / 'data'
TARGET = 'okchdy'


def scan(path, tag):
    rows = []
    for loc in parse(path):
        for i, tok in enumerate(loc['tokens']):
            if TARGET in tok:
                rows.append({
                    'transcription': tag,
                    'locus': loc['locus'],
                    'type': loc['type'],
                    'qual': loc['qual'],
                    'section': loc['section'],
                    'token_index': i,
                    'token': tok,
                    'exact': tok == TARGET,
                    'n_tokens': len(loc['tokens']),
                    'locus_text': ' '.join(loc['tokens']),
                })
    return rows


def main():
    zl = scan(CORPUS / 'ZL3b-n.txt', 'ZL')
    it = scan(CORPUS / 'IT2a-n.txt', 'IT')
    rows = zl + it
    OUT.mkdir(exist_ok=True)
    with open(OUT / 'okchdy_occurrences.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    def counts(rs):
        exact = [r for r in rs if r['exact']]
        exact_label = [r for r in exact if r['type'] == 'L']
        return {
            'containing_tokens': len(rs),
            'exact': len(exact),
            'exact_label': len(exact_label),
            'exact_label_loci': sorted({r['locus'] for r in exact_label}),
            'exact_by_section': {s: sum(1 for r in exact if r['section'] == s)
                                 for s in sorted({r['section'] for r in exact})},
        }

    # ZL/IT concordance at the same locus for exact whole-word hits
    zl_exact = {r['locus']: r for r in zl if r['exact']}
    it_exact = {r['locus']: r for r in it if r['exact']}
    common = sorted(set(zl_exact) & set(it_exact))
    zl_only = sorted(set(zl_exact) - set(it_exact))
    it_only = sorted(set(it_exact) - set(zl_exact))

    summary = {
        'ZL': counts(zl),
        'IT': counts(it),
        'exact_common_loci': common,
        'exact_zl_only': zl_only,
        'exact_it_only': it_only,
        'label_exact_loci_by_transcription': {
            'ZL': sorted({r['locus'] for r in zl if r['exact'] and r['type'] == 'L'}),
            'IT': sorted({r['locus'] for r in it if r['exact'] and r['type'] == 'L'}),
        },
        'near_variants': sorted({r['token'] for r in rows if not r['exact'] and 'okchd' in r['token']}),
    }
    with open(OUT / 'okchdy_summary.json', 'w') as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
