# Inverse log — parametric inversion and identifiability maps

One entry per sub-step (I1a, I1b, …), in the same format as `docs/SOLVER_LOG.md`. Write it when
the sub-step's exit criteria are met, or when it is abandoned or changed. **Never edit an old
entry**; add dated corrections under it.

Labels: [D] demonstrated, [H] hypothesis, [I] interpretation. Noise levels are **assumed**
unless stated otherwise.

## Running summary

| Step | Status | Key result | Runtime / core-hours | Gain (one line) |
|---|---|---|---|---|
| I0 energy-balance baseline | done 2026-12-03 (D33) | plateau G_c +0.40…+0.66 % (NLGEOM 0.5 %); σ_c, α not determined; G0(a0)/G_c 0.63–0.97 | ≈ 3.4 core-h, no ABAQUS | baseline: G∞ recovers G_c, not strength or shape |
| I1a noise-free recovery, bias prediction | done 2026-12-04 (D37); review round 3 PASS | σ_c, G_c, α recovered noise-free (|Δln G_c| ≤ 7.1e-4); solver-mismatch bias predicted within 20 % in 24/24; 16/16 s1/s3 reruns reach the best minimum | ≈ 771 core-h (561.6 array + 201 rerun + 8.6 other), no ABAQUS | the S5a Jacobian and linear bias model hold in a real cross-solver inversion |
| I1b Monte Carlo vs Cramér–Rao | not started | | | |
| I1c finer-mesh truth | not started | | | |
| I1d bilinear model-form error | not started | | | |
| I2.0 support parameter, L² metric | not started | | | |
| I2a map at `sw_s40` | not started | | | |
| I2b twin laws (nonlinear) | not started | | | |
| I2c map vs ℓ_cz/H | not started | | | |
| I2d extra observable | not started | | | |

## Entry template

```markdown
## Ix — <title> — <date> — commit <hash>

**Built.** Code, scripts, tests (files).

**Verification.** Each gate with its threshold and measured value, [D]. Failed or partial gates
are listed here too.

**Runtime.** Wall time and core-hours; hardware; number of forward runs.

**Gain.** What we now know that we did not know before, stated concretely.

**Cost / limitations.** Assumptions (noise model, window, threshold choices), what is local or
linear, what is not yet tested.

**Open items.** Carried to the next step.
```

<!-- Entries start below this line. Newest at the bottom. -->

## I0 — Energy-balance baseline — 2026-12-03 — commits 8ed8a69 (runs), e90bced (analysis)

**Built.**
- `src/tslid/analysis/energy_balance.py`: Gross–Srawley fit (relative least squares; κ, C₀ linear,
  γ by bounded 1-D search plus polish), `Calibration` (pchip, C′ from pchip or fit, vectorised pchip
  inverse with out-of-range flags, never clipped), `g_inf`.
- `tests/analysis/test_energy_balance.py`, 9 tests: the fit recovers a known cubic, inverse ∘ forward
  = identity, out-of-range flags, beam-theory G, rejection of a non-monotone table.
- `scripts/inverse/i0_calibrate.py`: build / solve / fit, plus the NLGEOM elastic diagnostic.
- `scripts/inverse/i0_apply.py`: records, plateau, G0, Δℓ_eff, dissipation check, pairs,
  large-displacement variant, figures.
- `scripts/inverse/run_i0.sh`: SLURM.

Calibration decks: `build_tpeel_inp.py --law elastic` with every parameter of `sw_s40` except a0, job,
n_inc and delta.
- a0 = 18, 20, …, 66 (25 decks). Same mesh rules, H, t, W, L, E, ν; NLGEOM YES as in production.
- The interface is `*Elastic, type=TRACTION` K0 = 8500 in normal and shear, with no damage card. That
  is the elastic part of the production layer, never damaged.
- It applies to the calibration only. No high-σ_c law is used: it would violate E2.
- Deck metadata: `decks/*.json`. The .inp files (1.7 MB each) are on scratch and regenerable with
  `i0_calibrate.py build`.

