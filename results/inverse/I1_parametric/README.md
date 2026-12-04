# I1 — parametric inversion baseline (results)

Request: `docs/inverse/I1_I2_INSTRUCTIONS.md` (D31; D32 header note). Plan: `PLAN.md`.
Noise levels are **assumed** throughout (D31, D32: s is a study variable; the Cramér–Rao bound
scales exactly with s). Labels: [D] demonstrated, [H] hypothesis, [I] interpretation.

## Files

| File | Content |
|---|---|
| `i1a_starts.csv` | one row per start (64): θ₀, θ̂, error vs truth, J, status, RMS residual / P_peak, χ²/bin at s = 1e-3 and 1e-4 P_peak, last relative J decrease, evaluations, wall, cutbacks |
| `i1a_bias.csv` | one row per case × window (8): minima count, best start, measured vs predicted bias, relative error, gate, CRB sd at s = 1e-3, bias/CRB at s = 1e-3 and 1e-4 |
| `i1a_g2.csv` | G2 over every logged iterate of every start: φ_e max, box, iterates on the E2 cap and on each bound, failed forward runs |
| `i1a_energy.csv` | G3/G4 at the 8 identified laws: E4–E6 (D26 front window), P_peak and pre/post-peak load vs the ABAQUS truth |
| `i1a.png/.pdf` | J against accepted iterate, every start, 4 cases × 2 windows |
| `i1a_bias.png/.pdf` | measured vs predicted bias in units of the CRB sd at s = 1e-3 P_peak, grey band = ±20 % gate |
| `i1a_cost.txt` | core-hours of the array |
| `i1a_jscan.csv` | D37 (4) J-scan at the stalled end point `as_s40_a7` prepeak s1: J grid, quadratic-fit residual, second differences, cutbacks, adaptive vs replayed schedule |
| `i1a_rerun.csv`, `i1a_rerun_logs/` | D37 (2) rerun of starts s1, s3 with E2 backtracking and redrawn admissible starts: per start evaluations, accepted steps, E2 halvings, stop, J, distance to the I1a best θ̂; the 16 iterate logs (144 kB) |
| `i1a_logs/` | the per-start iterate logs (JSON) and truth Jacobians (NPZ) that every table is computed from (1.3 MB; copy of `/scratch/negishi/basu56/tslid_runs/inverse_I1a/`), and the `*_hat_source.json` of the energy runs |

Reproduce: `uv run --locked --extra fe python scripts/inverse/i1a_analysis.py results/inverse/I1_parametric/i1a_logs results/inverse/I1_parametric`
(the G2 check reads K0 from the truth deck JSON on scratch, falling back to 8500).
Energy runs: `scripts/inverse/i1a_energy.py build …` (8 decks) → `scripts/inverse/run_i1a_energy.sh`
(SLURM 47039548) → `scripts/inverse/i1a_energy.py check …`; outputs in
`/scratch/negishi/basu56/tslid_runs/i1/i1a_energy/`.

## Settings — user decisions D37 (2026-12-03, on the I1a review)

Quoted from the user's decisions:

1. "Bounds: the optimizer search box is NOT the D9 generation range. Rule: search box ⊇ generation
   range, limited only by forward-model validity. Keep σ_c ∈ [10, 60], G_c ∈ [0.1, 0.8], α ∈ [−5, 10].
   No rerun for this. Re-state in the README that the bias gate is evaluated with this box."
2. "E2: projection is retired from I1b onward. Starts are drawn from the admissible set (redraw any
   with φ_e > 0.5). Steps that leave the admissible set are shortened along the step (backtracking),
   not projected. I1a best estimates stand, because E2 is inactive at all eight θ̂; verify and state the
   φ_e of each θ̂. Rerun starts s1 and s3 for all 8 case × window combinations with the new handling,
   and report whether they now reach the best minimum."
3. "Stopping: max 30 accepted steps and max 60 forward evaluations. Do not re-evaluate a trial within
   1e-6 (relative) of an already evaluated θ."
4. "Non-smooth J: one targeted check at one stalled end point (as_s40_a7 prepeak s1). Evaluate J on a
   3×3 grid in (ln σ_c, α) with step 1e-3, once with the adaptive schedule and once with a fixed schedule
   replayed from the centre point (det_env). Report whether the non-smoothness disappears with the fixed
   schedule. Label the cause [D] only if it does."

How they were applied:

