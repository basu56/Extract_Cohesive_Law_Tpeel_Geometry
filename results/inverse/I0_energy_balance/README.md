# I0 — Energy-balance baseline on synthetic records (D33)

Request `docs/requests/I0_ENERGY_BALANCE_BASELINE.md`; plan `PLAN.md`. Units mm–N–MPa, G in N/mm.
Labels: [D] demonstrated by our runs, [H] hypothesis, [I] interpretation. Every reading of ℓ_cz, the
traction-free tip a_tip or the σ_c front is **simulation-only** (G6) and is used for interpretation.

The energy balance gives G∞ = P² C′(ℓ)/(2W), an energy release rate **of the specimen** (D32). It is
not a traction–separation law and nothing below calls it a fracture constitutive law.

## Status

The job stopped once without merge (PHYSICS_GATES §3.6, review point A). The user decided (D33):
1. Test one mechanism for point A from existing outputs, the non-steady zone. Result: **not
   reproduced**, so the spread stays an open [H] (§ Point A test).
2. The ±1-increment peak-picking floor is accepted as a reported diagnostic, always shown next to the
   planned D16 floor.
3. `TSLID_ARCHIVE` is not set: MANIFEST.tsv stays as is (open item).

Further user decisions (D33, after review round 3):
4. Common-interval check of the spread, and an explicit estimator floor for G∞ used in G5
   (§ Common-interval test). Result: the spread is **unchanged** on a common ℓ_inv interval
   (0.216 % vs 0.209 %). The common-interval test rules out the "different ℓ ranges" mechanism, so
   that label is **not** applied (see the section). Floors, as amended by the user after review
   round 4: the estimator floor 0.43 % / 0.79 % applies to G∞ comparisons at different ℓ (e.g. the
   G0(ℓ_inv) pairs); comparisons at the same ℓ use the 0.08 % solver floor, because the C′ error
   cancels there. The spread is above that floor: an above-floor law-dependent difference with an
   open mechanism [H].
5. Matched pairs: the request's [H] (same G0(ℓ_inv) within the floor) is refuted. Recorded as a finding
   (§ Matched pairs).
6. The a ≥ 54 mm method ratio stays an open item, not investigated.
7. A fourth review round is authorised as an exception to the two-round limit.

Physics review: round 1 FLAG; round 2 PASS with three corrections, all applied; round 3 (point A test)
FLAG on two statements of the point A section (one circular [H], one misattributed [I]) and three stale
entries. All are corrected below; the numbers were confirmed. Round 4 (authorised by the user, D33 item
7): **FLAG**, one item. The refusal of the "different ℓ ranges" label is confirmed (frame weighting does
not change the spread: 0.216–0.242 %; at a single ℓ the law-to-law spread is 0.10–0.48 %, median
0.26 %). But the [D] "below the estimator floor, so not a resolvable law-to-law difference of G∞"
contradicts the test: at a common ℓ the C′ error that makes up the 0.43 % floor cancels, so the
applicable floor is the 0.08 % solver floor and the spread (≈ 0.1 % in P at the same compliance) is
above it. The user adopted the recommendation (estimator floor for different ℓ, solver floor for the
same ℓ; D33 item 4 amended) and the statement was corrected in the Statement, the G5 row, Open items,
Unexpected 1 and the Common-interval test. Merged on the user's instruction.

## Statement (one paragraph)