**Verification.**
| check | threshold | measured |
|---|---|---|
| unit tests (`tests/analysis`) | pass | 9/9 [D] |
| linearity C(2e-4)/C(1e-4) − 1 | ≤ 1e-4 [H] | max 2.0e-5 (a = 18) [D] |
| Newton convergence, 25 decks × 36 levels (rtol 1e-10) | all | 900/900 [D] |
| elastic energy consistency P = dU/du (central difference, 0.05 mm levels) | — | ≤ 1.7e-3 (difference-limited); W_ext − U ≤ 1.1e-3 (trapezoid) [D] |
| G_NL vs linear G at u = 1e-4 (same stencil) | → 1 | 1 + ≤ 1.2e-5 [D]. Checks the code only: in the linear limit U = Pu/2, so this is nearly tautological |
| fit of C(a) | rms ~1 % [H] | κ = 1.0065, γ = 1.278 (3.010 from the load line), C₀ = 8.26e-5 mm/N; rms 0.35 %, max 1.49 % [D] |
| C′ vs central difference of the table (interior nodes) | pick smaller | fit rms 2.0 %, max 9.2 %; **pchip rms 0.35 %, max 0.71 % → pchip** [D]. The CD reference's own truncation is 0.03–0.26 %. Fit vs pchip, dense: rms 3.0 %, max 17.5 % |
| G3/E6 independent check (dissipation rate vs a_tip) | 2 % | 0.9789–0.9997 [D] (= S4a E6, `as_s21_a7` −2.1 %, D27) |
| G4 plateau G∞ = G_c | ~1–2 % [H] | +0.40 … +0.66 % (linear); −0.07 … +0.14 % after the NLGEOM factor; −0.10 … +0.13 % (large-displacement variant) [D] |
| G5 plateau vs floor (solver 2 × 0.04 % in G for same-ℓ comparisons; estimator 0.43 % rms-based / 0.79 % max-based for different ℓ, D33) | — | the mean ≈ 0.5 % offset is explained by NLGEOM. The law-dependent 0.21 % spread is a same-ℓ comparison (common-interval test): above the solver floor; mechanism open [H] (§ Unexpected 1, § Point A test, § Common-interval test). Plateau pair differences ≤ 0.06 %, below the solver floor [D] |
| ABAQUS vs tslid.fe records | ≤ 1e-3 [H] | plateau 1.7e-4, G0(a0) 1.6e-4, G0(ℓ_inv) 3.0e-4, ℓ_peak 2.1e-3 mm, Δℓ_eff 0.017 mm [D] |
| inversion out of range | report | steady range 0 frames; analysis window 38–93 (ABAQUS) / 41–96 (tslid) frames per record below C(18), all before the peak; 0 above C(66) inside the window, but 106–147 frames per record above C(66) after it (end-of-ligament failure; outside every estimator) [D] |
| sensitivity of the plateau to the C′ representation (not-a-knot spline instead of pchip) | — | ≤ 1.5e-4 [D] (`scripts/inverse/i0_sensitivity.py` → `i0_sensitivity.csv`, as the two rows below) |
| sensitivity of G0(a0) to C′ at the table end (spline vs pchip at a = 18) | — | +0.84 % [D]; the fit gives −2.5 % (reviewer) |
| NLGEOM factor with the path restricted to ℓ_LD < 54 mm (19–30 % of steady frames have ℓ_LD ≥ 54) | — | changes the median factor by ≤ 5.6e-5 and the corrected plateau by ≤ 2.0e-4 [D] |

**Runtime.** Calibration: 25 SLURM tasks (array 47041969), 1 thread each, 2.6 GB.
- Solver 275–485 s per deck, 8558 s in total (2.4 core-h).
- Analysis: job 47044268 (75 s, before the stencil fix) and job 47044493 (1167 s; the per-frame
  large-displacement inversion dominates).
- Total ≈ 3.4 core-h. No ABAQUS runs.

**Gain.**
- [D] The baseline numbers for the paper: what the energy balance returns for each law (table below).
- [D] The energy balance on this T-peel needs a large-displacement correction of ≈ 0.5 % in G. The
  inverted crack length is ≈ 0.4 mm short under a linear compliance calibration.
- [D] The initiation bias grows from 3 % to 37 % (G0(a0)) as ℓ_cz/H grows from 0.17 to 2.3.

