"""i0_calibrate.py -- I0.1 compliance calibration of the production T-peel model (D33).

Units: mm, N, MPa, N/mm.  Three sub-commands:

    python scripts/inverse/i0_calibrate.py build <deckdir> [--ref sw_s40.json] [--a 18:66:2]
        Elastic-interface decks (build_tpeel_inp.py --law elastic) with every parameter of the
        reference production job except a0, job, n_inc, delta.  --law elastic writes
        *Elastic, type=TRACTION K0, K0, K0 and no damage: the elastic part of the production layer,
        never damaged.  For the calibration only (a high-sigma_c law would violate E2).  Light.

    python scripts/inverse/i0_calibrate.py solve <deck.inp> <outdir>       (sbatch: production mesh)
        tslid.fe, NLGEOM as the deck (YES), S3a elastic path (TPeelModel + newton_ls, rtol 1e-10).
        Prescribed RP1 U2 levels: 1e-4, 2e-4 mm (calibration, linearity), 0.01, 0.02, then 0.05 ... 1.6 mm
        (diagnostic of geometric nonlinearity).  Writes <outdir>/<job>_cal.csv: u, P (= RF2 at RP1),
        C = u/P, strain energy U (bulk + interface), W_ext (trapezoid of P du), UR3, mouth U2,
        Newton iterations, converged flag, wall.

    python scripts/inverse/i0_calibrate.py fit <rundir> <resultsdir>
        Calibration table C_P(a) at u = 1e-4 mm, linearity check (u = 2e-4), Gross--Srawley fit and
        pchip (src/tslid/analysis/energy_balance.py), C' comparison against the central difference
        of the table, and the nonlinear-elastic diagnostic G_NL(a, u) = -(1/W) dU/da|_u vs
        G_lin = P^2 C'_lin(a) / (2W).  Writes calibration_table.csv, calibration.json,
        calibration_dC.csv, nl_elastic.csv in <resultsdir>.
"""
import argparse
import csv
import glob
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
REF = "/scratch/negishi/basu56/tslid_runs/phase1a_sigc_sweep/sw_s40.json"
U_LEVELS = [1e-4, 2e-4, 0.01, 0.02] + [round(0.05 * k, 10) for k in range(1, 33)]
U_CAL, U_LIN = 1e-4, 2e-4      # mm; the secant compliance changes at first order in u (leg offset), so
                                # the calibration level must be small: C(2e-4)/C(1e-4) - 1 is the check


def job_name(a):
    return "i0_cal_a%03d" % int(round(a))


# ------------------------------------------------------------------------------ build
def cmd_build(o):
    sys.path.insert(0, os.path.join(REPO, "src", "tslid"))
    import build_tpeel_inp as B  # noqa: E402
    params = json.load(open(o.ref))["params"]
    a0, a1, da = (float(v) for v in o.a.split(":"))
    skip = {"job", "outdir", "law", "n_inc", "delta", "a0"}
    os.makedirs(o.deckdir, exist_ok=True)
    for a in np.arange(a0, a1 + 1e-9, da):
        args = B.parse_args(["--job", job_name(a), "--outdir", o.deckdir, "--law", "elastic",
                             "--n-inc", "32", "--delta", "1.6", "--a0", "%g" % a])
        for k, v in params.items():
            if k not in skip and hasattr(args, k):
                setattr(args, k, v)
        nodes, els, sets, rps, law, geo = B.build(args)
        path, meta = B.write_inp(args, nodes, els, sets, rps, law, geo)
        meta["i0"] = dict(ref=o.ref, purpose="I0.1 compliance calibration, elastic interface K0 (no damage)")
        with open(os.path.join(o.deckdir, job_name(a) + ".json"), "w") as f:
            json.dump(meta, f, indent=2, sort_keys=True)
        print("wrote %s  bond %.1f..%.1f  %d bond elements" % (path, a, args.L, geo["n_bond"]))


