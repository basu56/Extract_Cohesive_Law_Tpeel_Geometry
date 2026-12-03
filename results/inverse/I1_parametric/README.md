# I1 — parametric inversion baseline (results)

Request: `docs/inverse/I1_I2_INSTRUCTIONS.md` (D31; D32 header note). Plan: `PLAN.md`.
Noise levels are **assumed** throughout (D31, D32: s is a study variable; the Cramér–Rao bound
scales exactly with s). Labels: [D] demonstrated, [H] hypothesis, [I] interpretation.

## Files

| File | Content |
|---|---|
| `i1a_starts.csv` | one row per start (64): θ₀, θ̂, error vs truth, J, status, RMS residual / P_peak, χ²/bin at s = 1e-3 and 1e-4 P_peak, last relative J decrease, evaluations, wall, cutbacks |
| `i1a_bias.csv` | one row per case × window (8): minima count, best start, measured vs predicted bias, relative error, gate, CRB sd at s = 1e-3, bias/CRB at s = 1e-3 and 1e-4 |
| `i1a_g2.csv` | G2 over every logged iterate of every start: φ_e max, box, iterates on the E2 cap and on each bound, failed forward runs |
| `i1a_energy.csv` | G3/G4 at the 8 identified laws: E4–E6 (D26 front window), P_peak and pre/post-peak load vs the ABAQUS truth |
| `i1a.png/.pdf` | J against accepted iterate, every start, 4 cases × 2 windows |
| `i1a_bias.png/.pdf` | measured vs predicted bias in units of the CRB sd at s = 1e-3 P_peak, grey band = ±20 % gate |
| `i1a_cost.txt` | core-hours of the array |
| `i1a_logs/` | the per-start iterate logs (JSON) and truth Jacobians (NPZ) that every table is computed from (1.3 MB; copy of `/scratch/negishi/basu56/tslid_runs/inverse_I1a/`), and the `*_hat_source.json` of the energy runs |

Reproduce: `uv run --locked --extra fe python scripts/inverse/i1a_analysis.py results/inverse/I1_parametric/i1a_logs results/inverse/I1_parametric`
(the G2 check reads K0 from the truth deck JSON on scratch, falling back to 8500).
Energy runs: `scripts/inverse/i1a_energy.py build …` (8 decks) → `scripts/inverse/run_i1a_energy.sh`
(SLURM 47039548) → `scripts/inverse/i1a_energy.py check …`; outputs in
`/scratch/negishi/basu56/tslid_runs/i1/i1a_energy/`.

## Settings that need the user's decision (review round 1 FLAG; STOP item)

- **Optimizer search box — a D9 bound change without approval (PHYSICS_GATES §2).** σ_c ∈ [10, 60]
  MPa, **G_c ∈ [0.1, 0.8] N/mm**, α ∈ [−5, 10] (`gauss_newton.default_bounds`, set by the earlier
  session). The request says "Bounds follow D9"; D9's agreed G_c range is [0.1, 0.4], with the truth
  G_c = 0.4 on its upper edge, so the box was widened to keep the truth interior. **It did act on the
  results** [D]: 396 of 1182 iterates have G_c > 0.4; LHS starts s4, s6, s7 begin at G_c 0.551, 0.740,
  0.447; 6 of the 8 best θ̂ have G_c > 0.4 (by 1e-6 – 7e-4 relative). With D9's box those θ̂ would
  sit on the bound, so the measured bias (and the gate) depend on this choice. (An earlier draft of
  this README said G_c "never reached either bound… did not act on any result"; that was wrong: no
  iterate touched 0.1 or 0.8, but many were outside D9.)
- **σ_c lower bound.** A constant 10 MPa, not D12's G_c-dependent bound (10.5 / 16.6 / 21.0 MPa at
  G_c 0.1 / 0.25 / 0.4). Starts s2, s4, s6 lie below the D12 bound.
- **E2 (D10) handling = projection.** `Bounds.project` moves an inadmissible point onto
  φ_e = ½ − 1e-9 by lowering σ_c (and raising G_c if σ_c would leave the box). This is neither
  "reject" (G2) nor a "step back" along the step (request); it is a third option. It is recorded in
  every logged θ and counted (`i1a_g2.csv`), so not silent, but it is a formulation choice for the
  user. **Start points are projected too** before the first evaluation: s1 moves from σ_c 57.98 to
  39.23 MPa (raw φ_e 1.09); s0 and s3 move slightly. After projection, 11–16 of 29 trial steps of
  the s1/s3 starts had a non-positive predicted reduction and were accepted whenever J fell; the
  projection is therefore implicated in the failing starts (below).
