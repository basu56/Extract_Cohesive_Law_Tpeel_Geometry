"""notch_j.py -- J integral of the T-peel adherends and the notch-tip work density (O1, D34).

Units: mm, N, MPa.  J and work densities in N/mm (= N*mm/mm^2); P total (N) over the width W (mm).
Needs the `fe` extra (jax, tatva): it evaluates the fields of a tslid.fe ``BulkModel`` state.

Theory (reference configuration, quasi-static, no body force, homogeneous hyperelastic adherends).
The Eshelby tensor  Sigma = w I - H^T P  (H = grad_X u, P = first Piola-Kirchhoff stress, w the strain
energy density) is divergence-free, so for each adherend  oint Sigma N . e1 dS = 0.  With a nodal field
q(X) the domain form (EDI) is

    J_q = int_A (H_i1 P_iJ - w delta_1J) q_,J dA = - oint q Sigma_1J N_J dS.

``DomainJ`` uses q = q(X1) ramping from 0 to 1 across a vertical strip [x1, x2] of the arms (1 on the
crack-tip side).  Then J_q equals the flux of Sigma through everything to the left of the strip
(load face, leg faces, tapers left of it), or, equally, minus the flux through everything to its right.
Between two strips s1 (left) and s2 (right) with only traction-free faces in between:

    J_s1 - J_s2 = - int_between w N1 dS                                     (R terms of those faces).

For the T-peel (O1 PLAN.md, verified in tests and in A1):
    J(strip in x_n..a0) = -(P/W) sin(theta1) + R_leg + R_taper   = Phi(delta*(a0)) - Phi(delta(L)) - R_end
with R_* = int w N1 dS on those faces (``FaceIntegral``) and Phi the cohesive work density.

``FaceIntegral`` evaluates int w N1 dS directly on boundary edges, with H (including the incompatible
modes of Q4IM, same Taylor-modified form as tslid.fe.elements) evaluated on the edge.  It is the
independent check of the decomposition; it is less accurate than the EDI near re-entrant corners.

All quantities computed here from interior fields (J by EDI, R terms, Phi with the known law) are
simulation-only (PHYSICS_GATES G6).  Measurable: P, theta1 (rotation of the loaded leg end) and delta*.
"""
from __future__ import annotations

import jax
import jax.numpy as jnp
import numpy as np

from tslid.fe.elements import _Q4, _centroid_geometry
from tslid.fe.kinematics import lame

# local edges of a counter-clockwise Q4: (node a, node b, fixed natural coordinate)
_EDGES = ((0, 1), (1, 2), (2, 3), (3, 0))


def _edge_natural(k, s):
    """Natural coordinates (xi, eta) on local edge k at edge parameter s in [-1, 1] (from node a to b)."""
    return {0: (s, -1.0), 1: (1.0, s), 2: (-s, 1.0), 3: (-1.0, -s)}[k]


def strip_q(coords, x1, x2):
    """Nodal q(X1): 0 for X1 <= x1, 1 for X1 >= x2, linear in between (1 on the crack-tip side)."""
    if not x2 > x1:
        raise ValueError("strip needs x2 > x1")
    return np.clip((np.asarray(coords)[:, 0] - x1) / (x2 - x1), 0.0, 1.0)


def _energy_and_stress(bulk):
    lam, mu = lame(bulk.E, bulk.nu)
    psi = bulk._psi

    def f(H):
        w = psi(H, lam, mu)
        P = jax.grad(lambda h: jnp.sum(psi(h, lam, mu)))(H)
        return w, P
    return f


