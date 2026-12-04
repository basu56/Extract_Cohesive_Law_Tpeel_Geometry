# physics-reviewer report — I1a round1 (verbatim)

VERDICT: FLAG

The headline numbers check out: the bias gate, the recovered θ̂ and the E4–E6 values all reproduce from the raw outputs. The flag is for three things. Bounds were changed without the user's approval. The README says the G_c box "did not act on any result", and the logs contradict that. And the E2 projection and the classification of the failed starts are justified in the README with statements the logs do not support. All files were only read. My scripts are in /tmp/claude-2203024/s/779267231478/scratchpad/.

**Per gate**
- **G1 — FLAG.**
  - The G_c box [0.1, 0.8] goes beyond D9's agreed [0.1, 0.4] (docs/DECISIONS.md D9). Changing bounds needs a user-approved decision (PHYSICS_GATES §2), and it is only "proposed D37".
  - The README says G_c "never reached either bound… did not act on any result". The logs show the opposite. 396 of 1182 iterates have G_c > 0.4. Three of the 8 Latin-hypercube starts begin outside D9: s4 at 0.551, s6 at 0.740, s7 at 0.447. Six of the 8 best θ̂ have G_c > 0.4, e.g. as_s40_a7 prepeak 0.400284 and sw_s21 prepeak 0.400020. With D9's box these θ̂ would sit on the bound, so the measured bias and the gate depend on the box choice.
  - The σ_c lower bound is a constant 10 MPa, not D12's G_c-dependent bound (10.5 / 16.6 / 21.0 MPa at G_c = 0.1 / 0.25 / 0.4). Starts s2 (10.0 MPa at G_c 0.138), s4 and s6 lie below it. The README does not mention this.
  - K is handled correctly as an assumed input.
- **G2 — FLAG.**
  - φ_e ≤ 0.5 does hold on all logged iterates.
  - But E2 is enforced by projecting onto the cap (src/tslid/inverse/gauss_newton.py `Bounds.project`: lowers σ_c, and can raise G_c). That is neither "rejected" (G2) nor "step back" (the request).
  - The starting points are also projected before the first evaluation, which the README does not report. s0 and s3 move slightly. s1 moves from σ_c 57.98 to 39.23 MPa; its raw φ_e was 1.09.
  - The projection is counted, so it is not silent. It is still a formulation choice for the user.
  - It is implicated in the failures: in the s1/s3 starts, 11–16 of 29 trial steps had a predicted reduction ≤ 0 after projection, and were accepted whenever J fell.
- **G3 — PASS.** All 8 θ̂ runs completed. My E4/E5 recomputation matches the CSV (see below).
- **G4 — PASS, but the README's mechanism needs correcting.**
  - The as_s40_a7 pre-peak post-peak offset is G_c-driven. The linear prediction S_full·Δθ gives +3.71 / 2.71 / 2.22e-4 P_peak on δ ∈ (0.3,0.6] / (0.6,0.9] / (0.9,1.27]. Measured: +3.69 / 2.71 / 2.24e-4. The σ_c and α parts are ≤ 3e-5.
  - The README's "√G_c scaling" is not the actual dependence. From the Jacobian, dlnP/dlnG_c ≈ 0.77 on the steady branch, and the offset decays with δ.
  - The 5.7e-4 maximum is above the 4e-4 floor, not "at the floor" as the README says.
- **G5 — PASS.** Apart from that floor wording, residuals and solver mismatch are correctly labelled as below the floor.
- **G6 — PASS.** Only binned P(δ) enters the misfit; ℓ_cz is labelled simulation-only.
- **G7 — PASS for the bias gate.** Not reported: at the bound-stalled points the Gauss–Newton model and the actual J disagree. Details under (c).
- **G8 — FLAG.**
  - (i) "Optimizer (globalization) property, not a property of the data" [I], and "J decreases monotonically to the budget limit", are not supported. sw_s21 full s3 had a last relative ΔJ of 2.3e-7, and as_s40_a7 full s3 1.4e-4.
  - (ii) The request says "30 iterations". The code stops after 30 forward evaluations, rejected ones included, and also re-evaluates near-identical trials. In as_s40_a7 prepeak s1, k = 8–11 give the same θ to ~1e-5 and the same J of 482030. The README calls this "the request's 30-evaluation budget".
  - (iii) The request requires an INVERSE_LOG entry at this stop. docs/INVERSE_LOG.md still says I1a "not started".
  - (iv) The CI result is given as "see the checkpoint commit message", and no such commit exists.

