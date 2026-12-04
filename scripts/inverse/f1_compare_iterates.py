"""f1_compare_iterates.py -- F1.0 V1: compare two i1a_invert.py logs (pre-edit vs branch) bitwise.  Light; standard
library only (runs under the system python).

Compares, for every logged evaluation: theta, J, mu, accepted, ok; and the start (theta0, theta0_raw, redraws,
phi_e0), bounds and the final theta_hat / J / reason.  Floats are compared through their JSON text, which
json.dump writes with repr (round-trip exact), so equal text = bitwise equal float64.  Timing fields are ignored.
    python3 scripts/inverse/f1_compare_iterates.py <a.json> <b.json>
"""
import json
import sys

A, B = (json.load(open(p)) for p in sys.argv[1:3])
KEYS_LOG = ("k", "theta", "J", "mu", "accepted", "ok", "increments", "cutbacks", "message")
KEYS_TOP = ("theta0", "theta0_raw", "theta0_redraws", "phi_e0", "bounds_lo", "bounds_hi", "bins", "e2", "done",
            "theta_hat", "J", "reason", "iterations", "converged", "evaluations")
bad = []
for k in KEYS_TOP:
    if json.dumps(A.get(k)) != json.dumps(B.get(k)):
        bad.append((k, A.get(k), B.get(k)))
la, lb = A.get("log", []), B.get("log", [])
if len(la) != len(lb):
    bad.append(("log length", len(la), len(lb)))
for n, (ea, eb) in enumerate(zip(la, lb)):
    for k in KEYS_LOG:
        if json.dumps(ea.get(k)) != json.dumps(eb.get(k)):
            bad.append(("log[%d].%s" % (n, k), ea.get(k), eb.get(k)))
print("evaluations: %d vs %d; accepted: %d vs %d" % (len(la), len(lb), sum(e.get("accepted", False) for e in la),
                                                     sum(e.get("accepted", False) for e in lb)))
for e in la:
    print("  k=%s J=%r accepted=%s theta=%r" % (e.get("k"), e.get("J"), e.get("accepted"), e.get("theta")))
print("BITWISE IDENTICAL" if not bad else "DIFFERENCES:")
for b in bad:
    print("  %s: %r vs %r" % b)
sys.exit(1 if bad else 0)
