"""Tests for Slate-forged #17 vector_slices, #19 refinement_regions, #16 bootstrap_recovery, and #18 onboarding_examples."""
from __future__ import annotations

import numpy as np
import pytest

from hawa.bootstrap_recovery import diagnose_install_state, select_torch_wheel_plan
from hawa.onboarding_examples import drone_part_example_spec, submerged_rudder_example_spec
from hawa.plugin import Session
from hawa.refinement_regions import (
    _validate_single_region,
    refinement_mass_conservation,
    validate_refinement_regions,
)
from hawa.vector_slices import normalize_fixed_legend, sample_vector_slice


def test_vector_slices_sampling_projection_legend_and_no_mutation():
    u = np.ones((3, 4, 4, 4), dtype=np.float64)
    u[0] = 3.0
    u[1] = 4.0
    u[2] = 0.0
    u_orig = u.copy()
    solid = np.zeros((4, 4, 4), dtype=bool)
    solid[1, 0, 0] = True

    res = sample_vector_slice(u, solid, axis=0, index=1, stride=2, projection='in-plane', scale=2.0)
    # Caller snapshot must not be mutated
    np.testing.assert_array_equal(u, u_orig)
    assert res['vectors'].shape == (3, 2, 2)
    # Normal component (axis=0) zeroed in-plane; masked cell (0, 0) zeroed & NaN speed
    assert res['vectors'][0, 1, 1] == 0.0
    assert res['vectors'][1, 1, 1] == pytest.approx(8.0)
    assert res['valid'][0, 0] == False  # noqa: E712
    assert np.isnan(res['speed'][0, 0])
    assert res['speed'][1, 1] == pytest.approx(5.0)
    assert res['vectors'][1, 0, 0] == 0.0

    # 3d projection retains normal component
    res3d = sample_vector_slice(u, solid, axis=0, index=1, stride=1, projection='3d', scale=1.0)
    assert res3d['vectors'][0, 1, 1] == pytest.approx(3.0)

    # Legend normalization preserves NaN and clips out-of-range
    norm = normalize_fixed_legend(res['speed'], 0.0, 10.0)
    assert np.isnan(norm[0, 0]) and norm[1, 1] == pytest.approx(0.5)
    norm_clip = normalize_fixed_legend([-2.0, 5.0, 20.0], 0.0, 10.0)
    np.testing.assert_allclose(norm_clip, [0.0, 0.5, 1.0])

    # Validation error branches
    for bad_bounds in [(True, 1.0), (0.0, float('inf')), (2.0, 1.0)]:
        with pytest.raises(ValueError, match='Fixed legend'):
            normalize_fixed_legend([0.5], *bad_bounds)
    with pytest.raises(ValueError, match='matching solid'):
        sample_vector_slice(np.zeros((2, 4, 4, 4)), solid, 0, 0)
    bad_u = u.copy()
    bad_u[0, 0, 0, 0] = np.nan
    with pytest.raises(ValueError, match='matching solid'):
        sample_vector_slice(bad_u, solid, 0, 0)
    with pytest.raises(ValueError, match='axis'):
        sample_vector_slice(u, solid, 3, 0)
    with pytest.raises(ValueError, match='index'):
        sample_vector_slice(u, solid, 0, 4)
    with pytest.raises(ValueError, match='stride'):
        sample_vector_slice(u, solid, 0, 0, stride=0)
    with pytest.raises(ValueError, match='projection'):
        sample_vector_slice(u, solid, 0, 0, projection='bad')
    with pytest.raises(ValueError, match='scale'):
        sample_vector_slice(u, solid, 0, 0, scale=0.0)


