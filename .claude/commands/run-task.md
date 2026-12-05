---
description: Execute one approved request end to end under the D40 governance (decision classes, V1/V2/V3 verification, approval requests, checkpoints), until its stop point.
argument-hint: <path to an approved request in docs/requests/, e.g. docs/requests/F1_ADMISSIBLE_FAMILY.md>
---

Execute the approved request in $ARGUMENTS under `docs/GOVERNANCE.md` (D40). The user holds all
scientific authority. You automate implementation and computation; you never decide science.

## 0. Preconditions
- $ARGUMENTS must be in `docs/requests/` (approved). A file in `docs/requests/proposed/` or marked
  SUPERSEDED is not approved: stop and say so.
- `git pull`. Read CLAUDE.md, docs/STATUS.md (including "Pending approvals"), the newest 1–3
  docs/sessions logs, docs/DECISIONS.md, docs/GOVERNANCE.md, docs/PHYSICS_GATES.md,
  docs/ASSUMPTIONS.md, docs/IDENTIFICATION_STRATEGY.md, docs/requests/WORKFLOW.md, and $ARGUMENTS
  with everything it says to read.
- If a pending approval for this job exists and is unanswered in DECISIONS, stop: report it.
- If started by the dispatcher with a decision file, read it from origin/main, record the
  decision exactly as it says, then continue. (D42)
- Dependencies in WORKFLOW must be met. Work only in the job's worktree and branch
  (`tools/sync/negishi_start.sh`), never in the main clone.

## 0b. Shell command forms (D44; headless sessions run in dontAsk, refusals are silent)
- One simple command per Bash call; absolute paths instead of `cd … &&`; no command substitution
  (`$(…)`, backticks), no shell variables (`R=…; ls $R`), no `until`/`for` loops.
- Python: `uv run --locked --extra fe python <absolute path to script>` and
  `uv run --locked --extra fe pytest …` (a `timeout N` prefix is fine). Not allowed (tested R6):
  `.venv/bin/python` (relative or absolute), environment-variable prefixes (`PYTHONPATH=… python3`,
  `UV_CACHE_DIR=… uv …`) and `env …`. Plain `python3` is the system 3.6.8: stdlib-only scripts only.
- Write scripts and files with the Write tool, not shell redirection (`cat > f`, `> /tmp/…` are
  refused). Never use /tmp: put ad-hoc scripts under the job's scratch root in `tslid_runs/`.
- A refused command is not a missing capability: retry once in a simpler form from this list and
  report the refusal verbatim; never conclude "Python/Bash is blocked" from one refusal.

## 1. Plan
Write `results/inverse/<job>/PLAN.md`: the question; the sub-steps; per sub-step the physical
expectation [H], the V1/V2/V3 evidence you will produce, the runs and their cost estimate; the files
you will touch (must match WORKFLOW ownership); every assumption used, each with its ID in
ASSUMPTIONS.md. If the task needs an assumption not in the register: that is Class B → §5.
Commit (`<job>: plan`) and push the branch.

## 2. Each sub-step: implement → V1 → run → V2 → V3 → review → checkpoint
1. **Implement** (Class A). Tests first where the request asks for them.
2. **V1 Software.** Unit tests for new code; the CI set; if any `src/tslid/fe` file changed, one
   production forward run bit-identical to its reference. Failure → debug (Class A), max 3 attempts on
   the same failure, then STOP (§5).
3. **Run.** Heavy work via `sbatch` with the job's prefix and scratch root. Infrastructure failures
   (node failure, preemption, timeout with a resumable state) may be resubmitted unchanged, max 2 per
   job array. Never resubmit with changed physics, settings or data. Long waits: write resume notes,
   commit, push, stop with "WAITING ON SLURM <ids>". (D42) Also write
   `results/<…>/<job>/WAITING.json` = `{"job": "<job>", "request": "<path>", "slurm": [<ids>]}`,
   commit, push, stop. On resuming, delete WAITING.json in the first commit.
4. **V2 Numerical.** Differences stated against the D16 floor; one deterministic rerun (det_env) of
   one representative case, bitwise or within a stated tolerance; new derivatives against central FD.
   Failure → debug numerics within the request's open settings (Class A, reason stated), max 3
   attempts; never by changing physics settings → otherwise STOP.
5. **V3 Physics.** Every applicable gate in PHYSICS_GATES; every [H] of the plan tested and reported
   with its outcome. Any failure or unexplained above-floor result → contradiction protocol
   (PHYSICS_GATES §3) → it is Class B → STOP. Do not debug physics.
6. **Review.** Invoke `physics-reviewer`. Save its full report verbatim to
   `results/inverse/<job>/reviews/<substep>_round<n>.md`. FLAG on V1/V2 matters → fix and re-review
   (max 2 rounds). FLAG on a V3 or Class B matter → STOP.
7. **Checkpoint.** Commit and push the branch: `<job>/<substep>: <what> — V1 <p/f> V2 <p/f>
   V3 <p/f>; review <PASS|FLAG>`, run IDs and result paths in the body. Commit within DATA_POLICY;
   list large outputs in MANIFEST.tsv.

A reviewer PASS means "no violation found". It never makes an interpretation [D]; only tested
evidence does, and physical acceptance is the user's (`verified/` tag).

## 3. Merge (only if every sub-step has V1, V2, V3 pass and review PASS)
Rebase on main; copy the log entry to INVERSE_LOG; append the job's decision to DECISIONS; update
STATUS and, if the user approved any assumption change, ASSUMPTIONS.md; full test suite; push main
(fast-forward only); tag `checkpoint/<job>-<YYYYMMDD>`; push the tag. Never tag `verified/`.

## 4. After the merge
You may draft the next task from the WORKFLOW sequence into `docs/requests/proposed/<NAME>.md`
(question, steps, dependencies, cost, assumptions with IDs, decisions it would need). Never execute
it. Report it and stop.

## 5. STOP = Class B (GOVERNANCE §2) or a limit
Write `results/inverse/<job>/APPROVAL_REQUEST.md` from `docs/templates/APPROVAL_REQUEST.md`; add one
line under "Pending approvals" in STATUS (on the branch); commit; push the branch; report; stop.
If the job is abandoned, tag its last commit `failed/<job>-<YYYYMMDD>` and push the tag; never delete
the branch; never merge it.

## 6. Never
Proceed past a STOP; start another request; execute a proposed request; merge with an open FLAG or a
pending approval; force-push or rewrite history; edit another job's files; change ASSUMPTIONS.md,
PHYSICS_GATES.md, GOVERNANCE.md or a request file without the user's recorded decision; edit
QUEUE.tsv or decisions/ (D42).