- **Box (1).** The bias gate below is evaluated with the search box σ_c ∈ [10, 60] MPa, G_c ∈ [0.1, 0.8]
  N/mm, α ∈ [−5, 10]. It acted on the I1a results [D]: 396 of 1182 iterates have G_c > 0.4; LHS starts
  s4, s6, s7 begin at G_c 0.551, 0.740, 0.447; 7 of the 8 best θ̂ have G_c > 0.4 (by 1.4e-6 – 7.1e-4
  relative). The σ_c lower bound is a constant 10 MPa (not D12's G_c-dependent bound), consistent with
  the rule. (An earlier draft said the box "did not act on any result"; that was wrong.)
- **E2 in I1a (2).** The I1a array used projection (`e2="project"`, now legacy): an inadmissible point
  was moved onto φ_e = ½ − 1e-9, start points included (raw LHS s0 φ_e 0.504, s1 1.09, s3 0.508 were
  projected). φ_e at the eight I1a best estimates [D]:

  | case | window | best start | φ_e(θ̂) | iterates of the best start on the E2 cap |
  |---|---|---|---|---|
  | `sw_s40` | prepeak | s5 | 0.2353 | 0 |
  | `sw_s40` | full | s2 | 0.2352 | 0 |
  | `as_s40_a7` | prepeak | s5 | 0.2352 | 0 |
  | `as_s40_a7` | full | s5 | 0.2353 | 0 |
  | `sw_s21` | prepeak | s6 | 0.0649 | 0 |
  | `sw_s21` | full | s2 | 0.0649 | 0 |
  | `as_s21_am3` | prepeak | s5 | 0.0649 | 0 |
  | `as_s21_am3` | full | s6 | 0.0649 | 0 |

  E2 is inactive at every θ̂ (φ_e ≤ 0.24), and the best starts (s2, s5, s6) began from admissible LHS
  points and never touched the cap, so the I1a best estimates do not depend on the projection.
  Under the new rule the raw s0 point (φ_e 0.504) would also be redrawn; s0 is not part of the D37
  rerun (from a slightly projected start it reached the best minimum in 6 of 8 combinations, and the
  equal-misfit α valley in a seventh).
- **New handling (2, 3), from I1b on and in the s1/s3 rerun:** `gauss_newton.py` `e2="backtrack"`
  (default): `admissible_start` redraws an inadmissible start uniformly in the box (seed (20261116, k));
  a trial that leaves E2 is shortened by halving along the step; an inadmissible start is refused.
  Stopping: 30 accepted steps, 60 evaluations, xtol after an accepted step (a small step after a
  rejection is reported as "damping-limited", not converged), ftol, μ > 1e12; a trial within 1e-6
  (relative) of any evaluated θ is not evaluated and counts as rejected.
  **Correction after review round 2** (code fix in this job, Class A, no run affected): the rerun code
  (5683bac) reported an xtol or ftol stop as "converged" also when the small step had been produced by
  E2 backtracking. Shortening along the step is not a stationarity test on the cap: on the synthetic
  test problem with an E2-active optimum it stopped as "xtol converged" at a cap point with a large
  tangential gradient (reviewer). Such stops are now labelled "E2-blocked … not converged". None of
  the 16 reruns or I1a is affected (0 halvings in the reruns; I1a used projection). How to find an
  optimum that lies on the E2 cap (I1b noisy fits, I1d) is not solved by this and is open. Tests:
  `test_e2_backtracking_never_projects_and_stopping_rules`. Redrawn starts: s1 → σ_c 13.45, G_c 0.145,
  α −2.82 (φ_e 0.073); s3 → σ_c 58.33, G_c 0.421, α −2.86 (φ_e 0.476).
- **Trust-region cap** |Δθ| ≤ (0.5, 0.5, 3.0) per step with direction kept, and an active set on box
  bounds (commits 8d12d8d, 34918d7, after the smoke runs). These stay unchanged. **In the I1a array**
  (before D37) the request's "30 iterations" was implemented as 30 forward evaluations including
  rejected trials ("max_iter"), and near-identical trials were evaluated again (e.g. `as_s40_a7`
  prepeak s1, k = 8–11, same θ to ~1e-5, J 482030). D37 (3) replaces both from I1b on and in the rerun.

- **D37 (5)** (decision file `docs/requests/decisions/2026-12-04-01_i1_I1a_round3.md`, Option A): review round 3 authorized by the user (2026-12-04) as an exception to the two-round limit, for the round-2 fixes. Report: `reviews/I1a_round3.md`.

### D37 (4): J on a 3×3 grid at the stalled end point `as_s40_a7` prepeak s1 [D]

Script `scripts/inverse/i1a_jscan.py` + `run_i1a_jscan.sh`. SLURM **47041338** (adaptive) and
**47041339** (replay), 9 + 9 forward runs (no sensitivities), det_env (1 MKL thread), all COMPLETED,
20–36 min each (≈ 7 core-hours with the 2-CPU allocation per task). Result table `i1a_jscan.csv`.

- **Grid.** The end point c (θ̂ of s1: φ_e = ½ − 1e-9, α = −5) is a corner of the admissible set, so a
  grid centred on c would run inadmissible laws (φ_e > ½ is forbidden by G2, α < −5 lies outside the
  box). The grid is therefore one-sided with c as a corner: ln σ_c = c + {−2h, −h, 0}, α = c + {0, h, 2h},
  h = 1e-3, ln G_c fixed (φ_e 0.498–0.500). "Centre point" = the grid centre (−h, +h), whose adaptive
  increment end times were replayed at all nine points. The replay is the existing `schedule=` mode of
  `incremental.run`: each increment ends on the next scheduled time, and a failed Newton attempt is cut
  back and continued to the same scheduled time. So the off-centre replays are not strictly identical
  schedules: they had 23–68 cutbacks and 944–966 increments (centre replay: 1 cutback, 930).
- **J grid** (s = 1e-3 P_peak, pre-peak window, 65 bins; rows ln σ_c offset −2h, −h, 0; columns α
  offset 0, h, 2h):

  | Δln σ_c | adaptive: α+0 | α+h | α+2h | replay: α+0 | α+h | α+2h |
  |---|---|---|---|---|---|---|
  | −2h | 473950.9 | 475346.6 | 475034.2 | 475018.9 | 475025.9 | 475034.2 |
  | −h | 474776.0 | 475463.0 | 476776.8 | 474776.0 | 475463.0 | 476776.8 |
  | 0 (c) | 474527.4 | 474534.2 | 474541.1 | 474527.4 | 474534.2 | 474541.1 |

- **Answer: the non-smoothness does not disappear with the replayed schedule** — with the limitation
  below: the replay could only be compared with a genuinely different schedule at 2 of the 9 points. Residual of a full
  quadratic fit to the 9 values: 0.23 of the J range (adaptive) vs 0.33 (replay). Second differences
  along α in the row Δln σ_c = −h: 627 with both schedules (rows −2h replay and 0: 1.4 and 0.015). Along
  ln σ_c at α+2h: 475034 → 476777 → 474541 with both schedules (non-monotone; d2 = −3978). The cause
  is therefore **not** labelled [D] (D37 (4)).
- What the scan shows [D]: at 7 of 9 points the binned response is the same with both schedules to
  ≤ 3e-10 N. [I] Most plausibly both modes took the same increments inside the window there (the
  off-centre replays cut back 23–68 times, which inserts increments of their own). This is **not**
  evidence that the output is independent of the increment sequence: D16 gives a non-zero increment
  dependence, and the per-point increment times and cutback locations were not saved (only totals).
  So at those 7 points, including points 3 and 5 that carry the non-smoothness (bins 60–61 deviate by
  +0.96 / −1.7 N from point 4 under replay), it is not shown that a different schedule was actually
  run inside the window. At points 0 and 1 (Δln σ_c = −2h, α+0/α+h) the two modes do differ: by up to
  0.75 / 0.88 N in the last 4 / 13 bins (from bin 52 at point 1), J by 1068 / 321. The replay removed
  that part of the scatter in row −2h.
  The non-smooth values come from isolated load dips of ≈ 0.3–2 N (load ≈ 350–390 N) in the last
  ~13 bins of the window (bins 52–64 of 65). At this law the load is already falling there
  (388 → 353 N), so these bins are past the law's own peak. In row −h the dips at bins 60–61 change by up
  to 2 N between α+0 and α+2h, identically under both schedules.
- [H, not tested] Discrete events in the softening response of this near-limit law (φ_e ≈ ½, α = −5:
  the most brittle law the admissible set allows) that occur at slightly different load steps
  when θ changes, e.g. a local snap-through of one cohesive element. A snap-back of the global
  response has not been excluded. Not pursued: D37 (4) asked for one targeted check.

### D37 (2): s1/s3 rerun with the new E2 handling [D]

16 inversions (4 cases × 2 windows × starts s1, s3), `scripts/inverse/run_i1a_rerun.sh`, code 5683bac,
`--e2 backtrack --max-accepted 30 --max-eval 60`. SLURM **47041350** (tasks 0–7, 4 threads) and
**47041676** (tasks 8–15, 2 threads on a 4-CPU allocation), all 16 COMPLETED in 2.1–5.6 h wall,
**201 core-hours** (allocated CPUs × elapsed). (A first submission, 47041337, and tasks 8–15 of 47041350
were cancelled before they ran, because they could not finish before the 2026-12-04 maintenance
reservation.) det_env was off (multi-thread MKL: results can differ in the last digits from run to
run, unlike the 1-thread I1a array). Logs: `i1a_rerun_logs/` (144 kB); table: `i1a_rerun.csv`
(`scripts/inverse/i1a_rerun_summary.py i1a_rerun_logs i1a_logs i1a_rerun.csv`).
Both starts were redrawn (raw LHS points inadmissible): s1 → φ_e 0.073, s3 → φ_e 0.476.

**Answer: all 16 now reach the best minimum** (in I1a, s1 and s3 failed in all 8 combinations).

| case | window | start | evaluations | accepted | stop | J (I1a best) | max \|Δθ\| vs I1a best θ̂ |
|---|---|---|---|---|---|---|---|
| `sw_s40` | prepeak | s1 | 9 | 8 | xtol | 0.0036677 (0.0036677) | 6.4e-7 |
| `sw_s40` | prepeak | s3 | 12 | 8 | xtol | 0.0036677 (0.0036677) | 7.6e-8 |
| `sw_s40` | full | s1 | 13 | 12 | xtol | 0.015808 (0.015808) | 5.1e-6 |
| `sw_s40` | full | s3 | 12 | 11 | xtol | 0.015808 (0.015808) | 5.7e-6 |
| `as_s40_a7` | prepeak | s1 | 14 | 13 | xtol | 4.3172e-4 (4.3172e-4) | 1.7e-7 |
| `as_s40_a7` | prepeak | s3 | 12 | 11 | xtol | 4.3172e-4 (4.3172e-4) | 5.5e-7 |
| `as_s40_a7` | full | s1 | 15 | 14 | xtol | 0.019606 (0.019606) | 6.5e-6 |
| `as_s40_a7` | full | s3 | 11 | 10 | xtol | 0.019606 (0.019606) | 6.3e-6 |
| `sw_s21` | prepeak | s1 | 11 | 10 | xtol | 3.6032e-5 (3.6032e-5) | 3.0e-8 |
| `sw_s21` | prepeak | s3 | 9 | 8 | xtol | 3.6032e-5 (3.6032e-5) | 2.7e-8 |
| `sw_s21` | full | s1 | 10 | 9 | xtol | 0.0030718 (0.0030718) | 5.4e-9 |
| `sw_s21` | full | s3 | 11 | 10 | xtol | 0.0030718 (0.0030718) | 9.2e-9 |
| `as_s21_am3` | prepeak | s1 | 11 | 10 | xtol | 1.7272e-5 (1.7272e-5) | 7.4e-9 |
| `as_s21_am3` | prepeak | s3 | 15 | 10 | xtol | 1.7272e-5 (1.7272e-5) | 7.6e-7 |
| `as_s21_am3` | full | s1 | 11 | 10 | xtol | 0.0087017 (0.0087017) | 6.5e-7 |
| `as_s21_am3` | full | s3 | 11 | 10 | xtol | 0.0087017 (0.0087017) | 7.2e-7 |

- Every stop is xtol after an accepted step (converged); 9–15 evaluations, 8–14 accepted steps, well
  inside 30/60. 0 failed forward runs. Every evaluated point admissible (φ_e ≤ 0.476, the s3 start).
- **The E2 backtracking never acted**: 0 halvings in all 16 runs; no trial step left the admissible set.
  So the rerun shows that admissible starts suffice here; it does not exercise the backtracking itself
  (that is covered only by the unit test).
- `as_s21_am3` prepeak s3 reached the α = −5 bound (iterates 2–4), had 4 rejected trials in a row
  (k = 5–8, trial α ≈ −2.9, J 246–254 vs 163; increasing μ barely changed the trial, [I] because the
  α step cap 3.0 rather than the damping set the step), then left the bound at k = 9 and converged.
- [I] In I1a, s1 started projected onto the E2 cap (raw φ_e 1.09) and s3 just under it (0.508 →
  projected); both then drifted to the corner φ_e = ½, α = −5 and stalled or ran out of budget. From
  admissible redrawn starts (one far from the cap, one near it) the same optimizer converges. This
  points to the start handling (projection onto the cap) and the 30-evaluation budget, rather than a
  second minimum, as the cause of the I1a failures. The I1a end points themselves were not re-tested.
- s1 and s3 here are redrawn points, not the I1a points: the comparison is "new handling vs old
  handling", not "same start, different optimizer".

---

## I1a — noise-free cross-solver recovery and the solver-mismatch bias — 2026-12-03 — branch `i1`

**Review: round 1 FLAG** (physics-reviewer: D9 bound change without approval; E2 by projection;
"not minima" / "optimizer property" claims not supported; README errors, now corrected below). The
user decided the open items on 2026-12-03 (D37, Settings above); D37 (2) rerun and D37 (4) J-scan done
(below). **Round 2 FLAG** (`reviews/I1a_round2.md`): (1) over-claimed J-scan statement, (2) "6 of 8" →
7 of 8, (3) E2-backtracking stops mislabelled as converged in `gauss_newton.py`. All three fixed in
this README and the code. **Round 3 PASS** (`reviews/I1a_round3.md`), authorized by the user as an
exception to the two-round limit (D37 (5), `APPROVAL_REQUEST.md`). Round 1: `reviews/I1a_round1.md`.

**Built.** (earlier session, commits ee6577d…2b241d6) `src/tslid/inverse/data.py` (ABAQUS record,
D29 bins, noise), `forward.py` (tslid.fe production solve + S5a direct sensitivities, own adaptive
schedule per evaluation, D24 settings), `gauss_newton.py` (projected Levenberg–Marquardt, Marquardt
scaling, Nielsen damping update, active set, step cap, E2 projection, D31 stopping rules),
`tests/inverse/test_i1_tools.py`, `scripts/inverse/{i1a_invert.py, run_i1a.sh}`. This session:
`scripts/inverse/i1a_analysis.py` (start classification, misfit as RMS and χ²/bin, G2 over all iterates,
cost, bias figure) and `scripts/inverse/{i1a_energy.py, run_i1a_energy.sh}` (G3/G4 at θ̂).

Runs: SLURM array **45977028** (68 tasks, all COMPLETED; code 34918d7 = the current optimizer code):
4 truth cases × 2 windows × 8 Latin-hypercube starts (seed 20261116, the same starts for every case)
+ 4 truth evaluations (model and binned Jacobian at θ_true). SLURM **47039548**: 8 forward runs at θ̂.
Data: ABAQUS production records of `sw_s40`, `as_s40_a7` (`phase1a_sigc_sweep`, `phase1b_alpha_sweep`),
`sw_s21`, `as_s21_am3`; same mesh node for node (same-mesh inverse crime not avoided; I1c addresses it).
Misfit scale s = 1e-3 P_peak (noise-free data: s only scales J).

### Recovered parameters (best start; truth G_c = 0.4 N/mm in all four cases) [D]

| case | window | bins | truth σ_c / G_c / α | θ̂: σ_c / G_c / α | P_peak (N) | δ_peak (mm) |
|---|---|---|---|---|---|---|
| `sw_s40` | prepeak | 64 | 40 / 0.4 / 0 | 39.9968 / 0.399975 / −0.0034 | 562.08 | 0.1944 |
| `sw_s40` | full | 424 | 40 / 0.4 / 0 | 39.9881 / 0.400005 / −0.0056 | 562.08 | 0.1944 |
| `as_s40_a7` | prepeak | 65 | 40 / 0.4 / 7 | 40.0063 / 0.400284 / +7.2652 | 527.22 | 0.1964 |
| `as_s40_a7` | full | 423 | 40 / 0.4 / 7 | 40.0025 / 0.400001 / +6.9873 | 527.22 | 0.1964 |
| `sw_s21` | prepeak | 72 | 21 / 0.4 / 0 | 21.0020 / 0.400020 / +0.0005 | 514.71 | 0.2184 |
| `sw_s21` | full | 407 | 21 / 0.4 / 0 | 21.0011 / 0.400003 / −0.0005 | 514.71 | 0.2184 |
| `as_s21_am3` | prepeak | 69 | 21 / 0.4 / −3 | 21.0020 / 0.400015 / −2.9996 | 539.02 | 0.2084 |
| `as_s21_am3` | full | 409 | 21 / 0.4 / −3 | 20.9998 / 0.400004 / −3.0032 | 539.02 | 0.2084 |

Final misfit of the best start: RMS residual 0.7–10.7 × 10⁻⁶ P_peak (χ²/bin 5e-7 – 1.2e-4 at the
assumed s = 1e-3 P_peak), i.e. below the D16 error floor (4e-4 P_peak) by more than an order of
magnitude, and below the binned solver mismatch at the truth (2.5–4.9e-5 P_peak).

### Verification

- **Bias gate (request I1a.4, G7): PASS in 24/24 parameter × case × window combinations** [D].
  Δθ_pred = (SᵀS)⁻¹Sᵀ(P̄_abq − P̄_ours(θ_true)), S the binned Jacobian at the truth (tasks 64–67).
  Relative error |meas − pred|/|pred|: ln σ_c ≤ 0.042 (`sw_s40` full), ln G_c ≤ 0.058 (`as_s40_a7`
  prepeak), α ≤ 0.174 (`as_s40_a7` prepeak, meas +0.265 vs pred +0.226); all others ≤ 0.04. Gate
  20 %. No case needed the 1e-4 absolute clause. (`i1a_bias.csv`, `i1a_bias.png`)
  Evaluated with the D37 search box (G_c ∈ [0.1, 0.8]); 7 of the 8 best θ̂ have G_c slightly above
  the D9 generation range, which D37 allows.
- **Multi-start (request I1a.3)** [D] (`i1a_starts.csv`, `i1a.png`):

  | case | window | at best minimum | of which damping-stalled | converged elsewhere | not converged in 30 evaluations | stalled at the α bound elsewhere |
  |---|---|---|---|---|---|---|
  | `sw_s40` | prepeak | 6 | 0 | 0 | 2 (s1, s3) | 0 |
  | `sw_s40` | full | 4 | 3 | 0 | 4 (s1, s3, s4, s6) | 0 |
  | `as_s40_a7` | prepeak | 4 | 0 | 0 | 3 (s0, s3, s7) | 1 (s1) |
  | `as_s40_a7` | full | 4 | 0 | 0 | 4 (s0, s1, s3, s6) | 0 |
  | `sw_s21` | prepeak | 6 | 0 | 0 | 1 (s3) | 1 (s1) |
  | `sw_s21` | full | 6 | 0 | 0 | 2 (s1, s3) | 0 |
  | `as_s21_am3` | prepeak | 6 | 0 | 0 | 1 (s3) | 1 (s1) |
  | `as_s21_am3` | full | 6 | 0 | 0 | 2 (s1, s3) | 0 |

  - **No start converged, by a clean stopping criterion, to a point other than the best minimum**,
    and no point other than the best one fits the data at a comparable misfit except along the
    pre-peak α valley of `as_s40_a7`. Whether the 22 other end points are local minima is
    **undetermined** (below), so [H: no non-uniqueness within the α family] is neither confirmed nor
    contradicted by the multi-start; it is contradicted only if one of those points is a minimum, and
    all of them have χ²/bin ≥ 41 at s = 1e-3 P_peak. 42/64 starts end at the
    best minimum (39 by a clean xtol stop, 3 damping-stalled ones in `sw_s40` full that agree with it
    to ≤ 1e-5).
  - The 3 "damping-stalled at the α bound" starts (xtol stop with μ = 7e5 – 3e7) end at α = −5 with
    RMS residual 0.12–0.17 P_peak (χ²/bin 1.5–2.9 × 10⁴ at s = 1e-3). They are rejected by the data at
    any noise level below ≈ 0.1 P_peak. Whether they are true bound-constrained stationary points
    cannot be decided from the logs. Evidence (reviewer, from the logs) [D]: final damping μ 7e5 – 3e7;
    trial steps of 1e-5 – 1e-3 give gain ratios ρ from −27 to −4900; near-identical θ give J differing
    by ~2000 on 4.75e5; cutbacks vary 28–44 at near-identical θ (about 7 at the best minimum). So J is
    **non-smooth at these corner points** (φ_e = ½ and α = −5 together). The adaptive-schedule
    hypothesis was tested by the D37 (4) J-scan: the non-smoothness persists with a replayed schedule
    (above; at 7 of 9 points the replay may have run the same increments as the adaptive run inside the
    window, so the test is weak there), and its cause is not established. The xtol stops there are damping artefacts, not
    stationarity. Listed under Unexpected results.
  - The 19 "not converged" starts used the 30-evaluation budget. 17 of them have RMS residual
    2e-3 – 0.39 P_peak. Most were still descending at the last accepted step (relative decrease up to
    0.5 per step; `last_rel_dJ`), but not all: `sw_s21` full s3 (2.3e-7) and `as_s40_a7` full s3
    (1.4e-4) had practically stopped; e.g. `sw_s40` full s1 had reached G_c = 0.3995 and was leaving the
    α bound. Two (`as_s40_a7` prepeak s0, s7) fit as well as the best start (RMS 3.6e-6 and
    3.8e-6 P_peak) but differ from it in α by 0.002 and 0.12: they lie along the α valley of the
    pre-peak window, where the CRB sd of α is 17 at s = 1e-3 P_peak (see Gain).
  - Pattern [D]: starts s1 and s3 fail in all 8 case × window combinations; their θ₀ have low G_c
    (0.181 and 0.103 N/mm against 0.4). In 439 of the 1182 iterates the E2 cap σ_c ≤ √(K G_c) was
    active; 419 of them are in the 20 failing starts (17 budget-limited + 3 bound-stalled), which sit simultaneously on the E2 cap
    and at α = −5 and raise G_c by only 1–5 % per step.
    [H] At low G_c the cap limits σ_c, so the only way to raise the early load is α → −5; with two
    constraints active and the E2 projection the Gauss–Newton model is poor and the steps in G_c stay
    short. That the failures are an optimizer property rather than a property of the misfit landscape
    is **not shown** for the I1a end points themselves; the non-smooth J at the corner points (above)
    is an alternative or additional cause. The D37 (2) rerun (above) bears on it [D]: from redrawn
    admissible starts, one of them again at low G_c (s1: G_c 0.145, φ_e 0.073) and one near the cap
    (s3: φ_e 0.476), all 16 converge to the best minimum in ≤ 15 evaluations. So low initial G_c alone
    does not cause failure; [I] the projection onto the cap at the start is the more likely trigger.
- **G1** [D]: θ̂ reported with window; the assumed noise level is stated with every CRB number.
  K = 8500 MPa/mm is the deck value, an assumed input (D32), not identified.
- **G2 PASS (admissibility); handling decided by D37** [D] (`i1a_g2.csv`): all 1182 logged iterates (accepted and rejected) have φ_e ≤ 0.5
  (max 0.5 − 1e-9 on the cap) and lie inside the box; 0 failed forward runs. E1/E3 hold by
  construction for the α family (closed-form G_c; the builder re-checks E1–E3 for the θ̂ decks).
  In I1a admissibility was obtained by projection (legacy, retired by D37 (2)); E2 is inactive at all
  eight θ̂ (Settings). The D37 rerun: all 16 × (9–15) evaluated points admissible without projection,
  0 backtracking halvings needed.
- **G3 PASS** [D] (`i1a_energy.csv`, SLURM 47039548): at all 8 identified laws, D26 front window:
  E4 (energy balance) 2.0–2.5e-5 (tol 1e-2), E5 (viscous/damage) 5.2–7.3e-5 (tol 1e-2), E6
  (dissipation rate vs G_c W) −0.0014 … −0.0094 (tol 0.02). All runs complete, 829–842 increments.
- **G4 PASS** [D]: P_peak of the θ̂ runs equals the ABAQUS truth to ≤ 4.7e-5 P_peak; post-peak load to
  ≤ 9.7e-5 P_peak in 7/8, against the ABAQUS truth. Exception, explained: `as_s40_a7` from the
  **pre-peak** window, post-peak max 5.7e-4 P_peak (at δ = 0.27 mm), steady-branch mean +2.3 to +4.0e-4
  P_peak, decaying with δ. Its G_ĉ is high by 7.1e-4 (relative; predicted bias 6.7e-4). The linear
  prediction S_full·Δθ (reviewer recomputation) gives +3.71 / 2.71 / 2.22e-4 P_peak on δ ∈ (0.3, 0.6] /
  (0.6, 0.9] / (0.9, 1.27] mm against measured +3.69 / 2.71 / 2.24e-4; the σ_c and α parts are ≤ 3e-5
  [D]. The local sensitivity d ln P/d ln G_c ≈ 0.77 on the steady branch (not the ½ of a √G_c
  scaling, which an earlier draft stated). So G_c sets the plateau as G4 requires; the pre-peak window
  does not see the post-peak branch. The 5.7e-4 maximum is **above** the 4e-4 floor; the steady-branch
  offset is at or below it.
- **G5** [D]: the best-fit residuals (≤ 1.1e-5 P_peak RMS) and the binned solver mismatch (≤ 4.9e-5)
  are both below the floor; the bias is a property of the solver mismatch, quantified, not a
  physical difference.
- **G6** [D]: only the binned P(δ) enters the misfit. ℓ_cz in `i1a_energy.csv` is simulation-only
  information.
- **Deterministic rerun (V2, D40)** [D]: J-scan point 6 (SLURM 47041338, det_env, 1 thread, code
  2c7d84a with the D37 optimizer and the schedule-replay change in `forward.py`) is the I1a end point of
  `as_s40_a7` prepeak s1 (array 45977028, code 34918d7). J = 474527.41446325695 in both, bitwise, with
  the same 928 increments and 40 cutbacks. So the forward model is unchanged by the D37 code and the
  det_env evaluation is reproducible. The D37 rerun (multi-thread, no det_env) reproduces all eight
  I1a θ̂ to max |Δθ| ≤ 6.5e-6 (not bitwise).
- **Tests** [D] (SLURM 47061543, merge candidate rebased on main, commit 296d09a): `pytest tests -m "not slow"`
  188 passed, 7 deselected (610 s); system-python `tests/test_laws.py` 11 tests OK.
  Before: (SLURM 47057193, code with the round-2 fix): `tests/test_laws.py tests/fe tests/inverse -m "not slow"` 177 passed, 7 deselected (865 s). Earlier, I1a code: CI set (`tests/test_laws.py tests/fe -m "not slow"`):
  174 passed, 7 deselected (login node, 870 s).

### Runtime [D]

- Array 45977028: **561.6 core-hours** (one pinned thread per task, Negishi `cpu`, a0xx nodes), 1182
  forward + sensitivity evaluations (θ has 3 parameters): median 1593 s per evaluation (range 777–7231 s;
  median 9 cutbacks per run, max 184). Starts that reached the best minimum by a clean stop: median 9
  evaluations (6–29), median 3.9 h wall (1.8–19.3 h).
- Energy runs 47039548: 8 × 10–12.6 min, 1 thread (≈ 1.6 core-hours).
- D37 J-scan 47041338/47041339: 18 × 20–36 min (≈ 7 core-hours allocated). D37 rerun 47041350/47041676:
  16 × 2.1–5.6 h, 201 core-hours allocated (4 CPUs per task).
- No ABAQUS runs.

### Gain

- [D] A real cross-solver inversion (ABAQUS data, tslid.fe model, own adaptive schedule per evaluation)
  recovers (σ_c, G_c, α) noise-free to |Δ ln σ_c| ≤ 3e-4, |Δ ln G_c| ≤ 7.1e-4 (pre-peak) / 1.3e-5 (full),
  |Δα| ≤ 0.27 (`as_s40_a7` pre-peak) / ≤ 0.013 (all others).
- [D] The remaining error is the linearized solver-mismatch bias, predicted to within 17 % in the worst
  parameter and ≤ 6 % in the other 23 of 24. The S5a Jacobian and the linear error model are thus validated in
  an actual inversion, not only against finite differences (prerequisite of I1b and I2).
- [D] Size of the solver-mismatch bias relative to the noise: bias / CRB sd ≤ 0.10 at s = 1e-3 P_peak
  (worst: `sw_s40` full, ln G_c and α). Since the CRB scales with s, the bias equals one CRB sd at
  s* = 1e-3 × bias/CRB: s* = 1.0e-4 P_peak for `sw_s40` full, 0.5–0.7e-4 for the other full-window
  cases, 2–3e-5 for the pre-peak windows. [I] Below s ≈ 1e-4 P_peak the cross-solver bias is no longer
  negligible next to the noise; the I1b Monte Carlo at s = 1e-4 should show a mean offset of order one
  CRB sd for `sw_s40` full.
- [D] The full window determines G_c 33–380× better than the pre-peak window (CRB sd of ln G_c at
  s = 1e-3: 1.2e-4 vs 4.0e-3 – 4.7e-2); σ_c 1.3–3.1× better; α 2–67× better. In the pre-peak window
  α = 7 is practically unidentifiable (CRB sd 17 at s = 1e-3; equal-misfit starts 0.12 apart in α)
  [I: consistent with H3 and the D18 weak line; the tail of a convex α = 7 law carries little traction
  before the peak].
- [D] The multi-start ensemble found no second point with comparable misfit (except the pre-peak α
  valley of `as_s40_a7`), but 22 of 64 starts do not reach the best minimum within 30 evaluations; all
  of these started at low G_c or after a large E2 projection, or ended at a box bound. Whether their
  end points are local minima is undetermined. With the D37 handling (admissible redrawn starts, E2 by
  backtracking, 30 accepted / 60 evaluations) the 16 reruns of the failing starts s1/s3 all reach the
  best minimum in 9–15 evaluations, i.e. no evidence of a second minimum from those starts.

### Cost / limitations

- Same mesh node for node (same-mesh inverse crime not addressed until I1c); noise-free.
- The CRB numbers use the assumed s = 1e-3 P_peak, independent Gaussian noise; S5c/D30: λ_min carries
  ~10 % discretization uncertainty.
- The bias prediction is linear at θ_true; it is checked only where the bias is small (as here).
- The "stalled at the bound" starts are not proven non-stationary.
- Robustness of the optimizer (I1a array, projection, 30 evaluations): 22/64 starts did not reach the
  minimum; the 20 failing ones with large misfit took 324 of the 561.6 core-hours (median 16.9 h each vs
  3.9 h for converging starts). D37 rerun: 16/16 of s1/s3 converge. s0 was not rerun (raw φ_e 0.504
  would also be redrawn under D37); the other I1a starts were admissible and are unaffected.
- The D37 rerun used redrawn start points (not the I1a s1/s3 points) and multi-thread MKL without
  det_env; the E2 backtracking was never triggered in production, only in the unit test.
- The G_c search box differs from D9's generation range by design (D37 (1): search box ⊇ generation range).

### Unexpected results

1. In I1a, starts s1 and s3 fail in every case (s1 heavily projected at the start; E2 cap and α = −5
   bound active together). With the D37 handling, the redrawn s1/s3 converge in all 16 runs. At the three bound-stalled points J is non-smooth (gain
   ratios −27 … −4900 for tiny steps, J scatter ~2000 at near-identical θ, cutbacks 28–44). D37 (4)
   J-scan: **the non-smoothness persists with a replayed schedule**. Whether the adaptive schedule
   contributes is not settled: inside the window the replay demonstrably differed from the adaptive run
   at only 2 of 9 points, and where the increments and cutbacks fell was not recorded. The dips sit in
   the last ~13 bins of the pre-peak window,
   past this law's own peak. Cause not established [H: discrete softening events of this most brittle
   admissible law; global snap-back not excluded].
