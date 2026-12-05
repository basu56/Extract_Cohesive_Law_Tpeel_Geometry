# Assumptions register (D40)

Every assumption a result depends on. Changing, adding or removing an entry is Class B
(GOVERNANCE §2). Status: **sourced** (traceable to a measurement or a cited source), **assumed**
(a stated choice), **convention** (a modelling or numerical choice, not physics).
Initial version drafted by Claude Web 2026-12-03; R2 verifies every row against DECISIONS and the
code and corrects the "Decision" and "Used in" columns (TBD where it cannot be traced).

**R2 verification (Claude Code, 2026-12-03).** Every row checked against `docs/DECISIONS.md` (D1–D38
on `main`) and the code (`src/tslid/build_tpeel_inp.py` = deck builder, `src/tslid/laws.py`,
`src/tslid/fe/`, `src/tslid/inverse/`, `src/tslid/analysis/`, `scripts/phase1/`). Values and statuses
were not changed (except filling A7 from the code, as R2 instructs). Rows where the register disagrees
with DECISIONS or the code carry **DISAGREES:** — these are Class B items for the user.

## Physics and material

| ID | Assumption | Value | Status | Source / decision | Used in |
|---|---|---|---|---|---|
| A1 | 2D plane strain, quasi-static, no inertia | — | assumed | No explicit decision. Inherited with the campaign03 generator (D7); tslid.fe mirrors the deck (D21, D22) | all: deck builder (CPE4I, `*Static`); tslid.fe (plane-strain Q4IM, `fe/elements.py`) |
| A2 | Adherends, geometrically nonlinear (NLGEOM). ABAQUS truths: linear elastic + NLGEOM; tslid.fe: SVK (Hencky cross-check); equivalent at these strains, ≤ 5e-5 (D23) | E = 70 GPa, ν = 0.33 | assumed (nominal Al) | D11, D21, D23, D41. E, ν: code defaults only (`--E-al 70000 --nu-al 0.33`); D9 quotes E′ = 78.6 GPa, consistent | all: ABAQUS decks (`*Elastic`, nlgeom=YES); tslid.fe (Q4IM SVK default) |
| A3 | Geometry. L = 76.2 mm model length of the synthetic study; specimen design L = 75 mm (D44); L sets only where the analysed record ends (σ_c front at L − 15 mm) | H 6.324, W 15, L 76.2, a0 18, t 0.4 mm; clamp RP2, load RP1 (u2 prescribed, u1, θ free) | sourced (specimen design) | D7, D11 (+ D11 update) for H, t, W, a0, clamp/load. L = 76.2: D41 item 6, resolved by D44 (specimen design L = 75 mm; synthetic study keeps 76.2 mm, no reruns). BCs match code defaults (`--bc-bottom clamp` → RP2 ENCASTRE; `--bc-top load` → only RP1 u2 prescribed) | all (deck builder defaults; tslid.fe imports the deck mesh, D22) |
| A4 | Adhesive layer represented by one cohesive interface of stiffness K = E_a/t | K = 8500 MPa/mm (E_a 3.4 GPa) | assumed; range 7150–13100 | D9 (+ D9 update), D32, D38 (Singh et al., Polymer) | all (`--K0 8500` default; tslid.fe and inverse take K0 from the deck, not identified) |
| A5 | Traction–separation family: linear loading, α-law exponential softening; rate independent | {K, σ_c, G_c, α}; δ_c derived | assumed | D3 (+ D3 update), D8 (+ D8 update: single-element verification). (D9 = bounds, D17 = α sweep design; not the source of the family) | all: `laws.py` (ABAQUS LINEAR / EXPONENTIAL / TABULAR cards), `fe/laws_jax.py` |
| A6 | Damage irreversible, monotone; secant unloading | — | assumed (physics) | D10 → RESEARCH_PLAN §4b E3 | all: ABAQUS built-in damage; tslid.fe history δ_m,max and secant traction (`fe/interface.py`) |
| A7 | Mixed-mode treatment of the cohesive element | Initiation: QUADS with equal normal and shear strengths (σ_c, σ_c, σ_c) and equal stiffnesses (K, K, K) ⇒ onset at K δ_m = σ_c, δ_m = √(⟨δ_n⟩₊² + δ_s²), for every mode mix. Evolution: in δ_m only, no `*Mixed Mode Behavior` keyword ⇒ mode-independent (same G_c and softening for all mixities). No damage under compression (penalty K on ⟨−δ_n⟩₊) | assumed (valid if mode-I dominated; checked by O1-A) | D41. Code: `laws.py` `abaqus_cards`, `build_tpeel_inp.py` (material cards), `fe/interface.py` docstring/`psi` | all |
| A8 | Brittle adhesives only | — | scope | D38 | all |

