# Approval request — o1 / Part A (A0–A2; A3 not done) — 2026-12-04

**Class B item(s):**
- §2.6 + decision 2026-12-04-04 (D41 item 3): the notch-tip mixity is small for the cohesive separation
  (≤ 1.2e-3) but **not small for the jump** of the bond-face nodes, i.e. what side-face DIC would see
  (0.31 before the peak). Which definition governs the A7 check, and does M1 hold for the tangential part?
- §2.6: plan [H] "R = c(θ1) P² from one elastic calibration" is **refuted above the floor**. J_meas is off by
  1.8–2.2 % G_c against a 0.08 % floor. R/P² also depends on the law near the peak.
- §2.3: a statistic added after seeing the preliminary result (the constant-c0 calibration, `Jconst_max_win`).
  It is reported next to the planned c(θ1), not instead of it. The follow-up calibrations would also be new.
- §2.4 (minor): two data masks that are not in PLAN.md: P > 0.2 P_peak for R/P² and R/J, and
  tip_dn > 0.1 δ0 for the mixity ratio. The reviewer checked that neither changes a result.

**Branch / last commit:** o1 @ 25fc7cd (+ this commit)   **Pending since:** 2026-12-04

## What happened
- **Runs [D].** All 21 S4a laws were rerun with notch-tip J outputs: SLURM 47085091_0–20, plus the sw_s40 rerun
  47085090. All completed with `failed=False`.
- **Analysis [D].** SLURM 47088280 wrote `o1_summary.csv`, `o1_calibration.csv`, `o1_J_delta.png` and `records/`.
- **Review.** The physics-reviewer FLAGged V1, V2 and V3 (`reviews/A0-A2_round1.md`). It recomputed the key
  numbers from the raw CSVs, and they match.
- **Item 1, path independence [D].** It holds inside the D26 window to 0.03–0.26 % G_c, within the request's 1 %.
  The residual grows with σ_c and is above the 0.08 % floor, which is unexplained [I]. Outside the window, in the
  end-of-ligament collapse, the residual reaches 53–100 % G_c.
- **Item 2 and item 3 [D].** They trigger this request (see the evidence below).
- **A3 not done.** The ABAQUS comparison is not implemented, although the 21 `$R/abq/*_abq.csv` files exist.
- **Python blocked.** In this session I could not run Python (tool permission), so I made no fixes and no
  further analysis.

## Evidence
| Item | Value | Floor / gate | File |
|---|---|---|---|
| 1 path independence, D26 window | max \|J_A − (Φ(δ*) − Φ(L))\| = 3.1e-4 … 2.6e-3 G_c (sw_s58 largest) | [H] ≤ 1 %; floor 0.08 % | o1_summary.csv `item1_max_win` |
| 1 full record | 0.53 … 1.00 G_c, after the window end | reported, not used (decision 2026-12-04-04) | `item1_max_full` |
| 2 R/P² cracked ÷ elastic c(θ1) | 1.000 … 1.082 (all laws) | [H] = 1 | `c_ratio_*` |
| 2 J_meas = −(P/W)sinθ1 + c(θ1)P², error | 1.8 … 2.2 % G_c (max just after the peak) | floor 0.08 % | `Jmeas_max_win` |
| 2 R/P² spread across laws at matched θ1 (reviewer) | ≤ 0.002 % in propagation; 0.86 % at θ1 −0.008, 3.4 % at −0.012 (peak transient) | floor 0.08 % | review §2 |
| 2 load-face term alone | error up to 29–42 % G_c | — | `PsW_only_max_win` |
| 3 cohesive \|δ_s/δ_n\| at a0 | ≤ 1.2e-3 before and after the peak | [H] ≲ 0.1 | `mix_pre/post` |
| 3 nodal jump \|Δu_x/Δu_y\| at a0 | 0.31 before the peak, 0.08–0.21 after it | [H] ≲ 0.1 | `jump_mix_pre/post` |
| 4 δ*(J_A = 0.995 G_c)/δ_f vs W⁻¹(0.995 G_c)/δ_f | agree within 0.004 (0.014 for as_s40_am3); 0.69 … 0.96 of δ_f | — | `dstar995_bnd`, `W995` |
| 4 same with measurable J_meas | 0.52 … 0.95 of δ_f (as much as 0.17 δ_f below) | — | `dstar995_meas` |
| G3 E6 | as_s21_a7 −0.0212 (tolerance 0.02), identical to S4a | known since S4a | `E6` |
| G4 plateau J_A/G_c | mean 0.99992–0.99999; min 0.9937 (sw_s58), 0.9943 (sw_s55) | [H] within 0.5 % | `plateau_*` |
| V2 deterministic rerun sw_s40 | ΔP ≈ 6e-12 P_peak (47085090 vs 47085091_4) | bitwise / 1e-9 | reviewer |
| V2 S4a reproduction | ≤ 5e-12 P_peak in the window; 3 runs take different increment paths after it (ΔP up to 0.16 P_peak in the collapse) | [H] ≤ 1e-9 on the full record: fails | `s4a_*` |

## Physics reading
- **[D] The J identity holds.** Inside the window, J from the boundary equals the law's own Φ(δ*), and the
  J–δ* curve traces W(δ) (figure). In the simulation, the notch-tip route reproduces the law.
- **[D] The measurable J is not yet available.** The non-measurable remainder R (groove tapers, legs) is about
  −0.46 … −0.05 J. It is not a single elastic function of θ1:
  - in propagation, the cracked specimen sits up to 8 % off the elastic calibration;
  - near the peak, R/P² depends on the law, by up to 3.4 %.
