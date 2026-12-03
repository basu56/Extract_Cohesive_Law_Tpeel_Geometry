"""energy_balance.py -- macroscopic energy-balance baseline (I0, D33).

Units: mm, N, MPa (N/mm^2), N/mm for energy release rates.  Pure numpy/scipy.

What this computes (and what it is not): the Irwin--Kies energy release rate of the *specimen*,

    G_inf = P^2 C'(l) / (2 W),

with the crack length l inferred from the measured load-point compliance C = u/P through a
compliance calibration C(a) of the same model.  G_inf is a macroscopic quantity (D32).  It is not a
traction--separation law and is never called a fracture constitutive law.

Standard sources: Irwin--Kies compliance method (e.g. Anderson 2017, Fracture Mechanics, 4th ed.,
sec. 2.4; Zehnder 2012, Fracture Mechanics, ch. 2); effective-length (root-rotation) form of the
beam compliance after Gross & Srawley (1966).

Calibration form (fit), a = crack-front x position, E' = E/(1 - nu^2) (plane strain):

    C(a) = kappa * 8 / (E' W H^3) * (a + gamma H / (2 sqrt 3))^3 + C0.

kappa, gamma, C0 are fitted by relative least squares: for fixed gamma the model is linear in
(kappa, C0); gamma is found by a bounded 1-D search.  The pchip of the same table is the other
representation; the inverse l = C^{-1}(c) is always taken on the pchip (monotone, interpolates the
table exactly).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import minimize_scalar

SQ3 = np.sqrt(3.0)


def e_prime(E, nu):
    """Plane-strain modulus E' = E / (1 - nu^2), MPa."""
    return E / (1.0 - nu * nu)


# ----------------------------------------------------------------------------- fit form
def gs_compliance(a, kappa, gamma, C0, Ep, W, H):
    """Gross--Srawley effective-length compliance, mm/N.  a in mm (x position of the front)."""
    return kappa * 8.0 / (Ep * W * H ** 3) * (np.asarray(a) + gamma * H / (2.0 * SQ3)) ** 3 + C0


def gs_dcompliance(a, kappa, gamma, C0, Ep, W, H):
    """dC/da of the fit form, 1/N."""
    return 3.0 * kappa * 8.0 / (Ep * W * H ** 3) * (np.asarray(a) + gamma * H / (2.0 * SQ3)) ** 2


def fit_gross_srawley(a, C, Ep, W, H, gamma_bounds=(-40.0, 40.0)):
    """Relative least-squares fit of the Gross--Srawley form to a compliance table.

    Parameters: a (mm), C (mm/N), Ep (MPa), W, H (mm).  For fixed gamma, (kappa, C0) solve a weighted
    linear least-squares problem (weights 1/C); gamma minimises the relative residual norm.
    Returns dict(kappa, gamma, C0, rms_rel, max_rel, rms_abs).
    """
    a = np.asarray(a, float)
    C = np.asarray(C, float)
    w = 1.0 / C
    k0 = 8.0 / (Ep * W * H ** 3)

    def solve(g):
        A = np.column_stack([k0 * (a + g * H / (2.0 * SQ3)) ** 3, np.ones_like(a)]) * w[:, None]
        x, *_ = np.linalg.lstsq(A, C * w, rcond=None)
        r = A @ x - C * w
        return x, r

    obj = lambda g: float(np.sum(solve(g)[1] ** 2))  # noqa: E731
    g = float(minimize_scalar(obj, bounds=gamma_bounds, method="bounded",
                              options=dict(xatol=1e-10, maxiter=500)).x)
    for width in (1e-3, 1e-6):                                     # polish (bounded Brent stalls ~1e-8)
        g = float(minimize_scalar(obj, bounds=(g - width, g + width), method="bounded",
                                  options=dict(xatol=1e-14, maxiter=500)).x)
    (kappa, C0), r = solve(g)
    Cf = gs_compliance(a, kappa, g, C0, Ep, W, H)
    return dict(kappa=float(kappa), gamma=g, C0=float(C0), rms_rel=float(np.sqrt(np.mean(r ** 2))),
                max_rel=float(np.max(np.abs(r))), rms_abs=float(np.sqrt(np.mean((Cf - C) ** 2))))