- **Trust-region cap** |Δθ| ≤ (0.5, 0.5, 3.0) per step with direction kept, and an active set on box
  bounds (commits 8d12d8d, 34918d7, after the smoke runs). Stopping: the request's "30 iterations" is
  implemented as 30 forward evaluations including rejected trials (as "max_iter"); near-identical
  trials are evaluated again (e.g. `as_s40_a7` prepeak s1, k = 8–11, same θ to ~1e-5, J 482030).

---

## I1a — noise-free cross-solver recovery and the solver-mismatch bias — 2026-12-03 — branch `i1`

**Review: round 1 FLAG** (physics-reviewer: D9 bound change without approval; E2 by projection;
"not minima" / "optimizer property" claims not supported; README errors, now corrected below). The
remaining flag items need a user decision (PHYSICS_GATES §2), which a second review round cannot clear,
so the job stops here unmerged (run-task §5).

**Built.** (earlier session, commits ee6577d…2b241d6) `src/tslid/inverse/data.py` (ABAQUS record,
D29 bins, noise), `forward.py` (tslid.fe production solve + S5a direct sensitivities, own adaptive
schedule per evaluation, D24 settings), `gauss_newton.py` (projected Levenberg–Marquardt, Marquardt
scaling, Nielsen damping update, active set, step cap, E2 projection, D31 stopping rules),
`tests/inverse/test_i1_tools.py`, `scripts/inverse/{i1a_invert.py, run_i1a.sh}`. This session:
`scripts/inverse/i1a_analysis.py` (start classification, misfit as RMS and χ²/bin, G2 over all iterates,
cost, bias figure) and `scripts/inverse/{i1a_energy.py, run_i1a_energy.sh}` (G3/G4 at θ̂).

Runs: SLURM array **45977028** (68 tasks, all COMPLETED; code 34918d7 = the current optimizer code):
4 truth cases × 2 windows × 8 Latin-hypercube starts (seed 20261116, the same starts for every case)
+ 4 truth evaluations (model and binned Jacobian at θ_true). SLURM **47039548**: 8 forward runs at θ̂.
Data: ABAQUS production records of `sw_s40`, `as_s40_a7` (`phase1a_sigc_sweep`, `phase1b_alpha_sweep`),
`sw_s21`, `as_s21_am3`; same mesh node for node (same-mesh inverse crime not avoided; I1c addresses it).
Misfit scale s = 1e-3 P_peak (noise-free data: s only scales J).

### Recovered parameters (best start; truth G_c = 0.4 N/mm in all four cases) [D]

| case | window | bins | truth σ_c / G_c / α | θ̂: σ_c / G_c / α | P_peak (N) | δ_peak (mm) |
|---|---|---|---|---|---|---|
| `sw_s40` | prepeak | 64 | 40 / 0.4 / 0 | 39.9968 / 0.399975 / −0.0034 | 562.08 | 0.1944 |
| `sw_s40` | full | 424 | 40 / 0.4 / 0 | 39.9881 / 0.400005 / −0.0056 | 562.08 | 0.1944 |
| `as_s40_a7` | prepeak | 65 | 40 / 0.4 / 7 | 40.0063 / 0.400284 / +7.2652 | 527.22 | 0.1964 |
| `as_s40_a7` | full | 423 | 40 / 0.4 / 7 | 40.0025 / 0.400001 / +6.9873 | 527.22 | 0.1964 |
| `sw_s21` | prepeak | 72 | 21 / 0.4 / 0 | 21.0020 / 0.400020 / +0.0005 | 514.71 | 0.2184 |
| `sw_s21` | full | 407 | 21 / 0.4 / 0 | 21.0011 / 0.400003 / −0.0005 | 514.71 | 0.2184 |
| `as_s21_am3` | prepeak | 69 | 21 / 0.4 / −3 | 21.0020 / 0.400015 / −2.9996 | 539.02 | 0.2084 |
| `as_s21_am3` | full | 409 | 21 / 0.4 / −3 | 20.9998 / 0.400004 / −3.0032 | 539.02 | 0.2084 |

Final misfit of the best start: RMS residual 0.7–10.7 × 10⁻⁶ P_peak (χ²/bin 5e-7 – 1.2e-4 at the
assumed s = 1e-3 P_peak), i.e. below the D16 error floor (4e-4 P_peak) by more than an order of
magnitude, and below the binned solver mismatch at the truth (2.5–4.9e-5 P_peak).

