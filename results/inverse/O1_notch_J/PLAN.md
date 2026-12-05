# O1 Part A — plan (notch-tip J–δ*, D34)

Request: `docs/requests/O1_NOTCH_TIP_J.md` (Part A only; stop for review after Part A).
Strategy: `docs/IDENTIFICATION_STRATEGY.md` (D38). Branch `o1`, worktree `/scratch/negishi/basu56/tslid-o1`.
Scratch root `/scratch/negishi/basu56/tslid_runs/o1/`, SLURM prefix `o1_`. Units mm–N–MPa, J in N/mm.

## Question

Along the bond line of the T-peel, Rice (1968) gives J = ∫₀^δ* σ dδ at the start of the cohesive layer
(x = a0 = 18 mm). Part A asks, from existing outputs (plus tslid.fe reruns only for missing fields):
1. Does J evaluated away from the tip equal the law's own ∫₀^δ* σ dδ at a0 (path independence)?
2. Is the non-measurable part R of J a law-independent multiple of P², so that J follows from P, θ1
   and one elastic calibration?
3. How mode-I dominated is the opening at a0?
4. Does δ* at the instant J first reaches G_c (within 0.5 %) recover δ_f?

## Derivation to be checked (not assumed)

Each adherend is a homogeneous hyperelastic body (SVK in tslid.fe), quasi-static, no body force, so the
Eshelby tensor Σ = w I − Hᵀ P (reference configuration, P = first Piola–Kirchhoff stress, H = ∇u) is
divergence-free and ∮ Σ N · e1 dS = 0 over each adherend. Faces with N1 = 0 and no traction (outer arm
faces, crack faces, groove floor) contribute nothing; the clamped face (u ≡ 0, N1 = 0) contributes
nothing. What remains, summed over both adherends, per unit width:
- loaded face of the upper leg (N = e2, rigid motion, so ∂u/∂X1 = (R(θ1) − I) e1 along it, total force
  (0, P) because RP1 u1 is free): −(P/W) sin θ1. θ1 < 0 in our runs (clockwise), so this is +|P sin θ1|/W;
- leg faces x = 0 and x = H (N1 = ∓1, traction-free): R_leg = ∫ w N1 dS;
- groove tapers x ∈ [14.7, 17] (N1 ≠ 0, traction-free): R_taper = ∫ w N1 dS;
- end face x = L: R_end = ∫ w dS (≈ 0 while the zone is far from L);
- bond faces x ∈ [a0, L]: the cohesive layer. If every bond point has loaded monotonically in δ_m, the
  layer has a work density Φ(δ_m) and this term is Φ(δ*(a0)) − Φ(δ(L)).
So J_boundary ≡ −(P/W) sin θ1 + R_leg + R_taper (+ R_end) = Φ(δ*(a0)) − Φ(δ(L)). The sign of the
P sin θ1 term is fixed by the run (θ1 < 0); the request wrote (P/W) sin θ1 with the opposite convention.

**Evaluation (numerical).** The R terms are evaluated two ways:
- Domain integrals (EDI) with q = q(X1) ramping across a vertical strip of both arms:
  J_A on strips in x ∈ [17, 18] (between the notch and a0, full arm thickness) = −P sin θ1/W + R_leg +
  R_taper; J_B on strips in the grooved arm x ∈ [7, 14] = −P sin θ1/W + R_leg. Hence R_taper = J_A − J_B,
  R_leg = J_B + P sin θ1/W. Several strips per region give the domain dependence (discretization floor).
- Direct face integrals of w N1 on the leg faces and tapers, with H evaluated on the element edges
  (including the incompatible modes). Independent check of the decomposition (that no other face
  contributes and the loaded face gives exactly P sin θ1/W).
Tip side: δ*(t) = (δ_n, δ_s) at the first cohesive quadrature point (COH2D4 nodal quadrature → exactly
x = a0), Φ(δ_m) in closed form from the law, plus the actual work ∫ t · dδ at that point (includes the
viscous overstress). The jump [[u]] of the two bond-face nodes at a0 (what side-face DIC would see) is
recorded next to the corotational cohesive separation; they differ at first order in shear (gap 0.4 mm
× layer rotation, TPEEL.md §3).

