"""o1_analyze.py -- O1 Part A analysis: notch-tip J vs the law's work density (D34).

Units: mm, N, MPa; J, R in N/mm; c = R/P^2 in 1/(N mm); delta* in mm (reported also in um).

    python scripts/inverse/o1_analyze.py <runs root> <results dir> [--abq <dir of *_abq.csv>]

Inputs (scratch): <root>/laws/<job>_o1.csv (+ TPeelWriter outputs), <root>/a1/i0_cal_a018_o1.csv (elastic
calibration deck), tslid_runs/solver_S4a/<job>_default_jax.csv (reproduction check).
Definitions (O1 PLAN.md):
    PsW     = -(P/W) sin(theta1)                     load-face term (measurable: P, theta1)
    J_bnd   = J_A1 (EDI, strip 17-18 mm)             = PsW + R_leg + R_taper   (simulation-only)
    J_tip   = Phi(delta_m*(a0)) - Phi(delta(L))      law work density at a0 minus the far end
    R       = J_bnd - PsW; R_leg = J_B3 - PsW; R_taper = J_A1 - J_B3; face-integral checks F_*
    c       = R / P^2; c_el(theta1) from the elastic deck
    J_meas  = PsW + c_el(theta1) P^2                 (measurable P, theta1 + one elastic calibration)
Window (D26 'front', as energy_checks.py): until the sigma_c front passes L - 15 mm (simulation-only, used to
cut the record end where the zone reaches x = L; reported separately, not dropped).
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
from tslid.analysis.energy_checks import check, zone_fronts  # noqa: E402
from tslid.analysis.notch_j import inverse_work_density, work_density  # noqa: E402
from tslid.laws import AlphaLaw  # noqa: E402

LAWS = ["sw_s21", "sw_s25", "sw_s30", "sw_s35", "sw_s40", "sw_s45", "sw_s50", "sw_s55", "sw_s58",
        "as_s21_am3", "as_s21_am1p5", "as_s21_a1p5", "as_s21_a3", "as_s21_a5", "as_s21_a7",
        "as_s40_am3", "as_s40_am1p5", "as_s40_a1p5", "as_s40_a3", "as_s40_a5", "as_s40_a7"]
FIG_LAWS = [("as_s21_am3", r"$\sigma_c$ 21, $\alpha$ −3", "#1f5fa8", "-"),
            ("sw_s40", r"$\sigma_c$ 40, $\alpha$ 0", "black", "--"),
            ("as_s40_a7", r"$\sigma_c$ 40, $\alpha$ 7", "#c0392b", ":")]
S4A = "/scratch/negishi/basu56/tslid_runs/solver_S4a"


def read(path):
    with open(path) as fh:
        rows = list(csv.DictReader(fh))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def first_cross(x, y, level):
    """x at the first crossing y >= level (linear interpolation), nan if never."""
    i = np.nonzero(y >= level)[0]
    if len(i) == 0:
        return np.nan
    k = i[0]
    if k == 0:
        return float(x[0])
    return float(x[k - 1] + (level - y[k - 1]) / (y[k] - y[k - 1]) * (x[k] - x[k - 1]))


def calibration(root):
    e = read(os.path.join(root, "a1", "i0_cal_a018_o1.csv"))
    m = e["P"] > 0
    th, c = e["theta1"][m], (e["J_A1"][m] - e["PsW"][m]) / e["P"][m] ** 2
    o = np.argsort(th)
    return dict(theta=th[o], c=c[o], c0=float(c[np.argmin(np.abs(th))]), rows=e)


def c_el(cal, th):
    return np.interp(th, cal["theta"], cal["c"])            # theta1 < 0; table covers 0 .. -0.115 rad


def analyse(root, job, cal, abq_dir=None):
    d = os.path.join(root, "laws")
    r = read(os.path.join(d, f"{job}_o1.csv"))
    meta = json.load(open(os.path.join(d, f"{job}_o1_meta.json")))
    p, lp = meta["params"], meta["law"]
    K0, sigc, Gc, alpha = lp["K0"], lp["sigc"], lp["Gc"], lp["alpha"]
    law = AlphaLaw(K0, sigc, Gc, alpha)
    d0, df = law.d0, law.df
    W = p["W"]
    _, x0 = zone_fronts(d, f"{job}_o1", p, law)
    if len(x0) != len(r["P"]):
        raise SystemExit(f"{job}: profiles ({len(x0)}) and o1 rows ({len(r['P'])}) differ")
    hit = np.nonzero(x0 > p["L"] - 15.0)[0]
    win = np.arange(len(x0)) < (hit[0] if len(hit) else len(x0))
    ipk = int(np.argmax(r["P"]))
    Ppk = r["P"][ipk]
    out = dict(job=job, sigc=sigc, alpha=alpha, Gc=Gc, d0_um=1e3 * d0, df_um=1e3 * df,
               rows=len(r["P"]), rows_window=int(win.sum()), complete=bool(meta.get("complete")),
               increments=meta.get("increments"), cutbacks=meta.get("cutbacks"), wall=meta.get("wall"),
               P_peak=Ppk, delta_peak=r["delta"][ipk])
    # reproduction of S4a (same code and settings)
    s = read(os.path.join(S4A, f"{job}_default_jax.csv"))
    if len(s["P"]) == len(r["P"]) and np.allclose(s["time"], r["time"], rtol=0, atol=1e-12 * s["time"][-1]):
        out["s4a_same_increments"] = True
        out["s4a_max_dP"] = float(np.abs(s["P"] - r["P"]).max() / Ppk)
    else:
        out["s4a_same_increments"] = False
        out["s4a_max_dP"] = float(np.abs(np.interp(s["delta"], r["delta"], r["P"]) - s["P"]).max() / Ppk)
    # G3 energy, D26 window (E4/E5/E6 of energy_checks.py, unchanged)
    ec = check(d, f"{job}_o1", window="front")
    out.update(E4=ec.get("E_bal"), E5=ec.get("vd_rel"), E6=ec.get("diss_rel"),
               pass_E4=ec.get("pass_E4"), pass_E5=ec.get("pass_E5"), pass_E6=ec.get("pass_E6"))
    # item 1: path independence
    Jb, Jt = r["J_A1"], r["tip_phi"] - r["end_phi"]
    e1 = (Jb - Jt) / Gc
    out.update(item1_max_win=float(np.abs(e1[win]).max()), item1_max_full=float(np.abs(e1).max()),
               item1_at_max_win_delta=float(r["delta"][win][np.argmax(np.abs(e1[win]))]),
               item1_mean_win=float(e1[win].mean()),
               end_phi_max_win=float(r["end_phi"][win].max() / Gc))
    A = np.stack([r[f"J_A{i}"] for i in range(1, 5)])
    B = np.stack([r[f"J_B{i}"] for i in range(1, 5)])
    out["stripA_spread"] = float((A.max(0) - A.min(0))[win].max() / Gc)
    out["stripB_spread"] = float((B.max(0) - B.min(0))[win].max() / Gc)
    out["tipwork_minus_phi"] = float(((r["tip_work"] - r["tip_phi"]) / Gc)[win].max())
    out["tipwork_minus_phi_min"] = float(((r["tip_work"] - r["tip_phi"]) / Gc)[win].min())
    failed = (r["tip_dm"] >= df) & win
    out["n_steady"] = int(failed.sum())
    if failed.any():
        out.update(plateau_mean=float(Jb[failed].mean() / Gc), plateau_min=float(Jb[failed].min() / Gc),
                   plateau_max=float(Jb[failed].max() / Gc))
    # item 2: R terms, decomposition, R / P^2
    Rl, Rt = r["J_B3"] - r["PsW"], r["J_A1"] - r["J_B3"]
    R = Jb - r["PsW"]
    Fl, Ft = r["F_leg_x0"] + r["F_leg_xH"], r["F_taper"]
    out.update(Rleg_face_err=float(np.abs(Rl - Fl)[win].max() / Gc), Rtaper_face_err=float(np.abs(Rt - Ft)[win].max() / Gc),
               F_end_max=float(np.abs(r["F_end"][win]).max() / Gc))
    ld = (r["P"] > 0.2 * Ppk) & win
    c = np.where(r["P"] > 0, R / np.maximum(r["P"], 1e-300) ** 2, np.nan)
    cr = c / c_el(cal, r["theta1"])
    out.update(R_over_J_min=float((R / Jb)[ld].min()), R_over_J_max=float((R / Jb)[ld].max()),
               Rtaper_over_J=float(np.median((Rt / Jb)[ld])), Rleg_over_J=float(np.median((Rl / Jb)[ld])),
               c_ratio_min=float(cr[ld].min()), c_ratio_max=float(cr[ld].max()))
    Jm = r["PsW"] + c_el(cal, r["theta1"]) * r["P"] ** 2
    em = (Jm - Jt) / Gc
    out.update(Jmeas_max_win=float(np.abs(em[win]).max()), Jmeas_mean_steady=float(em[failed].mean()) if failed.any() else np.nan,
               PsW_only_max_win=float(np.abs((r["PsW"] - Jt) / Gc)[win].max()))
    Jc = r["PsW"] + cal["c0"] * r["P"] ** 2                  # constant (theta1 -> 0) calibration
    out["Jconst_max_win"] = float(np.abs((Jc - Jt) / Gc)[win].max())
    # item 3: mode mixity at a0 (rows with dn > d0/10)
    ok = (r["tip_dn"] > 0.1 * d0) & win
    pre, post = ok & (np.arange(len(ok)) <= ipk), ok & (np.arange(len(ok)) > ipk)
    rat = np.abs(r["tip_ds"] / np.where(ok, r["tip_dn"], 1.0))
    jrat = np.abs(r["tip_jump_x"] / np.where(ok, r["tip_jump_y"], 1.0))
    alive = post & (r["tip_D"] < 1.0)
    out.update(mix_pre=float(rat[pre].max()) if pre.any() else np.nan, mix_post=float(rat[post].max()) if post.any() else np.nan,
               mix_post_alive=float(rat[alive].max()) if alive.any() else np.nan,
               mix_at_peak=float(rat[ipk]), jump_mix_pre=float(jrat[pre].max()) if pre.any() else np.nan,
               jump_mix_post=float(jrat[post].max()) if post.any() else np.nan,
               ds_sign_pre=float(np.sign(r["tip_ds"][pre]).mean()) if pre.any() else np.nan)
    # item 4: delta* at first J >= 0.995 Gc
    W995 = inverse_work_density(0.995, K0, sigc, Gc, alpha)
    out["W995_over_df"] = W995 / df
    for name, J in (("bnd", Jb), ("meas", Jm), ("tip", Jt)):
        out[f"dstar995_{name}_over_df"] = first_cross(r["tip_dm"], np.where(win, J, -np.inf), 0.995 * Gc) / df
    out["dn995_bnd_over_df"] = first_cross(r["tip_dn"], np.where(win, Jb, -np.inf), 0.995 * Gc) / df
    out["jump995_bnd_over_df"] = first_cross(r["tip_jump_y"], np.where(win, Jb, -np.inf), 0.995 * Gc) / df
    # option C (decision 2026-12-04-06): jump decomposition, same window and mask as item 3
    jp = os.path.join(d, f"{job}_o1_jdec.csv")
    if os.path.exists(jp):
        j = read(jp)
        if len(j["jx"]) != len(r["P"]):
            raise SystemExit(f"{job}: jdec rows differ")
        out["C_jump_vs_csv"] = float(max(np.abs(j["jx"] - r["tip_jump_x"]).max(), np.abs(j["jy"] - r["tip_jump_y"]).max()))
        out["C_seg_identity"] = float(max(np.abs(j["s_seg"] - r["tip_ds"]).max(), np.abs(j["n_seg"] - r["tip_dn"]).max()))
        for e in ("ad", "face"):
            ratio = np.abs(j["s_" + e] / np.where(ok, j["n_" + e], 1.0))
            dev = np.abs(j["s_" + e] - r["tip_ds"]) / np.where(ok, r["tip_dn"], 1.0)
            out[f"C_mix_{e}_pre"] = float(ratio[pre].max()) if pre.any() else np.nan
            out[f"C_mix_{e}_post"] = float(ratio[post].max()) if post.any() else np.nan
            out[f"C_dev_{e}_max"] = float(dev[ok].max()) if ok.any() else np.nan
        kin = (0.4 * j["phi_ad"]) / np.where(ok, -r["tip_jump_x"], 1.0)
        out["C_kinfrac_ad_median"] = float(np.median(kin[ok])) if ok.any() else np.nan
        out["C_phi_ad_minus_seg_max"] = float(np.abs(j["phi_ad"] - j["phi_seg"])[ok].max()) if ok.any() else np.nan
        out["C_phi_seg_range"] = f"{j['phi_seg'][win].min():.4g}..{j['phi_seg'][win].max():.4g}"
        lf = r["P"] > 0.2 * Ppk
        out["loadface_flux_rel_max"] = float(np.abs(j["flux_load"] / r["PsW"] - 1)[lf & win].max())
    # A3: ABAQUS truth, measurables (decision 2026-12-04-06; PLAN addendum)
    if abq_dir:
        ap = os.path.join(abq_dir, f"{job}_abq.csv")
        if os.path.exists(ap):
            out.update(abq_compare(read(ap), r, win, W, d0))
        else:
            out["abq_missing"] = True
    return out, dict(r=r, Jb=Jb, Jt=Jt, Jm=Jm, win=win, law=(K0, sigc, Gc, alpha), df=df, d0=d0)


def abq_compare(a, r, win, W, d0):
    """A3: tslid record interpolated in time onto the ABAQUS frames inside the window (t <= window end).
    Metric max |diff| / max |value| (relative to the ABAQUS window maximum).  ip1 is the a0 node of the first
    COH2D4 element (nodal integration)."""
    tend = r["time"][win][-1]
    k = (a["time"] <= tend) & (a["time"] > 0) & np.isfinite(a["eLE22_ip1"])
    t = a["time"][k]
    ip = lambda key: np.interp(t, r["time"], r[key])                               # noqa: E731
    o = {"abq_frames_win": int(k.sum())}

    def rel(x_abq, x_ts, name, scale=None):
        s = np.abs(x_abq).max() if scale is None else scale
        o["A3_" + name] = float(np.abs(x_abq - x_ts).max() / s)
    rel(a["P"][k], ip("P"), "P")
    rel(a["UR3"][k], ip("theta1"), "theta1")
    rel(a["th_face"][k], a["UR3"][k], "thface_vs_UR3")
    rel(a["eLE22_ip1"][k], ip("tip_dn"), "dn")
    rel(np.log1p(ip("tip_dn")), a["eLE22_ip1"][k], "dn_if_LE_is_log")
    rel(a["eLE12_ip1"][k], ip("tip_ds"), "ds_over_dnmax", scale=np.abs(a["eLE22_ip1"][k]).max())
    rel(a["jx"][k], ip("tip_jump_x"), "jx")
    rel(a["jy"][k], ip("tip_jump_y"), "jy")
    rel(-a["P"][k] * np.sin(a["UR3"][k]) / W, ip("PsW"), "PsW")
    rel(a["sS22_ip1"][k], ip("tip_tn"), "tn")
    dnk = a["eLE22_ip1"][k]
    m = dnk > 0.1 * d0                                                              # same mask as item 3
    o["A3_abq_jump_mix_max"] = float(np.abs(a["jx"][k][m] / a["jy"][k][m]).max()) if m.any() else np.nan
    o["A3_abq_coh_mix_max"] = float(np.abs(a["eLE12_ip1"][k][m] / dnk[m]).max()) if m.any() else np.nan
    return o


def figure(curves, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 10, "axes.linewidth": 1.0,
                         "xtick.direction": "in", "ytick.direction": "in"})
    fig, ax = plt.subplots(figsize=(12 / 2.54 * 1.2, 8.5 / 2.54 * 1.2))
    for job, lab, col, ls in FIG_LAWS:
        c = curves[job]
        K0, sigc, Gc, alpha = c["law"]
        dd = np.linspace(0, 1.15 * c["df"], 600)
        ax.plot(1e3 * dd, work_density(dd, K0, sigc, Gc, alpha) / Gc, color=col, ls=ls, lw=1.4, zorder=1)
        r, w = c["r"], c["win"]
        dm = r["tip_dm"]
        sel = w & (dm <= 1.15 * c["df"])
        idx = np.nonzero(sel)[0]
        # markers spaced evenly in delta* (the record is dense in time, not in delta*)
        keep, last = [], -1.0
        for i in idx:
            if dm[i] - last >= 0.018 * c["df"]:
                keep.append(i)
                last = dm[i]
        keep = np.array(keep)
        ax.plot(1e3 * dm[keep], c["Jb"][keep] / Gc, ls="none", marker="o", ms=4.2, mfc="white", mec=col, mew=0.8, zorder=3)
        ax.plot(1e3 * dm[keep], c["Jm"][keep] / Gc, ls="none", marker="x", ms=3.6, mec=col, mew=0.7, zorder=2)
        j = np.argmin(np.abs(dd - 0.55 * c["df"]))
        lab2 = lab + "\n" + r"$\delta_0$ %.1f, $\delta_c=\delta_f$ %.0f µm" % (1e3 * c["d0"], 1e3 * c["df"])
        ax.annotate(lab2, (1e3 * dd[j], work_density(dd[j], K0, sigc, Gc, alpha) / Gc), xytext=(6, -18),
                    textcoords="offset points", color=col, fontsize=7.5)
        ax.axvline(1e3 * c["df"], color=col, ls=ls, lw=0.6, alpha=0.6, zorder=0)
    ax.plot([], [], ls="-", color="0.3", lw=1.4, label=r"law: $\Phi(\delta^*)=\int_0^{\delta^*}\sigma\,d\delta$ (known law)")
    ax.plot([], [], ls="none", marker="o", mfc="white", mec="0.3", label=r"$J$ from the boundary (EDI; simulation-only)")
    ax.plot([], [], ls="none", marker="x", mec="0.3",
            label=r"$-(P/W)\sin\theta_1 + c_{el}(\theta_1)P^2$ (model-based elastic calibration)")
    ax.set_title(r"T-peel, $a_0$ = 18 mm, tslid.fe, D26 window; thin lines: $\delta_f$", fontsize=8)
    ax.set_xlabel(r"cohesive separation at the notch tip $\delta_m^*(a_0)$ (µm)")
    ax.set_ylabel(r"$J/G_c$")
    ax.set_ylim(0, 1.1)
    ax.set_xlim(0, None)
    ax.tick_params(which="both", top=True, right=True)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(path + ".pdf")
    fig.savefig(path + ".png", dpi=220)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("res")
    ap.add_argument("--abq", default=None, help="directory of <job>_abq.csv (A3)")
    a = ap.parse_args()
    os.makedirs(a.res, exist_ok=True)
    cal = calibration(a.root)
    rows, curves = [], {}
    for job in LAWS:
        try:
            o, c = analyse(a.root, job, cal, a.abq)
        except FileNotFoundError as e:
            print(f"{job}: missing ({e})")
            continue
        rows.append(o)
        curves[job] = c
    keys = list(rows[0])
    for o in rows:
        keys += [k for k in o if k not in keys]
    with open(os.path.join(a.res, "o1_summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for o in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in o.items()})
    e = cal["rows"]
    with open(os.path.join(a.res, "o1_calibration.csv"), "w", newline="") as fh:
        fh.write("delta,P,theta1,PsW,J_A1,J_B3,R,c\n")
        for i in range(len(e["P"])):
            if e["P"][i] <= 0:
                continue
            R = e["J_A1"][i] - e["PsW"][i]
            fh.write("%.10g,%.10g,%.10g,%.10g,%.10g,%.10g,%.10g,%.10g\n" % (e["delta"][i], e["P"][i], e["theta1"][i], e["PsW"][i],
                                                                            e["J_A1"][i], e["J_B3"][i], R, R / e["P"][i] ** 2))
    if all(j in curves for j, *_ in FIG_LAWS):
        figure(curves, os.path.join(a.res, "o1_J_delta"))
    # compact per-law records for the README / Part B: binned is not needed (small)
    for job, c in curves.items():
        r = c["r"]
        np.savez_compressed(os.path.join(a.res, "records", f"{job}_o1_rec.npz") if os.path.isdir(os.path.join(a.res, "records"))
                            else os.devnull,
                            **{k: r[k] for k in ("time", "delta", "P", "theta1", "PsW", "J_A1", "J_B3", "tip_dn", "tip_ds",
                                                 "tip_jump_x", "tip_jump_y", "tip_dm", "tip_phi", "end_phi", "tip_D")})
    print(json.dumps({k: rows[0][k] for k in rows[0]}, indent=1, default=str))


if __name__ == "__main__":
    main()