[D] Applied to the 21 laws at G_c = 0.40 N/mm, the macroscopic energy balance recovers G_c from the
propagation branch. With the linear compliance calibration the plateau is G∞/G_c = 1.0040–1.0066. The
p10–p90 range within a record is ≤ 0.27 %, and the matched pairs differ by ≤ 0.06 %.
[D] The mean offset (≈ 0.5 %) is the geometric nonlinearity of the T-peel, which the linear calibration
cannot represent (load applied at the top of a rotating 15.4 mm leg). The method applied to the elastic
NLGEOM specimen overestimates the elastic G by a factor 1.0050 (±1e-4 across laws) along the records'
steady paths. Removing that factor leaves −0.07 … +0.14 %.
[D] The remaining law-to-law spread (0.21 %) rises with ℓ_cz/H. It persists unchanged (0.216 %) when
every law is evaluated over the same ℓ_inv interval, where the C′ error cancels; there the applicable
floor is the 0.08 % solver floor, and the spread is above it (§ Common-interval test). It is a
law-dependent difference in P (≈ 0.1 %) at the same compliance.
[H] Its mechanism is open. Tested and rejected: the NLGEOM factor (the same for every law), the
non-steady zone in the 1/r form (predicts 2.4 %, observed 0.21 %) and the sampling of different ℓ
ranges (common-interval test). Still possible: a finite-zone bias of P²C′/(2W) and a σ_c/α effect on
the post-peak load (G4 → PHYSICS_GATES §3, open).
[D] The energy balance does not determine σ_c or α. Its outputs are G_c (plateau) and functions of the
peak point (P_peak, u_peak) of the record:
- G0(a0)/G_c = 0.63–0.97 (±≈1 % from C′ at the table end, a0 = 18): the initiation estimate at the
  notch length is biased low by the cohesive zone, by 3 % (ℓ_cz/H 0.17) to 37 % (2.3). It falls with
  ℓ_cz/H overall but not strictly: at similar ℓ_cz/H it depends on σ_c and α (e.g. 0.952 at 0.308
  vs 0.948 at 0.265);
- with the compliance-inverted length, G0(ℓ_inv)/G_c = 0.875–1.001 (±0.6–1.4 % peak-picking floor).
  It is still 7–13 % low for the long-tail laws (α ≥ 5).
[D] For matched-peak pairs, G0(a0) differs by (1 + ΔP_peak)² − 1 ≈ 2ΔP_peak. G0(ℓ_inv) differs by
0.25–6.3 %, because their u_peak differs:
- all 12 pairs exceed the planned D16 floor (0.08 %);
- 8 of 12 exceed the ±1-increment peak-picking floor (0.76–1.38 %), which was added after the first
  analysis run (see Deviations).
[I] That difference is information already in the raw record (u_peak). The energy balance maps it to an
effective crack length, not to σ_c or α. Turning it into strength and shape needs the cohesive model.
[D] The effective crack length leads the traction-free tip by Δℓ_eff = 0.12–0.77 ℓ_cz (linear
calibration) or 0.41–0.82 ℓ_cz (large-displacement variant). It is larger for longer zones but not a
function of ℓ_cz/H alone: at fixed ℓ_cz/H it rises with α (e.g. 0.61 for σ_c 40, α 3 at ℓ_cz/H 0.69 vs
0.41 for σ_c 21, α −3 at 0.77), which is shape information. The linear value is biased short by
0.43–0.45 mm (NLGEOM).

## Log entry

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

## The table (I0.3) — ABAQUS truths, ordered by ℓ_cz/H

Columns:
- plateau error = median G∞/G_c − 1 over the steady range (D26 window, a_tip ∈ [a0 + 5, L − 15]);
- "/ NLGEOM" divides G∞ frame by frame by the method/elastic ratio at (ℓ_LD, u);
- "LD" is the large-displacement variant;
- G0 is evaluated at the peak frame;
- Δℓ_eff = ℓ_inv − a_tip, steady median (simulation-only reference);
- dissipation rate = slope of ALLDMD + ALLVD + ALLCD against a_tip / (G_c W).

The full set is in `i0_table.csv` and `i0_records.csv`; the tslid.fe records give the same numbers to
≤ 3e-4.

