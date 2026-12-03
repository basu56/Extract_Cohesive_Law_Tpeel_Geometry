<!-- Append to CLAUDE.md under "Non-negotiable scientific rules" -->

9. **Physics before agreement.** Every implementation, run and interpretation is checked against
   `docs/PHYSICS_GATES.md`. Never change the formulation, settings, data handling or tolerances to
   improve agreement (PHYSICS_GATES §2); investigate contradictions (§3) and report them.
10. **Autonomy and stops.** Requests are executed with `/run-task <request file>`. Work
    autonomously within a request; stop at its stop point or at any STOP condition in
    `.claude/commands/run-task.md`. Never start the next request without the user.