class DomainJ:
    """EDI J (N/mm, per unit thickness) across vertical strips of a ``BulkModel``.

    Args:
        bulk: tslid.fe.elements.BulkModel (Q4 or Q4IM; any kinematics).
        strips: {name: (x1, x2)} in mm.  The strip must cross only bodies whose boundary inside it has
            N1 = 0 and no traction (otherwise those faces enter J_q).
    Call with the full vector U (BulkModel layout) -> {name: J}.
    """

    def __init__(self, bulk, strips):
        self.bulk, self.names = bulk, list(strips)
        _, _, jq = _centroid_geometry(bulk.coords, bulk.elems)
        wq = np.asarray(_Q4.quad_weights)
        grads = []
        for name in self.names:
            q = strip_q(bulk.coords, *strips[name])
            g = np.array(bulk.op.grad(jnp.asarray(q)[:, None]))[:, :, 0, :]               # (e, q, 2), writable
            qe = q[bulk.elems]
            g[np.ptp(qe, axis=1) == 0.0] = 0.0          # constant q: exact zero (op.grad leaves ~1e-17)
            grads.append(g)
        G = np.stack(grads)                                                              # (s, e, q, 2)
        sel = np.nonzero(np.abs(G).sum(axis=(0, 2, 3)) > 0)[0]
        self.elements = sel
        self.n_el_strip = {n: int(np.count_nonzero(np.abs(g).sum(axis=(1, 2)) > 0)) for n, g in zip(self.names, G)}
        self._G = jnp.asarray(G[:, sel])
        self._wdet = jnp.asarray((jq * wq[None, :])[sel])
        ws = _energy_and_stress(bulk)

        def j_all(U):
            H = bulk.displacement_gradient(U)[sel]                                       # (e, q, a, i)
            w, P = ws(H)
            c = jnp.einsum("eqi,eqiJ->eqJ", H[..., :, 0], P)                             # H_i1 P_iJ
            c = c.at[..., 0].add(-w)
            return jnp.einsum("eqJ,seqJ,eq->s", c, self._G, self._wdet)

        self._f = jax.jit(j_all)

    def __call__(self, U):
        v = np.asarray(self._f(jnp.asarray(U)))
        return {n: float(x) for n, x in zip(self.names, v)}


def boundary_edges(elems):
    """(n_b, 2) array of (element, local edge) for the edges that belong to one element only."""
    seen = {}
    for e, conn in enumerate(np.asarray(elems)):
        for k, (a, b) in enumerate(_EDGES):
            key = tuple(sorted((int(conn[a]), int(conn[b]))))
            seen.setdefault(key, []).append((e, k))
    return np.array([v[0] for v in seen.values() if len(v) == 1], dtype=np.int64).reshape(-1, 2)


def edge_geometry(coords, elems, edges):
    """Midpoints (n, 2), outward unit normals (n, 2) and lengths (n,) of (element, local edge) pairs
    (counter-clockwise elements: outward normal = (dy, -dx)/len)."""
    X = np.asarray(coords)[np.asarray(elems)]
    e, k = edges[:, 0], edges[:, 1]
    a = np.array([_EDGES[i][0] for i in k])
    b = np.array([_EDGES[i][1] for i in k])
    Xa, Xb = X[e, a], X[e, b]
    d = Xb - Xa
    L = np.linalg.norm(d, axis=1)
    n = np.c_[d[:, 1], -d[:, 0]] / L[:, None]
    return 0.5 * (Xa + Xb), n, L


def _shape_derivatives_np(xi, eta):
    return np.asarray(_Q4.shape_function_derivative(jnp.array([xi, eta])))             # (2, 4)


def gradient_at(bulk, elem, xi, eta, U):
    """H = grad_X u (2, 2) of element ``elem`` at natural point (xi, eta), incompatible modes included
    exactly as tslid.fe.elements.BulkModel (Taylor modification with the centre Jacobian)."""
    X = bulk.coords[bulk.elems[elem]]
    u, a = bulk.split(np.asarray(U))
    dN = _shape_derivatives_np(xi, eta)
    J = dN @ X
    dNdX = np.linalg.solve(J, dN)
    H = (np.asarray(u)[bulk.elems[elem]].T @ dNdX.T)                                    # H[a, i]
    if bulk.n_modes:
        dN0 = _shape_derivatives_np(0.0, 0.0)
        J0 = dN0 @ X
        g = (np.linalg.det(J0) / np.linalg.det(J)) * (np.linalg.inv(J0) @ np.array([[-2 * xi, 0.0], [0.0, -2 * eta]])).T
        H = H + np.asarray(a)[elem].T @ g                                                # sum_k a[k, a] g[k, i]
    return H


