#!/usr/bin/env bash
# Q2 issue triage - data fetch (read-only, unauthenticated GitHub API).
# Run from wave9/q2-issues/: bash src/fetch.sh
set -euo pipefail
cd "$(dirname "$0")/../data"
REPO=https://api.github.com/repos/alxbouchard/voynich-research

curl -sS -m 30 "$REPO/issues?state=open&per_page=100" -o issues_open.json
curl -sS -m 30 "$REPO/issues?state=all&per_page=100" -o issues_all.json
curl -sS -m 40 "$REPO/git/trees/main?recursive=1" -o tree_main.json

for n in 1 2 3 4 5 6 7 8 9; do
  curl -sS -m 30 "$REPO/pulls/$n" -o "pr_$n.json"
done
for n in 1 2 3 4 5 6 7 8; do
  curl -sS -m 30 "$REPO/issues/$n/comments?per_page=100" -o "pr_${n}_comments.json"
  curl -sS -m 30 "$REPO/pulls/$n/reviews?per_page=100" -o "pr_${n}_reviews.json"
  jq -r ".[] | select(.number==$n) | .body" issues_all.json > "pr_${n}_body.md"
done
jq -r '.[] | select(.number==9) | .body' issues_all.json > pr_9_body.md

# Repo docs read for context (raw, not API-limited)
RAW=https://raw.githubusercontent.com/alxbouchard/voynich-research/main
for f in README.md docs/PISTES.md docs/BILAN.md docs/VEILLE_2026-12.md docs/PHASES.md; do
  curl -sS -m 30 "$RAW/$f" -o "repo_$(echo "$f" | tr '/' '_')"
done
echo "fetched: $(ls | wc -l) files"
