# F1 — The admissible family of fracture constitutive laws and the minimum added information (D39)

Written by Claude Web, 2026-12-03. Strategy: `docs/IDENTIFICATION_STRATEGY.md` (D38) — read it first.
Branch `f1`. Start after I1a is merged (uses the D37 optimizer read-only). Read: CLAUDE.md, STATUS,
D9, D10, D16, D29, D33, D37, D38, the I0 and I1a entries of INVERSE_LOG, PHYSICS_GATES.
New code only: `src/tslid/inverse/family.py`, `src/tslid/inverse/truth_store.py`, `scripts/inverse/f1_*`,
`results/inverse/F1_family/`; new folder `data/abaqus_truth/`; `docs/DATA_POLICY.md` (F1.0 only).
Do not edit `data.py` or `forward.py`. **Permitted by D41:** add an optional keyword `phi_max` to the E2
admissibility check in `src/tslid/laws.py` and in `src/tslid/inverse/gauss_newton.py`, default ½ so
every existing caller behaves exactly as before (V1: tests unchanged, one production forward run and
one I1a inversion iterate bit-identical); only F1 passes `phi_max = 1` (D38). Any other change to
those files: stop and report.

## Question

Given G_c and K, which traction–separation laws of the α family reproduce a load–displacement record
within a physically meaningful tolerance, how far apart are those laws **as laws**, and which single
piece of independent physical information shrinks that set the most?

This is not a point estimate and not a statistical study. The output is a set of laws and its width.

## Definitions

- **Data.** ABAQUS production records (D29 bins, full window) of four truths:
  `sw_s40` (ℓ_cz/H 0.43), `as_s21_am3` (0.77), `sw_s21` (1.00), `as_s40_a7` (1.17).
- **Model.** tslid.fe production settings (D16, D24), K = 8500 MPa/mm (assumed input, D32/D38).
- **Misfit measure.** RMS of the binned load residual divided by P_peak of the data, r(θ).
- **Tolerance τ** (D38 §5): τ ∈ {4e-4 (D16 solver floor), 1e-3, 3e-3, 1e-2}. Each level is a stated
  model-accuracy assumption, not a noise statistic. N1 will later supply the input-uncertainty level;
  keep τ a parameter of every table so that value can be inserted without rerunning.
- **Admissibility.** Physical limit φ_e = σ_c²/(2KG_c) < 1 (a softening branch exists), plus
  σ ≥ 0, monotone damage (E1, E3). D38 replaces D10's φ_e ≤ ½ for this study only. Laws with
  φ_e ≥ 1 are never run.
- **Numerical resolvability.** For every family member report the number of cohesive elements across
  ℓ_cz (h_coh = 0.1 mm; simulation-only, used only to flag members whose response may be
  under-resolved, cf. the I1 J-scan). Under-resolved members are flagged, not dropped, and never
  used to widen or narrow the family without saying so.

## Steps

### F1.0 Preserve the ABAQUS truth records in the repository (user decision, 2026-12-03)

The truth records are the data of every inversion (I1, F1, N1, O1) and of I0, and they come from a
different solver. Today they exist only on Negishi scratch, which RCAC purges. Depot is not used
(user decision); the records go to GitHub instead.

1. Export every production ABAQUS truth (the 23 records of `phase1a_sigc_sweep` and
   `phase1b_alpha_sweep`, plus any other truth the inverse studies read) to `data/abaqus_truth/<job>/`:
   - `history.csv`: one row per increment — time, u (RP1 U2), P (RP1 RF2), RP1 U1 and UR3, ALLSE,
     ALLDMD, ALLVD, ALLCD, ALLWK, and the normal and tangential opening of the cohesive element at the
     notch tip a0 (needed by O1). Full precision as stored in the ODB extraction; no smoothing, no
     binning.
   - `meta.json`: law parameters (σ_c, G_c, α, K), deck generator commit and options, ABAQUS version,
     SLURM job ID, run directory, d_end (D26 window), P_peak, δ_peak, the sha256 of the ODB, and the
     extraction script and commit.
   - Size check: the whole folder must stay within DATA_POLICY (≤ 5 MB per file, ≤ 50 MB in total).
     Report the size. If it does not fit, stop and report; do not drop columns silently.
2. `src/tslid/inverse/truth_store.py`: a loader returning the same dict as `data.abaqus_record`.
   Test: for every record, loader output = `abaqus_record` from scratch, bitwise for u and P, and the
   D29 binned vector identical.
3. F1 reads its data through `truth_store`, never from scratch. (I1, I0 and O1 keep their own
   loaders; switching them is a later clean-up, not part of F1.)
4. `data/abaqus_truth/README.md`: provenance, column definitions and units (mm–N–MPa), and how to
   regenerate a record (deck builder command, ABAQUS job, extractor).
