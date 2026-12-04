"""F1 family tools (src/tslid/inverse/family.py) on an analytic misfit, and the D41 phi_max keyword.

Analytic misfit: y(ln sigc, ln Gc, alpha) = a (ln Gc - g0) + b (alpha - a0 - k u) + c u e,  u = ln sigc - ln s0,
with e orthogonal to a and b, data y = 0.  At fixed sigc the minimum over (ln Gc, alpha) is ln Gc* = g0,
alpha* = a0 + k u, with RMS residual r* = |c u| |e| / sqrt(n) / P_peak -- a valley of known shape.
"""
import importlib.util
import math
import os
import subprocess
import sys

import numpy as np
import pytest

from tslid import laws
from tslid.inverse import family as fam
from tslid.inverse.gauss_newton import Bounds, levenberg_marquardt

K0 = 8500.0


# --------------------------------------------------------------------------------------------------- law level
@pytest.mark.parametrize("alpha", [-5.0, -1.0, -2e-5, 0.0, 3e-5, 1.0, 7.0, 10.0])
@pytest.mark.parametrize("sigc", [10.0, 40.0, 80.0])
def test_dissipation_closed_form(sigc, alpha):
    Gc = 0.4
    d0, df = fam.law_points(K0, sigc, Gc, alpha)
    lw = laws.AlphaLaw(K0, sigc, Gc, alpha)
    assert abs(df - lw.df) <= 1e-12 * df and abs(d0 - lw.d0) <= 1e-15
    assert abs(float(fam.dissipation(df, K0, sigc, Gc, alpha)) - Gc) <= 1e-12 * Gc
    assert float(fam.dissipation(2 * df, K0, sigc, Gc, alpha)) == Gc
    # W = cumulative integral of the traction (fine trapezoid; the kink d0 is a grid node)
    d = np.unique(np.r_[np.linspace(0, df, 400001), d0])
    s = fam.traction(d, K0, sigc, Gc, alpha)
    Wq = np.r_[0.0, np.cumsum(0.5 * (s[1:] + s[:-1]) * np.diff(d))]
    assert np.max(np.abs(fam.dissipation(d, K0, sigc, Gc, alpha) - Wq)) <= 2e-6 * Gc
    # traction = laws.AlphaLaw (the reference implementation) at sample points
    for x in np.linspace(0, 1.1 * df, 23):
        assert abs(float(fam.traction(x, K0, sigc, Gc, alpha)) - lw.traction(x)) <= 1e-9 * sigc


def test_small_alpha_branch_continuous():
    for x in (0.1, 0.5, 0.9, 1.0):
        al = 1.01e-5
        b = fam._int_s(x, al)                                        # closed form (|alpha| >= 1e-5)
        a = x - 0.5 * x ** 2 - al * (0.25 * x ** 2 - x ** 3 / 6.0)   # the series branch's formula, same alpha
        assert abs(a - b) < 1e-9                                     # truncation O(alpha^2) + rounding eps/alpha


def test_phi_e_ge_1_rejected():
    sig = math.sqrt(2 * K0 * 0.4)
    with pytest.raises(ValueError):
        fam.law_points(K0, sig * (1 + 1e-9), 0.4, 0.0)
    fam.law_points(K0, 0.99 * sig, 0.4, 0.0)


# ---------------------------------------------------------------------------------------------- analytic valley
class Valley:
    def __init__(self, n=50, s0=40.0, g0=math.log(0.4), a0=0.0, k=13.0, c=0.02, P_peak=500.0, seed=1):
        rng = np.random.default_rng(seed)
        Q, _ = np.linalg.qr(rng.standard_normal((n, 3)))
        self.a, self.b, self.e = 50.0 * Q[:, 0], 5.0 * Q[:, 1], Q[:, 2] * math.sqrt(n)   # |e| = sqrt(n)
        self.s0, self.g0, self.a0, self.k, self.c, self.P = s0, g0, a0, k, c * P_peak, P_peak
        self.n = n

    def y(self, sigc, th):
        u = math.log(sigc / self.s0)
        return self.a * (th[0] - self.g0) + self.b * (th[1] - self.a0 - self.k * u) + self.c * u * self.e

    def S(self, sigc, th):
        return np.stack([self.a, self.b], 1)

    def r_star(self, sigc):
        return abs(self.c * math.log(sigc / self.s0)) / self.P


