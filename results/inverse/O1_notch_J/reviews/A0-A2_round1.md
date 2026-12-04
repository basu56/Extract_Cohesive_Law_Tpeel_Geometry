# physics-reviewer — o1 / A0–A2 — round 1 — 2026-12-04 (verbatim)

VERDICT: FLAG

**V1: FLAG.** The tests are genuine. `tests/analysis/test_notch_j.py` checks against closed-form answers: M²/(2E′I) for a pure moment, equal J at every cut of an end-shear cantilever, ∫wN1 dS against the jump in J across a taper, and Φ′ = σ against finite differences. None of them is circular. Three gaps:
- **No test log.** Commit d6b3fbd records that 4 tests failed after 1365b8f. The README's "10 pass" after that fix is not backed by any log or SLURM output, and nothing shows the tests or the CI set were rerun after main was merged (754a8ee).
- **Untested inputs to the mixity finding.** `tip_state` (the jump, which drives item 3) and the load-face term −(P/W) sin θ1 have no unit test. They are checked only indirectly, through the elastic deck (−0.245 %).
- **No forward-run regression needed.** `tslid.fe` is unchanged (diff stat), so no bit-identical forward run is required.

**V2: FLAG (reporting, not numerics).** The numerics are sound, but none of this is in the README:
- **Deterministic rerun exists.** `$R/a1/sw_s40_o1.csv` (47085090) and `$R/laws/sw_s40_o1.csv` (47085091_4) agree: max |ΔP| 3.5e-9 N (≈ 6e-12 P_peak), |ΔJ_A1| 8e-12, |Δtip_dn| 4e-12.
- **S4a reproduction is fine inside the D26 window.** All runs agree to ≤ 5e-12 P_peak there.
- **The plan's [H] "≤ 1e-9 P_peak" is refuted on the full record for 5 of 21 runs.** In every case the differences begin at increments 702–719 (δ ≥ 1.36 mm), after the window end (δ ≈ 1.21–1.27 mm):

| run | increments | full-record max ΔP / P_peak |
|---|---|---|
| as_s21_a7 | 833 vs 828 | 0.12 |
| as_s40_am3 | 896 vs 891 | 0.040 |
| as_s40_a5 | 839 vs 827 | 0.156 |
| as_s21_am3 | same | 2.3e-7 |
| as_s40_a7 | same | 6.6e-7 |

- **The same code and settings give different increment counts in the end-of-ligament collapse.** This is a reproducibility finding to report. That the cause is threaded reduction order is [H], untested.
- **No comparison against the floor is written down** for the 21-law results.

**V3: FLAG.** One item triggers an approval request (item 3), one hypothesis is refuted above the floor (item 2), several plan hypotheses failed and are unreported, A3 is not done, and the README stops at "WAITING ON SLURM 47088280". The outputs are untracked.

**Gates**
- **G1: PASS.** δ_f is derived (AlphaLaw) and K0 is an input.
- **G2: PASS.** Φ(δ_f) = G_c to 1e-12; these are the 21 S4a laws already admitted.
- **G3: FLAG.**
  - E4 and E5 pass in all 21 runs.
  - E6 fails for as_s21_a7 (−0.02118 against tolerance 0.02). This is identical to S4a, so it is known, but it must be reported here.
- **G4: PASS on the mean, with a failed [H].**
  - Plateau J_A/G_c mean is 0.99995–0.99999.
  - The minimum is 0.9943 for sw_s55 and 0.9937 for sw_s58, so the plan's [H] "within 0.5 %" fails for those two.
  - end_phi reaches 0.0038 G_c for sw_s58, which would account for it [I].
- **G5: FLAG.** Several results are above the 0.08 % floor and none is stated against it:
  - Item 1 in-window residuals are 0.03–0.26 % G_c and grow with σ_c: sw_s40 0.10 %, sw_s58 0.26 %. That is resolved above the floor and unexplained, though inside the 1 % [H].
  - Item 2 deviations (below) are far above the floor.
- **G6: PASS with caveats.**
  - J_A, R, Φ and c(θ1) are labelled simulation-only in the code.
  - dstar995_bnd uses J that cannot be measured, so it is not measurability evidence.
  - The window is set by the σ_c front, which is simulation-only, yet it is applied to J_meas.
  - The figure's δ* is the cohesive δ_m, not the DIC jump. For the normal component they agree (jump995 ≈ dn995 to 5e-4 δ_f).
