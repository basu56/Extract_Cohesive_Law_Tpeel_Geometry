# Workflow for the inverse-phase extensions (I0, O1, N1, I1e)

Written by Claude Web, 2026-12-03. Decision: D32.

## Principle

The repository is the shared memory, not any one session. `CLAUDE.md`, `docs/STATUS.md`,
`docs/DECISIONS.md` and `docs/sessions/` are written so that a new session can start from them
(CONTEXT_PROTOCOL.md). A long session compacts its own context anyway; what survives is what is
written to the repository. So:

- Keep the **existing session (A)** on the job it is in the middle of: I1a, then I1b–I1d.
- Start a **new session for each new job**. It reads the protocol files and its request file,
  and nothing else is needed.
- Run **at most two sessions at a time**, each in its own git worktree and branch, with
  disjoint file ownership (below).

## Jobs, dependencies and order (revised 2026-12-03, D38)

Strategy: `docs/IDENTIFICATION_STRATEGY.md`. The identification target is the admissible family of
laws, not a point estimate.

| Job | Request file | Depends on | Touches (owns) | Status / parallel with |
|---|---|---|---|---|
| R0 | `R0_D32_RECORD.md` | — | docs | done (checkpoint/R0) |
| I0 | `I0_ENERGY_BALANCE_BASELINE.md` | R0 | `analysis/energy_balance.py`, `results/inverse/I0_*` | done (D33) |
| R1 | `R1_D38_STRATEGY.md` | — | docs only, on main | **next**, short session |
| I1a | `docs/inverse/I1_I2_INSTRUCTIONS.md` + D37 | — | `inverse/{data,forward,gauss_newton}.py` | running; merge after rerun |
| O1 (A) | `O1_NOTCH_TIP_J.md` Part A | R1 | new `analysis/notch_j.py`, `results/inverse/O1_notch_J/` | can start after R1, parallel with I1 |
| F1 | `F1_ADMISSIBLE_FAMILY.md` | I1a merged | new `inverse/family.py`, `results/inverse/F1_family/` | after I1a; parallel with O1, N1 |
| N1 | `N1_NUISANCE.md` | I1a merged | new `inverse/nuisance.py`, hook in `fe/sensitivity.py` | after I1a; supplies τ_input to F1 |
| O1 (B) | `O1_NOTCH_TIP_J.md` Part B | F1 | as O1 | after F1 |
| I1c | I1_I2_INSTRUCTIONS | I1a merged | `results/inverse/I1_parametric/` | with F1 |
| I1d | I1_I2_INSTRUCTIONS, reframed by D38 | F1 | same | after F1 |
| I1e | `I1E_ABAQUS_LOOP.md` | I1a final, I1c | new `inverse/abaqus_forward.py` | later |
| I1b | — | — | — | **paused** (D38) |
| I2 | to be rewritten after F1 (family in function space) | F1 | — | later |
| X2 | not written (second geometry) | F1 result | — | candidate (c), decided after F1 |
| `O1_GAUGE_OPENING.md` | superseded by D38 | — | — | do not execute |

Sequence: R1 → O1-A (now) ‖ I1a finishes → merge → F1 ‖ N1 ‖ I1c → O1-B, I1d → I1e, I2, X2 decision →
repository restructure alone.

## Two kinds of request (D43)

- **Maintenance requests (R-series, e.g. `R5_D43_MAINTENANCE.md`)** change infrastructure and
  records only (no physics, no production runs). They run directly on `main` in the main clone, not
  through `/run-task`. Queue kind `maint` (`docs/DISPATCH.md`).
- **Job requests** (I0, O1, F1, N1, …) run through `/run-task <request>` in the job's own worktree
  `../tslid-<job>` on branch `<job>`, under the D40 governance. Queue kinds `start` (first launch)
  and `decision` (resume after the user's decision on an approval request).

## Rules for parallel sessions

1. **Worktrees.** Start every job with `tools/sync/negishi_start.sh <job> <request>`, which pulls
   main and creates or reuses `../tslid-<job>` on branch `<job>`. Never two sessions in one
   directory; never run a job in the main clone (only maintenance requests run there).
2. **Ownership.** A session edits only the files its row lists. If it needs to change a file it
   does not own (for example `forward.py`), it stops and reports instead of editing.
3. **Shared files are written once, at merge.** `docs/STATUS.md`, `docs/INVERSE_LOG.md`,
   `docs/DECISIONS.md` and `CLAUDE.md` are not edited on job branches. During the job, the
   session writes its log entry in `results/inverse/<job>/README.md` and its session log in
   `docs/sessions/<date>_code_<job>.md` (unique names, no conflicts). At merge it copies the
   entry into `INVERSE_LOG.md`, appends its decision, updates STATUS, rebases on `main`, runs the
   test suite, and pushes.
4. **Decision numbers are reserved** to avoid collisions: D32 = R0; D33 = I0; D34 = O1;
   D35 = N1; D36 = I1e; D37 = I1a user decisions; D38 = R1 strategy; D39 = F1. New decisions take the next free number after checking `main`.
5. **Cluster.** Each job uses its own scratch root (`/scratch/negishi/basu56/tslid_runs/<job>/`)
   and SLURM job-name prefix (`i0_`, `o1_`, …). Timing runs (I1e and any cost numbers) request
   exclusive nodes and record node type, cores and threads.
6. **Stops.** Every job ends at a "stop for review". The user pushes, Claude Web reads the
   branch or `main`, and the next step is agreed before the session continues.
7. **Governance.** docs/GOVERNANCE.md (D40) overrides anything here that conflicts with it.

## Synchronization (GitHub is the source of truth)

```
Claude Web (writes requests) ──► local clone docs/requests/ ──push_requests.bat──► GitHub main
                                                                                    │
                                Negishi: negishi_start.sh pulls main, worktree ◄────┘
                                Claude Code /run-task → checkpoint commits on <job> branch
                                → merge to main + tag checkpoint/<job>-<date> ──► GitHub
                                large outputs → $TSLID_ARCHIVE + MANIFEST.tsv (DATA_POLICY.md)
Claude Web reads GitHub directly to review; user adds verified/<job> after review.
```

- Requests flow one way (local → main, only `docs/requests/**`); code and results flow the other
  way (Negishi → job branch → main). Neither side edits the other's paths, so they cannot conflict.
- Recovery: every merge has a `checkpoint/` tag; every reviewed result a `verified/` tag.
  `git checkout <tag>` restores it exactly; MANIFEST.tsv locates its archived outputs.
