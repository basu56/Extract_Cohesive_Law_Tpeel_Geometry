"""Levenberg-Marquardt for the parametric inversion (I1a, D31).

Units: theta = (ln sigc [ln MPa], ln Gc [ln N/mm], alpha [-]); loads in N.

Misfit  J(theta) = 1/2 sum_b (y_b(theta) - y_b^data)^2 / s^2  over the bins of one window (D29/D31);
residual r = (y - y_data)/s, Jacobian A = Sbar/s from the S5a direct sensitivities (one forward run + p
sensitivity right-hand sides per evaluation).

Step:  (A^T A + mu D) dtheta = -A^T r,  D = diag(A^T A) (Marquardt scaling, so mu is dimensionless and
the step is invariant to the scaling of each parameter).

Feasible set = box bounds (``Bounds``; D37: the search box contains the D9 generation range and is limited
only by forward-model validity) and D10 admissibility E2: phi_e = sigc^2 / (2 K0 Gc) <= phi_max, default
phi_max = 1/2, i.e. 2 ln sigc - ln Gc <= ln K0 (E3 then holds).  ``Bounds.phi_max`` = 1 (the physical limit, a
softening branch exists) is passed only by the F1 family study (D38, D41).  K0 is the deck value, an assumed physical input (D32).

E2 handling, ``Bounds.e2``:
  * "backtrack" (default; D37, from I1b on): the start must be admissible (``admissible_start`` redraws
    inadmissible start points); a trial step that leaves E2 is shortened along the step by halving
    (dtheta, dtheta/2, dtheta/4, ...) until admissible.  Nothing is projected.
  * "project" (legacy, used by the I1a array 45977028): the point is moved onto the E2 cap by lowering
    ln sigc (and raising ln Gc if needed).  Kept to document what the I1a runs did (their stopping rule was the
    old 30-evaluation limit, so they are not reproduced bit for bit by this function).
Box bounds: active set (a parameter on a bound whose descent direction points outward is held fixed and
the damped system is solved for the free ones) plus clipping of the step to the box.  The gain ratio uses
the actual (clipped / shortened) step: rho = (J - J_trial) / pred, pred = -(dtheta . g) - 1/2 dtheta^T
A^T A dtheta; a clipped step whose prediction is <= 0 is accepted if it lowers J.  Damping update (Nielsen
1999): accepted (rho > 1e-4) -> mu *= max(1/3, 1 - (2 rho - 1)^3), nu = 2; rejected -> mu *= nu, nu *= 2.
A failed forward run (dt < dtmin) is a rejected step.  Per-parameter step cap (max_step), direction kept.

Stopping (D31 as specified by D37): relative parameter step max_i |dtheta_i| / max(1, |theta_i|) < xtol =
1e-6 right after an accepted step (converged); the same small step after a rejection = damping-limited
stop (not converged); a small step that E2 backtracking produced (>= 1 halving) = E2-blocked stop
(not converged: shortening along the step is not a stationarity test on the cap); the same for the ftol
stop if either of its two steps was E2-shortened; misfit decrease below ftol = 1e-8 J over two consecutive accepted steps; at most
max_accepted = 30 accepted steps and max_eval = 60 forward evaluations; mu > 1e12.  A trial within 1e-6
(relative, same measure) of any already evaluated theta is not evaluated: it is treated as rejected.
"""
import time
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Bounds:
    lo: np.ndarray
    hi: np.ndarray
    names: tuple = ("ln_sigc", "ln_Gc", "alpha")
    lnK0: float = float(np.log(8500.0))
    e2: str = "backtrack"
    fixed: dict = field(default_factory=dict)      # values of sigc/Gc not in names (e.g. I1d), physical units
    phi_max: float = 0.5                           # E2 limit: 1/2 (D10 convention); only F1 passes 1 (D38, D41)

    def clip(self, theta):
        return np.clip(np.asarray(theta, float), self.lo, self.hi)

    def phi_e(self, theta):
        """sigc^2 / (2 K0 Gc) of theta (fixed parameters from self.fixed)."""
        th = np.asarray(theta, float)
        ls = th[self.names.index("ln_sigc")] if "ln_sigc" in self.names else np.log(self.fixed["sigc"])
        lg = th[self.names.index("ln_Gc")] if "ln_Gc" in self.names else np.log(self.fixed["Gc"])
        return float(np.exp(2 * ls - lg - self.lnK0) / 2.0)

    def admissible(self, theta):
        if "ln_sigc" not in self.names and "ln_Gc" not in self.names:
            return True
        return self.phi_e(theta) <= self.phi_max

    def project(self, theta):
        """Legacy (e2 = "project"): box clip, then move onto the E2 cap phi_e = 1/2 (phi_max is not used by this
        legacy path).  With e2 = "backtrack" only clips."""
        th = self.clip(theta)
        if self.e2 == "project" and "ln_sigc" in self.names and "ln_Gc" in self.names:
            i, j = self.names.index("ln_sigc"), self.names.index("ln_Gc")
            cap = 0.5 * (self.lnK0 + th[j]) - 1e-9                       # E2: sigc <= sqrt(K0 Gc)
            if th[i] > cap:
                th[i] = cap
                if th[i] < self.lo[i]:                                   # make room by raising Gc
                    th[i] = self.lo[i]
                    th[j] = min(self.hi[j], 2 * (self.lo[i] + 1e-9) - self.lnK0)
        return th


