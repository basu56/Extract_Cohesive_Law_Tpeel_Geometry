"""The admissible family of alpha-law cohesive laws for one P-delta record (F1, D38/D39).

Units: mm, N, MPa; sigc [MPa], Gc [N/mm], separations [mm], W [N/mm]; misfit r dimensionless.

Profile (F1.1): for sigc fixed on a grid, minimise the misfit over theta = (ln Gc, alpha) with the D37
Levenberg-Marquardt (``gauss_newton.levenberg_marquardt``; E2 by backtracking with phi_max = 1, the physical limit,
D38/D41).  Grid points are visited by continuation (each start = the neighbour's optimum, plus a secant predictor
once two points exist).

Misfit:  r(theta) = RMS_b (y_b(theta) - y_b^data) / P_peak(data)  over the D29 bins of one window.  The LM works
with J = 1/2 sum ((y - y_data)/s)^2; r = sqrt(2 J / n_bins) s / P_peak.

Family (F1.2): F(tau) = {members of the profile with r* <= tau and phi_e < 1}.  Band of laws sigma(delta) and the
cumulative dissipation W(delta) = int_0^delta sigma; metrics (D38 section 6): max over members of
max_delta |W - W_true| / Gc_true and |sigc - sigc_true| / sigc_true.  Added information (F1.3) = filters on the
members.  Box-limited members (alpha or ln Gc on a search-box bound, B5) and under-resolved members (few cohesive
elements across l_cz; simulation-only, G6) carry flags; they are never dropped silently.
"""
import math

import numpy as np

PHI_MAX_F1 = 1.0          # physical E2 limit used by F1 only (D38, D41)
TAUS = (4e-4, 1e-3, 3e-3, 1e-2)   # model-accuracy levels (D38 section 5; ASSUMPTIONS C6)


# --------------------------------------------------------------------------------------------------- the law
def phi_e(K0, sigc, Gc):
    """Elastic energy fraction at damage onset sigc^2 / (2 K0 Gc)."""
    return sigc ** 2 / (2.0 * K0 * Gc)


def g_alpha(alpha):
    if abs(alpha) < 1e-6:
        return 0.5 - alpha / 12.0
    return 1.0 / alpha - 1.0 / math.expm1(alpha)


def law_points(K0, sigc, Gc, alpha):
    """(d0, df) of the alpha law; raises if phi_e >= 1 (no softening branch)."""
    d0 = sigc / K0
    soft = Gc - 0.5 * sigc * d0
    if soft <= 0.0:
        raise ValueError("phi_e >= 1: no softening branch (sigc %g, Gc %g, K0 %g)" % (sigc, Gc, K0))
    return d0, d0 + soft / (sigc * g_alpha(alpha))


def _int_s(x, alpha):
    """int_0^x s(u; alpha) du, s = expm1(alpha (1 - u)) / expm1(alpha), x in [0, 1] (array)."""
    x = np.clip(np.asarray(x, float), 0.0, 1.0)
    if abs(alpha) < 1e-5:          # s = (1 - u)(1 - alpha u / 2) + O(alpha^2); truncation ~ alpha^2 < 1e-10
        return x - 0.5 * x ** 2 - alpha * (0.25 * x ** 2 - x ** 3 / 6.0)
    # int_0^x expm1(a (1 - u)) du = (expm1(a) - expm1(a (1 - x))) / a - x; rounding ~ eps / |a| after the division
    num = (math.expm1(alpha) - np.expm1(alpha * (1.0 - x))) / alpha - x
    return num / math.expm1(alpha)


def traction(delta, K0, sigc, Gc, alpha):
    """Monotonic-loading traction sigma(delta) [MPa] (array)."""
    d = np.asarray(delta, float)
    d0, df = law_points(K0, sigc, Gc, alpha)
    x = np.clip((d - d0) / (df - d0), 0.0, 1.0)
    if abs(alpha) < 1e-9:
        s = 1.0 - x
    else:
        s = np.expm1(alpha * (1.0 - x)) / math.expm1(alpha)
    return np.where(d <= 0.0, 0.0, np.where(d <= d0, K0 * d, np.where(d >= df, 0.0, sigc * s)))


def dissipation(delta, K0, sigc, Gc, alpha):
    """W(delta) = int_0^delta sigma [N/mm], closed form; W(df) = Gc."""
    d = np.asarray(delta, float)
    d0, df = law_points(K0, sigc, Gc, alpha)
    x = (d - d0) / (df - d0)
    Wsoft = 0.5 * sigc * d0 + sigc * (df - d0) * _int_s(x, alpha)
    return np.where(d <= 0.0, 0.0, np.where(d <= d0, 0.5 * K0 * d ** 2, np.where(d >= df, Gc, Wsoft)))


