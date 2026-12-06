# Approval request — f1 / F1.1 — 2026-12-06

**Class B item(s):** GOVERNANCE §2 cost rule / request "Deliverables and stop": completing the approved profile
grid needs a total of ≈ 270 core-h (range ≈ 250–310). That is above the request's stop-and-report limit of 250 and close to
2× the plan estimate (90–145; 2× = 290). Any way of finishing (more budget, or a smaller grid than the approved one)
needs the user's decision.
**Branch / last commit:** f1 @ (this commit)   **Pending since:** 2026-12-06
(The answered F1.0 request is archived unchanged as `APPROVAL_REQUEST_F1.0.md`.)

## What happened
- [D] SLURM 47126381 (array 0–7, 20 h limit, resubmission 1 of 2): task 3 (`as_s21_am3` down) **COMPLETED** after 18 h 17 min.
  The other seven tasks hit **TIMEOUT** at 20 h 00 min. No failed or non-converged evaluation is logged (every logged evaluation `ok`).
- [D] Cost so far: 7 × 20.0 + 18.3 = **158.3 core-h** of SLURM time (156.1 h of logged evaluation wall time).
- [D] Grid: **30 of 60 points done** (truth points included), **6 in progress** (resumable from their JSONs) and **24 not started**.
  Done points cost 130.0 h in total, 4.3 h each on average (range 0.7–11.1 h). The plan assumed 1.35–2.25 h per point.
  Points far from the truth need 6–27 LM evaluations, against the plan's 3–5.
- [I] Finishing the remaining 30 points at the observed mean cost adds ≈ 115 core-h, for a total of **≈ 270** core-h.
  Also, one chain (`sw_s40` down: 1 point in progress + 4 points) needs ≈ 20 h by itself, so a third 20 h array could time out again.
  Only one resubmission is left (run-task §2.3).
- I did not resubmit, because doing so would knowingly cross the 250 limit.

## Evidence (provisional profile; V2, V3 and review are NOT done, so nothing here is a result)
r* = √(2J/n_bins)·s/P_peak, using the best accepted J. For in-progress points r* is an upper bound.
Files: `/scratch/negishi/basu56/tslid_runs/f1/profile/<truth>_s<σc>.json`.

| Truth | Chain | σ_c done (r*) | In progress (r* bound) | Not started |
|---|---|---|---|---|
| sw_s40 | up | 40 (9e-6), 43 (8.0e-4), 47 (1.9e-3), 52 (3.4e-3) | 58 (5.7e-3) | 65, 72, 80 |
| sw_s40 | down | 37 (8.0e-4), 34 (1.7e-3) | 30 (3.2e-3) | 25, 20, 15, 10 |
| as_s21_am3 | up | 21 (7e-6), 23 (1.7e-3), 25.5 (3.5e-3), 29 (5.9e-3), 34 (9.1e-3) | 40 (1.30e-2) | 48, 57, 68, 80 |
| as_s21_am3 | down | 19 (2.3e-3), 17 (6.9e-3, α=−10), 15 (1.4e-2, α=−10), 12.5 (2.6e-2, α=−10), 10 (4.2e-2, α=−10) | — | — (chain complete) |
| sw_s21 | up | 21 (4e-6), 23 (2.1e-3), 25.5 (4.6e-3), 29 (8.1e-3) | 34 (1.33e-2) | 40, 48, 57, 68, 80 |
| sw_s21 | down | 19 (2.2e-3), 17 (4.8e-3), 15 (8.6e-3) | — | 12.5, 10 |
| as_s40_a7 | up | 40 (1e-5), 43 (2.9e-3, α=20), 47 (6.6e-3, α=20), 52 (1.05e-2, α=20) | 58 (1.42e-2, α=20) | 65, 72, 80 |
| as_s40_a7 | down | 37 (2.1e-3), 34 (3.8e-3), 30 (5.8e-3) | 25 (8.4e-3) | 20, 15, 10 |

