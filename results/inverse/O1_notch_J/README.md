# O1 Part A — notch-tip J–δ* (D34) — results after decision 2026-12-04-06 (A + C), 2026-12-05

Request `docs/requests/O1_NOTCH_TIP_J.md`; plan `PLAN.md` (+ addendum 2026-12-05). Units mm–N–MPa, J in N/mm.
Labels: [D] demonstrated by our runs, [H] hypothesis, [I] interpretation. J by EDI, R terms, Φ(δ*) with the
known law and the elastic calibration are **simulation-only** (G6). Measurable: P, θ1, δ* (and, by DIC, the
nodal jump and the adherend rotation at a0).

Decision 2026-12-04-06 (user): Option A + C; B (a new J calibration route) **not approved**. Recorded in
`APPROVAL_REQUEST.md`, to go to D34 at merge.

## Result of Part A (21 S4a laws, tslid.fe, D26 window unless stated)

| item | result | label |
|---|---|---|
| 1 path independence | \|J_A − (Φ(δ*) − Φ(L))\| = 3.1e-4 … 2.6e-3 G_c in the window (sw_s58 largest; grows with σ_c). Request [H] ≤ 1 %: **holds**. Above the 0.08 % floor for σ_c ≥ 40: the residual stays an **open [H]**, reported, not adjusted (decision). Full record: 0.53 … 1.00 G_c, always after the window end (end-of-ligament collapse; cause not shown [I]) | [D] |
| 2 J from P, θ1 + one elastic calibration | J_meas error 1.8 … 2.2 % G_c (max just after the peak); R/P² ÷ c_el(θ1) = 1.000 … 1.082; at matched θ1 R/P² is law-independent in propagation (≤ 0.002 %) but law-dependent near the peak (0.86 % at θ1 −0.008, 3.4 % at −0.012). Plan [H] "R = c(θ1)P² from one elastic calibration": **refuted** above the floor. J is not measurable this way. | [D] finding |
| 2 post-hoc diagnostic | constant c0 (θ1 → 0) calibration, `Jconst_max_win` 0.50 … 2.9 % G_c. **Labelled post-hoc diagnostic, not a measurement route** (decision) | diagnostic |
| 3 mixity (A7 check on the cohesive separation, per decision) | \|δ_s/δ_n\| at a0 ≤ 1.2e-3 before and after the peak → mode-I dominated; A7's mixed-mode rule is not exercised | [D] |
| 3 nodal jump | \|Δu_x/Δu_y\| at a0 = 0.31 before the peak, 0.08–0.21 after: **layer rotation** (option C below) | [D] |
| 4 δ* at J_A = 0.995 G_c | δ*/δ_f = W⁻¹(0.995 G_c)/δ_f within 0.004 (0.014 for as_s40_am3; 0.006–0.010 for sw_s45–58); 0.69 … 0.96 of δ_f. With J_meas: 0.52 … 0.95 (as much as 0.17 δ_f low). The plan [H] "within the J error" was not tested quantitatively (no propagated error) | [D] |

**[D] The J identity holds; [D] the measurable route (P, θ1 + elastic calibration) misses by ~2 % G_c.** Figure
`o1_J_delta.{png,pdf}`: J/G_c against δ_m*(a0) for σ_c 21 α −3, σ_c 40 α 0, σ_c 40 α 7. Line: the law's Φ;
circles: J from the boundary (EDI, simulation-only); crosses: −(P/W) sin θ1 + c_el(θ1)P² (model-based elastic
calibration). δ0 and δ_c = δ_f are printed per law. The brittle laws have δ_f = 14–128 µm (sw_s58 13.8 µm,
sw_s21 38 µm, as_s21_a7 128 µm): resolving the shape needs δ* to a fraction of that. A DIC resolution of 0.5–1 µm
is ≈ 4–7 % of δ_f for sw_s58 [I]. Part B quantifies this.

### Option C — decomposition of the nodal jump at a0 [D]
Exact COH2D4/NLGEOM kinematics (TPEEL.md §3), gap g = 0.4 mm, layer rotation φ:
  **δ_s = jx cos φ + (g + jy) sin φ,  δ_n = −jx sin φ + (g + jy) cos φ − g**  (small φ: δ_s ≈ jx + gφ, δ_n ≈ jy − jx φ),
