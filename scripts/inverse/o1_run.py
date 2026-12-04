"""o1_run.py -- tslid.fe T-peel run with notch-tip J outputs (O1 Part A, D34).

Units: mm, N, MPa, s; J in N/mm.  Production configuration identical to the S4a runs (D24 defaults of
scripts/fe/s3_run_tpeel.py: monolithic history, SVK, corotational cohesive frame, finite coupling, energy
Newton, element assembly, condensed incompatible modes, pardiso_sym, rtol 1e-6, diverge-after 4).

    python scripts/inverse/o1_run.py <deck.inp> <outdir> [--levels N]

--levels N: N equal increments of the step (used for the elastic calibration deck, whose *Static line
asks for one increment); default: the deck's *Static time stepping, as S4a.

Writes, as the run goes (flushed every increment):
    <outdir>/<job>_o1.csv        one row per converged increment (t = 0 included):
        time, delta (RP1 U2 - RP2 U2), P (RF2 at RP1, N), theta1 (RP1 UR3, rad), rp1_u1,
        PsW = -(P/W) sin(theta1)  [load-face term of J, N/mm],
        J_<strip> (EDI across the strips below, N/mm),
        F_<group> (int w N1 dS on the T-peel faces with N1 != 0, N/mm: leg_x0, leg_xH, taper, end),
        tip_*  (cohesive state at x = a0: dn, ds, tn, ts, jump_x, jump_y, D, Dv, dmax),
        tip_work (int t . d(delta) at a0, trapezoid over increments, N/mm),
        tip_phi (law work density Phi(delta_m) at a0, N/mm; inviscid, monotonic loading),
        end_phi (stored density at the last bond point x = L, N/mm),
        newton, cutbacks, wall
    <outdir>/<job>_o1_q.bin      float64 converged q per row (n_q values each; <job>_o1_meta.json has n_q)
    <outdir>/<job>_o1_meta.json  options, strips, face-group sizes, deck parameters, git hash
    TPeelWriter outputs <job>_o1_response.csv / _profiles.npz / .json / .sta (energies for G3), as S4a.
"""
import argparse
import csv
import faulthandler
import json
import os
import subprocess
import time

import numpy as np

import tslid.fe  # noqa: F401
from tslid.analysis.notch_j import (DomainJ, FaceIntegral, stored_density, tip_state, tpeel_face_groups,
                                    work_density)
from tslid.fe.assembly import ElementSystem
from tslid.fe.incremental import SolverOptions, newton_energy, run
from tslid.fe.linsolve import make_solver
from tslid.fe.tpeel import TPeelModel
from tslid.fe.tpeel_output import TPeelWriter

# x_n = 17, a0 = 18: arms at full thickness, crack faces traction-free (A).  Grooved arm, right of the
# legs (x > H = 6.324) and left of the taper (x < 14.7) (B).
STRIPS = {"A1": (17.0, 18.0), "A2": (17.2, 17.8), "A3": (17.0, 17.5), "A4": (17.5, 18.0),
          "B1": (7.0, 9.0), "B2": (9.0, 12.0), "B3": (7.0, 14.0), "B4": (12.0, 14.0)}

ap = argparse.ArgumentParser()
ap.add_argument("deck")
ap.add_argument("outdir")
ap.add_argument("--levels", type=int, default=0)
ap.add_argument("--no-q", action="store_true", help="do not store the full states")
ap.add_argument("--watchdog", type=float, default=300.0,
                help="dump all thread stacks to stderr if one increment takes longer than this (s); exit after 3x")
a = ap.parse_args()
job = os.path.basename(a.deck)[:-4]
name = f"{job}_o1"
os.makedirs(a.outdir, exist_ok=True)
meta_deck = json.load(open(a.deck[:-4] + ".json"))
p = meta_deck["params"]
if not (p["x_notch"] <= STRIPS["A1"][0] and STRIPS["A1"][1] <= p["a0"] and STRIPS["B3"][0] > p["H"]
        and STRIPS["B3"][1] <= p["x_notch"] - p["taper"]):
    raise SystemExit("strips do not fit the deck geometry")
W = p["W"]

t0 = time.perf_counter()
m = TPeelModel(a.deck)                                    # svk, frame/coupling from NLGEOM, monolithic
S = ElementSystem(m, condense=True)
solver = make_solver("pardiso_sym")
opt = SolverOptions(rtol=1e-6, linsolve=solver, diverge_after=4)
DJ = DomainJ(m.bulk, {k: v for k, v in STRIPS.items() if v[1] <= p["a0"]})
groups = tpeel_face_groups(m.coords, m.bulk.elems, p)
FI = FaceIntegral(m.bulk, groups)
writer = TPeelWriter(S, a.deck[:-4] + ".json", a.outdir, name)
st = m.deck.step["static"]
T = st["T"]
schedule = [T * k / a.levels for k in range(1, a.levels + 1)] if a.levels else None
law = m.law
lawp = (m.K0, law.sigc, law.Gc, law.alpha) if law is not None else None
try:
    git = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
except Exception:                                                                 # noqa: BLE001
    git = "?"
