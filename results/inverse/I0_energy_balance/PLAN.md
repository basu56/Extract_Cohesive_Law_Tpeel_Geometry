# I0 — Energy-balance baseline: plan

Request: `docs/requests/I0_ENERGY_BALANCE_BASELINE.md` (decision D33, reserved). Branch `i0`
(worktree `/scratch/negishi/basu56/tslid-i0`, created by `negishi_start.sh`; the request text says
`i0-energy-balance`, WORKFLOW §Rules 1 names the branch after the job). Dependency R0 (D32) is on
`main` (commit 9f3618a). Units mm–N–MPa. Scratch root `/scratch/negishi/basu56/tslid_runs/i0/`,
SLURM prefix `i0_`.

## Question

What does the macroscopic energy balance G∞ = P² C′(ℓ)/(2W), with ℓ from the measured compliance,
recover from a P–u record whose cohesive law is known, and what does it miss?
G∞ is a specimen-level energy release rate (D32), not a traction–separation law.

## Conventions

- ℓ, a, a0, a_tip are **x positions** in the deck frame (x = 0 at the mouth, load line at
  x = H/2 = 3.162 mm, a0 = 18). The Gross–Srawley offset γ absorbs any constant shift; γ is also
  reported for ℓ measured from the load line.
- u = RP1 U2 (work-conjugate to P = RF2 at RP1; RP2 is encastre). C_P = u/P.
- a_tip = D = 1 front = traction-free point (opening = δ_f), from the nodal opening profile
  (`energy_checks.zone_fronts`, D14). Simulation-only (G6), used for interpretation [I].
- ℓ_cz = steady mean from `energy_checks.check(..., window='front')` (D14/D26). Simulation-only.
- Steady range = D26 window: frames before the σ_c front passes L − 15 mm and with
  a_tip ∈ [a0 + 5, L − 15] (the E6 range of `energy_checks`, window `front`).

## Sub-steps

### I0.1 Compliance calibration

1. Decks: `build_tpeel_inp.py --law elastic` with every parameter of `sw_s40.json` except
   `--a0` (18, 20, …, 66; 25 decks), `--job`, `--n-inc`, `--delta`. `--law elastic` writes
   `*Elastic, type=TRACTION` K0, K0, K0 (K0 = 8500) with no damage cards: the same elastic layer
   as the production laws (normal and shear K0, also in compression), never damaged. It is used for
   the calibration only. No high-σ_c law is used (it would violate E2).
   Mesh: x stations are uniform at h_coh from x_notch to L, so all decks share the production
   mesh rules (only the start of the cohesive row moves).
2. Solve with tslid.fe (TPeelModel, NLGEOM YES as production; S3a elastic path, verified vs ABAQUS to
   3e-8 linear / ≤ 5e-5 NLGEOM, D23), prescribed u ramp: 0.01, 0.02 mm (calibration and linearity
   check), then 0.05 … 1.6 mm in 0.05 steps (diagnostic, below). C_P(a) = u/P at u = 0.01 mm.
   - [H] Linearity: C(0.02)/C(0.01) − 1 ≤ 1e-4 (rotations ~1e-4 rad).
   - **Diagnostic (added, explained):** the same runs continued to production-level u give the
     elastic NLGEOM load P(a, u) and strain energy U(a, u). Then
     G_NL(a, u) = −(1/W) ∂U/∂a|_u (central difference over a ± 2 mm) is the exact elastic energy
     release rate of the geometrically nonlinear specimen, and G_lin(a, u) = P² C′_lin(a)/(2W)
     the linear estimator. Their ratio along the production path (ℓ, u) measures how much of any
     plateau error is geometric nonlinearity (load point on a 15.4 mm leg; arm rotation up to
     0.03 rad), with no compliance fit and no cohesive law involved. Cost: ~30 extra increments per
     deck. It changes nothing in the requested method; it is reported separately.
3. Fit C(a) = κ·8/(E′WH³)·(a + γH/(2√3))³ + C₀ (κ, γ, C₀; relative least squares: γ by 1-D
   search, κ and C₀ linear) and a pchip of the table. Report parameters, rms error, and C′ of fit vs
   pchip vs central difference of the table (with the central-difference truncation estimate
   h²C‴/6). Choose for C′ the one with the smaller error vs the central difference; ℓ is always
   from the pchip inverse (as the request says).
   - [H] κ ≈ 1 order, γ = O(1); fit rms ≤ ~1 %; pchip interpolates exactly.
