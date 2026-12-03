#!/usr/bin/env bash
# negishi_start.sh <job> <request-file> [--resume]
# Example: tools/sync/negishi_start.sh i0 docs/requests/I0_ENERGY_BALANCE_BASELINE.md
# Pulls the latest main from GitHub, creates (or reuses) the job's worktree and branch, and starts
# Claude Code on the request with /run-task. Run it from a login node inside tmux or screen;
# heavy work is submitted by Claude Code with sbatch, never run on the login node.
set -euo pipefail
JOB=${1:?job name, e.g. i0}; REQ=${2:?request file under docs/requests/}
REPO=${TSLID_REPO:-/scratch/negishi/basu56/Extract_Cohesive_Law_Tpeel_Geometry}
WT=$(dirname "$REPO")/tslid-$JOB
BRANCH=$JOB

cd "$REPO"
if [ -n "$(git status --porcelain)" ]; then
  echo "Main clone $REPO has uncommitted changes; resolve them first." >&2; exit 1
fi
if ! git fetch -q origin; then
  echo "git fetch origin failed (GitHub unreachable or deploy key ~/.ssh/github_tslid not accepted); stopping." >&2; exit 1
fi
git checkout -q main && git merge -q --ff-only origin/main
[ -f "$REQ" ] || { echo "Request $REQ not on main; push it from the local clone first." >&2; exit 1; }

if [ ! -d "$WT" ]; then
  if git ls-remote --exit-code --heads origin "$BRANCH" >/dev/null; then
    git worktree add "$WT" -b "$BRANCH" --track "origin/$BRANCH"     # resume a pushed branch
  else
    git worktree add "$WT" -b "$BRANCH" origin/main                  # new job
  fi
fi
cd "$WT"
git pull -q --ff-only origin "$BRANCH" 2>/dev/null || true
git merge -q --ff-only origin/main 2>/dev/null || echo "Note: $BRANCH has diverged from main; run-task rebases at merge."
echo "Worktree $WT on branch $BRANCH at $(git rev-parse --short HEAD)"
exec claude "/run-task $REQ"
