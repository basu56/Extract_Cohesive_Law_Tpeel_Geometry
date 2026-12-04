# Automated dispatch (D42)

How requests get from the Claude app to Negishi without copying between windows. Governance (D40)
is unchanged: every scientific decision is the user's; the dispatcher only executes what is in the
queue.

## The loop

1. The user talks to Claude Web only. Claude Web writes approved requests (`docs/requests/*.md`),
   queue entries (`docs/requests/QUEUE.tsv`) and decision files (`docs/requests/decisions/`) into the
   user's local clone; a Windows scheduled task pushes `docs/requests/**` to GitHub every 5 minutes.
2. On Negishi, `tools/sync/dispatcher.sh` runs every 5 minutes:
   - fast-forwards the main clone to GitHub `main` (skipped while a maintenance request runs or the
     clone has uncommitted changes);
   - starts each new `QUEUE.tsv` line once (`start` = `/run-task <request>` in the job's worktree
     `/scratch/negishi/basu56/tslid-<job>`; `decision` = resume a job with a decision file;
     `maint` = maintenance request directly on `main` in the main clone);
   - resumes a job whose `results/<…>/<job>/WAITING.json` lists SLURM jobs that have all finished.
   At most 2 agents at a time (`TSLID_DISPATCH_MAX`).
3. Agents push checkpoints and approval requests to GitHub; Claude Web reads GitHub and brings every
   approval request to the user.

Only the user's machine writes `QUEUE.tsv` and `decisions/`; agents never do (GOVERNANCE §6). A queue
id is started once and never again (ids are never reused).

## Where it runs: tmux on login02 only

The dispatcher and the agents it starts run on **login02**, inside a tmux session. This is the only
supported mode. The script refuses to start on any other host (`TSLID_DISPATCH_HOST`, default
`login02`) and refuses a second copy (lock file `~/.tslid_dispatch/lock`). Agents do no heavy work on
the login node; they submit it with `sbatch`.

