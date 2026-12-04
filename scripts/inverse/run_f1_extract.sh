#!/bin/bash -l
# run_f1_extract.sh -- F1.0: extract the per-increment truth record of every production ABAQUS truth (23 ODBs of
# phase1a_sigc_sweep and phase1b_alpha_sweep) with f1_extract_truth_odb.py, then export data/abaqus_truth/.
# Read-only on the run directories.  ODB reading only (no ABAQUS analysis).
#   (Negishi repo root) sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=8G \
#       --time=04:00:00 --job-name=f1_x --output=/scratch/negishi/basu56/tslid_runs/f1/extract/slurm-%j.out \
#       scripts/inverse/run_f1_extract.sh /scratch/negishi/basu56/tslid_runs/f1/extract
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
OUT=${1:?outdir}
T=/scratch/negishi/basu56/tslid_runs
mkdir -p "$OUT"
echo "$(date) repo $(git -C "$REPO" rev-parse --short HEAD) host $(hostname)"
module load intel/19.1.3.304 abaqus/2026 >/dev/null 2>&1
for odb in "$T"/phase1a_sigc_sweep/sw_*.odb "$T"/phase1b_alpha_sweep/as_*.odb; do
  abaqus python "$REPO/scripts/inverse/f1_extract_truth_odb.py" "$odb" "$OUT" 2>&1 | tail -2 \
      || echo "extract failed: $odb"
done
ls "$OUT"/*_f1x.csv | wc -l
echo "$(date) done"
