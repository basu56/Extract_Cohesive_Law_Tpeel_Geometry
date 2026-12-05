# Approval request — o1 / Part A, A3 + option C (round 2) — 2026-12-05

The previous request (2026-12-04, answered by decision 2026-12-04-06: A + C, B not approved) is kept as
`APPROVAL_REQUEST_2026-12-04_answered.md`.

**Class B item(s)** (physics-reviewer round 2, `reviews/A3-C_round2.md`, verdict FLAG):
1. §2.4: an unplanned data mask in A3. The "element not failed" frames (S22 > 0 and tslid D < 1) are used for a
   pre-failure ABAQUS δ_n comparison, because the planned window metric cannot be evaluated.
2. §2.6 / PHYSICS_GATES §3: the A3 [H] ≤ 1e-3 is refuted for PsW = −(P/W) sin θ1 in as_s40_am3 (1.35e-3). The
   explanation is an untested [I].
3. §2.1: the M1 wording. My first README draft redefined M1's "mid-plane" as the mid-surface of the bond layer.
   The register means the through-width relation (side face ≈ mid-width plane, plane strain). That draft wording
   has been withdrawn. How M1 and the layer-rotation caveat are to be recorded is your decision.

**Branch / last commit:** o1 @ (this commit)   **Pending since:** 2026-12-05

## What happened
- **Option C [D].** The 0.31 tangential nodal jump at a0 is the rigid rotation of the 0.4 mm layer.
  - With φ_ad (the adherend polar rotation at the a0 face nodes) removed, max |(ii)_s/(ii)_n| = 0.81e-3 … 1.20e-3 over
    the 21 laws. The threshold, fixed before computing, was 0.1.
  - The remainder equals the cohesive δ_s to ≤ 2.7e-5 δ_n. Mode I is confirmed: decision C's "small" branch.
  - Reviewer: in this model the result is nearly guaranteed by construction. The cohesive frame is slaved to the
    adherend faces (|φ_ad − φ_seg| ≤ 5e-7 rad). It adds little that is independent of the accepted cohesive mixity.
- **A3 [D].** These pass the planned 1e-3: P (≤ 5.3e-4), θ1 (≤ 4.3e-4), and the nodal jump jx / jy (≤ 2.9e-4 / 2.2e-4).
  - PsW fails for one law (item 2).
  - The planned cohesive δ_n metric fails for all 21 laws. ABAQUS LE22 stops changing shortly after the element fails
    (final value 1.01–1.11 δ_f), while the separation grows to 0.4–0.85 mm. The mechanism is likely default element
    deletion [H], not verified.
  - Before failure, δ_n agrees to ≤ 3.9e-4 (item 1, an unplanned diagnostic).
- **Load-face term [D].** The Eshelby flux through the loaded face equals −(P/W) sin θ1:
  - to 3.7e-6 on the elastic deck;
  - to 7.2e-7 over the 21 laws;
  - plus a unit test on the coarse T-peel.
  - Reviewer: this is an implementation and sign check, not an independent test of the derivation.
- **V1 incomplete.** The full test suite (SLURM 47113034, tree e0d2036; src/ and tests/ are identical to HEAD) was
  still running at the stop, with no failure in its output so far. `test_log.txt` will be written from it on resume.
- **Reviewer V2: PASS.** It recomputed every C and A3 number from the raw CSVs, and they match.
- **README.** All round-1 reporting items are now in the README (every plan [H] outcome, masks, c0 post-hoc,
  figure labels, δ0/δ_f).

