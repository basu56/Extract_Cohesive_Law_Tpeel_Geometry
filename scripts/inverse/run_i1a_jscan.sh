#!/bin/bash -l
# run_i1a_jscan.sh <outdir> adaptive|replay -- 9 grid points of i1a_jscan.py (array 0-8), det_env, 1 thread.
#   sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=3G --time=06:00:00 --array=0-8 \
#       --job-name=i1a_js --output=<outdir>/slurm-%x-%a-%A.out scripts/inverse/run_i1a_jscan.sh <outdir> adaptive
#   (replay: submit with --dependency=afterok:<adaptive job> so the centre schedule exists)
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
DIR=${1:?outdir}; MODE=${2:?adaptive|replay}
T=/scratch/negishi/basu56/tslid_runs
i=${SLURM_ARRAY_TASK_ID:-0}
mkdir -p "$DIR"
cd "$REPO"
source scripts/fe/pin_threads.sh 1
source scripts/fe/det_env.sh
echo "$(date) repo $(git -C "$REPO" rev-parse --short HEAD) host $(hostname) point $i $MODE"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
$PIN $HOME/.local/bin/uv run --locked --extra fe python scripts/inverse/i1a_jscan.py run \
    results/inverse/I1_parametric/i1a_logs/as_s40_a7_prepeak_s1.json "$T/phase1b_alpha_sweep/as_s40_a7.inp" \
    "$T/phase1b_alpha_sweep/as_s40_a7" "$DIR" $i $MODE 2>&1 | grep -v Warn | tail -5
echo "$(date) done"
