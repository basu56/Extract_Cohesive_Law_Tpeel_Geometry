# physics-reviewer — o1 / A3 + option C (after decision 2026-12-04-06) — round 2 — 2026-12-05 (verbatim)

VERDICT: FLAG

Note: SLURM 47113034, the full test suite, was still running when I finished (status R at 11:15 elapsed, 1 h limit). Its output reached 67 % plus 34 more tests with no failure so far. `results/inverse/O1_notch_J/test_log.txt` does not exist yet. V1 is judged incomplete.

- **V1: FLAG (incomplete).**
  - README line 94 says "A0 unit tests pass: pass (test_log.txt, SLURM 47113034)". At review time that job had not finished and the log file did not exist. The claim is ahead of the evidence.
  - The tests ran on `e0d2036-dirty`, not the branch head. Between e0d2036 and HEAD only `scripts/inverse/o1_analyze.py` changed, and src/ and tests/ are unchanged. So this is acceptable if the job passes and that is recorded.
  - The new tests are real tests (point 3 below). `tslid.fe` is unchanged, so no forward-run regression is needed.
- **V2: PASS.**
  - Every C and A3 number I recomputed from the raw CSVs matches (table below).
  - The deterministic rerun and the S4a reproduction (in-window ≤ 5e-12, refuted on the full record for 5 runs) are now reported against the floor (README lines 95–96).
  - No new derivatives, so no finite-difference check is needed.
- **V3: FLAG.**
  - A3 has a refuted [H] (PsW, as_s40_am3, 1.35e-3) that is explained only by an untested [I].
  - The planned A3 δ_n metric cannot be evaluated, and an unplanned data mask was added in its place.
  - The M1 statement changes the meaning of "mid-plane" (README lines 51–55).

**Gates**
- **G1: PASS.** δ_f is derived and K0 is an input. The figure prints δ0 and δ_c = δ_f per law.
- **G2: PASS.** These are the same 21 admitted S4a laws, and nothing changed.
- **G3: PASS (reported).** E4 and E5 pass for all 21. E6 fails for as_s21_a7 (−0.0212), the known S4a failure, and is now reported (line 98).
- **G4: PASS (reported).** The plateau 0.5 % [H] fails for sw_s58 (0.9937) and sw_s55 (0.9943). This is reported, and the end_phi explanation is labelled [I].
- **G5: PASS with remarks.**
  - The item-1 residual above the 0.08 % floor is stated as an open [H].
  - In A3, P for as_s40_am3 differs by 5.3e-4, which is above the 0.04 % P_peak floor. It passes the plan's 1e-3 [H] and matches the known S4a level (5.5e-4).
- **G6: PASS with remark.**
  - Simulation-only quantities are labelled, and the figure axis is now δ_m*(a0), labelled as the cohesive separation.
  - README line 89 says "[D] the measurable δ* for O1 is the nodal jump (option C formula), and that agrees to ≤ 2.9e-4 across solvers". The first half is a definition, not a demonstration. Only the raw jx, jy were compared across solvers; the corrected δ* was not, because no ABAQUS φ at a0 was extracted.
- **G7: n.a.**
- **G8: FLAG.**
  - The M1 wording (Class B item 3 below).
  - "Using jy alone for δ_n errs by ≈ jx φ" (line 54) is off by a factor of about 2. Because jx ≈ −(g+jy)φ, δ_n − jy ≈ (g+jy)φ²/2 ≈ |jx φ|/2. The reported 1.6e-4 mm is correct and is the second-order value.
  - The bold sentence that the side-face opening "measures the mid-plane opening only after the layer rotation is removed" overstates the case for δ_n, which equals jy to ≤ 9.0e-4 δ_n. The correction matters for δ_s, not for δ_n.

**Class B items found**
1. **CLASS B (§2.4): the A3 "element not failed" mask** (S22 > 0 and tslid D < 1, 97–192 frames). This is new data handling, not in the plan addendum. It is disclosed and labelled as a diagnostic, and it does not replace the failed metric. The same kind of item was Class B in round 1. Inside that diagnostic, S22 vs t_n reaches 2.3e-3 (sw_s55) and 1.33e-3 (as_s40_am3). Both are above the 1e-3 level, and the README gives them without comment. The A3_tn statistic was not in the addendum's list of quantities.
2. **CLASS B (§2.6, PHYSICS_GATES §3): the A3 [H] ≤ 1e-3 is refuted for PsW, as_s40_am3 (1.347e-3).**
   - The only explanation offered is "[I] increment dependence of viscous regularisation; not tested".
   - The facts given are correct: ABAQUS Δt 0.045 against tslid 0.12 at δ ≈ 0.953, and the maximum ΔP sits at δ 0.9529.
   - The contradiction protocol steps (reproduce; separate the numerics) were not carried out.
   - The size is small and consistent with the known S4a P difference, but it is above the floor and unexplained within this job.
