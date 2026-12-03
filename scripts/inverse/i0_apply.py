"""i0_apply.py -- I0.2/I0.3: macroscopic energy balance applied to the 23 production records (D33).

Units: mm, N, N/mm.  Light (a few minutes); run through run_i0.sh apply or on a login node.

    python scripts/inverse/i0_apply.py <resultsdir> [--out <scratch dir>]

Reads <resultsdir>/calibration.json (i0_calibrate.py fit) and nl_elastic.csv, and the records:
    ABAQUS truths   tslid_runs/phase1a_sigc_sweep/sw_*, tslid_runs/phase1b_alpha_sweep/as_*
    tslid.fe check  tslid_runs/solver_S4a/<job>_default_*
Per record and frame (u = RP1 U2, P = RF2):
    l(t)    = C_pchip^{-1}(u / P)          (out-of-range: NaN + flag, counted, never clipped)
    G_inf   = P^2 C'(l) / (2 W)            (C' from the representation chosen in calibration.json)
Simulation-only quantities (G6; interpretation only): a_tip = traction-free point (opening = delta_f,
energy_checks.zone_fronts, D14), sigma_c front, l_cz (energy_checks.check window 'front', D26).
Steady range = the E6 range of energy_checks with window 'front' (D26).
Writes in <resultsdir>:
    i0_records.csv  one row per (solver, job)
    i0_table.csv    the I0.3 table (ABAQUS truths; 21 laws ordered by l_cz/H; tslid values beside)
    i0_pairs.csv    matched pairs (D18 pairs of S4a + every pair with |dP_peak| < 0.5 %)
    i0_series.npz   per ABAQUS record: u, P, l, flag, G_inf, a_tip (for figures)
    i0.pdf / i0.png the I0.3 figure
"""
import argparse
import csv
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from tslid.analysis.energy_balance import Calibration, g_inf  # noqa: E402
from tslid.analysis.energy_checks import check, read_csv, zone_fronts  # noqa: E402
from tslid.laws import AlphaLaw  # noqa: E402

ROOT = "/scratch/negishi/basu56/tslid_runs"
JOBS = ["sw_s21", "sw_s25", "sw_s30", "sw_s35", "sw_s40", "sw_s45", "sw_s50", "sw_s55", "sw_s58",
        "as_s21_am3", "as_s21_am1p5", "as_s21_a0", "as_s21_a1p5", "as_s21_a3", "as_s21_a5", "as_s21_a7",
        "as_s40_am3", "as_s40_am1p5", "as_s40_a0", "as_s40_a1p5", "as_s40_a3", "as_s40_a5", "as_s40_a7"]
DUPS = {"as_s40_a0": "sw_s40", "as_s21_a0": "sw_s21"}          # same law run twice (S4a)
D18_PAIRS = [("sw_s25", "as_s21_am1p5"), ("sw_s25", "as_s40_a5"), ("sw_s25", "as_s40_a7"),
             ("sw_s30", "as_s21_am3"), ("sw_s30", "as_s40_a3")]
FLOOR_P = 4e-4                     # D16: mesh + increment error on P, fraction of P_peak
FLOOR_G = 2 * FLOOR_P              # G ~ P^2


def where(solver, job):
    if solver == "abaqus":
        return os.path.join(ROOT, "phase1a_sigc_sweep" if job.startswith("sw_") else "phase1b_alpha_sweep"), job
    return os.path.join(ROOT, "solver_S4a"), job + "_default"


def slope(x, y):
    return float(np.polyfit(x, y, 1)[0])


def nl_ratio_interp(path):
    """(a, u) -> G_lin / G_NL from the elastic NLGEOM diagnostic (bilinear on the (a, u) grid)."""
    from scipy.interpolate import RegularGridInterpolator
    r = read_csv(path)
    A, U = np.unique(r["a"]), np.unique(r["u"])
    Z = np.full((len(A), len(U)), np.nan)
    for a, u, z in zip(r["a"], r["u"], r["ratio_lin_nl"]):
        Z[np.searchsorted(A, a), np.searchsorted(U, u)] = z
    return RegularGridInterpolator((A, U), Z, bounds_error=False, fill_value=np.nan)


