#!/usr/bin/env bash
set -euo pipefail

# Create a new git worktree strictly from the latest origin/main.
# Usage: scripts/new-worktree.sh <path> <branch>

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <worktree-path> <branch-name>" >&2
  exit 2
fi

DEST="$1"
BRANCH="$2"
ROOT="$(git rev-parse --show-toplevel)"

git -C "$ROOT" fetch origin main

# Best-effort fast-forward of the main checkout if it is on 'main' and clean.
WT_LIST="$(git -C "$ROOT" worktree list --porcelain 2>/dev/null || true)"
MAIN_WORKTREE="$(printf '%s\n' "$WT_LIST" | awk '
  /^worktree / { wt = substr($0, 10) }
  /^branch refs\/heads\/main$/ { if (!found) { print wt; found = 1 } }
')"
if [[ -n "$MAIN_WORKTREE" && -d "$MAIN_WORKTREE" ]]; then
  if [[ -z "$(git -C "$MAIN_WORKTREE" status --porcelain --untracked-files=no 2>/dev/null || true)" ]]; then
    git -C "$MAIN_WORKTREE" merge --ff-only --quiet origin/main 2>/dev/null || true
  fi
fi

if git -C "$ROOT" show-ref --verify --quiet "refs/heads/$BRANCH"; then
  if ! git -C "$ROOT" merge-base --is-ancestor origin/main "refs/heads/$BRANCH"; then
    BEHIND="$(git -C "$ROOT" rev-list --count "refs/heads/$BRANCH..origin/main")"
    echo "ERROR: local branch '$BRANCH' is $BEHIND commit(s) behind origin/main." >&2
    echo "Refusing to create a stale worktree. Rebase/update '$BRANCH' onto origin/main or choose a new branch name." >&2
    exit 1
  fi
  exec git -C "$ROOT" worktree add "$DEST" "$BRANCH"
fi

exec git -C "$ROOT" worktree add -b "$BRANCH" "$DEST" origin/main