3. **CLASS B (§2.1, possible change of an ASSUMPTIONS entry): M1 restated.**
   - The register (ASSUMPTIONS.md line 54) and the request (lines 20–21) define M1 as "side-face opening ≈ mid-plane opening in plane strain". That is the through-width relation between the free side surface and the mid-width plane.
   - The README's M1 statement uses "mid-plane" to mean the mid-surface of the bond layer, and attaches option C to it.
   - A 2D plane-strain model cannot test the through-width part of M1. Option C addresses a different effect: layer rotation in the in-plane jump.
   - Decision C authorised adding the layer-rotation caveat, not redefining M1. The [I] scope note (lines 56–58) touches this but does not say that the original M1 remains untested.
4. **The planned A3 δ_n metric fails for all laws, and ABAQUS output after element failure cannot be compared.** This is an observation-operator problem, not physics, and the README explains it well. The data support it: LE22 stops changing from t ≈ 12.0 in sw_s40, final value 1.07 δ_f, while the nodal jump reaches 0.82 mm at the window end. The README does not name the likely mechanism, which is ABAQUS's default deletion of failed cohesive elements; I have not verified that from the deck. Whether A3 for δ_n counts as satisfied (by the pre-failure diagnostic plus the jx, jy agreement) or stays open is your decision. It goes with item 1.

Not Class B:
- The "kinematic fraction" was a planned metric without a threshold. The decision trigger fixed before computing was max |(ii)_s/(ii)_n| ≤ 0.1 with φ_ad. Reporting the fraction as ill-posed, without replacing it, is acceptable. One wording point: the README calls the "dev" row "the decisive one", but the pre-fixed trigger is the ratio row (which passes).
- Commit order supports "fixed before computing". The addendum fd193a1 (00:53:01) precedes the code commit e0d2036 (00:54:46). The C jobs started at 00:55:28 or later, and the results commit 82ec8c3 was at 01:01.

**Point-by-point**
1. **Option C.**
   - **The formula is correct.** It is identical to `CohesiveInterface.separations(frame="corotational")` (src/tslid/fe/interface.py lines 301–312) with G = (0, g), t0 = e1, n0 = e2. This is confirmed by C_seg_identity ≤ 4.4e-16.
   - **φ_ad is not computationally circular,** since it comes from the adherend F at the corner node. It is, however, nearly guaranteed by construction in this model. The cohesive frame is the line through the midpoints of the bond-face node pairs, so it is slaved to the adherend faces. I find |φ_ad − φ_seg| ≤ 4.9e-7 rad, so (ii)_ad reproduces the cohesive δ_s almost exactly.
   - **"(ii) small" is supported** (max 1.200e-3 against 0.1). It is a demonstration within the model and adds little that is independent of the cohesive mixity already accepted. The [I] scope caveat (no adhesive bulk) is necessary but should also state this point.
   - **φ evaluated at the notch-tip corner node:** how sensitive it is to where it is evaluated, compared with a DIC subset size, is not tested.
2. **A3.** P, θ1, jx and jy pass, and I reproduce them. PsW and δ_n are covered in Class B items 2 and 4. The diagnostic is labelled correctly, but it is unplanned (item 1).
3. **Direct tests.**
   - `test_tip_state_jump_and_layer_decompose` exercises the production `coh.separations` corotational frame under rigid rotation plus separation, which is not trivial. The jump assertion mainly checks node indexing. `layer_decompose` is coded independently of `separations`, so the inverse check is not circular.
   - `test_load_face_term_coarse_tpeel` compares the new FaceFlux with the analytic −(P/W) sin θ1 on a real NLGEOM deck, so it is genuine. Its 2 % tolerance is loose.
   - The production check (elastic deck 3.65e-6, 64 levels; laws ≤ 7.1e-7) is meaningful as an implementation and sign check. On a rigidly coupled face it essentially reduces to "∫P·N dS = RP reaction", so it is not an independent physics test of the derivation.
4. **Round-1 items.** All are now in the README: the deterministic rerun, the S4a full-record refutation, E6, the plateau, the R_leg face comparison, the floor statements, the [D]/[H]/[I] labels, the masks, c0 labelled post hoc, and the figure labels with δ0/δ_f (I checked the PNG). Still outstanding is the test log (V1).
5. **README numbers I could not reproduce exactly.** These are minor, all inside the README's rounding or definition, and none is material:
   - "LE22 frozen from t ≈ 12.6": I get exact constancy from t = 12.02.
   - "sw_s40 jy median 0.32 mm": I get 0.31 over the window rows; the README's row set may be masked.

