# R2 — Record D40 (workflow governance) and install it. Docs and tooling only, on `main`.

Written by Claude Web, 2026-12-03, approved by the user. No code, no runs. Work in the main clone
on `main`. Do not touch any job branch or running job.

1. Install from `docs/requests/governance/`:
   - `GOVERNANCE.md` → `docs/GOVERNANCE.md`
   - `ASSUMPTIONS.md` → `docs/ASSUMPTIONS.md`, then **verify every row** against docs/DECISIONS.md
     and the code (`src/tslid`, deck builder). Correct the "Decision" and "Used in" columns; fill A7
     (mixed-mode rule actually used) from the code; mark anything untraceable TBD. Do not change any
     value or status: if a value in the register disagrees with DECISIONS or the code, leave it,
     add "DISAGREES: <what>" in the row and list it in your report (that is a Class B item for the
     user).
   - `templates/APPROVAL_REQUEST.md` → `docs/templates/APPROVAL_REQUEST.md`
   - `proposed/README.md` → `docs/requests/proposed/README.md`
   - `dot_claude/commands/run-task.md` → `.claude/commands/run-task.md` (replaces the D32 version)
   - `dot_claude/agents/physics-reviewer.md` → `.claude/agents/physics-reviewer.md` (replaces it)
2. `docs/PHYSICS_GATES.md`: add at the top one line: "Decision classes, V1/V2/V3 verification and the
   approval protocol: docs/GOVERNANCE.md (D40). The gates below are the V3 check." Change nothing else.
3. `CLAUDE.md`: replace rule 10 (Autonomy and stops) with: "10. **Governance (D40).** Execute only
   approved requests (`docs/requests/`) with `/run-task`. Class A autonomous; Class B
   (docs/GOVERNANCE.md §2) → write an approval request and stop. Never start another request; never
   tag `verified/`."
4. `docs/STATUS.md`: add a section "## Pending approvals" (empty list) right after "Direction (D38)".
5. `docs/requests/WORKFLOW.md`: under "Rules for parallel sessions" add: "8. **Governance.**
   docs/GOVERNANCE.md (D40) overrides anything here that conflicts with it."
6. Append to `docs/DECISIONS.md`:

```markdown
## 2026-12-03 — D40: Governance of automated research development
Decision (user): `docs/GOVERNANCE.md`. Implementation and computation are automated; all scientific
decisions stay with the user. Class A autonomous / Class B approval (new or changed assumptions,
physics or formulation, observables or statistics, tolerances or data handling, objectives,
unexpected physical results, unestablished interpretations, limits). Three verification levels per
sub-step: V1 software, V2 numerical, V3 physics; V1/V2 failures are debugged within limits, V3
failures stop. Approval requests via docs/templates/APPROVAL_REQUEST.md and STATUS "Pending
approvals". Agents may draft next requests into docs/requests/proposed/ but never execute them.
Recovery: protected main, fast-forward merges, checkpoint/ verified/ failed/ tags, failed branches
kept, ASSUMPTIONS.md as the single register, reviewer reports kept verbatim.
(D39 is reserved for F1 and is recorded at its merge.)
Status: **agreed**.
```

7. Commit: `D40: governance (decision classes, V1/V2/V3, approval protocol, assumptions register,
   proposed requests); run-task and reviewer updated`. Push. Tag `checkpoint/R2`, push the tag.
8. Report: the hash; every ASSUMPTIONS row you corrected; every DISAGREES item; whether the new
   `/run-task` and reviewer load in a fresh session (start one and check, then exit). Stop.