with jx, jy the global jump u_top − u_bot of the two bond-face points at a0 (what side-face DIC sees).
`scripts/inverse/o1_jump_decomp.py`, SLURM 47113035 (sw_s40, elastic deck) + 47113103 (20 laws), existing q states.

| check | measured (21 laws) | threshold | outcome |
|---|---|---|---|
| φ = cohesive element mid-surface rotation: (ii) − (δ_s, δ_n) | ≤ 4.4e-16 mm | 1e-12 (identity) | pass |
| recomputed jump vs the run's csv | 0 | — | pass |
| **φ_ad = adherend polar rotation at the a0 face nodes (primary)**: max \|(ii)_s/(ii)_n\| pre / post peak | 0.84e-3 … 1.20e-3 / 0.81e-3 … 1.18e-3 | ≤ 0.1 ("small", fixed before computing) | **small** |
| same, φ_face (rotation of the two bond-face lines) | 0.84e-3 … 1.20e-3 | ≤ 0.1 | small |
| max \|(ii)_s − δ_s\|/δ_n, φ_ad / φ_face | ≤ 2.7e-5 / ≤ 5.0e-7 | — | (ii) ≈ cohesive δ_s |
| max \|φ_ad − φ_seg\| | ≤ 5.0e-7 rad (φ_seg reaches −0.0155 … −0.0160 rad in the window) | — | — |
| planned "kinematic fraction" median gφ_ad/(−jx) | 0.54 … 0.58 | — | see note |

- **[D] The 0.31 tangential jump is the rigid rotation of the 0.4 mm layer**: once the measured adherend
  rotation is removed, the remaining tangential separation equals the cohesive δ_s (≤ 1.2e-3 δ_n). Mode I is confirmed.
- Note on the planned kinematic-fraction metric: it uses gφ only. The exact kinematic part is (g + jy) sin φ.
  In most window rows the tip has failed and jy is comparable to g (sw_s40: median ≈ 0.31–0.32 mm depending on the
  row set, up to 0.85 mm at the window end over the 21 laws), so gφ/(−jx) ≈ g/(g + jy) ≈ 0.55.
  The metric was ill-posed for the post-failure rows. The decision trigger fixed before computing is the ratio row
  (max |(ii)_s/(ii)_n| ≤ 0.1), which passes. Reported, not replaced.
- **Layer-rotation caveat for the DIC opening (decision C).** M1 itself is **not** restated here: its wording is
  an open item of the approval request (review round 2, Class B item 3). The register's M1 ("side-face opening ≈
  mid-plane opening in plane strain") is a through-width statement, and this 2D model cannot test it; it stays untested.
  What option C adds, in-plane: a DIC measure of the separation at the notch tip must remove the layer rotation,
  δ_n = −jx sin φ + (g + jy) cos φ − g,  δ_s = jx cos φ + (g + jy) sin φ, with φ the adherend rotation at a0 measured by
  the same DIC. The raw tangential jump is not a mode-II separation: the correction matters for δ_s.
  For δ_n it is second order: δ_n − jy ≈ (g + jy)φ²/2 ≈ |jx φ|/2. Measured: max |δ_n − jy| = 1.6e-4 mm, ≤ 9.0e-4 δ_n
  (21 laws, window, mask) [D].
- [I] Scope of this result:
  - In the model the 0.4 mm layer has no bulk of its own (a COH2D4 element across the gap, constitutive
    thickness 1). Its frame is the line through the midpoints of the bond-face node pairs, so it is slaved to the
    adherend faces. That φ_ad ≈ φ_seg (≤ 5e-7 rad) is therefore nearly guaranteed by construction. The
    demonstration holds within the model and adds little that is independent of the accepted cohesive mixity.
  - In a real joint the adhesive is a deformable layer with its own shear. Whether side-face DIC on a real
    specimen sees the same decomposition is not tested here (Phase 4).
  - φ is evaluated at the notch-tip corner node. How sensitive it is to the evaluation point, compared with a DIC
    subset size, is not tested.

### Load-face term, direct checks [D]
- Unit test (coarse T-peel elastic deck, NLGEOM, two levels): the loaded-face slave nodes move rigidly with θ1, and the
  Eshelby flux through the loaded face equals −(P/W) sin θ1 within 2 % (see test log).