2. `as_s40_a7` pre-peak: the identified law differs post-peak from the truth by up to 5.7e-4 P_peak;
   explained by its G_c bias (G4 above).

### Open items

- Decided by the user (D37, Settings): box, E2 handling, stopping rules. D37 (4) J-scan: done
  (non-smoothness persists with a replayed schedule; cause open). D37 (2) s1/s3 rerun: done, 16/16 reach the best minimum.
- Cause of the non-smooth J at the stalled corner points (near φ_e = ½, α = −5): open (not further
  investigated; D37 (4) asked for one targeted check).
- An optimum on the E2 cap is not reachable by shortening along the step (backtracking); such stops are
  now labelled E2-blocked, not converged. Open for any fit where E2 can bind (I1b noisy fits, I1d).
- Note (round 3): the trial that triggers an xtol stop is not evaluated, so its halvings are not in the
  logs; that the 16 reruns are unaffected follows from φ_e(θ̂) ≤ 0.24 and a relative step < 1e-6 [D].
- I1b–I1d (next request stop; I1b paused by D38, I1d reframed by D38). For I1b, starting from the noise-free θ̂ (as the request says) avoids
  the globalization failures seen here; I1d's bilinear fits start from LHS points and may need the
  same attention (budget, low-G_c starts) — to be decided with the user, not changed here.
