# R5 — Maintenance (D43): dispatcher lock, reviewer recomputation, Phase-0 scripts, WORKFLOW, D33 item 5

Written by Claude Web, 2026-12-04, approved by the user. Maintenance request: directly on `main` in the
main clone (not /run-task). No physics, no production runs. If any step is refused by the headless
permissions (in particular step 2, which edits `.claude/settings.json`), commit the steps that succeeded,
push, and report exactly which step needs an interactive session; do not work around a refusal.

1. **Dispatcher lock (bug).** In `tools/sync/dispatcher.sh`, launched agents inherit file descriptor 9 (the
   flock), so a running agent keeps the lock after the dispatcher exits. Close it for children: add `9>&-`
   to the launch command (and to any other child process the script starts that can outlive it). Test:
   start the dispatcher with a throwaway state dir and a dry-run-free fake launch (e.g. `TSLID_CLAUDE=sleep`,
   prompt ignored) and show that after killing the dispatcher a second one acquires the lock while the child
   still runs. Document in docs/DISPATCH.md that the live state dir is currently `~/.tslid_dispatch_b`.
2. **Reviewer recomputation (gap).** The F1.0 review reported "Bash was denied in this session": the
   physics-reviewer could not run its own read-only recomputation scripts, which GOVERNANCE requires. Allow,
   in `.claude/settings.json`: `Bash(python3 /tmp/*)`, `Bash(uv run * python /tmp/*)`, writing files under
   `/tmp`, and `git diff`, `git log`, `git show` (already covered by `git *` if allowed for the subagent).
   Determine why the subagent was denied (subagent tool restrictions vs. settings vs. dontAsk) and fix the
   cause, not a symptom. Test with a headless `claude -p` that invokes the physics-reviewer on a trivial
   target and confirms it can run `python3 /tmp/x.py`.
3. **Phase-0 scripts.** `scripts/phase0/run_convergence.sh` and `run_pz_map.sh` relied on the old builder
   defaults (viscosity 1e-3, n_inc 400; Δ as given). Pass the original settings explicitly so that rerunning
   them reproduces the Phase-0 studies (check the values in docs/DECISIONS D16 and the Phase-0 results
   READMEs; if a value cannot be traced, stop and report). Rebuild one Phase-0 deck and show it equals the
   original deck under the D41 (8) equivalence rule.
4. **WORKFLOW.** Add a short section "Two kinds of request": maintenance requests (R-series) run directly on
   `main` in the main clone (queue kind `maint`); job requests run through `/run-task` in a job worktree
   (queue kinds `start`, `decision`). Renumber the rules list so there is a rule 7 (currently missing).
5. **D33 item 5.** Append under D33, as a dated correction (do not rewrite D33): "5. (added 2026-12-04)
   Matched pairs: the request's [H] (same G0(ℓ_inv) within the floor) is refuted; the energy balance
   separates the pairs through u_peak and maps it to an effective length, not to σ_c or α."
6. **D43** in DECISIONS: "D43: Maintenance — dispatcher lock fix; physics-reviewer may run read-only
   recomputation scripts in /tmp (GOVERNANCE V2/V3 requires it); Phase-0 scripts pass their original
   settings explicitly; WORKFLOW request kinds; D33 item 5. Status: agreed."
7. Commit, push, tag `checkpoint/R5`, push the tag, report, stop.
