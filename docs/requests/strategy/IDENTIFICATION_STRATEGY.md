# Identification strategy: the admissible family of fracture constitutive laws (D38)

Agreed by the user on 2026-12-03 after the I0 and I1a results. This document governs the scope of
all identification work in the MoM paper. Every new request cites it.

## 1. The question

If the macroscopic load–displacement record cannot uniquely identify the cohesive
traction–separation law, **what is the minimum additional physics-based information required to
constrain the law sufficiently to recover its shape?**

Success is judged on the **law itself** (how close the admissible laws are to the true σ(δ)),
not on the errors of individual parameters.

## 2. What is established (and what is not)

| Item | Status |
|---|---|
| G_c recovered from P–δ | [D] energy balance alone to ≈ 0.2 % (I0, D33); inversion to ≤ 7e-4 (I1a) |
| K | **Assumed input**, never identified (D32). Material range from the user's group (Singh et al., Polymer): brittle nanoclay epoxy E = 2.86–3.26 GPa; a thin bonded layer may respond closer to its constrained modulus (≈ 1.6 E at ν = 0.35, ν unsourced) → K ≈ 7150–13100 MPa/mm. Deck value 8500 |
| σ_c, α | Locally identifiable without noise (I1a), but they trade off along one direction (cos −0.94): laws such as (σ_c, α) = (30, 0) and (40, 3.8) give load records within 1.6 % P while their peak tractions differ by 33 %. **Close load records do not imply close laws.** |
| Post-peak branch | Carries G_c, plus a law dependence of ≈ 0.1 % of P (I0, cause open) |

## 3. What P–δ determines, physically

- Propagation branch → G_c (steady peeling: J = G_c, Rice 1968).
- Rising branch and peak → essentially one more scalar: the extent of the process zone, seen as the
  deficit of the peak below the sharp-crack prediction (I0: G0(a0)/G_c = 0.97 → 0.63 as ℓ_cz/H grows).
- Given K and the geometry, P–δ therefore defines a **family** of laws: admissible laws with the same
  G_c and the same zone extent. The identification target is this family, not a point.

## 4. Constraint inventory

| Constraint | Basis | Type | Bounds |
|---|---|---|---|
| ∫σ dδ = G_c | energy balance | theory + measured G_c | area of the law |
| Softening branch exists: φ_e = σ_c²/(2KG_c) < 1 | constitutive admissibility | theory | σ_c < √(2KG_c) (≈ 82 MPa at K = 8500, G_c = 0.4). D10's φ_e ≤ ½ is a convention, not physics |
| σ ≥ 0, monotone damage, secant unloading, finite δ_f | irreversibility | theory | shape class |
| Peak deficit vs LEFM | finite process zone | **measured** (P_peak, u_peak) + model | one σ_c–α combination (the family) |
| J(δ*) = ∫₀^δ* σ dδ at the notch tip | Rice 1968 | **measurable** (J from P–θ; δ* by DIC across the layer at the notch tip) | the shape directly (σ = dJ/dδ*); at least δ_f (J saturates at G_c) |
| Strength of the bonded layer | material property | **independent test** (butt joint / bulk tension, with a thin-layer constraint factor) | a σ_c range |
| δ_f ~ t·ε_f | bulk failure strain | independent test, **heuristic [H]** | order of magnitude of δ_f |
| ℓ_cz, damage field, traction profiles | — | **simulation-only** | interpretation only; never a constraint or a misfit term |

Theory alone bounds σ_c from above only. Bounds on α require information that sees the zone, or a
micromechanical argument for the specific adhesive (to be sourced, not assumed).

## 5. Procedure

1. G_c from the propagation branch (energy balance, I0).
2. K as a stated input with its range carried forward (N1).
3. **Trace the family**: all (σ_c, α) whose binned P–δ matches the record within a tolerance τ that
   has a physical meaning: the solver floor (D16, 4e-4 P_peak) as the lower limit, and the load change
   caused by realistic input uncertainty (E, K, a0; from N1) as the realistic level. Exact
   derivatives make the tracing cheap (continuation along the valley). No noise statistics.
4. Cut the family with the theory constraints of §4.
5. Report the family as a **band of laws** in the σ–δ plane: what is pinned and what is free.
6. **Minimum information test**: add one scalar of independent physical information at a time and
   measure how much the band shrinks: (a) a strength bound; (b) δ_f, or the J–δ* point at the onset of
   steady propagation; (c) a second geometry with a different ℓ_cz/H (X2).

## 6. Success metric (measurable)

- **Cumulative dissipation** W(δ) = ∫₀^δ σ dδ′, normalized by G_c: max |W_pred − W_true|/G_c over δ.
  By Rice, W(δ*) = J at the notch tip, so this is the curve a J–δ* experiment measures.
- **Peak traction** error |σ_c,pred − σ_c,true|/σ_c,true, reported alongside.
- Any added observable names its measurement technique and resolution. Synthetic "DIC" must be
  defined as what DIC can measure (surface displacements of the adherends), not as interior model
  fields.

## 7. Rules

- No redundant statistics, no added observables or optimization machinery unless they carry
  independent physical information, shown by the band they remove.
- Brittle adhesives only (user decision, 2026-12-03).
- Simulation-only quantities never enter a tolerance, a misfit or a bound.