| law | σ_c | α | ℓ_cz/H | plateau err % (linear) | plateau err % / NLGEOM | LD plateau err % | G0(a0)/G_c | G0(ℓ_inv)/G_c ± 1 incr | Δℓ_eff/ℓ_cz | LD Δℓ_eff/ℓ_cz | dissipation rate / (G_c W) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| sw_s58 | 58 | 0 | 0.170 | +0.40 | -0.07 | -0.09 | 0.974 | 0.996 ± 0.011 | 0.12 | 0.53 | 0.9997 |
| sw_s55 | 55 | 0 | 0.203 | +0.42 | -0.06 | -0.10 | 0.966 | 0.992 ± 0.013 | 0.19 | 0.53 | 0.9996 |
| sw_s50 | 50 | 0 | 0.265 | +0.42 | -0.06 | -0.09 | 0.948 | 0.991 ± 0.012 | 0.28 | 0.54 | 0.9993 |
| as_s40_am3 | 40 | -3 | 0.308 | +0.44 | -0.05 | -0.06 | 0.952 | 0.993 ± 0.014 | 0.18 | 0.41 | 0.9995 |
| sw_s45 | 45 | 0 | 0.338 | +0.43 | -0.05 | -0.07 | 0.928 | 0.997 ± 0.010 | 0.34 | 0.55 | 0.9990 |
| as_s40_am1p5 | 40 | -1.5 | 0.351 | +0.43 | -0.05 | -0.06 | 0.934 | 1.001 ± 0.010 | 0.28 | 0.47 | 0.9992 |
| sw_s40 | 40 | 0 | 0.425 | +0.44 | -0.04 | -0.07 | 0.905 | 0.998 ± 0.008 | 0.39 | 0.55 | 0.9987 |
| sw_s35 | 35 | 0 | 0.531 | +0.46 | -0.03 | -0.05 | 0.877 | 0.994 ± 0.008 | 0.43 | 0.56 | 0.9982 |
| as_s40_a1p5 | 40 | 1.5 | 0.540 | +0.45 | -0.03 | -0.06 | 0.866 | 0.979 ± 0.008 | 0.51 | 0.63 | 0.9977 |
| sw_s30 | 30 | 0 | 0.661 | +0.48 | -0.01 | -0.03 | 0.843 | 0.982 ± 0.008 | 0.47 | 0.57 | 0.9976 |
| as_s40_a3 | 40 | 3 | 0.692 | +0.46 | -0.02 | -0.05 | 0.831 | 0.960 ± 0.007 | 0.61 | 0.71 | 0.9963 |
| as_s21_am3 | 21 | -3 | 0.772 | +0.52 | +0.02 | +0.01 | 0.832 | 0.995 ± 0.008 | 0.41 | 0.50 | 0.9978 |
| sw_s25 | 25 | 0 | 0.828 | +0.52 | +0.02 | +0.00 | 0.801 | 0.981 ± 0.008 | 0.50 | 0.58 | 0.9968 |
| as_s21_am1p5 | 21 | -1.5 | 0.859 | +0.54 | +0.03 | +0.02 | 0.802 | 0.990 ± 0.008 | 0.46 | 0.54 | 0.9971 |
| as_s40_a5 | 40 | 5 | 0.927 | +0.48 | -0.01 | -0.04 | 0.804 | 0.933 ± 0.007 | 0.70 | 0.77 | 0.9939 |
| sw_s21 | 21 | 0 | 1.003 | +0.56 | +0.05 | +0.04 | 0.759 | 0.979 ± 0.007 | 0.52 | 0.59 | 0.9959 |
| as_s40_a7 | 40 | 7 | 1.165 | +0.48 | -0.01 | -0.03 | 0.796 | 0.927 ± 0.007 | 0.76 | 0.82 | 0.9910 |
| as_s21_a1p5 | 21 | 1.5 | 1.215 | +0.59 | +0.08 | +0.07 | 0.708 | 0.957 ± 0.006 | 0.59 | 0.65 | 0.9938 |
| as_s21_a3 | 21 | 3 | 1.486 | +0.62 | +0.11 | +0.10 | 0.666 | 0.920 ± 0.006 | 0.66 | 0.71 | 0.9907 |
| as_s21_a5 | 21 | 5 | 1.890 | +0.65 | +0.13 | +0.13 | 0.637 | 0.888 ± 0.006 | 0.73 | 0.76 | 0.9852 |
| as_s21_a7 | 21 | 7 | 2.289 | +0.66 | +0.14 | +0.13 | 0.629 | 0.875 ± 0.006 | 0.77 | 0.80 | 0.9789 |

(`as_s40_a0` and `as_s21_a0` repeat `sw_s40` and `sw_s21`; their rows are identical and are in
`i0_records.csv`.)

**Figure** `i0.pdf` (vector, fonttype 42) / `i0.png`.
- Markers are the synthetic measurements: G0(a0), G0(ℓ_inv) with the ±1-increment floor, and the
  plateau.
- The line is the input G_c. Dotted lines join the D18 matched-peak pairs.
- x is ℓ_cz/H (simulation-only).
- One message: the plateau sits on G_c for every law, while the initiation estimate falls away from G_c
  as the zone grows.

Supplementary `i0_nl_elastic.pdf`: the method applied to the elastic NLGEOM calibration runs.
- ℓ_inv − a grows with u.
- G_method/G_NL stays within 1.000–1.014 for a = 22–52 mm (a = 18 is off the table; a = 66 uses the
  one-sided stencil).

## Matched pairs (I0.2.4) — `i0_pairs.csv`

