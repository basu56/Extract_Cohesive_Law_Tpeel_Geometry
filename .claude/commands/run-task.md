---
description: Execute one request file end to end, with physics gates, independent review and checkpoint commits, until its stop point.
argument-hint: <path to request file, e.g. docs/requests/I0_ENERGY_BALANCE_BASELINE.md>
---

Execute the request in $ARGUMENTS.

## 1. Orient (no edits yet)
- `git pull`. Read CLAUDE.md, docs/STATUS.md, the newest 1–3 docs/sessions logs,
  docs/DECISIONS.md, docs/PHYSICS_GATES.md, docs/requests/WORKFLOW.md, and $ARGUMENTS
  with every file it says to read.
- Check the request's dependencies in WORKFLOW.md are met. If not, stop and say which.
- Work in the job's worktree and branch (`tools/sync/negishi_start.sh` creates them; if you were
  started another way, create them as WORKFLOW.md specifies). Never work in the main clone.
- Write `results/inverse/<job>/PLAN.md`: the question, the sub-steps, for each sub-step the
  physical expectation (labelled [H]) and the gates that apply, the runs and their estimated
  cost, and the files you will touch (must match WORKFLOW ownership). Commit it
  (`<job>: plan`) and push the branch.

## 2. For each sub-step: implement → test → run → check → review → commit
1. Implement. Unit tests first where the request asks for them.
2. Run the tests (`uv run pytest` on the affected tests, then the CI set). Fix code defects.
   A failing *physics* test (energy, admissibility, FD agreement) is not a code defect until
   shown to be one: apply PHYSICS_GATES §3.
3. Run the computations. Heavy work via `sbatch` with the job's prefix and scratch root.
   Poll with `squeue`/`sacct` at sensible intervals; while waiting, do only work that does not
   depend on the result. If a wait would exceed the session's practical length, write the
   resume instructions to the README, commit, push, and stop with "WAITING ON SLURM <ids>".
4. Check the outputs against every applicable gate in PHYSICS_GATES.md, and against the [H] in
   PLAN.md. Record results with labels in the results README (log-entry template).
5. Debugging rule: you may fix bugs in code you wrote, I/O, scripts and numerics *settings that
   the request leaves open* (stating why). You may not change the physical formulation,
   production settings, data, windows, bounds or tolerances (PHYSICS_GATES §2).
6. Invoke the `physics-reviewer` subagent with $ARGUMENTS and the README. If FLAG: investigate
   per PHYSICS_GATES §3, record the outcome, and re-review. At most two review rounds; a
   remaining FLAG is a STOP condition.
7. Checkpoint commit on the branch and push:
   `<job>/<substep>: <what> — gates <list> pass; review PASS` (or `… FLAG: <reason>`),
   with run IDs and result paths in the body. Commit code, tests, scripts, small results and
   READMEs within docs/DATA_POLICY.md limits; archive large outputs with
   `tools/sync/archive_outputs.sh <job> <dirs>` and commit the updated MANIFEST.tsv.

## 3. At the request's stop point
- Write the session log `docs/sessions/<date>_code_<job>.md`.
- Merge per WORKFLOW.md §Rules 3: rebase on main, copy the log entry into INVERSE_LOG.md,
  append the reserved decision, update STATUS.md, run the full test suite, push.
  Only if every sub-step ended with review PASS; otherwise push the branch and do not merge.
- After the merge, tag the merge commit `checkpoint/<job>-<YYYYMMDD>` (annotated, message = the
  one-line outcome) and push the tag. The tag `verified/<job>` is added only after the user's
  scientific review, and only when the user asks.
- Final message: what was done, the results with labels, gate and review outcomes, unexpected
  results, open items, commit hashes. Then stop. **Do not start the next request**: the stop
  points are scientific reviews by the user.

## 4. Never
- Proceed past a STOP condition. Start another request. Merge a branch with an open FLAG.
- Force-push, rewrite history, or edit files owned by another job.

## 5. STOP conditions (commit, push the branch, report, stop)
- A gate fails and PHYSICS_GATES §3 does not explain it.
- The reviewer still flags after two rounds.
- The task appears to require a change listed in PHYSICS_GATES §2.
- A result contradicts the request's premise (e.g. G_c does not set the plateau).
- A dependency or file owned by another job must change.
- Cost estimate exceeds the request's budget by more than 2×.
