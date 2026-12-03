# O1 — Gauge-point opening as an additional observable (D34)

Written by Claude Web, 2026-12-03. Branch `o1-gauge-opening`. Start after the I1a review. Read
first: CLAUDE.md, STATUS, D29, D32, `docs/solver/ADJOINT.md`, the S5a/S5b entries of SOLVER_LOG,
I2d in I1_I2_INSTRUCTIONS.md. Do not edit `src/tslid/inverse/{data,forward,gauss_newton}.py`
(session A owns them); add new modules instead.

## Why

The load P(u) is the primary record. The opening between two points on the adherends, measured
as a virtual extensometer by DIC, is a second quantity an experiment can provide without new
instrumentation. The question is whether it adds information about the traction–separation law,
in particular whether it changes the weak σ_c–α direction found in S5c. The mouth openings did
not (cos −0.95, S5c); the gauge points sit elsewhere and are measured differently, so the answer
is not assumed. Report it either way.

## Definitions

- **Gauge points.** One point on each arm, a distance x_g inboard of the load line (towards the
  crack tip), at a height y_g measured from the crack plane. Both are model inputs. Proposed
  default: x_g = 2.4 mm, y_g at the arm mid-thickness. **The user confirms the default before
  production runs**; until then use the default and flag it.
- Snap each point to the nearest mesh node; report the actual coordinates.
- **Observable.** The extensometer opening δ_g = |x_U − x_L| − |X_U − X_L| (change in distance
  between the two material points, as a DIC virtual extensometer measures it). Also record the
  vertical relative displacement u2_U − u2_L for comparison; report the difference between the
  two definitions over the record.
- δ_g is an observation, not a loading quantity: the gauge points carry no load and δ_g is not
  work-conjugate to P.
- **Binning.** δ_g is sampled on the same u bins as P (D29); data, model and sensitivities pass
  through the same operator.
- **Noise.** Independent Gaussian, s_g as a study variable (D32); not tied to any experiment.

## Steps

1. **Deck and extraction.** Add the gauge node set to `build_tpeel_inp.py` (new decks only;
   production decks are copied, never edited). For the existing ABAQUS truths, extract the
   gauge-node displacements from the existing ODBs if full-field U was written every increment
   (STATUS says it was); otherwise add a history output and rerun only the cases needed. Report
   which path was taken.
2. **tslid output.** Add δ_g (both definitions) to the T-peel outputs, next to the mouth openings.
3. **Verification against ABAQUS.** δ_g(u) for all 23 laws: max and rms difference relative to
   max δ_g. Gate: same order as the S4a load agreement; report if not.
4. **Sensitivities.** Direct (S5a path) and adjoint (S5b path) for the binned δ_g with respect to
   (ln σ_c, ln G_c, α). Verify against central finite differences under the replayed schedule and
   det_env, as in S5a. Report the agreement.
5. **Information content.** At `sw_s40` and `sw_s21`, pre-peak and full windows:
   - F = F_P + F_g with s_P and s_g as variables. Because the bounds scale with s, report them as
     functions of the ratio r = (s_g/max δ_g)/(s_P/P_peak) over r ∈ [0.1, 10].
   - For each r: the CRBs of the three parameters, the weakest eigenvector, and its angle to the
     P-only weak direction.
   - The cosine between the δ_g sensitivity columns for ln σ_c and α, against the same quantity
     for P and for the mouth opening.
   - One sentence: does δ_g change what the record determines? [H: little, if δ_g, like the mouth
     opening, is set by the same cohesive-zone length. Report what is found.]

## Rules

Units mm–N–MPa; x64; det_env for FD checks; heavy jobs via sbatch; [D]/[H]/[I] labels; failed
runs reported.

## Deliverables and stop

- Code in `src/tslid/fe/` (output, sensitivity hooks) and new `src/tslid/inverse/observables.py`
  (binning and Fisher assembly for multiple observables). Tests for the extensometer definition
  (rigid-body motion gives zero δ_g) and for the binning.
- `results/inverse/O1_gauge_opening/README.md` with the log entry, tables and one figure
  (CRB against r; FIGURE_DESIGN.md rules).
- Session log. At merge: INVERSE_LOG entry, D34, STATUS. Tell session A that I2d can reuse
  `observables.py`.

**Stop for review.**