def analyse(cal, solver, job, nl):
    rundir, name = where(solver, job)
    meta = json.load(open(os.path.join(rundir, name + ".json")))
    p = meta["params"]
    law = AlphaLaw(p["K0"], p["sigc"], p["Gc"], p["alpha"])
    W, Gc, a0, L = p["W"], p["Gc"], p["a0"], p["L"]
    r = read_csv(os.path.join(rundir, name + "_response.csv"))
    u, P = r["delta"], r["P"]
    xf, x0 = zone_fronts(rundir, name, p, law)
    n = min(len(u), len(xf))
    if len(u) != len(xf):
        print("NOTE %s %s: %d response rows vs %d profile frames; using the first %d" % (solver, job, len(u), len(xf), n))
    u, P, xf, x0 = u[:n], P[:n], xf[:n], x0[:n]
    ck = check(rundir, name, "front")
    pos = (P > 0) & (u > 0)
    c = np.where(pos, u / np.where(pos, P, 1.0), np.nan)
    ell, flag = cal.inverse(c)
    flag = np.where(pos, flag, 3)                     # 3 = no load yet (u = 0)
    G = g_inf(P, cal.dC(ell), W)
    # windows: analysis window ends where the sigma_c front passes L - 15 (D26); steady = E6 range
    hit = np.nonzero(x0 > L - 15.0)[0]
    iend = hit[0] if len(hit) else n
    before = np.arange(n) < iend
    s = (xf >= a0 + 5.0) & (xf <= L - 15.0) & np.isfinite(x0) & before
    ipk = int(np.argmax(P))
    pre = np.arange(n) < ipk
    out = dict(solver=solver, job=job, sigc=p["sigc"], alpha=p["alpha"], Gc=Gc, l_cz=ck.get("l_cz", np.nan),
               l_cz_H=ck.get("l_cz_H", np.nan), l_ch_H=ck.get("l_ch_H", np.nan), E6_diss_rel=ck.get("diss_rel", np.nan),
               n_frames=n, n_window=int(before.sum()), n_steady=int(s.sum()),
               n_flag_low_window=int(np.sum((flag == -1) & before)), n_flag_high_window=int(np.sum((flag == 1) & before)),
               n_flag_steady=int(np.sum((flag != 0) & s)),
               P_peak=float(P[ipk]), u_peak=float(u[ipk]))
    Gs = G[s & (flag == 0)]
    q = np.percentile(Gs, [10, 50, 90]) / Gc if len(Gs) else [np.nan] * 3
    out.update(plateau_med=float(q[1]), plateau_p10=float(q[0]), plateau_p90=float(q[2]),
               plateau_err_pct=100 * (float(q[1]) - 1.0))
    # independent check: cohesive dissipation rate per unit width vs the traction-free tip (no fit of C)
    D1 = r["ALLDMD"][:n]
    Dt = D1 + r["ALLVD"][:n] + r.get("ALLCD", np.zeros(len(r["P"])))[:n]
    if s.sum() >= 5:
        out["diss_rate_ALLDMD"] = slope(xf[s], D1[s]) / (W * Gc)
        out["diss_rate_total"] = slope(xf[s], Dt[s]) / (W * Gc)
        out["Ginf_over_dissrate"] = out["plateau_med"] / out["diss_rate_total"]
    # initiation estimates at the peak load
    out["G0_a0"] = float(g_inf(P[ipk], cal.dC(np.array([a0]))[0], W) / Gc)
    out["ell_peak"] = float(ell[ipk])
    out["G0_inv"] = float(G[ipk] / Gc)
    out["ell_peak_minus_a0"] = float(ell[ipk] - a0)
    atip_pk = xf[ipk] if np.isfinite(xf[ipk]) else a0          # no traction-free point yet -> notch tip
    out["a_tip_peak"] = float(atip_pk)
    out["dl_eff_peak"] = float(ell[ipk] - atip_pk)
    dl = (ell - xf)[s & (flag == 0)]
    out["dl_eff_steady"] = float(np.median(dl)) if len(dl) else np.nan
    out["dl_eff_steady_p10"] = float(np.percentile(dl, 10)) if len(dl) else np.nan
    out["dl_eff_steady_p90"] = float(np.percentile(dl, 90)) if len(dl) else np.nan
    out["dl_eff_over_lcz"] = out["dl_eff_steady"] / out["l_cz"]
    out["dl_eff_peak_over_lcz"] = out["dl_eff_peak"] / out["l_cz"]
    # pre-peak branch: inversion above a0 is reported, not clipped
    lp = (ell - a0)[pre & (flag == 0)]
    out["prepeak_ell_minus_a0_min"] = float(np.min(lp)) if len(lp) else np.nan
    out["prepeak_ell_minus_a0_max"] = float(np.max(lp)) if len(lp) else np.nan
    half = pre & (P >= 0.5 * P[ipk])
    k = int(np.argmax(half)) if half.any() else ipk
    out["ell_minus_a0_at_half_peak"] = float(ell[k] - a0)
    # geometric-nonlinearity diagnostic (elastic NLGEOM runs): G_lin/G_NL along the path [I]
    if nl is not None:
        rat = nl(np.column_stack([ell, u]))
        rs = rat[s & (flag == 0)]
        out["nl_ratio_steady_med"] = float(np.nanmedian(rs)) if np.isfinite(rs).any() else np.nan
        out["nl_ratio_peak"] = float(rat[ipk])
        out["plateau_med_nlcorr"] = float(np.nanmedian((G / rat)[s & (flag == 0)]) / Gc) if np.isfinite(rs).any() else np.nan
    series = dict(u=u, P=P, ell=ell, flag=flag, G=G, a_tip=xf, x0=x0, steady=s, ipk=ipk)
    return out, series


