"""f1_truth_checks.py -- F1.0 descriptive checks on data/abaqus_truth (light; prints only, writes no files).

ALLCD / ALLDMD (cohesive viscous-regularization energy over damage dissipation, ABAQUS history output, both N*mm)
per record: maximum inside the D26 window (u <= d_end) and after it (u > d_end), over frames with
ALLDMD > 1 % of its final value (the ratio is meaningless while ALLDMD ~ 0).
    python scripts/inverse/f1_truth_checks.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
from tslid.inverse import truth_store  # noqa: E402

w_in, w_out = (0.0, ""), (0.0, "")
print("%-12s %12s %12s  (max ALLCD/ALLDMD over frames with ALLDMD > 1%% of final)" % ("job", "u<=d_end", "u>d_end"))
for job in truth_store.jobs():
    h, m = truth_store.history(job), truth_store.meta(job)
    ok = h["ALLDMD"] > 0.01 * h["ALLDMD"][-1]
    r = np.where(ok, h["ALLCD"] / np.where(ok, h["ALLDMD"], 1.0), 0.0)
    a = float(r[h["u"] <= m["d_end"]].max())
    after = h["u"] > m["d_end"]
    b = float(r[after].max()) if after.any() else float("nan")
    w_in = max(w_in, (a, job))
    if after.any():
        w_out = max(w_out, (b, job))
    print("%-12s %12.4g %12.4g" % (job, a, b))
print("max inside window %.4g (%s); max after d_end %.4g (%s)" % (w_in + w_out))