- Production: `FaceFlux` on the C_TOP edges vs PsW: elastic deck ≤ 3.7e-6 relative (64 levels, θ1 to −0.115 rad);
  21 laws ≤ 7.2e-7 (P > 0.2 P_peak, window).

### A3 — ABAQUS comparison (measurables; existing ODB extractions `$R/abq/*_abq.csv`, SLURM 47085092) [D]
tslid interpolated in time onto the ABAQUS frames inside the window. Metric max \|Δ\| / max \|value\|. Plan [H] ≤ 1e-3.

| quantity | 21 laws | outcome |
|---|---|---|
| P | 2.8e-5 … 5.3e-4 (as_s40_am3; S4a gave 5.5e-4 for the same law) | pass |
| θ1 (UR3) | 6.1e-6 … 4.3e-4 | pass |
| face-node rotation vs UR3 (ABAQUS internal) | ≤ 6.1e-7 | pass |
| jump jx / jy at a0 | ≤ 2.9e-4 / ≤ 2.2e-4 | pass |
| PsW = −(P/W) sin θ1 | 3.5e-5 … 8.8e-4 for 20 laws; **1.35e-3 for as_s40_am3** | **fails for 1 law** |
| cohesive δ_n at a0 (LE22, ip1), full window | 4.9 … 54 | **fails, all laws: ABAQUS output is frozen after element failure** |
| same if LE22 were ln(1 + δ) | 0.77 … 0.97 | LE22 is not ln(1 + δ) |
| ABAQUS jump ratio / cohesive ratio | 0.308 / ≤ 1.2e-3 | same as tslid |

- **δ_n:** S22 = 0 from about δ_f on, and shortly after that LE22 stops changing: its final value is 1.01–1.11 δ_f
  (sw_s40: 0.02134 mm = 1.07 δ_f, exactly constant from t ≈ 12.0 while tslid δ_n and the ABAQUS nodal jump reach 0.43 mm at t = 47). The ABAQUS cohesive output stops representing the separation
  once the element has failed. Mechanism [H]: ABAQUS's default deletion of fully damaged cohesive elements; not
  verified from the deck or the documentation. The planned window metric therefore cannot pass.
  **Diagnostic, not part of the plan (unplanned mask, Class B item 1 of the approval request):** on frames where the
  ABAQUS element is not failed (S22 > 0 and tslid D < 1; 97–192 frames per law), δ_n agrees to ≤ 3.9e-4 and δ_s to
  ≤ 2.4e-5 δ_n,max. S22 vs tslid t_n (not a planned quantity) reaches 2.3e-3 (sw_s55) and 1.33e-3 (as_s40_am3), above
  the 1e-3 level: reported, not explained. Before failure LE22 equals the separation (sw_s40 at 0.0173 mm: 2.6e-5),
  not its logarithm.
- **PsW, as_s40_am3:** P (5.3e-4) and θ1 (4.2e-4) each agree at the S4a cross-solver level. The maximum P difference
  sits in propagation (δ = 0.95 mm), where ABAQUS ran increments of 0.045 against tslid's 0.12 (26 cutbacks in this
  tslid run). [I] This is the increment dependence of the viscous regularisation; not tested here. The contradiction
  protocol (PHYSICS_GATES §3) was not carried out: this is Class B item 2 of the approval request.
- [D] The raw nodal jump jx, jy at a0 agrees across solvers to ≤ 2.9e-4. The corrected δ* (option C formula) was **not**
  compared across solvers, because no ABAQUS adherend rotation at a0 was extracted.

