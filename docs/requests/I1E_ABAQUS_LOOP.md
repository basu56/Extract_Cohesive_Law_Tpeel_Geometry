# I1e — The same inversion with ABAQUS as the forward solver, timed (D36)

Written by Claude Web, 2026-12-03. Branch `i1e-abaqus-loop`. The driver can be built and tested
on a coarse deck as soon as I1a's optimizer is final; the timed runs start after I1c (fine-mesh
truth) exists. Read first: CLAUDE.md, STATUS, D13, D16, D24, D29, D31, D32, I1a and I1c entries in
INVERSE_LOG, the S5a FD-step study, `scripts/inverse/i1a_invert.py`.

## Why

The paper's computational claim is about the inverse loop, not a single forward run. Today the
evidence is per-run (forward 532–541 s vs ABAQUS 2292 s) and a projected FD cost. I1e measures
the end-to-end cost of the conventional route, an ABAQUS-based inversion with finite-difference
derivatives, on the same data, with the same optimizer and stopping rule, so that the two loops
differ only in how the forward response and its derivatives are obtained.

## Design (what must be identical between the two loops)

| Item | Both loops |
|---|---|
| Data | I1c fine-mesh ABAQUS truth (h_coh 0.05) for `sw_s40`, binned by D29; noise-free; optionally one noisy realization from I1b with the same seed |
| Parameters, bounds, admissibility | θ = (ln σ_c, ln G_c, α); D9 bounds; D10 checks |
| Optimizer | `gauss_newton.levenberg_marquardt`, same damping rule, step caps, active set |
| Stopping rule | the I1a rule, unchanged |
| Starts | the I1a multi-start seeds (all 8 if the budget allows, else the 2 that took the most and the fewest iterations in I1a; state the choice) |
| Window | full and pre-peak |
| Hardware | same Negishi node type; same core count for ABAQUS (`cpus=`) and tslid (threads); exclusive nodes |

Both loops are run in this job on the I1c data. Do not reuse I1a timings, which were on
different data.

## The ABAQUS loop

1. `src/tslid/inverse/abaqus_forward.py`: an `evaluate(θ)` with the same signature as the tslid
   `Forward.evaluate`. It writes the deck for θ (copies, never edits templates), submits it, waits,
   extracts P(u), bins it, and returns ȳ.
2. Jacobian by finite differences: forward differences (1 + 3 runs per iteration) as the
   baseline; central differences (1 + 6) as a variant on one start. Step size from the S5a FD
   study; report the Jacobian error against the tslid exact Jacobian at θ0.
3. The perturbed runs of one iteration are submitted as one SLURM array (parallel). Report the
   concurrency actually achieved (licence tokens may limit it).

## What to record

Per iteration and in total, for both loops:
- number of forward solves (and sensitivity solves for tslid);
- CPU time and wall time of the solves, **excluding** queue waiting; queue waiting recorded
  separately;
- iterations to the stopping rule, final J, final θ̂ and its error against the truth.

Report the comparison three ways, because they answer different questions:
1. **Total CPU-hours** (machine cost).
2. **Wall time with the parallelism each loop actually used** (time to answer).
3. **Wall time at equal parallelism** (ABAQUS array concurrency = 1, i.e. sequential), as a
   bound.

Then a **projection, labelled as such**, for n parameters (n = 3 measured; n = 8, 16 for the I2
piecewise laws), using the measured unit costs: ABAQUS FD (1 + n or 1 + 2n runs per iteration)
against tslid direct (cost growing with n, from S5a) and adjoint (gradient cost independent of
n, S5b). State which quantities are measured and which are extrapolated.

## Budget and rules

Expected order: 10–20 iterations × 4 ABAQUS runs × ~40 min ≈ 25–55 CPU-hours per start for
forward FD. Estimate before submitting and report if it exceeds 200 CPU-hours. No change to
production settings (D16, D24, D25). Units mm–N–MPa; labels; failed or stalled iterations
reported.

## Deliverables and stop

`abaqus_forward.py`, `scripts/inverse/i1e_*`, `results/inverse/I1e_abaqus_loop/README.md`
with the log entry, the cost table (three views + projection) and one figure (J against
cumulative CPU time for both loops; FIGURE_DESIGN.md rules). Session log. At merge: INVERSE_LOG,
D36, STATUS.

**Stop for review.**