- **[I] Why R/P² differs.** At equal θ1, a cracked arm and an elastic-interface arm are deformed differently
  between the leg and the taper. θ1 alone does not fix the state of the leg and taper region.
- **[I] Consequence for the shape.** A ~2 % G_c error in J cannot be ignored, because it lies in the region that
  carries the shape information. It moves δ*(0.995 G_c) by up to 0.17 δ_f.
- **[I] Mixity.** The cohesive element sees mode I, so the A7 mixed-mode rule is not exercised. The raw jump
  between the adherend surfaces has a large tangential part. Most likely this is the layer's rigid rotation
  times the 0.4 mm gap, but that is untested. If so, DIC must remove it, which bears on M1: side-face
  opening ≈ mid-plane opening.

## Options
| Option | What it changes (physics, assumptions, scope) | Cost | What I will do next |
|---|---|---|---|
| A | Accept Part A as the result:<br>- J identity [D];<br>- J from P and θ1 with one elastic calibration fails at ~2 % G_c [D].<br>Define the mixity check on the cohesive separation, and record the jump's tangential part as an M1 caveat.<br>Then let me finish the Class A items:<br>- A3 ABAQUS comparison;<br>- test log;<br>- direct tests of `tip_state` and the load-face term;<br>- figure labels and δ_c/δ_f;<br>- README with every [H] outcome, including the two masks;<br>- re-review. | ~1 session, one short analysis job, no new FE runs | finish A3 and the reporting, re-review, then stop at the Part A checkpoint for your acceptance |
| B | Same as A, plus approve one new calibration route for J_meas (your choice of one):<br>(i) a calibration from cracked elastic decks over several a0 (I0 decks a0 = 18–66, existing);<br>(ii) R/P² as a function of (θ1, P) or of a second measurable, e.g. the leg rotation;<br>(iii) the constant c0, already computed: error 0.5–2.9 % G_c. | (i) post-processing of existing decks plus J outputs, ~0.5 CPU-h; (ii) analysis only | as A, plus the approved calibration, reported next to the planned one |
| C | Treat the jump's tangential part as a physics question now: decompose the jump into layer rotation × gap and a true slip, and test it. | analysis only, from existing records | add to A3 and report; it may change M1 |
| Stop the job | — | — | tag failed/o1-20261204, no merge |

## Agent recommendation (a recommendation, not a decision)
I recommend A combined with C:
- Item 1 answers the request's main question in the simulation.
- The jump decomposition (C) is cheap and decides whether the 0.31 is kinematic, i.e. layer rotation, or real
  mixity. Without it, M1 cannot be stated honestly.

Keep B for a separate decision. Choosing a new calibration after seeing a 2 % miss is exactly the step that must
not be tuned to agreement (PHYSICS_GATES §2). Its design should come from you, with the transient
law-dependence (3.4 % near the peak) in view.

## Decision (filled by the user, then recorded as D<n>)

Source: `docs/requests/decisions/2026-12-04-06_o1_partA.md` (origin/main). Decided by the user on 2026-12-04
(relayed by Claude Web on the user's explicit instruction). To be recorded at merge under D34 as items.
Verbatim:

**Decision: Option A + C. Option B is not approved now** (a separate design request will be written; do not
add any new J calibration route in this job).

A. Part A is accepted as the result:
   - [D] the J identity holds inside the D26 window (J from the boundary = Φ(δ*) to 0.03–0.26 % G_c); the
     residual above the 0.08 % floor stays an open [H], reported, not adjusted;
   - [D] J from P and θ1 with one elastic calibration misses by 1.8–2.2 % G_c, with law dependence of R/P²
     up to 3.4 % near the peak; reported as a finding.
   - Mixity check (D41 item 3, ASSUMPTIONS A7) is defined on the **cohesive separation** at a0
     (|δ_s/δ_n| ≤ 1.2e-3: mode-I dominated, A7 not exercised).
   - The constant-c0 calibration (`Jconst_max_win`) is reported only as a labelled post-hoc diagnostic, not
     as a measurement route. The two data masks (P > 0.2 P_peak; tip_dn > 0.1 δ0) are accepted as
     disclosed diagnostic masks, with the reviewer's check that they change no result stated in the README.
   - Then the Class A items of the request: A3 ABAQUS comparison (the 21 `$R/abq/*_abq.csv`), test log,
     direct tests of `tip_state` and the load-face term, figure labels and δ_c/δ_f, README with every [H]
     outcome, re-review.
C. Decompose the nodal jump [[u]] at a0 (what side-face DIC would see) into (i) the kinematic part from the
   rotation of the 0.4 mm layer (gap × layer rotation, computed from the adherend face motions) and (ii) the
   remaining true tangential separation; compare (ii) with the cohesive δ_s. Analysis only, existing records.
   - If (ii) is small (mode I confirmed), state M1 with the caveat that a DIC opening measure must remove
     the layer rotation, and give the formula.
   - If (ii) is not small, write an APPROVAL_REQUEST (it would change M1 and possibly A7).
Before starting: check that Python runs in this session (e.g. `uv run --locked --extra fe python -c "print(1)"`
as a single command, no `cd … &&` chain). If it is still refused, add a dated status note to the README,
commit, push and stop (R6 fixes the permissions); do not work around it.
Stop at the Part A stop point (merge only if every sub-step passes V1–V3 and review).

Python check 2026-12-05: `uv run --locked --extra fe python -c "print(1)"` → `1` (runs).
