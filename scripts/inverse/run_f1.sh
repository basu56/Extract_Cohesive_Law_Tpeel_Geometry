#!/bin/bash -l
# run_f1.sh -- F1.1 profile: 4 truths x 2 continuation chains (up, down) = tasks 0..7.  One pinned thread per task,
# deterministic environment (det_env.sh).  Each chain resumes from its per-point JSON files (timeout-safe).
#   (Negishi repo root) sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=4G \
#       --time=48:00:00 --array=0-7 --job-name=f1_prof --output=<dir>/slurm-%a-%A.out scripts/inverse/run_f1.sh <dir>
# Task mode "members" (second argument): diagnostic tslid.fe run of one member deck per task, see run_f1_members.sh.
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
DIR=${1:?rundir}
TRUTHS=(sw_s40 as_s21_am3 sw_s21 as_s40_a7)
CHAINS=(up down)
i=${SLURM_ARRAY_TASK_ID:-0}
t=${TRUTHS[$((i / 2))]}; c=${CHAINS[$((i % 2))]}
mkdir -p "$DIR"
cd "$REPO"
source scripts/fe/pin_threads.sh 1
source scripts/fe/det_env.sh
echo "$(date) repo $(git -C "$REPO" rev-parse --short HEAD) host $(hostname) task $i truth $t chain $c"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
$PIN $HOME/.local/bin/uv run --locked --extra fe python scripts/inverse/f1_profile.py run --truth "$t" --chain "$c" \
    --out "$DIR" 2>&1 | grep -v Warn
echo "$(date) done"
