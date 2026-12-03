#!/bin/bash -l
# run_i1a_energy.sh -- G3/G4 at the I1a identified laws: run the 8 theta_hat decks (i1a_energy.py build) with
# tslid.fe, D24 defaults, energy writer on.  One pinned thread per task, deterministic environment.
#   (Negishi repo root) sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=4G \
#       --time=02:00:00 --array=0-7 --job-name=i1a_en --output=<dir>/slurm-%a-%A.out \
#       scripts/inverse/run_i1a_energy.sh <dir>
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
DIR=${1:?dir with the *_hat.inp decks}
JOBS=(sw_s40_prepeak_hat sw_s40_full_hat as_s40_a7_prepeak_hat as_s40_a7_full_hat sw_s21_prepeak_hat sw_s21_full_hat
      as_s21_am3_prepeak_hat as_s21_am3_full_hat)
i=${SLURM_ARRAY_TASK_ID:-0}
J=${JOBS[$i]}
cd "$REPO"
source scripts/fe/pin_threads.sh 1
source scripts/fe/det_env.sh
echo "$(date) repo $(git -C "$REPO" rev-parse --short HEAD) host $(hostname) task $i $J"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
$PIN $HOME/.local/bin/uv run --locked --extra fe python scripts/fe/s3_run_tpeel.py "$DIR/$J.inp" "$DIR" --tag default \
    --summary-every 100 2>&1 | grep -v Warn | tail -20
echo "$(date) done"
