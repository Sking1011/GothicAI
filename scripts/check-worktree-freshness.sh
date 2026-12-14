#!/usr/bin/env bash
set -euo pipefail

# Verify (or fast-forward with --sync) that the current worktree is up to date with origin/main.
# Usage: scripts/check-worktree-freshness.sh [--sync] [--no-fetch]

SYNC=0
FETCH=1
for arg in "$@"; do
  case "$arg" in
    --sync) SYNC=1 ;;
    --no-fetch) FETCH=0 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

ROOT="$(git rev-parse --show-toplevel)"
if [[ "$FETCH" -eq 1 ]]; then
  git -C "$ROOT" fetch --quiet origin main || {
    echo "worktree-freshness: warning: failed to fetch origin/main (offline?)" >&2
    exit 0
  }
fi

BEHIND="$(git -C "$ROOT" rev-list --count HEAD..origin/main)"
AHEAD="$(git -C "$ROOT" rev-list --count origin/main..HEAD)"

if [[ "$BEHIND" -eq 0 ]]; then
  echo "worktree-freshness: OK (HEAD=$(git -C "$ROOT" rev-parse --short HEAD), ahead=$AHEAD, behind=0)"
  exit 0
fi

if [[ "$SYNC" -eq 1 && "$AHEAD" -eq 0 ]]; then
  if [[ -z "$(git -C "$ROOT" status --porcelain --untracked-files=no)" ]]; then
    git -C "$ROOT" merge --ff-only origin/main
    echo "worktree-freshness: fast-forwarded to $(git -C "$ROOT" rev-parse --short HEAD)"
    exit 0
  fi
fi

echo "worktree-freshness: STALE — HEAD is $BEHIND commits behind origin/main (ahead=$AHEAD)." >&2
echo "  Run: git fetch origin main && git rebase origin/main  (or git reset --hard origin/main if clean)" >&2
exit 1