## Evidence
| Item | Value | Floor / gate | File |
|---|---|---|---|
| C: max \|(ii)_s/(ii)_n\|, φ_ad, pre / post peak | 0.84e-3…1.20e-3 / 0.81e-3…1.18e-3 | ≤ 0.1 (fixed before computing) | o1_summary.csv `C_mix_ad_*` |
| C: \|(ii)_s − δ_s\|/δ_n | ≤ 2.7e-5 | — | `C_dev_ad_max` |
| C: φ = cohesive frame identity | ≤ 4.4e-16 mm | 1e-12 | `C_seg_identity` |
| δ_n − jy (second order, ≈ \|jx φ\|/2) | ≤ 1.6e-4 mm, ≤ 9.0e-4 δ_n | — | README |
| A3 P / θ1 / jx / jy | ≤ 5.3e-4 / 4.3e-4 / 2.9e-4 / 2.2e-4 | [H] ≤ 1e-3 | `A3_*` |
| A3 PsW | 3.5e-5…8.8e-4 (20 laws); **1.347e-3 as_s40_am3** | [H] ≤ 1e-3; floor 0.08 % | `A3_PsW` |
| A3 P as_s40_am3 (max at δ 0.953, ABAQUS Δt 0.045 vs tslid 0.12) | 5.25e-4 (S4a: 5.5e-4, same law) | floor 0.04 % P_peak | `A3_P`, S4a README |
| A3 δ_n, planned window metric | 4.9…54 (LE22 frozen after failure) | [H] ≤ 1e-3 | `A3_dn` |
| A3 δ_n, pre-failure diagnostic (unplanned mask) | ≤ 3.9e-4; δ_s ≤ 2.4e-5 δ_n,max; S22 vs t_n ≤ 2.3e-3 (sw_s55), 1.33e-3 (as_s40_am3) | — | README |
| load-face flux / PsW − 1 | 3.7e-6 (elastic deck), ≤ 7.2e-7 (21 laws) | — | `loadface_flux_rel_max` |

## Physics reading
- **Mixity [D within the model].** The cohesive element sees mode I. The raw in-plane jump of the bond faces
  contains the layer rotation × (g + jy), and it must be removed before a DIC jump is read as a separation. The
  correction matters for δ_s. For δ_n it is second order (≤ 9e-4 δ_n here).
- **Not tested.**
  - The through-width part of M1 (side surface vs mid-width) cannot be tested in a 2D plane-strain model.
  - Real adhesive shear across the 0.4 mm layer is absent from the model (no adhesive bulk).
  - The sensitivity of φ to the evaluation point (DIC subset size) was not tested.
- **A3.** The cross-solver agreement of the measurables P, θ1 and jump is at the known S4a level. PsW = P sin θ1
  combines the P and θ1 differences.
  - The as_s40_am3 excess sits in propagation, where ABAQUS ran much smaller increments (0.045 vs 0.12).
  - Viscous regularisation is time-step dependent, so increment-size dependence is the likely cause [I]. It is
    not tested.
  - ABAQUS's cohesive output after element failure is not an observable of the separation. The comparable
    measurable is the nodal jump, which agrees.

## Options
| Option | What it changes (physics, assumptions, scope) | Cost | What I will do next |
|---|---|---|---|
| A | Accept as reported:<br>- the pre-failure mask as a disclosed diagnostic;<br>- A3 δ_n settled by the pre-failure diagnostic plus the jump agreement;<br>- the PsW excess (as_s40_am3) as the known cross-solver level, with the increment-dependence [I] left open.<br>Record M1 unchanged and untested (through-width), plus a separate entry (D41 / ASSUMPTIONS, your wording) for the in-plane layer-rotation correction of the DIC jump, with the formula. | none | finish the test log; reviewer round 3 on V1 and the wording; merge Part A if PASS; stop |
| B | As A, but investigate PsW under PHYSICS_GATES §3 first: rerun as_s40_am3 in tslid.fe with the ABAQUS increment sizes (schedule from the ABAQUS frames). This tests the increment-dependence [I]. Same physics and settings, time schedule only. Needs a `--schedule-from <abq csv>` option in `o1_run.py` (the existing `incremental.run(schedule=…)` hook). | 1 tslid run, ~20 min × 4 threads | as A after the rerun, reporting whether ΔPsW drops below 1e-3 |
| C | As A or B, plus establish the LE22 freeze mechanism from the deck and the ABAQUS documentation (element deletion / STATUS) | reading only | add to README |
| Stop the job | — | — | tag failed/o1-20261205, no merge |

## Agent recommendation (a recommendation, not a decision)
I recommend B together with C, then merge Part A.
- The PsW excess is small and consistent with the S4a level, but the contradiction protocol asks for the numerics
  to be separated, and one schedule-matched rerun does that cheaply.
- For M1: keep the register's M1 unchanged as an untested through-width assumption, and add the in-plane
  layer-rotation correction of the DIC jump as its own entry. They are different effects.
- The "element not failed" mask is only a diagnostic and changes no planned result. Accepting it as disclosed costs
  nothing.

## Decision (filled by the user, then recorded as D<n>)
