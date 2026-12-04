# physics-reviewer report — I1a round2 (verbatim)

**VERDICT: FLAG**

The D37 changes are in place as quoted. The rerun claims are correct, and nothing was changed to improve agreement. Three items need attention: one wrong [D] claim in the J-scan section, one factual count error, and one latent optimizer defect that does not affect I1a but matters for I1b onward.

**Per gate**
- G1: PASS. Every θ̂ is given with its window. K = 8500 is an assumed input and is not identified. The noise level is stated as assumed.
- G2: PASS. All 1182 I1a iterates and all 187 rerun evaluations have φ_e ≤ 0.5 and lie inside the box. The rerun maximum is φ_e = 0.4758, at the s3 start. There are 0 failed forward runs. I recomputed φ_e(θ̂) for all 8 cases: 0.0649 / 0.2352–0.2353, with 0 iterates on the E2 cap for the best starts. This matches the README table.
- G3: PASS (`i1a_energy.csv`). E_bal 2.0–2.5e-5, viscous/damage 5.2–7.3e-5, diss_rel −0.0014 … −0.0094.
- G4: PASS. P_peak agrees with ABAQUS to ≤ 4.7e-5 P_peak. The `as_s40_a7` pre-peak post-peak deviation of 5.7e-4 is disclosed and explained by the G_c bias.
- G5: PASS. Best-fit residuals and solver mismatch are both below the floor and are labelled as such.
- G6: PASS. Only binned P(δ) enters the misfit; ℓ_cz is labelled simulation-only.
- G7: PASS. Bias gate 24/24 (unchanged from round 1).
- G8: FLAG. Items 1 and 2 below.
- §2 (silent changes): PASS. The box is unchanged in code ([10,60] × [0.1,0.8] × [−5,10]). Backtracking, redraw and the 30 accepted / 60 evaluations stopping rule are implemented as D37 says. No case was dropped; s0 not being rerun is disclosed. Two departures are disclosed and justified by G2, so I do not flag them: the J-scan grid is one-sided with the stalled point c as a corner, and the replayed schedule comes from the grid centre (point 4), not from c. Note that D37 is so far only in the README and in `docs/sessions/2026-12-03_code_i1.md`, not yet in `docs/DECISIONS.md` ("at merge").

**Recomputed numbers (my own scripts, raw outputs)**
1. **J-scan: matches.** From `/scratch/negishi/basu56/tslid_runs/i1/i1a_jscan/*.json` and the `y_*.npy` files:
   - All 18 J values match the README table.
   - Quadratic-fit residual / range: 0.2295 adaptive, 0.3253 replay.
   - Second difference along α in row −h: 626.85 (both modes). Along ln σ_c at α+2h: −3978.29 (both modes).
   - Adaptive vs replay at points 0 and 1: max difference 0.748 / 0.884 N, in 4 / 13 bins. At the other 7 points: ≤ 2.9e-10 N.
2. **Rerun: matches.** From `i1a_rerun_logs/*.json` against the I1a best per case × window:
   - All 16 stop on xtol.
   - Evaluations 9–15, accepted steps 8–14, 0 E2 halvings, 0 failed runs, every point inside the box and admissible.
   - max |Δθ| vs the I1a best θ̂ is 5.4e-9 – 6.5e-6, so 16/16 reach the best minimum.
   - The redrawn starts reproduce independently with seed (20261116, k): s1 = (13.45, 0.1451, −2.824), φ_e 0.0733; s3 = (58.33, 0.4206, −2.858), φ_e 0.4758.
   - The I1a s0/s1/s3 starts were all projected onto φ_e = ½ − 1e-9, as the README says.
   - Also confirmed: 396/1182 I1a iterates have G_c > 0.4.

**FLAG items**
1. **README lines 116–117 (also 255–257 and 364–365): a [D] claim the data do not support.** The README says that at 7 of 9 points "the output does not depend on the increment sequence at all."
   - Agreement to ≤ 3e-10 N in a history-dependent, viscously regularised solve most plausibly means both modes took the same increments inside the pre-peak window at those points. It does not show that the output is independent of the sequence; D16 itself gives a non-zero increment dependence.
   - The per-point converged times and cutback locations were not saved; only totals were (replay cutbacks 23–68 vs 1 at the centre). So the README cannot show whether the replays at points 3 and 5 cut back inside the window. Those two points carry the non-smoothness: under replay, the bins 60–61 deviations relative to point 4 are +0.96 / −1.7 N.
   - **To investigate:** where in time and δ the increments and cutbacks fall at each grid point, relative to the window end. Until that is known, the scan has compared genuinely different schedules only at points 0 and 1. "Persists with a fixed schedule" and "the adaptive schedule is not its (sole) cause" should be stated with that limitation. The decision not to label the cause [D] is correct under D37 (4).
   - Minor: the README puts the non-smooth bins at 55–64, but at point 1 the adaptive vs replay differences start at bin 52.
2. **README lines 51 and 226: factual error.** The README says "6 of the 8 best θ̂ have G_c > 0.4." It is 7 of 8. Only `sw_s40` pre-peak is below (0.399975); the smallest excess is `as_s40_a7` full at +1.4e-6 relative.
3. **`src/tslid/inverse/gauss_newton.py` lines 173–186: latent mislabelling of convergence (does not affect I1a; matters from I1b on).**
   - The xtol test runs after E2 backtracking. A step that the E2 cap has shortened below 1e-6 is therefore reported as "xtol … converged". So is the case where 60 halvings fail: then trial = θ and rel = 0.
   - I checked this read-only with the unit-test model and an E2-active optimum (lnK0 = 2.5, truth (2, 0.5, 2), start (0.5, 0.5, 0)). Result: "xtol converged" after 13–20 halvings per step, at a point on the cap where the projected gradient is far from zero (g·t1 = 1.4e7, g·t2 = −3.6e6, |g| = 5.1e7). A simple search along the cap finds J 1.250e7 vs the reported 1.378e7.
   - The README (lines 76–78, 162) presents the new rules as separating converged stops from limited ones, but an E2-limited stop is not separated. The unit test `test_e2_backtracking_never_projects_and_stopping_rules` asserts only admissibility in the E2-active case, not stationarity or the stop label.
   - **To investigate before any run where E2 can bind (I1b noisy fits, I1d):** how an E2-blocked stop is told apart from a stationary point. None of the 16 reruns is affected: all had 0 halvings, and θ̂ has φ_e ≤ 0.25.

**Other checks, no flag**
- The README states that the rerun does not exercise backtracking, that the starts are redrawn points rather than the I1a points, that det_env was off, and that s0 was not rerun.
- The claim that the projection onto the cap is the likely trigger of the I1a failures is labelled [I], which is appropriate.
- `tests/inverse`: the two non-slow tests pass (I ran them, 264 s).

Files: `/scratch/negishi/basu56/tslid-i1/results/inverse/I1_parametric/README.md`, `/scratch/negishi/basu56/tslid-i1/src/tslid/inverse/gauss_newton.py`, `/scratch/negishi/basu56/tslid_runs/i1/i1a_jscan/`. My check scripts are in `/tmp/claude-2203024/s/779267231478/scratchpad/` (js.py, rr.py, gc.py, dips.py, e2.py).
