# R0 — Record D32 (docs only, on `main`, before any other job)

Written by Claude Web, 2026-12-03. No code, no runs.

## 1. Append to `docs/DECISIONS.md`

```markdown
## 2026-12-03 — D32: Target paper, scope distinction, assumed inputs, noise, new studies
Decision (user, on Claude Web's plan `MoM_research_and_repo_plan.md` §9):

**Target.** Mechanics of Materials, tentative title "Accelerating inverse modeling of fracture
through a differentiable framework". Supersedes the CMAME target in CLAUDE.md. Experimental data
remain out of scope (later JMPS paper).

**Scope distinction.** In this project, "fracture constitutive law" means the interface
traction–separation law σ(δ) (strength σ_c, fracture energy G_c, softening shape α). The
companion IJF paper characterizes macroscopic behaviour (G_c against crack length or crack
speed) and recovers no traction–separation law. The two are never conflated in code, results or
text. The IJF *method* (macroscopic energy balance) enters this project only as the baseline I0,
applied to synthetic records; no IJF data, set-up or noise level is used.

**K.** K = E_a/t is a physical, assumed input, not a numerical penalty and not identified.
E_a will be taken from a cited literature value (source TBD by the user and Claude Web); until
then E_a = 3400 MPa stays labelled "assumed, unsourced". This corrects the phrase "K0 … a
numerical penalty" in I1_I2_INSTRUCTIONS.md; the value 8500 MPa/mm is unchanged.

**Noise.** The noise level s is a study variable, not a property of a particular experiment.
For independent Gaussian noise the Cramér–Rao bounds scale exactly with s, so the bound is
reported per unit s/P_peak; Monte Carlo is used to find where the linear (Fisher) prediction stops
holding. The I1b levels (1e-3, 1e-4 P_peak) remain as two points of this range.

**New studies.** I0 (energy-balance baseline on synthetic records), O1 (gauge-point opening as an
additional observable), N1 (nuisance parameters), I1e (ABAQUS-based inversion loop with timing).
Instructions: `docs/requests/`. Reserved decision numbers: D33 I0, D34 O1, D35 N1,
D36 I1e. Workflow: `docs/requests/WORKFLOW.md`.

**Licence.** Deferred to the public release.
Status: **agreed**.
```

## 2. `CLAUDE.md`

- "Target journal: Computer Methods in Applied Mechanics and Engineering (CMAME)" →
  "Target journal: Mechanics of Materials (D32)."
- Add one line under the scientific rules: "Fracture constitutive law = the interface
  traction–separation law (D32). Macroscopic G_c(ℓ) or G_c(ℓ̇) is a different object."
- Leave everything else unchanged.

## 3. `docs/RESEARCH_PLAN.md` §4a, K row

"E_a/t, E_a = 3400 MPa assumed [needs source]" → "E_a/t; E_a = 3400 MPa assumed, literature
source pending (D32); physical input, not identified."

## 4. `docs/inverse/I1_I2_INSTRUCTIONS.md`

Do not rewrite. Add one dated note directly under the title:
"> 2026-12-03 (D32): K is a physical assumed input (E_a/t), not a numerical penalty; noise
levels are points of a studied range. Everything else unchanged."

## 5. Request files

They are already in `docs/requests/` (pushed from the user's local clone by
`docs/requests/push_requests.ps1`). Check that `git log -- docs/requests` shows them; do not move
them.

## 6. Install the execution framework

From `automation/` in this request set (`dot_claude/` is installed as `.claude/`):
- `docs/PHYSICS_GATES.md` → `docs/PHYSICS_GATES.md`
- `dot_claude/commands/run-task.md` → `.claude/commands/run-task.md`
- `dot_claude/agents/physics-reviewer.md` → `.claude/agents/physics-reviewer.md`
- Append `CLAUDE_md_addition.md` (rules 9–10) to CLAUDE.md under the scientific rules.
- `automation/tools/sync/negishi_start.sh` and `archive_outputs.sh` → `tools/sync/` (chmod +x).
- `automation/DATA_POLICY.md` → `docs/DATA_POLICY.md`.
- Append the block in `automation/gitignore_addition.txt` to `.gitignore`.
- Check that `/run-task` and the `physics-reviewer` agent are listed in a new Claude Code
  session; report if not.

Commit message: `D32: MoM target, TSL scope distinction, K as assumed input, noise as study
variable; physics gates, run-task, sync tools, data policy`. Push. Then tag this commit `checkpoint/R0` and push the tag. Report the hash.
