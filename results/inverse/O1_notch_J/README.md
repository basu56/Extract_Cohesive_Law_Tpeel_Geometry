# O1 Part A — notch-tip J–δ* (D34) — IN PROGRESS (waiting on SLURM / scratch filesystem)

Request `docs/requests/O1_NOTCH_TIP_J.md`; plan `PLAN.md`. Units mm–N–MPa, J in N/mm. Labels: [D] demonstrated
by our runs, [H] hypothesis, [I] interpretation. J by EDI, R terms, Φ(δ*) with the known law and the elastic
calibration are **simulation-only** (G6). Measurable: P, θ1, δ*.

## Status (2026-12-03 22:00)

- A0 done: `src/tslid/analysis/notch_j.py`, 10 unit tests pass (commit 4d48514 + fix d6b3fbd). Physics review
  not yet run (bundled with A1).
- A1 partly done: elastic calibration deck a0 = 18 complete (job 47051123); `sw_s40` run (job 47051122)
  **hung in increment 758 of ~839** (δ = 1.436 mm, inside the end-of-ligament collapse) with no CPU use for
  > 20 min, cancelled. Rows 1–757 are valid and identical to S4a `sw_s40_default` (P to 10 digits).
- Cause [D, measured 21:40–21:55]: the `/scratch/negishi` Lustre filesystem is degraded. Reading a 200 kB CSV
  takes 7–9 s, shared libraries in every `.venv` (this worktree, the main clone, tslid-i1) take 8–15 s or time
  out; a login-node Python stalled in state `I` (Lustre wait) with zero CPU. Reruns 47052031 (4 threads) and
  47052032 (1 thread), both with a watchdog, have been stuck at Python startup since 21:34. **Not a code or
  solver failure** [I: the hang at increment 758 is most likely the same stall, a lazily loaded library or
  page fault; not proven].
- A2 (21 laws), A3 (ODB extraction), the physics review and the merge are not started.

## Status (2026-12-04 09:37) — resumed under the dispatcher, WAITING ON SLURM

- Resumed on the user's decision file `docs/requests/decisions/2026-12-04-04_o1_resume.md` (no DECISIONS entry,
  as that file says). `main` merged into `o1` (no conflicts).
- Filesystem check [D]: the S4a CSV read takes 0.035 s (was 7–9 s). Python startup is still slow: `import numpy,
  scipy` on a compute node 6.4 s (probe job 47085057); `uv run` on the login node did not finish within 2 min.
  Judged usable (no indefinite stall), so the runs were submitted; each has a time limit and o1_run.py's watchdog.
