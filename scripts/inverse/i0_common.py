"""i0_common.py -- I0 (D33, user decision 1): plateau of every law over one common inverted-length
interval.  Existing outputs only; light.

    python scripts/inverse/i0_common.py <resultsdir> <series_all.npz>

Per solver, over the 21 laws (the two a0 repeats as_s40_a0 / as_s21_a0 excluded, as i0_pointA.py):
    [l1, l2]       = intersection of all laws' steady ranges in l_inv (D26 window, flag 0):
                     l1 = max over laws of min l_inv, l2 = min over laws of max l_inv
    plat_common    = median G_inf / G_c over the steady frames with l_inv in [l1, l2]
    plat_common_c  = same, divided frame by frame by the NLGEOM method/elastic ratio at (l_LD, u)
                     (as plateau_med_over_NL_ratio in i0_apply.py)
    plat_full_c    = plateau_med_over_NL_ratio of i0_records.csv (each law's own steady range)
    n_common       = frames used
Because every law is evaluated at the same l, a C'(l) error of the calibration is common to all laws
and cancels in the law-to-law spread (up to the different distribution of frames within [l1, l2]).
Writes <resultsdir>/i0_common.csv and prints the spreads.
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from i0_apply import LargeDisp  # noqa: E402

GC = 0.4
EXCL = ("as_s40_a0", "as_s21_a0")


def main():
    R, Z = sys.argv[1], sys.argv[2]
    z = np.load(Z)
    recs = {(x["solver"], x["job"]): x for x in csv.DictReader(open(os.path.join(R, "i0_records.csv")))}
    ld = LargeDisp(os.path.join(R, "calibration_secant.csv"), os.path.join(R, "nl_elastic.csv"))
    rows = []
    for sv in ("abaqus", "tslid"):
        jobs = sorted(j for (s, j) in recs if s == sv and j not in EXCL)
        D = {}
        for j in jobs:
            g = lambda k: z["%s__%s__%s" % (sv, j, k)]  # noqa: E731
            ok = g("steady").astype(bool) & (g("flag") == 0)
            D[j] = dict(ell=g("ell"), G=g("G"), ok=ok, rat=ld.method_ratio(g("ell_ld"), g("u")))
        l1 = max(float(D[j]["ell"][D[j]["ok"]].min()) for j in jobs)
        l2 = min(float(D[j]["ell"][D[j]["ok"]].max()) for j in jobs)
        for j in jobs:
            d = D[j]
            m = d["ok"] & (d["ell"] >= l1) & (d["ell"] <= l2)
            rows.append(dict(solver=sv, job=j, l_cz_H=float(recs[(sv, j)]["l_cz_H"]), l1=l1, l2=l2,
                             n_common=int(m.sum()), n_steady=int(d["ok"].sum()),
                             plat_common=float(np.median(d["G"][m])) / GC,
                             plat_common_c=float(np.nanmedian((d["G"] / d["rat"])[m])) / GC,
                             plat_full_c=float(recs[(sv, j)]["plateau_med_over_NL_ratio"]),
                             ell_steady_min=float(d["ell"][d["ok"]].min()),
                             ell_steady_max=float(d["ell"][d["ok"]].max())))
    with open(os.path.join(R, "i0_common.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        for x in rows:
            w.writerow({k: ("%.6g" % v if isinstance(v, float) else v) for k, v in x.items()})
    for sv in ("abaqus", "tslid"):
        X = sorted((x for x in rows if x["solver"] == sv), key=lambda x: x["l_cz_H"])
        print("== %s: common l_inv interval [%.3f, %.3f] mm; frames %d..%d" % (
            sv, X[0]["l1"], X[0]["l2"], min(x["n_common"] for x in X), max(x["n_common"] for x in X)))
        for x in X:
            print("%-13s lcz/H %.3f steady l %.2f..%.2f n %3d | full_c %.5f common_c %.5f common %.5f" % (
                x["job"], x["l_cz_H"], x["ell_steady_min"], x["ell_steady_max"], x["n_common"],
                x["plat_full_c"], x["plat_common_c"], x["plat_common"]))
        for k in ("plat_full_c", "plat_common_c", "plat_common"):
            v = np.array([x[k] for x in X])
            print("%-14s range %.5f..%.5f spread %.5f" % (k, v.min(), v.max(), np.ptp(v)))
        lc = np.array([x["l_cz_H"] for x in X])
        v = np.array([x["plat_common_c"] for x in X])
        print("corr(l_cz/H, plat_common_c) %.3f" % np.corrcoef(lc, v)[0, 1])


if __name__ == "__main__":
    main()
