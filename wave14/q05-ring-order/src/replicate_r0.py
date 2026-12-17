"""Replicate S159 ring orientation with R0 on the 41 rings."""
import json
from pathlib import Path

from corpus_q05 import EDITIONS, check_inputs, corpus, extremities
from rules_q05 import Reader, prepare_raw, sign
from scope_q05 import scope

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


if __name__ == '__main__':
    check_inputs()
    readings = {e: corpus(e, 'ring') for e in EDITIONS}
    selected, _ = scope(readings)
    ref = json.load((ROOT / 'data/codex-src/resultats/ring159.json').open())['variants']
    out = {}
    for edition in EDITIONS:
        for split in (False, True):
            key = edition + ('_split' if split else '_joined')
            prep = prepare_raw(edition, split)
            reader = Reader([[extremities(x) for x in line] for line in prep['train']])
            verdicts = []
            for locus in selected:
                raw = readings[edition][locus].fields(split)
                bits = reader.score(raw)
                verdicts.append(dict(locus=locus, verdict=sign(bits), bits=round(bits, 8)))
            wins = sum(v['verdict'] == 1 for v in verdicts)
            ties = sum(v['verdict'] == 0 for v in verdicts)
            out[key] = dict(wins=wins, ties=ties, n=len(verdicts),
                            reference_wins=ref[key]['wins'],
                            reference_ties=ref[key]['ties'],
                            match=wins == ref[key]['wins'] and ties == ref[key]['ties'])
            print(key, out[key])
    json.dump(out, (ROOT / 'data/derived/replication_r0.json').open('w'), indent=1)
