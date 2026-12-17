#!/bin/bash
# Run all corpus measurements after the MDE is registered.
set -e
cd "$(dirname "$0")/.."
python3 src/run_corpora.py --name ZL --format jsonl --input ../../wave1/b1-corpus/data/tokens_zl.jsonl --out data/results_ZL.json
python3 src/run_corpora.py --name IT --format jsonl --input ../../wave1/b1-corpus/data/tokens_it.jsonl --out data/results_IT.json
python3 src/run_corpora.py --name NAIBBE --format text --input data/naibbe_ciphertext.txt --out data/results_NAIBBE.json
python3 src/run_corpora.py --name TIMM --format text --input data/timm_selfcitation.txt --out data/results_TIMM.json
python3 src/run_corpora.py --name LATIN --format text --input data/latin_pg218.txt --out data/results_LATIN.json
