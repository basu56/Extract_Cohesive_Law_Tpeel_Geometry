"""i0_sensitivity.py -- I0 sensitivity rows of the README (review round 1/2).  Light.

    python scripts/inverse/i0_sensitivity.py <resultsdir> <series_all.npz>

Per ABAQUS record, writes <resultsdir>/i0_sensitivity.csv:
    plateau            median G_inf / G_c over the steady range (pchip C', as in i0_apply.py)
    plateau_spline     same with C' from a not-a-knot cubic spline of the calibration table
    NL_factor_all      median of the method/elastic NLGEOM ratio at (l_LD, u) over the steady range
    NL_factor_lt54     same, restricted to l_LD < 54 mm
    frac_ge54          fraction of steady frames with l_LD >= 54
    plateau_NL_all / plateau_NL_lt54   plateau divided frame by frame by the ratio (all / l_LD < 54)
    n_above_C66        frames with u/P > C(66) (anywhere in the record)
and prints C'(18) from the spline vs the pchip (end-point uncertainty of G0(a0)).
<series_all.npz> is written by i0_apply.py --out (scratch).
"""
import csv
import json
import os
import sys

import numpy as np
from scipy.interpolate import CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from i0_apply import LargeDisp  # noqa: E402
from tslid.analysis.energy_balance import Calibration, g_inf  # noqa: E402


def main():
    R, Z = sys.argv[1], sys.argv[2]
    cj = json.load(open(os.path.join(R, "calibration.json")))
    a, C = np.array(cj["a"]), np.array(cj["C"])
    cal = Calibration(a, C, cj["Ep"], cj["W"], cj["H"])
    dcs = CubicSpline(a, C, bc_type="not-a-knot").derivative()
    print("C'(18): pchip %.5e spline %.5e rel %+.4f" % (cal.dC_pchip(18.0), dcs(18.0), dcs(18.0) / cal.dC_pchip(18.0) - 1))
    ld = LargeDisp(os.path.join(R, "calibration_secant.csv"), os.path.join(R, "nl_elastic.csv"))
    z = np.load(Z)
    jobs = sorted({k.split("__")[1] for k in z.files if k.startswith("abaqus__")})
    rows = []
    for j in jobs:
        g = lambda k: z["abaqus__%s__%s" % (j, k)]  # noqa: E731
        u, P, ell, fl, G, lld = g("u"), g("P"), g("ell"), g("flag"), g("G"), g("ell_ld")
        s = g("steady").astype(bool)
        ok = s & (fl == 0)
        Gc, W = 0.4, cj["W"]
        rat = ld.method_ratio(lld, u)
        lt = s & (lld < 54)
        rows.append(dict(job=j, plateau=np.median(G[ok]) / Gc,
                         plateau_spline=np.median(g_inf(P, dcs(ell), W)[ok]) / Gc,
                         NL_factor_all=np.nanmedian(rat[s]), NL_factor_lt54=np.nanmedian(rat[lt]),
                         frac_ge54=float(np.mean(lld[s] >= 54)),
                         plateau_NL_all=np.nanmedian((G / rat)[ok]) / Gc,
                         plateau_NL_lt54=np.nanmedian((G / rat)[lt & (fl == 0)]) / Gc,
                         n_above_C66=int(np.sum(fl == 1))))
    with open(os.path.join(R, "i0_sensitivity.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: ("%.6g" % v if isinstance(v, float) else v) for k, v in r.items()})
    d = lambda k1, k2: max(abs(r[k1] - r[k2]) for r in rows)  # noqa: E731
    print("max |plateau spline - pchip| %.2e" % d("plateau_spline", "plateau"))
    print("max |NL factor lt54 - all| %.2e; max |plateau_NL lt54 - all| %.2e" % (d("NL_factor_lt54", "NL_factor_all"), d("plateau_NL_lt54", "plateau_NL_all")))
    print("NL factor range %.5f %.5f; above C66 %d..%d" % (min(r["NL_factor_all"] for r in rows), max(r["NL_factor_all"] for r in rows),
          min(r["n_above_C66"] for r in rows), max(r["n_above_C66"] for r in rows)))


if __name__ == "__main__":
    main()
