"""f1_profile.py -- F1.1: profile of the admissible family along a fixed-sigc grid, one continuation chain.  Heavy (sbatch).

Units: mm, N, MPa.
    python scripts/inverse/f1_profile.py run --truth <job> --chain up|down --out <dir> [--s-rel 1e-3]
    python scripts/inverse/f1_profile.py recheck <point json>        (V2: re-evaluate theta* under det_env; bitwise J)
    python scripts/inverse/f1_profile.py grid --truth <job>           (print the grid and the chains)

Data: the ABAQUS truth record from data/abaqus_truth (truth_store, F1.0), D29 bins, full window.
Model: tslid.fe production (D24) on the truth's own deck (same mesh; finer-mesh truth = F1.5), adaptive schedule per
evaluation, S5a direct sensitivities for theta = (ln Gc, alpha); sigc fixed at the grid value; K0 = deck value
(assumed input, A4).  LM: gauss_newton.levenberg_marquardt (D37: E2 by backtracking, 30 accepted / 60 evaluations,
xtol 1e-6, ftol 1e-8), phi_max = 1 (D38/D41), search box ln Gc in [ln 0.1, ln 0.8] (B5), alpha in [-10, 20] (F1 only, D39),
step cap 0.5 / 3.0 (as I1a).  Laws with phi_e >= 1 are never run (the evaluation is rejected before the solver).
Chains: "up" = the grid values >= sigc_true in ascending order (the truth point first), "down" = the values <
sigc_true in descending order; both start from the truth law (ln Gc_true, alpha_true).
Writes <out>/<truth>_s<sigc>.json per point (LM log as it goes; "done": true at the end) and resumes from them.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

GRID = {40.0: [10, 15, 20, 25, 30, 34, 37, 40, 43, 47, 52, 58, 65, 72, 80],
        21.0: [10, 12.5, 15, 17, 19, 21, 23, 25.5, 29, 34, 40, 48, 57, 68, 80]}
TRUTHS = ("sw_s40", "as_s21_am3", "sw_s21", "as_s40_a7")
MAX_STEP = (0.5, 3.0)
# alpha search box for F1 only (user decision 2026-12-04, D39; B5 at merge): the family width must not be set by
# a conventional bound.  D37's [-5, 10] stays unchanged everywhere else.  Members still on a bound: box-limited.
ALPHA_BOX_F1 = (-10.0, 20.0)


def chain(job, direction):
    from tslid.inverse import truth_store
    st = float(truth_store.meta(job)["params"]["sigc"])
    g = [float(v) for v in GRID[st]]
    return sorted(v for v in g if v >= st) if direction == "up" else sorted((v for v in g if v < st), reverse=True)


def setup(job, s_rel):
    import tslid.fe  # noqa: F401
    from tslid.inverse import truth_store
    from tslid.inverse.data import observed
    from tslid.inverse.family import PHI_MAX_F1
    from tslid.inverse.forward import Forward
    from tslid.inverse.gauss_newton import Bounds
    m = truth_store.meta(job)
    rec = truth_store.record(job)
    deck = os.path.join(m["rundir"], job + ".inp")
    sha = hashlib.sha256(open(deck, "rb").read()).hexdigest()
    if sha != m["builder"]["deck_sha256"]:
        raise RuntimeError("deck %s differs from the recorded truth deck" % deck)
    edges, y_data = observed(rec)["full"]
    F = Forward(deck, params=("ln_Gc", "alpha"))
    b = Bounds(lo=np.array([math.log(0.1), ALPHA_BOX_F1[0]]), hi=np.array([math.log(0.8), ALPHA_BOX_F1[1]]),
               names=("ln_Gc", "alpha"),
               lnK0=math.log(F.K0), e2="backtrack", fixed=dict(sigc=float(m["params"]["sigc"])), phi_max=PHI_MAX_F1)
    return dict(meta=m, rec=rec, deck=deck, deck_sha256=sha, edges=edges, y=y_data, F=F, bounds=b,
                s=s_rel * rec["P_peak"], n=len(edges) - 1)


def make_eval(F, edges, sigc):
    """evaluate(theta) for the LM at fixed sigc; laws with phi_e >= 1 are rejected without a run."""
    lw0 = F.law_deck
    F.law_deck = type(lw0)(lw0.K0, float(sigc), lw0.Gc, lw0.alpha)

    def evaluate(th):
        Gc = math.exp(th[0])
        if sigc ** 2 / (2.0 * F.K0 * Gc) >= 1.0:
            return None, None, dict(ok=False, message="phi_e >= 1: not run", increments=0, cutbacks=0)
        r = F.evaluate(th, {"full": edges})
        if "obs" not in r:
            return None, None, r
        y, Sb = r["obs"]["full"]
        return y, Sb, r
    return evaluate


def run(a):
    from tslid.inverse.family import law_points, misfit_r, phi_e, trace_chain
    from tslid.inverse.gauss_newton import levenberg_marquardt
    os.makedirs(a.out, exist_ok=True)
    t0 = time.perf_counter()
    S = setup(a.truth, a.s_rel)
    m, F, b = S["meta"], S["F"], S["bounds"]
    truth = dict(sigc=m["params"]["sigc"], Gc=m["params"]["Gc"], alpha=m["params"]["alpha"])
    grid = chain(a.truth, a.chain)
    base = dict(truth_job=a.truth, chain=a.chain, grid=grid, truth=truth, deck=S["deck"], deck_sha256=S["deck_sha256"],
                data="data/abaqus_truth/%s (truth_store)" % a.truth, window="full", bins=S["n"],
                P_peak=S["rec"]["P_peak"], s_rel=a.s_rel, K0=F.K0, bounds_lo=b.lo.tolist(), bounds_hi=b.hi.tolist(),
                phi_max=b.phi_max, max_step=list(MAX_STEP), host=os.uname().nodename, setup=F.t_setup)
    print(json.dumps(base), flush=True)

    def path(sg):
        return os.path.join(a.out, "%s_s%g.json" % (a.truth, sg))

    done, partial = {}, {}
    for sg in grid:
        if os.path.exists(path(sg)):
            d = json.load(open(path(sg)))
            if d.get("done"):
                done[sg] = d
            else:
                partial[sg] = d

    def solve(sg, th0):
        resumed = None
        if sg in partial:                                         # restart from the best accepted iterate so far
            acc = [e for e in partial[sg].get("log", []) if e.get("accepted") and e.get("J") is not None]
            if acc:
                best = min(acc, key=lambda e: e["J"])
                th0, resumed = np.array(best["theta"]), dict(from_k=best["k"], J=best["J"])
        ev = make_eval(F, S["edges"], sg)
        log = []
        head = dict(base, sigc=sg, theta0=[float(v) for v in th0], resumed=resumed, done=False)
        tp = time.perf_counter()

        def cb(entry):
            log.append(entry)
            json.dump(dict(head, log=log), open(path(sg) + ".tmp", "w"), indent=1)
            os.replace(path(sg) + ".tmp", path(sg))
            print("sigc %g eval %d J %.6g acc %s theta %s wall %.0f s" % (sg, entry["k"], entry["J"] if entry["J"]
                  is not None else np.nan, entry["accepted"], np.round(entry["theta"], 6), entry["wall"]), flush=True)

        res = levenberg_marquardt(ev, S["y"], S["s"], np.asarray(th0, float), b, max_step=list(MAX_STEP), callback=cb)
        th = res.theta
        Gc, al = math.exp(th[0]), float(th[1])
        d0, df = law_points(F.K0, sg, Gc, al)
        return dict(head, theta=th.tolist(), J=res.J, r=misfit_r(res.J, S["n"], S["s"], S["rec"]["P_peak"]),
                    converged=res.converged, reason=res.reason, iterations=res.iterations, evaluations=res.evaluations,
                    Gc=Gc, alpha=al, phi_e=phi_e(F.K0, sg, Gc), d0=d0, df=df, wall=time.perf_counter() - tp,
                    log=log, done=True)

    def on_point(row):
        json.dump(row, open(path(row["sigc"]) + ".tmp", "w"), indent=1)
        os.replace(path(row["sigc"]) + ".tmp", path(row["sigc"]))
        print("POINT sigc %g r* %.4g Gc %.6g alpha %.4f phi_e %.3f %s evals %d wall %.0f s" % (
            row["sigc"], row["r"], row["Gc"], row["alpha"], row["phi_e"], row["reason"], row["evaluations"],
            row["wall"]), flush=True)

    theta_truth = [math.log(truth["Gc"]), float(truth["alpha"])]
    trace_chain(grid, theta_truth, solve, b, F.K0, done=done, on_point=on_point)
    print("chain done, wall %.0f s" % (time.perf_counter() - t0), flush=True)


def recheck(point_json):
    """V2: re-evaluate the final theta* of a point; J must equal the logged J of that theta bitwise (det_env)."""
    p = json.load(open(point_json))
    S = setup(p["truth_job"], p["s_rel"])
    ev = make_eval(S["F"], S["edges"], p["sigc"])
    th = np.array(p["theta"])
    y, Sb, info = ev(th)
    r = (y - S["y"]) / S["s"]
    J = 0.5 * float(r @ r)
    logged = [e["J"] for e in p["log"] if e.get("J") is not None and np.array_equal(np.array(e["theta"]), th)]
    out = dict(point=point_json, theta=th.tolist(), J=J, J_logged=logged, bitwise=bool(logged and J == logged[0]),
               rel_diff=(abs(J - logged[0]) / logged[0]) if logged else None, increments=info["increments"],
               cutbacks=info["cutbacks"], wall=info["wall"])
    json.dump(out, open(point_json.replace(".json", "_recheck.json"), "w"), indent=1)
    print(json.dumps(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "recheck", "grid"])
    ap.add_argument("point", nargs="?")
    ap.add_argument("--truth", choices=TRUTHS)
    ap.add_argument("--chain", choices=["up", "down"])
    ap.add_argument("--out")
    ap.add_argument("--s-rel", type=float, default=1e-3)
    a = ap.parse_args()
    if a.cmd == "run":
        run(a)
    elif a.cmd == "recheck":
        recheck(a.point)
    else:
        for c in ("up", "down"):
            print(a.truth, c, chain(a.truth, c))


if __name__ == "__main__":
    main()
