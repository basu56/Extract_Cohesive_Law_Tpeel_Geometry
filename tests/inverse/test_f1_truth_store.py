"""F1.0: the committed ABAQUS truth records (data/abaqus_truth) reproduce the scratch records exactly.

For every record: truth_store.record(job) == data.abaqus_record(<rundir>/<job>) -- u and P bitwise, d_end,
delta_peak, P_peak and the deck parameters equal -- and the D29 binned vectors (prepeak and full windows) are
identical.  The scratch comparison is skipped where the run directory is not present (e.g. off Negishi); the
self-consistency tests always run.
"""
import os

import numpy as np
import pytest

from tslid.inverse import truth_store
from tslid.inverse.data import abaqus_record, observed

JOBS = truth_store.jobs() if os.path.isdir(truth_store.ROOT) else []
COLS = ["time", "u", "P", "u_odb", "P_odb", "U1_rp1", "UR3_rp1", "ALLSE", "ALLDMD", "ALLVD", "ALLCD", "ALLWK",
        "U1_top_tip", "U2_top_tip", "U1_bot_tip", "U2_bot_tip", "dn_tip", "dt_tip"]


def bitwise(a, b):
    a, b = np.ascontiguousarray(a, np.float64), np.ascontiguousarray(b, np.float64)
    return a.shape == b.shape and np.array_equal(a.view(np.uint64), b.view(np.uint64))


def test_all_23_records_present():
    assert len(JOBS) == 23
    assert sum(j.startswith("sw_") for j in JOBS) == 9 and sum(j.startswith("as_") for j in JOBS) == 14


@pytest.mark.parametrize("job", JOBS)
def test_record_self_consistent(job):
    h = truth_store.history(job)
    m = truth_store.meta(job)
    assert list(h) == COLS
    assert len(h["u"]) == m["rows"]
    assert np.all(np.isfinite(np.c_[[h[c] for c in COLS]]))
    # re-extraction agrees with the stored u, P to the 8-digit text rounding
    assert np.max(np.abs(h["u_odb"] - h["u"])) <= 1e-7 * np.max(np.abs(h["u"]))
    assert np.max(np.abs(h["P_odb"] - h["P"])) <= 1e-7 * m["P_peak"]
    # each column is printed independently with %.9g (relative rounding <= 5e-9 per value); dn/dt were formed
    # exactly in float64 from the float32 node values before printing, so the printed difference agrees with the
    # printed dn/dt to <= 5e-9 (|d| + |top| + |bot|), and since |d| = |top - bot| <= |top| + |bot| this is
    # <= 5e-9 * 2 (|top| + |bot|) = 1e-8 (|top| + |bot|) (strict text-rounding bound; user decision 2026-12-04, D39).
    # A wrong node or sign gives an error of order |U| and is still caught.
    for d, top, bot in (("dn_tip", "U2_top_tip", "U2_bot_tip"), ("dt_tip", "U1_top_tip", "U1_bot_tip")):
        tol = 1e-8 * (np.abs(h[top]) + np.abs(h[bot])) + 1e-300
        assert np.all(np.abs(h[d] - (h[top] - h[bot])) <= tol), d
    r = truth_store.record(job)
    assert r["P_peak"] == m["P_peak"] and r["delta_peak"] == m["delta_peak"]
    for k, lk in (("sigc", "sig"), ("Gc", "G"), ("alpha", "alpha"), ("K0", "K")):
        assert m["params"][k] == m["law"]["TIP"][lk], k


@pytest.mark.parametrize("job", JOBS)
def test_record_equals_scratch(job):
    m = truth_store.meta(job)
    path = os.path.join(m["rundir"], job)
    if not os.path.exists(path + "_response.csv"):
        pytest.skip("scratch run directory not available")
    a, b = truth_store.record(job), abaqus_record(path)
    assert bitwise(a["delta"], b["delta"]) and bitwise(a["P"], b["P"])
    for k in ("d_end", "delta_peak", "P_peak"):
        assert a[k] == b[k], k
    assert a["params"] == b["params"] and a["job"] == b["job"]
    oa, ob = observed(a), observed(b)
    assert set(oa) == set(ob) == {"prepeak", "full"}
    for w in oa:
        assert bitwise(oa[w][0], ob[w][0]) and bitwise(oa[w][1], ob[w][1]), w


I1A_RUN = "/scratch/negishi/basu56/tslid_runs/inverse_I1a"


@pytest.mark.parametrize("job", ["sw_s40", "as_s40_a7", "sw_s21", "as_s21_am3"])
def test_record_equals_i1a_inputs(job):
    """The stored record reproduces the data the I1a inversions used (F1.0 review item 5): D29 bin edges and
    binned data of both windows bitwise equal to <job>_full_truth.npz (i1a_invert.py --truth), and d_end,
    delta_peak, P_peak equal to the I1a truth JSON."""
    import json
    z, j = os.path.join(I1A_RUN, job + "_full_truth.npz"), os.path.join(I1A_RUN, job + "_full_truth.json")
    if not (os.path.exists(z) and os.path.exists(j)):
        pytest.skip("I1a run directory not available")
    Z, J = np.load(z), json.load(open(j))
    r = truth_store.record(job)
    o = observed(r)
    for w in ("prepeak", "full"):
        assert bitwise(o[w][0], Z[w + "_edges"]), w
        assert bitwise(o[w][1], Z[w + "_ydata"]), w
    for k in ("d_end", "delta_peak", "P_peak"):
        assert r[k] == J[k], k
