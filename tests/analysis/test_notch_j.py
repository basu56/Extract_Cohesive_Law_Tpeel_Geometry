"""O1 (D34): J integral of the adherends (EDI across strips), face integrals of w N1, cohesive work density.

Units: mm, N, MPa; J in N/mm per unit thickness.  Known answers:
- pure end moment M on a plane-strain strip of height h: J through any cut = M^2 / (2 E' I), E' = E/(1 - nu^2),
  I = h^3/12 (sigma_11 u_1,1 - w = sigma^2/(2E') integrated over the section);
- straight specimen: J is the same through every cut (no face with N1 != 0 between cuts, R = 0), also
  for an end-shear cantilever whose moment varies along x;
- a traction-free inclined face between two cuts: J_left - J_right = - int w N1 dS on that face.
"""
import json
import os
import subprocess
import sys

import numpy as np
import pytest

import tslid.fe  # noqa: F401
from tslid.analysis.notch_j import (DomainJ, FaceIntegral, boundary_edges, edge_geometry, gradient_at,
                                    inverse_work_density, tpeel_face_groups, work_density)
from tslid.fe.elements import BulkModel
from tslid.fe.meshing import beam
from tslid.fe.solve import SparseNewton

E, NU = 70000.0, 0.33
EP = E / (1 - NU ** 2)
ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
BUILDER = os.path.join(ROOT, "src", "tslid", "build_tpeel_inp.py")


def linear_traction_forces(ys, t):
    """Consistent nodal forces of a traction linear between nodes (values t at nodes ys)."""
    f = np.zeros(len(ys))
    for a in range(len(ys) - 1):
        L = ys[a + 1] - ys[a]
        f[a] += L * (2 * t[a] + t[a + 1]) / 6
        f[a + 1] += L * (t[a] + 2 * t[a + 1]) / 6
    return f


def solve(bulk, f_ext, fixed):
    s = SparseNewton(bulk.energy, bulk.n_dof, bulk.elem_dofs, fixed)
    r = s.solve(np.zeros(bulk.n_dof), f_ext, rtol=1e-12)
    assert r.converged
    return r.U


def cantilever_moment(L=20.0, h=2.0, hx=0.25, ny=8, M=50.0, kin="linear", taper=None):
    """Clamped at x = 0, pure moment M (N*mm per unit thickness) at x = L.  taper = (xa, xb, h2): the
    top face slopes linearly from height h at xa to h2 at xb (traction-free inclined face)."""
    X, el, sets = beam(L, 1.0, hx, ny)
    X = X.copy()
    hx_ = np.full(len(X), h)
    if taper is not None:
        xa, xb, h2 = taper
        hx_ = np.interp(X[:, 0], [xa, xb], [h, h2])
    X[:, 1] *= hx_
    bulk = BulkModel(X, el, E, NU, thickness=1.0, kind="Q4IM", kinematics=kin)
    right = sets["right"]
    ys = X[right, 1]
    hr = ys.max()
    I = hr ** 3 / 12
    f = np.zeros(bulk.n_dof)
    f[2 * right] = linear_traction_forces(ys, -M / I * (ys - hr / 2))
    fixed = np.r_[2 * sets["left"], 2 * sets["left"] + 1]
    return bulk, solve(bulk, f, fixed), X


def test_pure_moment_known_answer_and_path_independence():
    M, h = 50.0, 2.0
    bulk, U, _ = cantilever_moment(M=M, h=h)
    exact = M ** 2 / (2 * EP * h ** 3 / 12)
    J = DomainJ(bulk, {"a": (1.0, 3.0), "b": (5.0, 7.0), "c": (10.0, 10.5), "d": (13.0, 18.0)})(U)
    for k, v in J.items():
        assert abs(v / exact - 1) <= 1e-4, (k, v / exact - 1)


def test_pure_moment_svk_small_load():
    M, h = 5.0, 2.0                                     # max strain ~1e-5: SVK = linear to O(strain)
    bulk, U, _ = cantilever_moment(M=M, h=h, kin="svk")
    exact = M ** 2 / (2 * EP * h ** 3 / 12)
    J = DomainJ(bulk, {"b": (5.0, 7.0), "d": (13.0, 18.0)})(U)
    for v in J.values():
        assert abs(v / exact - 1) <= 1e-3


def test_straight_specimen_R_vanishes_end_shear():
    """End-shear cantilever: M varies along x, J is the same through every cut (R = 0 between cuts)."""
    X, el, sets = beam(20.0, 2.0, 0.25, 8)
    bulk = BulkModel(X, el, E, NU, thickness=1.0, kind="Q4IM", kinematics="linear")
    right = sets["right"]
    ys = X[right, 1]
    tau = 1.5 * 10.0 / 2.0 * (1 - ((ys - 1.0) / 1.0) ** 2)            # parabolic shear, total V = 10 N/mm
    f = np.zeros(bulk.n_dof)
    f[2 * right + 1] = linear_traction_forces(ys, tau)
    U = solve(bulk, f, np.r_[2 * sets["left"], 2 * sets["left"] + 1])
    J = DomainJ(bulk, {"a": (2.0, 4.0), "b": (8.0, 9.0), "c": (14.0, 16.0)})(U)
    ref = J["b"]
    assert abs(ref) > 0
    for v in J.values():
        assert abs(v / ref - 1) <= 1e-3
    # no boundary face with N1 != 0 except the two ends
    _, nrm, _ = edge_geometry(X, el, boundary_edges(el))
    mid = edge_geometry(X, el, boundary_edges(el))[0]
    inside = (mid[:, 0] > 1e-9) & (mid[:, 0] < 20 - 1e-9)
    assert np.all(np.abs(nrm[inside, 0]) < 1e-12)