def pair_rows(recs, solver):
    """Matched pairs: D18 pairs + every pair with |dP_peak| < 0.5 % (duplicate laws excluded)."""
    R = {r["job"]: r for r in recs if r["solver"] == solver}
    laws = [j for j in JOBS if j not in DUPS]
    pairs = set(D18_PAIRS)
    for a, b in itertools.combinations(laws, 2):
        if abs(R[b]["P_peak"] / R[a]["P_peak"] - 1) < 5e-3:
            pairs.add((a, b))
    rows = []
    for a, b in sorted(pairs):
        ra, rb = R[a], R[b]
        row = dict(solver=solver, a=a, b=b, source="D18" if (a, b) in D18_PAIRS else "dP<0.5%",
                   dP_peak=rb["P_peak"] / ra["P_peak"] - 1)
        for k in ("plateau_med", "G0_a0", "G0_inv", "ell_peak"):
            d = rb[k] - ra[k] if k == "ell_peak" else rb[k] / ra[k] - 1
            row["d_" + k] = d
        row["above_floor_plateau"] = abs(row["d_plateau_med"]) > FLOOR_G
        row["above_floor_G0_a0"] = abs(row["d_G0_a0"]) > FLOOR_G
        row["above_floor_G0_inv"] = abs(row["d_G0_inv"]) > FLOOR_G
        row["d_l_cz_H"] = rb["l_cz_H"] - ra["l_cz_H"]
        rows.append(row)
    return rows


def write(rows, path):
    keys = list(rows[0])
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("%.6g" % v if isinstance(v, float) else v) for k, v in r.items()})


