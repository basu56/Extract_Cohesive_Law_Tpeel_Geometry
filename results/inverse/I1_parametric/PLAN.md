# I1 — job plan (run-task, session of 2026-12-03)

Request: `docs/inverse/I1_I2_INSTRUCTIONS.md` (D31, D32 header note). Job `i1`, branch `i1`,
worktree `/scratch/negishi/basu56/tslid-i1`. **Stop point of this run: after I1a** (the request's
"Stop for review after I1a"). I1b–I1d are not started in this session.

Dependencies (WORKFLOW.md): R0 (D32) is on `main` → met. S5 close-out (D30) reviewed → met (D31).

## Question (I1a)

Does an actual inversion of ABAQUS P–δ data with our solver (tslid.fe + S5a Jacobian, LM) recover
θ = (ln σ_c, ln G_c, α) noise-free, from 8 Latin-hypercube starts, on the pre-peak and full windows,
and is the remaining error the bias predicted by linearizing the solver mismatch,
Δθ_pred = (SᵀS)⁻¹Sᵀ(P̄_abq − P̄_ours(θ_true))?

## State at the start of this session

The I1a tools and the production array were built and run by the earlier session (commits
ee6577d … 2b241d6, no results committed, no INVERSE_LOG entry):

- `src/tslid/inverse/{data,forward,gauss_newton}.py`, `tests/inverse/test_i1_tools.py`,
  `scripts/inverse/{i1a_invert.py,run_i1a.sh,i1a_analysis.py}`.
- SLURM array **45977028** (68 tasks, 68 COMPLETED, 2026-11-16/17), code at **34918d7** (the
  optimizer code is identical to the current `main`; 2b241d6 changed only `i1a_analysis.py`).
  Outputs: `/scratch/negishi/basu56/tslid_runs/inverse_I1a/` (1.3 MB; predates the per-job scratch
  root `tslid_runs/i1/`, which new runs of this job use).

This session analyses those runs, adds the gate checks that were missing (G2 on every iterate, G3
at the identified laws), writes the README/log entry, has it reviewed, and stops.

## Sub-steps

### I1a.1 — optimizer (exists; verify)
- Tests: `uv run pytest tests/inverse` then the CI set.
- [H] none (code). Gates: G2 (iterates admissible: E2 handled by projection = "step back", logged).
- Setting the request leaves open and the earlier session chose, **to be reported for the user's
  confirmation**: the optimizer search box G_c ∈ [0.1, 0.8] N/mm. D9's G_c range is [0.1, 0.4]; the
  truth G_c = 0.4 sits on its upper edge, so the box was extended so that the truth is interior.
  σ_c ∈ [10, 60] MPa (D12 lower bound 10.5 at G_c = 0.1; E2 caps σ_c ≤ √(K G_c) ≈ 58 at G_c 0.4),
  α ∈ [−5, 10] (D31). Also the step cap (0.5, 0.5, 3.0) and active set (commit messages 8d12d8d,
  34918d7). Proposed as decision D37 at merge (status: proposed).

### I1a.2/3 — noise-free multi-start recovery (runs exist: 45977028 tasks 0–63)
- [H] (request) all starts that converge reach one minimum; no second minimum with comparable
  misfit inside the α family. [H] the recovered θ̂ differ from the truth by much less than the
  Cramér–Rao sd at s = 1e-3 P_peak (S5c: the mismatch ≤ 5.5e-4 P_peak is below the noise).
- Classification of every start: reached the best minimum (all parameters within 1e-3) / converged
  elsewhere / not converged in 30 evaluations / damping-stalled. Misfit as χ² per bin at the assumed
  s = 1e-3 and 1e-4 P_peak. No start is re-run or dropped (PHYSICS_GATES §2).
- Gates: G1 (reported with window and assumed noise), G2 (every logged iterate: φ_e ≤ 0.5, bounds;
  count projections), G5 (residual vs the 0.04 % floor), G6 (P(u) only), G8.

### I1a.4 — bias predicted vs measured (runs exist: tasks 64–67, truth Jacobians)
- [H] (request) the linear prediction explains the measured bias: within 20 % per parameter, or
  1e-4 absolute where both are below it. **Gate (request).** G7.
- Also report bias / CRB(s) to give the noise level at which solver mismatch matters.

### I1a.5 — energy at the identified laws (new runs)
- G3 requires the energy checks at the final iterate of runs inside an inversion loop. The
  inversion runs did not write energies. Rebuild the truth deck with the identified θ̂ (existing
  builder, unmodified; every other parameter from the truth deck's JSON), run it with the D24
  production solver (`scripts/fe/s3_run_tpeel.py`, writer on) and apply `energy_checks.check`
  with the D26 `front` window: E4 ≤ 1 %, E5 ≤ 1 %, E6 ≤ 2 %. Plus G4: P_peak and the plateau of the
  θ̂ run vs the truth run.
- [H] E4–E6 pass as at the truth (S4a: E4/E5 pass in all four cases; E6 passes except `as_s21_a7`,
  not an I1a case).
- Runs: 8 (4 cases × 2 windows, best start each), SLURM prefix `i1a_en`, scratch
  `tslid_runs/i1/i1a_energy/`, ~10–15 min each on 1 thread → ≈ 2 core-hours.

## Cost
- Already spent (array 45977028): to be totalled from the logs (≈ 600 core-hours by the per-task
  wall times).
- New in this session: ≈ 2 core-hours (I1a.5). No ABAQUS runs.

## Files touched (WORKFLOW ownership: `src/tslid/inverse/{data,forward,gauss_newton}.py`,
`scripts/inverse/i1*`, `results/inverse/I1_parametric/`)
- `scripts/inverse/i1a_analysis.py` (classification, χ² per bin, G2 iterate check, cost),
  new `scripts/inverse/i1a_energy.py`, `scripts/inverse/run_i1a_energy.sh`.
- `results/inverse/I1_parametric/`: PLAN.md, README.md, CSVs, figure, and `i1a_logs/`: a copy of
  the 1.3 MB of per-start iterate logs (JSON) and truth Jacobians (NPZ, 60 kB each), which the
  tables are computed from (within the DATA_POLICY limits of 5 MB/file, 50 MB/job; `runs/` and
  `raw/` are git-ignored by policy, so the directory is named `i1a_logs/`). `TSLID_ARCHIVE` is not
  set, so nothing is archived; nothing large exists to archive.
- At merge only: `docs/INVERSE_LOG.md`, `docs/STATUS.md`, `docs/DECISIONS.md` (D37 proposed),
  `docs/sessions/2026-12-03_code_i1.md`.
- Not touched: `tslid.fe`, the builder, ABAQUS decks, other jobs' files.
