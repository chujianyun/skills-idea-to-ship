#!/usr/bin/env bash
# Flat installation. Preserve files owned by the user outside our source set.
set -euo pipefail
cd "$(dirname "$0")"
options=(-ac --exclude=.git --exclude=.DS_Store --exclude=__pycache__ --exclude='*.pyc')
case "${1:-}" in
  --dry-run) options+=(--dry-run --itemize-changes) ;;
  "") mkdir -p "$HOME/.agents/skills" ;;
  *) echo "Usage: bash sync-skills.sh [--dry-run]" >&2; exit 2 ;;
esac
for name in skill-challenger skill-evals skill-optimizer; do
  python3 -B skills/skill-optimizer/scripts/preflight_scan.py "skills/$name" --strict
done
for name in skill-challenger skill-evals skill-optimizer; do
  echo "skills/$name -> ~/.agents/skills/$name"
  rsync "${options[@]}" "skills/$name/" "$HOME/.agents/skills/$name/"
done
