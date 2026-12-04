#!/bin/bash -l
# run_f1_tests.sh -- V1: the CI set + the F1 tests on a compute node, and the system-python law tests.
#   (Negishi repo root) sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G \
#       --time=03:00:00 --job-name=f1_tests --output=<dir>/f1_tests-%j.out scripts/inverse/run_f1_tests.sh
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
cd "$REPO"
echo "$(date) repo $(git -C "$REPO" rev-parse --short HEAD) host $(hostname) status: $(git status --porcelain | wc -l) uncommitted"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
$HOME/.local/bin/uv run --locked --extra fe pytest tests -m "not slow" -q -p no:cacheprovider 2>&1 | grep -v Warn | tail -30
echo "--- f1_truth_checks (descriptive)"
$HOME/.local/bin/uv run --locked --extra fe python scripts/inverse/f1_truth_checks.py 2>&1 | grep -v Warn
echo "--- system python test_laws"
/usr/bin/python3 --version
/usr/bin/python3 -m unittest tests.test_laws 2>&1 | tail -4
echo "$(date) done"