## Ranges and admissibility

| ID | Assumption | Value | Status | Source / decision | Used in |
|---|---|---|---|---|---|
| B1 | Generation range of G_c | 0.1–0.4 N/mm | assumed | D9 | truth laws (pilot map 0.1/0.25/0.4; sweeps and inversions at 0.4) |
| B2 | Energy partition limit, convention | φ_e ≤ ½ | convention | D10 + D10 update (E2), D38 (convention, not physics) | generation (`laws.py` PHI_E_MAX = 0.5, raises on violation); I1 (`inverse/gauss_newton.py` E2 constraint) |
| B3 | Energy partition limit, physical | φ_e < 1 (softening exists) | physics | D38, D41 | F1 (note: laws.py / gauss_newton accept phi_max (default ½) after F1 adds it (D41)) |
| B4 | σ_c generation lower bound | ℓ_cz ≤ H (c = 1) | convention | D12 (+ updates; c = 1 agreed provisional, set at α = 0) | truth laws |
| B5 | Optimizer search box | σ_c [10, 60], G_c [0.1, 0.8], α [−5, 10] | convention | D37 is reserved (WORKFLOW.md: "I1a user decisions") but not yet recorded in DECISIONS on `main` — TBD. Code docstring cites D12, D9 (extended), D31 | I1 (`inverse/gauss_newton.py` `default_bounds`, `scripts/inverse/i1a_invert.py`), F1 |

## Numerics and data

| ID | Assumption | Value | Status | Source / decision | Used in |
|---|---|---|---|---|---|
| C1 | Production settings | h_coh 0.1 mm, viscosity 1e-4, increments per D16/D24 | convention | D16 (h_coh, viscosity, n_inc 800, Δ 1.6 mm); D22 (tslid.fe uses the same increments as ABAQUS); D24 (tslid.fe Newton rtol 1e-6, not increments). D41. Note: builder defaults = production values after D41 step 3; settings recorded per deck | all production runs (`scripts/phase1/run_sigc_sweep.sh`, `run_alpha_sweep.sh`; tslid.fe reruns) |
| C2 | Error floor | 4e-4 P_peak (load); 0.08 % in G at the same ℓ | convention (measured) | D16 (≤ 0.04 % P_peak), D33 (0.08 % solver floor at the same ℓ; estimator floor 0.43 %/0.79 % at different ℓ), D38 | all |
| C3 | Observation operator | bins 0.003 mm in u; pre-peak and full windows | convention | D29 (operator), D30 (update), D31 (0.003 mm stated) | inversions, Fisher (`fe/observation.py` DELTA_BIN = 0.003) |
| C4 | Energy-check window | σ_c front to L − 15 mm | convention | D26 (window ends when the σ_c front reaches L − 15 mm), D27 | cross-solver checks only (`analysis/energy_checks.py --window front`, `compare_solvers.py`); ABAQUS-only checks use the default `tip` window |
| C5 | Noise | study variable; I1b paused | assumed | D32, D38 | inversions |
| C6 | Model-accuracy tolerances | τ ∈ {4e-4, 1e-3, 3e-3, 1e-2} P_peak; τ_input from N1 | assumed | D38 (principle: solver floor + N1). The four levels are stated in `docs/requests/F1_ADMISSIBLE_FAMILY.md`, not in DECISIONS (to be recorded with D39) | F1 |
| C7 | Truth data | Same-mesh ABAQUS truth for verification studies; identification results also checked against a finer-mesh truth (F1.5, I1c) | convention | D31, D41 | inversions (I1a; `inverse/data.py`) |

## Measurement (synthetic)

| ID | Assumption | Value | Status | Source / decision | Used in |
|---|---|---|---|---|---|
| M1 | Measured opening for O1: opening across the bond line at the notch tip; side face ≈ mid-plane | — | assumed | D38, D41 | O1 |
| M2 | DIC gauge location (O1 gauge version, superseded) | x_g = 2.4 mm | user choice, not in use | user 2026-12-03, recorded in `docs/requests/O1_GAUGE_OPENING.md` (superseded by D38); not in DECISIONS | — |
