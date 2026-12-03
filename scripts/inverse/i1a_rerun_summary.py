"""i1a_rerun_summary.py -- D37 (2): do the s1/s3 reruns (E2 by backtracking, redrawn admissible starts,
30 accepted / 60 evaluations) reach the I1a best minimum?

Units: theta = (ln sigc [MPa], ln Gc [N/mm], alpha [-]).  Light (login node).
    python scripts/inverse/i1a_rerun_summary.py <rerun dir> <I1a log dir> <out csv>

"best" = every parameter within 1e-3 (absolute in theta) of the lowest-J I1a start of the same case x
window (the I1a classification).  A rerun JSON without done=True (wall-limited or killed) is reported as
"incomplete" with its last accepted iterate.
"""
import csv
import glob
import json
import os
import sys

import numpy as np


def i1a_best(logdir, case_win):
    R = [json.load(open(f)) for f in glob.glob(os.path.join(logdir, case_win + "_s*.json"))]
    R = [r for r in R if r.get("done")]
    return min(R, key=lambda r: r["J"])


def main(rundir, logdir, out):
    rows = []
    for f in sorted(glob.glob(os.path.join(rundir, "*_s[13].json"))):
        r = json.load(open(f))
        cw = r["tag"].rsplit("_", 1)[0]
        b = i1a_best(logdir, cw)
        L = r["log"]
        acc = [e for e in L if e.get("accepted")]
        if r.get("done"):
            th, J = np.array(r["theta_hat"]), r["J"]
        else:
            last = acc[-1] if acc else L[0]
            th, J = np.array(last["theta"]), last["J"]
        d = th - np.array(b["theta_hat"])
        row = dict(tag=r["tag"], done=bool(r.get("done")), reason=r.get("reason", "incomplete (no stop)"),
                   converged=r.get("converged"), evaluations=len(L), accepted=max(len(acc) - 1, 0),
                   e2_halvings_total=int(sum(e.get("e2_halvings", 0) or 0 for e in L)),
                   n_trials_with_e2_halving=int(sum(1 for e in L if (e.get("e2_halvings") or 0) > 0)),
                   phi_e0=r.get("phi_e0"), phi_e_max=max([r.get("phi_e0") or 0.0] + [e["phi_e"] for e in L if e.get("phi_e") is not None]),
                   phi_e_end=r.get("phi_e_hat", L[-1].get("phi_e") if L else None),
                   failed_forward=int(sum(1 for e in L if e.get("ok") is False)),
                   J=J, J_best_i1a=b["J"], best_start_i1a=b["tag"].rsplit("_", 1)[1],
                   sigc=float(np.exp(th[0])), Gc=float(np.exp(th[1])), alpha=float(th[2]),
                   max_abs_dtheta_vs_best=float(np.abs(d).max()),
                   reached_best=bool(np.abs(d).max() < 1e-3),
                   wall_h=sum((e.get("wall") or 0) + (e.get("wall_sens") or 0) for e in L) / 3600)
        rows.append(row)
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        for x in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in x.items()})
    for x in rows:
        print({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in x.items()})


if __name__ == "__main__":
    main(*sys.argv[1:4])
