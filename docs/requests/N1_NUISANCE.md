# N1 — Nuisance parameters: which assumed inputs bias the identified law (D35)

Written by Claude Web, 2026-12-03. Branch `n1-nuisance`. Start after the I1a merge. Strategy: `docs/IDENTIFICATION_STRATEGY.md`
(D38): N1's main output is the **input-uncertainty tolerance τ_input** used by F1. Read first: CLAUDE.md, STATUS, D9–D12, D29, D32, the I1a entry in INVERSE_LOG, docs/IDENTIFICATION_STRATEGY.md.
Do not edit `data.py`, `forward.py`, `gauss_newton.py`; wrap them in new modules. If a change to
them is unavoidable, stop and report.

## Why

The inversion treats some inputs as known: adherend modulus E (E′ in plane strain), adhesive
stiffness K = E_a/t (assumed, D32), and initial crack length a0. In a
measurement these carry uncertainty. N1 asks which of them bias the identified σ_c, G_c and α,
by how much per unit error, and whether co-estimating them costs identifiability. Specimen width
W scales P exactly and is excluded; state this.

## Nuisance set and ranges (assumed; state as such in every table)

| η | Nominal | Range for misspecification tests |
|---|---|---|
| ln E | 70 GPa | ±3 % |
| ln K | 8500 MPa/mm | 7150–13100 MPa/mm (D38: E/t to constrained-modulus/t, brittle nanoclay epoxy) |
| a0 | 18 mm | ±1 mm |

## Steps

### N1a — Local analysis by exact derivatives (E, K)

E and K are material scalars, so sensitivities follow the same direct path as the law parameters.
If E (bulk elements) or K is not yet a differentiable input, add it the same way as the law
parameters (∂R/∂η by AD of the element energy). This is the one permitted edit in `tslid.fe`
(`sensitivity.py`, parameter hook only); production results must stay bit-identical.
1. Extend the parameter vector to θ = (ln σ_c, ln G_c, α) and η = (ln E, ln K). Verify the new
   columns against central FD (det_env, replayed schedule).
2. At `sw_s40` and `sw_s21`, pre-peak and full windows, with P:
   - **Linear bias per unit misspecification:** b = −F_θθ⁻¹ F_θη Δη. Report ∂θ̂/∂η as a 3 × 2
     table.
   - **Cost of co-estimation:** CRB of θ with η known against η estimated (Schur complement).
   - Weak eigenvectors of the joint matrix: does an η direction align with the σ_c–α weak
     direction?

### N1b — Geometric nuisance (a0) by finite differences

a0 changes the mesh, so it is not differentiated.
1. Build decks at a0 ± 1 mm with the production settings (D16; after D41 the builder defaults equal
   them; verify in each deck's metadata that viscosity 1e-4, n_inc 800, Δ 1.6 were used).
2. Forward runs at the truth law give FD columns ∂ȳ/∂η; use them in the same bias and Schur
   formulas. Check the FD step with a second step size.

### N1c — Nonlinear confirmation

For `sw_s40`: generate data with tslid at one misspecified value per nuisance (upper end of the
range), invert with the nominal model (I1a optimizer, same starts and stopping rule), and compare
the measured bias with the linear prediction. Gate: within 20 % per parameter, as in I1a; report
any failure as evidence of nonlinearity, not as an error. (tslid data are used here on purpose:
the bias of interest is the nuisance, not the solver mismatch, which I1a measured.)

### N1d — Input-uncertainty tolerance for F1 (D38)

For each nuisance at its range ends, at each F1 truth law, report the RMS change of the binned load
/ P_peak. Report the largest single-nuisance change and the root-sum-square of all, both labelled as
assumption-based (the ranges are assumed). This is τ_input for F1 (no noise statistics).

### Output

One table, parameters × nuisances: bias per unit error, and the bias at the range ends relative
to the CRB at s = 1e-3 P_peak. One sentence per nuisance: does it matter for σ_c, G_c, α?
[H: E and a0 move the compliance and the peak, so they bias σ_c and α more than G_c. Report what
is found.]

## Rules and stop

Units mm–N–MPa; x64; det_env; sbatch; labels; failures reported. Code in new
`src/tslid/inverse/nuisance.py`; scripts `scripts/inverse/n1_*`; results
`results/inverse/N1_nuisance/README.md` with log entry, table, one figure. Session log. At merge:
INVERSE_LOG, D35, STATUS.

**Stop for review.**
