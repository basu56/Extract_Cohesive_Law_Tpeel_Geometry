#!/bin/bash -l
# run_i1a_rerun.sh -- D37 rerun of LHS starts s1 and s3 for the 4 I1a cases x 2 windows (16 tasks) with the new
# E2 handling (admissible starts, backtracking) and stopping (30 accepted steps, 60 evaluations).
# THREADS (env, default 1): with THREADS > 1 the deterministic environment is not loaded (det_env.sh forces
# MKL to 1 thread); used for the 2026-12-03 submission (4 threads, 23:40 h) to finish before the Dec 4 outage.
# Not compared bitwise with anything, so det_env is not required.
#   (Negishi repo root) sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=6G \
#       --export=ALL,THREADS=4 --time=23:40:00 --array=0-15 --job-name=i1a_rr --output=<rundir>/slurm-%a-%A.out \
#       scripts/inverse/run_i1a_rerun.sh <rundir>
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
DIR=${1:?rundir}
T=/scratch/negishi/basu56/tslid_runs
CASES=(phase1a_sigc_sweep/sw_s40 phase1b_alpha_sweep/as_s40_a7 phase1a_sigc_sweep/sw_s21 phase1b_alpha_sweep/as_s21_am3)
WINS=(prepeak full)
STARTS=(1 3)
i=${SLURM_ARRAY_TASK_ID:-0}
c=${CASES[$((i / 4))]}; w=${WINS[$(((i / 2) % 2))]}; k=${STARTS[$((i % 2))]}
mkdir -p "$DIR"
cd "$REPO"
TH=${THREADS:-1}
source scripts/fe/pin_threads.sh $TH
[ "$TH" -eq 1 ] && source scripts/fe/det_env.sh
echo "$(date) repo $(git -C "$REPO" rev-parse --short HEAD) host $(hostname) task $i $c $w s$k threads $TH"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
$PIN $HOME/.local/bin/uv run --locked --extra fe python scripts/inverse/i1a_invert.py --deck "$T/$c.inp" \
    --ref "$T/$c" --out "$DIR" --window $w --start $k --e2 backtrack --max-accepted 30 --max-eval 60 2>&1 \
    | grep -v Warn | tail -25
echo "$(date) done"
