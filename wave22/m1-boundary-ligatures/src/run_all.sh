#!/bin/sh
# Reproduce the M1 analysis. Inputs: shared read-only transcriptions + data/latin_pg218.txt.
set -e
cd "$(dirname "$0")/.."
python3 src/m1.py > data/run.log 2>&1
tail -n 40 data/run.log
