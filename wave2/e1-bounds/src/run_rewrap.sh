#!/bin/bash
# Post-hoc line-length-matched sensitivity (documented in REPORT.md section 4).
set -e
cd "$(dirname "$0")/.."
python3 src/run_corpora.py --name ZL --format jsonl --input ../../wave1/b1-corpus/data/tokens_zl.jsonl --rewrap-lengths data/zl_line_lengths.txt --n-boot 200 --n-perm-boot 5 --out data/rewrap_ZL.json
python3 src/run_corpora.py --name IT --format jsonl --input ../../wave1/b1-corpus/data/tokens_it.jsonl --rewrap-lengths data/zl_line_lengths.txt --n-boot 200 --n-perm-boot 5 --out data/rewrap_IT.json
python3 src/run_corpora.py --name NAIBBE --format text --input data/naibbe_ciphertext.txt --rewrap-lengths data/zl_line_lengths.txt --n-boot 200 --n-perm-boot 5 --out data/rewrap_NAIBBE.json
python3 src/run_corpora.py --name TIMM --format text --input data/timm_selfcitation.txt --rewrap-lengths data/zl_line_lengths.txt --n-boot 200 --n-perm-boot 5 --out data/rewrap_TIMM.json
python3 src/run_corpora.py --name LATIN --format text --input data/latin_pg218.txt --rewrap-lengths data/zl_line_lengths.txt --n-boot 200 --n-perm-boot 5 --out data/rewrap_LATIN.json
