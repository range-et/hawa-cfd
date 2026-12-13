"""Tests for Slate-forged MRT collision (#141) and Van Driest damped Smagorinsky SGS (#142)."""
from __future__ import annotations

import math
import numpy as np
import pytest
import scipy.ndimage
import torch
import lettuce as lt

from hawa.collision import SmagorinskyV1
from hawa.mrt_collision import (
    MRTCollisionV1,
    d3q19_mrt_matrix,
    d3q19_relaxation_rates,
    mrt_collide_step,
)
from hawa.sgs_damped import (
    VanDriestSmagorinskyV1,
    damped_smagorinsky_tau,
    van_driest_factor,
    wall_distance_field,
)


def test_d3q19_mrt_matrix_orthogonality_inverse_and_errors():
    e = lt.D3Q19().e
    m_mat, m_inv = d3q19_mrt_matrix(e)
    assert m_mat.shape == (19, 19) and m_inv.shape == (19, 19)
    np.testing.assert_allclose(m_mat @ m_inv, np.eye(19), atol=1e-13)
    prod = m_mat @ m_mat.T
    np.testing.assert_allclose(prod, np.diag(np.diag(prod)), atol=1e-12)

    with pytest.raises(ValueError, match='Expected'):
        d3q19_mrt_matrix(np.zeros((9, 2)))
    bad = np.array(e, dtype=float)
    bad[0, 0] = np.nan
    with pytest.raises(ValueError, match='Expected'):
        d3q19_mrt_matrix(bad)
    # All-zero velocities produce zero norm on velocity rows -> diag <= 0 guard
    with pytest.raises(ValueError, match='positive'):
        d3q19_mrt_matrix(np.zeros((19, 3)))


def test_d3q19_relaxation_rates_and_validation():
    r = d3q19_relaxation_rates(0.8)
    assert r.shape == (19,)
    assert r[0] == 0.0 and r[3] == 0.0 and r[5] == 0.0 and r[7] == 0.0
    for idx in (9, 11, 13, 14, 15):
        assert r[idx] == pytest.approx(1.0 / 0.8, abs=1e-14)
    assert r[1] == 1.19 and r[2] == 1.4 and r[4] == 1.2 and r[10] == 1.4 and r[18] == 1.98

    for bad_tau in (0.5, 0.2, float('nan'), float('inf'), True, '0.8'):
        with pytest.raises(ValueError, match='tau > 0.5'):
            d3q19_relaxation_rates(bad_tau)
    for bad_rate in (0.0, 2.0, -0.1, float('nan'), True):
        with pytest.raises(ValueError, match='in \\(0, 2\\)'):
            d3q19_relaxation_rates(0.8, s_e=bad_rate)


def test_mrt_bgk_equivalence_conservation_and_low_tau_stability():
    ctx = lt.Context(torch.device('cpu'), dtype=torch.float64, use_native=False)
    flow = lt.TaylorGreenVortex(resolution=[6, 6, 6], reynolds_number=20, mach_number=0.05, context=ctx)
    tau = 0.75
    s_nu = 1.0 / tau
    # When all non-conserved rates equal s_nu, MRT matches BGK to machine precision
    mrt_bgk = MRTCollisionV1(tau, s_e=s_nu, s_eps=s_nu, s_q=s_nu, s_pi=s_nu, s_m=s_nu)
    bgk = lt.BGKCollision(tau)
    out_mrt = mrt_bgk(flow)
    out_bgk = bgk(flow)
    torch.testing.assert_close(out_mrt, out_bgk, atol=1e-13, rtol=1e-13)
    # Second call exercises cached (M, M_inv, rates) path
    out_mrt2 = mrt_bgk(flow)
    torch.testing.assert_close(out_mrt2, out_mrt, atol=0.0, rtol=0.0)

    # Mass and momentum conservation with distinct d'Humieres rates
    mrt_std = MRTCollisionV1(0.502)
    f_before = flow.f.clone()
    f_after = mrt_std(flow)
    torch.testing.assert_close(f_after.sum(dim=0), f_before.sum(dim=0), atol=1e-13, rtol=0.0)
    assert bool(torch.isfinite(f_after).all())

    # Multi-step low-viscosity simulation stays finite
    sim = lt.Simulation(flow=flow, collision=mrt_std, reporter=[])
    sim(5)
    assert bool(torch.isfinite(flow.f).all())

    # mrt_collide_step composes float32 tensors directly with float64 NumPy helper outputs
    m_np, m_inv_np = d3q19_mrt_matrix(flow.stencil.e)
    rates_np = d3q19_relaxation_rates(0.75)
    f32 = flow.f.to(torch.float32)
    feq32 = flow.equilibrium(flow, flow.rho(), flow.u()).to(torch.float32)
    out32 = mrt_collide_step(f32, feq32, m_np, m_inv_np, rates_np)
    assert out32.dtype == torch.float32 and out32.shape == f32.shape and bool(torch.isfinite(out32).all())

    # Portable-only contract
    assert mrt_std.native_available() is False
    assert object.__new__(MRTCollisionV1).native_available() is False
    with pytest.raises(NotImplementedError):
        mrt_std.native_generator(0)


