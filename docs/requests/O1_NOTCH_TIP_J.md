# O1 — Notch-tip J–δ*: is the shape of the law measurable in the T-peel? (D34)

Written by Claude Web, 2026-12-03. Replaces `O1_GAUGE_OPENING.md` (superseded by D38). Strategy:
`docs/IDENTIFICATION_STRATEGY.md`. Branch `o1`. May start now: Part A reads existing outputs and
edits no file another job owns. Part B needs F1's family. New code only:
`src/tslid/analysis/notch_j.py`, `scripts/inverse/o1_*`, `results/inverse/O1_notch_J/`.

## Why

Rice (1968): along the notch tip of a cohesive interface, J = ∫₀^δ* σ dδ, so σ(δ) = dJ/dδ*. If J
can be obtained from measurable boundary quantities and δ* from DIC across the layer at the notch,
the T-peel measures the law's shape directly, without a model fit. D38 makes this the leading
candidate for the "minimum added information". O1 tests whether it holds in our specimen and how
much resolution it needs.

## Definitions (measurable vs simulation-only)

- **δ*(t)**: normal and tangential opening across the bond line at the notch tip x = a0, i.e. the
  relative displacement of the two adherend surfaces there. In the model the cohesive element is the
  layer, so δ* is the cohesive separation at a0. Measurable by DIC on the side face across the layer
  (assumption: side-face opening ≈ mid-plane opening in plane strain; state it).
- **J(t) from the boundary** (finite deformation, reference configuration, quasi-static; derived for
  our boundary conditions, clamp at RP2, RP1 with u2 prescribed, u1 and θ free):
  J = (P/W) sin θ1 + R_taper + R_leg (+ R_end ≈ 0 while the zone is far from x = L),
  with θ1 the rotation of the loaded face (UR3 at RP1) and R the ∫ w N1 dS contributions of faces with
  N1 ≠ 0 (groove tapers, leg faces). Re-derive and check this before use; do not assume it.
- **J from the tip**: ∫₀^δ* σ dδ with the known law (simulation-side reference).
- Simulation-only: the tip law integral and all interior fields. Measurable: P, θ1, δ*.

## Part A — existing outputs only (ABAQUS truths and tslid S4a runs; tslid reruns only if a field is
missing, never new ABAQUS runs without approval)

1. **Path independence.** J(boundary) against ∫₀^δ* σ dδ at a0 over the whole record, for all 21
   laws. Report the agreement. [H] within 1 % of G_c once the R terms are included.
2. **Is J measurable from P and θ1?** Compute R/P² along each record. If R/P² is the same for all
   laws (within the floor), J follows from P, θ1 and one elastic calibration of the specimen, with no
   cohesive law involved: report the calibration and its spread. If R/P² depends on the law, J is not
   measurable this way; say so.
3. **Mode mixity** at a0: δ_t/δ_n along the record. σ = dJ/dδ* needs mode-I dominance; report the
   maximum ratio before and after the peak.
4. **δ_f from the tip**: δ* at the instant J first reaches G_c (within 0.5 %) against the law's δ_f.

## Part B — information content (after F1's family exists; post-processing)

For resolution assumptions δ* ± {0.5, 1, 2, 5} µm and J ± {1, 2, 5} % of G_c (stated assumptions),
reconstruct W(δ*) from the truth record and test which members of F1's family F(τ) it excludes.
Report the shrunken σ_c, α, δ_f ranges and the W-band, and compare with F1.3 (a)–(c).

## Rules and stop

Units mm–N–MPa; labels [D]/[H]/[I]; failures reported; PHYSICS_GATES throughout. The brittle laws have
δ_c = 15–59 µm: state plainly where the required δ* resolution exceeds what DIC can deliver.
Deliverables: code with unit tests (J on a cantilever with a known answer; R terms vanish on a
straight specimen), README with the log entry, one figure (J against δ* for three laws, the law's
own ∫σdδ as the line, J(boundary) as markers). At merge: INVERSE_LOG, D34 (record that O1 was
redirected from the gauge opening to the notch tip by D38), STATUS. Part A and Part B may be merged
separately. **Stop for review after Part A.**
