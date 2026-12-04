# F1 — the admissible family of fracture constitutive laws (results)

Request: `docs/requests/F1_ADMISSIBLE_FAMILY.md` (D38 strategy; D39 reserved). Plan: `PLAN.md`.
Labels: [D] demonstrated, [H] hypothesis, [I] interpretation. Tolerances τ are model-accuracy levels
(assumed, ASSUMPTIONS C6), not noise statistics.

## F1.0 — ABAQUS truth records in the repository

**Built.** `scripts/inverse/f1_extract_truth_odb.py` (abaqus python, ODB read-only), `run_f1_extract.sh`,
`scripts/inverse/f1_export_truth.py`, `src/tslid/inverse/truth_store.py`, `tests/inverse/test_f1_truth_store.py`,
`data/abaqus_truth/` (23 records + README), `docs/DATA_POLICY.md` (Depot optional, user decision 2026-12-03).

**Runs.** SLURM 47068645 (extraction of 23 ODBs, 5 min, 1 core; output
`/scratch/negishi/basu56/tslid_runs/f1/extract2/`). **Failed run, reported:** SLURM 47068603 (first submission)
wrote every CSV but failed on every JSON (`float32` not JSON-serializable); output discarded
(`/scratch/negishi/basu56/tslid_runs/f1/extract/`), script fixed in 528aa68, all 23 rerun in 47068645.
Export on the login node (text processing only).

TBD (filled from the export and the tests).