# ----------------------------------------------------------------------------------------------- the profile
def misfit_r(J, n_bins, s, P_peak):
    """RMS residual / P_peak from the LM objective J = 1/2 sum((y - y_data)/s)^2."""
    return math.sqrt(2.0 * J / n_bins) * s / P_peak


def start_point(chain, ln_sigc, bounds, K0, phi_target=0.98):
    """Start theta = (ln Gc, alpha) for the grid point ln_sigc, from the converged points of this chain.

    chain: list of (ln_sigc, theta*) already done, in visiting order (most recent last).
    Secant predictor from the last two points if available, inside the box and phi_e < phi_max; otherwise the
    neighbour's theta*; if that is inadmissible at the new sigc, ln Gc is raised so that phi_e = phi_target *
    phi_max (clipped to the box).  Returns (theta0, how)."""
    sig = math.exp(ln_sigc)
    pm = bounds.phi_max

    def ok(th):
        return bool(np.all(th >= bounds.lo) and np.all(th <= bounds.hi) and
                    phi_e(K0, sig, math.exp(th[0])) < pm)

    last = np.asarray(chain[-1][1], float)
    if len(chain) >= 2:
        (x0, t0), (x1, t1) = chain[-2], chain[-1]
        t0, t1 = np.asarray(t0, float), np.asarray(t1, float)
        pred = t1 + (t1 - t0) * (ln_sigc - x1) / (x1 - x0)
        if ok(pred):
            return pred, "secant"
    if ok(last):
        return last.copy(), "neighbour"
    th = bounds.clip(last)
    lg = 2.0 * ln_sigc - math.log(2.0 * K0 * phi_target * pm)
    th[0] = min(max(th[0], lg), bounds.hi[0])
    if not ok(th):
        raise ValueError("no admissible start at sigc %g" % sig)
    return th, "raised ln Gc to phi_e = %.3g" % (phi_target * pm)


def trace_chain(sigc_list, theta_first, solve, bounds, K0, done=None, on_point=None):
    """Continuation along one chain of fixed-sigc points.

    sigc_list: grid values in visiting order; theta_first: (ln Gc, alpha) used as the neighbour of the first point
    (e.g. the truth law); solve(sigc, theta0) -> dict with at least theta (converged (ln Gc, alpha)); bounds: a
    gauss_newton.Bounds whose fixed['sigc'] is set to each grid value before solve is called; done: {sigc: row}
    already computed (resume; their theta joins the chain); on_point(row) after every new point.
    Returns the rows in visiting order (each with sigc, theta0, start, and what solve returned)."""
    done = done or {}
    chain = [(None, np.asarray(theta_first, float))]
    rows = []
    for sg in sigc_list:
        ls = math.log(sg)
        if sg in done:
            row = done[sg]
        else:
            bounds.fixed["sigc"] = sg
            hist = [(x, t) for x, t in chain if x is not None]
            th0, how = start_point(hist if hist else [(ls, chain[0][1])], ls, bounds, K0)
            row = dict(sigc=sg, theta0=[float(v) for v in th0], start=how)
            row.update(solve(sg, th0))
            on_point and on_point(row)
        rows.append(row)
        chain.append((ls, np.asarray(row["theta"], float)))
    return rows


# ------------------------------------------------------------------------------------------------ the family
def flags(row, bounds_lo, bounds_hi, min_elements=5.0, tol=1e-9):
    """Labels of one profile row: 'box-limited:<param>' (on a search-box bound), 'under-resolved' (fewer than
    min_elements cohesive elements across l_cz; simulation-only), 'not-converged'."""
    f = []
    th = [row["ln_Gc"], row["alpha"]]
    for name, v, lo, hi in zip(("ln_Gc", "alpha"), th, bounds_lo, bounds_hi):
        if v <= lo + tol or v >= hi - tol:
            f.append("box-limited:" + name)
    ne = row.get("elements_lcz")
    if ne is not None and np.isfinite(ne) and ne < min_elements:
        f.append("under-resolved")
    if not row.get("converged", True):
        f.append("not-converged")
    return f


def members(rows, tau, phi_max=PHI_MAX_F1):
    """Profile rows with r* <= tau and phi_e < phi_max (sorted by sigc)."""
    m = [r for r in rows if r["r"] is not None and np.isfinite(r["r"]) and r["r"] <= tau and r["phi_e"] < phi_max]
    return sorted(m, key=lambda r: r["sigc"])