**Why not scrontab** (`scrontab` exists on Negishi, checked 2026-12-04, but it does not fit):
- a scrontab entry is a SLURM job; when `dispatcher.sh --once` ends, SLURM kills every process the job
  started, including the agents it launched (`setsid`/`nohup` do not leave the job's cgroup);
- the dispatcher tracks agents by PID (`~/.tslid_dispatch/run.*`); PIDs are only meaningful on the host
  that started them, and scrontab runs land on different compute nodes;
- agents need network access to the Claude service and to GitHub; compute nodes are not the place
  for that.

## Start and stop

```bash
ssh login02.negishi.rcac.purdue.edu        # or: ssh negishi, then ssh login02
tmux new -s dispatch
/scratch/negishi/basu56/Extract_Cohesive_Law_Tpeel_Geometry/tools/sync/dispatcher.sh
# detach: Ctrl-b d        reattach later: tmux attach -t dispatch
```

- One pass only: `dispatcher.sh --once`. Show what it would do, start nothing:
  `dispatcher.sh --once --dry-run`.
- Stop: reattach and press Ctrl-c (or `tmux kill-session -t dispatch`). Running agents are separate
  processes (`setsid`) and keep going; stop one with `kill <pid>` from `~/.tslid_dispatch/run.<job>`.

## Logs and what is running

**Live state dir (2026-12-04): `~/.tslid_dispatch_b`.** The dispatcher in tmux is currently started
with `TSLID_DISPATCH_STATE=~/.tslid_dispatch_b`, because before R5 a running agent kept the lock on
`~/.tslid_dispatch/lock` (fd 9 was inherited by launched agents). R5 (D43) closes fd 9 for every
child (`exec 9>&-` in the launch subshell, `9>&-` on the loop `sleep`); test:
`python3 tools/sync/test_dispatcher_lock.py` (PASS on the fixed script, FAIL on the pre-R5 script).
In the paths below, read `~/.tslid_dispatch_b` for `~/.tslid_dispatch` while that is the live dir.

All state is in `~/.tslid_dispatch/` (home, not scratch; default `TSLID_DISPATCH_STATE`):

| File | Content |
|---|---|
| `dispatcher.log` | every pass: syncs, starts, skips, resumes |
| `logs/<key>.log` | full output of each agent (`queue:<id>.log`, `wait:<job>:<ids>.log`) |
| `run.<job>` / `run.maint` | PID of the running agent for that job (removed when it has exited) |
| `done` | queue ids and WAITING keys already started (never started again) |

```bash
tail -f ~/.tslid_dispatch/dispatcher.log
for f in ~/.tslid_dispatch/run.*; do echo "$f $(cat $f)"; ps -o pid,etime,args -p $(cat $f) | tail -n +2; done
squeue -u basu56
```

To start a queue entry again (e.g. after a crash), delete its line `queue:<id>` from
`~/.tslid_dispatch/done`; the next pass starts it.

## Headless permissions

Agents run `claude -p` with `TSLID_CLAUDE_FLAGS`, default
`--settings <main clone>/.claude/settings.json --permission-mode dontAsk --permission-prompts none`:
anything not allowed in `.claude/settings.json` is refused without a prompt; no flag that skips
permission checks is used. The settings file is read from the main clone, so job branches created
before R4 get the same rules.

- Allowed: git, uv, python/python3, pytest, sbatch, squeue, sacct, ls/cat/grep/find/head/tail/wc,
  mkdir/cp/mv, file edits in the agent's worktree; `/scratch/negishi/basu56/tslid_runs/` is an
  additional working directory (read, write, mkdir/cp/mv, `rm -rf` there); `rm -rf` under `/tmp`.
- Denied: `git push --force`/`-f`, `git push --delete`/`-d`, `git reset --hard`, `git tag -d`,
  `git branch -d/-D/--delete`, `git filter-branch`, `scancel` (any job), `rm -rf` anywhere else, and any
  edit (Edit/Write tools, shell redirects, `sed -i`, …) of `docs/requests/QUEUE.tsv`,
  `docs/requests/decisions/`, `docs/GOVERNANCE.md`, `docs/PHYSICS_GATES.md`, `docs/ASSUMPTIONS.md`.

Limits (tested 2026-12-04 with Claude Code 2.1.336, R4 step 3):
- The rules match command text. Indirect forms (`git -C . push --force`, a python script that writes
  `QUEUE.tsv`) are not caught; GitHub branch protection on `main` and the D40 rules remain the real
  safeguards.
- `scancel` is denied for every job: a rule cannot tell an agent's own jobs from others.
- `git rebase` is allowed (run-task rebases job branches on main at merge); "no rebase of main" is
  enforced by fast-forward-only pushes to `main`, not by the settings.
- Because `tslid_runs/` is a working directory, agents can also edit files there.
- A `maint` request that must change GOVERNANCE, PHYSICS_GATES or ASSUMPTIONS (even with a recorded
  user decision) cannot run headless; run it interactively in the main clone.
- `claude -p` silently ignores a settings file that fails validation. After editing
  `.claude/settings.json`, check it with `claude doctor` in the repo and one headless test.

## After a cluster outage

1. Log in to login02 and start the dispatcher again:
   ```bash
   ssh login02.negishi.rcac.purdue.edu
   tmux new -s dispatch
   /scratch/negishi/basu56/Extract_Cohesive_Law_Tpeel_Geometry/tools/sync/dispatcher.sh
   ```
2. Agents that were running when the node went down are gone; their `run.*` files are cleared on the
   first pass. Check each job's branch on GitHub for its last checkpoint. A job that was waiting on
   SLURM (`WAITING.json`) is resumed automatically when its jobs show as finished in `sacct`. A job
   interrupted mid-step: delete its `queue:<id>` (or `wait:…`) line from `~/.tslid_dispatch/done` to
   start it again.
3. If the main clone was left dirty, the dispatcher will not sync (`main clone dirty` in the log);
   inspect it with `git status` and resolve it by hand.