### Verification

- **Bias gate (request I1a.4, G7): PASS in 24/24 parameter × case × window combinations** [D].
  Δθ_pred = (SᵀS)⁻¹Sᵀ(P̄_abq − P̄_ours(θ_true)), S the binned Jacobian at the truth (tasks 64–67).
  Relative error |meas − pred|/|pred|: ln σ_c ≤ 0.042 (`sw_s40` full), ln G_c ≤ 0.058 (`as_s40_a7`
  prepeak), α ≤ 0.174 (`as_s40_a7` prepeak, meas +0.265 vs pred +0.226); all others ≤ 0.04. Gate
  20 %. No case needed the 1e-4 absolute clause. (`i1a_bias.csv`, `i1a_bias.png`)
  Conditional on the search box: 6 of the 8 best θ̂ have G_c > 0.4 (outside D9), so with D9's box
  they would lie on the bound and the gate would have to be re-evaluated.
- **Multi-start (request I1a.3)** [D] (`i1a_starts.csv`, `i1a.png`):

  | case | window | at best minimum | of which damping-stalled | converged elsewhere | not converged in 30 evaluations | stalled at the α bound elsewhere |
  |---|---|---|---|---|---|---|
  | `sw_s40` | prepeak | 6 | 0 | 0 | 2 (s1, s3) | 0 |
  | `sw_s40` | full | 4 | 3 | 0 | 4 (s1, s3, s4, s6) | 0 |
  | `as_s40_a7` | prepeak | 4 | 0 | 0 | 3 (s0, s3, s7) | 1 (s1) |
  | `as_s40_a7` | full | 4 | 0 | 0 | 4 (s0, s1, s3, s6) | 0 |
  | `sw_s21` | prepeak | 6 | 0 | 0 | 1 (s3) | 1 (s1) |
  | `sw_s21` | full | 6 | 0 | 0 | 2 (s1, s3) | 0 |
  | `as_s21_am3` | prepeak | 6 | 0 | 0 | 1 (s3) | 1 (s1) |
  | `as_s21_am3` | full | 6 | 0 | 0 | 2 (s1, s3) | 0 |

  - **No start converged, by a clean stopping criterion, to a point other than the best minimum**,
    and no point other than the best one fits the data at a comparable misfit except along the
    pre-peak α valley of `as_s40_a7`. Whether the 22 other end points are local minima is
    **undetermined** (below), so [H: no non-uniqueness within the α family] is neither confirmed nor
    contradicted by the multi-start; it is contradicted only if one of those points is a minimum, and
    all of them have χ²/bin ≥ 41 at s = 1e-3 P_peak. 42/64 starts end at the
    best minimum (39 by a clean xtol stop, 3 damping-stalled ones in `sw_s40` full that agree with it
    to ≤ 1e-5).
  - The 3 "damping-stalled at the α bound" starts (xtol stop with μ = 7e5 – 3e7) end at α = −5 with
    RMS residual 0.12–0.17 P_peak (χ²/bin 1.5–2.9 × 10⁴ at s = 1e-3). They are rejected by the data at
    any noise level below ≈ 0.1 P_peak. Whether they are true bound-constrained stationary points
    cannot be decided from the logs. Evidence (reviewer, from the logs) [D]: final damping μ 7e5 – 3e7;
    trial steps of 1e-5 – 1e-3 give gain ratios ρ from −27 to −4900; near-identical θ give J differing
    by ~2000 on 4.75e5; cutbacks vary 28–44 at near-identical θ (about 7 at the best minimum). So J is
    **non-smooth at these corner points** (φ_e = ½ and α = −5 together), plausibly through the adaptive
    schedule [H, not tested]. The xtol stops there are damping artefacts, not stationarity. Listed
    under Unexpected results.
  - The 19 "not converged" starts used the 30-evaluation budget. 17 of them have RMS residual
    2e-3 – 0.39 P_peak. Most were still descending at the last accepted step (relative decrease up to
    0.5 per step; `last_rel_dJ`), but not all: `sw_s21` full s3 (2.3e-7) and `as_s40_a7` full s3
    (1.4e-4) had practically stopped; e.g. `sw_s40` full s1 had reached G_c = 0.3995 and was leaving the
    α bound. Two (`as_s40_a7` prepeak s0, s7) fit as well as the best start (RMS 3.6e-6 and
    3.8e-6 P_peak) but differ from it in α by 0.002 and 0.12: they lie along the α valley of the
    pre-peak window, where the CRB sd of α is 17 at s = 1e-3 P_peak (see Gain).
  - Pattern [D]: starts s1 and s3 fail in all 8 case × window combinations; their θ₀ have low G_c
    (0.181 and 0.103 N/mm against 0.4). In 439 of the 1182 iterates the E2 cap σ_c ≤ √(K G_c) was
    active; 419 of them are in the 20 failing starts (17 budget-limited + 3 bound-stalled), which sit simultaneously on the E2 cap
    and at α = −5 and raise G_c by only 1–5 % per step.
    [H] At low G_c the cap limits σ_c, so the only way to raise the early load is α → −5; with two
    constraints active and the E2 projection the Gauss–Newton model is poor and the steps in G_c stay
    short. That the failures are an optimizer property rather than a property of the misfit landscape
    is **not shown**; the non-smooth J at the corner points (above) is an alternative or additional
    cause.