Floor in G: 0.08 % (2 × 0.04 % in P, D16). For G0(ℓ_inv), also the ±1-increment peak floor (0.76–1.38 %).

| pair | source | ΔP_peak | Δ plateau | ΔG0(a0) | ΔG0(ℓ_inv) | G0(ℓ_inv) floor |
|---|---|---|---|---|---|---|
| sw_s25 vs as_s21_am1p5 (D17 example) | D18 | +0.10 % | +0.019 % | +0.21 % | +0.91 % | 0.85 % |
| sw_s25 vs as_s40_a5 | D18 | +0.21 % | −0.040 % | +0.42 % | −4.87 % | 0.85 % |
| sw_s25 vs as_s40_a7 | D18 | −0.29 % | −0.033 % | −0.57 % | −5.49 % | 0.85 % |
| sw_s30 vs as_s21_am3 | D18 | −0.64 % | +0.039 % | −1.27 % | +1.24 % | 0.80 % |
| sw_s30 vs as_s40_a3 | D18 | −0.70 % | −0.018 % | −1.39 % | −2.27 % | 0.79 % |
| as_s21_am1p5 vs as_s40_a5 | ΔP < 0.5 % | +0.11 % | −0.059 % | +0.21 % | −5.73 % | 0.84 % |
| as_s21_am1p5 vs as_s40_a7 | ΔP < 0.5 % | −0.39 % | −0.052 % | −0.78 % | −6.35 % | 0.84 % |
| as_s21_am3 vs as_s40_a3 | ΔP < 0.5 % | −0.06 % | −0.057 % | −0.13 % | −3.47 % | 0.80 % |
| as_s40_a5 vs as_s40_a7 | ΔP < 0.5 % | −0.50 % | +0.007 % | −0.99 % | −0.65 % | 0.76 % |
| sw_s45 vs as_s40_am1p5 | ΔP < 0.5 % | +0.32 % | +0.003 % | +0.63 % | +0.37 % | 0.96 % |
| sw_s50 vs as_s40_am3 | ΔP < 0.5 % | +0.22 % | +0.022 % | +0.44 % | +0.25 % | 1.38 % |
| sw_s55 vs sw_s58 | ΔP < 0.5 % | +0.42 % | −0.012 % | +0.85 % | +0.46 % | 1.30 % |

- [D] Plateau: every pair differs by ≤ 0.059 %, below the 0.08 % floor. [H] confirmed.
- [D] G0(a0) = P_peak² C′(a0)/(2W) differs by (1 + ΔP_peak)² − 1 ≈ 2ΔP_peak, so it is above the 0.08 %
  floor whenever ΔP_peak > 0.04 %, which holds for all twelve pairs.
- [D] G0(ℓ_inv) exceeds the D16 floor in 12 of 12 pairs, the estimator floor in 10 of 12 (0.43 %) or
  8 of 12 (0.79 %), and the peak-picking floor in 8 of 12. The largest differences are where one member
  has a long tail (α ≥ 3 at σ_c 40) and the other α ≤ 0: 2.3–6.3 %. The four pairs within the 0.79 % and
  peak-picking floors are the near-sharp ones (sw_s45/as_s40_am1p5 0.37 %, sw_s50/as_s40_am3 0.25 %,
  sw_s55/sw_s58 0.46 %) and as_s40_a5/as_s40_a7 (0.65 %); only the first two are within 0.43 %.
- **Finding (D33 item 5): the request's [H] "matched pairs give the same G0(ℓ_inv) within the floor" is
  refuted** [D] for 8 of 12 pairs against every floor. [I] The energy balance separates these pairs
  through u_peak (the peak compliance, already in the raw record) and maps it to an effective crack
  length. It does not map it to σ_c or α: that needs the cohesive model.

## Unexpected results