## Sub-steps

### A0 — `src/tslid/analysis/notch_j.py` + unit tests (no runs)
Functions: strip q-field and EDI J for a `BulkModel` state; boundary-edge detection and face integral of
w N1 on selected edges; Φ(δ) of the α law; tip separations and jump at a0; helpers for R/P².
Tests (`tests/analysis/test_notch_j.py`):
- cantilever under pure end moment (known answer, linear and SVK at small load): J through a strip =
  M²/(2E′I) per arm, independent of strip position;
- straight specimen: two strips with no N1 ≠ 0 face between them give the same J (R = 0), for an
  end-shear cantilever where M varies along x;
- face integral of w N1 = EDI on a body with an inclined traction-free face (consistency of the two
  evaluations);
- Φ(δ_f) = G_c and Φ′ = σ for the α law (closed form vs quadrature).
[H] all pass to discretization accuracy (≤ 1 % on the meshes used; the cantilever exact to the element
bending error).
Gates: G8 (labels); G2 (Φ integrates to G_c to 1e-4).

### A1 — driver, one law, elastic calibration deck
`scripts/inverse/o1_run.py`: tslid.fe with the D24 production configuration exactly as S4a
(`s3_run_tpeel.py` defaults: monolithic, SVK, corotational, energy Newton, element assembly, condense,
pardiso_sym, rtol 1e-6, diverge-after 4), plus per increment: P, δ, θ1, J on all strips, face integrals,
tip separations/jump/traction/work at a0, Φ(δ(L)). Full q stored per increment on scratch (≈ 1 GB per
run) so other strips can be evaluated without rerunning. The `TPeelWriter` outputs (response, energies)
are written as in S4a.
Runs: `sw_s40` (as_s40_a0 duplicate) and the I0 elastic calibration deck a0 = 18
(`tslid_runs/i0/cal/i0_cal_a018.inp`, elastic interface K0 8500, NLGEOM, δ 0 → 1.6 mm on a fixed
schedule of 64 levels; θ1 reaches −0.11 rad there, covering the cracked records' −0.033). Calibration
variable: θ1. [H] At fixed leg orientation the leg/taper strains are linear in P, and rigid rotation
leaves w unchanged, so R = c(θ1) P² with the θ1-dependence from the vertical load turning relative to the
rotating leg (NLGEOM).
Checks:
- rerun P(δ) equals S4a `sw_s40_default` to ≤ 1e-9 P_peak (same code, same settings) [H];
- G3: E4/E5 from the writer pass as in S4a;
- strip-to-strip spread of J_A and of J_B (EDI floor) [H] ≤ 0.2 % of G_c;
- face-integral R_leg vs EDI R_leg [H] agree within the corner-singularity error, ≤ 5 % of R_leg;
- G4: J_A plateau = G_c [H] within 0.5 % (the J integral is exact under NLGEOM, unlike the linear
  Irwin–Kies estimate of I0, which carried a +0.5 % NLGEOM factor).
Cost: 2 runs × ~10 min × 4 threads.

### A2 — 21 laws (SLURM array) and the four items
Runs: the 21 unique laws of S4a (`sw_s21…s58`, `as_s21_*`, `as_s40_*` with α ≠ 0; the two α = 0
duplicates are not rerun). `scripts/inverse/o1_run.sh` array 0–20.
Analysis `scripts/inverse/o1_analyze.py` → `results/inverse/O1_notch_J/`:
1. Path independence: J_A − Φ(δ*(a0)) (and − Φ(δ(L))) over the whole record, normalised by G_c; max
   and in the D26 window. [H] within 1 % of G_c everywhere (request); larger deviations expected only
   where the zone reaches x = L (end of record), which is reported, not cut.
2. R/P² along each record (R = J_A + P sin θ1/W), against θ1 and P, for all laws and the elastic
   deck. [H] law-independent to first order: the leg/taper region is loaded only by P (u1 free at RP1)
   and the deformed geometry (θ1), so R/P² = c(θ1) with c from the elastic deck. Reported: c, its
   spread across laws, the J error of J_meas = −P sin θ1/W + c P² against Φ(δ*).
   Floors: solver 0.08 % on P²-quantities (D16, as I0 same-ℓ); EDI strip spread from A1.
3. Mode mixity at a0: max |δ_s/δ_n| before and after the peak (cohesive separation and jump).
   [H] mode I dominates (|δ_s/δ_n| ≲ 0.1): arms are symmetric, the asymmetry (free vs clamped leg
   rotation) acts ≥ 12 mm away. Not derived; tested.
4. δ*(J ≥ 0.995 G_c) vs δ_f, and vs the law's own W⁻¹(0.995 G_c). [H] equals the law's
   W⁻¹(0.995 G_c) within the J error; it is below δ_f by the law's tail (α-dependent, largest for
   α = 7).
