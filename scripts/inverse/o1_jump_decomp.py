"""o1_jump_decomp.py -- O1 option C: decomposition of the nodal jump at a0 into layer rotation and true
separation, plus the production check of the load-face term (decision 2026-12-04-06, PLAN.md addendum).

Units: mm, rad, N/mm.  Reads existing states only (no FE solve):

    python scripts/inverse/o1_jump_decomp.py <run dir> <job>_o1 [<job>_o1 ...]

For each run: <run dir>/<name>_meta.json (deck path, n_q), <name>_q.bin (converged q per row), <name>.csv.
Writes <run dir>/<name>_jdec.csv, one row per record row:
    jx, jy            jump u_top - u_bot of the bond-face node pair at a0 (recomputed; checked against the csv)
    phi_seg           rotation of the first cohesive segment's mid-surface (the element frame)
    phi_ftop, phi_fbot, phi_face   rotation of the top / bottom bond-face line between the a0 node and the next
                      bond node; phi_face their mean
    phi_atop, phi_abot, phi_ad     polar rotation of the adherend at the a0 bond-face node (elements over the
                      bond, x >= a0), top / bottom; phi_ad their mean (primary, what DIC sees as adherend rotation)
    s_<e>, n_<e>      layer_decompose(jx, jy, g, phi_<e>) for e = seg, face, ad
    flux_load         Eshelby flux through the loaded leg face (C_TOP slave edges); compare with PsW
All simulation-side quantities; the measurable ones are jx, jy and the adherend rotations (by DIC).
"""
import csv
import json
import os
import sys

import numpy as np

import tslid.fe  # noqa: F401
from tslid.analysis.notch_j import FaceFlux, adherend_rotation, edges_of_nodes, layer_decompose
from tslid.fe.tpeel import TPeelModel


def angle(v, v0):
    return float(np.arctan2(v[1], v[0]) - np.arctan2(v0[1], v0[0]))


def main():
    d = sys.argv[1]
    for name in sys.argv[2:]:
        meta = json.load(open(os.path.join(d, name + "_meta.json")))
        m = TPeelModel(meta["deck"])
        n_q = int(meta["n_q"])
        Q = np.memmap(os.path.join(d, name + "_q.bin"), dtype=np.float64, mode="r")
        if Q.size % n_q:
            raise SystemExit(f"{name}: q.bin size {Q.size} not a multiple of n_q {n_q}")
        Q = Q.reshape(-1, n_q)
        with open(os.path.join(d, name + ".csv")) as fh:
            rows = list(csv.DictReader(fh))
        if len(rows) != len(Q):
            raise SystemExit(f"{name}: {len(rows)} csv rows vs {len(Q)} states")
        X = m.coords
        b0, b1, t0, t1 = (int(v) for v in (m.coh.bot[0], m.coh.bot[1], m.coh.top[0], m.coh.top[1]))
        a0 = float(X[t0, 0])
        g = float(X[t0, 1] - X[b0, 1])
        if abs(X[b0, 0] - a0) > 1e-9 or not g > 0:
            raise SystemExit(f"{name}: unexpected a0 node pair")
        c = next(c for c in m.couplings if c["name"].upper() == "C_TOP")
        ff = FaceFlux(m.bulk, {"load": edges_of_nodes(m.bulk.elems, c["slaves"])})
        n_nodes = len(X)
        out = []
        max_jdiff = 0.0
        for i, q in enumerate(Q):
            U = m.lift(np.asarray(q))
            u = U[: 2 * n_nodes].reshape(-1, 2)
            x = X + u
            jx, jy = u[t0] - u[b0]
            max_jdiff = max(max_jdiff, abs(jx - float(rows[i]["tip_jump_x"])), abs(jy - float(rows[i]["tip_jump_y"])))
            xm0, xm1 = 0.5 * (x[b0] + x[t0]), 0.5 * (x[b1] + x[t1])
            Xm0, Xm1 = 0.5 * (X[b0] + X[t0]), 0.5 * (X[b1] + X[t1])
            r = dict(row=i, jx=jx, jy=jy, phi_seg=angle(xm1 - xm0, Xm1 - Xm0),
                     phi_ftop=angle(x[t1] - x[t0], X[t1] - X[t0]), phi_fbot=angle(x[b1] - x[b0], X[b1] - X[b0]),
                     phi_atop=adherend_rotation(m.bulk, t0, U, xmin=a0), phi_abot=adherend_rotation(m.bulk, b0, U, xmin=a0))
            r["phi_face"] = 0.5 * (r["phi_ftop"] + r["phi_fbot"])
            r["phi_ad"] = 0.5 * (r["phi_atop"] + r["phi_abot"])
            for e in ("seg", "face", "ad"):
                r["s_" + e], r["n_" + e] = layer_decompose(jx, jy, g, r["phi_" + e])
            r["flux_load"] = ff(U)["load"]
            out.append(r)
        with open(os.path.join(d, name + "_jdec.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(out[0]))
            w.writeheader()
            for r in out:
                w.writerow({k: (f"{v:.17g}" if isinstance(v, float) else v) for k, v in r.items()})
        print(f"{name}: rows {len(out)} g {g} a0 {a0} max |jump - csv| {max_jdiff:.3g} mm", flush=True)


if __name__ == "__main__":
    main()