**Cost / limitations.**
- One G_c (0.40); a0 = 18; noise-free records.
- G0 is the value at the sampled peak frame (±1 increment shown as the floor).
- The NLGEOM correction comes from an elastic structure with a sharp crack, applied at the
  large-displacement effective length ℓ_LD [I].
- C′ from a pchip on 2 mm spacing (accuracy ≈ 0.35 % rms against the central difference).
- The large-displacement variant uses G_NL from 2 mm a-differences of the strain energy, corrected by the
  stencil factor measured on the linear model (0.35–1.7 %). That factor is normalised by the pchip
  linear C′.
  - So the large-displacement route and the "/ NLGEOM" route share the pchip scale. They are **not
    independent** confirmations, and an error in pchip C′ would not show in either.
  - The bound used instead is the C′-representation sensitivity (≤ 1.5e-4 on the plateau).
  - No independent error bound on the NLGEOM factor itself exists.

**Open items.**
- `TSLID_ARCHIVE` is not set (D33 item 3): the scratch outputs are listed in `MANIFEST.tsv` with
  checksums but not archived (user to set the Depot path, DATA_POLICY).
- The E6 steady range by the broken tip (D27): see Unexpected 2.
- The law-to-law spread of the corrected plateau (0.21 %, above the same-ℓ solver floor): mechanism open
  [H]. Not the non-steady zone in the 1/r form (§ Point A test), not the sampling of different ℓ ranges
  (§ Common-interval test).
- The method/elastic ratio leaves [1, 1.014] for a ≥ 54 mm (0.968–1.008 over a = 54–64, u ≤ 1.6).
  Open, not investigated (D33 item 6): near the end of the ligament (≤ 22 mm left), partly inside the steady range
  (a_tip ≤ 61.2). The steady-path median (1.005) uses it there.

**Addendum at merge (D33), 2026-12-03.** Details: `results/inverse/I0_energy_balance/README.md`
(§ Point A test, § Common-interval test, § Matched pairs).
- [D] Plateau law-to-law spread after the NLGEOM factor: 0.21 % (common ℓ_inv interval 34.70–57.86 mm:
  0.216 %), above the same-ℓ solver floor 0.08 %. [H] Mechanism open; rejected: NLGEOM factor,
  non-steady zone in the 1/r form (predicts 2.4 %), different ℓ ranges.
- [D] G∞ vs dissipation per dℓ_inv agrees to 0.03 %, but largely as an Irwin–Kies identity (≤ 9e-5);
  not evidence about the mechanism.
- Floors (D33): estimator 0.43 % / 0.79 % for G∞ at different ℓ; 0.08 % solver floor at the same ℓ;
  ±1-increment peak-picking floor reported beside D16 for G0.
- [D] The request's [H] on matched pairs is refuted: G0(ℓ_inv) differs above every floor in 8/12
  pairs. [I] The balance maps u_peak to an effective length, not to σ_c or α.
- Physics review: 4 rounds (round 4 authorised by the user; its FLAG resolved by the D33 floor
  amendment). Tag `checkpoint/i0-20261203`.

## I1a — noise-free cross-solver recovery and the solver-mismatch bias — 2026-12-03 (merged 2026-12-04) — branch `i1`, last result commit c99ceed

**Review: round 1 FLAG** (physics-reviewer: D9 bound change without approval; E2 by projection;
"not minima" / "optimizer property" claims not supported; README errors, now corrected below). The
user decided the open items on 2026-12-03 (D37, `results/inverse/I1_parametric/README.md` Settings); D37 (2) rerun and D37 (4) J-scan done
(below). **Round 2 FLAG** (`results/inverse/I1_parametric/reviews/I1a_round2.md`): (1) over-claimed J-scan statement, (2) "6 of 8" →
7 of 8, (3) E2-backtracking stops mislabelled as converged in `gauss_newton.py`. All three fixed in
this README and the code. **Round 3 PASS** (`results/inverse/I1_parametric/reviews/I1a_round3.md`), authorized by the user as an
exception to the two-round limit (D37 (5), `results/inverse/I1_parametric/APPROVAL_REQUEST.md`). Round 1: `results/inverse/I1_parametric/reviews/I1a_round1.md`.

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
  20 %. No case needed the 1e-4 absolute clause. (`results/inverse/I1_parametric/i1a_bias.csv`, `results/inverse/I1_parametric/i1a_bias.png`)
  Evaluated with the D37 search box (G_c ∈ [0.1, 0.8]); 7 of the 8 best θ̂ have G_c slightly above
  the D9 generation range, which D37 allows.