def default_bounds(lnK0=float(np.log(8500.0)), e2="backtrack"):
    """Search box (D37): sigc in [10, 60] MPa, Gc in [0.1, 0.8] N/mm, alpha in [-5, 10].  It contains the D9
    generation range (Gc 0.1-0.4) and is limited only by forward-model validity, not by D9/D12."""
    return Bounds(lo=np.array([np.log(10.0), np.log(0.1), -5.0]), hi=np.array([np.log(60.0), np.log(0.8), 10.0]),
                  lnK0=lnK0, e2=e2)


def admissible_start(theta0, bounds, seed, max_draws=10000):
    """theta0 clipped to the box if it is E2-admissible; otherwise redraw uniformly in the box (rng seeded
    with ``seed``, e.g. (lhs_seed, start index)) until admissible.  Returns (theta, n_redraws)."""
    th = bounds.clip(theta0)
    if bounds.admissible(th):
        return th, 0
    rng = np.random.default_rng(seed)
    for k in range(1, max_draws + 1):
        th = bounds.lo + rng.random(len(bounds.lo)) * (bounds.hi - bounds.lo)
        if bounds.admissible(th):
            return th, k
    raise RuntimeError("no admissible start found")


def _rel(a, b):
    return float(np.max(np.abs(np.asarray(a) - np.asarray(b)) / np.maximum(1.0, np.abs(np.asarray(b)))))


@dataclass
class LMResult:
    theta: np.ndarray
    J: float
    iterations: int
    converged: bool
    reason: str
    log: list = field(default_factory=list)
    evaluations: int = 0


