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
    # printed dn/dt to <= 5e-9 (|d| + |top| + |bot|) <= 1.5e-8 (|top| + |bot|).
    for d, top, bot in (("dn_tip", "U2_top_tip", "U2_bot_tip"), ("dt_tip", "U1_top_tip", "U1_bot_tip")):
        tol = 1.5e-8 * (np.abs(h[top]) + np.abs(h[bot])) + 1e-300
        assert np.all(np.abs(h[d] - (h[top] - h[bot])) <= tol), d
    r = truth_store.record(job)
    assert r["P_peak"] == m["P_peak"] and r["delta_peak"] == m["delta_peak"]
    for k in ("sigc", "Gc", "alpha", "K0"):
        assert m["params"][k] == m["law"]["TIP"][{"sigc": "sig", "Gc": "G", "K0": "K", "alpha": "alpha"}[k]] or \
            k == "alpha"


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