def test_inclined_face_flux_equals_jump_in_J():
    """Taper between x = 8 and 12 (height 2 -> 1.5): J_left = M^2/(2E'I(2)), J_right = M^2/(2E'I(1.5)),
    and the face integral of w N1 on the inclined face equals J_right - J_left."""
    M = 50.0
    bulk, U, X = cantilever_moment(M=M, h=2.0, taper=(8.0, 12.0, 1.5), hx=0.125, ny=16)
    J = DomainJ(bulk, {"left": (3.0, 6.0), "right": (14.0, 18.0)})(U)
    JL, JR = M ** 2 / (2 * EP * 2.0 ** 3 / 12), M ** 2 / (2 * EP * 1.5 ** 3 / 12)
    assert abs(J["left"] / JL - 1) <= 1e-3 and abs(J["right"] / JR - 1) <= 1e-3
    edges = boundary_edges(bulk.elems)
    mid, nrm, _ = edge_geometry(X, bulk.elems, edges)
    slope = (np.abs(nrm[:, 0]) > 1e-9) & (mid[:, 0] > 7.9) & (mid[:, 0] < 12.1)
    assert slope.sum() == int(round(4.0 / 0.125))
    R = FaceIntegral(bulk, {"taper": edges[slope]})(U)["taper"]
    assert abs(R / (J["right"] - J["left"]) - 1) <= 0.02       # edge-evaluated w: O(h) error at the kinks


def test_gradient_on_edge_matches_quadrature_gradient():
    bulk, U, _ = cantilever_moment(M=50.0, taper=(8.0, 12.0, 1.5))
    H = np.asarray(bulk.displacement_gradient(U))
    g = 1 / np.sqrt(3)
    for e in (0, 37, len(bulk.elems) // 2, len(bulk.elems) - 1):
        for qi, (xi, eta) in enumerate([(-g, -g), (g, -g), (-g, g), (g, g)]):
            assert np.allclose(gradient_at(bulk, e, xi, eta, U), H[e, qi], rtol=1e-10, atol=1e-14)


@pytest.mark.parametrize("alpha", [-3.0, 0.0, 0.3, 7.0])
def test_work_density(alpha):
    from tslid.fe.laws_jax import law_params, traction
    K0, sigc, Gc = 8500.0, 30.0, 0.4
    d0, df = (float(v) for v in law_params(K0, sigc, Gc, alpha))
    assert abs(float(work_density(df, K0, sigc, Gc, alpha)) / Gc - 1) <= 1e-12
    assert abs(float(work_density(2 * df, K0, sigc, Gc, alpha)) - Gc) == 0.0
    d = np.linspace(1e-6, df * 0.999, 4001)
    h = 1e-8
    dW = (work_density(d + h, K0, sigc, Gc, alpha) - work_density(d - h, K0, sigc, Gc, alpha)) / (2 * h)
    sig = np.array([float(traction(x, K0, sigc, Gc, alpha)) for x in d])
    assert np.abs(dW - sig).max() <= 1e-5 * sigc
    x = inverse_work_density(0.995, K0, sigc, Gc, alpha)
    assert abs(float(work_density(x, K0, sigc, Gc, alpha)) / Gc - 0.995) <= 1e-6


@pytest.fixture(scope="module")
def coarse_deck(tmp_path_factory):
    d = tmp_path_factory.mktemp("o1deck")
    subprocess.run([sys.executable, BUILDER, "--outdir", str(d), "--job", "c_el", "--law", "elastic", "--n-inc", "4",
                    "--ny", "4", "--h-y0", "0.5", "--h-coh", "0.5", "--h-far", "1.5", "--h-leg", "1.5"],
                   check=True, capture_output=True)
    return d


def test_tpeel_faces_classified(coarse_deck):
    """Every boundary edge of the T-peel adherends with N1 != 0 is on a leg face, a taper or the end."""
    from tslid.fe.tpeel import TPeelModel
    m = TPeelModel(str(coarse_deck / "c_el.inp"))
    p = json.load(open(coarse_deck / "c_el.json"))["params"]
    g = tpeel_face_groups(m.coords, m.bulk.elems, p)
    assert all(len(v) > 0 for v in g.values())
    _, nrm, L = edge_geometry(m.coords, m.bulk.elems, g["leg_x0"])
    assert np.allclose(nrm[:, 0], -1.0)
    # x = 0 face: both adherends, from the groove floor to the leg end
    assert abs(L.sum() - 2 * (p["H"] - p["groove"] + p["leg_h"])) <= 1e-9
    _, nrm, L = edge_geometry(m.coords, m.bulk.elems, g["leg_xH"])
    assert np.allclose(nrm[:, 0], 1.0) and abs(L.sum() - 2 * p["leg_h"]) <= 1e-9
    _, nrm, L = edge_geometry(m.coords, m.bulk.elems, g["taper"])
    assert abs(L.sum() - 2 * np.hypot(p["taper"], p["groove"])) <= 1e-9