- **Multi-start (request I1a.3)** [D] (`results/inverse/I1_parametric/i1a_starts.csv`, `i1a.png`):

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
    **non-smooth at these corner points** (φ_e = ½ and α = −5 together). The adaptive-schedule
    hypothesis was tested by the D37 (4) J-scan: the non-smoothness persists with a replayed schedule
    (`results/inverse/I1_parametric/README.md` D37 (4); at 7 of 9 points the replay may have run the same increments as the adaptive run inside the
    window, so the test is weak there), and its cause is not established. The xtol stops there are damping artefacts, not
    stationarity. Listed under Unexpected results.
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
    is **not shown** for the I1a end points themselves; the non-smooth J at the corner points (above)
    is an alternative or additional cause. The D37 (2) rerun (README) bears on it [D]: from redrawn
    admissible starts, one of them again at low G_c (s1: G_c 0.145, φ_e 0.073) and one near the cap
    (s3: φ_e 0.476), all 16 converge to the best minimum in ≤ 15 evaluations. So low initial G_c alone
    does not cause failure; [I] the projection onto the cap at the start is the more likely trigger.
- **G1** [D]: θ̂ reported with window; the assumed noise level is stated with every CRB number.
  K = 8500 MPa/mm is the deck value, an assumed input (D32), not identified.
- **G2 PASS (admissibility); handling decided by D37** [D] (`results/inverse/I1_parametric/i1a_g2.csv`): all 1182 logged iterates (accepted and rejected) have φ_e ≤ 0.5
  (max 0.5 − 1e-9 on the cap) and lie inside the box; 0 failed forward runs. E1/E3 hold by
  construction for the α family (closed-form G_c; the builder re-checks E1–E3 for the θ̂ decks).
  In I1a admissibility was obtained by projection (legacy, retired by D37 (2)); E2 is inactive at all
  eight θ̂ (README Settings). The D37 rerun: all 16 × (9–15) evaluated points admissible without projection,
  0 backtracking halvings needed.
- **G3 PASS** [D] (`results/inverse/I1_parametric/i1a_energy.csv`, SLURM 47039548): at all 8 identified laws, D26 front window:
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
- **G6** [D]: only the binned P(δ) enters the misfit. ℓ_cz in `results/inverse/I1_parametric/i1a_energy.csv` is simulation-only
  information.
- **Deterministic rerun (V2, D40)** [D]: J-scan point 6 (SLURM 47041338, det_env, 1 thread, code
  2c7d84a with the D37 optimizer and the schedule-replay change in `forward.py`) is the I1a end point of
  `as_s40_a7` prepeak s1 (array 45977028, code 34918d7). J = 474527.41446325695 in both, bitwise, with
  the same 928 increments and 40 cutbacks. So the forward model is unchanged by the D37 code and the
  det_env evaluation is reproducible. The D37 rerun (multi-thread, no det_env) reproduces all eight
  I1a θ̂ to max |Δθ| ≤ 6.5e-6 (not bitwise).
- **Tests** [D] (SLURM 47061543, merge candidate rebased on main, commit 296d09a): `pytest tests -m "not slow"`
  188 passed, 7 deselected (610 s); system-python `tests/test_laws.py` 11 tests OK.
  Before: (SLURM 47057193, code with the round-2 fix): `tests/test_laws.py tests/fe tests/inverse -m "not slow"` 177 passed, 7 deselected (865 s). Earlier, I1a code: CI set (`tests/test_laws.py tests/fe -m "not slow"`):
  174 passed, 7 deselected (login node, 870 s).

### Runtime [D]

