"""i1a_analysis.py -- I1a tables and figure: multi-start recovery, measured vs predicted solver-mismatch bias.
Light.

Units: theta = (ln sigc, ln Gc, alpha).
    python scripts/inverse/i1a_analysis.py <rundir> [outdir=results/inverse/I1_parametric]

Inputs: <rundir>/<case>_<window>_s<k>.json (i1a_invert.py, 8 starts per case and window) and
<case>_full_truth.json/.npz (model and binned Jacobian at the truth, both windows).
- Starts: converged theta_hat, J, evaluations, reason, wall; "stalled" = xtol stop with final mu > 1
  (damping-limited, not a stationary point).  Each start is classified (status): "best" (within 1e-3 of
  the lowest-J start in every parameter), "converged_elsewhere" (a clean xtol/ftol stop elsewhere: a
  second minimum), "stalled_elsewhere", or "budget" (30 evaluations used, not at the best minimum; the
  relative J decrease of the last accepted step is reported to show whether it was still descending).
  Misfit as RMS residual / P_peak (independent of the assumed s) and chi2 per bin at s = 1e-3 and 1e-4
  P_peak (assumed noise levels).
- G2 on every logged iterate (accepted or not): phi_e = sigc^2/(2 K0 Gc) <= 1/2, box bounds; count of
  iterates on the E2 cap (projection = "step back", D31) and on each box bound.  Minima: starts are grouped with the
  lowest-J start if every parameter agrees to 1e-3 (D31); other groups are reported as distinct minima.
- Bias (D31 I1a.4): measured d_theta = theta_hat(best start) - theta_true; predicted
  d_theta_pred = (S^T S)^-1 S^T (y_ABAQUS - y_ours(theta_true)), S the binned Jacobian at the truth.
  Gate per parameter: |meas - pred| <= 0.2 |pred|, or |meas| and |pred| both <= 1e-4.
  For scale: the Cramer-Rao sd at s = 1e-3 P_peak (assumed noise) from the same S.
- Cost: core-hours of the whole array (wall_total per start + truth evaluations; one thread each).
Writes i1a_starts.csv, i1a_bias.csv, i1a_g2.csv, i1a.png/.pdf, i1a_bias.png/.pdf.
"""
import csv
import glob
import json
import os
import sys

import numpy as np

RUN = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else "results/inverse/I1_parametric"
os.makedirs(OUT, exist_ok=True)
NAMES = ["ln_sigc", "ln_Gc", "alpha"]
CASES = ["sw_s40", "as_s40_a7", "sw_s21", "as_s21_am3"]
C = ["#2a78d6", "#eb6834", "#1baf7a", "#8a5cd1", "#d1495b", "#6b6b6b", "#e3a21a", "#3cb4c4"]


