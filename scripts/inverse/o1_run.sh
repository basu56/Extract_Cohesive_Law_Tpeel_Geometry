#!/bin/bash -l
# o1_run.sh -- O1 Part A (D34) tslid.fe runs with notch-tip J outputs.  Submit from the repo (worktree) root.
#   ROOT=/scratch/negishi/basu56/tslid_runs/o1
#   one deck:
#   sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G --time=02:00:00 \
#       --job-name=o1_run --output=$ROOT/<sub>/slurm-%j.out scripts/inverse/o1_run.sh one <deck.inp> $ROOT/<sub> [--levels N]
#   the 21 laws of S4a (array 0-20, decks from tslid_runs/solver_S4a):
#   sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G --time=02:00:00 \
#       --array=0-20 --job-name=o1_laws --output=$ROOT/laws/slurm-%A_%a.out scripts/inverse/o1_run.sh laws
# 4 threads, pinned, as the S4a runs (run_s3c_prod.sh THREADS=4).
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
ROOT=${ROOT:-/scratch/negishi/basu56/tslid_runs/o1}
S4A=/scratch/negishi/basu56/tslid_runs/solver_S4a
LAWS=(sw_s21 sw_s25 sw_s30 sw_s35 sw_s40 sw_s45 sw_s50 sw_s55 sw_s58
      as_s21_am3 as_s21_am1p5 as_s21_a1p5 as_s21_a3 as_s21_a5 as_s21_a7
      as_s40_am3 as_s40_am1p5 as_s40_a1p5 as_s40_a3 as_s40_a5 as_s40_a7)
MODE=${1:?mode one|laws}
cd "$REPO" || exit 1
source scripts/fe/pin_threads.sh "${THREADS:-4}"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
UV="$HOME/.local/bin/uv run --locked --extra fe"
echo "$(date) repo $(git rev-parse --short HEAD)$(git diff --quiet HEAD -- src scripts || echo -dirty) host $(hostname) mode $MODE"
case $MODE in
  one)
    DECK=${2:?deck}; OUT=${3:?outdir}; shift 3
    $PIN $UV python scripts/inverse/o1_run.py "$DECK" "$OUT" "$@"
    ;;
  laws)
    J=${LAWS[${SLURM_ARRAY_TASK_ID:?array task}]}
    $PIN $UV python scripts/inverse/o1_run.py "$S4A/$J.inp" "$ROOT/laws"
    ;;
  *) echo "unknown mode $MODE"; exit 2 ;;
esac
echo "$(date) done"