# ------------------------------------------------------------------------------ solve
def cmd_solve(o):
    import tslid.fe  # noqa: F401
    from tslid.fe.incremental import SolverOptions, newton_ls
    from tslid.fe.tpeel import TPeelModel

    job = os.path.basename(o.deck)[:-4]
    os.makedirs(o.outdir, exist_ok=True)
    t0 = time.perf_counter()
    m = TPeelModel(o.deck)
    if m.law_kind != "elastic":
        raise SystemExit("%s: expected an elastic interface, got %s" % (job, m.law_kind))
    delta_deck = float(m.bc_step[0][1])
    print("%s: n_q %d free %d law %s K0 %g frame %s coupling %s delta_deck %g setup %.1f s"
          % (job, m.n_q, len(m.free), m.law_kind, m.K0, m.frame, m.coupling, delta_deck,
             time.perf_counter() - t0), flush=True)
    opt = SolverOptions(rtol=o.rtol, max_iter=40)
    D = m.frozen_args(m.zero_history(), 1.0)
    hist = [(0.0, m.apply_bc(m.zero_q(), 0.0))]         # converged (lam, q), last two kept
    rows, Wext, P_prev, u_prev = [], 0.0, 0.0, 0.0
    for u in U_LEVELS:
        lam = u / delta_deck
        lam1, q1 = hist[-1]
        if len(hist) >= 2:                                # linear extrapolation in the load factor
            lam0, q0 = hist[-2]
            q_guess = q1 + (lam - lam1) / (lam1 - lam0) * (q1 - q0)
        else:                                             # first level: scale is irrelevant (q1 = 0)
            q_guess = q1
        qn = m.apply_bc(q_guess, lam)
        t1 = time.perf_counter()
        qn, info = newton_ls(m, qn, D, opt, log=print if o.verbose else None)
        wall = time.perf_counter() - t1
        out = m.outputs(qn, D, r=info["r"])
        P = out["rp1_rf2"]
        uu = out["rp1_u2"] - out["rp2_u2"]
        Wext += 0.5 * (P + P_prev) * (uu - u_prev)
        rows.append(dict(job=job, u=uu, P=P, C=uu / P, U=m.energy(qn, D), W_ext=Wext, UR3=out["rp1_ur3"],
                         rp1_u1=out["rp1_u1"], mouth_u=out["mouth_u_u2"], mouth_l=out["mouth_l_u2"],
                         iterations=info["iterations"], converged=info["converged"], wall=wall))
        print("u %.3f P %.9g C %.9e U %.9e W_ext %.9e its %d conv %s wall %.1f s"
              % (uu, P, uu / P, rows[-1]["U"], Wext, info["iterations"], info["converged"], wall), flush=True)
        if not info["converged"]:
            print("NOT CONVERGED at u = %g; stopping this deck (reported, not dropped)" % u, flush=True)
            break
        hist = [hist[-1], (lam, qn.copy())]
        P_prev, u_prev = P, uu
    with open(os.path.join(o.outdir, job + "_cal.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: ("%.15g" % v if isinstance(v, float) else v) for k, v in r.items()})
    print("total %.1f s" % (time.perf_counter() - t0))


# ------------------------------------------------------------------------------ fit
def read_csv(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([r[k] for r in rows]) for k in rows[0]}


def cmd_fit(o):
    sys.path.insert(0, os.path.join(REPO, "src"))
    from tslid.analysis.energy_balance import Calibration, e_prime

    files = sorted(glob.glob(os.path.join(o.rundir, "i0_cal_a*_cal.csv")))
    meta = json.load(open(files[0].replace("_cal.csv", ".json")))["params"]
    Ep, W, H = e_prime(meta["E_al"], meta["nu_al"]), meta["W"], meta["H"]
    a, C, Clin, rec = [], [], [], {}
    for fpath in files:
        p = json.load(open(fpath.replace("_cal.csv", ".json")))["params"]
        r = read_csv(fpath)
        u = r["u"].astype(float)
        P = r["P"].astype(float)
        conv = r["converged"] == "True"
        i1 = int(np.argmin(abs(u - U_CAL)))
        i2 = int(np.argmin(abs(u - U_LIN)))
        if not (conv[i1] and conv[i2]):
            print("WARNING %s: calibration level not converged" % fpath)
        a.append(p["a0"])
        C.append(u[i1] / P[i1])
        Clin.append(u[i2] / P[i2])
        rec[p["a0"]] = dict(u=u, P=P, U=r["U"].astype(float), W_ext=r["W_ext"].astype(float),
                            UR3=r["UR3"].astype(float), conv=conv)
    a, C, Clin = np.array(a), np.array(C), np.array(Clin)
    k = np.argsort(a)
    a, C, Clin = a[k], C[k], Clin[k]
    cal = Calibration(a, C, Ep, W, H)
    f = cal.fit
    # C' comparison at the interior nodes against the central difference of the table
    ac, dcd = cal.central_difference()
    dfit, dpch = cal.dC_fit(ac), cal.dC_pchip(ac)
    # truncation estimate of the central difference for the fitted cubic: h^2 C'''/6, C''' = 6 k
    k3 = f["kappa"] * 8.0 / (Ep * W * H ** 3)
    h = np.diff(a)[0]
    trunc = h ** 2 * 6.0 * k3 / 6.0
    e_fit = dfit / dcd - 1.0
    e_pch = dpch / dcd - 1.0
    choice = "fit" if np.sqrt(np.mean(e_fit ** 2)) < np.sqrt(np.mean(e_pch ** 2)) else "pchip"
    os.makedirs(o.resultsdir, exist_ok=True)
    with open(os.path.join(o.resultsdir, "calibration_table.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["a_mm", "C_P_mm_per_N", "C_P_u002_mm_per_N", "lin_rel", "C_fit", "fit_rel_err"])
        for ai, ci, cl in zip(a, C, Clin):
            cf = float(cal.C_fit(ai))
            w.writerow(["%g" % ai, "%.12e" % ci, "%.12e" % cl, "%.3e" % (cl / ci - 1), "%.12e" % cf,
                        "%.3e" % (cf / ci - 1)])
    with open(os.path.join(o.resultsdir, "calibration_dC.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["a_mm", "dC_central", "dC_fit", "dC_pchip", "fit_vs_cd", "pchip_vs_cd", "fit_vs_pchip",
                    "cd_trunc_rel"])
        for row in zip(ac, dcd, dfit, dpch, e_fit, e_pch, dfit / dpch - 1, trunc / dcd):
            w.writerow(["%g" % row[0]] + ["%.10e" % v for v in row[1:4]] + ["%.3e" % v for v in row[4:]])
    # dense comparison fit vs pchip over the range
    ad = np.linspace(a[0], a[-1], 2001)
    dd = cal.dC_fit(ad) / cal.dC_pchip(ad) - 1
    summary = dict(
        Ep=Ep, W=W, H=H, u_cal=U_CAL, u_lin=U_LIN, a=a.tolist(), C=C.tolist(), fit=f,
        gamma_from_load_line=f["gamma"] + (meta["H"] / 2.0) * 2.0 * np.sqrt(3.0) / H,
        linearity_max_rel=float(np.max(np.abs(Clin / C - 1))),
        dC_fit_vs_cd=dict(rms=float(np.sqrt(np.mean(e_fit ** 2))), max=float(np.max(np.abs(e_fit)))),
        dC_pchip_vs_cd=dict(rms=float(np.sqrt(np.mean(e_pch ** 2))), max=float(np.max(np.abs(e_pch)))),
        dC_fit_vs_pchip_dense=dict(rms=float(np.sqrt(np.mean(dd ** 2))), max=float(np.max(np.abs(dd)))),
        cd_truncation_rel=dict(min=float(np.min(trunc / dcd)), max=float(np.max(trunc / dcd))),
        dC_choice=choice, inverse="pchip",
        note="gamma_from_load_line: gamma if a is measured from the load line x = H/2 instead of x = 0",
    )
    # ------------------------------------------------ nonlinear-elastic diagnostic
    # G_NL(a, u) = -(1/W) dU/da at fixed u from the elastic NLGEOM runs; np.gradient = central differences
    # inside, second-order one-sided at a = 18 and 66.  The same stencil on the linear model,
    # U_lin = u^2 / (2 C(a)), gives G_lin_cd, so ratio_lincd_nl is free of the stencil error to leading order.
    rows = []
    aa = sorted(rec)
    nlev = min(len(rec[x]["u"]) for x in aa)                  # a deck that stopped early limits the levels
    ulev = rec[aa[0]]["u"][:nlev]
    A_ = np.array(aa, float)
    Cl = np.array([cal.C[list(cal.a).index(x)] for x in aa])
    for j, u in enumerate(ulev):
        conv = np.array([rec[x]["conv"][j] for x in aa])
        if not conv.all():
            continue
        Uj = np.array([rec[x]["U"][j] for x in aa])
        G_nl = -np.gradient(Uj, A_, edge_order=2) / W
        G_lcd = -np.gradient(u ** 2 / (2.0 * Cl), A_, edge_order=2) / W
        # stencil factor of the a-differences on the linear model (u-independent): G_lin,cd / G_lin,exact
        stencil = G_lcd / ((u ** 2) * cal.dC(A_, choice) / (2.0 * Cl ** 2 * W))
        Pj = np.array([rec[x]["P"][j] for x in aa])
        # the method itself applied to the elastic NLGEOM response (a and G_NL known exactly)
        ell_m, flag_m = cal.inverse(u / Pj)
        G_m = Pj ** 2 * cal.dC(ell_m, choice) / (2.0 * W)
        for i, a_ in enumerate(aa):
            P = rec[a_]["P"][j]
            G_lin = P ** 2 * float(cal.dC(np.array([a_]), choice)[0]) / (2 * W)
            rows.append(dict(a=a_, u=u, P=P, C_sec=u / P, C_lin=Cl[i], sec_vs_lin=(u / P) / Cl[i] - 1,
                             UR3=rec[a_]["UR3"][j], G_nl=G_nl[i], G_lin=G_lin, G_lin_cd=G_lcd[i],
                             ratio_lin_nl=G_lin / G_nl[i] if G_nl[i] > 0 else np.nan,
                             ratio_lincd_nl=G_lcd[i] / G_nl[i] if G_nl[i] > 0 else np.nan,
                             stencil=stencil[i], ell_inv=ell_m[i], ell_inv_minus_a=ell_m[i] - a_, inv_flag=flag_m[i],
                             G_method=G_m[i], G_nl_corr=G_nl[i] / stencil[i],
                             ratio_method_nl=G_m[i] * stencil[i] / G_nl[i] if G_nl[i] > 0 else np.nan,
                             E_check=(rec[a_]["W_ext"][j] - rec[a_]["U"][j]) / rec[a_]["U"][j]))
    with open(os.path.join(o.resultsdir, "nl_elastic.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: ("%.10g" % v) if isinstance(v, (float, np.floating)) else v for k, v in r.items()})
    summary["energy_check_trapezoid_max_rel"] = float(max(abs(r["E_check"]) for r in rows if r["u"] >= 0.05))
    # cleaner consistency check: P = dU/du, central difference over the uniform 0.05 mm levels
    e2 = []
    for a_ in aa:
        u, P, U = rec[a_]["u"], rec[a_]["P"], rec[a_]["U"]
        for j in range(1, len(u) - 1):
            if u[j - 1] >= 0.05 - 1e-12 and abs((u[j + 1] - u[j]) - (u[j] - u[j - 1])) < 1e-9:
                e2.append((U[j + 1] - U[j - 1]) / (u[j + 1] - u[j - 1]) / P[j] - 1)
    summary["energy_check_P_dUdu_max_rel"] = float(np.max(np.abs(e2)))
    # full secant table (every a, every u level): input of the large-displacement diagnostic in i0_apply.py
    with open(os.path.join(o.resultsdir, "calibration_secant.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["a", "u", "P", "C_sec", "U", "converged"])
        for a_ in aa:
            for j, u in enumerate(rec[a_]["u"]):
                w.writerow(["%g" % a_, "%.10g" % u, "%.12g" % rec[a_]["P"][j], "%.12e" % (u / rec[a_]["P"][j]),
                            "%.12e" % rec[a_]["U"][j], bool(rec[a_]["conv"][j])])
    n_nc = sum(int((~rec[a_]["conv"]).sum()) for a_ in aa)
    n_lv = {a_: len(rec[a_]["u"]) for a_ in aa}
    summary["nonconverged_levels"] = n_nc
    summary["levels_per_deck"] = sorted(set(n_lv.values()))
    with open(os.path.join(o.resultsdir, "calibration.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("a", "C")}, indent=2))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build")
    b.add_argument("deckdir")
    b.add_argument("--ref", default=REF)
    b.add_argument("--a", default="18:66:2")
    s = sp.add_parser("solve")
    s.add_argument("deck")
    s.add_argument("outdir")
    s.add_argument("--rtol", type=float, default=1e-10,
                   help="Newton tolerance on ||r_free||_inf / max(reaction, 1 N); 1e-12 hit the roundoff floor at "
                        "P ~ 200 N in the coarse smoke test")
    s.add_argument("--verbose", action="store_true")
    f = sp.add_parser("fit")
    f.add_argument("rundir")
    f.add_argument("resultsdir")
    o = ap.parse_args()
    dict(build=cmd_build, solve=cmd_solve, fit=cmd_fit)[o.cmd](o)


if __name__ == "__main__":
    main()
