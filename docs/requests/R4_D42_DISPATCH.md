# R4 — Automated dispatch: no more copying between the Claude app and the Negishi terminal (D42)

Written by Claude Web, 2026-12-04, at the user's request. Maintenance request: execute directly on
`main` in the main clone (not /run-task). Tooling and docs only; no physics, no runs.

## The loop after R4

1. The user talks to Claude Web only. Claude Web writes approved requests, queue entries
   (`docs/requests/QUEUE.tsv`) and decision files (`docs/requests/decisions/`) into the user's local
   clone; a Windows scheduled task pushes `docs/requests/**` to GitHub every 5 minutes.
2. On Negishi, `tools/sync/dispatcher.sh` polls GitHub main every 5 minutes, starts new queue entries
   as headless agents (`claude -p`) in their worktrees, and resumes jobs whose SLURM jobs have finished.
3. Agents push checkpoints and approval requests to GitHub; Claude Web reads GitHub and brings every
   approval request to the user. Governance (D40) is unchanged: every scientific decision is the
   user's; the dispatcher only executes what is in the queue.

## Steps

1. Install `docs/requests/dispatch/dispatcher.sh` → `tools/sync/dispatcher.sh` (chmod +x). Review it;
   fix only defects (report each), not its behaviour.
2. **Headless permissions.** A headless agent cannot answer permission prompts. Configure
   `.claude/settings.json` (project) so that `/run-task` work runs without prompts but within limits:
   - allow: git (except force-push and history rewriting), uv, python, pytest, sbatch, squeue, sacct,
     ls/cat/grep/find/head/tail/wc/mkdir/cp/mv within the repository, worktrees and
     `/scratch/negishi/basu56/tslid_runs/`, file edits inside the worktree;
   - deny: `git push --force*`, `git push -f*`, `git reset --hard`, `git rebase` on main, `git tag -d`,
     `git push --delete`, `rm -rf` outside `/tmp` and the job's scratch root, `scancel` of jobs the
     agent did not submit, any edit of `docs/requests/QUEUE.tsv`, `docs/requests/decisions/`,
     `docs/GOVERNANCE.md`, `docs/PHYSICS_GATES.md`, `docs/ASSUMPTIONS.md` (the last three only via a
     recorded user decision).
   Use the syntax documented by `claude --help` and the Claude Code settings documentation; determine
   the flags for `claude -p` that use these settings, and set them as the default of
   `TSLID_CLAUDE_FLAGS` in the dispatcher. Do not use any flag that skips all permission checks.
3. **Test headless execution** in a throwaway worktree (`git worktree add /tmp/r4test -b r4test
   origin/main`): run `claude -p` with a harmless prompt that reads a file, runs `squeue -u basu56`,
   writes a file, commits locally (no push). Confirm it completes with no prompt and that a denied
   action (e.g. editing QUEUE.tsv) is refused. Remove the worktree and branch afterwards (local only).
4. **`.claude/commands/run-task.md`** (D42 additions, nothing else):
   - §2.3 long waits: write `results/<…>/<job>/WAITING.json` = `{"job": "<job>", "request": "<path>",
     "slurm": [<ids>]}`, commit, push, stop. On resuming, delete WAITING.json in the first commit.
   - §0: "If started by the dispatcher with a decision file, read it from origin/main, record the
     decision exactly as it says, then continue."
   - §6 Never: add "edit QUEUE.tsv or decisions/".
5. **`docs/GOVERNANCE.md` §6**: add "Execution is dispatched from `docs/requests/QUEUE.tsv` (D42).
   Only the user's machine writes the queue and decision files; agents never do."
6. **`docs/DISPATCH.md`**: how the loop works; how to start and stop the dispatcher; where logs are
   (`~/.tslid_dispatch/`); how to see what is running; what to do after a cluster outage.
   Check whether `scrontab` is available on Negishi (`scrontab -l`); if it is, document a scrontab
   entry that runs `dispatcher.sh --once` every 5 minutes as the preferred mode; otherwise document
   running it in tmux on one login node.
7. **Dry run**: `tools/sync/dispatcher.sh --once --dry-run`; report its output (the queue is empty
   except comments, so it should start nothing).
8. Append D42 to DECISIONS:
   "D42: Automated dispatch. Requests, queue entries and decision files are written from the user's
   machine only and pushed automatically; dispatcher.sh on Negishi starts and resumes headless agents
   from the queue and from WAITING.json; headless permissions in .claude/settings.json (allow list,
   destructive actions denied); governance D40 unchanged. Status: agreed."
9. Commit, push, tag `checkpoint/R4`, push the tag. Report: the hash, the settings and flags chosen,
   the headless test result, scrontab availability, the dry-run output. Stop.