class FaceIntegral:
    """int w N1 dS (N/mm per unit thickness) over groups of boundary edges of a ``BulkModel``.

    Args:
        bulk: BulkModel.
        groups: {name: (n, 2) array of (element, local edge)}.
        n_gauss: Gauss points per edge (default 3).
    """

    def __init__(self, bulk, groups, n_gauss=3):
        self.bulk, self.names = bulk, list(groups)
        s, ws = np.polynomial.legendre.leggauss(n_gauss)
        rows = []
        for gi, name in enumerate(self.names):
            edges = np.asarray(groups[name]).reshape(-1, 2)
            if len(edges) == 0:
                continue
            _, nrm, L = edge_geometry(bulk.coords, bulk.elems, edges)
            for (e, k), n1, l in zip(edges, nrm[:, 0], L):
                for sp, wp in zip(s, ws):
                    rows.append((gi, e, *_edge_natural(int(k), sp), n1 * wp * 0.5 * l))
        R = np.array(rows) if rows else np.zeros((0, 5))
        self._group = R[:, 0].astype(int)
        e = R[:, 1].astype(int)
        xi, eta = R[:, 2], R[:, 3]
        self._weight = R[:, 4]
        Xe = bulk.coords[bulk.elems[e]]                                                  # (p, 4, 2)
        dN = np.stack([_shape_derivatives_np(x, y) for x, y in zip(xi, eta)])           # (p, 2, 4)
        J = np.einsum("pin,pnj->pij", dN, Xe)
        dNdX = np.linalg.solve(J, dN)                                                    # (p, 2, 4)
        self._nodes = bulk.elems[e]
        self._dNdX = dNdX
        if bulk.n_modes:
            dN0 = np.asarray(_Q4.shape_function_derivative(jnp.zeros(2)))
            J0 = np.einsum("in,pnj->pij", dN0, Xe)
            dphi = np.zeros((len(e), 2, 2))
            dphi[:, 0, 0], dphi[:, 1, 1] = -2 * xi, -2 * eta
            g = np.einsum("pij,pjk->pki", np.linalg.inv(J0), dphi)
            self._g = g * (np.linalg.det(J0) / np.linalg.det(J))[:, None, None]
        self._elem = e
        lam, mu = lame(bulk.E, bulk.nu)
        self._psi = lambda H: np.asarray(bulk._psi(jnp.asarray(H), lam, mu))

    def __call__(self, U):
        u, a = self.bulk.split(np.asarray(U))
        u = np.asarray(u)
        H = np.einsum("pna,pin->pai", u[self._nodes], self._dNdX)
        if self.bulk.n_modes:
            H = H + np.einsum("pka,pki->pai", np.asarray(a)[self._elem], self._g)
        w = self._psi(H)
        out = np.bincount(self._group, weights=w * self._weight, minlength=len(self.names))
        return {n: float(out[i]) for i, n in enumerate(self.names)}


class FaceFlux:
    """Full Eshelby flux int Sigma_1J N_J dS = int (w N1 - H_i1 P_iJ N_J) dS (N/mm per unit thickness) over
    groups of boundary edges, H edge-evaluated (incompatible modes included, as ``FaceIntegral``) and P the
    first Piola-Kirchhoff stress of the bulk energy.  With q = 1 on the faces' side, J_q = - this flux.
    On the loaded T-peel face (N = e2, rigid motion with theta1, force (0, P)) the continuum value is
    -(P/W) sin(theta1) (O1 PLAN.md); used as the direct check of that load-face term.
    """

    def __init__(self, bulk, groups, n_gauss=3):
        self.fi = FaceIntegral(bulk, groups, n_gauss)
        s, ws = np.polynomial.legendre.leggauss(n_gauss)
        nrm = []
        for name in self.fi.names:
            edges = np.asarray(groups[name]).reshape(-1, 2)
            if len(edges) == 0:
                continue
            _, n, L = edge_geometry(bulk.coords, bulk.elems, edges)
            for nn, l in zip(n, L):
                for wp in ws:
                    nrm.append((nn[0], nn[1], wp * 0.5 * l))
        self._n = np.array(nrm).reshape(-1, 3)
        lam, mu = lame(bulk.E, bulk.nu)
        psi = bulk._psi
        self._P = jax.jit(jax.vmap(jax.grad(lambda h: jnp.sum(psi(h, lam, mu)))))

    def __call__(self, U):
        fi = self.fi
        u, a = fi.bulk.split(np.asarray(U))
        u = np.asarray(u)
        H = np.einsum("pna,pin->pai", u[fi._nodes], fi._dNdX)
        if fi.bulk.n_modes:
            H = H + np.einsum("pka,pki->pai", np.asarray(a)[fi._elem], fi._g)
        w = fi._psi(H)
        P = np.asarray(self._P(jnp.asarray(H)))                                         # P[a, J]
        N = self._n[:, :2]
        flux = w * N[:, 0] - np.einsum("pi,piJ,pJ->p", H[:, :, 0], P, N)
        out = np.bincount(fi._group, weights=flux * self._n[:, 2], minlength=len(fi.names))
        return {n: float(out[i]) for i, n in enumerate(fi.names)}


