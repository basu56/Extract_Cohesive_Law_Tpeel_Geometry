# I0 — Energy-balance baseline on synthetic records (D33)

Written by Claude Web, 2026-12-03. Branch `i0-energy-balance`. Read first: CLAUDE.md, STATUS,
D9–D18, D26, D29, D32, `docs/solver/TPEEL.md`, this file. Runs alongside session A (I1); edit only
the files listed for I0 in `WORKFLOW.md`.

## Question

What does the macroscopic energy balance alone recover from a P–δ record whose cohesive law is
known, and what does it miss? The expected answer [H] is: it recovers G_c from the propagation
branch, it cannot separate σ_c from α, and its initiation estimate is biased by the cohesive zone.
I0 measures this. It is the baseline against which the cohesive inversion is judged; it is not a
competing identification method.

Terminology (D32): I0 estimates an energy release rate G∞ from the specimen. It does not identify
a traction–separation law. Never call its output a "fracture constitutive law".

## Method

The method follows the macroscopic energy balance: Irwin–Kies G∞ = P² C′(ℓ)/(2W), with the crack
length ℓ inferred from the measured compliance. Cite the standard sources (Anderson 2017; Zehnder
2012; Gross & Srawley 1966 for the effective-length form), not the IJF paper's data.

### I0.1 Compliance calibration of *our* model

1. Generate elastic decks with `build_tpeel_inp.py` for crack lengths a = 18, 20, …, 66 mm
   (25 values; same mesh rules, H, t, W, L, E, ν as production). The interface ahead of the
   crack is the same cohesive layer with K = 8500 MPa/mm, kept linear elastic so that the
   layer's compliance is included exactly as in the nonlinear runs. Use a linear interface
   (no damage) for these runs rather than a very high σ_c, because a high σ_c violates the
   D10 admissibility check; state how this is done and that it applies to the calibration only.
2. Run each with tslid at a small displacement (linear response; check linearity with two
   load levels). Record the **load-point compliance** C_P(a) = u/P, u the work-conjugate
   displacement of the load point.
3. Fit C_P(a) with the Gross–Srawley effective-length form plus a constant,
   C(a) = κ · 8/(E′WH³) · (a + γH/(2√3))³ + C₀, and also build a monotone spline (pchip) of the
   same table. Report the fit parameters, rms error, and the difference in C′ between the two
   over the range. Use the one with the smaller C′ error against a central difference of the
   table, and state which.
4. Independent check (no compliance fit involved): in the nonlinear runs, during steady
   propagation, compare G∞ with the cohesive dissipation rate dALLDMD/(W da), where a is the
   D = 1 front. Both must equal the input G_c if the calibration is right. Report the agreement
   per law; disagreement points to the calibration, not to the law.

### I0.2 Apply the energy balance to the synthetic records

For each of the 23 production records (21 laws; ABAQUS truths, and the tslid runs of the same
laws as a check):

1. ℓ(t) = C_P⁻¹(u/P) from the calibration (pchip inverse). Before the peak the inversion returns
   a length above a0; report it rather than clipping.
2. G∞(t) = P² C_P′(ℓ)/(2W).
3. Report, per law:
   - **Plateau G∞** over the steady part of the D26 window (median and 10–90 % range) against the
     input G_c.
   - **Initiation estimate** G0 = G∞ at the peak load, computed two ways: (i) with ℓ = a0 (notch),
     (ii) with ℓ from the compliance inversion at the peak. Ratio to input G_c.
   - **Effective crack-length offset** Δℓ_eff = ℓ_inverted − a_tip, where a_tip is the position
     of the D = 1 front (simulation-only; used for interpretation, label [I]). Compare with ℓ_cz.
4. Matched pairs (D17: σ_c 25/α 0 vs σ_c 21/α −1.5, and any others with ΔP_peak < 0.5 %): report
   whether the energy-balance outputs differ by more than the error floor. [H: they do not.]

### I0.3 What only the cohesive inversion can add

One table and one figure:
- rows: the 21 laws, ordered by ℓ_cz/H;
- columns: G_c from the plateau (error %), G0(a0)/G_c, G0(ℓ_inv)/G_c, Δℓ_eff/ℓ_cz;
- figure: G0/G_c (both versions) against ℓ_cz/H, with the matched pairs marked. Follow
  FIGURE_DESIGN.md: one message, markers = synthetic "measurements", lines = model or
  reference, no titles.

State in the README, in one paragraph, which properties of the law the energy balance
determined, which it did not, and the numbers that show it.

## Rules

- No new ABAQUS runs. The elastic calibration runs are tslid runs (sbatch; small).
- Units mm–N–MPa; x64; det_env for anything compared bitwise.
- Every number labelled [D]; every reading of ℓ_cz or the D = 1 front labelled simulation-only.
- Report failed or non-monotone inversions; do not drop them.

## Deliverables and stop

- `src/tslid/analysis/energy_balance.py` (calibration fit, inversion, G∞), with unit tests in
  `tests/analysis/test_energy_balance.py` (fit recovers a known cubic; inverse of the forward
  map is the identity).
- `scripts/inverse/i0_calibrate.py`, `i0_apply.py`, `run_i0.sh`.
- `results/inverse/I0_energy_balance/README.md` with the log entry (Built / Verification /
  Runtime / Gain / Cost and limitations / Open items), the table and the figure (PDF, editable).
- Session log. At merge: INVERSE_LOG entry, D33 appended, STATUS updated.

**Stop for review.**
