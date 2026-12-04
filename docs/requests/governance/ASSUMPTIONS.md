# Assumptions register (D40)

Every assumption a result depends on. Changing, adding or removing an entry is Class B
(GOVERNANCE §2). Status: **sourced** (traceable to a measurement or a cited source), **assumed**
(a stated choice), **convention** (a modelling or numerical choice, not physics).
Initial version drafted by Claude Web 2026-12-03; R2 verifies every row against DECISIONS and the
code and corrects the "Decision" and "Used in" columns (TBD where it cannot be traced).

## Physics and material

| ID | Assumption | Value | Status | Source / decision | Used in |
|---|---|---|---|---|---|
| A1 | 2D plane strain, quasi-static, no inertia | — | assumed | D11, D22 | all |
| A2 | Adherends: hyperelastic SVK (Hencky as cross-check), geometrically nonlinear (NLGEOM) | E = 70 GPa, ν = 0.33 | assumed (nominal Al) | D11, D21 | all |
| A3 | Geometry | H 6.324, W 15, L 76.2, a0 18, t 0.4 mm; clamp RP2, load RP1 (u2 prescribed, u1, θ free) | sourced (specimen design) | D11 | all |
| A4 | Adhesive layer represented by one cohesive interface of stiffness K = E_a/t | K = 8500 MPa/mm (E_a 3.4 GPa) | assumed; range 7150–13100 | D32, D38 (Singh et al., Polymer) | all |
| A5 | Traction–separation family: linear loading, α-law exponential softening; rate independent | {K, σ_c, G_c, α}; δ_c derived | assumed | D9, D17 | all |
| A6 | Damage irreversible, monotone; secant unloading | — | assumed (physics) | D10 E3 | all |
| A7 | Mixed-mode treatment of the cohesive element | TBD (state the ABAQUS/tslid rule) | TBD | TBD | all |
| A8 | Brittle adhesives only | — | scope | D38 | all |

## Ranges and admissibility

| ID | Assumption | Value | Status | Source / decision | Used in |
|---|---|---|---|---|---|
| B1 | Generation range of G_c | 0.1–0.4 N/mm | assumed | D9 | truth laws |
| B2 | Energy partition limit, convention | φ_e ≤ ½ | convention | D10 | generation, I1 |
| B3 | Energy partition limit, physical | φ_e < 1 (softening exists) | physics | D38 | F1 |
| B4 | σ_c generation lower bound | ℓ_cz ≤ H (c = 1) | convention | D12 | truth laws |
| B5 | Optimizer search box | σ_c [10, 60], G_c [0.1, 0.8], α [−5, 10] | convention | D37 | I1, F1 |

## Numerics and data

| ID | Assumption | Value | Status | Source / decision | Used in |
|---|---|---|---|---|---|
| C1 | Production settings | h_coh 0.1 mm, viscosity 1e-4, increments per D16/D24 | convention | D16, D24 | all |
| C2 | Error floor | 4e-4 P_peak (load); 0.08 % in G at the same ℓ | convention (measured) | D16, D33 | all |
| C3 | Observation operator | bins 0.003 mm in u; pre-peak and full windows | convention | D29 | inversions |
| C4 | Energy-check window | σ_c front to L − 15 mm | convention | D26 | checks |
| C5 | Noise | study variable; I1b paused | assumed | D32, D38 | inversions |
| C6 | Model-accuracy tolerances | τ ∈ {4e-4, 1e-3, 3e-3, 1e-2} P_peak; τ_input from N1 | assumed | D38 | F1 |
| C7 | Truth data | ABAQUS production records, same mesh (I1c adds a finer mesh) | convention | D31 | inversions |

## Measurement (synthetic)

| ID | Assumption | Value | Status | Source / decision | Used in |
|---|---|---|---|---|---|
| M1 | Measured opening for O1: opening across the bond line at the notch tip; side face ≈ mid-plane | — | assumed | D38 | O1 |
| M2 | DIC gauge location (O1 gauge version, superseded) | x_g = 2.4 mm | user choice, not in use | user 2026-12-03 | — |
