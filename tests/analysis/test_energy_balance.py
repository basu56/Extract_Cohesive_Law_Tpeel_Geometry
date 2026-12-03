"""Unit tests of src/tslid/analysis/energy_balance.py (I0)."""
import numpy as np
import pytest

from tslid.analysis.energy_balance import (Calibration, e_prime, fit_gross_srawley, g_inf,
                                           gs_compliance, gs_dcompliance)

Ep, W, H = e_prime(70000.0, 0.33), 15.0, 6.324
A = np.arange(18.0, 66.0 + 1e-9, 2.0)


@pytest.mark.parametrize("kappa,gamma,C0", [(1.0, 0.0, 0.0), (1.07, -1.3, 2.5e-5), (0.93, 2.2, -1e-5)])
def test_fit_recovers_known_cubic(kappa, gamma, C0):
    C = gs_compliance(A, kappa, gamma, C0, Ep, W, H)
    f = fit_gross_srawley(A, C, Ep, W, H)
    assert f["kappa"] == pytest.approx(kappa, rel=1e-8)
    assert f["gamma"] == pytest.approx(gamma, abs=1e-7)
    assert f["C0"] == pytest.approx(C0, abs=1e-12)
    assert f["rms_rel"] < 1e-10


def test_fit_derivative_matches_finite_difference():
    p = (1.05, -0.7, 1e-5)
    h = 1e-4
    fd = (gs_compliance(A + h, *p, Ep, W, H) - gs_compliance(A - h, *p, Ep, W, H)) / (2 * h)
    np.testing.assert_allclose(gs_dcompliance(A, *p, Ep, W, H), fd, rtol=1e-8)


def test_inverse_of_forward_is_identity():
    C = gs_compliance(A, 1.05, -0.7, 1e-5, Ep, W, H)
    cal = Calibration(A, C, Ep, W, H)
    a = np.linspace(A[0], A[-1], 1001)
    ell, flag = cal.inverse(cal.C_pchip(a))
    assert np.all(flag == 0)
    np.testing.assert_allclose(ell, a, atol=1e-9)
    # table nodes exactly
    ell, _ = cal.inverse(C)
    np.testing.assert_allclose(ell, A, atol=1e-9)


def test_inverse_flags_out_of_range_without_clipping():
    C = gs_compliance(A, 1.0, 0.0, 0.0, Ep, W, H)
    cal = Calibration(A, C, Ep, W, H)
    ell, flag = cal.inverse([C[0] * 0.9, C[-1] * 1.1, np.nan])
    assert list(flag) == [-1, 1, 2]
    assert np.all(np.isnan(ell))


def test_pchip_derivative_close_to_exact_for_cubic_table():
    p = (1.0, 0.5, 0.0)
    cal = Calibration(A, gs_compliance(A, *p, Ep, W, H), Ep, W, H)
    a = np.linspace(20.0, 64.0, 200)
    rel = cal.dC_pchip(a) / gs_dcompliance(a, *p, Ep, W, H) - 1
    assert np.max(np.abs(rel)) < 0.02          # pchip slopes are only O(h^2) accurate
    np.testing.assert_allclose(cal.dC_fit(a), gs_dcompliance(a, *p, Ep, W, H), rtol=1e-8)


def test_g_inf_units_and_value():
    # DCB beam theory, kappa = 1, gamma = 0: G = 12 P^2 a^2 / (E' W^2 H^3)
    a, P = 40.0, 100.0
    dC = gs_dcompliance(a, 1.0, 0.0, 0.0, Ep, W, H)
    assert g_inf(P, dC, W) == pytest.approx(12 * P ** 2 * a ** 2 / (Ep * W ** 2 * H ** 3), rel=1e-12)


def test_non_monotone_table_rejected():
    C = gs_compliance(A, 1.0, 0.0, 0.0, Ep, W, H)
    C[5] = C[4]
    with pytest.raises(ValueError):
        Calibration(A, C, Ep, W, H)
