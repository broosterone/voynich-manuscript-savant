#!/bin/bash
# Commit and push the project. Usage: scripts/push.sh [commit message]
set -e
NEW=/home/one/.openclaw/credentials/github/agents/0d6e4079e36703ebd37c00722f5891d28b0e2811dc114b129215123adcce3605/ghp_4cbd9e4708d4cb07db897383da1d2bce
if [ -d "$NEW" ]; then export GH_CONFIG_DIR="$NEW"; fi
unset GH_TOKEN GITHUB_TOKEN GITHUB_ENTERPRISE_TOKEN
cd /home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16
git add -A
if ! git diff --cached --quiet; then
  git commit -m "${1:-progress: $(date -Iseconds)}"
fi
git -c credential.helper= -c credential.helper='!gh auth git-credential' push origin main