- 47052031 / 47052032 (last night's reruns): TIMEOUT, never got past Python startup; no output.
- The hung run's files (rows 1–757, 963 MB state) were moved to `$R/a1_hung_47051122/` (kept as the record).
- Submitted: 47085090 (`sw_s40` rerun → `$R/a1`), 47085091 (21-law array → `$R/laws`), 47085092 (ODB extraction
  array, new `scripts/inverse/o1_odb_extract.sh` → `$R/abq`). `WAITING.json` lists them.
- Decision-file items still to do on resume: δ_t/δ_n at the tip reported explicitly (APPROVAL_REQUEST if not
  small, D41 item 3); every J–δ* evaluation restricted to the D26/D29 window (the analysis already uses the
  D26 'front' window; full-record values are reported separately); compare with F1's `data/abaqus_truth/` once
  F1 merges (not yet).

## Status (2026-12-04 11:15) — runs complete, analysis job queued, WAITING ON SLURM 47088280

- 47085057 (probe), 47085090 (sw_s40 rerun), 47085091_0–20 (21 laws), 47085092_0–20 (ODB extraction): all
  COMPLETED, exit 0 [D, sacct]. Every tslid run log ends `failed=False`; 825–895 increments, 5–26 cutbacks
  (largest: as_s40_am3 26, sw_s58 25), wall 380–1200 s. The 21 `*_abq.csv` exist; extraction logs show no errors.
- The sw_s40 rerun no longer hangs (838 increments, past the old hang at increment 758) [D]; consistent with the
  filesystem interpretation of the hang [I].
- Filesystem: the S4a CSV read takes 0.23 s.
- Step 4 (analysis) submitted as SLURM 47088280 (`o1_analyze.py`, output `$R/analyze-<id>.out`, results here;
  `records/` created). Interactive Python on the login node was not available in this session.
- Still open for A3: `o1_analyze.py` does not yet read `$R/abq/*_abq.csv` (the docstring mentions `--abq`, the
  argparse does not). The θ1 / δ*(a0) / P sin θ1 comparison with ABAQUS still needs implementing.
- Negishi maintenance today at 16:00 EST.

## Status (2026-12-04, after 47088280) — STOPPED, Class B: see `APPROVAL_REQUEST.md`

- 47088280 (analysis) COMPLETED, exit 0 [D]. Its outputs are committed: `o1_summary.csv` (21 laws),
  `o1_calibration.csv`, `o1_J_delta.{png,pdf}`, `records/` (1.7 MB).
- physics-reviewer round 1: **FLAG** on V1, V2 and V3 (`reviews/A0-A2_round1.md`). It recomputed the key
  numbers from the raw CSVs, and they match.
- Class B items, detailed in `APPROVAL_REQUEST.md`:
  - **Mixity.** The nodal jump ratio at a0 is 0.31 before the peak. The cohesive ratio is ≤ 1.2e-3.
  - **Refuted [H].** J from P, θ1 and an elastic c(θ1) misses by 1.8–2.2 % G_c, against a 0.08 % floor.
    R/P² depends on the law near the peak (up to 3.4 %).
  - **Unplanned statistic and masks.** A post-hoc statistic (c0) and two data masks that are not in PLAN.md.
- Item 1 [D]: |J_A − (Φ(δ*) − Φ(L))| ≤ 0.26 % G_c inside the D26 window, for all 21 laws.
- Not done:
  - A3, the ABAQUS comparison;
  - the test log;
  - direct tests of `tip_state` and the load-face term;
  - figure labels;
  - the final results section.

  These are waiting for the decision. Python could not be run in this session (tool permission).
- Refuted or partly failed plan [H]s, to be written up in full after the decision:
  - **S4a reproduction ≤ 1e-9.** It holds in the window (≤ 5e-12). On the full record it fails for 5 runs:
    3 take different increment paths in the collapse, and 2 differ by 2e-7 and 7e-7.
  - **Plateau within 0.5 %.** min 0.9937 for sw_s58.
  - **R_leg face vs EDI ≤ 5 %.** The median is 5.5 %. In absolute terms it is ≤ 0.0027 G_c.
  - **E6 for as_s21_a7.** −0.0212, a known failure since S4a.

## Resume instructions (next session, once scratch reads are normal again)

```bash
cd /scratch/negishi/basu56/tslid-o1 && git pull
R=/scratch/negishi/basu56/tslid_runs/o1
# 0. check the filesystem: this should take well under 1 s
time cat /scratch/negishi/basu56/tslid_runs/solver_S4a/sw_s45_default_jax.csv > /dev/null
# 1. if 47052031 / 47052032 completed, use $R/a1_t4 (and compare the 1-thread run); otherwise rerun:
sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G --time=01:00:00 --job-name=o1_s40 \
  --output=$R/a1/slurm-%j.out scripts/inverse/o1_run.sh one /scratch/negishi/basu56/tslid_runs/solver_S4a/sw_s40.inp $R/a1
# 2. the 21 laws (array; sw_s40 is task 4)
sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G --time=01:00:00 --array=0-20 \
  --job-name=o1_laws --output=$R/laws/slurm-%A_%a.out scripts/inverse/o1_run.sh laws
# 3. ABAQUS measurables (abaqus python, no licence needed for ODB reads; cohesive strain is LE under NLGEOM)
#    one job per ODB: phase1a_sigc_sweep/sw_*.odb, phase1b_alpha_sweep/as_*.odb  ->  $R/abq/<job>_abq.csv
# 4. analysis (login node is fine once the FS is healthy):
uv run --locked --extra fe python scripts/inverse/o1_analyze.py $R results/inverse/O1_notch_J
```
Then: review the gates below, physics-reviewer, checkpoint commit, stop for review (Part A stop point).
**As of 2026-12-04 09:37 steps 1–3 are submitted (47085090/1/2); on resume: delete WAITING.json, check
`sacct` and every slurm-*.out (report failures), then step 4.**
Delete the hung run's 963 MB state file `$R/a1/sw_s40_o1_q.bin` or keep it as the record of the hang.

## Derivation (re-derived, as the request asks)

Each adherend is a homogeneous hyperelastic body (SVK), quasi-static, without body force. The Eshelby tensor
Σ = w I − Hᵀ P is therefore divergence-free, and ∮ Σ N·e1 dS = 0 over each adherend. Summed over both adherends:

  J ≡ −(P/W) sin θ1 + R_leg + R_taper (+ R_end) = Φ(δ*(a0)) − Φ(δ(L)),

- R_* = ∫ w N1 dS over the faces with N1 ≠ 0:
  - legs: x = 0 (both adherends, groove floor to leg end), and x = H above/below the arms;
  - groove tapers, x ∈ [14.7, 17];
  - end face, x = L.
- The load-face term follows from the rigid motion of the coupled face (∂u/∂X1 = (R(θ1) − I)e1 along it) and
  zero horizontal force at RP1 (u1 free).
- The clamped face contributes nothing (u ≡ 0, N1 = 0).
- θ1 < 0 in our runs. With the request's sign convention the load-face term is written (P/W) sin θ1; here it is
  −(P/W) sin θ1 > 0.
- The bond-face term equals Φ(a0) − Φ(L) if every bond point has loaded monotonically in δ_m.
- `tpeel_face_groups` raises if any other boundary edge has N1 ≠ 0. None does, in the coarse and the
  production decks [D].

## Results so far

**Unit tests [D]** (`tests/analysis/test_notch_j.py`, 10 pass):

| check | measured |
|---|---|
| pure end moment, J = M²/(2E′I) | exact to 1e-14 (7e-7 in the strip next to the clamp) |
| same, SVK at small load | 3e-6 |
| end-shear cantilever: J through three cuts | equal to ≤ 1e-3 (R = 0 on a straight specimen) |
| inclined traction-free face: ∫ w N1 dS vs the jump in J | 1.5e-4 |
| edge-evaluated H vs quadrature H | ≤ 1e-10 |
| Φ(δ_f) = G_c; Φ′ = σ | 1e-12; 1e-5 σ_c |

**Elastic calibration deck, a0 = 18, NLGEOM, 64 levels to δ = 1.6 mm (job 47051123, 33 s) [D]**
- J_A (EDI on strip 17–18 mm) vs Φ = K0 δ²/2 at a0: −0.245 %, constant over the whole load range.
  [H] a discretisation offset of the elastic-interface start.
- Strip-to-strip spread: 3.5e-4 J (A strips), 1.5e-4 J (B strips).
- R/P²:
  - −5.32e-7 (N mm)⁻¹ at θ1 → 0, falling to −4.47e-7 at θ1 = −0.032 and −1.99e-7 at −0.115;
  - R_taper ≈ −0.47 J (dominant); R_leg = +0.010 … +0.19 J.
- Decomposition, EDI vs face integrals:
  - R_taper agrees to 0.9 % of R_taper;
  - R_leg agrees to ≈ 0.004 J (re-entrant leg corner, integrable singularity).

**sw_s40 (σ_c 40, α 0), rows 1–757 of the hung run, preliminary [D]**:

| quantity | value |
|---|---|
| P vs S4a `sw_s40_default` | identical to the printed 10 digits (same code and increments) |
| item 1: \|J_A1 − (Φ(δ*) − Φ(L))\|/G_c | ≤ 3.4e-4 for δ ≤ 1.18 mm; 2 % at δ 1.38 and 14 % at 1.436 (end-of-ligament collapse, zone at x = L) |
| plateau J_A1/G_c (a0 point failed) | 0.9998–1.0003 (G4) |
| actual work ∫t·dδ at a0 − Φ | +6.4e-4 G_c (viscous overstress + trapezoid) |
| strip spread (A) | ≤ 8e-5 G_c |
| item 2: R/P² along the record | −5.29e-7 … −4.82e-7 |
| elastic c(θ1) at the same θ1 | −4.98e-7 … −4.46e-7 (differs by up to ~8 %) |
| J_meas = −(P/W) sin θ1 + c(θ1)P², error vs Φ(δ*) | up to 1.9 % G_c (near and after the peak) |
| load-face term alone, −(P/W) sin θ1 | up to 1.39 G_c at the peak, 1.05–1.26 G_c in propagation |
| item 3: \|δ_s/δ_n\| at a0 (cohesive separation) | ≈ 1e-3 before and after the peak |

[D, preliminary, one law] The [H] "R/P² = c(θ1) from one elastic calibration" is **not confirmed**. The cracked
record's R/P² is not the elastic deck's at the same θ1; it lies closer to the small-θ value c0 = −5.32e-7.
[H] The relevant variable is not θ1 alone: the arm rotation between the leg and the taper differs between a
cracked and an elastic specimen at the same θ1. To be tested across the 21 laws: whether R/P² is
law-independent along the record, and whether a constant c0 or a calibration over several a0 (the I0 decks,
a0 = 18–66) does better. Not changed after seeing results: the planned c(θ1) is still the reported primary
calibration; the alternatives will be reported next to it.

## Runs

| job | what | status |
|---|---|---|
| 47051009 | coarse smoke (h_coh 0.5), before the element-selection fix | completed, superseded |
| 47051072/3 | first A1 submission | cancelled before start (a failing test, fixed d6b3fbd) |
| 47051122 | sw_s40, 4 threads | **hung** at increment 758, cancelled (filesystem) |
| 47051123 | elastic a0 = 18 calibration, 64 levels | completed |
| 47051126, 47051207 | ODB extractor tests | failed: no `E` in frame 0 / cohesive strain is `LE` (fixed) |
| 47051446 | ODB field-key probe | completed |
| 47052014 | ODB extractor sw_s40 (LE fix) | submitted, outcome not checked |
| 47052031, 47052032 | sw_s40 rerun, 4 and 1 threads, watchdog | stuck at startup (filesystem) at 22:00 |