def test_refinement_regions_topology_and_mass_conservation():
    summary = validate_refinement_regions(
        [20, 20, 20],
        [
            {'id': 'outer', 'level': 1, 'lower': [2, 2, 2], 'upper': [14, 14, 14]},
            {'id': 'inner', 'level': 2, 'lower': [4, 4, 4], 'upper': [10, 10, 10]},
        ],
    )
    assert summary['region_count'] == 2 and summary['max_level_used'] == 2
    assert summary['total_fine_cells'] == (12 * 2) ** 3 + (6 * 4) ** 3

    # Non-overlapping sibling regions at level 1
    sib = validate_refinement_regions(
        [20, 20, 20],
        [
            {'id': 'left', 'level': 1, 'lower': [2, 2, 2], 'upper': [6, 6, 6]},
            {'id': 'right', 'level': 1, 'lower': [8, 2, 2], 'upper': [12, 6, 6]},
        ],
    )
    assert sib['region_count'] == 2

    # Error branches for _validate_single_region and validate_refinement_regions
    for bad_reg in [
        'not-a-dict',
        {'id': '', 'level': 1, 'lower': [2, 2, 2], 'upper': [6, 6, 6]},
        {'id': 'a', 'level': 5, 'lower': [2, 2, 2], 'upper': [6, 6, 6]},
        {'id': 'a', 'level': 1, 'lower': 'bad', 'upper': [6, 6, 6]},
        {'id': 'a', 'level': 1, 'lower': [2, 2], 'upper': [6, 6, 6]},
        {'id': 'a', 'level': 1, 'lower': [True, 2, 2], 'upper': [6, 6, 6]},
        {'id': 'a', 'level': 1, 'lower': [1, 2, 2], 'upper': [6, 6, 6]},
        {'id': 'a', 'level': 1, 'lower': [2, 2, 2], 'upper': [3, 6, 6]},
    ]:
        with pytest.raises(ValueError, match='Invalid refinement region'):
            _validate_single_region(bad_reg, [20, 20, 20], 3)

    with pytest.raises(ValueError, match='coarse_shape'):
        validate_refinement_regions([4, 4, 4], [])
    with pytest.raises(ValueError, match='max_levels'):
        validate_refinement_regions([16, 16, 16], [], max_levels=0)
    with pytest.raises(ValueError, match='Invalid refinement region'):
        validate_refinement_regions([16, 16, 16], [])
    with pytest.raises(ValueError, match='Duplicate'):
        validate_refinement_regions([20, 20, 20], [
            {'id': 'dup', 'level': 1, 'lower': [2, 2, 2], 'upper': [6, 6, 6]},
            {'id': 'dup', 'level': 1, 'lower': [8, 2, 2], 'upper': [12, 6, 6]},
        ])
    with pytest.raises(ValueError, match='Overlapping'):
        validate_refinement_regions([20, 20, 20], [
            {'id': 'a', 'level': 1, 'lower': [2, 2, 2], 'upper': [8, 8, 8]},
            {'id': 'b', 'level': 1, 'lower': [6, 6, 6], 'upper': [12, 12, 12]},
        ])
    with pytest.raises(ValueError, match='parent region'):
        validate_refinement_regions([20, 20, 20], [
            {'id': 'outer', 'level': 1, 'lower': [2, 2, 2], 'upper': [8, 8, 8]},
            {'id': 'orphan', 'level': 2, 'lower': [2, 2, 2], 'upper': [8, 8, 8]},
        ])

    # Mass conservation — cell-centered (2*span) AND RefinedStepper inclusive-endpoint (2*span + 1)
    cr = np.ones((8, 8, 8), dtype=np.float64)
    fr_cell = np.ones((4, 4, 4), dtype=np.float64)
    mc = refinement_mass_conservation(cr, fr_cell, [1, 1, 1], [3, 3, 3], 2)
    assert mc['coarse_mass'] == pytest.approx(8.0) and mc['relative_error'] == pytest.approx(0.0)

    fr_vertex = np.ones((9, 9, 9), dtype=np.float64)
    mc_v = refinement_mass_conservation(cr, fr_vertex, [2, 2, 2], [6, 6, 6], 2)
    assert mc_v['coarse_mass'] == pytest.approx(64.0) and mc_v['relative_error'] == pytest.approx(0.0)

    with pytest.raises(ValueError, match='Only 2:1'):
        refinement_mass_conservation(cr, fr_cell, [1, 1, 1], [3, 3, 3], 4)
    with pytest.raises(ValueError, match='finite positive 3D'):
        refinement_mass_conservation(np.zeros((8, 8, 8)), fr_cell, [1, 1, 1], [3, 3, 3], 2)
    for lo, hi in [('bad', [3, 3, 3]), ([True, 1, 1], [3, 3, 3]), ([1, 1], [3, 3, 3]), ([0, 0, 0], [9, 3, 3]), ([1, 1, 1], [2, 2, 2])]:
        with pytest.raises(ValueError, match='Fine patch shape'):
            refinement_mass_conservation(cr, fr_cell, lo, hi, 2)


