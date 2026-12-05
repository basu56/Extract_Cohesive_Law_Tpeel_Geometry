# O1B (PROPOSED, not approved) — A measurable J near the notch tip without a post-hoc calibration

Drafted by Claude Web, 2026-12-04, at the user's request, after O1 Part A. **Not executable** until the user
approves it and it is moved to `docs/requests/`. Strategy: D38; context: O1 Part A README.

## Why

O1 Part A [D]: in the simulation the J identity holds (J on a near-tip contour = Φ(δ*) at a0), but the
measurable estimate J = −(P/W) sin θ1 + c(θ1)P² misses by ≈ 2 % G_c, because the strain energy of the
grooved legs and tapers (R) is not a single elastic function of θ1 and depends on the law near the peak. That
error sits where the shape information lives. The remedy should remove R by construction, not calibrate it:
evaluate J on a contour that encloses no leg or taper face, i.e. across both arms between the taper end
(x = 17 mm) and the notch tip a0 = 18 mm (O1's "strip A").

## Question

Can J on strip A be obtained from quantities an experiment measures, without any calibration fitted to
cohesive runs, accurately enough (within the 0.08 % solver floor, or a stated budget) to pin the shape
features F1 needs, and at what DIC resolution?

## Candidate methods (both tested in the simulation against O1's J_A by EDI)

1. **DIC domain integral (preferred; no calibration).** In plane strain the side-face displacement field is
   the 2D field. J_A follows from the measured surface displacements on strip A and the adherend's known
   elasticity (A2: E, ν), by the same equivalent-domain integral O1 uses, applied to a DIC-like sampling:
   grid spacing h_DIC ∈ {0.05, 0.1, 0.2} mm, subset smoothing as a DIC code would apply (state it), and
   displacement noise σ_u ∈ {0.05, 0.1, 0.2, 0.5} µm (stated assumptions; Gaussian, independent per point,
   seeded). Report J error vs (h_DIC, σ_u) over the window, per law, and the resulting error in δ*(0.995 G_c).
2. **Statics + section beam energy (comparison).** Section forces of each arm at x_s ∈ [17, 18] mm from global
   statics with the measured deformed geometry (P, load-point and section positions from DIC); J from the
   section energies (bending, axial, shear). Expect a Saint-Venant error, because x_s is within ≈ H of both the
   taper and the tip; report it rather than calibrate it.

Neither method may be tuned on the cohesive runs. Any calibration needed beyond A2 elasticity is a finding to
report and a Class B item.

## Steps

1. From O1's stored full states (existing; no new solver runs unless a field is missing), extract the side-face
   displacement field on strip A per increment for the 21 laws.
2. Method 1 at all (h_DIC, σ_u); method 2 at three x_s. Compare with J_A (EDI) inside the D26 window.
3. Propagate the J error into δ*(J = 0.995 G_c) and into W(δ*) — the quantities F1.3 (b), (c) use — and state
   the DIC requirement (h_DIC, σ_u) for an error below the solver floor and below 1 % G_c.
4. [H] Method 1 reproduces J_A to the floor at h_DIC ≤ 0.1 mm and σ_u ≤ 0.1 µm; method 2 misses by more than
   1 % near the peak. Report either way.

## Measurable vs simulation-only

Measurable: P; side-face displacements of the adherends (DIC); E, ν of the adherends (material data).
Simulation-only: J_A by EDI from the model's own stresses (the reference), Φ(δ*), all interior fields.

## Cost

Analysis only, a few core-hours; one figure (J error vs σ_u for the two methods, three laws).

## Decisions it would need

Approval of the method set and the resolution grid (h_DIC, σ_u) as stated assumptions; a decision number
(next free on main) at merge; ownership: new `src/tslid/analysis/section_j.py`, `results/inverse/O1B_section_J/`.
