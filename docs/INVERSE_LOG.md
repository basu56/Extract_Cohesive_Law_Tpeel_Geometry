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
| I1a noise-free recovery, bias prediction | not started | | | |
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
