#!/bin/bash -l
# o1_jump_decomp.sh -- O1 option C (jump decomposition, load-face flux) and the test log.  Submit from the repo
# (worktree) root.  No FE solves except the coarse-deck unit test.
#   ROOT=/scratch/negishi/basu56/tslid_runs/o1
#   sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G --time=01:00:00 \
#       --array=0-21 --job-name=o1_jdec --output=$ROOT/jdec/slurm-%A_%a.out scripts/inverse/o1_jump_decomp.sh jdec
#     (tasks 0-20: the 21 laws in $ROOT/laws; task 21: the elastic deck in $ROOT/a1)
#   sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G --time=01:00:00 \
#       --job-name=o1_tests --output=$ROOT/jdec/tests-%j.out scripts/inverse/o1_jump_decomp.sh tests
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
ROOT=${ROOT:-/scratch/negishi/basu56/tslid_runs/o1}
LAWS=(sw_s21 sw_s25 sw_s30 sw_s35 sw_s40 sw_s45 sw_s50 sw_s55 sw_s58
      as_s21_am3 as_s21_am1p5 as_s21_a1p5 as_s21_a3 as_s21_a5 as_s21_a7
      as_s40_am3 as_s40_am1p5 as_s40_a1p5 as_s40_a3 as_s40_a5 as_s40_a7)
MODE=${1:?mode jdec|tests}
cd "$REPO" || exit 1
source scripts/fe/pin_threads.sh "${THREADS:-4}"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
UV="$HOME/.local/bin/uv run --locked --extra fe"
echo "$(date) repo $(git rev-parse --short HEAD)$(git diff --quiet HEAD -- src scripts tests || echo -dirty) host $(hostname) mode $MODE"
case $MODE in
  jdec)
    T=${SLURM_ARRAY_TASK_ID:?array task}
    if [ "$T" -lt 21 ]; then
      $PIN $UV python scripts/inverse/o1_jump_decomp.py "$ROOT/laws" "${LAWS[$T]}_o1"
    else
      $PIN $UV python scripts/inverse/o1_jump_decomp.py "$ROOT/a1" i0_cal_a018_o1
    fi
    ;;
  tests)
    $PIN $UV python -m pytest -q -rA tests
    ;;
  *) echo "unknown mode $MODE"; exit 2 ;;
esac
echo "$(date) exit $? done"