**Recomputed numbers**
1. **Bias, from the truth NPZ and best-start JSON:**
   - as_s40_a7 prepeak (s5): measured Δθ = (1.577e-4, 7.106e-4, 0.2652), predicted (1.536e-4, 6.719e-4, 0.2258). Relative errors 0.026 / 0.058 / 0.174. Matches i1a_bias.csv.
   - sw_s40 full (s2): relative error of ln σ_c 0.042. Matches.
   - The CRB sd values match too (e.g. α 16.97 for as_s40_a7 prepeak).
2. **Energy and post-peak load:**
   - E4 / E5 for as_s40_a7 prepeak: 2.05e-5 / 6.68e-5. CSV: 2.047e-5 / 6.678e-5. Matches.
   - sw_s40 full: 2.49e-5 / 7.30e-5. Matches.
   - Post-peak maximum for as_s40_a7 prepeak against ABAQUS: 5.74e-4 at δ = 0.270. Matches.
   - Steady-branch mean: +3.7 to +2.2e-4, against the README's "+2.3 to +4.0e-4". Roughly consistent.

**Your three questions**
- **(a) G_c box.** This is a D9 bound change without the user's approval. "Left open by the request" is not accurate: the request says "Bounds follow D9". It did act on results: it sets the starts, and it lets 6 of 8 θ̂ lie above 0.4.
- **(b) E2 projection.** It is counted, so it is not "silent" in the strict sense. But it is a third option, neither reject nor step back, so the user has to decide on it. It is a likely cause of the 20 failed starts, and the README does not report that link.
- **(c) "Not minima".** The evidence leaves this undetermined. At the three bound-stalled points:
  - the final damping μ is 7e5 – 3e7;
  - trial steps of size 1e-5 – 1e-3 give gain ratios ρ from −27 to −4900;
  - near-identical θ give J differing by ~2000 on 4.75e5;
  - cutbacks vary between 28 and 44 at near-identical θ (vs about 7 at the best minimum).

  So J there is non-smooth, likely from the adaptive schedule near φ_e = 0.5 and α = −5. The xtol stops are artefacts of the damping, not proofs of anything, and "optimizer, not data" has not been shown.

**What must be investigated (not how to make it pass)**
- The user's decision on the G_c and σ_c bounds (D9/D12). Which I1a results depend on the box: θ̂ above 0.4, the starts, and the bias gate.
- Whether the E2 handling (projection, including of the starting points) is acceptable, and how much of the 22/64 non-convergence it causes.
- The J non-smoothness and the model-vs-J mismatch at the stalled corner points. Is it schedule or cutback noise, or a snap-back? Treat it as a §3 contradiction and list it under "Unexpected results". The optional projected-gradient check the README mentions would settle whether these are stationary points.
- Restate the "not contradicted [H]", "not a property of the data" and "J still falling" claims to match the per-start logs, with the "30 iterations" interpretation stated.
- Write the INVERSE_LOG entry and give an actual CI result.

Files:
- /scratch/negishi/basu56/tslid-i1/results/inverse/I1_parametric/README.md
- /scratch/negishi/basu56/tslid-i1/src/tslid/inverse/gauss_newton.py
- /scratch/negishi/basu56/tslid-i1/scripts/inverse/i1a_invert.py
- /scratch/negishi/basu56/tslid-i1/results/inverse/I1_parametric/i1a_logs/as_s40_a7_prepeak_s1.json and sw_s21_prepeak_s1.json (stall evidence)
- /scratch/negishi/basu56/tslid-i1/docs/INVERSE_LOG.md