- **G1** [D]: θ̂ reported with window; the assumed noise level is stated with every CRB number.
  K = 8500 MPa/mm is the deck value, an assumed input (D32), not identified.
- **G2 FLAG (handling, not admissibility)** [D] (`i1a_g2.csv`): all 1182 logged iterates (accepted and rejected) have φ_e ≤ 0.5
  (max 0.5 − 1e-9 on the cap) and lie inside the box; 0 failed forward runs. E1/E3 hold by
  construction for the α family (closed-form G_c; the builder re-checks E1–E3 for the θ̂ decks).
  Admissibility holds, but it is obtained by projection (see "Settings that need the user's decision").
- **G3 PASS** [D] (`i1a_energy.csv`, SLURM 47039548): at all 8 identified laws, D26 front window:
  E4 (energy balance) 2.0–2.5e-5 (tol 1e-2), E5 (viscous/damage) 5.2–7.3e-5 (tol 1e-2), E6
  (dissipation rate vs G_c W) −0.0014 … −0.0094 (tol 0.02). All runs complete, 829–842 increments.
- **G4 PASS** [D]: P_peak of the θ̂ runs equals the ABAQUS truth to ≤ 4.7e-5 P_peak; post-peak load to
  ≤ 9.7e-5 P_peak in 7/8, against the ABAQUS truth. Exception, explained: `as_s40_a7` from the
  **pre-peak** window, post-peak max 5.7e-4 P_peak (at δ = 0.27 mm), steady-branch mean +2.3 to +4.0e-4
  P_peak, decaying with δ. Its G_ĉ is high by 7.1e-4 (relative; predicted bias 6.7e-4). The linear
  prediction S_full·Δθ (reviewer recomputation) gives +3.71 / 2.71 / 2.22e-4 P_peak on δ ∈ (0.3, 0.6] /
  (0.6, 0.9] / (0.9, 1.27] mm against measured +3.69 / 2.71 / 2.24e-4; the σ_c and α parts are ≤ 3e-5
  [D]. The local sensitivity d ln P/d ln G_c ≈ 0.77 on the steady branch (not the ½ of a √G_c
  scaling, which an earlier draft stated). So G_c sets the plateau as G4 requires; the pre-peak window
  does not see the post-peak branch. The 5.7e-4 maximum is **above** the 4e-4 floor; the steady-branch
  offset is at or below it.
- **G5** [D]: the best-fit residuals (≤ 1.1e-5 P_peak RMS) and the binned solver mismatch (≤ 4.9e-5)
  are both below the floor; the bias is a property of the solver mismatch, quantified, not a
  physical difference.
- **G6** [D]: only the binned P(δ) enters the misfit. ℓ_cz in `i1a_energy.csv` is simulation-only
  information.
- **Tests** [D]: `tests/inverse` 2/2 pass; CI set (`tests/test_laws.py tests/fe -m "not slow"`):
  174 passed, 7 deselected (login node, 870 s).

### Runtime [D]

- Array 45977028: **561.6 core-hours** (one pinned thread per task, Negishi `cpu`, a0xx nodes), 1182
  forward + sensitivity evaluations (θ has 3 parameters): median 1593 s per evaluation (range 777–7231 s;
  median 9 cutbacks per run, max 184). Starts that reached the best minimum by a clean stop: median 9
  evaluations (6–29), median 3.9 h wall (1.8–19.3 h).
- Energy runs 47039548: 8 × 10–12.6 min, 1 thread (≈ 1.6 core-hours).
- No ABAQUS runs.

### Gain

