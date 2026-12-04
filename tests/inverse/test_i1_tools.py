"""I1a tools: Levenberg-Marquardt (synthetic problem), admissibility projection, Forward reuse.

Units: mm, N, MPa.
"""
import os
import subprocess
import sys

import numpy as np
import pytest

import tslid.fe  # noqa: F401
from tslid.inverse.gauss_newton import Bounds, admissible_start, default_bounds, latin_hypercube, levenberg_marquardt

X = np.linspace(0.0, 1.0, 60)


def _model(theta):
    """A nonlinear 3-parameter curve with a mild sigc-alpha trade-off (like the T-peel)."""
    a, b, c = theta
    y = np.exp(a) * X * np.exp(-X * np.exp(b)) + 0.1 * c * X ** 2 + 0.02 * np.exp(a) * c * X
    J = np.stack([y - 0.1 * c * X ** 2, -np.exp(a) * X ** 2 * np.exp(b) * np.exp(-X * np.exp(b)),
                  0.1 * X ** 2 + 0.02 * np.exp(a) * X], axis=1)
    J[:, 0] = np.exp(a) * X * np.exp(-X * np.exp(b)) + 0.02 * np.exp(a) * c * X
    return y, J


def test_lm_recovers_truth_and_projects():
    b = Bounds(lo=np.array([-2.0, -2.0, -5.0]), hi=np.array([3.0, 3.0, 10.0]), lnK0=10.0)
    truth = np.array([1.0, 0.5, 2.0])
    y_data, _ = _model(truth)
    calls = []

    def ev(th):
        calls.append(th.copy())
        if th[2] > 9.0:                                   # a "failed forward run" region
            return None, None, dict(ok=False)
        y, J = _model(th)
        return y, J, dict(ok=True)

    for th0 in latin_hypercube(6, b, seed=1):
        res = levenberg_marquardt(ev, y_data, 1e-3, th0, b, max_eval=120)
        assert res.converged, res.reason
        assert np.abs(res.theta - truth).max() < 1e-6, (th0, res.theta)
    # optimum on a bound: the truth's alpha lies beyond the box -> converge onto the bound
    b2 = Bounds(lo=np.array([-2.0, -2.0, -5.0]), hi=np.array([3.0, 3.0, 1.0]), lnK0=10.0)
    res = levenberg_marquardt(ev, y_data, 1e-3, np.array([0.0, 0.0, -4.0]), b2, max_eval=120)
    assert res.converged and abs(res.theta[2] - 1.0) < 1e-12, (res.theta, res.reason)
    # step cap: same answers, every evaluated step within the cap, no point evaluated twice
    cap = np.array([0.5, 0.5, 3.0])
    for th0 in latin_hypercube(6, b, seed=1):
        calls.clear()
        res = levenberg_marquardt(ev, y_data, 1e-3, th0, b, max_eval=120, max_step=cap)
        assert res.converged and np.abs(res.theta - truth).max() < 1e-6, (th0, res.theta, res.reason)
        base = [np.asarray(res.log[0]["theta"])]
        for e in res.log[1:]:
            assert np.all(np.abs(np.asarray(e["theta"]) - base[-1]) <= cap + 1e-12)
            if e["accepted"]:
                base.append(np.asarray(e["theta"]))
        pts = np.array(calls)
        assert len(np.unique(pts, axis=0)) == len(pts)
    # legacy E2 projection (I1a): ln sigc <= (ln K0 + ln Gc)/2
    bb = default_bounds(e2="project")
    th = bb.project([np.log(60.0), np.log(0.1), 0.0])
    assert th[0] <= 0.5 * (bb.lnK0 + th[1]) + 1e-12
    assert np.all(th >= bb.lo - 1e-12) and np.all(th <= bb.hi + 1e-12)