def levenberg_marquardt(evaluate, y_data, s, theta0, bounds, mu0=1e-3, max_accepted=30, max_eval=60, xtol=1e-6,
                        ftol=1e-8, callback=None, max_step=None, dup_tol=1e-6, max_halvings=60):
    """Minimise J.  evaluate(theta) -> (y, Sbar, info) or (None, None, info) on a failed forward run.
    callback(entry) is called after every evaluation (for logging as the run goes).
    max_step: per-parameter cap on |dtheta| before clipping; the whole step is scaled by one factor, so its
    direction is kept.  See the module docstring for the E2 handling and the stopping rules."""
    y_data = np.asarray(y_data, float)
    backtrack = bounds.e2 == "backtrack"
    theta = bounds.project(theta0)
    if backtrack and not bounds.admissible(theta):
        raise ValueError("start point violates E2 (phi_e = %.4g); use admissible_start" % bounds.phi_e(theta))
    log = []

    def ev(th):
        t0 = time.perf_counter()
        y, Sb, info = evaluate(th)
        if y is None:
            return None, None, None, info, time.perf_counter() - t0
        r = (y - y_data) / s
        return r, Sb / s, 0.5 * float(r @ r), info, time.perf_counter() - t0

    r, A, J, info, w = ev(theta)
    if r is None:
        raise RuntimeError("forward run failed at the start point: %s" % info)
    entry = dict(k=0, theta=theta.tolist(), J=J, mu=mu0, accepted=True, wall=w, **_info(info))
    log.append(entry)
    callback and callback(entry)
    evaluated = [theta.copy()]
    mu, nu, n_eval, n_acc, small = mu0, 2.0, 1, 0, 0
    e2_recent = []
    cap = None if max_step is None else np.asarray(max_step, float)
    reason, converged = "max_eval", False
    while True:
        if n_acc >= max_accepted:
            reason = "max_accepted"
            break
        if n_eval >= max_eval:
            reason = "max_eval"
            break
        g = A.T @ r
        H = A.T @ A
        D = np.diag(np.maximum(np.diag(H), 1e-300 * max(np.diag(H).max(), 1.0)))
        eps = 1e-12
        act = ((theta <= bounds.lo + eps) & (g > 0)) | ((theta >= bounds.hi - eps) & (g < 0))
        fr = ~act
        step = np.zeros_like(theta)
        if fr.any():
            Hf, gf, Df = H[np.ix_(fr, fr)], g[fr], D[np.ix_(fr, fr)]
            try:
                step[fr] = np.linalg.solve(Hf + mu * Df, -gf)
            except np.linalg.LinAlgError:
                step[fr] = -gf / (mu * np.diag(Df))
        if cap is not None:
            f = float(np.max(np.abs(step) / cap))
            if f > 1.0:
                step = step / f
        trial = bounds.project(theta + step)
        halvings = 0
        if backtrack:
            dp = trial - theta
            while not bounds.admissible(theta + dp) and halvings < max_halvings:
                dp = 0.5 * dp
                halvings += 1
            trial = theta + dp
            if not bounds.admissible(trial):
                trial = theta.copy()
        dp = trial - theta
        pred = -(dp @ g) - 0.5 * dp @ H @ dp
        rel = _rel(trial, theta)
        if rel < xtol:
            if halvings > 0:                                      # the E2 cap, not stationarity, made the step small
                reason = ("E2-blocked (step shortened by %d halvings to relative %.2e; not converged)"
                          % (halvings, rel))
            elif nu == 2.0:                                       # right after an accepted step
                reason, converged = "xtol (relative step %.2e)" % rel, True
            else:
                reason = "damping-limited (relative step %.2e after a rejection)" % rel
            break
        if any(_rel(trial, t) < dup_tol for t in evaluated):     # already evaluated: rejected, no new run
            mu *= nu
            nu *= 2.0
            if mu > 1e12:
                reason = "mu > 1e12"
                break
            continue
        rt, At, Jt, info, w = ev(trial)
        evaluated.append(trial.copy())
        n_eval += 1
        if rt is None:
            rho = -np.inf
        elif pred > 0:
            rho = (J - Jt) / pred
        else:                     # clipped step with a non-positive model prediction: accept any decrease
            rho = 0.5 if Jt < J else -np.inf
        acc = rho > 1e-4
        entry = dict(k=n_eval - 1, theta=trial.tolist(), active=act.tolist(), J=Jt if rt is not None else None, mu=mu,
                     rho=float(rho), pred=float(pred), accepted=bool(acc), rel_step=rel, e2_halvings=halvings,
                     phi_e=bounds.phi_e(trial) if ("ln_sigc" in bounds.names or "ln_Gc" in bounds.names) else None,
                     wall=w, **_info(info))
        log.append(entry)
        callback and callback(entry)
        if acc:
            n_acc += 1
            dJ = J - Jt
            theta, r, A, J = trial, rt, At, Jt
            mu *= max(1.0 / 3.0, 1.0 - (2.0 * rho - 1.0) ** 3)
            nu = 2.0
            small = small + 1 if dJ < ftol * max(J, 1e-300) else 0
            e2_recent = e2_recent[-1:] + [halvings > 0]
            if small >= 2:
                if any(e2_recent):                                # stalled against the E2 cap, not stationary
                    reason = "E2-blocked (dJ < %.0e J twice with E2-shortened steps; not converged)" % ftol
                else:
                    reason, converged = "ftol (dJ < %.0e J twice)" % ftol, True
                break
        else:
            mu *= nu
            nu *= 2.0
            if mu > 1e12:
                reason = "mu > 1e12"
                break
    return LMResult(theta=theta, J=J, iterations=n_acc, converged=converged, reason=reason, log=log,
                    evaluations=n_eval)


def _info(info):
    keys = ("ok", "increments", "cutbacks", "wall_sens", "message")
    return {k: info.get(k) for k in keys} if isinstance(info, dict) else {}


def latin_hypercube(n, bounds, seed):
    """n points, one per stratum in every dimension of the box (before the admissibility projection)."""
    rng = np.random.default_rng(seed)
    d = len(bounds.lo)
    u = (np.argsort(rng.random((n, d)), axis=0) + rng.random((n, d))) / n
    return bounds.lo + u * (bounds.hi - bounds.lo)