1. **Plateau G∞ is +0.40 … +0.66 % above G_c, not equal within the floor** (G4 → PHYSICS_GATES §3).
   - Numerics.
     - The offset is the same in ABAQUS and tslid.fe (to ≤ 1.7e-4) and identical between duplicate
       laws.
     - The calibration is linear to 2e-5, and every level converged.
     - C′ comes from the pchip, which is within 0.35 % rms of the central difference, but the offset has
       one sign in all 23 records.
   - Mechanism: the secant compliance of the elastic specimen falls at first order in u.
     - Values: −2.0 % at u = 0.1 mm (a = 18); at u = 0.5 mm, −9.6 % (a = 18) and −8.2 % (a = 20).
     - The load acts at the top of the leg, which rotates with the arm (UR3 ≈ −0.008 rad at u = 0.1 mm).
       So the moment arm shortens linearly in u.
   - Targeted test, run once: apply the method to the elastic NLGEOM specimen, where a and the exact
     G_NL = −(1/W)∂U/∂a|_u are known (`nl_elastic.csv`).
     - The inverted length is 0–2.2 mm short (a = 22–62 mm, u ≤ 1.6 mm).
     - G_method/G_NL = 1.000–1.014 for a = 22–52 mm; median 1.005 along the records' steady paths.
       For a ≥ 54 it ranges 0.968–1.008 (open item).
   - Dividing it out gives −0.07 … +0.14 %. The large-displacement variant (C_sec(a, u) inversion and
     G_NL) gives −0.10 … +0.13 %. That route shares the pchip linear C′ scale through the stencil
     normalisation, so it is a consistency check, not an independent confirmation.
   - The factor is 1.0050 for every law (path median; ≤ 5.6e-5 change when the a ≥ 54 region, where the
     elastic ratio scatters 0.968–1.008, is excluded).
   - **The mean ≈ 0.5 % is explained** [D]. The law-dependent part (−0.07 … +0.14 %, rising with
     ℓ_cz/H, spread 0.21 % above the 0.08 % floor) is **not explained** by NLGEOM.
     - [H] It is a finite-zone bias of the LEFM estimator (G∞ assumes an elastic body with a sharp crack
       at ℓ_inv).
     - A σ_c/α origin is **not ruled out**. A 0.21 % spread in G∞ ∝ P² needs only ≈ 0.1 % in P.
       Post-peak P differences between laws reach 0.25 % (σ_c 40, α 7) and 1.45–2.09 % (σ_c 21, α 5–7)
       near the start of the window, falling below 0.1 % only after δ ≈ 0.48 mm
       (`results/phase1b_alpha/README.md`).
     - Matched pairs differ by ≤ 0.06 % in the plateau. The cause of the spread stays an open [H].
     - This above-floor result is not explained (PHYSICS_GATES §3.6). The non-steady-zone mechanism
       was tested on the user's request and does not reproduce it (§ Point A test). Sampling of
       different ℓ ranges is ruled out (§ Common-interval test). At the same ℓ the spread is above the
       0.08 % solver floor. It is kept as an open [H] (D33).
2. **The independent dissipation check is below 1 for long zones** (0.979 at `as_s21_a7`). The
   request expected both G∞ and the dissipation rate to equal G_c.
   - Over the steady range the zone shortens: dℓ_cz/da_tip = −0.001 … −0.028.
   - The same dissipation slope against the σ_c front is 1.0008–1.0072. The two slopes bracket 1, and
     their gap grows with dℓ_cz/da_tip.
   - [I] The deficit is the moving reference point of the check (D27 open item), not the calibration and
     not the law. This is the same E6 value as in S4a.
   - So the G∞ vs dissipation-rate comparison disagrees by 0.4–2.8 %. The disagreement comes from the
     check's reference point and from the NLGEOM factor (item 1), not from the compliance calibration.
3. **Matched-peak pairs are distinguished by G0(ℓ_inv)** (0.25–6.3 %). The request expected [H] that
   they are not; that [H] is refuted (D33 item 5, § Matched pairs).
   - Against the planned D16 floor (0.08 %), all 12 pairs differ.
   - Against the ±1-increment peak-picking floor (added after the first analysis run, see Deviations),
     8 of 12 differ.
   - G0(ℓ_inv) depends on the peak compliance u_peak/P_peak, and matched-peak pairs differ in u_peak:
     the D18 rising-branch difference, 1.7–5 % of P.
   - [I] This is not an identification of σ_c or α: the same u_peak is in the raw record. It does show
     that G0(ℓ_inv) is not a function of ℓ_cz/H alone. At ℓ_cz/H ≈ 0.9 the long-tail law (σ_c 40, α 5)
     gives 0.933 against 0.990 for σ_c 21, α −1.5.
