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

## Jobs, dependencies and order

| Job | Request file | Depends on | Touches (owns) | May run in parallel with |
|---|---|---|---|---|
| R0 | `R0_D32_RECORD.md` | — | DECISIONS, CLAUDE.md, RESEARCH_PLAN §4a, I1_I2_INSTRUCTIONS (header note) | nothing: docs-only commit to `main`, done first |
| I1a → I1b–d | `docs/inverse/I1_I2_INSTRUCTIONS.md` | R0 | `src/tslid/inverse/{data,forward,gauss_newton}.py`, `scripts/inverse/i1*`, `results/inverse/I1_parametric/` | I0 |
| I0 | `I0_ENERGY_BALANCE_BASELINE.md` | R0 | new `src/tslid/analysis/energy_balance.py`, `scripts/inverse/i0_*`, `results/inverse/I0_energy_balance/`, new elastic decks under `results/inverse/I0_energy_balance/decks/` | I1a, I1b–d |
| O1 | `O1_GAUGE_OPENING.md` | I1a reviewed | `src/tslid/fe/{observation,tpeel,tpeel_output}.py`, `src/tslid/build_tpeel_inp.py`, `src/tslid/extract_tpeel_odb.py`, new `src/tslid/inverse/observables.py` | I1b–d (does not edit `data.py`, `forward.py`, `gauss_newton.py`) |
| N1 | `N1_NUISANCE.md` | I1a reviewed; O1 merged (gauge location is a nuisance) | new `src/tslid/inverse/nuisance.py`, parameter hook in `src/tslid/fe/sensitivity.py`, `scripts/inverse/n1_*`, `results/inverse/N1_nuisance/` | I1e build |
| I1e | `I1E_ABAQUS_LOOP.md` | I1a final (stopping rule fixed); I1c fine-mesh truth exists | new `src/tslid/inverse/abaqus_forward.py`, `scripts/inverse/i1e_*`, `results/inverse/I1e_abaqus_loop/` | N1 (but the timed runs must not share nodes with other jobs) |

Suggested sequence:

1. **Now:** R0 on `main` (session A at its next pause, or a short new session).
   Then A continues I1a; **B** starts I0 on branch `i0-energy-balance`.
2. **After the I1a review:** A continues I1b–d; **C** starts O1 on `o1-gauge-opening`.
3. **After O1 merges:** **D** starts N1 on `n1-nuisance`; the I1e driver can be built and
   tested on a coarse deck at the same time (session E, `i1e-abaqus-loop`).
4. **After I1c:** I1e timed runs, with nothing else on those nodes.
5. **After all of the above:** the repository restructure (plan §6), alone, on its own branch.

## Rules for parallel sessions

1. **Worktrees.** Start every job with `tools/sync/negishi_start.sh <job> <request>`, which pulls
   main and creates or reuses `../tslid-<job>` on branch `<job>`. Never two sessions in one
   directory; never work in the main clone.
2. **Ownership.** A session edits only the files its row lists. If it needs to change a file it
   does not own (for example `forward.py`), it stops and reports instead of editing.
3. **Shared files are written once, at merge.** `docs/STATUS.md`, `docs/INVERSE_LOG.md`,
   `docs/DECISIONS.md` and `CLAUDE.md` are not edited on job branches. During the job, the
   session writes its log entry in `results/inverse/<job>/README.md` and its session log in
   `docs/sessions/<date>_code_<job>.md` (unique names, no conflicts). At merge it copies the
   entry into `INVERSE_LOG.md`, appends its decision, updates STATUS, rebases on `main`, runs the
   test suite, and pushes.
4. **Decision numbers are reserved now** to avoid collisions: D32 = R0; D33 = I0; D34 = O1;
   D35 = N1; D36 = I1e. Session A keeps using its own numbering only if it reaches D37+ after
   checking `main`.
5. **Cluster.** Each job uses its own scratch root (`/scratch/negishi/basu56/tslid_runs/<job>/`)
   and SLURM job-name prefix (`i0_`, `o1_`, …). Timing runs (I1e and any cost numbers) request
   exclusive nodes and record node type, cores and threads.
6. **Stops.** Every job ends at a "stop for review". The user pushes, Claude Web reads the
   branch or `main`, and the next step is agreed before the session continues.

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