4. Independent check per law (no fit): in the steady range compare G∞ (median) with the cohesive
   dissipation rate d(ALLDMD)/(W da_tip) and d(ALLDMD + ALLVD + ALLCD)/(W da_tip) (linear fit, as
   E6). [H] Dissipation rate = G_c within 2 % (E6, known from S4a except `as_s21_a7`, −2.1 %);
   G∞ = G_c within ~1–2 % if the calibration is right.
- Gates: G2 (no damaged law in the calibration; the elastic layer is K0 only), G3 (E6 is the
  check in step 4), G4 (plateau = G_c), G5 (differences vs floor), G6 (a_tip, ℓ_cz labelled
  simulation-only), G8.

### I0.2 Apply the energy balance to the 23 records (ABAQUS truths; tslid S4a runs as a check)

ABAQUS: `tslid_runs/phase1a_sigc_sweep/sw_*`, `phase1b_alpha_sweep/as_*`; tslid:
`tslid_runs/solver_S4a/<job>_default_*`. Per record:
1. ℓ(t) = C_pchip⁻¹(u/P); before the peak ℓ > a0 is reported, not clipped. Values outside the
   calibrated range [18, 66] are NaN and counted.
2. G∞(t) = P² C′(ℓ)/(2W).
3. Plateau G∞ (median, 10–90 %) in the steady range vs G_c; G0 at the peak with ℓ = a0 and with
   ℓ = ℓ_inv(peak); Δℓ_eff = ℓ_inv − a_tip (steady median, and at the peak) vs ℓ_cz.
4. Matched pairs (D17/D18 pairs of S4a, and every pair with |ΔP_peak| < 0.5 %): differences of
   plateau G∞, G0(a0), G0(ℓ_inv) vs the floor (0.04 % P_peak → 0.08 % in G ∝ P²).
- [H] plateau G∞ = G_c (within the calibration accuracy); G0(a0)/G_c < 1 and increasing toward 1
  as ℓ_cz/H → 0; G0(ℓ_inv) closer to G_c than G0(a0); Δℓ_eff > 0 and ∝ ℓ_cz; matched pairs give
  the same outputs within the floor; ABAQUS and tslid give the same outputs to ≤ 1e-3 relative.
- Gates: G4, G5, G6, G8; G1 (G∞ is never called a TSL).

### I0.3 Table, figure, statement

Table: 21 laws ordered by ℓ_cz/H; columns plateau G_c error %, G0(a0)/G_c, G0(ℓ_inv)/G_c,
Δℓ_eff/ℓ_cz. Figure: G0/G_c (both) vs ℓ_cz/H, markers = synthetic measurements, matched pairs
marked, line = G_c reference; FIGURE_DESIGN.md (no title), PDF (editable, fonttype 42) + PNG.
One paragraph in the README: what the energy balance determined and what it did not, with numbers.

## Runs and cost

| run | count | estimate |
|---|---|---|
| elastic calibration decks (tslid, 1 thread, ~32 increments × ~7 s + setup) | 25 | ~25 × 5 min ≈ 2 core-h; SLURM array `i0_cal` (25 tasks, 1 cpu, 16 GB, 30 min) |
| analysis of 46 records | 1 job | < 10 min |

No ABAQUS runs. Budget: "small" (request).

## Files (WORKFLOW ownership for I0)

- new `src/tslid/analysis/energy_balance.py`; new `tests/analysis/test_energy_balance.py`
  (fit recovers a known cubic; inverse ∘ forward = identity);
- `scripts/inverse/i0_calibrate.py`, `scripts/inverse/i0_apply.py`, `scripts/inverse/run_i0.sh`;
- `results/inverse/I0_energy_balance/` (PLAN, README, CSV, figure, MANIFEST.tsv);
  `decks/` holds the deck JSON metadata only (each .inp is 1.7 MB, 25 decks ≈ 43 MB: regenerable in
  seconds from the JSON + commit, kept on scratch, DATA_POLICY);
- `docs/sessions/2026-12-03_code_i0.md`.
- At merge only: `docs/INVERSE_LOG.md`, `docs/DECISIONS.md` (D33), `docs/STATUS.md`.

## Deviations (added 2026-12-03, after physics review round 1)

See README § "Deviations from the plan". In short:
- calibration level 0.01 mm → 1e-4 mm, after a coarse smoke test showed first-order NLGEOM;
- Newton rtol 1e-12 → 1e-10;
- diagnostics added after the first analysis run, the peak-picking floor among them (reported beside
  the D16 floor, not instead of it);
- 6 GB per task.
