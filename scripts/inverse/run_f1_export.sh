#!/bin/bash -l
# run_f1_export.sh -- F1.0: (re-)export data/abaqus_truth from the extraction outputs, then the test suite
# (run_f1_tests.sh).  Writes into the repo working tree; the caller inspects `git diff data/` and commits.
#   (Negishi repo root) sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G \
#       --time=03:00:00 --job-name=f1_exp --output=<dir>/f1_export-%j.out \
#       scripts/inverse/run_f1_export.sh <extraction dir> <extract commit> <extract SLURM job>
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
X=${1:?extraction dir}
XC=${2:?extract commit}
XJ=${3:?extract job}
cd "$REPO"
echo "$(date) repo $(git rev-parse --short HEAD) host $(hostname) export from $X ($XC, job $XJ)"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
$HOME/.local/bin/uv run --locked --extra fe python scripts/inverse/f1_export_truth.py "$X" \
    --extract-commit "$XC" --extract-job "$XJ" 2>&1 | grep -v Warn || { echo "export failed"; exit 1; }
git status --porcelain data/
git diff --stat data/ | tail -2
echo "history.csv changed: $(git diff --name-only data/ | grep -c history.csv)"
bash scripts/inverse/run_f1_tests.sh