- **G7: n.a.** No new sensitivities; the Φ′ finite-difference test is present.
- **G8: FLAG.**
  - There are no [D]/[H]/[I] statements on the 21-law results.
  - Unreported [H] outcomes that went against the plan: S4a ≤ 1e-9 (full record); R_leg face against EDI ≤ 5 % of R_leg (median 5.5 %, max 38–41 % of R_leg, though only ≤ 0.0027 G_c absolute); plateau 0.5 %; R = c(θ1)P²; mixity ≲ 0.1 for the jump.
  - The figure lacks labels and the δ_c/δ_f values the plan requires. The c(θ1) legend entry is not marked as a model-based calibration.

**Your six points**

1. **Path independence.** item1_max_win is 3.1e-4 to 2.6e-3 G_c, so the request's 1 % [H] holds inside the D26 window. item1_max_full is 0.53–1.003 (sw_s55), always past the window end (for example sw_s40 at δ = 1.395 mm, window end 1.272). Restricting to the window is authorized by decision 2026-12-04-04. Why the identity breaks down there (non-monotone bond loading, or the Φ(L) term during the collapse) is not shown [I]. Both values must be reported.

2. **Is J measurable from P and θ1?** The [H] "R = c(θ1)P² from one elastic calibration" is refuted above the floor.
   - The cracked R/P² exceeds the elastic c(θ1) by up to 8.15 % in propagation.
   - J_meas errs by 1.8–2.2 % G_c against a 0.08 % floor. The maximum is just after the peak (sw_s40: δ 0.24 mm, P = 0.875 P_peak).
   - **What the CSV can and cannot show.** The min/max ratios are nearly identical across laws, but they come from different θ1 and states, so they cannot establish law independence.
   - **My matched-θ1 check, from the raw records.** In propagation the spread of R/P² across all 21 laws is 0.001–0.002 % at θ1 = −0.020, −0.025, −0.030, below the floor. In the early elastic range it is 0.004 % at θ1 = −0.004. Near the peak it is 0.86 % at −0.008 and 3.4 % at −0.012, above the floor.
   - **So R/P² is law-dependent in the pre-peak and peak transient, which is where σ_c and α act.** In propagation it is law-independent, but there it differs from the elastic calibration.
   - **Item 4 consequence.** With measurable J, δ*(0.995 G_c) falls short of the bnd and W⁻¹ value by up to 0.17 δ_f: as_s21_a7 gives 0.518 against 0.690, as_s40_a5 0.651 against 0.802.
   - By the request's own rule ("If R/P² depends on the law … say so"), this has to be reported and interpreted by you.

3. **Mode mixity.** The two definitions give opposite answers.
   - The cohesive (corotational) |δ_s/δ_n| is ≤ 1.2e-3, which supports mode-I input to the law.
   - The nodal jump ratio is 0.308 from the first admitted rows. It stays about 0.30 up to about 0.6 P_peak in sw_s40 (the same as at 0.3 P_peak for as_s21_am3), is 0.12–0.17 at the peak, and 0.08–0.21 after it. The post-peak maximum is the first increment after the peak (D ≈ 0.99).
   - The request defines δ* as "the relative displacement of the two adherend surfaces", which is the jump. By the plan's own threshold (≲ 0.1), that is not small.
   - That the tangential jump is layer rotation × the 0.4 mm gap is [I] and untested.
   - Under decision 2026-12-04-04 and GOVERNANCE §2.6 ("anything unclear is Class B"), this requires an APPROVAL_REQUEST: which definition governs the mixity check, and whether the M1 assumption still holds for the tangential component.

4. **δ* at J = 0.995 G_c.**
   - dstar995_bnd/df matches W995/df to ≤ 0.004 for most laws. The exceptions are as_s40_am3 (+0.014), sw_s58 (+0.010), sw_s55 (+0.008), sw_s50 (+0.007) and sw_s45 (+0.006).
   - The [H] "within the J error" was not tested quantitatively: no propagated error is given.
   - The ratio is below δ_f by the law's tail, down to 0.69 for α = 7, as the plan predicted.
   - dstar995_meas is covered in point 2.

5. **Reproduction of S4a.** See V2. Every difference lies after the window. The full-record comparison interpolates over different increment schedules, so it is not windowed. as_s21_am3 and as_s40_a7 have the same increments but differ by 2.3e-7 and 6.6e-7, which is still above the plan's 1e-9. E6 for as_s21_a7 is identical to S4a.