- [D] A real cross-solver inversion (ABAQUS data, tslid.fe model, own adaptive schedule per evaluation)
  recovers (σ_c, G_c, α) noise-free to |Δ ln σ_c| ≤ 3e-4, |Δ ln G_c| ≤ 7.1e-4 (pre-peak) / 1.3e-5 (full),
  |Δα| ≤ 0.27 (`as_s40_a7` pre-peak) / ≤ 0.013 (all others).
- [D] The remaining error is the linearized solver-mismatch bias, predicted to within 17 % in the worst
  parameter and ≤ 6 % in the other 23 of 24. The S5a Jacobian and the linear error model are thus validated in
  an actual inversion, not only against finite differences (prerequisite of I1b and I2).
- [D] Size of the solver-mismatch bias relative to the noise: bias / CRB sd ≤ 0.10 at s = 1e-3 P_peak
  (worst: `sw_s40` full, ln G_c and α). Since the CRB scales with s, the bias equals one CRB sd at
  s* = 1e-3 × bias/CRB: s* = 1.0e-4 P_peak for `sw_s40` full, 0.5–0.7e-4 for the other full-window
  cases, 2–3e-5 for the pre-peak windows. [I] Below s ≈ 1e-4 P_peak the cross-solver bias is no longer
  negligible next to the noise; the I1b Monte Carlo at s = 1e-4 should show a mean offset of order one
  CRB sd for `sw_s40` full.
- [D] The full window determines G_c 33–380× better than the pre-peak window (CRB sd of ln G_c at
  s = 1e-3: 1.2e-4 vs 4.0e-3 – 4.7e-2); σ_c 1.3–3.1× better; α 2–67× better. In the pre-peak window
  α = 7 is practically unidentifiable (CRB sd 17 at s = 1e-3; equal-misfit starts 0.12 apart in α)
  [I: consistent with H3 and the D18 weak line; the tail of a convex α = 7 law carries little traction
  before the peak].
- [D] The multi-start ensemble found no second point with comparable misfit (except the pre-peak α
  valley of `as_s40_a7`), but 22 of 64 starts do not reach the best minimum within 30 evaluations; all
  of these started at low G_c or after a large E2 projection, or ended at a box bound. Whether their
  end points are local minima is undetermined.

### Cost / limitations

- Same mesh node for node (same-mesh inverse crime not addressed until I1c); noise-free.
- The CRB numbers use the assumed s = 1e-3 P_peak, independent Gaussian noise; S5c/D30: λ_min carries
  ~10 % discretization uncertainty.
- The bias prediction is linear at θ_true; it is checked only where the bias is small (as here).
- The "stalled at the bound" starts are not proven non-stationary.
- Robustness of the optimizer: 22/64 starts did not reach the minimum; the 20 failing ones with large
  misfit took 324 of the 561.6 core-hours (median 16.9 h each vs 3.9 h for converging starts).
- The G_c search box differs from D9's range (above); to be confirmed (D37, proposed).

### Unexpected results

1. Starts s1 and s3 fail in every case (low initial G_c; s1 also heavily projected at the start; E2
   cap and α = −5 bound active together). At the three bound-stalled points J is non-smooth (gain
   ratios −27 … −4900 for tiny steps, J scatter ~2000 at near-identical θ, cutbacks 28–44). Cause not
   established (§3 not completed within this job): schedule/cutback noise near φ_e = ½, α = −5 is the
   leading hypothesis; a snap-back has not been excluded. Not re-run (PHYSICS_GATES §2).
2. `as_s40_a7` pre-peak: the identified law differs post-peak from the truth by up to 5.7e-4 P_peak;
   explained by its G_c bias (G4 above).

### Open items

- **User decisions (STOP):** (1) the G_c box (D9 [0.1, 0.4] vs the used [0.1, 0.8]) and the σ_c lower
  bound (constant 10 vs D12); if D9 is kept, which I1a runs to repeat; (2) E2 handling (projection incl.
  start points vs reject vs step back along the step); (3) whether "30 iterations" means 30 evaluations
  or 30 accepted steps.
- §3 investigation of the non-smooth J at the stalled corner points: a projected-gradient / J-scan at
  one of them (e.g. `as_s40_a7` prepeak s1 end point), and whether cutback variation explains the J scatter.
- I1b–I1d (next request stop). For I1b, starting from the noise-free θ̂ (as the request says) avoids
  the globalization failures seen here; I1d's bilinear fits start from LHS points and may need the
  same attention (budget, low-G_c starts) — to be decided with the user, not changed here.