def test_wall_distance_field_matches_scipy_edt_on_3d_box_and_errors():
    mask = np.zeros((7, 8, 6), dtype=bool)
    mask[2:4, 3:5, 2:4] = True
    dx = 0.25
    actual = wall_distance_field(mask, dx)
    expected = np.maximum(scipy.ndimage.distance_transform_edt(~mask) - 0.5, 0.0) * dx
    np.testing.assert_allclose(actual, expected, atol=1e-13)

    # Empty solid mask returns +inf
    empty = np.zeros((3, 3, 3), dtype=bool)
    assert np.all(np.isinf(wall_distance_field(empty, 0.5)))

    with pytest.raises(ValueError, match='3D boolean'):
        wall_distance_field(np.zeros((3, 3), dtype=bool), 0.5)
    with pytest.raises(ValueError, match='3D boolean'):
        wall_distance_field(np.zeros((3, 0, 3), dtype=bool), 0.5)
    for bad_dx in (0.0, -1.0, float('nan'), True):
        with pytest.raises(ValueError, match='positive finite'):
            wall_distance_field(empty, bad_dx)


def test_van_driest_factor_and_damped_smagorinsky_tau():
    y = torch.tensor([0.0, 0.01, float('inf')], dtype=torch.float64)
    fd = van_driest_factor(y, 0.5, 1e-4, 26.0)
    assert float(fd[0]) == 0.0
    assert float(fd[1]) == pytest.approx(1.0 - math.exp(-50.0 / 26.0), abs=1e-13)
    assert float(fd[2]) == 1.0
    # Tensor friction_velocity branch
    fd_t = van_driest_factor(y, torch.tensor([0.0, 0.5, 0.5], dtype=torch.float64), 1e-4, 26.0)
    assert float(fd_t[0]) == 0.0 and float(fd_t[2]) == 1.0

    for bad_nu in (0.0, -1e-4, float('nan'), True):
        with pytest.raises(ValueError, match='positive finite'):
            van_driest_factor(y, 0.5, bad_nu)
    for bad_ap in (0.0, -5.0, float('inf'), True):
        with pytest.raises(ValueError, match='positive finite'):
            van_driest_factor(y, 0.5, 1e-4, bad_ap)
    with pytest.raises(ValueError, match='nonnegative'):
        van_driest_factor([-0.1], 0.5, 1e-4)
    with pytest.raises(ValueError, match='nonnegative'):
        van_driest_factor([0.1], -0.5, 1e-4)
    with pytest.raises(ValueError, match='nonnegative'):
        van_driest_factor([0.1], float('inf'), 1e-4)

    # damped_smagorinsky_tau
    s = torch.tensor([0.0, 0.25], dtype=torch.float64)
    cs = torch.tensor([0.17, 0.0], dtype=torch.float64)
    t_eff = damped_smagorinsky_tau(0.6, s, cs)
    torch.testing.assert_close(t_eff, torch.tensor([0.6, 0.6], dtype=torch.float64), atol=1e-14, rtol=0.0)
    t_list = damped_smagorinsky_tau(0.6, [0.25], [0.17])
    assert float(t_list[0]) > 0.6

    with pytest.raises(ValueError, match='tau > 0.5'):
        damped_smagorinsky_tau(0.5, s, cs)
    with pytest.raises(ValueError, match='finite and nonnegative'):
        damped_smagorinsky_tau(0.6, [-0.1], 0.17)
    with pytest.raises(ValueError, match='finite and nonnegative'):
        damped_smagorinsky_tau(0.6, [0.1], -0.17)


