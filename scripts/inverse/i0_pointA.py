"""i0_pointA.py -- I0 point A (D33): is the law-to-law spread of the NLGEOM-corrected plateau a
non-steady-zone effect?  Existing outputs only; light.

    python scripts/inverse/i0_pointA.py <resultsdir> <series_all.npz>

Per record (both solvers), over the steady range (D26 window, as i0_apply.py):
    r            = d l_inv / d a_tip                       (linear fit; a_tip simulation-only)
    pred         = 1 / r                                   (predicted G_inf/G_c after the NLGEOM factor)
    plat_corr    = median G_inf / G_c divided frame by frame by the NLGEOM factor (i0_records.csv)
    plat_mean_c  = frame-averaged G_inf / G_c divided by the record's path-median NLGEOM factor
    diss_l       = d(ALLDMD + ALLVD + ALLCD) / (W d l_inv) / G_c   (dissipation rate against l_inv)
    diss_tip     = same against a_tip (= the E6-type check of i0_apply.py)
    r_LD, pred_LD, diss_LD = the same with the large-displacement length l_LD (information only)
    plat_mean_u  = frame-averaged G_inf / G_c, uncorrected
    ik_l         = d(W_ext - P u / 2) / (W d l_inv) / G_c  (Irwin-Kies identity for any l with C(l) = u/P:
                   equals plat_mean_u up to the frame-averaging; review round 3)
    se_l         = d(ALLSE - P u / 2) / (W d l_inv) / G_c  (stored energy minus Pu/2 per d l_inv; with
                   dD = dW_ext - dALLSE this is plat_mean_u - diss_l up to ALLVD/ALLCD and averaging)
Writes <resultsdir>/i0_pointA.csv and prints the comparison against the 0.08 % floor (2 x D16).
"""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from i0_apply import where  # noqa: E402
from tslid.analysis.energy_checks import read_csv  # noqa: E402

FLOOR_G = 8e-4


def main():
    R, Z = sys.argv[1], sys.argv[2]
    z = np.load(Z)
    recs = {(x["solver"], x["job"]): x for x in csv.DictReader(open(os.path.join(R, "i0_records.csv")))}
    rows = []
    for (sv, job), rec in sorted(recs.items()):
        g = lambda k: z["%s__%s__%s" % (sv, job, k)]  # noqa: E731
        ell, at, s, fl, G = g("ell"), g("a_tip"), g("steady").astype(bool), g("flag"), g("G")
        ok = s & (fl == 0)
        rundir, name = where(sv, job)
        p = json.load(open(os.path.join(rundir, name + ".json")))["params"]
        Gc, W = p["Gc"], p["W"]
        r = read_csv(os.path.join(rundir, name + "_response.csv"))
        n = len(ell)
        D = (r["ALLDMD"] + r["ALLVD"] + r.get("ALLCD", np.zeros(len(r["P"]))))[:n]
        rr = float(np.polyfit(at[ok], ell[ok], 1)[0])
        nl = float(rec["NL_ratio_steady_med"])
        row = dict(solver=sv, job=job, l_cz_H=float(rec["l_cz_H"]), r=rr, pred=1.0 / rr,
                   plat_corr=float(rec["plateau_med_over_NL_ratio"]),
                   plat_mean_c=float(np.mean(G[ok])) / Gc / nl,
                   diss_l=float(np.polyfit(ell[ok], D[ok], 1)[0]) / (W * Gc),
                   diss_tip=float(np.polyfit(at[ok], D[ok], 1)[0]) / (W * Gc))
        lld = g("ell_ld")                                   # information only (not the decision rule)
        okl = ok & np.isfinite(lld)
        row["r_LD"] = float(np.polyfit(at[okl], lld[okl], 1)[0])
        row["pred_LD"] = 1.0 / row["r_LD"]
        row["diss_LD"] = float(np.polyfit(lld[okl], D[okl], 1)[0]) / (W * Gc)
        row["plat_corr_minus_pred"] = row["plat_corr"] - row["pred"]
        row["plat_corr_minus_pred_LD"] = row["plat_corr"] - row["pred_LD"]
        row["plat_mean_c_minus_diss_l"] = row["plat_mean_c"] - row["diss_l"]
        u, P = g("u"), g("P")
        Wx, SE = r["W_ext"][:n], r["ALLSE"][:n]
        row["plat_mean_u"] = float(np.mean(G[ok])) / Gc
        row["ik_l"] = float(np.polyfit(ell[ok], (Wx - 0.5 * P * u)[ok], 1)[0]) / (W * Gc)
        row["se_l"] = float(np.polyfit(ell[ok], (SE - 0.5 * P * u)[ok], 1)[0]) / (W * Gc)
        row["plat_mean_u_minus_ik_l"] = row["plat_mean_u"] - row["ik_l"]
        row["plat_mean_u_minus_diss_l"] = row["plat_mean_u"] - row["diss_l"]
        rows.append(row)
    with open(os.path.join(R, "i0_pointA.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        for x in rows:
            w.writerow({k: ("%.6g" % v if isinstance(v, float) else v) for k, v in x.items()})
    for sv in ("abaqus", "tslid"):
        X = [x for x in rows if x["solver"] == sv and x["job"] not in ("as_s40_a0", "as_s21_a0")]
        X.sort(key=lambda x: x["l_cz_H"])
        print("== %s (21 laws, ordered by l_cz/H)" % sv)
        for x in X:
            print("%-13s lcz/H %.3f r %.5f 1/r %.5f plat_corr %.5f diff %+.5f | mean_c %.5f diss_l %.5f diff %+.5f | diss_tip %.5f"
                  % (x["job"], x["l_cz_H"], x["r"], x["pred"], x["plat_corr"], x["plat_corr_minus_pred"],
                     x["plat_mean_c"], x["diss_l"], x["plat_mean_c_minus_diss_l"], x["diss_tip"]))
        d = np.array([x["plat_corr_minus_pred"] for x in X])
        pc = np.array([x["plat_corr"] for x in X])
        pr = np.array([x["pred"] for x in X])
        e = np.array([x["plat_mean_c_minus_diss_l"] for x in X])
        print("spread plat_corr %.5f, spread 1/r %.5f; plat_corr - 1/r: range %+.5f..%+.5f (spread %.5f), max|.| %.5f; floor %.4f"
              % (np.ptp(pc), np.ptp(pr), d.min(), d.max(), np.ptp(d), np.abs(d).max(), FLOOR_G))
        dl = np.array([x["plat_corr_minus_pred_LD"] for x in X])
        print("[info] with l_LD: 1/r_LD range %.5f..%.5f; plat_corr - 1/r_LD range %+.5f..%+.5f (spread %.5f); diss vs l_LD %.5f..%.5f"
              % (min(x["pred_LD"] for x in X), max(x["pred_LD"] for x in X), dl.min(), dl.max(), np.ptp(dl),
                 min(x["diss_LD"] for x in X), max(x["diss_LD"] for x in X)))
        print("mean_c - diss_l: range %+.5f..%+.5f (spread %.5f)" % (e.min(), e.max(), np.ptp(e)))
        for k in ("plat_mean_u_minus_ik_l", "plat_mean_u_minus_diss_l", "se_l", "diss_l"):
            v = np.array([x[k] for x in X])
            print("%-26s range %+.5f..%+.5f (spread %.5f)" % (k, v.min(), v.max(), np.ptp(v)))


if __name__ == "__main__":
    main()
