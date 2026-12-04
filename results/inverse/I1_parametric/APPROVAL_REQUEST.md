# Approval request — i1 / I1a — 2026-12-03

**Class B item(s):** limit — the physics-reviewer flagged in round 2 (run-task: at most two review
rounds; a remaining FLAG stops the job). The round-2 items were fixed (below), but they have not been
re-reviewed, and the merge needs your permission for a third round (or a merge without it).
**Branch / last commit:** `i1` @ see the final message of this session   **Pending since:** 2026-12-03

## What happened
D37 was carried out. The s1/s3 rerun: 16/16 reach the I1a best minimum, with 0 E2 halvings
(`i1a_rerun.csv`) [D]. The J-scan: the non-smoothness persists with the replayed schedule
(`i1a_jscan.csv`) [D]; the cause is not labelled. A deterministic rerun reproduces an I1a end point
bitwise [D]. Review round 2 (`reviews/I1a_round2.md`) was a FLAG on three items, all fixed on the branch:
1. The README claimed [D] that at 7 of 9 J-scan points "the output does not depend on the increment
   sequence". That claim is withdrawn. It is now stated that the replay demonstrably differed from the
   adaptive run inside the window at only 2 of 9 points (increment and cutback locations were not
   saved), so the schedule test is weak at the non-smooth points.
2. "6 of 8" θ̂ with G_c > 0.4 is corrected to 7 of 8.
3. Code defect in this job's optimizer (`gauss_newton.py`): an xtol or ftol stop produced by E2
   backtracking was reported as "converged". It is now labelled "E2-blocked … not converged", and the
   unit test asserts this. No I1a or rerun result is affected (0 halvings).

## Evidence
| Item | Value | Gate | File |
|---|---|---|---|
| Rerun s1/s3 reach the best minimum | 16/16, max \|Δθ\| ≤ 6.5e-6 | 1e-3 | `i1a_rerun.csv` |
| J-scan quadratic-fit residual / range | 0.23 adaptive, 0.33 replay | non-smoothness disappears → [D] | `i1a_jscan.csv` |
| Deterministic rerun of an I1a point | J bitwise identical, same 928 increments, 40 cutbacks | V2 | README Verification |
| Bias gate | 24/24 | 20 % | `i1a_bias.csv` |
| G3 / G4 | pass | E4/E5 1 %, E6 2 % | `i1a_energy.csv` |

## Physics reading
The I1a estimates and the bias gate are unaffected by D37 or by the round-2 items. Still open: an
optimum lying on the E2 cap cannot be found by shortening along the step. That matters for noisy fits
(I1b, paused by D38) and for I1d, not for I1a. Also open: the cause of the non-smooth J near
φ_e = ½, α = −5.

## Options
| Option | What it changes | Cost | What I will do next |
|---|---|---|---|
| A | Allow a round-3 review of the fixed README and code; merge if PASS | ≈ 15 min | review → rebase on main (D38/D40 now on main) → INVERSE_LOG, D37, STATUS → full tests → fast-forward main → tag `checkpoint/i1a-<date>` |
| B | Merge now on the round-2 fixes, without another review | none | the same merge steps |
| Stop the job | — | — | tag `failed/i1-<date>`, no merge |

## Agent recommendation (a recommendation, not a decision)
A. The fixes are a withdrawn over-claim, a count and a mislabelled stop. A short round 3 checks them
independently before they reach `main`, and it is cheap.

## Decision (filled by the user, then recorded as D<n>)

Option A. "D37 (5): review round 3 authorized by the user (2026-12-04) as an exception to the two-round limit, for the round-2 fixes." Decision file: `docs/requests/decisions/2026-12-04-01_i1_I1a_round3.md` (on main). Recorded as D37 (5).