def solve_with_lm(V, bounds, s):
    def solve(sg, th0):
        res = levenberg_marquardt(lambda th: (V.y(sg, th), V.S(sg, th), {"ok": True}), np.zeros(V.n), s, th0,
                                  bounds, max_step=[0.5, 3.0])
        return dict(theta=res.theta.tolist(), J=res.J, converged=res.converged, reason=res.reason,
                    evaluations=res.evaluations, r=fam.misfit_r(res.J, V.n, s, V.P))
    return solve


def f1_bounds(sigc):
    return Bounds(lo=np.array([math.log(0.1), -5.0]), hi=np.array([math.log(0.8), 10.0]), names=("ln_Gc", "alpha"),
                  lnK0=math.log(K0), e2="backtrack", fixed=dict(sigc=sigc), phi_max=fam.PHI_MAX_F1)


def test_trace_chain_recovers_valley():
    V = Valley()
    b = f1_bounds(40.0)
    s = 1e-3 * V.P
    up = [40.0, 43.0, 47.0, 52.0]
    rows = fam.trace_chain(up, [V.g0, V.a0], solve_with_lm(V, b, s), b, K0)
    assert [r["start"] for r in rows][:2] == ["neighbour", "neighbour"] and rows[2]["start"] == "secant"
    for r in rows:
        u = math.log(r["sigc"] / V.s0)
        assert r["converged"], r["reason"]
        # LM stops at a relative step < xtol = 1e-6 (relative to max(1, |theta|)); allow 10 xtol
        tol = lambda v: 1e-5 * max(1.0, abs(v))  # noqa: E731
        assert abs(r["theta"][0] - V.g0) < tol(V.g0) and abs(r["theta"][1] - (V.a0 + V.k * u)) < tol(V.k * u)
        assert abs(r["r"] - V.r_star(r["sigc"])) < 1e-9
    # the secant predictor is exact on a linear valley: the third point starts on it
    u2 = math.log(47.0 / V.s0)
    assert abs(rows[2]["theta0"][1] - (V.a0 + V.k * u2)) < 1e-6
    # resume: done points are not re-solved
    calls = []
    rows2 = fam.trace_chain(up, [V.g0, V.a0], lambda sg, th: calls.append(sg) or solve_with_lm(V, b, s)(sg, th), b,
                            K0, done={r["sigc"]: r for r in rows[:2]})
    assert calls == [47.0, 52.0] and rows2[0] is rows[0]


def test_trace_chain_box_limited_and_flags():
    V = Valley()
    b = f1_bounds(40.0)
    s = 1e-3 * V.P
    down = [37.0, 30.0, 25.0, 20.0]          # alpha* = 13 ln(sigc/40) < -5 below sigc = 27.1
    rows = fam.trace_chain(down, [V.g0, V.a0], solve_with_lm(V, b, s), b, K0)
    for r in rows:
        r.update(sigc=r["sigc"], ln_Gc=r["theta"][0], alpha=r["theta"][1], elements_lcz=10.0)
        r["flags"] = fam.flags(r, b.lo, b.hi)
    lim = [r for r in rows if "box-limited:alpha" in r["flags"]]
    assert [r["sigc"] for r in lim] == [25.0, 20.0]
    for r in lim:
        assert r["alpha"] == -5.0 and r["r"] > V.r_star(r["sigc"])     # the box raises the profile misfit


def test_start_point_raises_Gc_when_inadmissible():
    b = f1_bounds(80.0)
    lg = math.log(0.3)                                    # phi_e(80, 0.3) = 1.25
    th, how = fam.start_point([(math.log(72.0), np.array([lg, 2.0]))], math.log(80.0), b, K0)
    assert how.startswith("raised")
    assert abs(fam.phi_e(K0, 80.0, math.exp(th[0])) - 0.98) < 1e-12 and th[1] == 2.0