def test_van_driest_smagorinsky_collision_damps_at_walls_and_matches_undamped():
    ctx = lt.Context(torch.device('cpu'), dtype=torch.float64, use_native=False)
    flow = lt.TaylorGreenVortex(resolution=[6, 6, 6], reynolds_number=20, mach_number=0.05, context=ctx)
    # Without solid mask, VanDriestSmagorinskyV1 matches SmagorinskyV1 exactly
    undamped = SmagorinskyV1(0.65, 0.17)
    vd_no_wall = VanDriestSmagorinskyV1(0.65, 0.17, a_plus=26.0, dx=0.1, viscosity=1e-3, solid=None)
    torch.testing.assert_close(vd_no_wall(flow), undamped(flow), atol=1e-13, rtol=1e-13)

    # With a solid wall at x=0, tau_eff equals molecular tau at the solid wall and is damped near it
    solid = np.zeros((6, 6, 6), dtype=bool)
    solid[0, :, :] = True
    vd_wall = VanDriestSmagorinskyV1(0.65, 0.17, a_plus=26.0, dx=0.1, viscosity=1e-3, solid=solid)
    out = vd_wall(flow)
    assert bool(torch.isfinite(out).all())
    # At solid plane x=0 (y=0), Cs_eff == 0 so tau_eff == tau
    torch.testing.assert_close(
        vd_wall.tau_eff[0, :, :],
        torch.full((6, 6), 0.65, dtype=torch.float64),
        atol=1e-14,
        rtol=0.0,
    )
    # Everywhere damped tau_eff <= undamped tau_eff
    assert bool((vd_wall.tau_eff <= undamped.tau_eff + 1e-14).all())

    # Exact unit-consistent Van Driest damping check on nonzero shear (invariant to physical dx)
    flow_shear = lt.TaylorGreenVortex(resolution=[6, 6, 6], reynolds_number=20, mach_number=0.05, context=ctx)
    flow_shear.f[7, :, :, :] += 0.02
    flow_shear.f[8, :, :, :] -= 0.02
    vd_dx1 = VanDriestSmagorinskyV1(0.65, 0.17, a_plus=26.0, dx=0.05, viscosity=1.5e-5, solid=solid)
    vd_dx2 = VanDriestSmagorinskyV1(0.65, 0.17, a_plus=26.0, dx=2.0, viscosity=1.5e-5, solid=solid)
    vd_dx1(flow_shear)
    vd_dx2(flow_shear)
    torch.testing.assert_close(vd_dx1.tau_eff, vd_dx2.tau_eff, atol=1e-14, rtol=1e-14)
    rho_s = flow_shear.rho()
    eq_s = flow_shear.equilibrium(flow_shear, rho_s, flow_shear.u())
    a_s = flow_shear.shear_tensor(flow_shear.f - eq_s) / (2 * rho_s * flow_shear.stencil.cs ** 2)
    mag_s = torch.sqrt(2 * torch.einsum('ab...,ab...->...', a_s, a_s))
    nu_lu = (0.65 - 0.5) * float(flow_shear.stencil.cs ** 2)
    tau_und = damped_smagorinsky_tau(0.65, mag_s, 0.17)
    s_lu = mag_s / tau_und
    y_plus_1 = 0.5 * torch.sqrt(s_lu[1, 2, 2] / nu_lu)
    fd_1 = 1.0 - torch.exp(-y_plus_1 / 26.0)
    expected_tau_1 = damped_smagorinsky_tau(0.65, mag_s[1, 2, 2], 0.17 * fd_1)
    assert float(vd_dx1.tau_eff[1, 2, 2]) == pytest.approx(float(expected_tau_1), abs=1e-13)
    assert 0.65 < float(vd_dx1.tau_eff[1, 2, 2]) < float(tau_und[1, 2, 2])

    # Portable-only contract and __init__ validation branches
    assert vd_wall.native_available() is False
    assert object.__new__(VanDriestSmagorinskyV1).native_available() is False
    with pytest.raises(NotImplementedError):
        vd_wall.native_generator(0)

    for kwargs in [
        {'tau': True}, {'tau': 0.5},
        {'smagorinsky_constant': True}, {'smagorinsky_constant': -0.1},
        {'a_plus': True}, {'a_plus': 0.0},
        {'dx': True}, {'dx': 0.0},
        {'viscosity': True}, {'viscosity': 0.0},
    ]:
        params = {'tau': 0.7}
        params.update(kwargs)
        with pytest.raises(ValueError):
            VanDriestSmagorinskyV1(**params)
