#!/bin/bash -l
# run_f1_v1_iterate.sh -- F1.0 V1 (D41 clause): one I1a inversion iterate bit-identical before / after the
# phi_max edit.  Runs i1a_invert.py on the I1a case as_s40_a7, prepeak window, Latin-hypercube start 1, D37 E2
# backtracking (default; calls Bounds.admissible, i.e. the edited phi_e <= phi_max test), 3 forward evaluations,
# det_env, one pinned thread, from the code tree <code> (task 0: pre-edit main 6584f9c, task 1: branch f1).
# Compare afterwards with scripts/inverse/f1_compare_iterates.py.
#   (Negishi repo root) sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=4G \
#       --time=03:00:00 --array=0-1 --job-name=f1_v1it --output=<outdir>/slurm-%a-%A.out \
#       scripts/inverse/run_f1_v1_iterate.sh <pre-edit commit> <outdir>
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
OLDC=${1:?pre-edit commit}
OUT=${2:?outdir}
T=/scratch/negishi/basu56/tslid_runs
c=phase1b_alpha_sweep/as_s40_a7
i=${SLURM_ARRAY_TASK_ID:-0}
if [ "$i" -eq 0 ]; then
  CODE=$OUT/code_$OLDC; TAG=pre_edit
  mkdir -p "$CODE"
  git -C "$REPO" archive "$OLDC" | tar -x -C "$CODE" && echo "$OLDC" > "$CODE/COMMIT" || { echo "archive failed"; exit 1; }
else
  CODE=$REPO; TAG=f1
fi
mkdir -p "$OUT/$TAG"
cd "$REPO"
source scripts/fe/pin_threads.sh 1
source scripts/fe/det_env.sh
cd "$CODE"
echo "$(date) repo $(git -C "$REPO" rev-parse --short HEAD) code $CODE ($(cat "$CODE/COMMIT" 2>/dev/null || git -C "$CODE" rev-parse --short HEAD)) host $(hostname) task $i"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
$PIN $HOME/.local/bin/uv run --locked --extra fe python scripts/inverse/i1a_invert.py --deck "$T/$c.inp" \
    --ref "$T/$c" --out "$OUT/$TAG" --window prepeak --start 1 --e2 backtrack --max-eval 3 2>&1 | grep -v Warn | tail -25
echo "$(date) done"
