#!/bin/bash -l
# run_f1_members.sh -- F1.1/F1.4 diagnostic tslid.fe run of one profile member per array task (no sensitivities).
# The member list is a text file, one finished profile point JSON per line (written by the caller, e.g.
#   ls <profile>/*_s*.json | grep -v recheck > <outdir>/members.txt ; the line order fixes the task index).
# Task i: f1_member.py deck <line i+1> <outdir>  ->  s3_run_tpeel.py <deck> <outdir> (D24 defaults, tag "default",
# energy/ABAQUS-like outputs on).  Afterwards (login node, light): python scripts/inverse/f1_member.py check <outdir>.
#   (Negishi repo root) sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=4G \
#       --time=04:00:00 --array=0-<n-1> --job-name=f1_mem --output=<outdir>/slurm-%a-%A.out \
#       scripts/inverse/run_f1_members.sh <outdir>/members.txt <outdir>
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
LIST=${1:?members.txt}
DIR=${2:?outdir}
i=${SLURM_ARRAY_TASK_ID:-0}
P=$(sed -n "$((i + 1))p" "$LIST")
[ -n "$P" ] || { echo "no line $((i + 1)) in $LIST"; exit 1; }
mkdir -p "$DIR"
cd "$REPO"
source scripts/fe/pin_threads.sh 1
source scripts/fe/det_env.sh
echo "$(date) repo $(git -C "$REPO" rev-parse --short HEAD) host $(hostname) task $i point $P"
export UV_CACHE_DIR=/scratch/negishi/basu56/.uv-cache UV_PYTHON_INSTALL_DIR=/scratch/negishi/basu56/.uv-python
DECK=$($HOME/.local/bin/uv run --locked --extra fe python scripts/inverse/f1_member.py deck "$P" "$DIR" 2>&1 \
       | grep -v Warn | tail -1)
[ -f "$DECK" ] || { echo "deck not written: $DECK"; exit 1; }
$PIN $HOME/.local/bin/uv run --locked --extra fe python scripts/fe/s3_run_tpeel.py "$DECK" "$DIR" 2>&1 | grep -v Warn | tail -20
echo "$(date) done"
