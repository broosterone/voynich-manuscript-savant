#!/bin/sh
# Fetch the alxbouchard/voynich-research documents used by the Q1 inventory.
# Run from wave9/q1-open-questions/. Read-only network access.
set -eu
REPO=https://api.github.com/repos/alxbouchard/voynich-research
RAW=https://raw.githubusercontent.com/alxbouchard/voynich-research/main
mkdir -p data/docs data/repo
curl -sS "$REPO/git/trees/main?recursive=1" -o data/tree-fresh.json
jq -r '.tree[] | select(.type=="blob") | .path' data/tree-fresh.json \
  | grep -E 'RAPPORT\\.md$|(^|/)(SUITE|DECISIONS|DECISION|BILAN|BILAN_FINAL|QUESTIONS|REPRISE)\\.md$|^docs/(PISTES|BILAN)\\.md$' \
  | sort -u > data/filelist.txt
while IFS= read -r f; do
  mkdir -p "data/repo/$(dirname "$f")"
  curl -sS --retry 3 "$RAW/$f" -o "data/repo/$f"
done < data/filelist.txt
for f in PISTES BILAN DECOUVERTES; do
  curl -sS "$RAW/docs/$f.md" -o "data/docs/$f.md" 2>/dev/null || curl -sS "$RAW/$f.md" -o "data/docs/$f.md"
done