Figure: J against δ* for three laws (σ_c 21 α −3, σ_c 40 α 0, σ_c 40 α 7 [proposed]), the law's
∫σdδ as the line, J_A markers (also J_meas). Values of δ_c (15–59 µm) and δ_f stated next to it.
Cost: 21 runs × ~10 min × 4 threads ≈ 15 CPU-h.

### A3 — ABAQUS truths: measurable quantities only (existing ODBs, no new ABAQUS runs)
`scripts/inverse/o1_odb_extract.py` (abaqus python, dependency-free): RP1 UR3 (history output), cohesive
E and S of the first COH2D4 element (field output every frame), nodal U of the a0 node pair. Compare
θ1, δ*(a0) and P sin θ1 with the tslid.fe reruns. [H] agree to the S4a level (≤ 1e-3 relative).
Needs `abaqus python` on a compute node (licence: none expected for ODB reading; if a token is needed,
it is one short job). If it cannot run, reported as not done; Part A does not depend on it.

## Gates (PHYSICS_GATES)
G1 (δ_f derived from the law, K assumed), G2 (Φ of every law integrates to G_c), G3 (reruns' E4/E5),
G4 (J plateau = G_c is the propagation criterion itself), G5 (solver floor 0.08 % on P², EDI strip
floor measured in A1; anything below is "below floor"), G6 (measurable: P, θ1, δ*; simulation-only: J_A,
J_B, R terms, Φ(δ*) with the known law, the elastic-calibration c — model-based calibration, labelled),
G8 (labels). G7 not applicable (no new sensitivities).

## Files (ownership per WORKFLOW.md, O1 row)
New: `src/tslid/analysis/notch_j.py`, `tests/analysis/test_notch_j.py`, `scripts/inverse/o1_run.py`,
`scripts/inverse/o1_run.sh`, `scripts/inverse/o1_analyze.py`, `scripts/inverse/o1_odb_extract.py`,
`results/inverse/O1_notch_J/*`, `docs/sessions/2026-12-03_code_o1.md`.
At merge only: `docs/INVERSE_LOG.md`, `docs/DECISIONS.md` (D34), `docs/STATUS.md`.
No edits to `src/tslid/fe/*` (the driver imports them; the `record` hook of `incremental.run` is used).

## Cost
≈ 23 tslid.fe runs × ~10 min × 4 threads ≈ 16 CPU-h, ~23 GB scratch (full states). One short abaqus-python
job. The request sets no budget; this is within the S4a scale.

## Addendum 2026-12-05 — after decision 2026-12-04-06 (Option A + C), written before any new computation

Scope: A3 and the Class A reporting items of option A, plus option C. No new FE runs, no new J calibration
route (B not approved). The c0 statistic stays a labelled post-hoc diagnostic; the masks P > 0.2 P_peak and
tip_dn > 0.1 δ0 stay as disclosed diagnostic masks. Assumptions used: A7 (mixity check on the cohesive
separation, per the decision), M1 (to be stated with its caveat). No assumption outside the register.

### A3 — ABAQUS comparison (existing `$R/abq/*_abq.csv`, 21 laws)
tslid record interpolated linearly in time onto the ABAQUS frames (both are the same displacement ramp),
inside the D26 window (δ ≤ δ at the tslid window end). Quantities: θ1 (ABAQUS UR3 and the face-node rotation
th_face), cohesive δ_n at a0 (ABAQUS LE22 at ip1, the a0 node of the first COH2D4 element under nodal
integration, against tip_dn), δ_s (LE12 ip1 vs tip_ds, reported against max δ_n because δ_s ≈ 0), jump
jx, jy, PsW = −(P/W) sin θ1, P. Metric: max |Δ| / max |value| in the window.
[H] agreement ≤ 1e-3 relative (the plan's A3 [H], unchanged). Also reported: whether ABAQUS LE22 is the
separation or ln(1 + δ) (they differ by ≈ δ/2 ≈ 0.8 % at δ = 0.016); identified from the data, reported.

### Direct tests (V1)
- `tip_state`: one cohesive segment with the 0.4 mm gap (corotational frame), top nodes given a rigid rotation φ
  plus a separation (δ_s, δ_n) in the rotated frame. Expected exactly: dn, ds = δ_n, δ_s; jump = R(φ)(G + (δ_s, δ_n)) − G.
  Tolerance 1e-12 mm.
- New `layer_decompose` (inverse of the above, used in C): recovers (δ_s, δ_n) from (jump, φ, g). Tolerance 1e-12 mm.
- New `face_flux` (∫ Σ_1J N_J dS on boundary edges, edge-evaluated H incl. incompatible modes):
  (a) pure-moment cantilever: flux through the loaded end x = L equals −M²/(2E′I) within 2 % (edge evaluation,
  as the taper test);
  (b) load-face term: coarse T-peel elastic deck (test fixture, NLGEOM), two load levels: flux through the loaded
  leg face (C_TOP slave edges, N = e2) equals −(P/W) sin θ1 within 2 %; the slave nodes move rigidly with θ1 to
  1e-12.
- Test log saved to `results/inverse/O1_notch_J/test_log.txt` (full `tests/` suite at the branch head).

### C — decomposition of the nodal jump at a0 (existing q states, 21 laws, D26 window)
Exact relation of the corotational COH2D4 kinematics (TPEEL.md §3), gap G = (0, g), g = 0.4 mm, layer rotation φ:
  δ_s = jx cos φ + (g + jy) sin φ,   δ_n = −jx sin φ + (g + jy) cos φ − g;   small φ: δ_s ≈ jx + g φ, δ_n ≈ jy − jx φ.
So (i) kinematic part of jx = −(g + jy) sin φ (+ the rotation of δ), (ii) remainder = δ_s computed with a given φ.
φ estimates:
- φ_seg: rotation of the cohesive element's mid-surface (first segment). (ii)_seg ≡ δ_s by construction:
  a consistency check only, [H] equal to 1e-12 mm.
- φ_face: mean of the rotations of the two bond-face lines (nodes at a0 and the next bond node, top and bottom).
- φ_ad (primary, what DIC sees as adherend rotation): mean over the top and bottom adherend of the polar
  rotation angle of F = I + H at the a0 bond-face node, H evaluated at that corner in each adherend element that
  contains the node and lies over the bond (x ≥ a0).
Metrics (same window and mask as item 3: tip_dn > 0.1 δ0, pre/post peak): max |(ii)_s / (ii)_n|, max
|(ii)_s − δ_s| / δ_n, median kinematic fraction g φ / (−jx).
"Small" (decision trigger), fixed now: max |(ii)_s / (ii)_n| ≤ 0.1 with φ_ad, before and after the peak (the
plan's item-3 threshold). [H] the jump's tangential part is the layer rotation: (ii) small with φ_ad and φ_face.
If not small with φ_ad → APPROVAL_REQUEST (decision C).
Production check of the load-face term (diagnostic): face_flux on the C_TOP edges vs PsW on the elastic deck and
on sw_s40 (every 10th row), reported.
Runs: one SLURM job (`o1_jumpdecomp`, 21 laws + elastic deck, reads `*_q.bin`; ≈ 21 × 2 min setup), then the
analysis job (`o1_analyze.py --abq`). No FE runs.
Files: `src/tslid/analysis/notch_j.py`, `tests/analysis/test_notch_j.py`, `scripts/inverse/o1_jump_decomp.py`,
`scripts/inverse/o1_jump_decomp.sh`, `scripts/inverse/o1_analyze.py`, `results/inverse/O1_notch_J/*`.
