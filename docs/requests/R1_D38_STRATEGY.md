# R1 — Record D38 (identification strategy). Docs only, on `main`.

Written by Claude Web, 2026-12-03. No code, no runs. Do it in the main clone on `main` (not in a
job worktree), then push. Do not touch branch `i1` or any running job.

1. Copy `docs/requests/strategy/IDENTIFICATION_STRATEGY.md` to `docs/IDENTIFICATION_STRATEGY.md`.
2. Append to `docs/DECISIONS.md`:

```markdown
## 2026-12-03 — D38: Identification target = the admissible family of laws
Decision (user, on Claude Web's proposal): `docs/IDENTIFICATION_STRATEGY.md`.
- Central question: if P–δ cannot identify the traction–separation law uniquely, what is the minimum
  additional physics-based information that constrains it enough to recover its shape?
- Success is judged on the law (cumulative dissipation W(δ)/G_c and peak-traction error), not on
  individual parameter errors.
- K is an assumed input with range 7150–13100 MPa/mm (brittle nanoclay epoxy, E/t to constrained
  modulus/t; Singh et al., Polymer); deck value 8500 unchanged. It is not identified.
- Admissibility for the family study is the physical limit φ_e < 1 (a softening branch exists);
  D10's φ_e ≤ ½ remains the convention elsewhere, and is not physics.
- Tolerances are model-accuracy levels (solver floor 4e-4 P_peak; input uncertainty from N1), not
  noise statistics. I1b is paused.
- Brittle adhesives only.
- Work: F1 (admissible family and minimum added information, D39); O1 redirected from the gauge
  opening to the notch-tip J–δ* route (D34); N1 supplies the input-uncertainty tolerance; I1d is
  reframed (is a wrong-shape fit inside or outside the family?); I2 to be rewritten after F1;
  X2 (second geometry) decided after F1. `O1_GAUGE_OPENING.md` is superseded.
Status: **agreed**.
```

3. `CLAUDE.md`, under the scientific rules, add one line: "Identification target (D38): the admissible
   family of laws and its width, judged on W(δ)/G_c and peak traction; see
   `docs/IDENTIFICATION_STRATEGY.md`."
4. `docs/inverse/I1_I2_INSTRUCTIONS.md`: do not rewrite. Add one dated note under the title:
   "> 2026-12-03 (D38): I1b paused. I1d reframed: report whether the best bilinear fit lies inside the
   admissible family of F1 at each tolerance, and its W(δ)/G_c error. I2 will be rewritten after F1."
5. `docs/STATUS.md`: add a short "Direction (D38)" paragraph pointing to the strategy and the revised
   `docs/requests/WORKFLOW.md`.

Commit: `D38: identification target = admissible family; strategy doc; I1b paused; O1 redirected;
F1 request`. Push. Tag `checkpoint/R1`, push the tag, report the hash. Stop.
