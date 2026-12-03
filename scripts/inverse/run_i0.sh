#!/bin/bash -l
# run_i0.sh -- I0 energy-balance baseline (D33) on Negishi.  Submit from the repo (worktree) root.
#   ROOT=/scratch/negishi/basu56/tslid_runs/i0
#   uv run --locked --extra fe python scripts/inverse/i0_calibrate.py build $ROOT/cal   # login node, light
#   sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=2 --mem=16G --time=01:00:00 \
#       --array=0-24 --job-name=i0_cal --output=$ROOT/cal/slurm-%A_%a.out scripts/inverse/run_i0.sh cal
#   sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=2 --mem=16G --time=00:30:00 \
#       --job-name=i0_apply --output=$ROOT/slurm-apply-%j.out scripts/inverse/run_i0.sh apply
# cal:   one elastic calibration deck per array task (a0 = 18 + 2 * task), tslid.fe, 1 thread.
# apply: fit (i0_calibrate.py fit) + energy balance on the 23 ABAQUS and 23 tslid records (i0_apply.py).
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
ROOT=${ROOT:-/scratch/negishi/basu56/tslid_runs/i0}
RES=$REPO/results/inverse/I0_energy_balance
MODE=${1:?mode cal|apply}
cd "$REPO" || exit 1
source scripts/fe/pin_threads.sh 1
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
UV="$HOME/.local/bin/uv run --locked --extra fe"
echo "$(date) repo $(git rev-parse --short HEAD)$(git diff --quiet HEAD -- src scripts || echo -dirty) host $(hostname) mode $MODE"
case $MODE in
  cal)
    A=$(printf '%03d' $((18 + 2 * ${SLURM_ARRAY_TASK_ID:?array task})))
    $PIN $UV python scripts/inverse/i0_calibrate.py solve "$ROOT/cal/i0_cal_a$A.inp" "$ROOT/cal"
    ;;
  apply)
    $UV python scripts/inverse/i0_calibrate.py fit "$ROOT/cal" "$RES"
    $UV python scripts/inverse/i0_apply.py "$RES" --out "$ROOT/apply"
    ;;
  *) echo "unknown mode $MODE"; exit 2 ;;
esac
echo "$(date) done"