### Reproducibility, gates and every plan [H] (option A reporting)
| plan [H] / gate | outcome | numbers |
|---|---|---|
| A0 unit tests pass (full suite incl. the new direct tests) | **TBD**: SLURM 47113034 still running at the stop (no failure in the output so far); tested tree e0d2036 (src/, tests/ identical to HEAD) | `test_log.txt` once complete |
| A1 rerun equals S4a to ≤ 1e-9 P_peak | holds **in the window** (≤ 5e-12) for all 21; **refuted on the full record for 5**: as_s21_a7 (0.12), as_s40_a5 (0.16), as_s40_am3 (0.040) take different increment paths from increments 702–719 (δ ≥ 1.36 mm, after the window end); as_s21_am3 2.3e-7, as_s40_a7 6.6e-7 with the same increments | [D]; cause (threaded reduction order) [H], untested |
| V2 deterministic rerun sw_s40 (47085090 vs 47085091_4) | ΔP ≤ 3.5e-9 N ≈ 6e-12 P_peak; ΔJ_A 8e-12; Δtip_dn 4e-12 | pass (within 1e-9) |
| G3 E4/E5 | pass, all 21 | [D] |
| G3 E6 | as_s21_a7 −0.0212 (tolerance 0.02): **fails**, identical to S4a (known) | [D] |
| G4 plateau J_A/G_c within 0.5 % | mean 0.99984–0.99999; min 0.9937 (sw_s58) and 0.9943 (sw_s55): **fails for 2**; end_phi reaches 0.0038 G_c for sw_s58 [I: would account for it] | [D] |
| strip spread ≤ 0.2 % G_c | A ≤ 1.7e-4, B ≤ 1.5e-4 G_c | pass |
| R_leg face vs EDI ≤ 5 % of R_leg | median 5.5 %, max 38–41 % of R_leg; absolute ≤ 0.0027 G_c (re-entrant leg corner) | **fails** (relative); small in absolute terms |
| item 1 ≤ 1 % G_c | pass in the window (above the floor for σ_c ≥ 40: open [H]) | above |
| item 2 R = c(θ1)P² | refuted | above |
| item 3 mixity ≲ 0.1 | cohesive: pass; jump: 0.31 = layer rotation (C) | above |
| item 4 δ* = W⁻¹(0.995 G_c) within the J error | agreement 0.004–0.014 δ_f; "within the J error" not quantified | partial |
| A3 ≤ 1e-3 | pass for P, θ1, jx, jy; PsW fails for 1 law; δ_n not comparable past element failure | above |
| C (ii) small | pass | above |

**Disclosed diagnostic masks** (accepted by decision 2026-12-04-06): P > 0.2 P_peak for R/P² and R/J; tip_dn > 0.1 δ0
for the mixity ratios (also used for C). Reviewer's check (round 1): neither changes a result (c_ratio is 1.0037
at 0.1 P_peak; the jump ratio is already 0.308 at the first admitted rows). New in this round and **not in the plan**:
the A3 "element not failed" frames (diagnostic only, above).

## Runs (this round)
| job | what | status |
|---|---|---|
| 47113034 | full test suite at the branch head | see `test_log.txt` |
| 47113035_4, _21 | option C: sw_s40, elastic deck | completed, exit 0 |
| 47113103_0–3,5–20 | option C: the other 20 laws | completed, exit 0 |
| 47113136 | `o1_analyze.py --abq` | completed, exit 0 |
No FE runs. Earlier runs: table at the end.

# History (status notes as written)

## Status (2026-12-03 22:00)

- A0 done: `src/tslid/analysis/notch_j.py`, 10 unit tests pass (commit 4d48514 + fix d6b3fbd). Physics review
  not yet run (bundled with A1).
- A1 partly done: elastic calibration deck a0 = 18 complete (job 47051123); `sw_s40` run (job 47051122)
  **hung in increment 758 of ~839** (δ = 1.436 mm, inside the end-of-ligament collapse) with no CPU use for
  > 20 min, cancelled. Rows 1–757 are valid and identical to S4a `sw_s40_default` (P to 10 digits).
- Cause [D, measured 21:40–21:55]: the `/scratch/negishi` Lustre filesystem is degraded. Reading a 200 kB CSV
  takes 7–9 s, shared libraries in every `.venv` (this worktree, the main clone, tslid-i1) take 8–15 s or time
  out; a login-node Python stalled in state `I` (Lustre wait) with zero CPU. Reruns 47052031 (4 threads) and
  47052032 (1 thread), both with a watchdog, have been stuck at Python startup since 21:34. **Not a code or
  solver failure** [I: the hang at increment 758 is most likely the same stall, a lazily loaded library or
  page fault; not proven].
- A2 (21 laws), A3 (ODB extraction), the physics review and the merge are not started.