meta = dict(job=job, deck=os.path.abspath(a.deck), n_q=int(m.n_q), strips=STRIPS, W=W, levels=a.levels,
            face_edges={k: int(len(v)) for k, v in groups.items()}, strip_elements=DJ.n_el_strip,
            law=m.law_params, law_kind=m.law_kind, viscosity=m.viscosity, git=git,
            config="D24 production (s3_run_tpeel.py defaults), rtol 1e-6", params=p,
            threads=os.environ.get("OMP_NUM_THREADS", ""))
json.dump(meta, open(os.path.join(a.outdir, name + "_meta.json"), "w"), indent=1)
print(f"{job}: n_q {m.n_q} law {m.law_kind} {m.law_params} strips {DJ.n_el_strip} faces {meta['face_edges']} "
      f"setup {time.perf_counter() - t0:.1f} s", flush=True)

# watchdog (job 47051122 hung in increment 758 with no CPU use): stacks after a.watchdog s, abort after 3x
faulthandler.dump_traceback_later(a.watchdog, repeat=False)
faulthandler_exit = [time.perf_counter()]


def rearm():
    faulthandler.cancel_dump_traceback_later()
    faulthandler.dump_traceback_later(a.watchdog, repeat=False)


import threading  # noqa: E402


def _abort_if_stuck():
    while True:
        time.sleep(10)
        if time.perf_counter() - faulthandler_exit[0] > 3 * a.watchdog:
            faulthandler.dump_traceback(all_threads=True)
            print(f"{job}: ABORT, no converged increment for {3 * a.watchdog:.0f} s", flush=True)
            os._exit(3)


threading.Thread(target=_abort_if_stuck, daemon=True).start()
qfh = None if a.no_q else open(os.path.join(a.outdir, name + "_q.bin"), "wb")
state = dict(fh=None, w=None, prev=None, work=0.0, n=0)
last = m.coh.n_seg - 1


def rec(model, t, q, hist, h, r):
    P = float(r[m.out["rp1_u2"]])
    delta = float(q[m.out["rp1_u2"]] - q[m.out["rp2_u2"]])
    writer.add(t, q, hist, P, delta)
    th = float(q[m.out["rp1_ur3"]])
    U = m.lift(q)
    row = dict(time=t, delta=delta, P=P, theta1=th, rp1_u1=float(q[m.out["rp1_u1"]]), PsW=-P * np.sin(th) / W)
    row.update({"J_" + k: v for k, v in DJ(U).items()})
    row.update({"F_" + k: v for k, v in FI(U).items()})
    tip = tip_state(S, q, hist, 0, 0)
    if state["prev"] is not None:                                   # trapezoid of t . d(delta) at a0
        pv = state["prev"]
        state["work"] += 0.5 * ((tip["tn"] + pv["tn"]) * (tip["dn"] - pv["dn"]) + (tip["ts"] + pv["ts"]) * (tip["ds"] - pv["ds"]))
    state["prev"] = tip
    row.update({"tip_" + k: v for k, v in tip.items()})
    row["tip_work"] = state["work"]
    dm = float(np.hypot(max(tip["dn"], 0.0), tip["ds"]))
    row["tip_dm"] = dm
    row["tip_phi"] = float(work_density(dm, *lawp)) + 0.5 * m.K0 * max(-tip["dn"], 0.0) ** 2 if lawp else \
        0.5 * m.K0 * (tip["dn"] ** 2 + tip["ds"] ** 2)
    end = tip_state(S, q, hist, last, 1)
    row["end_phi"] = stored_density(end["dn"], end["ds"], end["D"], m.K0)
    row["end_D"] = end["D"]
    if qfh is not None:
        np.asarray(q, dtype=np.float64).tofile(qfh)
        qfh.flush()
    return row


def on_inc(row, log):
    rearm()
    faulthandler_exit[0] = time.perf_counter()
    row = dict(row)
    row.update(newton=log.iterations if log else 0, cutbacks=log.cutbacks if log else 0, wall=log.wall if log else 0.0)
    if state["w"] is None:
        state["fh"] = open(os.path.join(a.outdir, name + ".csv"), "w", newline="")
        state["w"] = csv.DictWriter(state["fh"], fieldnames=list(row))
        state["w"].writeheader()
    state["w"].writerow({k: (f"{v:.17g}" if isinstance(v, float) else v) for k, v in row.items()})
    state["fh"].flush()
    state["n"] += 1
    if state["n"] % 50 == 0:
        writer.write_profiles()


res = run(S, T, st["dt0"], st["dtmin"], st["dtmax"], opt, record=rec, on_increment=on_inc, newton=newton_energy,
          schedule=schedule)
state["fh"].close()
if qfh is not None:
    qfh.close()
writer.close(completed=not res.failed)
meta.update(complete=not res.failed, message=res.message, increments=len(res.log), cutbacks=res.cutbacks,
            wall=res.wall, rows=state["n"])
json.dump(meta, open(os.path.join(a.outdir, name + "_meta.json"), "w"), indent=1)
print(f"{job}: done, failed={res.failed} {res.message} increments {len(res.log)} cutbacks {res.cutbacks} "
      f"wall {res.wall:.0f} s", flush=True)
