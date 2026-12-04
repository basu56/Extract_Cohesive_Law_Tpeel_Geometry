# ABAQUS truth records (F1.0, D39)

The production ABAQUS T-peel runs that every inverse study reads as data (I0, I1a, F1; later N1, O1). They come
from a different solver (ABAQUS/Standard) than the inversion model (tslid.fe). Before F1.0 they existed only on
Negishi scratch, which RCAC purges; Depot is not used (user decision 2026-12-03, `docs/DATA_POLICY.md`).

Loader: `src/tslid/inverse/truth_store.py` — `record(job)` returns the same dict as
`tslid.inverse.data.abaqus_record(<rundir>/<job>)`; `history(job)` gives every column; `meta(job)` the metadata.
Test: `tests/inverse/test_f1_truth_store.py` (u and P bitwise equal to the scratch records, d_end / δ_peak / P_peak
equal, D29 binned vectors identical).

## Records (23)

| Sweep (run directory) | Records | Law (G_c = 0.4 N/mm, K = 8500 MPa/mm) | Deck builder commit | SLURM |
|---|---|---|---|---|
| `phase1a_sigc_sweep` (D15) | `sw_s21 … sw_s58` (9) | α = 0, σ_c ∈ {21, 25, 30, 35, 40, 45, 50, 55, 58} MPa | `3cd52f3` | 45831057 |
| `phase1b_alpha_sweep` (D17) | `as_s{40,21}_a{m3,m1p5,0,1p5,3,5,7}` (14) | σ_c ∈ {40, 21}, α ∈ {−3, −1.5, 0, 1.5, 3, 5, 7} | `229c96f` | 45840508 |

`sw_s40` and `as_s40_a0` (and `sw_s21`, `as_s21_a0`) are the same law, run twice (results identical, S4a; the ODB
files differ, their checksums are recorded). ABAQUS/Standard 2026, Negishi, production settings D16 (h_coh 0.1 mm,
viscosity 1e-4, n_inc 800, Δ = 1.6 mm), elastic adherends with NLGEOM (A2), same mesh as the tslid.fe model.

## Files

`<job>/history.csv` — one row per ABAQUS increment (field output frequency 1, one frame per increment). Units
mm–N–MPa; energies N·mm; rotation rad; time = step time (s, the deck's `*Static` time scale, Δ = 1.6 mm at 96 s).

| Column | Meaning |
|---|---|
| `time` | step time |
| `u` | load-point displacement RP1 U2 − RP2 U2 (RP2 clamped ⇒ = RP1 U2), mm. **Exact text of `<job>_response.csv`** (`src/tslid/extract_tpeel_odb.py`, `%.8g`), i.e. the numbers I0 and I1a used |
| `P` | load RP1 RF2, N (same source and format as `u`) |
| `u_odb`, `P_odb` | the same two quantities re-extracted from the ODB at float32 precision (`%.9g`); differ from `u`, `P` only by the 8-digit rounding |
| `U1_rp1` | RP1 U1, mm (free). RP1 = node 2000001 (`*Nset, nset=RP1` in every deck, at x = load_line_x = 3.162 mm; checked in `sw_s40.inp` and `as_s40_a7.inp`, same builder numbering for all 23) |
| `UR3_rp1` | RP1 UR3, rad (free) |
| `ALLSE`, `ALLDMD`, `ALLVD`, `ALLCD`, `ALLWK` | whole-model strain energy, damage dissipation, viscous dissipation, cohesive viscous-regularization energy, external work (ABAQUS history output at the frame time), N·mm |
| `U1_top_tip`, `U2_top_tip`, `U1_bot_tip`, `U2_bot_tip` | displacements of the upper / lower bond-face node at x = a0 = 18 mm (notch tip), mm |
| `dn_tip`, `dt_tip` | opening across the bond line at x = a0: `dn = U2_top − U2_bot` (normal), `dt = U1_top − U1_bot` (tangential), **global** components. This is the separation of the first cohesive element at its notch-tip quadrature point (COH2D4 uses nodal quadrature, S2); it is not rotated into the element's deformed frame. The rotation of that element is not stored and not quantified here (no claim on its size); a consumer that needs the local normal/tangential separation must form it from the node displacements of the element |

No smoothing, no binning. The D29 bins are applied by the consumer (`tslid.inverse.data.observed`).

**Respect `d_end` (`meta.json`).** The records run to Δ = 1.6 mm, past the end of the D26 window. After `d_end`
the σ_c front reaches the end of the ligament and the remaining bond collapses [I, mechanism not checked]; the cohesive viscous-regularization
energy then rises to up to 14.7 % of the damage dissipation (max ALLCD / ALLDMD over frames with ALLDMD > 1 % of
its final value: 1.9e-4 – 0.147 after `d_end` across the 23 records, 0.065 for `sw_s40` — the 6.5 % quoted in F1.0
review round 1 is that record only; inside the window ≤ 1.42e-4 for every record. `scripts/inverse/f1_truth_checks.py`,
SLURM 47085217; per-record table in `results/inverse/F1_family/README.md`).
Frames with u > `d_end` are not a valid test of a constitutive law (energy gate G3); every consumer of `history.csv`
must cut at `d_end`, as `data.observed` does for the full window.

`<job>/meta.json` — `law` and `params` (the deck JSON written by the builder: every builder option), `geometry`,
`builder` (script, commit, deck sha256, deck header), `abaqus_version`, `slurm_job`, `rundir`, `odb` and
`odb_sha256`, `d_end` (end of the D26 / compare_ld window: first frame at which the σ_c front passes L − 15 mm,
computed from the bond-face opening profile on scratch), `P_peak`, `delta_peak`, `extraction` (scripts, commits,
sha256 of the response csv and of the extractor), `notch_tip` (x, node labels, definition), `checks`
(re-extraction vs `u`, `P`).

## Regenerating a record

1. Deck: `python3 src/tslid/build_tpeel_inp.py --outdir . --law alpha --Gc 0.4 --delta 1.6 --viscosity 1e-4
   --n-inc 800 --job <job> --sigc <σ_c> --alpha <α>` at the builder commit in `meta.json` (all other options are
   the defaults recorded in `params`; D41 (8): decks are equivalent if byte-identical after removing `**` lines).
   The sweep scripts are `scripts/phase1/run_sigc_sweep.sh` and `run_alpha_sweep.sh`.
2. ABAQUS: `scripts/slurm/run_abaqus_dir.sh <dir> '<job>' 1` (`module load intel/19.1.3.304 abaqus/2026`), about
   40 min per run on one core.
3. Extraction: `abaqus python src/tslid/extract_tpeel_odb.py <job>.odb` (→ `<job>_response.csv`, `_profiles.npz`),
   then `abaqus python scripts/inverse/f1_extract_truth_odb.py <job>.odb <dir>` and
   `python scripts/inverse/f1_export_truth.py <dir> --extract-commit <c> --extract-job <id>` (SLURM wrappers
   `scripts/inverse/run_f1_extract.sh`, `run_f1_export.sh`). The records here: extraction SLURM 47068645 at repo
   528aa68 (`tslid_runs/f1/extract2/`); the extractor is unchanged between 528aa68 and the export commit (checked by
   the exporter; recorded in `meta.json` → `extraction.other_columns`). An earlier attempt, 47068603
   (`tslid_runs/f1/extract/`), failed on the first six `sw_*` records (float32 in JSON; truncated JSON files) and
   is not used.