def test_e2_backtracking_never_projects_and_stopping_rules():
    """D37: admissible starts (redraw), E2 steps shortened along the step, every evaluated point admissible;
    max 30 accepted steps / 60 evaluations; no trial within 1e-6 of an evaluated point is run twice."""
    b = Bounds(lo=np.array([-2.0, -2.0, -5.0]), hi=np.array([3.0, 3.0, 10.0]), lnK0=2.5)   # E2: 2a - b <= 2.5
    assert b.e2 == "backtrack"
    truth = np.array([1.0, 0.5, 2.0])                    # 2a - b = 1.5: admissible, constraint inactive
    y_data, _ = _model(truth)
    calls = []

    def ev(th):
        calls.append(np.array(th, float))
        y, J = _model(th)
        return y, J, dict(ok=True)

    n_redrawn = 0
    for k, th0 in enumerate(latin_hypercube(8, b, seed=3)):
        st, nr = admissible_start(th0, b, seed=[3, k])
        n_redrawn += nr > 0
        assert b.admissible(st)
        if nr == 0:
            assert np.array_equal(st, b.clip(th0))       # admissible LHS points are kept unchanged
        calls.clear()
        res = levenberg_marquardt(ev, y_data, 1e-3, st, b, max_step=np.array([0.5, 0.5, 3.0]))
        assert all(b.admissible(c) for c in calls)       # nothing inadmissible was ever evaluated
        assert res.converged and np.abs(res.theta - truth).max() < 1e-6, (st, res.theta, res.reason)
        assert res.iterations <= 30 and res.evaluations <= 60
        P = np.array(calls)
        for i in range(1, len(P)):                        # no near-duplicate evaluations
            d = np.max(np.abs(P[:i] - P[i]) / np.maximum(1.0, np.abs(P[i])), axis=1)
            assert d.min() >= 1e-6
    assert n_redrawn > 0                                  # the test exercises the redraw
    with pytest.raises(ValueError):                       # an inadmissible start is refused, not projected
        levenberg_marquardt(ev, y_data, 1e-3, np.array([3.0, -2.0, 0.0]), b)
    # E2 active at the optimum: data from an inadmissible truth -> converge onto the cap from inside
    y2, _ = _model(np.array([2.0, 0.5, 2.0]))            # 2a - b = 3.5 > 2.5
    calls.clear()
    res = levenberg_marquardt(ev, y2, 1e-3, np.array([0.5, 0.5, 0.0]), b)
    assert all(b.admissible(c) for c in calls)
    assert 2 * res.theta[0] - res.theta[1] <= 2.5 + 1e-12
    # review round 2: shortening along the step does not find an E2-active optimum; such a stop is labelled
    # E2-blocked and not converged (unless the budget ends first)
    assert any(e.get("e2_halvings", 0) for e in res.log[1:])
    assert not res.converged, res.reason
    assert res.reason.startswith("E2-blocked") or res.reason in ("max_eval", "max_accepted", "mu > 1e12"), res.reason
    # limits: max_accepted and max_eval are honoured
    res = levenberg_marquardt(ev, y_data, 1e-3, np.array([0.0, 0.0, 0.0]), b, max_accepted=2)
    assert res.iterations <= 2 and res.reason in ("max_accepted",) or res.converged
    res = levenberg_marquardt(ev, y_data, 1e-3, np.array([0.0, 0.0, 0.0]), b, max_eval=3)
    assert res.evaluations <= 3


ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
COARSE = ["--ny", "4", "--h-y0", "0.5", "--h-coh", "0.5", "--h-far", "1.5", "--h-leg", "1.5", "--delta", "1.6"]


def test_forward_reuses_kernels_and_resets(tmp_path):
    from tslid.inverse.forward import Forward
    subprocess.run([sys.executable, os.path.join(ROOT, "src", "tslid", "build_tpeel_inp.py"), "--outdir", str(tmp_path),
                    "--job", "c", "--law", "alpha", "--alpha", "0", "--Gc", "0.4", "--sigc", "2", "--viscosity", "1e-4",
                    "--n-inc", "800"] + COARSE, check=True, capture_output=True)
    F = Forward(str(tmp_path / "c.inp"), max_increments=20, linsolve="superlu_mmd")   # deterministic solver
    edges = {"w": np.linspace(0.0, 0.02, 6)}                         # 20 increments reach delta ~0.024
    th0 = F.theta_true()
    a = F.evaluate(th0, edges)
    caches = F.S.jit_cache_sizes()
    b = F.evaluate(th0 + np.array([0.1, -0.05, 0.5]), edges)
    c = F.evaluate(th0, edges)
    assert F.S.jit_cache_sizes() == caches                          # new theta: no recompilation
    for x in (a, b, c):                                              # stopped by max_increments, bins covered
        assert "max_increments" in x["message"] and "obs" in x
    assert np.array_equal(a["P"], c["P"]) and np.array_equal(a["S"], c["S"])   # state fully reset
    assert np.abs(b["P"] - a["P"]).max() > 0
    y, Sb = a["obs"]["w"]
    assert y.shape == (5,) and Sb.shape == (5, 3)
