# physics-reviewer report — I1a round3 (verbatim)

Authorized by the user as an exception to the two-round limit (D37 (5), decision file
`docs/requests/decisions/2026-12-04-01_i1_I1a_round3.md`). Reviewed at branch `i1` @ 65e4ec9.

VERDICT: PASS

All three round-2 FLAG items are resolved. No new over-claim or silent change (PHYSICS_GATES §2) came in with the round-2/round-3 edits (`git diff 89ba8fd HEAD`). The leftover issues are wording and bookkeeping, listed at the end.

**Item 1: J-scan [D] over-claim: resolved**
- The sentence "the output does not depend on the increment sequence at all" is gone from the README. What replaces it at lines 126–135:
  - Only the measured agreement (≤ 3e-10 N at 7 of 9 points) is labelled [D].
  - "Same increments inside the window" is labelled [I].
  - It says explicitly that this is **not** evidence of independence from the increment sequence, citing D16.
  - It says per-point increment times and cutback locations were not saved.
  - It says that at points 3 and 5, which carry the non-smoothness, it is not shown that a different schedule was run.
- The other places now carry the same limitation:
  - Line 120–121: the replay could be compared with a genuinely different schedule at only 2 of 9 points.
  - Line 276–277: "the test is weak there".
  - Lines 390–392: "Whether the adaptive schedule contributes is not settled… only 2 of 9 points… not recorded".
- The "not its (sole) cause" wording is removed. The cause is not labelled [D] (lines 124–125 and 394, where it stays [H]).
- The bin range is handled: "from bin 52 at point 1" (line 134), and "~13 bins… bins 52–64 of 65" (lines 137 and 393).

**Item 2: count: resolved**
- Line 51 and line 245 now both say 7 of 8, "by 1.4e-6 – 7.1e-4 relative". No "6 of 8" remains for this count. The "6 of 8" at line 72 is a different statement (s0 combinations).

**Item 3: E2-blocked labelling in `gauss_newton.py`: resolved**
- xtol branch, lines 187–194: when `halvings > 0`, the stop is labelled "E2-blocked … not converged" and this check comes before the xtol/converged and damping-limited branches.
- The case where all halvings fail (trial = θ, rel = 0) has `halvings = max_halvings > 0`, so it is also labelled E2-blocked.
- ftol branch, lines 226–232: `e2_recent` holds the halving flags of the last two accepted steps. When `small >= 2`, these are exactly the two small-dJ steps, so the logic is correct.
- I ran `uv run pytest tests/inverse/test_i1_tools.py -k e2_backtracking`: 1 passed (43.8 s).
- I also ran the test's E2-active problem directly (read-only). Result: "E2-blocked (step shortened by 21 halvings to relative 5.04e-07; not converged)", converged False, end point on the cap at 2a − b = 2.4999991, halvings per step [2, 2, 8, 13, 18, 19, 20]. So the new label is actually exercised, not just the budget fallback the test also accepts.
- No I1a or rerun result is affected. All 16 rerun logs stop on xtol with converged True and 0 logged E2 halvings; I1a used projection.

**Open physics items: stated honestly**
- E2-cap optimum not reachable by backtracking: lines 85–86, "is not solved by this and is open".
- Cause of the non-smooth J: lines 394–395 and 403–404, cause not established, [H] only.

**Recomputed numbers (my own reads of the raw outputs)**
1. **G_c > 0.4 count: matches.** I took the best θ̂ from `i1a_starts.csv`, choosing the start from `i1a_bias.csv` `best_start`. Result: 7 of 8. The one below is `sw_s40` prepeak, G_c = 0.3999754. The excesses range from +1.39e-6 (`as_s40_a7` full) to +7.11e-4 (`as_s40_a7` prepeak).
2. **Adaptive vs replay J-scan responses (`/scratch/negishi/basu56/tslid_runs/i1/i1a_jscan/y_*.npy`): matches.**
   - Point 0: max 0.748 N in 4 bins (indices 61–64).
   - Point 1: max 0.884 N in 13 bins (indices 52–64).
   - Points 2–8: ≤ 2.9e-10 N.
   - This supports "from bin 52", "4 / 13 bins" and "≤ 3e-10 N".

**Minor, no flag**
- Line 201–203 still says "not re-reviewed (two-round limit) → STOP". This is out of date now that D37 (5) is recorded at line 95; it should be updated at merge.
- Line 402 says "persists with a fixed schedule". Line 109 says the off-centre replays were not strictly identical schedules, so "replayed" would be consistent. This line was not touched by the fixes.
- The "Open items" list (lines 399–407) does not repeat the E2-cap open item. It is stated at lines 85–86 and in `APPROVAL_REQUEST.md`.
- The trial that triggers a stop is never evaluated, so its halvings are not in the log. "0 halvings" in the rerun logs therefore does not strictly cover the stopping step. The conclusion still holds by a different argument: φ_e(θ̂) ≤ 0.24, and a relative step below 1e-6 cannot reach the cap.

Files:
- /scratch/negishi/basu56/tslid-i1/results/inverse/I1_parametric/README.md
- /scratch/negishi/basu56/tslid-i1/src/tslid/inverse/gauss_newton.py
- /scratch/negishi/basu56/tslid-i1/tests/inverse/test_i1_tools.py
- /scratch/negishi/basu56/tslid-i1/results/inverse/I1_parametric/i1a_rerun_logs/
- /scratch/negishi/basu56/tslid_runs/i1/i1a_jscan/
