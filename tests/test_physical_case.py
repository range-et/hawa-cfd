"""Tests for solver-agnostic SI physical case reuse across numerical methods (#20)."""
from __future__ import annotations

import copy
import numpy as np
import pytest

from hawa.physical_case import (
    _check_vec3,
    adapt_case_to_lbm,
    adapt_case_to_openfoam,
    compare_method_probes,
    validate_physical_case,
)
from hawa.plugin import Session


def _sample_case(**overrides):
    case = {
        'schema': 'hawa-physical-case-1',
        'name': 'channel-control',
        'domain': {'origin_m': [0.0, 0.0, 0.0], 'size_m': [3.5, 2.5, 2.5], 'dx_m': 0.5},
        'fluid': {'density_kg_m3': 1.225, 'viscosity_m2_s': 0.2, 'speed_m_s': 1.0},
        'boundaries': ['inlet', 'outlet', 'wall', 'wall', 'slip', 'slip'],
        'probes_m': [[1.5, 0.75, 0.75]],
    }
    case.update(overrides)
    return case


def test_shared_physical_case_runs_across_two_lbm_methods_and_openfoam_handoff():
    case = _sample_case()
    snapshot = copy.deepcopy(case)
    validated = validate_physical_case(case)
    # Must not mutate caller dict
    assert case == snapshot and validated['physics_flags'] == {}

    spec_bgk = adapt_case_to_lbm(case, method='lbm-bgk', mach=0.05)
    spec_reg = adapt_case_to_lbm(case, method='lbm-regularized', mach=0.05)
    of_handoff = adapt_case_to_openfoam(case)

    assert spec_bgk['shape'] == [8, 6, 6] and spec_bgk['collision'] == 'bgk'
    assert spec_reg['shape'] == [8, 6, 6] and spec_reg['collision'] == 'regularized'
    assert of_handoff['cells'] == [7, 5, 5] and of_handoff['faces'][:2] == ['velocity', 'pressure']

    # Run every supported adapt_case_to_lbm method in a live Session and compare SI probes
    lbm_keys = ('shape', 'dx', 'origin_world_m', 'speed', 'viscosity', 'density', 'mach', 'collision', 'boundaries')
    spec_trt = adapt_case_to_lbm(case, method='lbm-trt', mach=0.05)
    assert spec_trt['collision'] == 'trt'
    s_bgk = Session({k: spec_bgk[k] for k in lbm_keys}, 'cpu')
    s_trt = Session({k: spec_trt[k] for k in lbm_keys}, 'cpu')
    s_reg = Session({k: spec_reg[k] for k in lbm_keys}, 'cpu')
    try:
        s_bgk.advance(5)
        s_trt.advance(2)
        s_reg.advance(5)
        va = [s_bgk.flow.u_pu[:, 3, 2, 2].detach().cpu().numpy().tolist()]
        vb = [s_reg.flow.u_pu[:, 3, 2, 2].detach().cpu().numpy().tolist()]
        pa = [float(s_bgk.flow.p_pu[0, 3, 2, 2].detach().cpu())]
        pb = [float(s_reg.flow.p_pu[0, 3, 2, 2].detach().cpu())]
    finally:
        s_bgk.release()
        s_trt.release()
        s_reg.release()

    cmp = compare_method_probes(va, vb, pa, pb, velocity_rel_tol=0.15, pressure_abs_tol=2.0)
    assert cmp['passed'] is True and cmp['probe_count'] == 1


def test_physical_case_validation_and_adapter_rejection_branches():
    # _check_vec3 guards
    with pytest.raises(ValueError, match='msg'):
        _check_vec3([1, 2], False, 'msg')
    with pytest.raises(ValueError, match='msg'):
        _check_vec3([1, True, 3], False, 'msg')
    with pytest.raises(ValueError, match='msg'):
        _check_vec3([1, 0, 3], True, 'msg')

    # validate_physical_case guards
    with pytest.raises(ValueError, match='hawa-physical-case-1'):
        validate_physical_case({'schema': 'wrong'})
    with pytest.raises(ValueError, match='Unknown'):
        validate_physical_case(_sample_case(extra=1))
    with pytest.raises(ValueError, match='Invalid physical domain'):
        validate_physical_case(_sample_case(domain={'origin_m': [0, 0, 0]}))
    with pytest.raises(ValueError, match='Invalid physical domain'):
        validate_physical_case(_sample_case(domain={'origin_m': [0, 0, 0], 'size_m': [1, 1, 1], 'dx_m': 0.0}))
    with pytest.raises(ValueError, match='Invalid fluid'):
        validate_physical_case(_sample_case(fluid={'density_kg_m3': 1.0}))
    with pytest.raises(ValueError, match='Invalid fluid'):
        validate_physical_case(_sample_case(fluid={'density_kg_m3': 1.0, 'viscosity_m2_s': -1.0, 'speed_m_s': 1.0}))
    with pytest.raises(ValueError, match='Six valid'):
        validate_physical_case(_sample_case(boundaries=['inlet']))
    with pytest.raises(ValueError, match='probes_m'):
        validate_physical_case(_sample_case(probes_m='bad'))
    with pytest.raises(ValueError, match='physics_flags'):
        validate_physical_case(_sample_case(physics_flags={'thermal': 'yes'}))

    # adapt_case_to_lbm rejections
    for bad_method in ('fvm', 'lbm-mrt', 'lbm-vandriest'):
        with pytest.raises(ValueError, match='Unsupported LBM method'):
            adapt_case_to_lbm(_sample_case(), method=bad_method)
    with pytest.raises(ValueError, match='mach'):
        adapt_case_to_lbm(_sample_case(), mach=True)
    with pytest.raises(ValueError, match='mach'):
        adapt_case_to_lbm(_sample_case(), mach=0.5)
    for flag in ('free_surface', 'moving_bodies', 'neutral_atmosphere', 'refinement', 'custom_physics'):
        with pytest.raises(ValueError, match='Unsupported LBM physics'):
            adapt_case_to_lbm(_sample_case(physics_flags={flag: True}))
    with pytest.raises(ValueError, match='pressure'):
        adapt_case_to_lbm(_sample_case(boundaries=['inlet', 'pressure', 'wall', 'wall', 'slip', 'slip']))

    # adapt_case_to_openfoam rejections
    with pytest.raises(ValueError, match='Unsupported OpenFOAM physics'):
        adapt_case_to_openfoam(_sample_case(physics_flags={'moving_bodies': True}))

    # compare_method_probes rejections
    with pytest.raises(ValueError, match='tolerances'):
        compare_method_probes([[1, 0, 0]], [[1, 0, 0]], [0.0], [0.0], velocity_rel_tol=0.0)
    with pytest.raises(ValueError, match='tolerances'):
        compare_method_probes([[1, 0, 0]], [[1, 0, 0]], [0.0], [0.0], pressure_abs_tol=-1.0)
    with pytest.raises(ValueError, match='matching shapes'):
        compare_method_probes([[1, 0]], [[1, 0]], [0.0], [0.0])
    with pytest.raises(ValueError, match='matching shapes'):
        compare_method_probes([[np.nan, 0, 0]], [[1, 0, 0]], [0.0], [0.0])
    with pytest.raises(ValueError, match='matching shapes'):
        compare_method_probes(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0,)), np.zeros((0,)))
