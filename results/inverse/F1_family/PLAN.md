# F1 plan — the admissible family of fracture constitutive laws (D39 reserved)

Request: `docs/requests/F1_ADMISSIBLE_FAMILY.md` (approved; QUEUE 2026-12-04-02). Branch `f1`, worktree
`/scratch/negishi/basu56/tslid-f1`, scratch root `/scratch/negishi/basu56/tslid_runs/f1/`, SLURM prefix `f1_`.
Written by Claude Code, 2026-12-04. Strategy: `docs/IDENTIFICATION_STRATEGY.md` (D38).

## Question

Given G_c and K, which α-family laws reproduce an ABAQUS P–δ record (D29 bins, full window) within a
model-accuracy tolerance τ, how far apart are they **as laws** (W(δ)/G_c, σ_c), and which single piece of
added physical information (strength bound, δ_f, one J–δ* point) shrinks that set the most?

## Sub-steps

### F1.0 Truth records into `data/abaqus_truth/` (no solver runs)
- Records: the 23 production ABAQUS truths of `phase1a_sigc_sweep` (9) and `phase1b_alpha_sweep` (14) =
  every ABAQUS truth read by the merged inverse studies (I0, I1a; `grep` of scripts/src). O1's own runs
  are not merged and are not included.
- `scripts/inverse/f1_extract_truth_odb.py` (abaqus python, dependency-free apart from abaqus numpy): per
  field frame (= per increment; field and history frequency 1) RP1 U1/U2/RF2, RP1 UR3 (history), the
  energies (history), and the displacements U1/U2 of the two bond-face nodes at x = a0 (notch tip),
  from which the opening across the bond line at a0 is formed (global components; normal = ΔU2,
  tangential = ΔU1; the raw node displacements are stored too, so O1 can form any other measure).
  Sha256 of every ODB. Runs on a compute node (`sbatch`, job `f1_x`; ~23 × 750 MB ODB reads).
- `scripts/inverse/f1_export_truth.py`: writes `history.csv` (u and P copied **verbatim as text** from the
  extraction already used by every inversion, `<job>_response.csv`, so they are bitwise the same numbers;
  the new extraction is checked against them) and `meta.json` (law, deck params, builder commit, ABAQUS
  version, SLURM job ID, run dir, d_end from the D26/compare_ld window, P_peak, δ_peak, ODB sha256,
  extractor scripts and commits). Size check against DATA_POLICY (≤ 5 MB/file, ≤ 50 MB total).
- `src/tslid/inverse/truth_store.py`: `record(job)` → same dict as `data.abaqus_record`.
- Tests: for all 23 records, loader = `abaqus_record` from scratch (u, P bitwise; d_end, δ_peak, P_peak,
  params equal) and the D29 binned vectors identical (both windows).
- `data/abaqus_truth/README.md`; `docs/DATA_POLICY.md` text as given in the request (F1.0 item 5).
- [H0] none (data handling only). V1 = tests above; V2 = new extraction reproduces the old u, P to float32
  rounding at every frame; V3 = reviewer checks the stored records reproduce the I1a Jacobian inputs
  (same binned data) and that no record was altered.
- Cost: one extraction job, ≈ 1–2 core-hours. Checkpoint `f1/F1.0: …` before F1.1.

### F1.1 Profile of the family (heavy, sbatch)
- Code: `src/tslid/inverse/family.py` (fixed-σ_c forward wrapper, continuation, profile records, family
  extraction, band and metrics); `scripts/inverse/f1_profile.py`, `run_f1.sh`.
- **D41 edit:** optional `phi_max` (default ½) in `laws.AlphaLaw.check_energy_constraints` and in
  `gauss_newton.Bounds` (E2 test `phi_e <= phi_max`); only F1 passes 1. The legacy `e2="project"` path is
  left unchanged (it is not used by F1). V1: existing tests unchanged; one production forward run + one I1a
  iterate bit-identical (re-evaluate the I1a end point `as_s40_a7` prepeak s1 under det_env, 1 thread;
  reference J = 474527.41446325695, 928 increments, 40 cutbacks, INVERSE_LOG I1a V2).
- Per truth (`sw_s40`, `as_s21_am3`, `sw_s21`, `as_s40_a7`), σ_c fixed on a grid, minimize r over
  θ = (ln G_c, α) with the D37 LM (E2 by backtracking with φ_max = 1, D37 stopping 30 accepted / 60
  evaluations, xtol 1e-6, step cap 0.5 / 3.0 as I1a), S5a exact sensitivities, D24 solver, own adaptive
  schedule, D29 full window. r = RMS(binned residual)/P_peak(data). LM scale s = 1e-3 P_peak (scales J only).