def test_members_edges_band_metrics():
    rows = []
    for sg in (10, 20, 30, 35, 40, 45, 50, 60, 80):
        u = math.log(sg / 40.0)
        rows.append(dict(sigc=float(sg), r=1e-3 * math.exp(3.0 * abs(u)) if sg != 40 else 1e-5,
                         phi_e=fam.phi_e(K0, sg, 0.4), Gc=0.4, alpha=13.0 * u, df=fam.law_points(K0, sg, 0.4, 13 * u)[1]))
    m = fam.members(rows, 3e-3)
    assert [r["sigc"] for r in m] == [30.0, 35.0, 40.0, 45.0, 50.0]
    lo, hi, lo_open, hi_open = fam.sigc_edges(rows, 3e-3)
    # ln r linear in ln sigc on each side between the bracketing points -> interpolation exact
    assert abs(lo - 40 * math.exp(-math.log(3) / 3)) < 1e-9 and abs(hi - 40 * math.exp(math.log(3) / 3)) < 1e-9
    assert not lo_open and not hi_open
    truth = dict(sigc=40.0, Gc=0.4, alpha=0.0)
    s0 = fam.summarize([r for r in rows if r["sigc"] == 40.0], truth, K0)
    assert s0["dW_max"] < 1e-15 and s0["dsig_max"] == 0.0
    s = fam.summarize(m, truth, K0)
    assert s["n"] == 5 and s["sigc"] == (30.0, 50.0) and abs(s["dsig_max"] - 0.25) < 1e-15
    assert 0.0 < s["dW_max"] < 1.0
    # filters (F1.3)
    assert [r["sigc"] for r in fam.filter_sigc(m, 40.0, 0.125)] == [35.0, 40.0, 45.0]
    df_t = fam.law_points(K0, 40.0, 0.4, 0.0)[1]
    assert [r["sigc"] for r in fam.filter_df(m, df_t, 0.0)] == [40.0]
    assert 40.0 in [r["sigc"] for r in fam.filter_W_point(m, truth, K0)]


# ------------------------------------------------------------------------------- D41: phi_max keyword, default
def test_laws_phi_max_default_unchanged():
    lw = laws.AlphaLaw(K0, math.sqrt(2 * K0 * 0.4 * 0.6), 0.4, 0.0)        # phi_e = 0.6
    with pytest.raises(ValueError):
        lw.check_energy_constraints()
    lw.check_energy_constraints(phi_max=1.0)
    laws.AlphaLaw(K0, math.sqrt(2 * K0 * 0.4 * 0.5), 0.4, 0.0).check_energy_constraints()


def test_bounds_admissible_default_identical():
    rng = np.random.default_rng(0)
    b = Bounds(lo=np.array([math.log(10), math.log(0.1), -5.0]), hi=np.array([math.log(60), math.log(0.8), 10.0]))
    assert b.phi_max == 0.5
    for _ in range(20000):
        th = b.lo + rng.random(3) * (b.hi - b.lo)
        assert b.admissible(th) == (b.phi_e(th) <= 0.5)
    cap = np.array([0.5 * (b.lnK0 + math.log(0.4)), math.log(0.4), 0.0])        # phi_e = 1/2 up to rounding
    assert b.admissible(cap) == (b.phi_e(cap) <= 0.5)


def _main_gauss_newton():
    repo = os.path.join(os.path.dirname(__file__), "..", "..")
    try:
        src = subprocess.check_output(["git", "-C", repo, "show", "main:src/tslid/inverse/gauss_newton.py"],
                                      stderr=subprocess.DEVNULL).decode()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git or main not available")
    if "phi_max" in src:
        pytest.skip("main already has phi_max (after the F1 merge)")
    spec = importlib.util.spec_from_loader("gn_main", loader=None)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gn_main"] = mod
    exec(compile(src, "gn_main", "exec"), mod.__dict__)
    return mod


def test_lm_iterates_bit_identical_to_main_with_e2_backtracking():
    """The D37 LM on main and on this branch (default phi_max) give bitwise identical logs, on a misfit whose
    minimum lies beyond the E2 cap so that backtracking is triggered."""
    old = _main_gauss_newton()
    n = 30
    rng = np.random.default_rng(3)
    A = rng.standard_normal((n, 3))
    target = np.array([0.5 * (math.log(K0) + math.log(0.3)) + 0.1, math.log(0.3), 1.0])   # phi_e > 1/2 at target

    def ev(th):
        return A @ (np.asarray(th) - target), A, {"ok": True}

    th0 = np.array([math.log(20.0), math.log(0.4), 0.0])
    out = []
    for mod in (old, sys.modules["tslid.inverse.gauss_newton"]):
        b = mod.default_bounds(math.log(K0))
        res = mod.levenberg_marquardt(ev, np.zeros(n), 1.0, th0, b, max_step=[0.5, 0.5, 3.0])
        out.append(res)
    a, c = out
    assert any(e.get("e2_halvings", 0) > 0 for e in a.log)            # backtracking was exercised
    assert a.reason == c.reason and a.evaluations == c.evaluations and len(a.log) == len(c.log)
    assert np.array_equal(np.asarray(a.theta).view(np.uint64), np.asarray(c.theta).view(np.uint64))
    for e1, e2 in zip(a.log, c.log):                                    # everything except the timing
        assert {k: v for k, v in e1.items() if k != "wall"} == {k: v for k, v in e2.items() if k != "wall"}