5. `docs/DATA_POLICY.md`: storage tier 2 becomes optional. "Depot (`$TSLID_ARCHIVE`) is optional
   (user decision 2026-12-03). Inputs that results depend on and that are not cheaply regenerable
   (the ABAQUS truth records) are committed to `data/`; large outputs stay on scratch, are listed in
   MANIFEST.tsv and are regenerated from committed code and decks if lost; anything the paper needs
   that is too large for git goes to Zenodo at publication."
6. Commit as its own checkpoint (`f1/F1.0: ABAQUS truth records in data/abaqus_truth; truth_store;
   DATA_POLICY Depot optional`) before F1.1, with the physics-reviewer checking that the stored
   records reproduce the I1a truth Jacobian inputs (same binned data) and that no record was altered.

### F1.1 Profile of the family

For each truth, on a grid of fixed σ_c values from 10 MPa to the admissibility limit √(2KG_c)
(about 15 points, denser near the truth; state the grid):
1. Minimize r over (ln G_c, α) with σ_c fixed, using the D37 Levenberg–Marquardt with exact
   sensitivities. Warm-start each grid point from its neighbour (continuation along the valley).
   Record r*(σ_c), α*(σ_c), G_c*(σ_c), φ_e, δ_f, ℓ_cz, elements across ℓ_cz, evaluations, cost.
2. If the profile is not single-valued (two separated α minima at one σ_c), report both branches.
3. [H] r*(σ_c) is a shallow valley: G_c* stays within 0.1 % of the truth along it, and α* rises with
   σ_c (D18 trade-off, slope ≈ 13 per unit ln σ_c).

### F1.2 The family and its width, per τ

The family F(τ) = {θ*(σ_c) : r*(σ_c) ≤ τ, admissible}. For each truth and each τ report:
- the σ_c, α, δ_f and φ_e ranges;
- the **band of laws** σ(δ) and W(δ)/G_c (W = ∫₀^δ σ dδ′) of all members;
- the success metrics (D38 §6): max over members of max_δ |W − W_true|/G_c, and of
  |σ_c − σ_c,true|/σ_c,true.

### F1.3 Minimum added information (post-processing only, no new runs)

Add one scalar at a time to F(τ) and report the shrunken ranges and metrics:
- (a) **Strength bound** from an independent test: σ_c known within ±10 % and ±20 % of the truth.
- (b) **Final separation** δ_f known within ±1, ±2, ±5 µm (stated resolution assumptions; O1
  establishes whether δ_f is measurable at the notch tip and how well).
- (c) **One J–δ* point**: W(δ*) known at δ* = δ_f,true/2 within ±2 % of G_c.
- (d) Not in this request: a second geometry (X2). State what F1.1 suggests about it.

Rank (a)–(c) by how much each shrinks the W-band and the peak-traction range at the realistic τ.

### F1.5 Finer-mesh truth check (D41; after I1c exists)

Identification results reported in the paper must hold against a finer-mesh truth (D41, CLAUDE.md
rule 4). When I1c's ABAQUS truth of `sw_s40` at h_coh = 0.05 mm exists, add it to
`data/abaqus_truth/` (F1.0 format) and repeat F1.1–F1.2 for it. Report the change of the family
(σ_c, α, δ_f ranges and the W-band) against the same-mesh result at each τ. A change above the
floor is a finding, reported, not adjusted. If I1c is not available when F1.1–F1.4 finish, merge
F1.0–F1.4 and run F1.5 later as a separate checkpoint.

### F1.4 Checks

- G3/G4: one forward energy check (E4–E6) at the two ends of F(1e-3) for each truth.
- G5: no conclusion drawn from differences below τ = 4e-4.
- G6: ℓ_cz appears only as an interpretation column and in the resolvability flag.
- G8: [H] above tested and reported either way.

## Deliverables and stop

- `family.py` (profile, family extraction, band and metrics; unit tests on an analytic misfit),
  `scripts/inverse/f1_profile.py`, `f1_family.py`, `run_f1.sh`.
- `results/inverse/F1_family/README.md`: log entry, tables per truth × τ, and one figure per truth:
  the band of admissible laws σ(δ) with the truth law as markers (FIGURE_DESIGN rules: markers =
  truth, lines = admissible members, one panel per τ shown, at most 3 panels), plus the W(δ)/G_c band.
- Cost estimate before submission (≈ 15 points × 3–5 evaluations × ~0.45 h × 4 truths ≈ 80–140
  core-hours); stop and report if it exceeds 250.
- Session log. At merge: INVERSE_LOG, D39 (include the F1.0 data decision: truth records in git,
  Depot optional), STATUS, tag checkpoint/f1-<date>.

**Stop for review.**