def edges_of_nodes(elems, nodes):
    """(element, local edge) boundary edges whose two nodes both belong to ``nodes``."""
    s = set(int(v) for v in np.asarray(nodes).ravel())
    el = np.asarray(elems)
    out = [(e, k) for e, k in boundary_edges(elems) if int(el[e, _EDGES[k][0]]) in s and int(el[e, _EDGES[k][1]]) in s]
    return np.array(out, dtype=np.int64).reshape(-1, 2)


# ------------------------------------------------------------------- jump decomposition (O1 option C)
def layer_decompose(jx, jy, g, phi):
    """Separation (delta_s, delta_n) in a layer frame rotated by phi (rad, counter-clockwise) from the global
    jump [[u]] = (jx, jy) of a node pair with reference gap G = (0, g) (mm), COH2D4/NLGEOM kinematics
    (docs/solver/TPEEL.md section 3): d = G + [[u]],  delta_s = d . t,  delta_n = d . n - g,
    t = (cos phi, sin phi), n = (-sin phi, cos phi).  Small phi: delta_s ~ jx + g phi, delta_n ~ jy - jx phi.
    With phi the cohesive element's mid-surface rotation this is exactly the corotational separation; with
    phi from the adherend motion it is what a side-face measurement corrected for the layer rotation gives."""
    c, s = np.cos(phi), np.sin(phi)
    return jx * c + (g + jy) * s, -jx * s + (g + jy) * c - g


def polar_angle(H):
    """Rotation angle (rad, counter-clockwise) of the polar decomposition of F = I + H (2x2)."""
    F = np.eye(2) + np.asarray(H)
    return float(np.arctan2(F[1, 0] - F[0, 1], F[0, 0] + F[1, 1]))


_CORNER = ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))


def adherend_rotation(bulk, node, U, xmin=None):
    """Mean polar rotation angle (rad) at ``node`` over the bulk elements containing it (only those with
    centroid x >= xmin if given), H evaluated at that corner (incompatible modes included)."""
    angs = []
    for e in np.nonzero(np.any(np.asarray(bulk.elems) == node, axis=1))[0]:
        if xmin is not None and bulk.coords[bulk.elems[e]][:, 0].mean() < xmin:
            continue
        k = int(np.nonzero(np.asarray(bulk.elems[e]) == node)[0][0])
        angs.append(polar_angle(gradient_at(bulk, int(e), *_CORNER[k], U)))
    if not angs:
        raise ValueError("no element at node %d" % node)
    return float(np.mean(angs))


