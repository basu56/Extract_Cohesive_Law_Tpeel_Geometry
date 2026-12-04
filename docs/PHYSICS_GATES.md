Decision classes, V1/V2/V3 verification and the approval protocol: docs/GOVERNANCE.md (D40). The gates below are the V3 check.

# Physics gates — checked before any result is accepted, committed as a finding, or built on

Every session applies these gates to every new implementation, run and interpretation.
A result that fails a gate is not "fixed"; it is investigated (§3) and reported.
References: RESEARCH_PLAN §4b (E1–E10), D9–D18, D26, D29, D32.

## 1. The gates

### G1 — Parameter meaning (D9, D32)
- σ_c = peak traction; G_c = area under σ(δ); α = distribution of dissipation over separation;
  K = E_a/t, a physical **assumed input**, never identified; δ_c is **derived** from
  (K, σ_c, G_c, α), never a free parameter.
- An identified value is reported with its uncertainty and the window and noise it came from.
- "Fracture constitutive law" = the interface traction–separation law. Macroscopic
  G∞ or G_c(ℓ) is a different object (D32).

### G2 — Law admissibility (E1–E3, E10)
- ∫σ dδ = G_c to 1e-4 (closed form and quadrature); φ_e = σ_c²/(2KG_c) ≤ 0.5; σ ≥ 0;
  monotone damage; secant unloading; finite δ_f.
- Every law that enters a run, every optimizer iterate and every identified law passes.
  Violations are rejected and reported, never projected silently.

### G3 — Energy (E4–E7)
- W_ext = ALLSE + ALLDMD + ALLVD within 1 %; ALLVD/ALLDMD < 1 %;
  steady-state dALLDMD/da = G_c W within 2 %; quasi-static, no snap-back.
- Applies to tslid and ABAQUS runs alike, including runs inside an inversion loop
  (check at least the final iterate and any iterate that is logged as a result).

### G4 — Fracture propagation criterion
- In steady propagation the energy released per unit crack advance equals G_c
  (J = G_c; G∞ plateau = input G_c). The post-peak branch carries G_c; σ_c and α act through
  the transient before and at the peak (D15, D17, D18).
- A result in which σ_c or α changes the steady post-peak load beyond the error floor, or G_c
  fails to set the plateau, contradicts the mechanics → §3.

### G5 — Error floor (D16)
- A difference is physical only if it exceeds the numerical floor (mesh, increment, viscosity:
  ≤ 0.04 % P_peak; viscosity 1e-4). Anything below the floor is reported as "below floor",
  never interpreted.

### G6 — Measurable vs simulation-only
- Identification uses only measurable observables (P(u); δ_g after O1).
- ℓ_cz, damage fields, traction profiles and crack-tip fronts are simulation-only: used for
  interpretation, labelled as such, never in a misfit or as evidence of identifiability.

### G7 — Derivatives and inversion
- New sensitivities are verified against central finite differences (det_env, replayed
  schedule) before use.
- Inversion outcomes are compared with the Fisher/linear prediction. Agreement is a check;
  disagreement is a finding to explain, not a reason to retune the optimizer until it agrees.

### G8 — Claims
- Every statement labelled [D] demonstrated, [H] hypothesis, [I] interpretation.
- A stated hypothesis is tested, not confirmed by construction. If the result goes against it,
  report that.

## 2. Forbidden without an explicit, logged decision approved by the user
- Changing the law family, the cohesive kinematics, the energy, the element formulation,
  production settings (D16, D24, D25), bounds (D9) or tolerances (D10).
- Changing data, windows, bins or noise after seeing results in order to improve agreement.
- Dropping, smoothing or re-running selected cases to remove an inconvenient result.
- Loosening a gate or a test tolerance to make it pass.

## 3. Contradiction protocol (a result disagrees with expectation or with a gate)
1. Stop building on it. Do not adjust parameters to restore agreement.
2. Reproduce it (same inputs; then a minimal case).
3. Separate numerics from mechanics: error floor, convergence, increment size, cutbacks,
   viscosity, FD step, conditioning, observation operator, data handling.
4. If it survives the numerical checks, ask what mechanism would produce it, and test that with
   one targeted run.
5. Write it down in the results README under "Unexpected results" with evidence, labelled.
6. If not explained within the job's scope → STOP condition (run-task §5).
