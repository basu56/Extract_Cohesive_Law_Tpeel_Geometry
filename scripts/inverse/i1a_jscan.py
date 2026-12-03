"""i1a_jscan.py -- D37 item 4: is J non-smooth at a stalled I1a end point because of the adaptive schedule?

Units: mm, N, MPa.  Heavy (sbatch, det_env).
    python scripts/inverse/i1a_jscan.py run <start json> <deck> <ABAQUS ref> <outdir> <point 0..8> adaptive|replay
    python scripts/inverse/i1a_jscan.py summary <outdir>

The stalled end point c (as_s40_a7 prepeak s1: on the E2 cap and at alpha = -5, the lower box bound) is a
corner of the feasible set, so a grid centred on c would run laws with phi_e > 1/2 (forbidden, G2) and alpha
< -5.  The 3x3 grid with step h = 1e-3 is therefore placed on the admissible side, with c as a corner:
ln sigc = c_s + {-2h, -h, 0}, alpha = c_a + {0, h, 2h}, ln Gc = c_g fixed.  Point 4 is the grid centre.
"adaptive": every point runs its own adaptive schedule (the inversion setting).  "replay": every point
replays the increment end times of the adaptive run of the centre point (written by point 4 adaptive).
J = 1/2 sum((y - y_data)/s)^2 on the start's window, s = s_rel * P_peak as in the inversion; no
sensitivities.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
H = 1e-3


def grid(c):
    pts = []
    for ds in (-2 * H, -H, 0.0):
        for da in (0.0, H, 2 * H):
            pts.append(np.array([c[0] + ds, c[1], c[2] + da]))
    return pts


def run(start_json, deck, ref, outdir, k, mode):
    import tslid.fe  # noqa: F401
    from tslid.inverse.data import abaqus_record, observed
    from tslid.inverse.forward import Forward
    r0 = json.load(open(start_json))
    c = np.array(r0["theta_hat"])
    th = grid(c)[k]
    rec = abaqus_record(ref)
    edges, y_data = observed(rec)[r0["window"]]
    s = r0["s_rel"] * rec["P_peak"]
    F = Forward(deck)
    phi = np.exp(2 * th[0] - th[1]) / (2 * F.K0)
    assert phi <= 0.5, phi
    sched = None
    if mode == "replay":
        sched = [float(t) for t in np.load(os.path.join(outdir, "centre_schedule.npy")) if t > 0]
    out = F.evaluate(th, {"w": edges}, sens=False, schedule=sched)
    res = dict(point=k, mode=mode, theta=th.tolist(), dtheta=(th - c).tolist(), phi_e=float(phi), ok=out["ok"],
               increments=out["increments"], cutbacks=out["cutbacks"], wall=out["wall"], message=out["message"])
    if "obs" in out:
        y = out["obs"]["w"][0]
        res["J"] = 0.5 * float(np.sum(((y - y_data) / s) ** 2))
        np.save(os.path.join(outdir, f"y_{mode}_{k}.npy"), y)
        if mode == "adaptive" and k == 4:
            np.save(os.path.join(outdir, "centre_schedule.npy"), out["time"])
    json.dump(res, open(os.path.join(outdir, f"jscan_{mode}_{k}.json"), "w"), indent=1)
    print(json.dumps(res))


def summary(outdir):
    import csv
    rows = []
    for mode in ("adaptive", "replay"):
        R = [json.load(open(os.path.join(outdir, f"jscan_{mode}_{k}.json"))) for k in range(9)
             if os.path.exists(os.path.join(outdir, f"jscan_{mode}_{k}.json"))]
        if len(R) < 9:
            print(mode, "incomplete", len(R))
            continue
        J = np.array([r["J"] for r in R]).reshape(3, 3)          # rows: ln sigc offset, cols: alpha offset
        # smoothness: fit a full quadratic in (ds, da) to the 9 values; report the residual relative to the range
        ds = np.array([r["dtheta"][0] for r in R]) / H
        da = np.array([r["dtheta"][2] for r in R]) / H
        X = np.stack([np.ones(9), ds, da, ds ** 2, ds * da, da ** 2], 1)
        coef, *_ = np.linalg.lstsq(X, J.ravel(), rcond=None)
        resid = J.ravel() - X @ coef
        # second differences along each grid line (a smooth J has them nearly constant)
        d2s = J[0, :] - 2 * J[1, :] + J[2, :]
        d2a = J[:, 0] - 2 * J[:, 1] + J[:, 2]
        row = dict(mode=mode, J_centre=J[1, 1], J_min=J.min(), J_max=J.max(), J_range=J.max() - J.min(),
                   quad_resid_max=float(np.abs(resid).max()), quad_resid_rel=float(np.abs(resid).max() / (J.max() - J.min())),
                   d2_sigc=";".join("%.4g" % v for v in d2s), d2_alpha=";".join("%.4g" % v for v in d2a),
                   cutbacks=";".join(str(r["cutbacks"]) for r in R), increments=";".join(str(r["increments"]) for r in R),
                   J_grid=";".join("%.6g" % v for v in J.ravel()))
        rows.append(row)
        print(row)
    if rows:
        with open(os.path.join(outdir, "i1a_jscan.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, list(rows[0]))
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), sys.argv[7])
    else:
        summary(sys.argv[2])