def tpeel_face_groups(coords, elems, p, tol=1e-7):
    """Boundary edges of the T-peel adherends with N1 != 0, grouped by face (build_tpeel_inp geometry).

    p: deck parameters (``<job>.json`` "params": H, L, t, groove, taper, x_notch, leg_h).
    Groups: ``leg_x0`` (x = 0: arm end and outer leg face), ``leg_xH`` (x = H, leg face above/below the
    arm), ``taper`` (x_n - taper <= x <= x_n), ``end`` (x = L).  Any other boundary edge with
    |N1| > tol raises ValueError: the J decomposition assumes these are the only such faces.
    Also returns the edges with N1 = 0 and the count of all boundary edges, for the record.
    """
    edges = boundary_edges(elems)
    mid, nrm, _ = edge_geometry(coords, elems, edges)
    H, L = p["H"], p["L"]
    xt0, xn = p["x_notch"] - p["taper"], p["x_notch"]
    groups = {k: [] for k in ("leg_x0", "leg_xH", "taper", "end")}
    for ed, m, n in zip(edges, mid, nrm):
        if abs(n[0]) <= tol:
            continue
        x = m[0]
        if abs(x) <= tol:
            groups["leg_x0"].append(ed)
        elif abs(x - H) <= tol and abs(m[1]) >= p["t"] / 2 + H - tol:
            groups["leg_xH"].append(ed)
        elif abs(x - L) <= tol:
            groups["end"].append(ed)
        elif xt0 - tol <= x <= xn + tol:
            groups["taper"].append(ed)
        else:
            raise ValueError("boundary edge at %s with N = %s is not a known N1 != 0 face" % (m, n))
    return {k: np.array(v, dtype=np.int64).reshape(-1, 2) for k, v in groups.items()}


# ----------------------------------------------------------------------------------- cohesive side
def work_density(d, K0, sigc, Gc, alpha):
    """Phi(d) = int_0^d sigma(s) ds of the alpha law under monotonic loading (N/mm), d = effective
    separation delta_m (mm).  K0 d^2/2 up to d0, K0 d0^2/2 + F(d) on the softening branch, G_c beyond
    delta_f.  Closed form (tslid.fe.laws_jax.envelope_integral)."""
    from tslid.fe.laws_jax import envelope_integral, law_params
    d = np.asarray(d, dtype=float)
    d0, df = (float(v) for v in law_params(K0, sigc, Gc, alpha))
    soft = 0.5 * K0 * d0 ** 2 + np.asarray(envelope_integral(np.clip(d, d0, df), K0, sigc, Gc, alpha))
    return np.where(d <= d0, 0.5 * K0 * np.maximum(d, 0.0) ** 2, np.where(d >= df, Gc, soft))


def inverse_work_density(frac, K0, sigc, Gc, alpha, n=200001):
    """Separation d at which Phi(d) = frac * G_c (0 < frac <= 1), by monotone interpolation."""
    from tslid.fe.laws_jax import law_params
    _, df = (float(v) for v in law_params(K0, sigc, Gc, alpha))
    d = np.linspace(0.0, df, n)
    return float(np.interp(frac * Gc, work_density(d, K0, sigc, Gc, alpha), d))


def tip_state(model_sys, q, hist, k=0, qp=0):
    """Cohesive state at bond point (segment k, quadrature point qp); k = qp = 0 is x = a0 under COH2D4
    nodal quadrature.  Returns dict: dn, ds (corotational cohesive separations, mm), tn, ts (tractions
    with the current D_v, MPa), jump_x, jump_y ([[u]] of the two bond-face nodes in global axes, mm --
    what side-face DIC across the layer measures), D, Dv, dmax."""
    from tslid.fe.interface import traction
    m = model_sys.model
    dn, ds = (np.asarray(v) for v in model_sys.separations(q))
    Dv = np.asarray(hist["Dv"])
    tn, ts = (np.asarray(v) for v in traction(jnp.asarray(dn), jnp.asarray(ds), jnp.asarray(Dv), m.K0))
    node = k + qp
    U = m.lift(q)
    jb, jt = m.coh.bot[node], m.coh.top[node]
    return dict(dn=float(dn[k, qp]), ds=float(ds[k, qp]), tn=float(tn[k, qp]), ts=float(ts[k, qp]),
                jump_x=float(U[2 * jt] - U[2 * jb]), jump_y=float(U[2 * jt + 1] - U[2 * jb + 1]),
                D=float(np.asarray(hist["D"])[k, qp]), Dv=float(Dv[k, qp]), dmax=float(np.asarray(hist["dmax"])[k, qp]))


def stored_density(dn, ds, D, K0):
    """Current stored (recoverable) interface energy density (N/mm) at damage D: the undamaged state at
    the far end of the bond, used for Phi(delta(L)) where the layer is elastic."""
    return (1.0 - D) * 0.5 * K0 * (max(dn, 0.0) ** 2 + ds ** 2) + 0.5 * K0 * max(-dn, 0.0) ** 2