## Status (2026-12-04 09:37) — resumed under the dispatcher, WAITING ON SLURM

- Resumed on the user's decision file `docs/requests/decisions/2026-12-04-04_o1_resume.md` (no DECISIONS entry,
  as that file says). `main` merged into `o1` (no conflicts).
- Filesystem check [D]: the S4a CSV read takes 0.035 s (was 7–9 s). Python startup is still slow: `import numpy,
  scipy` on a compute node 6.4 s (probe job 47085057); `uv run` on the login node did not finish within 2 min.
  Judged usable (no indefinite stall), so the runs were submitted; each has a time limit and o1_run.py's watchdog.
- 47052031 / 47052032 (last night's reruns): TIMEOUT, never got past Python startup; no output.
- The hung run's files (rows 1–757, 963 MB state) were moved to `$R/a1_hung_47051122/` (kept as the record).
- Submitted: 47085090 (`sw_s40` rerun → `$R/a1`), 47085091 (21-law array → `$R/laws`), 47085092 (ODB extraction
  array, new `scripts/inverse/o1_odb_extract.sh` → `$R/abq`). `WAITING.json` lists them.
- Decision-file items still to do on resume: δ_t/δ_n at the tip reported explicitly (APPROVAL_REQUEST if not
  small, D41 item 3); every J–δ* evaluation restricted to the D26/D29 window (the analysis already uses the
  D26 'front' window; full-record values are reported separately); compare with F1's `data/abaqus_truth/` once
  F1 merges (not yet).

## Status (2026-12-04 11:15) — runs complete, analysis job queued, WAITING ON SLURM 47088280

- 47085057 (probe), 47085090 (sw_s40 rerun), 47085091_0–20 (21 laws), 47085092_0–20 (ODB extraction): all
  COMPLETED, exit 0 [D, sacct]. Every tslid run log ends `failed=False`; 825–895 increments, 5–26 cutbacks
  (largest: as_s40_am3 26, sw_s58 25), wall 380–1200 s. The 21 `*_abq.csv` exist; extraction logs show no errors.
- The sw_s40 rerun no longer hangs (838 increments, past the old hang at increment 758) [D]; consistent with the
  filesystem interpretation of the hang [I].
- Filesystem: the S4a CSV read takes 0.23 s.
- Step 4 (analysis) submitted as SLURM 47088280 (`o1_analyze.py`, output `$R/analyze-<id>.out`, results here;
  `records/` created). Interactive Python on the login node was not available in this session.
- Still open for A3: `o1_analyze.py` does not yet read `$R/abq/*_abq.csv` (the docstring mentions `--abq`, the
  argparse does not). The θ1 / δ*(a0) / P sin θ1 comparison with ABAQUS still needs implementing.
- Negishi maintenance today at 16:00 EST.

## Status (2026-12-04, after 47088280) — STOPPED, Class B: see `APPROVAL_REQUEST.md`

- 47088280 (analysis) COMPLETED, exit 0 [D]. Its outputs are committed: `o1_summary.csv` (21 laws),
  `o1_calibration.csv`, `o1_J_delta.{png,pdf}`, `records/` (1.7 MB).
- physics-reviewer round 1: **FLAG** on V1, V2 and V3 (`reviews/A0-A2_round1.md`). It recomputed the key
  numbers from the raw CSVs, and they match.
- Class B items, detailed in `APPROVAL_REQUEST.md`:
  - **Mixity.** The nodal jump ratio at a0 is 0.31 before the peak. The cohesive ratio is ≤ 1.2e-3.
  - **Refuted [H].** J from P, θ1 and an elastic c(θ1) misses by 1.8–2.2 % G_c, against a 0.08 % floor.
    R/P² depends on the law near the peak (up to 3.4 %).
  - **Unplanned statistic and masks.** A post-hoc statistic (c0) and two data masks that are not in PLAN.md.
- Item 1 [D]: |J_A − (Φ(δ*) − Φ(L))| ≤ 0.26 % G_c inside the D26 window, for all 21 laws.
- Not done:
  - A3, the ABAQUS comparison;
  - the test log;
  - direct tests of `tip_state` and the load-face term;
  - figure labels;
  - the final results section.

  These are waiting for the decision. Python could not be run in this session (tool permission).
- Refuted or partly failed plan [H]s, to be written up in full after the decision:
  - **S4a reproduction ≤ 1e-9.** It holds in the window (≤ 5e-12). On the full record it fails for 5 runs:
    3 take different increment paths in the collapse, and 2 differ by 2e-7 and 7e-7.
  - **Plateau within 0.5 %.** min 0.9937 for sw_s58.
  - **R_leg face vs EDI ≤ 5 %.** The median is 5.5 %. In absolute terms it is ≤ 0.0027 G_c.
  - **E6 for as_s21_a7.** −0.0212, a known failure since S4a.

## Resume instructions (next session, once scratch reads are normal again)

```bash
cd /scratch/negishi/basu56/tslid-o1 && git pull
R=/scratch/negishi/basu56/tslid_runs/o1
# 0. check the filesystem: this should take well under 1 s
time cat /scratch/negishi/basu56/tslid_runs/solver_S4a/sw_s45_default_jax.csv > /dev/null
# 1. if 47052031 / 47052032 completed, use $R/a1_t4 (and compare the 1-thread run); otherwise rerun:
sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G --time=01:00:00 --job-name=o1_s40 \
  --output=$R/a1/slurm-%j.out scripts/inverse/o1_run.sh one /scratch/negishi/basu56/tslid_runs/solver_S4a/sw_s40.inp $R/a1
# 2. the 21 laws (array; sw_s40 is task 4)
sbatch --account=tomar --partition=cpu --ntasks=1 --cpus-per-task=4 --mem=16G --time=01:00:00 --array=0-20 \
  --job-name=o1_laws --output=$R/laws/slurm-%A_%a.out scripts/inverse/o1_run.sh laws
# 3. ABAQUS measurables (abaqus python, no licence needed for ODB reads; cohesive strain is LE under NLGEOM)
#    one job per ODB: phase1a_sigc_sweep/sw_*.odb, phase1b_alpha_sweep/as_*.odb  ->  $R/abq/<job>_abq.csv
# 4. analysis (login node is fine once the FS is healthy):
uv run --locked --extra fe python scripts/inverse/o1_analyze.py $R results/inverse/O1_notch_J
```
Then: review the gates below, physics-reviewer, checkpoint commit, stop for review (Part A stop point).
**As of 2026-12-04 09:37 steps 1–3 are submitted (47085090/1/2); on resume: delete WAITING.json, check
`sacct` and every slurm-*.out (report failures), then step 4.**
Delete the hung run's 963 MB state file `$R/a1/sw_s40_o1_q.bin` or keep it as the record of the hang.

## Derivation (re-derived, as the request asks)

Each adherend is a homogeneous hyperelastic body (SVK), quasi-static, without body force. The Eshelby tensor
Σ = w I − Hᵀ P is therefore divergence-free, and ∮ Σ N·e1 dS = 0 over each adherend. Summed over both adherends:

  J ≡ −(P/W) sin θ1 + R_leg + R_taper (+ R_end) = Φ(δ*(a0)) − Φ(δ(L)),

- R_* = ∫ w N1 dS over the faces with N1 ≠ 0:
  - legs: x = 0 (both adherends, groove floor to leg end), and x = H above/below the arms;
  - groove tapers, x ∈ [14.7, 17];
  - end face, x = L.
- The load-face term follows from the rigid motion of the coupled face (∂u/∂X1 = (R(θ1) − I)e1 along it) and
  zero horizontal force at RP1 (u1 free).
- The clamped face contributes nothing (u ≡ 0, N1 = 0).
- θ1 < 0 in our runs. With the request's sign convention the load-face term is written (P/W) sin θ1; here it is
  −(P/W) sin θ1 > 0.
- The bond-face term equals Φ(a0) − Φ(L) if every bond point has loaded monotonically in δ_m.
- `tpeel_face_groups` raises if any other boundary edge has N1 ≠ 0. None does, in the coarse and the
  production decks [D].

## Results so far

**Unit tests [D]** (`tests/analysis/test_notch_j.py`, 10 pass):

| check | measured |
|---|---|
| pure end moment, J = M²/(2E′I) | exact to 1e-14 (7e-7 in the strip next to the clamp) |
| same, SVK at small load | 3e-6 |
| end-shear cantilever: J through three cuts | equal to ≤ 1e-3 (R = 0 on a straight specimen) |
| inclined traction-free face: ∫ w N1 dS vs the jump in J | 1.5e-4 |
| edge-evaluated H vs quadrature H | ≤ 1e-10 |
| Φ(δ_f) = G_c; Φ′ = σ | 1e-12; 1e-5 σ_c |

**Elastic calibration deck, a0 = 18, NLGEOM, 64 levels to δ = 1.6 mm (job 47051123, 33 s) [D]**
- J_A (EDI on strip 17–18 mm) vs Φ = K0 δ²/2 at a0: −0.245 %, constant over the whole load range.
  [H] a discretisation offset of the elastic-interface start.
- Strip-to-strip spread: 3.5e-4 J (A strips), 1.5e-4 J (B strips).
- R/P²:
  - −5.32e-7 (N mm)⁻¹ at θ1 → 0, falling to −4.47e-7 at θ1 = −0.032 and −1.99e-7 at −0.115;
  - R_taper ≈ −0.47 J (dominant); R_leg = +0.010 … +0.19 J.
- Decomposition, EDI vs face integrals:
  - R_taper agrees to 0.9 % of R_taper;
  - R_leg agrees to ≈ 0.004 J (re-entrant leg corner, integrable singularity).

**sw_s40 (σ_c 40, α 0), rows 1–757 of the hung run, preliminary [D]**:

| quantity | value |
|---|---|
| P vs S4a `sw_s40_default` | identical to the printed 10 digits (same code and increments) |
| item 1: \|J_A1 − (Φ(δ*) − Φ(L))\|/G_c | ≤ 3.4e-4 for δ ≤ 1.18 mm; 2 % at δ 1.38 and 14 % at 1.436 (end-of-ligament collapse, zone at x = L) |
| plateau J_A1/G_c (a0 point failed) | 0.9998–1.0003 (G4) |
| actual work ∫t·dδ at a0 − Φ | +6.4e-4 G_c (viscous overstress + trapezoid) |
| strip spread (A) | ≤ 8e-5 G_c |
| item 2: R/P² along the record | −5.29e-7 … −4.82e-7 |
| elastic c(θ1) at the same θ1 | −4.98e-7 … −4.46e-7 (differs by up to ~8 %) |
| J_meas = −(P/W) sin θ1 + c(θ1)P², error vs Φ(δ*) | up to 1.9 % G_c (near and after the peak) |
| load-face term alone, −(P/W) sin θ1 | up to 1.39 G_c at the peak, 1.05–1.26 G_c in propagation |
| item 3: \|δ_s/δ_n\| at a0 (cohesive separation) | ≈ 1e-3 before and after the peak |

[D, preliminary, one law] The [H] "R/P² = c(θ1) from one elastic calibration" is **not confirmed**. The cracked
record's R/P² is not the elastic deck's at the same θ1; it lies closer to the small-θ value c0 = −5.32e-7.
[H] The relevant variable is not θ1 alone: the arm rotation between the leg and the taper differs between a
cracked and an elastic specimen at the same θ1. To be tested across the 21 laws: whether R/P² is
law-independent along the record, and whether a constant c0 or a calibration over several a0 (the I0 decks,
a0 = 18–66) does better. Not changed after seeing results: the planned c(θ1) is still the reported primary
calibration; the alternatives will be reported next to it.

## Runs

| job | what | status |
|---|---|---|
| 47051009 | coarse smoke (h_coh 0.5), before the element-selection fix | completed, superseded |
| 47051072/3 | first A1 submission | cancelled before start (a failing test, fixed d6b3fbd) |
| 47051122 | sw_s40, 4 threads | **hung** at increment 758, cancelled (filesystem) |
| 47051123 | elastic a0 = 18 calibration, 64 levels | completed |
| 47051126, 47051207 | ODB extractor tests | failed: no `E` in frame 0 / cohesive strain is `LE` (fixed) |
| 47051446 | ODB field-key probe | completed |
| 47052014 | ODB extractor sw_s40 (LE fix) | submitted, outcome not checked |
| 47052031, 47052032 | sw_s40 rerun, 4 and 1 threads, watchdog | stuck at startup (filesystem) at 22:00 |