- Grid (MPa; σ_c,max = √(2KG_c) = 82.46 at G_c 0.4; the top point φ_e = 0.94, the last 3 % below the
  limit is not sampled because the law becomes a near-vertical drop there):
  - σ_c,true = 40: 10, 15, 20, 25, 30, 34, 37, **40**, 43, 47, 52, 58, 65, 72, 80 (15 points)
  - σ_c,true = 21: 10, 12.5, 15, 17, 19, **21**, 23, 25.5, 29, 34, 40, 48, 57, 68, 80 (15 points)
- Continuation: two chains per truth (truth → up, truth → down), each one SLURM task, one pinned thread,
  det_env. Start of each point = neighbour's θ* plus a secant predictor from the two previous points (zeroth
  order at the first step); if the predictor is inadmissible or outside the box, the neighbour θ* is used;
  if that is inadmissible at the new σ_c (φ_e ≥ 1), ln G_c is raised to φ_e = 0.98·φ_max (stated in the log).
  Laws with φ_e ≥ 1 are never run (guard in the evaluation wrapper).
- Two-branch check (F1.1.2): continuation follows one branch. A second branch shows up as a jump of
  α*(σ_c) or r*(σ_c) between neighbours (or a non-converged point). Where that happens, the jump interval is
  re-traced in the opposite direction (start from the far side's θ*), and both branches are reported. A full
  multi-start at every point is not planned (cost); so "single-valued" is claimed only in the sense "no
  jump seen along the continuation".
- Per member: one diagnostic tslid.fe run (no sensitivities, `s3_run_tpeel.py`, energy writer) on a copy of
  the truth deck whose damage cards are rewritten with `laws.AlphaLaw.abaqus_cards()` for θ* (the builder
  rejects φ_e > ½; the rewritten truth-law deck must equal the truth deck under the D41 (8) rule — V1 test).
  Gives ℓ_cz/H (opening profile, D14; simulation-only, G6), elements across ℓ_cz (h_coh 0.1), E4–E6 (D26
  front window).
- Records: r*(σ_c), α*, G_c*, φ_e, δ_f, ℓ_cz, elements across ℓ_cz, evaluations, cost, stop reason.
- [H1] (request): r*(σ_c) is a shallow valley; G_c* within 0.1 % of the truth along it; α* rises with σ_c,
  slope ≈ 13 per unit ln σ_c (D18 / S5c Fisher weak direction d ln σ_c/dα ≈ 0.07–0.11 → dα/d ln σ_c ≈ 9–14).
- **α box for F1 (user decision 2026-12-04, `docs/requests/decisions/2026-12-04-03_f1_F1.0.md`; D39 and B5 at
  merge): α ∈ [−10, 20]** (D37's [−5, 10] unchanged everywhere else). Reason: with slope ≈ 13 [H1], α* would have
  left [−5, 10] within the grid (e.g. `sw_s40` below σ_c ≈ 27, `as_s40_a7` above σ_c ≈ 50) and the box, a
  convention, would have set the family width. With [−10, 20], the same estimate puts the bound at σ_c ≈ 18
  (`sw_s40`, α = −10) and σ_c ≈ 109, beyond the grid (`as_s40_a7`, α = 20) [I, from the H1 slope, not a result]. Members still on a bound
  are labelled **box-limited**; members the mesh does not resolve (elements across ℓ_cz) are flagged
  **under-resolved**. Both reported per truth and τ, never hidden.
- F1.1 V1 addition (new α range): the production truths span α ∈ [−3, 7]; α ∈ [−10, 20] is new range. Before the
  profile, a unit test checks that the law tables used by tslid.fe at α ∈ {−10, 20} (σ_c extremes of the grid)
  satisfy E1 (exact G_c) and E3; a single-element tslid.fe check at α = −10 and 20 if a test for it exists.
- σ_c > 60 MPa lies above the B5 σ_c search bound; σ_c is not searched in F1 (it is the fixed profile
  coordinate, grid given by the approved request up to √(2KG_c)), so B5's σ_c bound does not apply.
- V2: one det_env rerun of one representative grid-point evaluation (bitwise J); differences stated against
  the D16 floor (4e-4 P_peak). No new derivatives (S5a sensitivities as verified; G7 FD not re-done).
- V3: G1, G2 (every iterate φ_e < 1, E1/E3 by construction, box), G3 (E4–E6 at every member via the
  diagnostic run), G4 (G_c* along the valley; post-peak), G5, G6, G7 (profile vs linear Fisher valley), G8.
- Cost estimate: 4 truths × 15 points × 3–5 evaluations × ≈ 0.45 h ≈ 80–135 core-h (I1a median
  1593 s per evaluation with 3 sensitivities; 2 here) + 60 diagnostic runs × ≈ 0.15 h ≈ 9 core-h +
  V1/V2 ≈ 1 core-h → **≈ 90–145 core-h**. Stop and report if > 250 (request); > 2× = Class B.
  Risk: points near φ_e → 1 and box-limited points can take many cutbacks / evaluations (I1a max 7231 s
  per evaluation); chains are resumable per point (48 h limit; resubmission unchanged, ≤ 2).

### F1.2 The family and its width per τ (post-processing; `scripts/inverse/f1_family.py`)
- F(τ) = {θ*(σ_c): r*(σ_c) ≤ τ, admissible}, τ ∈ {4e-4, 1e-3, 3e-3, 1e-2} (C6), τ a parameter of every
  table. Between grid points the family edge is located by linear interpolation of ln r* in ln σ_c, stated
  as such (grid resolution is reported as the edge uncertainty).
- Per truth × τ: σ_c, α, δ_f, φ_e ranges; the band of σ(δ) and W(δ)/G_c over the members; metrics (D38 §6)
  max_members max_δ |W − W_true|/G_c and max |σ_c − σ_c,true|/σ_c,true. Box-limited and under-resolved
  members flagged (never used to widen/narrow without saying so).
- Figure per truth (FIGURE_DESIGN: markers = truth, lines = admissible members, ≤ 3 τ panels) + W/G_c band.
- [H2] the W-band shrinks monotonically with τ and the σ_c range is much wider than the G_c range (from
  D38 §2) — tested by the tables.

### F1.3 Minimum added information (post-processing only, no runs)
- (a) σ_c within ±10 %, ±20 % of the truth; (b) δ_f within ±1, ±2, ±5 µm; (c) W(δ*) at δ* = δ_f,true/2
  within ±2 % of G_c. Shrunken ranges and metrics per truth × τ; ranking by W-band and peak-traction range
  at the realistic τ. Since τ_input (N1) does not exist yet, the ranking is given at every τ, with no τ
  named "realistic" by me (the user's choice; N1 supplies it).
- (d) statement of what F1.1 suggests for a second geometry (X2), labelled [I].
- [H3] (b) and (c) shrink the W-band more than (a), because they see the softening branch (D38 §4) —
  tested.

### F1.4 Checks
- G3/G4: energy check at the two ends of F(1e-3) per truth (covered by the per-member diagnostic runs).
- G5: no conclusion from differences below 4e-4; G6: ℓ_cz only as interpretation and resolvability flag;
  G8: H1–H3 reported either way.

### F1.5 Finer-mesh truth (D41) — **not now**: I1c's h_coh 0.05 truth does not exist; F1.0–F1.4 are merged
first and F1.5 runs later as its own checkpoint (request text).

## Files touched (ownership: WORKFLOW F1 row + request)
New: `src/tslid/inverse/family.py`, `src/tslid/inverse/truth_store.py`, `scripts/inverse/f1_*`,
`scripts/inverse/run_f1*.sh`, `tests/inverse/test_f1_*.py`, `data/abaqus_truth/**`, `results/inverse/F1_family/**`,
`docs/sessions/2026-12-04_code_f1.md`. Edited: `docs/DATA_POLICY.md` (F1.0 only); `src/tslid/laws.py` and
`src/tslid/inverse/gauss_newton.py` (only the D41 `phi_max` keyword). Not edited: `data.py`, `forward.py`,
`src/tslid/fe/**`, the deck builder. At merge only: INVERSE_LOG, DECISIONS (D39), STATUS.

## Assumptions used (ASSUMPTIONS.md IDs)
A1, A2, A3, A4 (K = 8500 fixed, assumed input), A5 (α family), A6, A7, A8; B3 (φ_e < 1, this study), B2 (φ_e ≤ ½
elsewhere, unchanged), B5 (search box for ln G_c; α box for F1 = [−10, 20] by the user's decision of 2026-12-04, to be
added to B5 at merge), B1 (truth G_c 0.4);
C1 (production settings), C2 (floor 4e-4), C3 (D29 bins, full window), C4 (D26 window for E4–E6), C6 (τ
levels), C7 (same-mesh truth; finer-mesh check = F1.5). No assumption outside the register is needed.
Added-information resolutions in F1.3 (±10/20 %, ±1/2/5 µm, ±2 % G_c) are stated in the approved request.