| Item | Value | Limit | Source |
|---|---|---|---|
| Core-h used | 158.3 | 250 (request) | sacct 47126381 |
| Projected total, full grid | ≈ 270 (≈ 250–310) | 250; 2× plan = 290 | mean 4.3 h/point × 30 remaining points [I] |
| Projected total, option B | ≈ 200–215 | 250 | ≈ 5 partial + 7–10 new points [I] |
| Resubmissions left | 1 of 2 | run-task §2.3 | session logs |

## Physics reading (provisional, unreviewed; for context only, not interpretations)
- [D, provisional] The α box is reached much sooner than the plan's [I] estimate (σ_c ≈ 109). `as_s40_a7` sits at α = 20
  from σ_c = 43 upward, and `as_s21_am3` sits at α = −10 for σ_c ≤ 17. Members inside τ = 1e-2 on those sides are
  therefore **box-limited** and will be labelled so, as decided on 2026-12-04. Near the truth, the local slope dα*/d ln σ_c is
  ≈ 13 (`sw_s40`) and ≈ 11.5 (`sw_s21`), as [H1] predicts, but ≈ 28 (`as_s21_am3`) and ≈ 44 (`as_s40_a7`) for the α ≠ 0
  truths. [H1] is tested in V3, not here.
- [D, provisional] G_c*: |ΔG_c|/G_c ≤ 0.31 % at the non-box-limited points, and up to 0.65 % at box-limited points
  (`as_s40_a7` σ_c 58). [H1] said within 0.1 %. This is tested in V3.
- [D, provisional] `sw_s21` up: α* goes from 3.87 (σ_c 29) to 12.04 (σ_c 34, in progress, 3 evaluations). This may be a
  jump, which triggers the F1.1.2 reverse re-trace once the point is finished.
- r* rises monotonically away from the truth on every chain so far. A point beyond the first finished point with r* > 1e-2
  (the largest C6 τ) would not enter any F(τ) if that stays true. That monotonicity is an observation from 30 points, not a guarantee.

## Options
| Option | What it changes (physics, assumptions, scope) | Cost | What I will do next |
|---|---|---|---|
| A | Raise the F1.1 budget to ≈ 320 core-h and finish the approved grid unchanged. Resubmission 2 of 2 with a 48 h limit (scheduling only; physics, code and data unchanged). | ≈ 115 core-h more (total ≈ 270, could reach ≈ 310) | resubmit the same command with `--time=48:00:00`, then WAITING |
| B | Truncate each chain at its first **finished** point with r* > 1e-2 (the largest τ in C6). This brackets the outer edge of F(1e-2) on every side. The grid inside the bracket stays as approved, and the six in-progress points are finished unless their side is already bracketed (`as_s40_a7` up is: σ_c 52 has r* 1.05e-2). The tables for τ ≤ 1e-2, F1.2 and F1.3 are unaffected. The profile curve r*(σ_c) beyond τ = 1e-2 is not traced (stated in the README). | ≈ 40–55 core-h more (total ≈ 200–215) | add a `--r-stop 1e-2` chain-stop rule to `f1_profile.py` (V1 unit test, no physics change), resubmit 2 of 2 with a 48 h limit, then WAITING |
| C | Like B, but at a lower stop level (e.g. 3e-3). This drops τ = 1e-2 from F1.2 and F1.3. | smallest | as B |
| Stop the job | — | 0 | tag failed/f1-20261206, no merge |

## Agent recommendation (a recommendation, not a decision)
B. Every quantity the request asks for (F(τ) for τ ∈ C6, the W/G_c and σ_c bands, the F1.3 ranking) depends only on
points with r* ≤ 1e-2 plus one bracketing point beyond on each side. B keeps those points, keeps the approved grid inside
that range, and stays under the 250 limit. With A, about 40 % of the remaining cost goes to points that would enter no
family. A separate matter for you, not part of this request: the α box binds on two of the four truths inside τ = 1e-2
(table above), so on those sides the family width will be partly set by the box.

## Decision (filled by the user, then recorded as D<n>)
