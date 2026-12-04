# F1 — The admissible family of fracture constitutive laws and the minimum added information (D39)

Written by Claude Web, 2026-12-03. Strategy: `docs/IDENTIFICATION_STRATEGY.md` (D38) — read it first.
Branch `f1`. Start after I1a is merged (uses the D37 optimizer read-only). Read: CLAUDE.md, STATUS,
D9, D10, D16, D29, D33, D37, D38, the I0 and I1a entries of INVERSE_LOG, PHYSICS_GATES.
New code only: `src/tslid/inverse/family.py`, `scripts/inverse/f1_*`, `results/inverse/F1_family/`.
Do not edit `data.py`, `forward.py`, `gauss_newton.py`; if a change is unavoidable, stop and report.

## Question

Given G_c and K, which traction–separation laws of the α family reproduce a load–displacement record
within a physically meaningful tolerance, how far apart are those laws **as laws**, and which single
piece of independent physical information shrinks that set the most?

This is not a point estimate and not a statistical study. The output is a set of laws and its width.

## Definitions

- **Data.** ABAQUS production records (D29 bins, full window) of four truths:
  `sw_s40` (ℓ_cz/H 0.43), `as_s21_am3` (0.77), `sw_s21` (1.00), `as_s40_a7` (1.17).
- **Model.** tslid.fe production settings (D16, D24), K = 8500 MPa/mm (assumed input, D32/D38).
- **Misfit measure.** RMS of the binned load residual divided by P_peak of the data, r(θ).
- **Tolerance τ** (D38 §5): τ ∈ {4e-4 (D16 solver floor), 1e-3, 3e-3, 1e-2}. Each level is a stated
  model-accuracy assumption, not a noise statistic. N1 will later supply the input-uncertainty level;
  keep τ a parameter of every table so that value can be inserted without rerunning.
- **Admissibility.** Physical limit φ_e = σ_c²/(2KG_c) < 1 (a softening branch exists), plus
  σ ≥ 0, monotone damage (E1, E3). D38 replaces D10's φ_e ≤ ½ for this study only. Laws with
  φ_e ≥ 1 are never run.
- **Numerical resolvability.** For every family member report the number of cohesive elements across
  ℓ_cz (h_coh = 0.1 mm; simulation-only, used only to flag members whose response may be
  under-resolved, cf. the I1 J-scan). Under-resolved members are flagged, not dropped, and never
  used to widen or narrow the family without saying so.

## Steps

### F1.1 Profile of the family

For each truth, on a grid of fixed σ_c values from 10 MPa to the admissibility limit √(2KG_c)
(about 15 points, denser near the truth; state the grid):
1. Minimize r over (ln G_c, α) with σ_c fixed, using the D37 Levenberg–Marquardt with exact
   sensitivities. Warm-start each grid point from its neighbour (continuation along the valley).
   Record r*(σ_c), α*(σ_c), G_c*(σ_c), φ_e, δ_f, ℓ_cz, elements across ℓ_cz, evaluations, cost.
2. If the profile is not single-valued (two separated α minima at one σ_c), report both branches.
3. [H] r*(σ_c) is a shallow valley: G_c* stays within 0.1 % of the truth along it, and α* rises with
   σ_c (D18 trade-off, slope ≈ 13 per unit ln σ_c).

### F1.2 The family and its width, per τ

The family F(τ) = {θ*(σ_c) : r*(σ_c) ≤ τ, admissible}. For each truth and each τ report:
- the σ_c, α, δ_f and φ_e ranges;
- the **band of laws** σ(δ) and W(δ)/G_c (W = ∫₀^δ σ dδ′) of all members;
- the success metrics (D38 §6): max over members of max_δ |W − W_true|/G_c, and of
  |σ_c − σ_c,true|/σ_c,true.

### F1.3 Minimum added information (post-processing only, no new runs)

Add one scalar at a time to F(τ) and report the shrunken ranges and metrics:
- (a) **Strength bound** from an independent test: σ_c known within ±10 % and ±20 % of the truth.
- (b) **Final separation** δ_f known within ±1, ±2, ±5 µm (stated resolution assumptions; O1
  establishes whether δ_f is measurable at the notch tip and how well).
- (c) **One J–δ* point**: W(δ*) known at δ* = δ_f,true/2 within ±2 % of G_c.
- (d) Not in this request: a second geometry (X2). State what F1.1 suggests about it.

Rank (a)–(c) by how much each shrinks the W-band and the peak-traction range at the realistic τ.

### F1.4 Checks

- G3/G4: one forward energy check (E4–E6) at the two ends of F(1e-3) for each truth.
- G5: no conclusion drawn from differences below τ = 4e-4.
- G6: ℓ_cz appears only as an interpretation column and in the resolvability flag.
- G8: [H] above tested and reported either way.

## Deliverables and stop

- `family.py` (profile, family extraction, band and metrics; unit tests on an analytic misfit),
  `scripts/inverse/f1_profile.py`, `f1_family.py`, `run_f1.sh`.
- `results/inverse/F1_family/README.md`: log entry, tables per truth × τ, and one figure per truth:
  the band of admissible laws σ(δ) with the truth law as markers (FIGURE_DESIGN rules: markers =
  truth, lines = admissible members, one panel per τ shown, at most 3 panels), plus the W(δ)/G_c band.
- Cost estimate before submission (≈ 15 points × 3–5 evaluations × ~0.45 h × 4 truths ≈ 80–140
  core-hours); stop and report if it exceeds 250.
- Session log. At merge: INVERSE_LOG, D39, STATUS, tag checkpoint/f1-<date>.

**Stop for review.**