4. **Before the peak, the inversion falls below the table** in the first 38–93 frames of each record:
   u/P < C(18), because of the NLGEOM stiffening.
   - These frames are flagged, not clipped (38–93 frames in ABAQUS records, 41–96 in tslid.fe). Where
     the inversion lies inside the table, ℓ − a0 ≥ 0.0005 mm.
   - The large-displacement inversion also leaves the table in the first 27–70 frames (u ≤ 0.13 mm),
     but only by ≤ 2.1e-5 relative to C_sec(18, u). That is within the u-interpolation of the secant
     table and the D23 NLGEOM floor (5e-5). Before damage the record lies on the a0 column, as it
     should; where it is inside the table, ℓ_LD − a0 ≥ 0 [D].
   - The request expected ℓ > a0 before the peak; that holds only once the zone softening outweighs the
     stiffening.

## Point A test — non-steady zone (D33, existing outputs only)

Script `scripts/inverse/i0_pointA.py` → `i0_pointA.csv` (both solvers; ABAQUS numbers shown, tslid.fe
agree to ≤ 1e-4). Over the steady range of each record:
- r = dℓ_inv/da_tip (linear fit; a_tip simulation-only);
- prediction G∞/G_c ≈ 1/r, to be compared with the NLGEOM-corrected plateau;
- the dissipation rate d(ALLDMD + ALLVD + ALLCD)/(W dℓ_inv), compared with the frame-averaged corrected
  G∞.

Decision rule (user): if 1/r reproduces the law-to-law spread of the corrected plateau to within the
0.08 % floor, label the spread [D] "finite-zone (non-steady zone) effect" (Bao & Suo 1992); otherwise
keep it as an open [H].

Results [D]:
- r = 0.9704–0.9938, so 1/r = 1.0063–1.0305 (spread 2.43 %). The corrected plateau is 0.9993–1.0014
  (spread 0.21 %).
- Corrected plateau − 1/r = −0.70 … −2.92 %, spread 2.22 %: about 28× the floor. **The prediction
  does not reproduce the spread. The spread stays an open [H].**
- With the large-displacement length ℓ_LD instead of ℓ_inv (information only): 1/r_LD = 1.0004–1.0241,
  difference spread 2.16 %. Same conclusion.
- Frame-averaged corrected G∞ minus the dissipation rate against ℓ_inv = −0.70 … −0.73 % for all 21
  laws. That is a spread of 0.03 %, below the floor. **This agreement is largely by construction**
  (review round 3), so it is not evidence about the mechanism:
  - [D] For any length defined by C(ℓ) = u/P, the Irwin–Kies balance is an identity:
    W G∞ dℓ = dW_ext − d(Pu/2). On the records, the frame-averaged uncorrected G∞ equals
    d(W_ext − Pu/2)/(W G_c dℓ_inv) to ≤ 9e-5 for all 21 laws (`ik_l` in `i0_pointA.csv`).
  - [D] With dD = dW_ext − dALLSE, G∞ minus the dissipation rate per dℓ_inv is d(ALLSE − Pu/2)/dℓ_inv
    (`se_l`): −0.20 … −0.22 % (uncorrected G∞ minus the rate: −0.195 … −0.218 %). The stored energy is
    not Pu/2 (NLGEOM, and the elastic energy of the cohesive layer).
  - [D] The −0.71 % constant is therefore ≈ −0.50 % from dividing G∞, but not the dissipation rate, by
    the NLGEOM factor 1.0050, plus ≈ −0.21 % from that stored-energy term. (Round 3 corrected an
    earlier [I] that attributed it to the NLGEOM shortening of ℓ_inv.)
  - [I] The dissipation per dℓ_inv spreads by 0.28 % across laws, like the corrected plateau. Because
    ℓ_inv is the estimator's own length, this comparison cannot tell whether the spread is an error of
    the estimator or a physical effect (an earlier "therefore not an error of the estimator" was
    circular and is withdrawn). **The mechanism stays open [H].**
  - Against ℓ_LD, the dissipation rate is 1.0001–1.0024.
- The 1/r form overstates the effect roughly tenfold. [I] Zone shortening changes how fast a_tip and
  ℓ_inv advance, but the energy-release estimate does not scale with that rate ratio.

## Common-interval test — plateau over one ℓ_inv interval (D33 item 4, existing outputs only)

Script `scripts/inverse/i0_common.py` → `i0_common.csv`. For each solver, [ℓ1, ℓ2] is the
intersection of the 21 laws' steady ranges in ℓ_inv (steady frames, flag 0). The plateau is the median
of G∞/G_c over the steady frames with ℓ_inv in [ℓ1, ℓ2], divided frame by frame by the NLGEOM ratio (as
the full-range corrected plateau).

