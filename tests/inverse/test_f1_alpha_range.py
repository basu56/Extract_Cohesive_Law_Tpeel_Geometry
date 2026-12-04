"""F1.1 V1 addition: the alpha-family law used by tslid.fe at the F1 alpha box ends alpha in {-10, 20}.

Units: mm, MPa, N/mm.  K0 = 8500 (A4).  The production truths span alpha in [-3, 7] (tests/fe/test_s2_law.py covers
that range against tslid.laws); the F1 search box alpha in [-10, 20] (user decision 2026-12-04) is new range.
Parameter sets: sigc at the ends of the F1 grids (10, 80 MPa) x alpha in {-10, 20} x Gc in the B5 search box where
admissible (phi_e < 1); the hardest point (sigc 80, Gc 0.4) has phi_e = 0.94.

Checks (no new derivative is introduced; S5a sensitivities are unchanged code):
- E2 at the F1 limit phi_max = 1 and E3 (df > d0 > 0): laws.AlphaLaw.check_energy_constraints(phi_max=1).
- laws_jax.law_params / traction / damage equal tslid.laws to 1e-12 sigc (as test_s2_law, extended range).
- E1 exact Gc: Gauss-Legendre quadrature of the laws_jax traction over [0, df], independent of g(alpha),
  |W / Gc - 1| <= 1e-10; s_integral(1) = g(alpha).
- E3 shape: sigma(d0) = sigc, sigma(df) = 0, sigma non-increasing and >= 0 on [d0, df], D non-decreasing in [0, 1].
- Forward-mode derivatives of traction w.r.t. (Gc, alpha) are finite on the softening branch (no overflow of
  expm1 at the box ends).
A single-element tslid.fe check against ABAQUS at alpha = -10, 20 does not exist (the Phase 0 single-element runs
cover alpha in [-3, 7]); reported in results/inverse/F1_family/README.md.
"""
import math

import jax
import jax.numpy as jnp
import numpy as np
import pytest

import tslid.fe  # noqa: F401  (enables float64)
from tslid import laws
from tslid.fe import laws_jax as LJ

K0 = 8500.0
ALPHAS = (-10.0, 20.0)
CASES = [(s, g, a) for a in ALPHAS for s, g in ((10.0, 0.1), (10.0, 0.4), (10.0, 0.8), (80.0, 0.4), (80.0, 0.8))]


def _gl_integral(f, a, b, panels=400, order=20):
    x, w = np.polynomial.legendre.leggauss(order)
    edges = np.linspace(a, b, panels + 1)
    tot = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        xm, xr = 0.5 * (hi + lo), 0.5 * (hi - lo)
        tot += xr * float(np.dot(w, f(xm + xr * x)))
    return tot


@pytest.mark.parametrize("sigc,Gc,alpha", CASES)
def test_e2_e3_at_f1_limit(sigc, Gc, alpha):
    L = laws.AlphaLaw(K0, sigc, Gc, alpha)
    assert L.phi_e < 1.0
    L.check_energy_constraints(phi_max=1.0)


@pytest.mark.parametrize("sigc,Gc,alpha", CASES)
def test_laws_jax_matches_tslid_laws(sigc, Gc, alpha):
    L = laws.AlphaLaw(K0, sigc, Gc, alpha)
    d0, df = LJ.law_params(K0, sigc, Gc, alpha)
    assert abs(float(d0) - L.d0) <= 1e-15 * L.d0
    assert abs(float(df) - L.df) <= 1e-13 * L.df
    d = np.r_[np.linspace(0.0, 1.3 * L.df, 4001), L.d0, L.df, 0.5 * (L.d0 + L.df)]
    t = np.asarray(LJ.traction(jnp.asarray(d), K0, sigc, Gc, alpha))
    D = np.asarray(LJ.damage(jnp.asarray(d), K0, sigc, Gc, alpha))
    assert np.abs(t - np.array([L.traction(x) for x in d])).max() <= 1e-12 * sigc
    assert np.abs(D - np.array([L.damage(x) for x in d])).max() <= 1e-12


@pytest.mark.parametrize("sigc,Gc,alpha", CASES)
def test_e1_exact_gc(sigc, Gc, alpha):
    d0, df = (float(v) for v in LJ.law_params(K0, sigc, Gc, alpha))

    def f(x):
        return np.asarray(LJ.traction(jnp.asarray(x), K0, sigc, Gc, alpha))
    W = _gl_integral(f, 0.0, d0, panels=4) + _gl_integral(f, d0, df)
    assert abs(W / Gc - 1.0) <= 1e-10, W
    assert abs(float(LJ.s_integral(1.0, alpha)) - laws.g_alpha(alpha)) <= 1e-14


@pytest.mark.parametrize("sigc,Gc,alpha", CASES)
def test_e3_shape(sigc, Gc, alpha):
    d0, df = (float(v) for v in LJ.law_params(K0, sigc, Gc, alpha))
    assert df > d0 > 0.0
    assert abs(float(LJ.traction(d0, K0, sigc, Gc, alpha)) - sigc) <= 1e-12 * sigc
    assert float(LJ.traction(df, K0, sigc, Gc, alpha)) == 0.0
    d = np.linspace(d0, df, 20001)
    t = np.asarray(LJ.traction(jnp.asarray(d), K0, sigc, Gc, alpha))
    assert t.min() >= 0.0
    assert np.all(np.diff(t) <= 1e-12 * sigc)
    dd = np.linspace(0.0, 1.2 * df, 20001)
    D = np.asarray(LJ.damage(jnp.asarray(dd), K0, sigc, Gc, alpha))
    assert D.min() >= 0.0 and D.max() <= 1.0 and np.all(np.diff(D) >= -1e-15)


@pytest.mark.parametrize("sigc,Gc,alpha", CASES)
def test_derivatives_finite(sigc, Gc, alpha):
    d0, df = (float(v) for v in LJ.law_params(K0, sigc, Gc, alpha))
    d = jnp.asarray(np.linspace(d0, df, 201)[1:-1])
    jac = jax.jacfwd(lambda p: LJ.traction(d, K0, sigc, p[0], p[1]))(jnp.array([Gc, alpha]))
    assert np.all(np.isfinite(np.asarray(jac)))