**Recomputed numbers** (system python3 with the csv module, from the raw `$R/laws/*_o1.csv`, `*_o1_jdec.csv`, `$R/abq/*_abq.csv` and `$R/a1/i0_cal_a018_o1*.csv`; window = first `rows_window` rows; my own linear time interpolation)

| quantity | case | mine | summary / README | match |
|---|---|---|---|---|
| C max \|(ii)_s/(ii)_n\| pre (φ_ad) | max over 21 (sw_s58) | 1.2002e-3 | ≤ 1.20e-3 | yes |
| C same, post | max over 21 | 1.1840e-3 | ≤ 1.18e-3 | yes |
| C max \|(ii)_s − δ_s\|/δ_n (φ_ad / φ_face) | max over 21 | 2.69e-5 / 4.9e-7 | 2.7e-5 / 5.0e-7 | yes |
| max \|φ_ad − φ_seg\| | max over 21 | 4.9e-7 rad | 5.0e-7 | yes |
| kinematic-fraction median | range | 0.545 … 0.584 | 0.54 … 0.58 | yes |
| max \|δ_n − jy\|, relative to δ_n | max over 21 | 1.56e-4 mm, 9.03e-4 | 1.6e-4, 9.0e-4 | yes |
| load-face flux / PsW − 1 | elastic deck (64 levels, θ1 to −0.1146) | 3.65e-6 | 3.7e-6 | yes |
| same | laws, max (sw_s40) | 7.13e-7 | 7.2e-7 | yes |
| A3_P | as_s40_am3 | 5.251e-4 (maximum at δ 0.9529) | 5.25e-4 | yes |
| A3_PsW | as_s40_am3 | 1.3473e-3 | 1.347e-3 | yes |
| A3_θ1 / A3_jx | as_s40_am3 | 4.25e-4 / 2.89e-4 | 4.2e-4 / ≤ 2.9e-4 | yes |
| A3_dn | sw_s40 / as_s40_am3 / sw_s55 | 37.6 / 49.7 / 53.9 | same | yes |
| LE22 final / δ_f | range over 21 | 1.012 … 1.115 | 1.01–1.11 | yes |
| pre-failure frames; δ_n; δ_s; t_n (sw_s55) | 21 laws | 97–192; 3.93e-4; 2.43e-5; 2.26e-3 | 97–192; 3.9e-4; 2.4e-5; 2.3e-3 | yes |

**What must be investigated or decided for each FLAG**
- **V1:** the outcome of 47113034 has to be checked, and the log produced. It must be confirmed that the tested tree (e0d2036 plus a dirty o1_analyze.py) is equivalent to HEAD for src/ and tests/. Until then the README's "pass" is unsupported.
- **V3 / Class B 1 and 4:** you decide whether the "element not failed" mask is accepted as a disclosed diagnostic. You also decide whether A3 for δ_n is satisfied or stays open, given that ABAQUS cohesive output cannot be compared after failure. The cause (element deletion or otherwise) should be established from the deck or the documentation, not assumed.
- **V3 / Class B 2:** you decide whether the PsW refutation for as_s40_am3 is accepted as the known cross-solver level, or must be investigated under PHYSICS_GATES §3. The increment-dependence [I] is untested.
- **Class B 3 / G8:** you decide the wording of M1. Should the register keep "side face ≈ mid-plane (through-width, plane strain)" as an untested assumption, separate from the layer-rotation caveat from option C? Also open: whether the corrected-jump formula becomes part of the O1 observable definition (an ASSUMPTIONS/D41 entry). The "≈ jx φ" error statement and the over-strong bold sentence need to be checked against the second-order result.
- **G6:** decide whether the README's "[D] measurable δ*" sentence can stand without a cross-solver comparison of the corrected δ* (no ABAQUS φ at a0 was extracted).

Relevant files:
- /scratch/negishi/basu56/tslid-o1/results/inverse/O1_notch_J/README.md
- /scratch/negishi/basu56/tslid-o1/results/inverse/O1_notch_J/PLAN.md
- /scratch/negishi/basu56/tslid-o1/results/inverse/O1_notch_J/o1_summary.csv
- /scratch/negishi/basu56/tslid-o1/src/tslid/analysis/notch_j.py
- /scratch/negishi/basu56/tslid-o1/src/tslid/fe/interface.py
- /scratch/negishi/basu56/tslid-o1/tests/analysis/test_notch_j.py
- /scratch/negishi/basu56/tslid-o1/scripts/inverse/o1_jump_decomp.py
- /scratch/negishi/basu56/tslid-o1/scripts/inverse/o1_analyze.py
- /scratch/negishi/basu56/tslid-o1/docs/ASSUMPTIONS.md
- /scratch/negishi/basu56/tslid_runs/o1/jdec/tests-47113034.out
