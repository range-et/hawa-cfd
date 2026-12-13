"""Tests for standalone quantitative validation suite (#139)."""
from __future__ import annotations

import math
import numpy as np
import pytest
import torch
import lettuce as lt

from hawa.validation import (
    evaluate_validation_gate,
    ghia_cavity_reference,
    poiseuille_analytic_profile,
    strouhal_and_drag,
)


def test_ghia_cavity_reference_and_live_lbm_cavity_re100():
    y_u, u_ref, x_v, v_ref = ghia_cavity_reference(100)
    assert y_u.shape == (17,) and u_ref.shape == (17,)
    assert x_v.shape == (17,) and v_ref.shape == (17,)
    assert u_ref[0] == 0.0 and u_ref[-1] == 1.0
    assert v_ref[0] == 0.0 and v_ref[-1] == 0.0

    y4, u4, x4, v4 = ghia_cavity_reference(400)
    assert len(y4) == 17 and u4[8] == pytest.approx(-0.11477, abs=1e-12)
    assert v4[8] == pytest.approx(0.05186, abs=1e-12)

    for bad in (50, 100.0, True, '100'):
        with pytest.raises(ValueError, match='100 and 400'):
            ghia_cavity_reference(bad)

    # Live 2D lid-driven cavity LBM control at Re=100 (n=32) compared against Ghia et al.
    ctx = lt.Context(torch.device('cpu'), dtype=torch.float64, use_native=False)
    n = 32
    flow = lt.Cavity2D(resolution=[n, n], reynolds_number=100, mach_number=0.05, context=ctx)
    sim = lt.Simulation(flow=flow, collision=lt.BGKCollision(flow.units.relaxation_parameter_lu), reporter=[])
    sim(3000)
    u_norm = (flow.u()[0, n // 2, :] / flow.units.characteristic_velocity_lu).cpu().numpy()
    # Halfway bottom bounce-back wall at j=0.5, equilibrium lid at j=n-1
    y_fluid = (np.arange(1, n - 1, dtype=np.float64) - 0.5) / (n - 1.5)
    y_full = np.concatenate(([0.0], y_fluid, [1.0]))
    u_full = np.concatenate(([0.0], u_norm[1:-1], [1.0]))
    u_interp = np.interp(y_u, y_full, u_full)
    l2_err = float(np.linalg.norm(u_interp - u_ref) / np.linalg.norm(u_ref))
    gate = evaluate_validation_gate({'cavity_u_l2': l2_err}, {'cavity_u_l2': {'max': 0.15}})
    assert gate['passed'] is True


def test_poiseuille_analytic_profile_and_live_lbm_poiseuille():
    y = np.linspace(0.0, 1.0, 11)
    u = poiseuille_analytic_profile(y, 1.0, 0.8, 0.2)
    assert u[0] == 0.0 and u[-1] == 0.0 and u[5] == pytest.approx(0.5, abs=1e-14)

    for kwargs in [
        {'height': 0.0}, {'height': True}, {'height': float('nan')},
        {'viscosity': 0.0}, {'viscosity': True},
        {'force_x': float('inf')}, {'force_x': True},
    ]:
        p = {'y': [0.5], 'height': 1.0, 'force_x': 1.0, 'viscosity': 0.1}
        p.update(kwargs)
        with pytest.raises(ValueError, match='positive finite'):
            poiseuille_analytic_profile(**p)

    with pytest.raises(ValueError, match='y coordinates'):
        poiseuille_analytic_profile([0.5, float('nan')], 1.0, 1.0, 0.1)
    with pytest.raises(ValueError, match='y coordinates'):
        poiseuille_analytic_profile([-0.01, 0.5], 1.0, 1.0, 0.1)

    # Live 2D Poiseuille LBM control compared against analytic parabola (halfway bounce-back walls at 0.5 and n-1.5)
    ctx = lt.Context(torch.device('cpu'), dtype=torch.float64, use_native=False)
    n = 16
    flow = lt.PoiseuilleFlow2D(resolution=n, reynolds_number=10, mach_number=0.05, initialize_with_zeros=True, context=ctx)
    tau = flow.units.relaxation_parameter_lu
    acc_lu = flow.units.convert_acceleration_to_lu(flow.acceleration)
    sim = lt.Simulation(flow=flow, collision=lt.BGKCollision(tau, force=lt.Guo(flow, tau, acc_lu)), reporter=[])
    sim(2000)
    # Include Guo half-force velocity correction in lattice units
    u_sim_lu = flow.u()[0, n // 2, 1:-1].cpu().numpy() + 0.5 * float(acc_lu[0])
    nu_lu = float(flow.units.viscosity_lu)
    y_lu = np.arange(1, n - 1, dtype=np.float64) - 0.5
    u_ana_lu = poiseuille_analytic_profile(y_lu, float(n - 2), float(acc_lu[0]), nu_lu)
    rel_l2 = float(np.linalg.norm(u_sim_lu - u_ana_lu) / np.linalg.norm(u_ana_lu))
    gate = evaluate_validation_gate({'poiseuille_u_l2': rel_l2}, {'poiseuille_u_l2': {'max': 0.02}})
    assert gate['passed'] is True


def test_strouhal_and_drag_sinusoidal_shedding_and_validation():
    # Synthetic Re=100 cylinder wake: U=2.0, D=0.5, St=0.165 -> f_shed = 0.66 Hz, C_D=1.35, C_L_amp=0.30
    u_inf, d, rho, span = 2.0, 0.5, 1.2, 1.0
    q_dyn = 0.5 * rho * (u_inf ** 2) * d * span
    f_true = 0.165 * u_inf / d
    t = np.linspace(0.0, 40.0, 801)
    fd = np.full_like(t, 1.35 * q_dyn)
    fl = 0.30 * q_dyn * np.sin(2.0 * math.pi * f_true * t)
    res = strouhal_and_drag(t, fd, fl, rho, u_inf, d, span)
    assert res['cd_mean'] == pytest.approx(1.35, rel=1e-12)
    assert res['cl_rms'] == pytest.approx(0.30 / math.sqrt(2.0), rel=1e-2)
    assert res['strouhal'] == pytest.approx(0.165, abs=0.01)

    # Zero lift -> frequency_hz == 0.0 and strouhal == 0.0
    zero_res = strouhal_and_drag(t[:16], fd[:16], np.zeros(16), rho, u_inf, d, span)
    assert zero_res['frequency_hz'] == 0.0 and zero_res['strouhal'] == 0.0

    # Validation errors
    with pytest.raises(ValueError, match='positive finite'):
        strouhal_and_drag(t[:8], fd[:8], fl[:8], 0.0, u_inf, d)
    with pytest.raises(ValueError, match='positive finite'):
        strouhal_and_drag(t[:8], fd[:8], fl[:8], True, u_inf, d)
    with pytest.raises(ValueError, match='equal length >= 8'):
        strouhal_and_drag(t[:4], fd[:4], fl[:4], rho, u_inf, d)
    with pytest.raises(ValueError, match='equal length >= 8'):
        strouhal_and_drag(np.zeros((2, 8)), fd[:8], fl[:8], rho, u_inf, d)
    bad_fd = fd[:8].copy()
    bad_fd[0] = np.nan
    with pytest.raises(ValueError, match='equal length >= 8'):
        strouhal_and_drag(t[:8], bad_fd, fl[:8], rho, u_inf, d)
    with pytest.raises(ValueError, match='uniformly sampled'):
        strouhal_and_drag([0.0, 0.1, 0.2, 0.5, 0.6, 0.7, 0.8, 0.9], fd[:8], fl[:8], rho, u_inf, d)


def test_evaluate_validation_gate_all_branches():
    ok = evaluate_validation_gate({'a': 0.5, 'b': 1.2}, {'a': {'max': 1.0}, 'b': {'min': 1.0, 'max': 1.5}})
    assert ok['passed'] is True and ok['failures'] == []

    fail_bounds = evaluate_validation_gate(
        {'low': 0.2, 'high': 2.0, 'nan': float('nan'), 'bool': True},
        {'low': {'min': 0.5}, 'high': {'max': 1.0}, 'nan': {'max': 1.0}, 'bool': {'max': 1.0}, 'missing': {'min': 0.0}},
    )
    assert fail_bounds['passed'] is False
    assert set(fail_bounds['failures']) == {'low', 'high', 'nan', 'bool', 'missing'}

    with pytest.raises(ValueError, match='nonempty limits'):
        evaluate_validation_gate({}, {})
    with pytest.raises(ValueError, match='min and/or max'):
        evaluate_validation_gate({'a': 1.0}, {'a': {'unknown': 1.0}})
    for bad_bound in ({'max': float('nan')}, {'min': float('inf')}, {'max': True}, {'min': '0'}):
        with pytest.raises(ValueError, match='finite numbers'):
            evaluate_validation_gate({'a': 1.0}, {'a': bad_bound})
    with pytest.raises(ValueError, match='min must be <= max'):
        evaluate_validation_gate({'a': 1.0}, {'a': {'min': 2.0, 'max': 1.0}})