def sigc_edges(rows, tau):
    """Estimated sigc edges of {r* <= tau}: linear interpolation of ln r* in ln sigc between the outermost member
    and its first non-member neighbour on each side; None if the family reaches the end of the grid (open).
    Returns (lo, hi, lo_open, hi_open)."""
    R = sorted([r for r in rows if r["r"] is not None and np.isfinite(r["r"])], key=lambda r: r["sigc"])
    idx = [i for i, r in enumerate(R) if r["r"] <= tau]
    if not idx:
        return None, None, False, False

    def cross(a, b):
        xa, xb = math.log(a["sigc"]), math.log(b["sigc"])
        ya, yb = math.log(max(a["r"], 1e-300)), math.log(max(b["r"], 1e-300))
        lt = math.log(tau)
        return math.exp(xa + (lt - ya) * (xb - xa) / (yb - ya)) if yb != ya else a["sigc"]

    i0, i1 = idx[0], idx[-1]
    lo = cross(R[i0], R[i0 - 1]) if i0 > 0 else R[i0]["sigc"]
    hi = cross(R[i1], R[i1 + 1]) if i1 < len(R) - 1 else R[i1]["sigc"]
    return lo, hi, i0 == 0, i1 == len(R) - 1


def delta_grid(laws, n=4001):
    """Common separation grid [0, 1.05 max df] containing every law's d0 and df exactly."""
    pts = []
    dmax = 0.0
    for K0, s, G, a in laws:
        d0, df = law_points(K0, s, G, a)
        pts += [d0, df]
        dmax = max(dmax, df)
    return np.unique(np.r_[np.linspace(0.0, 1.05 * dmax, n), pts])


def band(member_laws, truth_law, n=4001):
    """sigma(delta) and W(delta)/Gc_true of the members on a common grid, their envelopes, and the metrics.

    member_laws, truth_law: (K0, sigc, Gc, alpha).  Returns dict(delta, sig_lo, sig_hi, W_lo, W_hi (normalised by
    Gc_true), sig_true, W_true, dW_max (max over members of max_delta |W - W_true|/Gc_true), dsig_max (max
    |sigc - sigc_true| / sigc_true), per_member [(dW, dsig)])."""
    d = delta_grid(list(member_laws) + [truth_law], n)
    Gt, st = truth_law[2], truth_law[1]
    Wt = dissipation(d, *truth_law) / Gt
    S = np.array([traction(d, *lw) for lw in member_laws]) if member_laws else np.zeros((0, len(d)))
    W = np.array([dissipation(d, *lw) / Gt for lw in member_laws]) if member_laws else np.zeros((0, len(d)))
    per = [(float(np.max(np.abs(w - Wt))), abs(lw[1] - st) / st) for w, lw in zip(W, member_laws)]
    return dict(delta=d, sig_true=traction(d, *truth_law), W_true=Wt,
                sig_lo=S.min(0) if len(S) else None, sig_hi=S.max(0) if len(S) else None,
                W_lo=W.min(0) if len(W) else None, W_hi=W.max(0) if len(W) else None,
                dW_max=max((p[0] for p in per), default=float("nan")),
                dsig_max=max((p[1] for p in per), default=float("nan")), per_member=per)


def summarize(mem, truth, K0):
    """Ranges and metrics of a member list (rows with sigc, Gc, alpha, phi_e, df)."""
    tl = (K0, truth["sigc"], truth["Gc"], truth["alpha"])
    if not mem:
        return dict(n=0)
    b = band([(K0, r["sigc"], r["Gc"], r["alpha"]) for r in mem], tl)
    rng = lambda k: (min(r[k] for r in mem), max(r[k] for r in mem))  # noqa: E731
    return dict(n=len(mem), sigc=rng("sigc"), alpha=rng("alpha"), Gc=rng("Gc"), df=rng("df"), phi_e=rng("phi_e"),
                dW_max=b["dW_max"], dsig_max=b["dsig_max"],
                flagged=sorted({f for r in mem for f in r.get("flags", [])}))


# ------------------------------------------------------------------------------------- added information (F1.3)
def filter_sigc(mem, sigc_true, rel):
    """(a) strength known within +-rel of the truth."""
    return [r for r in mem if abs(r["sigc"] / sigc_true - 1.0) <= rel + 1e-12]


def filter_df(mem, df_true, tol_mm):
    """(b) final separation known within +-tol_mm."""
    return [r for r in mem if abs(r["df"] - df_true) <= tol_mm + 1e-15]


def filter_W_point(mem, truth, K0, rel_Gc=0.02):
    """(c) W(delta*) known within +-rel_Gc Gc_true at delta* = df_true / 2."""
    tl = (K0, truth["sigc"], truth["Gc"], truth["alpha"])
    ds = 0.5 * law_points(*tl)[1]
    Wt = float(dissipation(ds, *tl))
    return [r for r in mem if abs(float(dissipation(ds, K0, r["sigc"], r["Gc"], r["alpha"])) - Wt)
            <= rel_Gc * truth["Gc"] + 1e-15]