# ----------------------------------------------------------------------------- calibration
@dataclass
class Calibration:
    """Compliance calibration C(a) from a table; C'(a) from 'pchip' or 'fit'; inverse on the pchip.

    a: crack-front positions (mm, strictly increasing); C: load-point compliance (mm/N, strictly
    increasing).  Ep, W, H: plane-strain modulus (MPa), width and arm thickness (mm).
    """
    a: np.ndarray
    C: np.ndarray
    Ep: float
    W: float
    H: float
    dmode: str = "pchip"

    def __post_init__(self):
        self.a = np.asarray(self.a, float)
        self.C = np.asarray(self.C, float)
        if np.any(np.diff(self.a) <= 0):
            raise ValueError("a must be strictly increasing")
        if np.any(np.diff(self.C) <= 0):
            raise ValueError("compliance table is not monotone increasing in a")
        self.pchip = PchipInterpolator(self.a, self.C, extrapolate=False)
        self.dpchip = self.pchip.derivative()
        self.fit = fit_gross_srawley(self.a, self.C, self.Ep, self.W, self.H)

    # forward maps
    def C_pchip(self, a):
        return self.pchip(a)

    def C_fit(self, a):
        f = self.fit
        return gs_compliance(a, f["kappa"], f["gamma"], f["C0"], self.Ep, self.W, self.H)

    def dC_pchip(self, a):
        return self.dpchip(a)

    def dC_fit(self, a):
        f = self.fit
        return gs_dcompliance(a, f["kappa"], f["gamma"], f["C0"], self.Ep, self.W, self.H)

    def dC(self, a, mode=None):
        """C'(a) in 1/N with the chosen representation ('pchip' or 'fit'); NaN outside the table for
        pchip, and NaN for NaN a."""
        mode = mode or self.dmode
        a = np.asarray(a, float)
        if mode == "pchip":
            return self.dC_pchip(a)
        out = self.dC_fit(a)
        return np.where((a >= self.a[0]) & (a <= self.a[-1]), out, np.nan)

    def central_difference(self):
        """Central difference of the table at interior nodes: (a_i, (C_{i+1} - C_{i-1}) / (a_{i+1} - a_{i-1}))."""
        return self.a[1:-1], (self.C[2:] - self.C[:-2]) / (self.a[2:] - self.a[:-2])

    def inverse(self, c, tol=1e-12, iters=200):
        """l = C_pchip^{-1}(c) by vectorised bisection on [a_min, a_max] (the pchip is monotone).
        Returns (l, flag) with flag 0 = inside, -1 = below C(a_min), +1 = above C(a_max), 2 = not finite.
        Out-of-range values return NaN (they are reported, not clipped)."""
        c = np.atleast_1d(np.asarray(c, float))
        lo = np.full(c.shape, self.a[0])
        hi = np.full(c.shape, self.a[-1])
        flag = np.zeros(c.shape, int)
        flag[c < self.C[0]] = -1
        flag[c > self.C[-1]] = 1
        flag[~np.isfinite(c)] = 2
        ok = flag == 0
        for _ in range(iters):
            mid = 0.5 * (lo + hi)
            f = self.pchip(mid) - c
            up = f > 0
            hi = np.where(ok & up, mid, hi)
            lo = np.where(ok & ~up, mid, lo)
            if np.max(np.where(ok, hi - lo, 0.0), initial=0.0) <= tol:
                break
        ell = np.where(ok, 0.5 * (lo + hi), np.nan)
        return ell, flag


def g_inf(P, dC, W):
    """Irwin--Kies energy release rate G_inf = P^2 C' / (2 W), N/mm.  P in N, dC in 1/N, W in mm."""
    return np.asarray(P, float) ** 2 * np.asarray(dC, float) / (2.0 * W)