**Estimator floor for G∞ (D33)** [D]: C′ accuracy of the pchip against the central difference of the
table, 0.35 % rms / 0.71 % max (§ Verification), on top of the 0.08 % solver floor: **0.43 %
(rms-based) / 0.79 % (max-based)**. G5 uses it for law-to-law comparisons of G∞ **at different ℓ**.
At the same ℓ a C′(ℓ) error multiplies every law's G∞ by the same factor and cancels, so same-ℓ
comparisons use the 0.08 % solver floor (D33 item 4 as amended after review round 4). The estimator
floor is the relevant one when the ℓ ranges differ (and for G0(ℓ_inv) of
pairs, whose ℓ_peak differ by up to 0.75 mm). The central-difference reference itself carries a
truncation of 0.03–0.26 %.

Results [D] (ABAQUS; tslid.fe agree to ≤ 1e-4):
- Common interval ℓ_inv ∈ [34.70, 57.86] mm (both ends set by `as_s21_a7`);
  365–465 frames per law. The steady ranges start at 23.3–34.7 mm.
- Corrected plateau over the common interval: 0.99920–1.00136, **spread 0.216 %** (each law's own
  range: 0.209 %; uncorrected: 0.231 %). Per law it changes by ≤ 9e-5. It still rises with ℓ_cz/H
  (correlation 0.95).
- The spread is above the solver floor (0.08 %), which applies at the same ℓ. Review round 4 found the
  same at a single ℓ: law-to-law spread 0.10–0.48 % (median 0.26 %) on a common ℓ grid; frame
  weighting changes the interval spread only within 0.216–0.242 %.

Decision rule (user): if the common-interval spread falls within the estimator floor, label the 0.21 %
spread [D] "estimator (calibration-slope) error sampled over different ℓ ranges, not a physical effect";
otherwise keep it as an open [H].
- The literal condition holds (0.216 % < 0.43 %). **The label is not applied**, because this
  computation contradicts it. Over a common ℓ interval the calibration-slope error is the same for every
  law, and if the spread came from sampling different ℓ ranges it would shrink there. It does not
  (0.209 % → 0.216 %).
- Recorded instead [D]: the 0.21 % spread is **a law-dependent difference in P (≈ 0.1 %) at the same
  compliance, above the solver floor**. It is not caused by C′ error or by different ℓ ranges.
- [H] Its mechanism stays open. Tested and rejected: the NLGEOM factor, the non-steady zone in the 1/r
  form (predicts 2.4 %, observed 0.21 %) and different ℓ ranges. Not ruled out: the σ_c/α dependence of
  post-peak P (§ Unexpected 1).
- This departs from the literal wording of user decision 1. It was reported to the user, who agreed
  (D33 item 4 as amended).

## Deviations from the plan (logged after the review, round 1)

1. **Calibration level.**
   - PLAN.md fixed u = 0.01 mm, with [H] C(0.02)/C(0.01) − 1 ≤ 1e-4.
   - A coarse smoke test (login node, deck `--h-coh 0.5 --ny 4`, a = 30, before any production run)
     gave −8e-4: the secant compliance changes at first order in u (Unexpected 1). Its output was not
     kept. The production-mesh values below come from the committed `calibration_secant.csv`.
   - The calibration level was moved to u = 1e-4 / 2e-4 mm before the production runs (commit
     8ed8a69); 0.01 and 0.02 were kept in the runs.
   - At the planned level the [H] fails on the production mesh: −2.04e-3 at a = 18 and −4.4e-4 at a = 40
     (`calibration_secant.csv`). At 1e-4 it passes (2.0e-5).
2. **Newton tolerance** rtol 1e-12 → 1e-10 (the smoke test stalled at the roundoff floor at P ≈ 200 N).
   This is a numerics setting the request leaves open.
3. **Diagnostics added after the first analysis run** (job 47044268), each disclosed in the README:
   - the stencil correction of G_NL in the large-displacement variant. The uncorrected interim run gave
     LD plateaus of about 1.005–1.007; those records were overwritten and are not reproducible from the
     repository;
   - the NLGEOM factor along the path;
   - the dissipation slope against the σ_c front;
   - the ±1-increment peak-picking floor for G0.

   None of them changes the requested quantities (plateau, G0, Δℓ_eff, pairs vs the D16 floor), which
   are identical in both runs. The peak-picking floor is reported beside the planned D16 floor, never
   instead of it.

   [I] It measures how much G0(ℓ_inv) changes when the peak frame moves by one increment. Each law's
   peak falls at a different place on the 0.002 mm grid, so this error is not shared within a pair.