- Array 45977028: **561.6 core-hours** (one pinned thread per task, Negishi `cpu`, a0xx nodes), 1182
  forward + sensitivity evaluations (θ has 3 parameters): median 1593 s per evaluation (range 777–7231 s;
  median 9 cutbacks per run, max 184). Starts that reached the best minimum by a clean stop: median 9
  evaluations (6–29), median 3.9 h wall (1.8–19.3 h).
- Energy runs 47039548: 8 × 10–12.6 min, 1 thread (≈ 1.6 core-hours).
- D37 J-scan 47041338/47041339: 18 × 20–36 min (≈ 7 core-hours allocated). D37 rerun 47041350/47041676:
  16 × 2.1–5.6 h, 201 core-hours allocated (4 CPUs per task).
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
  end points are local minima is undetermined. With the D37 handling (admissible redrawn starts, E2 by
  backtracking, 30 accepted / 60 evaluations) the 16 reruns of the failing starts s1/s3 all reach the
  best minimum in 9–15 evaluations, i.e. no evidence of a second minimum from those starts.

### Cost / limitations

- Same mesh node for node (same-mesh inverse crime not addressed until I1c); noise-free.
- The CRB numbers use the assumed s = 1e-3 P_peak, independent Gaussian noise; S5c/D30: λ_min carries
  ~10 % discretization uncertainty.
- The bias prediction is linear at θ_true; it is checked only where the bias is small (as here).
- The "stalled at the bound" starts are not proven non-stationary.
- Robustness of the optimizer (I1a array, projection, 30 evaluations): 22/64 starts did not reach the
  minimum; the 20 failing ones with large misfit took 324 of the 561.6 core-hours (median 16.9 h each vs
  3.9 h for converging starts). D37 rerun: 16/16 of s1/s3 converge. s0 was not rerun (raw φ_e 0.504
  would also be redrawn under D37); the other I1a starts were admissible and are unaffected.
- The D37 rerun used redrawn start points (not the I1a s1/s3 points) and multi-thread MKL without
  det_env; the E2 backtracking was never triggered in production, only in the unit test.
- The G_c search box differs from D9's generation range by design (D37 (1): search box ⊇ generation range).

### Unexpected results

1. In I1a, starts s1 and s3 fail in every case (s1 heavily projected at the start; E2 cap and α = −5
   bound active together). With the D37 handling, the redrawn s1/s3 converge in all 16 runs. At the three bound-stalled points J is non-smooth (gain
   ratios −27 … −4900 for tiny steps, J scatter ~2000 at near-identical θ, cutbacks 28–44). D37 (4)
   J-scan: **the non-smoothness persists with a replayed schedule**. Whether the adaptive schedule
   contributes is not settled: inside the window the replay demonstrably differed from the adaptive run
   at only 2 of 9 points, and where the increments and cutbacks fell was not recorded. The dips sit in
   the last ~13 bins of the pre-peak window,
   past this law's own peak. Cause not established [H: discrete softening events of this most brittle
   admissible law; global snap-back not excluded].
2. `as_s40_a7` pre-peak: the identified law differs post-peak from the truth by up to 5.7e-4 P_peak;
   explained by its G_c bias (G4 above).

### Open items

- Decided by the user (D37, Settings): box, E2 handling, stopping rules. D37 (4) J-scan: done
  (non-smoothness persists with a replayed schedule; cause open). D37 (2) s1/s3 rerun: done, 16/16 reach the best minimum.
- Cause of the non-smooth J at the stalled corner points (near φ_e = ½, α = −5): open (not further
  investigated; D37 (4) asked for one targeted check).
- An optimum on the E2 cap is not reachable by shortening along the step (backtracking); such stops are
  now labelled E2-blocked, not converged. Open for any fit where E2 can bind (I1b noisy fits, I1d).
- Note (round 3): the trial that triggers an xtol stop is not evaluated, so its halvings are not in the
  logs; that the 16 reruns are unaffected follows from φ_e(θ̂) ≤ 0.24 and a relative step < 1e-6 [D].
- I1b–I1d (next request stop; I1b paused by D38, I1d reframed by D38). For I1b, starting from the noise-free θ̂ (as the request says) avoids
  the globalization failures seen here; I1d's bilinear fits start from LHS points and may need the
  same attention (budget, low-G_c starts) — to be decided with the user, not changed here.