def test_bootstrap_recovery_plans_and_diagnostics():
    win_cuda = select_torch_wheel_plan('win32', 'amd64', 'cu128')
    assert win_cuda['backend'] == 'cuda' and 'cu128' in win_cuda['index_url']
    win_cpu = select_torch_wheel_plan('windows', 'amd64')
    assert win_cpu['backend'] == 'cpu' and '/whl/cpu' in win_cpu['index_url']
    mac_mps = select_torch_wheel_plan('darwin', 'arm64')
    assert mac_mps['backend'] == 'mps'
    mac_cpu = select_torch_wheel_plan('macos', 'x86_64')
    assert mac_cpu['backend'] == 'cpu'
    lin_cuda = select_torch_wheel_plan('linux', 'x86_64', 'cu126')
    assert lin_cuda['backend'] == 'cuda' and '+cu126' in lin_cuda['package']
    lin_cpu = select_torch_wheel_plan('linux', 'x86_64')
    assert lin_cpu['backend'] == 'cpu' and '+cpu' in lin_cpu['package']

    with pytest.raises(ValueError, match='Unsupported platform'):
        select_torch_wheel_plan('freebsd', 'x86_64')
    with pytest.raises(ValueError, match='Unsupported Windows CUDA'):
        select_torch_wheel_plan('win32', 'amd64', 'cu999')
    with pytest.raises(ValueError, match='Unsupported Linux CUDA'):
        select_torch_wheel_plan('linux', 'x86_64', 'cu999')

    healthy = diagnose_install_state({'python': '3.9.25', 'torch': '2.8.0+cu128'}, {'torch': '2.8.0'})
    assert healthy['healthy'] is True and healthy['actions'] == []
    healthy_cpu = diagnose_install_state({'python': '3.9.25', 'torch': '2.8.0+cpu'}, {'torch': '2.8.0'})
    assert healthy_cpu['healthy'] is True
    suffix_mismatch = diagnose_install_state({'python': '3.9.25', 'torch': '2.8.0+cpu'}, {'torch': '2.8.0+cu128'})
    assert suffix_mismatch['healthy'] is False and suffix_mismatch['mismatched'] == ['torch']
    broken = diagnose_install_state({'python': '3.12.0', 'torch': '2.7.0+cu128'}, {'torch': '2.8.0', 'numpy': '2.0.2'})
    assert broken['healthy'] is False and broken['missing'] == ['numpy'] and broken['mismatched'] == ['torch']
    assert len(broken['actions']) == 3
    with pytest.raises(ValueError, match='nonempty required'):
        diagnose_install_state({}, {})


def test_onboarding_examples_build_valid_runnable_windflow_specs():
    drone = drone_part_example_spec(dx_m=0.1, speed_m_s=2.0)
    rudder = submerged_rudder_example_spec(dx_m=0.25, speed_m_s=1.0)
    assert drone['density'] == 1.225 and 'no spinning rotors' in drone['limits']
    assert rudder['density'] == 998.0 and 'no free surface' in rudder['limits']

    # Both coarse onboarding specs must build and step cleanly in Hawa Session + sample_vector_slice
    keys = ('shape', 'dx', 'origin_world_m', 'speed', 'viscosity', 'density', 'mach', 'collision', 'boundaries')
    for ex in (drone, rudder):
        s = Session({k: ex[k] for k in keys}, 'cpu')
        try:
            s.advance(2)
            vs = ex['vector_slice']
            sl = sample_vector_slice(
                s.flow.u_pu.detach().cpu().numpy(),
                s.flow.solid.detach().cpu().numpy(),
                axis=vs['axis'],
                index=vs['index'],
                stride=vs['stride'],
                projection=vs['projection'],
            )
            assert bool(sl['valid'].any())
        finally:
            s.release()

    for bad in (0.0, True, float('nan')):
        with pytest.raises(ValueError, match='positive finite'):
            drone_part_example_spec(dx_m=bad)
        with pytest.raises(ValueError, match='positive finite'):
            submerged_rudder_example_spec(speed_m_s=bad)