def write(rows, name):
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(os.path.join(OUT, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.8g}" if isinstance(v, (float, np.floating)) else v) for k, v in r.items()})
    for r in rows:
        print(name, {k: (f"{v:.4g}" if isinstance(v, (float, np.floating)) else v) for k, v in r.items()})


def _stalled(r):
    """An xtol stop reached only because the damping became huge (the last step is tiny because mu is,
    not because the gradient vanished): seen in the third smoke run (full window, mu 3.7e9).  Flagged,
    not counted as converged."""
    return bool(r["reason"].startswith("xtol") and r["log"][-1]["mu"] > 1.0)


def g2(r):
    """G2 over every logged iterate of one start.  K0 from the run's deck JSON (8500 MPa/mm, D9; an
    assumed physical input E_a/t, D32)."""
    dj = r["deck"][:-4] + ".json"
    K0 = float(json.load(open(dj))["params"]["K0"]) if os.path.exists(dj) else 8500.0
    lo, hi = np.array(r["bounds_lo"]), np.array(r["bounds_hi"])
    T = np.array([e["theta"] for e in r["log"]])
    phi = np.exp(2 * T[:, 0]) / (2 * K0 * np.exp(T[:, 1]))
    cap = 0.5 * (np.log(K0) + T[:, 1]) - T[:, 0]
    return dict(K0=K0, n_iterates=len(T), phi_e_max=float(phi.max()), g2_admissible=bool(np.all(phi <= 0.5 + 1e-12)),
                in_box=bool(np.all((T >= lo - 1e-12) & (T <= hi + 1e-12))), n_on_E2_cap=int(np.sum(cap < 1e-8)),
                n_alpha_lo=int(np.sum(T[:, 2] <= lo[2] + 1e-12)), n_alpha_hi=int(np.sum(T[:, 2] >= hi[2] - 1e-12)),
                n_sigc_bound=int(np.sum((T[:, 0] <= lo[0] + 1e-12) | (T[:, 0] >= hi[0] - 1e-12))),
                n_Gc_bound=int(np.sum((T[:, 1] <= lo[1] + 1e-12) | (T[:, 1] >= hi[1] - 1e-12))),
                n_failed_forward=int(sum(1 for e in r["log"] if e.get("ok") is False)))


def last_rel_decrease(r):
    J = [e["J"] for e in r["log"] if e["accepted"] and e["J"] is not None]
    return (J[-2] - J[-1]) / J[-2] if len(J) >= 2 else np.nan


def theta_of(t):
    return np.array([np.log(t["sigc"]), np.log(t["Gc"]), t["alpha"]])


starts, bias, runs, g2rows = [], [], {}, []
core_s = 0.0
for case in CASES:
    tj = os.path.join(RUN, f"{case}_full_truth.json")
    tz = os.path.join(RUN, f"{case}_full_truth.npz")
    Z = np.load(tz) if os.path.exists(tz) else None
    if os.path.exists(tj):
        core_s += json.load(open(tj))["wall"]
    for win in ("prepeak", "full"):
        R = []
        for f in sorted(glob.glob(os.path.join(RUN, f"{case}_{win}_s*.json"))):
            r = json.load(open(f))
            if not r.get("done"):
                starts.append(dict(case=case, window=win, start=r["tag"].split("_s")[-1], done=False,
                                   evaluations=len(r.get("log", []))))
                continue
            R.append(r)
            core_s += r["wall_total"]
            g2rows.append(dict(case=case, window=win, start=r["tag"].split("_s")[-1], **g2(r)))
        if not R:
            continue
        tt = theta_of(R[0]["truth"])
        best = min(R, key=lambda r: r["J"])
        tb = np.array(best["theta_hat"])
        groups = []
        for r in sorted(R, key=lambda r: r["J"]):
            th = np.array(r["theta_hat"])
            for gi, g in enumerate(groups):
                if np.all(np.abs(th - g) <= 1e-3):
                    r["_min"] = gi
                    break
            else:
                groups.append(th)
                r["_min"] = len(groups) - 1
        runs[(case, win)] = R
        for r in R:
            th = np.array(r["theta_hat"])
            if r["_min"] == 0:
                status = "best"
            elif r["converged"] and not _stalled(r):
                status = "converged_elsewhere"
            elif _stalled(r):
                status = "stalled_elsewhere"
            else:
                status = "budget"
            n = r["bins"]
            row = dict(case=case, window=win, start=r["tag"].split("_s")[-1], done=True, minimum=r["_min"],
                       status=status, rms_res_rel=r["s_rel"] * np.sqrt(2 * r["J"] / n),
                       chi2_bin_s1e3=2 * r["J"] / n * (r["s_rel"] / 1e-3) ** 2,
                       chi2_bin_s1e4=2 * r["J"] / n * (r["s_rel"] / 1e-4) ** 2, last_rel_dJ=last_rel_decrease(r),
                       J=r["J"], converged=r["converged"], reason=r["reason"], evaluations=r["evaluations"],
                       mu_final=r["log"][-1]["mu"], stalled=_stalled(r),
                       wall_h=r["wall_total"] / 3600.0, cutbacks_total=sum((e.get("cutbacks") or 0) for e in r["log"]))
            for i, n in enumerate(NAMES):
                row[f"theta0_{n}"] = r["theta0"][i]
                row[f"hat_{n}"] = th[i]
                row[f"err_{n}"] = th[i] - tt[i]
                row[f"diff_best_{n}"] = th[i] - tb[i]
            starts.append(row)
        row = dict(case=case, window=win, n_starts=len(R), n_minima=len(groups),
                   n_at_best=sum(r["_min"] == 0 for r in R), n_stalled=sum(_stalled(r) for r in R),
                   n_converged_elsewhere=sum(1 for r in R if r["_min"] != 0 and r["converged"] and not _stalled(r)),
                   J_best=best["J"], rms_res_rel_best=best["s_rel"] * np.sqrt(2 * best["J"] / best["bins"]),
                   J_second_lowest=min([r["J"] for r in R if r["_min"] != 0], default=np.nan), bins=best["bins"],
                   best_start=best["tag"].split("_s")[-1], best_reason=best["reason"])
        if Z is not None:
            S = Z[f"{win}_S"]
            d = Z[f"{win}_ydata"] - Z[f"{win}_y"]
            pred = np.linalg.lstsq(S, d, rcond=None)[0]
            s = 1e-3 * best["P_peak"]
            crb = np.sqrt(np.diag(np.linalg.inv(S.T @ S / s ** 2)))
            row["max_mismatch_rel"] = float(np.abs(d).max() / best["P_peak"])
            for i, n in enumerate(NAMES):
                meas = tb[i] - tt[i]
                ok = abs(meas - pred[i]) <= 0.2 * abs(pred[i]) or (abs(meas) <= 1e-4 and abs(pred[i]) <= 1e-4)
                row.update({f"meas_{n}": meas, f"pred_{n}": pred[i], f"gate_{n}": bool(ok),
                            f"relerr_{n}": abs(meas - pred[i]) / abs(pred[i]) if pred[i] != 0 else np.nan,
                            f"crb_{n}_s1e-3": crb[i], f"bias_over_crb_{n}_s1e-3": abs(meas) / crb[i],
                            f"bias_over_crb_{n}_s1e-4": abs(meas) / (crb[i] / 10.0)})
            row["gate_all"] = all(row[f"gate_{n}"] for n in NAMES)
        bias.append(row)
if starts:
    write(starts, "i1a_starts.csv")
if bias:
    write(bias, "i1a_bias.csv")
if g2rows:
    write(g2rows, "i1a_g2.csv")
print("core-hours (array 45977028: 64 inversions + 4 truth evaluations, 1 thread each): %.1f" % (core_s / 3600))
with open(os.path.join(OUT, "i1a_cost.txt"), "w") as fh:
    fh.write("core_hours_total %.2f\nn_starts %d\n" % (core_s / 3600, sum(len(v) for v in runs.values())))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
plt.rcParams.update({"xtick.direction": "in", "ytick.direction": "in", "font.size": 9})
fig, ax = plt.subplots(2, 4, figsize=(17, 7))
for col, case in enumerate(CASES):
    for row_i, win in enumerate(("prepeak", "full")):
        a = ax[row_i, col]
        for r, c in zip(runs.get((case, win), []), C):
            J = [e["J"] for e in r["log"] if e["accepted"] and e["J"] is not None]
            a.semilogy(np.arange(len(J)), np.maximum(J, 1e-12), "o-", ms=2.5, lw=0.9, color=c,
                       label="start %s" % r["tag"].split("_s")[-1])
        a.set(title=f"{case}, {win}", xlabel="accepted iterate", ylabel="J (s = 1e-3 P_peak)")
        if row_i == 0 and col == 0:
            a.legend(frameon=False, fontsize=6, ncol=2)
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(OUT, f"i1a.{ext}"), dpi=180)
# bias figure: measured vs predicted, in units of the CRB sd at s = 1e-3 P_peak
fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
mk = {"prepeak": "o", "full": "s"}
for i, n in enumerate(NAMES):
    a = ax[i]
    for row, c in zip(bias, C * 2):
        if f"pred_{n}" not in row:
            continue
        cr = row[f"crb_{n}_s1e-3"]
        a.plot(row[f"pred_{n}"] / cr, row[f"meas_{n}"] / cr, mk[row["window"]], color=C[CASES.index(row["case"])],
               ms=6, mfc="none" if row["window"] == "prepeak" else C[CASES.index(row["case"])],
               label=f"{row['case']} {row['window']}")
    lim = max(abs(v) for v in a.get_xlim() + a.get_ylim())
    a.plot([-lim, lim], [-lim, lim], "k-", lw=0.6)
    a.fill_between([-lim, lim], [-0.8 * lim, 0.8 * lim], [-1.2 * lim, 1.2 * lim], color="0.9", zorder=0)
    a.set(xlim=(-lim, lim), ylim=(-lim, lim), xlabel=f"predicted bias / CRB sd (s = 1e-3)", ylabel="measured bias / CRB sd",
          title=n)
ax[0].legend(frameon=False, fontsize=6)
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(OUT, f"i1a_bias.{ext}"), dpi=180)
print("done")
