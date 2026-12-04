#!/bin/bash -l
# o1_odb_extract.sh -- O1 Part A3: measurable notch-tip quantities from the existing ABAQUS ODBs (no new
# ABAQUS runs; ODB reading only).  Array 0-20 over the 21 unique laws (same order as o1_run.sh LAWS).
#   sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=8G --time=00:30:00 \
#       --array=0-20 --job-name=o1_abq --output=/scratch/negishi/basu56/tslid_runs/o1/abq/slurm-%A_%a.out \
#       scripts/inverse/o1_odb_extract.sh
set -u
REPO=${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}
OUT=${OUT:-/scratch/negishi/basu56/tslid_runs/o1/abq}
R=/scratch/negishi/basu56/tslid_runs
ODBS=(phase1a_sigc_sweep/sw_s21 phase1a_sigc_sweep/sw_s25 phase1a_sigc_sweep/sw_s30 phase1a_sigc_sweep/sw_s35
      phase1a_sigc_sweep/sw_s40 phase1a_sigc_sweep/sw_s45 phase1a_sigc_sweep/sw_s50 phase1a_sigc_sweep/sw_s55
      phase1a_sigc_sweep/sw_s58
      phase1b_alpha_sweep/as_s21_am3 phase1b_alpha_sweep/as_s21_am1p5 phase1b_alpha_sweep/as_s21_a1p5
      phase1b_alpha_sweep/as_s21_a3 phase1b_alpha_sweep/as_s21_a5 phase1b_alpha_sweep/as_s21_a7
      phase1b_alpha_sweep/as_s40_am3 phase1b_alpha_sweep/as_s40_am1p5 phase1b_alpha_sweep/as_s40_a1p5
      phase1b_alpha_sweep/as_s40_a3 phase1b_alpha_sweep/as_s40_a5 phase1b_alpha_sweep/as_s40_a7)
O=${ODBS[${SLURM_ARRAY_TASK_ID:?array task}]}
J=$(basename "$O")
module load intel/19.1.3.304 abaqus/2026
cd "$OUT" || exit 1
echo "$(date) repo $(cd "$REPO" && git rev-parse --short HEAD) host $(hostname) odb $O"
abaqus python "$REPO/scripts/inverse/o1_odb_extract.py" "$R/$O.odb" "$OUT/${J}_abq.csv"
echo "$(date) exit $?"