6. **Missing work.**
   - A3 is not implemented. The 21 `*_abq.csv` files exist, but `o1_analyze.py` has no `--abq` argument (its docstring claims one), so the A3 [H] (≤ 1e-3) is untested.
   - The comparison with F1 `data/abaqus_truth/` is deferred, which is allowed.
   - The deterministic rerun exists but is unreported.
   - Figure labels and δ_c/δ_f values are missing. The README has no final results.

**Class B items found**
1. **CLASS B (§2.6, and the decision file's trigger): mixity.** The jump ratio of 0.31 contradicts the plan's [H], and the δ* definition is ambiguous between the jump and the cohesive separation. An APPROVAL_REQUEST is required.
2. **CLASS B (§2.3): the constant-c0 calibration (`Jconst_max_win`)** was added after the preliminary sw_s40 result. It is reported alongside the planned one, not instead of it, but it is a new statistic. The proposed follow-ups (a multi-a0 or cracked calibration) would also be new and need your decision.
3. **CLASS B (§2.4, minor): two unplanned data-handling thresholds**: the P > 0.2 P_peak mask for c_ratio and R/J, and the tip_dn > 0.1 δ0 mask for mixity. Neither is in PLAN.md. From my check neither changes the result (c_ratio is 1.0037 at 0.1 P_peak; the jump ratio is already 0.308 at the first admitted rows), but they are unrecorded.
4. **CLASS B (§2.6): the item 2 hypothesis is refuted** and R/P² is law-dependent near the peak. This is an unexpected result for your interpretation, not an implementation bug.

**Recomputed numbers** (system `python3`, csv module, raw `$R/laws/*_o1.csv` and `$R/a1/i0_cal_a018_o1.csv`; window = first `rows_window` rows). All match the CSV:

| quantity | case | mine | o1_summary.csv |
|---|---|---|---|
| item1_max_win | sw_s40 | 0.00100161 | 0.00100161 |
| item1_max_win | as_s21_am3 | 0.000543466 | 0.000543466 |
| Jmeas_max_win | sw_s40 | 0.0214602 | 0.0214602 |
| Jmeas_max_win | as_s21_am3 | 0.0206374 | 0.0206374 |
| c_ratio_max | sw_s40 | 1.0815 | 1.0815 |
| c_ratio_max | as_s21_am3 | 1.08142 | 1.08142 |
| jump_mix_pre | sw_s40 | 0.307886 | 0.307886 |
| jump_mix_pre | as_s21_am3 | 0.308034 | 0.308034 |
| s4a_max_dP (full record) | as_s21_a7 | 0.122 | 0.122381 |

**What must be investigated or decided for each FLAG** (not how to make it pass)
- **V1:** produce the evidence that the test suite and CI set pass on the current branch head. Decide whether `tip_state`'s jump and the load-face term need a direct test, since the mixity finding rests on them.
- **V2:** state the existing sw_s40 rerun and the in-window S4a agreement against the floor. Report that the same code and settings give different increment schedules during the end-of-ligament collapse, and what is known about the cause.
- **V3 / G3:** report the as_s21_a7 E6 failure.
- **G4:** report the 0.5 % plateau [H] failures and whether Φ(L) accounts for them.
- **G5:** decide how the in-window item 1 residuals (up to 0.26 % G_c, above the floor, growing with σ_c) are to be explained or labelled.
- **G8:** report every refuted [H] with its numbers and label the 21-law outcomes.
- **Item 2:** you need to decide what the finding means for the objective: R/P² is law-dependent in the transient above the floor, and only a calibration that is no longer elastic would work in propagation.
- **Item 3:** you need to decide which opening definition governs the mixity check and whether M1 holds for the tangential component.
- **A3:** decide whether Part A may stop without the ABAQUS comparison or must complete it.

Files: scripts/inverse/o1_analyze.py; src/tslid/analysis/notch_j.py; tests/analysis/test_notch_j.py;
results/inverse/O1_notch_J/{README.md, o1_summary.csv, o1_calibration.csv, o1_J_delta.png};
/scratch/negishi/basu56/tslid_runs/o1/a1/sw_s40_o1.csv; /scratch/negishi/basu56/tslid_runs/o1/laws/sw_s40_o1.csv;
/scratch/negishi/basu56/tslid_runs/o1/a1/i0_cal_a018_o1.csv
