# Governance of automated research development (D40)

Approved by the user on 2026-12-03. Automation reduces administrative and computational work; it
does not transfer scientific responsibility. The user decides all science.

## 1. Roles

| Role | Authority |
|---|---|
| User | All scientific decisions: approve requests, answer approval requests, accept results (`verified/<job>` tag) |
| Claude Web | Drafts requests; reviews pushed branches against the physics; condenses approval requests into decisions; no execution |
| Job agents (Claude Code, Negishi) | Execute approved requests within Class A |
| physics-reviewer | Independent check; can block, never approves science |

## 2. Decision classes

**Class A — autonomous (act, then log):** implementation details; bug fixes in the job's own code;
tests; figures (FIGURE_DESIGN); documentation; job submission and monitoring; resubmission after
infrastructure failure (limits in §4); numerical settings that the request explicitly leaves open,
with the reason stated; checkpoint commits on the job branch.

**Class B — stop and request approval:**
1. a new or changed physical assumption: law form, kinematics, energy, boundary conditions, geometry,
   material values, loading, any entry of ASSUMPTIONS.md;
2. any modification of the fracture physics or of the formulation (PHYSICS_GATES §2);
3. a new observable, measurement or statistical analysis;
4. a change of tolerance, floor, bound, window, bin, data, data handling or production setting;
5. a change of objective, scope or research direction;
6. an unexpected physical result (PHYSICS_GATES §3), or any interpretation proposed as [D] without
   tested evidence;
7. a retry limit or the cost budget exceeded; a dependency or another job's file needing change.

Anything unclear is Class B.

## 3. Verification before progression (per sub-step)

| Level | Question | Evidence | On failure |
|---|---|---|---|
| V1 Software | Does the implementation work? | unit tests of new code; CI set; bit-identical production forward run if `tslid.fe` changed | debug (Class A), ≤ 3 attempts per failure |
| V2 Numerical | Stable and reproducible? | differences vs the D16 floor; one deterministic rerun; new derivatives vs central FD | debug within open numerical settings, ≤ 3 attempts; never by changing physics |
| V3 Physics | Consistent with fracture mechanics? | PHYSICS_GATES G1–G8; every [H] tested and reported; independent review | **STOP (Class B)** |

Passing V1 and V2 does not establish physical validity. A reviewer PASS means "no violation found";
physical acceptance is the user's.

## 4. Limits

- Same failure: ≤ 3 debugging attempts. Review rounds: ≤ 2 (further rounds only with the user's
  recorded authorization).
- Infrastructure resubmission: ≤ 2 per job array, unchanged inputs only.
- Cost: the request's budget; > 2× is Class B.

## 5. Approval protocol

On any STOP the agent writes `results/<…>/<job>/APPROVAL_REQUEST.md` (template
`docs/templates/APPROVAL_REQUEST.md`), lists it under "Pending approvals" in STATUS, pushes the
branch and stops. The user decides (directly or via Claude Web); the decision gets a number in
DECISIONS; the agent resumes. No decision is ever inferred from silence or elapsed time.

## 6. Progression

A request runs only from `docs/requests/`. After a merge the agent may draft the next request into
`docs/requests/proposed/`; it becomes executable only when the user (usually via Claude Web) moves or
rewrites it into `docs/requests/`. Within one approved request, sub-steps proceed without approval
as long as V1–V3 pass.

Execution is dispatched from `docs/requests/QUEUE.tsv` (D42). Only the user's machine writes the queue
and decision files; agents never do.

## 7. GitHub and recovery

- `main`: protected (no force-push, no deletion); fast-forward merges only; always passes CI.
- Work only on job branches; merge only after V1–V3 pass and review PASS, with no pending approval.
- Tags: `checkpoint/<job>-<date>` (merged, machine-verified); `verified/<job>` (user-accepted;
  only on the user's request); `failed/<job>-<date>` (abandoned branch, kept for the record).
- Failed branches are never deleted and never merged. Fixes are new commits; history is never
  rewritten.
- `docs/ASSUMPTIONS.md` is the single register of assumptions; changing it is Class B.
- Reviewer reports are kept verbatim in `results/<…>/<job>/reviews/`.

## 8. The user's touchpoints

1. Approve requests. 2. Answer approval requests. 3. Accept results. Everything else is automatic.