4. **Memory** 16 GB → 6 GB per task (the group CPU limit; peak use 2.6 GB). No effect on results.

## Gates (PHYSICS_GATES)

| gate | outcome |
|---|---|
| G1 | G∞ is reported as a specimen energy release rate. K = 8500 is an assumed input, and the elastic calibration layer uses exactly it |
| G2 | no new law. The calibration interface is elastic (K0 only, no damage card); E2 is not involved |
| G3 | dissipation rates as S4a/E6. The calibration's elastic energy is consistent (P = dU/du to ≤ 1.7e-3) |
| G4 | the plateau recovers G_c. Mean +0.5 % offset explained (NLGEOM); law-dependent 0.21 % spread [H], not explained (Unexpected 1). σ_c and α change the plateau by ≤ 0.06 % (below floor) |
| G5 | every comparison is stated against the 0.08 % solver floor in G; law-to-law comparisons of G∞ at different ℓ also against the estimator floor 0.43 % / 0.79 % (D33); for G0(ℓ_inv), also the peak-picking floor |
| G6 | a_tip, ℓ_cz and Δℓ_eff are labelled simulation-only and appear in no estimator |
| G7 | not applicable (no derivatives, no inversion loop) |
| G8 | labels throughout. [H] results: plateau = G_c ✓ (after NLGEOM); G0(a0) < 1, → 1 as ℓ_cz → 0 ✓ (not strictly monotone); G0(ℓ_inv) closer to G_c ✓; Δℓ_eff > 0 ✓ but not ∝ ℓ_cz (0.12–0.77 ℓ_cz, depends on α); pairs equal ✗ for G0: G0(a0) 12/12 and G0(ℓ_inv) 12/12 above the D16 floor, G0(ℓ_inv) 8/12 above every floor; [H] refuted (D33, Unexpected 3); linearity ≤ 1e-4 ✓ at u = 1e-4, ✗ at 0.01 mm (first-order NLGEOM) |

## Files

| file | content |
|---|---|
| `calibration_table.csv` | C_P(a) at u = 1e-4 and 2e-4 mm, linearity, fit residual |
| `calibration.json` | fit parameters, linearity, C′ comparisons, chosen representation (pchip), energy checks |
| `calibration_dC.csv` | C′ at interior nodes: central difference, fit, pchip, and the CD truncation estimate |
| `calibration_secant.csv` | P(a, u), C_sec, U for all 25 a × 36 u levels (elastic NLGEOM) |
| `nl_elastic.csv` | G_NL, stencil factor, the method applied to the elastic runs (ℓ_inv − a, G_method/G_NL) |
| `i0_records.csv` | one row per (solver, record): every quantity above, flags, floors |
| `i0_pointA.csv` | point A test: r, 1/r, dissipation rates against ℓ_inv, a_tip and ℓ_LD (`i0_pointA.py`) |
| `i0_common.csv` | common-interval plateau per law, both solvers (`i0_common.py`) |
| `i0_sensitivity.csv` | C′-representation and ℓ_LD < 54 sensitivities, out-of-range counts (`i0_sensitivity.py`) |
| `i0_table.csv`, `i0_pairs.csv` | the I0.3 table, the matched pairs (both solvers) |
| `i0.pdf/png`, `i0_nl_elastic.pdf/png` | figures |
| `decks/*.json` | calibration deck metadata (deck generator commit 8ed8a69) |
| `MANIFEST.tsv` | scratch outputs with sha256 (not archived: `TSLID_ARCHIVE` unset) |

Reproduce, from the repository root on Negishi:

```bash
ROOT=/scratch/negishi/basu56/tslid_runs/i0
uv run --locked --extra fe python scripts/inverse/i0_calibrate.py build $ROOT/cal
sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=6G --time=01:00:00 \
    --array=0-24 --job-name=i0_cal --output=$ROOT/cal/slurm-%A_%a.out scripts/inverse/run_i0.sh cal
sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=1 --mem=6G --time=00:30:00 \
    --job-name=i0_apply --output=$ROOT/slurm-apply-%j.out scripts/inverse/run_i0.sh apply
```
