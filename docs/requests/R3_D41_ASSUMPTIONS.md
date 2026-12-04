# R3 — Record D41 (user decisions on the R2 assumptions review) and fix the deck-builder defaults

Written by Claude Web, 2026-12-03, approved by the user. On `main`, in the main clone. Docs plus one
small code change (step 3) under V1. Do not touch any job branch or running job.

## 1. Append to `docs/DECISIONS.md`

```markdown
## 2026-12-03 — D41: Decisions on the assumptions register (R2 review)
Decision (user, on Claude Web's recommendations):
1. **Adherend material (A2).** ABAQUS truths: linear-elastic material with NLGEOM; tslid.fe:
   Saint Venant–Kirchhoff. Equivalent to second order in strain at these strains (~1e-3); measured
   difference ≤ 5e-5 (S3a, D23). The register states both. Not a physics change.
2. **Same-mesh truth (C7).** Same-mesh ABAQUS truth is allowed for verification-type studies (I0,
   the I1a bias check). Every identification result reported in the paper must also be checked
   against a finer-mesh truth (CLAUDE.md rule 4): F1.5 repeats the family for `sw_s40` against the
   I1c truth (h_coh 0.05). A change above the floor is a finding.
3. **Mixed-mode rule (A7).** As implemented: QUADS onset with equal normal and shear strength and
   stiffness; softening on the effective opening δ_m; the same G_c for every mode mix; no damage in
   compression. Status: assumed, justified only if the notch tip is mode-I dominated; O1 Part A
   measures δ_t/δ_n at the tip. If the mixity is not small, this becomes a new approval item.
4. **φ_max for F1 (B3).** F1 may add an optional `phi_max` keyword (default ½, behaviour unchanged)
   to the E2 check in `laws.py` and `inverse/gauss_newton.py`; only F1 passes 1 (D38); V1 requires
   bit-identical behaviour for every existing caller.
5. **Deck-builder defaults (C1).** The defaults of `build_tpeel_inp.py` become the D16 production
   values (viscosity 1e-4, n_inc 800, Δ 1.6 mm); every deck records the settings used in its
   metadata.
6. **Specimen length (A3).** L = 76.2 mm stays the model value, pending the user's confirmation of
   the specimen design; it only sets where the record ends (σ_c front at L − 15 mm).
7. Source corrections of R2 accepted (A1, A3, A5, A6, B1–B5, C1–C4, M2). M1 (side-face opening ≈
   mid-plane) recorded as assumed (D38). C6 (τ levels) recorded with F1 (D39); B5 with I1 (D37).
Status: **agreed** (item 6 pending the user's confirmation of L).
```

## 2. `docs/ASSUMPTIONS.md` — apply D41

- A2: "ABAQUS truths: linear elastic + NLGEOM; tslid.fe: SVK (Hencky cross-check); equivalent at these
  strains, ≤ 5e-5 (D23)". Remove the DISAGREES note. Decision: D11, D21, D23, D41.
- C7: "Same-mesh ABAQUS truth for verification studies; identification results also checked against a
  finer-mesh truth (F1.5, I1c)". Remove the DISAGREES note. Decision: D31, D41.
- A7: Status "assumed (valid if mode-I dominated; checked by O1-A)". Decision: D41.
- B3: note "laws.py / gauss_newton accept phi_max (default ½) after F1 adds it (D41)".
- C1: note "builder defaults = production values after D41 step 3; settings recorded per deck".
- A3: "L = 76.2 mm model value, pending user confirmation (D41)".
- M1: Status assumed, Decision D38, D41.

## 3. Deck-builder defaults (code; V1)

- In `src/tslid/build_tpeel_inp.py`, set the defaults of viscosity, number of increments and Δ to
  1e-4, 800 and 1.6 mm, and write these settings into each deck's metadata JSON.
- V1: (a) rebuild one production deck (`sw_s40`) with the production script's explicit options, and again with those three options omitted
  (all other options as in production): both .inp files must be byte-identical to the stored
  production deck (md5); (b) the
  existing tests pass; (c) add a test that the defaults equal the D16 values.
- If (a) fails, stop and report; do not change anything else in the builder.

## 4. Commit, tag, report

Commit: `D41: assumptions decisions (A2, C7, A7, B3, C1, A3); builder defaults = D16 production
values`. Push. Tag `checkpoint/R3`, push the tag. Report the hash and the V1 results. Stop.