def figure(recs, pairs, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 10, "axes.linewidth": 1.0,
                         "xtick.direction": "in", "ytick.direction": "in"})
    R = [r for r in recs if r["solver"] == "abaqus" and r["job"] not in DUPS]
    x = np.array([r["l_cz_H"] for r in R])
    g_a0 = np.array([r["G0_a0"] for r in R])
    g_inv = np.array([r["G0_inv"] for r in R])
    plat = np.array([r["plateau_med"] for r in R])
    fig, ax = plt.subplots(figsize=(11.8 / 2.54 * 1.3, 9.0 / 2.54 * 1.3))
    ax.axhline(1.0, color="#1F7D53", lw=1.8, zorder=1)
    ax.text(0.18, 1.012, r"input $G_c$", color="#1F7D53", fontsize=10)
    ax.plot(x, plat, ls="none", marker="s", ms=4.5, mfc="white", mec="0.45", mew=0.6, zorder=2,
            label=r"plateau $G^\infty$ (median)")
    ax.plot(x, g_inv, ls="none", marker="o", ms=5, mfc="white", mec="black", mew=0.7, zorder=3,
            label=r"$G_0$, $\ell$ from compliance")
    ax.plot(x, g_a0, ls="none", marker="^", ms=5, mfc="black", mec="black", mew=0.6, zorder=3,
            label=r"$G_0$, $\ell = a_0$")
    jx = {r["job"]: r for r in R}
    for pr in pairs:
        if pr["solver"] != "abaqus" or pr["source"] != "D18":
            continue
        a, b = jx[pr["a"]], jx[pr["b"]]
        for key in ("G0_a0", "G0_inv"):
            ax.plot([a["l_cz_H"], b["l_cz_H"]], [a[key], b[key]], color="#E9762B", lw=0.8, ls=":", zorder=1)
    ax.plot([], [], color="#E9762B", lw=0.8, ls=":", label=r"matched-peak pairs (D18)")
    ax.set_xscale("log")
    ax.set_xlabel(r"$\ell_{cz}/H$ (simulation-only)")
    ax.set_ylabel(r"$G/G_c$")
    ax.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax.tick_params(which="both", top=True, right=True)
    fig.tight_layout()
    fig.savefig(path + ".pdf")
    fig.savefig(path + ".png", dpi=220)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("resultsdir")
    ap.add_argument("--out", default=None, help="scratch dir for the full per-frame series of every record")
    o = ap.parse_args()
    cj = json.load(open(os.path.join(o.resultsdir, "calibration.json")))
    cal = Calibration(np.array(cj["a"]), np.array(cj["C"]), cj["Ep"], cj["W"], cj["H"], dmode=cj["dC_choice"])
    nlp = os.path.join(o.resultsdir, "nl_elastic.csv")
    nl = nl_ratio_interp(nlp) if os.path.exists(nlp) else None
    recs, series = [], {}
    for solver in ("abaqus", "tslid"):
        for job in JOBS:
            try:
                r, s = analyse(cal, solver, job, nl)
            except Exception as e:                    # reported, not dropped
                print("FAILED %s %s: %r" % (solver, job, e))
                recs.append(dict(solver=solver, job=job, status="failed: %r" % e))
                continue
            r["status"] = "ok"
            recs.append(r)
            series[(solver, job)] = s
            print("%-6s %-13s lcz/H %.3f plateau %.4f [%.4f %.4f] dissrate %.4f G0(a0) %.3f G0(inv) %.3f "
                  "dl_eff/lcz %.3f flags(win low/high) %d/%d" % (solver, job, r["l_cz_H"], r["plateau_med"],
                  r["plateau_p10"], r["plateau_p90"], r.get("diss_rate_total", np.nan), r["G0_a0"], r["G0_inv"],
                  r["dl_eff_over_lcz"], r["n_flag_low_window"], r["n_flag_high_window"]), flush=True)
    write(recs, os.path.join(o.resultsdir, "i0_records.csv"))
    ok = [r for r in recs if r.get("status") == "ok"]
    # solver agreement (tslid as a check of the ABAQUS truths)
    A = {r["job"]: r for r in ok if r["solver"] == "abaqus"}
    T = {r["job"]: r for r in ok if r["solver"] == "tslid"}
    rows = []
    for j in sorted((j for j in A if j not in DUPS), key=lambda j: A[j]["l_cz_H"]):
        a, t = A[j], T.get(j, {})
        rows.append(dict(job=j, sigc=a["sigc"], alpha=a["alpha"], l_cz_H=a["l_cz_H"],
                         plateau_err_pct=a["plateau_err_pct"], G0_a0=a["G0_a0"], G0_inv=a["G0_inv"],
                         dl_eff_over_lcz=a["dl_eff_over_lcz"], diss_rate_total=a.get("diss_rate_total", np.nan),
                         nl_ratio_steady=a.get("nl_ratio_steady_med", np.nan),
                         plateau_err_pct_nlcorr=100 * (a.get("plateau_med_nlcorr", np.nan) - 1),
                         tslid_plateau_err_pct=t.get("plateau_err_pct", np.nan),
                         tslid_minus_abq_G0_inv=t.get("G0_inv", np.nan) - a["G0_inv"],
                         tslid_minus_abq_G0_a0=t.get("G0_a0", np.nan) - a["G0_a0"]))
    write(rows, os.path.join(o.resultsdir, "i0_table.csv"))
    pairs = pair_rows(ok, "abaqus") + pair_rows(ok, "tslid")
    write(pairs, os.path.join(o.resultsdir, "i0_pairs.csv"))
    np.savez_compressed(os.path.join(o.resultsdir, "i0_series.npz"),
                        **{"%s__%s" % (j, k): np.asarray(v, np.float32 if k not in ("flag", "steady", "ipk") else None)
                           for (sv, j), s in series.items() if sv == "abaqus" for k, v in s.items()})
    if o.out:
        os.makedirs(o.out, exist_ok=True)
        np.savez_compressed(os.path.join(o.out, "i0_series_all.npz"),
                            **{"%s__%s__%s" % (sv, j, k): np.asarray(v) for (sv, j), s in series.items()
                               for k, v in s.items()})
    figure(ok, pairs, os.path.join(o.resultsdir, "i0"))
    print("wrote", o.resultsdir)


if __name__ == "__main__":
    main()
