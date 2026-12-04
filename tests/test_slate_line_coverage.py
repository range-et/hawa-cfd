"""Targeted asserting coverage tests for Slate-generated Python branches and helpers."""
from __future__ import annotations

import json
import sys
import threading
import types
import zipfile
from collections import deque
from pathlib import Path

import lettuce as lt
import numpy as np
import pytest
import torch


def _sparse_file(path: Path, size: int) -> Path:
    with path.open('wb') as handle:
        handle.seek(size - 1)
        handle.write(b'\x00')
    return path


def _deflated_zip(path: Path, entries: dict) -> Path:
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in entries.items():
            zf.writestr(name, data)
    return path


def test_airfoils_and_atmosphere_guards(tmp_path):
    from hawa import airfoils, atmosphere

    big_airfoil = _sparse_file(tmp_path / 'big_foil.dat', 2_000_001)
    with pytest.raises(ValueError, match='2 MB'):
        airfoils.read_airfoil(big_airfoil)

    lednicer = tmp_path / 'led.dat'
    lednicer.write_text('2 4\n0.0 0.0\n0.5 0.1\n1.0 0.0\n0.5 -0.1\n0.0 0.0\n')
    with pytest.raises(ValueError, match='Lednicer'):
        airfoils.read_airfoil(lednicer)

    short_foil = tmp_path / 'short.dat'
    short_foil.write_text('0 0\n0.5 0.1\n0.5 0.1\n0.5 0.1\n1 0\n')
    with pytest.raises(ValueError, match='two-column airfoil coordinates'):
        airfoils.read_airfoil(short_foil)

    many_foil = tmp_path / 'many.dat'
    many_foil.write_text('\n'.join(f'{i / 10001.0} 0.0' for i in range(10001)))
    with pytest.raises(ValueError, match='10000 coordinates'):
        airfoils.read_airfoil(many_foil)

    big_polar = _sparse_file(tmp_path / 'big_polar.csv', 5_000_001)
    with pytest.raises(ValueError, match='5 MB'):
        airfoils.read_polar(big_polar)

    bad_polar = tmp_path / 'bad_polar.csv'
    bad_polar.write_text('XFOIL preamble before table\nalpha cl cd\n0.0 0.1\n')
    with pytest.raises(ValueError, match='Expected headers alpha, cl, cd'):
        airfoils.read_polar(bad_polar)

    with pytest.raises(ValueError, match='finite unit vector'):
        atmosphere._normal([1.0, 0.0])
    with pytest.raises(ValueError, match='finite unit vector'):
        atmosphere._normal([np.nan, 0.0, 1.0])


def test_boundary_data_validation_guards(tmp_path, monkeypatch):
    from hawa import boundary_data as bd

    with pytest.raises(ValueError, match='orthonormal basis'):
        bd.geometry({'dx': 1.0, 'basis': [[1.0, 0.0], [0.0, 1.0]]})

    with pytest.raises(ValueError, match='64 MiB budget'):
        bd.read(_sparse_file(tmp_path / 'big_bd.npz', bd.MAX_BYTES + 1))

    expanded_bd = _deflated_zip(
        tmp_path / 'exp_bd.npz',
        {'metadata.npy': b'{}', 'big.bin': b'\x00' * (bd.MAX_BYTES + 1024)},
    )
    with pytest.raises(ValueError, match='Expanded boundary file exceeds 64 MiB'):
        bd.read(expanded_bd)

    bad_schema = tmp_path / 'bad_schema.npz'
    np.savez_compressed(
        bad_schema,
        times=np.array([0.0, 1.0]),
        velocity=np.ones((2, 3, 2, 2), dtype=np.float32),
        metadata=np.array(json.dumps({'schema': 'wrong-schema'})),
    )
    with pytest.raises(ValueError, match='Unsupported boundary schema'):
        bd.read(bad_schema)

    neutral_v1 = tmp_path / 'neutral_v1.npz'
    np.savez_compressed(
        neutral_v1,
        times=np.array([0.0, 1.0]),
        velocity=np.ones((2, 3, 2, 2), dtype=np.float32),
        metadata=np.array(
            json.dumps({
                'schema': bd.SCHEMA,
                'grid': {'shape': [2, 2, 2]},
                'quality': {'transfer_scope': 'experimental-neutral-nesting'},
            })
        ),
    )
    with pytest.raises(ValueError, match='Neutral parent data requires v2'):
        bd.read(neutral_v1)

    with pytest.raises(ValueError, match='256 MiB budget'):
        bd.file_schema(_sparse_file(tmp_path / 'big_bs.npz', 256 * 1024 ** 2 + 1))

    exp_bs = _deflated_zip(
        tmp_path / 'exp_bs.npz',
        {'metadata.npy': b'{}', 'big.bin': b'\x00' * (256 * 1024 ** 2 + 1024)},
    )
    with pytest.raises(ValueError, match='Expanded boundary series exceeds 256 MiB'):
        bd.file_schema(exp_bs)

    big_meta = _deflated_zip(
        tmp_path / 'big_meta.npz',
        {'metadata.npy': b' ' * (16 * 1024 ** 2 + 64)},
    )
    with pytest.raises(ValueError, match='Boundary metadata exceeds 16 MiB'):
        bd.file_schema(big_meta)

    rdir = tmp_path / 'rec'
    rdir.mkdir()
    pcase = {'shape': [4, 4, 4], 'dx': 1.0, 'origin': [0.0, 0.0, 0.0], 'speed': 1.0}
    f0 = rdir / 'f0.npz'
    np.savez_compressed(
        f0,
        velocity=np.ones((3, 4, 4, 4), dtype=np.float32),
        pressure=np.zeros((4, 4, 4), dtype=np.float32),
        density=np.ones((4, 4, 4), dtype=np.float32),
        metadata=np.array(
            json.dumps({
                'case': pcase,
                'time': 0.0,
                'quality': {'transfer_scope': 'experimental-neutral-nesting'},
            })
        ),
    )
    with pytest.raises(ValueError, match='BoundarySeries v2'):
        bd._sample_inlet_frames(
            [{'file': 'f0.npz', 'time': 0.0}],
            rdir / 'manifest.json',
            {'case': pcase},
            np.zeros((4, 3)),
            np.eye(3),
            [4, 4, 4],
            lambda _n: None,
        )

    monkeypatch.setattr(bd, 'digest', lambda _p: 'abc')
    fake_plugin = types.SimpleNamespace(check_case=lambda _s: None)
    monkeypatch.setitem(sys.modules, 'hawa.plugin', fake_plugin)
    with pytest.raises(ValueError, match='Time-window selection requires BoundarySeries v2'):
        bd.capture(rdir / 'manifest.json', {'shape': [4, 4, 4], 'dx': 1.0}, tmp_path / 'o1.npz', start_time=0.5)

    mpath = rdir / 'manifest.json'
    mpath.write_text(json.dumps({'case': pcase, 'frames': [{'file': 'f0.npz', 'time': 0.0}], 'complete': False}))
    monkeypatch.setitem(sys.modules, 'hawa.recording', types.SimpleNamespace(
        read_manifest=lambda _m: (mpath, {'complete': False, 'case': pcase, 'frames': []}, 1.0)
    ))
    with pytest.raises(ValueError, match='Parent recording must be complete'):
        bd.capture(mpath, {'shape': [4, 4, 4], 'dx': 1.0, 'speed': 1.0}, tmp_path / 'o2.npz')

    digests = iter(['h1', 'h2'])
    monkeypatch.setattr(bd, 'digest', lambda _p: next(digests))
    monkeypatch.setattr(bd, '_sample_inlet_frames', lambda *a: ([], [], [], {}))
    monkeypatch.setitem(sys.modules, 'hawa.recording', types.SimpleNamespace(
        read_manifest=lambda _m: (mpath, {'complete': True, 'case': pcase, 'frames': [{'file': 'f0.npz', 'time': 0.0}, {'file': 'f0.npz', 'time': 1.0}]}, 1.0)
    ))
    with pytest.raises(ValueError, match='Parent recording changed during capture'):
        bd.capture(mpath, {'shape': [4, 4, 4], 'dx': 1.0, 'speed': 1.0}, tmp_path / 'o3.npz')

    v1_valid = tmp_path / 'v1_valid.npz'
    meta_v1 = {
        'schema': bd.SCHEMA,
        'grid': bd.grid_key({'shape': [4, 4, 4], 'dx': 1.0}),
        'quality': {'policy': 'hawa-low-mach-v1', 'transfer_eligible': True, 'status': 'within-tested-envelope'},
    }
    np.savez_compressed(v1_valid, times=np.array([0.0, 1.0]), velocity=np.ones((2, 3, 4, 4), dtype=np.float32) * 10.0, metadata=np.array(json.dumps(meta_v1)))
    monkeypatch.setattr(bd, 'digest', lambda _p: 'fixed')
    flow_bad_grid = types.SimpleNamespace(spec={'shape': [5, 5, 5], 'dx': 1.0, 'boundary_field': {'path': str(v1_valid), 'sha256': 'fixed'}}, mask=np.ones((4, 4), bool))
    with pytest.raises(ValueError, match='Boundary grid mismatch'):
        bd.FieldInlet(flow_bad_grid, np.ones((4, 4), bool))

    flow_high_mach = types.SimpleNamespace(spec={'shape': [4, 4, 4], 'dx': 1.0, 'speed': 1.0, 'mach': 0.05, 'boundary_field': {'path': str(v1_valid), 'sha256': 'fixed'}})
    with pytest.raises(ValueError, match='exceeds child lattice Mach 0.15'):
        bd.FieldInlet(flow_high_mach, np.ones((4, 4), bool))

    fi = object.__new__(bd.FieldInlet)
    fi.times = np.array([0.0, 1.0])
    with pytest.raises(ValueError, match='Boundary time coverage exhausted'):
        fi(types.SimpleNamespace(i=10, units=types.SimpleNamespace(convert_time_to_pu=lambda _i: 2.0)))


def test_boundary_series_guards_and_interpolator(tmp_path, monkeypatch):
    from hawa import boundary_data as bd
    from hawa import boundary_series as bs

    patches = [{'id': 'x-', 'face': 'x-', 'condition': {'type': 'open'}}] + [
        {'id': f, 'face': f, 'condition': {'type': 'wall' if f == 'z-' else 'slip'}}
        for f in ('x+', 'y-', 'y+', 'z-', 'z+')
    ]
    cspec = {
        'shape': [4, 4, 4], 'dx': 1.0, 'origin': [0.0, 0.0, 0.0], 'speed': 10.0, 'mach': 0.05,
        'neutral_precursor': {'mode': 'external', 'roughness_length_m': 0.01},
        'boundary_set': {'schema': 1, 'patches': patches},
    }
    faces = bs.active_faces(cspec)
    indices, solid = bs.layout(cspec, faces)
    m = len(indices)
    world = indices.astype(float)
    meta = {
        'schema': bs.SCHEMA,
        'grid': bd.grid_key(cspec),
        'faces': faces,
        'child_geometry_sha256': bs.geometry_key(cspec),
        'quality': {'policy': 'hawa-low-mach-v1', 'transfer_eligible': True, 'status': 'within-tested-envelope', 'transfer_scope': 'experimental-neutral-nesting'},
        'source': {'case': cspec, 'frame_sha256': ['a', 'b'], 'absolute_start_seconds': 0.0, 'time_offset_seconds': 0.0},
    }
    arrs = {
        'times': np.array([0.0, 1.0]),
        'indices': indices,
        'solid': solid,
        'velocity': np.ones((2, 3, m), dtype=np.float32),
        'pressure': np.zeros((2, m), dtype=np.float32),
        'initial_velocity': np.ones((3, 4, 4, 4), dtype=np.float32),
        'initial_pressure': np.zeros((4, 4, 4), dtype=np.float32),
        'world_m': world,
        'strain_rate': np.zeros((2, 3, 3, m), dtype=np.float32),
        'initial_strain_rate': np.zeros((3, 3, 4, 4, 4), dtype=np.float32),
    }

    bad_arrs = dict(arrs, times=np.array([1.0, 2.0]))
    with pytest.raises(ValueError, match='must start at zero'):
        bs._validate_read_arrays(bad_arrs, meta)
    with pytest.raises(ValueError, match='Invalid boundary indices'):
        bs._validate_read_arrays(dict(arrs, indices=indices * 0 - 1), meta)
    with pytest.raises(ValueError, match='Invalid mapped faces'):
        bs._validate_read_arrays(arrs, dict(meta, faces=['x-', 'x-']))
    with pytest.raises(ValueError, match='exactly cover the selected faces'):
        bs._validate_read_arrays(dict(arrs, indices=np.zeros_like(indices)), meta)
    with pytest.raises(ValueError, match='Invalid boundary pressure'):
        bs._validate_read_arrays(dict(arrs, pressure=np.zeros((2, m + 1), dtype=np.float32)), meta)
    with pytest.raises(ValueError, match='solid mask must be boolean'):
        bs._validate_read_arrays(dict(arrs, solid=solid.astype(int)), meta)
    with pytest.raises(ValueError, match='world coordinates do not match'):
        bs._validate_read_arrays(dict(arrs, world_m=world + 5.0), meta)

    with pytest.raises(ValueError, match='256 MiB budget'):
        bs.read(_sparse_file(tmp_path / 'big_v2.npz', bs.SERIES_MAX_BYTES + 1))

    exp_v2 = _deflated_zip(tmp_path / 'exp_v2.npz', {'metadata.npy': b'{}', 'big.bin': b'\x00' * (bs.SERIES_MAX_BYTES + 1024)})
    with pytest.raises(ValueError, match='Expanded boundary series exceeds 256 MiB'):
        bs.read(exp_v2)

    npz_p = tmp_path / 'v2_test.npz'
    np.savez_compressed(npz_p, **arrs, metadata=np.array(json.dumps(dict(meta, schema='wrong'))))
    with pytest.raises(ValueError, match='Unsupported boundary schema'):
        bs.read(npz_p)

    np.savez_compressed(npz_p, **arrs, metadata=np.array(json.dumps(dict(meta, quality={'status': 'rejected'}))))
    with pytest.raises(ValueError, match='Source numerical quality'):
        bs.read(npz_p)

    np.savez_compressed(npz_p, **arrs, metadata=np.array(json.dumps(dict(meta, source={'case': cspec, 'frame_sha256': ['only_one'], 'absolute_start_seconds': 0.0, 'time_offset_seconds': 0.0}))))
    with pytest.raises(ValueError, match='provenance is incomplete'):
        bs.read(npz_p)

    with pytest.raises(ValueError, match='different child grid'):
        bs.validate_attachment(dict(cspec, shape=[5, 5, 5]), arrs, meta)
    with pytest.raises(ValueError, match='Exterior face layout changed'):
        bs.validate_attachment(cspec, arrs, dict(meta, faces=['x-', 'x+']))
    with pytest.raises(ValueError, match='exceeds child lattice Mach 0.10'):
        bs.validate_attachment(dict(cspec, speed=0.1), arrs, meta)

    with pytest.raises(ValueError, match='declared neutral wall law'):
        bs._ground_factors(np.array([[0.0, 0.0, -0.1]]), {'shape': [4, 4, 4], 'dx': 1.0, 'origin': [0.0, 0.0, 0.0]}, np.array([True]), np.array([4, 4, 4]), 1.0)

    par_arr = {'pressure': np.zeros((4, 4, 4)), 'velocity': np.zeros((3, 4, 4, 4)), 'solid': np.ones((4, 4, 4), bool)}
    with pytest.raises(ValueError, match='no parent fluid support'):
        bs.sample_parent(par_arr, {'shape': [4, 4, 4], 'dx': 1.0, 'origin': [0.0, 0.0, 0.0]}, np.array([[1.0, 1.0, 1.0]]), np.array([False]))

    assert bs.sample_wall_history({'wall_velocity': np.zeros((3, 4, 4))}, dict(cspec, basis=[[1, 0, 0], [0, 0, -1], [0, 1, 0]]), cspec) is None
    assert bs.sample_wall_history({'wall_velocity': np.zeros((3, 4, 4))}, dict(cspec, origin=[0.0, 0.0, 5.0]), cspec) is None
    assert bs.sample_wall_history({'wall_velocity': np.zeros((3, 4, 4))}, {'shape': [4, 4, 4], 'dx': 1.0, 'origin': [0.0, 0.0, 0.0], 'neutral_precursor': {'wall_filter_seconds': 2.0}}, cspec) is None

    fdir = tmp_path / 'frames'
    fdir.mkdir()
    fr_p = fdir / 'f0.npz'
    np.savez_compressed(
        fr_p,
        velocity=np.ones((3, 4, 4, 4), dtype=np.float32),
        pressure=np.zeros((4, 4, 4), dtype=np.float32),
        density=np.ones((4, 4, 4), dtype=np.float32),
        metadata=np.array(json.dumps({'case': cspec, 'time': 99.0, 'quality': meta['quality']})),
    )
    with pytest.raises(ValueError, match='provenance does not match manifest'):
        bs._collect_capture_frames(
            [{'file': 'f0.npz', 'time': 1.0}], fdir / 'manifest.json', {'case': cspec}, cspec, np.eye(3), world, solid, np.zeros((64, 3)), np.zeros((4, 4, 4), bool), lambda _n: None
        )

    np.savez_compressed(fr_p, velocity=np.ones((3, 4, 4, 4), dtype=np.float32), pressure=np.zeros((4, 4, 4), dtype=np.float32), density=np.ones((4, 4, 4), dtype=np.float32), metadata=np.array(json.dumps({'case': cspec, 'time': 1.0, 'quality': meta['quality']})))
    dig_iter = iter(['before', 'after'])
    monkeypatch.setattr(bs, 'digest', lambda _p: next(dig_iter))
    with pytest.raises(ValueError, match='Parent frame changed during capture'):
        bs._collect_capture_frames(
            [{'file': 'f0.npz', 'time': 1.0}], fdir / 'manifest.json', {'case': cspec}, cspec, np.eye(3), world, solid, np.zeros((64, 3)), np.zeros((4, 4, 4), bool), lambda _n: None
        )

    monkeypatch.undo()
    monkeypatch.setitem(sys.modules, 'hawa.plugin', types.SimpleNamespace(check_case=lambda _s: None))
    bad_m = fdir / 'bad_m.json'
    bad_m.write_text(json.dumps({'case': cspec, 'frames': [{'file': 'f0.npz', 'time': 1.0}], 'complete': False}))
    with pytest.raises(ValueError, match='Parent recording must be complete'):
        bs.capture(bad_m, cspec, tmp_path / 'c1.npz')
    good_m = fdir / 'good_m.json'
    good_m.write_text(json.dumps({'case': cspec, 'frames': [{'file': 'f0.npz', 'time': 1.0}, {'file': 'f0.npz', 'time': 2.0}], 'complete': True}))
    with pytest.raises(ValueError, match='Invalid capture time window'):
        bs.capture(good_m, cspec, tmp_path / 'c2.npz', start_time=-1.0)

    monkeypatch.setattr(bs, 'check_capture_budget', lambda *a: None)
    big_spec = dict(cspec, shape=[200, 200, 200])
    with pytest.raises(ValueError, match='128 MiB array budget'):
        bs.capture(good_m, big_spec, tmp_path / 'c3.npz')

    monkeypatch.undo()
    monkeypatch.setitem(sys.modules, 'hawa.plugin', types.SimpleNamespace(check_case=lambda _s: None))
    monkeypatch.setattr(bs, '_collect_capture_frames', lambda *a: {'times': [1.0, 2.0], 'hashes': ['a', 'b'], 'qualities': [meta['quality'], meta['quality']], 'sampling': {}, 'initial_report': {}, 'stress_sources': [], 'initial_wall': None, 'velocities': arrs['velocity'], 'pressures': arrs['pressure'], 'initial_velocity': arrs['initial_velocity'], 'initial_pressure': arrs['initial_pressure'], 'strains': arrs['strain_rate'], 'initial_strain': arrs['initial_strain_rate']})
    d_seq = iter(['h1', 'h2'])
    monkeypatch.setattr(bs, 'digest', lambda _p: next(d_seq))
    with pytest.raises(ValueError, match='Parent recording changed during capture'):
        bs.capture(good_m, cspec, tmp_path / 'c4.npz')

    monkeypatch.undo()
    np.savez_compressed(npz_p, **arrs, metadata=np.array(json.dumps(meta)))
    sha = bd.digest(npz_p)
    flow_bad_idx = types.SimpleNamespace(
        spec=dict(cspec, boundary_field={'path': str(npz_p), 'sha256': sha}),
        resolution=(4, 4, 4),
    )
    with pytest.raises(ValueError, match='Missing mapped exterior link samples'):
        bs.BoundarySeries(flow_bad_idx, np.array([999]))


def test_cases_optimization_motion_moving_boundaries():
    from hawa import cases, motion, moving_boundaries as mb, optimization

    ctx = lt.Context('cpu', torch.float32, use_native=False)
    orig = dict(cases.CASES)
    try:
        cases.CASES['__bad_col__'] = ('tgv2d', 'badcol')
        with pytest.raises(ValueError, match='Unknown collision type'):
            cases.make_case('__bad_col__', ctx, 8)
    finally:
        cases.CASES.clear()
        cases.CASES.update(orig)

    with pytest.raises(ValueError, match='cycle-based motion evaluation'):
        optimization.evaluate(types.SimpleNamespace(solver=types.SimpleNamespace(moving=True)), 10, 5, 1.0)

    assert motion.geometry_type(123) is None
    rot_body = {
        'id': 'b1',
        'geometry': {'type': 'sphere', 'center': [0.5, 0.5, 0.5], 'radius': 0.2},
        'pivot': [0.5, 0.5, 0.5],
        'motion': {'type': 'oscillation', 'mode': 'rotation', 'amplitude': 0.1, 'frequency': 1.0, 'axis': [0.0, 0.0, 1.0]},
    }
    rot_pose = motion.pose(rot_body, 0.1)
    assert np.linalg.norm(rot_pose['omega']) > 0.0

    with pytest.raises(ValueError, match='requires moving bodies'):
        motion.evaluate_motion(types.SimpleNamespace(solver=types.SimpleNamespace()), {}, lambda _n: None)

    mb_spec_base = {
        'dx': 1.0,
        'speed': 1.0,
        'mach': 0.05,
        'moving_bodies': [dict(rot_body, motion={'type': 'oscillation', 'mode': 'translation', 'amplitude': 0.1, 'frequency': 1.0, 'ramp': 10.0})],
    }
    fake_mov = types.SimpleNamespace(bodies=mb_spec_base['moving_bodies'], history=[], dt=0.01)
    fake_ses = types.SimpleNamespace(
        spec=mb_spec_base,
        flow=types.SimpleNamespace(i=0, units=types.SimpleNamespace(convert_time_to_pu=lambda n: float(n) * 0.1)),
        solver=types.SimpleNamespace(moving=fake_mov),
    )

    def _adv(n):
        fake_ses.flow.i += n

    fake_ses.advance = _adv
    with pytest.raises(ValueError, match='Startup ramp'):
        motion.evaluate_motion(fake_ses, {'settle_cycles': 1, 'cycles': 1, 'period': 1.0}, lambda _n: None)

    fake_ses.spec['moving_bodies'] = [dict(rot_body, motion={'type': 'oscillation', 'mode': 'translation', 'amplitude': 0.1, 'frequency': 1.0, 'ramp': 0.0})]
    fake_mov.bodies = fake_ses.spec['moving_bodies']
    fake_mov.dt = 0.001
    with pytest.raises(ValueError, match='10000 steps'):
        motion.evaluate_motion(fake_ses, {'settle_cycles': 1, 'cycles': 11, 'period': 1.0}, lambda _n: None)

    fake_mov.dt = 0.01
    fake_ses.pause = lambda: None
    fake_ses.flow.i = 0
    with pytest.raises(ValueError, match='at least ten samples'):
        motion.evaluate_motion(fake_ses, {'settle_cycles': 0, 'cycles': 1, 'period': 1.0}, lambda _n: None)

    sample_row = {'time': 0.5, 'loads': [{'id': 'b1', 'force': [1.0, 0.0, 0.0], 'power': 0.25, 'torque': [0.0, 0.0, 0.0]}]}
    fake_mov.history = [dict(sample_row, time=0.04 * (i + 1)) for i in range(25)]
    fake_ses.flow.i = 0
    with pytest.raises(ValueError, match='Unknown evaluation body ID'):
        motion.evaluate_motion(fake_ses, {'settle_cycles': 0, 'cycles': 1, 'period': 1.0, 'body_id': 'missing'}, lambda _n: None)
    fake_ses.flow.i = 0
    power_out = motion.evaluate_motion(fake_ses, {'settle_cycles': 0, 'cycles': 1, 'period': 1.0, 'metric': 'power'}, lambda _n: None)
    assert power_out['fitness'] == pytest.approx(0.25)

    m_obj = object.__new__(mb.MovingBoundaries)
    m_obj.tensor = lambda v: torch.tensor(v, dtype=torch.float32)
    m_obj.points = torch.zeros((2, 3), dtype=torch.float32)
    m_obj.dx = 1.0
    with pytest.raises(ValueError, match='Unsupported geometry type'):
        m_obj.distance({'geometry': {'type': 'cone'}, 'pivot': [0.0, 0.0, 0.0]}, {'pivot': [0.0, 0.0, 0.0], 'rotation': np.eye(3).tolist()})

    st = lt.D3Q19()
    flow_m = types.SimpleNamespace(
        torch_stencil=types.SimpleNamespace(e=torch.tensor(st.e, dtype=torch.float32)),
        f=torch.ones((19, 3, 3, 3), dtype=torch.float32),
        rho=lambda: torch.ones((1, 3, 3, 3), dtype=torch.float32),
        equilibrium=lambda *_a: torch.ones((19, 3, 3, 3), dtype=torch.float32),
        solid=torch.zeros((3, 3, 3), dtype=torch.bool),
    )
    m_obj.flow = flow_m
    m_obj.masks = [torch.zeros((3, 3, 3), dtype=torch.bool)]
    m_obj.poses = [{'velocity': [0.0, 0.0, 0.0], 'omega': [0.0, 0.0, 0.0], 'pivot': [0.0, 0.0, 0.0]}]
    m_obj.bodies = [{'id': 'b1', 'geometry': {'type': 'sphere', 'center': [100.0, 0.0, 0.0], 'radius': 0.1}, 'pivot': [0.0, 0.0, 0.0], 'motion': {'mode': 'translation', 'amplitude': 0.0, 'frequency': 1.0}}]
    m_obj.points = torch.zeros((3, 3, 3, 3), dtype=torch.float32)
    m_obj.dt = 0.01
    m_obj.transition_mass = 0.0
    m_obj.impulses = [torch.zeros(3)]
    m_obj.impulse_torques = [torch.zeros(3)]
    old_mask = torch.zeros((3, 3, 3), dtype=torch.bool)
    old_mask[1, 1, 1] = True
    with pytest.raises(ValueError, match='No fluid neighbour'):
        m_obj._refill_and_impulse(old_mask, torch.ones((3, 3, 3), dtype=torch.bool) ^ old_mask)
    m_obj.static = torch.zeros((3, 3, 3), dtype=torch.bool)
    m_obj.distance = lambda _b, _s: torch.ones((3, 3, 3), dtype=torch.float32) * 5.0
    with pytest.raises(ValueError, match='left the domain'):
        m_obj.update(0.0, refill=False)

    flow_m.i = 0
    flow_m.context = types.SimpleNamespace(device=torch.device('cpu'))
    m_obj.update = lambda _t: None
    m_obj.sim = types.SimpleNamespace(_collide=lambda: None)
    m_obj.masks = [torch.zeros((3, 3, 3), dtype=torch.bool)]
    m_obj.distances = [torch.zeros((3, 3, 3), dtype=torch.float32)]
    m_obj._step_body = lambda *_a: (torch.zeros(3), torch.zeros(3), torch.tensor(True), [])
    with pytest.raises(ValueError, match='unresolved narrow gap'):
        m_obj.step()


def test_fields_field_collection_and_recording_guards(tmp_path, monkeypatch):
    from hawa import field_collection as fc, fields, recording

    base_arr = {'velocity': np.zeros((3, 4, 4, 4)), 'pressure': np.zeros((4, 4, 4)), 'density': np.ones((4, 4, 4))}
    meta_c = {'case': {'shape': [4, 4, 4], 'dx': 1.0}}
    with pytest.raises(ValueError, match='2D or 3D lattice'):
        fields.validate({'velocity': np.zeros((2, 2, 2)), 'pressure': np.zeros((2, 2)), 'density': np.ones((2, 2))}, meta_c)
    with pytest.raises(ValueError, match='density must be positive'):
        fields.validate({**base_arr, 'density': np.zeros((4, 4, 4))}, meta_c)
    with pytest.raises(ValueError, match='256 MiB budget'):
        fields.validate({**base_arr, 'extra': np.empty(fields.MAX_BYTES + 8, dtype=np.uint8)}, meta_c)

    # FieldCollection.lattice with checkpoint=None and fields.march with checkpoint=None execute default lambdas.
    meta2d = {'case': {'shape': [3, 3], 'dx': 1.0}}
    arr2d = {'velocity': np.zeros((2, 3, 3)), 'pressure': np.zeros((3, 3)), 'density': np.ones((3, 3))}
    lat = fc.FieldCollection.lattice(arr2d, meta2d, 'speed', checkpoint=None)
    assert lat.rows[0]['flat'] is True and lat.checkpoint(0) is None
    x_grid = np.indices((4, 4, 4))[0].astype(float)
    m_out = fields.march([np.arange(4), np.arange(4), np.arange(4)], x_grid, 1.5, np.ones((3, 3, 3), bool), None, None, 1000, checkpoint=None)
    assert len(m_out['faces']) > 0

    # Contours: > 100 levels, non-finite level & invalid vertex triangle skip.
    pts2d = np.array([[float(i // 3), float(i % 3)] for i in range(9)])
    with pytest.raises(ValueError, match='100 contour levels'):
        fields.contours(pts2d, np.arange(9, dtype=float), np.ones(9, bool), [3, 3], list(range(101)))
    with pytest.raises(ValueError, match='Contour levels must be finite'):
        fields.contours(pts2d, np.arange(9, dtype=float), np.ones(9, bool), [3, 3], [np.nan])
    c_inv = fields.contours(pts2d, np.arange(9, dtype=float), np.zeros(9, bool), [3, 3], [2.5])
    assert c_inv == []

    # trace_seed exact termination at step N + left_flow at k3.
    p_end, reason_end = fields.trace_seed(np.array([0.0, 0.0, 0.0]), 1, 0.1, lambda _p: np.array([1.0, 0.0, 0.0]), lambda _n: None)
    assert reason_end == 'completed' and len(p_end) == 2
    calls = [0]

    def _k3_left(_p):
        calls[0] += 1
        return 'left_flow' if calls[0] == 3 else np.array([1.0, 0.0, 0.0])

    _, reason_k3 = fields.trace_seed(np.array([0.0, 0.0, 0.0]), 2, 0.1, _k3_left, lambda _n: None)
    assert reason_k3 == 'left_flow'
    assert fields.trace_seed(np.zeros(3), -1, 0.1, lambda _p: np.zeros(3), lambda _n: None) == ([], 'completed')

    monkeypatch.setattr(fields, 'capture', lambda s, m: {'captured': True, 'mean': m})
    assert fields.dispatch_field({'action': 'capture', 'mean': True}, session='ses') == {'captured': True, 'mean': True}
    key_m = fields.store(arr2d, meta2d)['frame']
    assert fields.dispatch_field({'action': 'sample', 'frame': key_m, 'points': [[0.5, 0.5]]})['valid'] == [True]
    with pytest.raises(ValueError, match='10000 samples'):
        fields.dispatch_field({'action': 'sample', 'frame': key_m, 'points': [[0.0, 0.0]] * 10001})

    ses_mov = types.SimpleNamespace(
        pause=lambda: None,
        fields=lambda _mean=False: base_arr,
        flow=types.SimpleNamespace(
            f=torch.ones((19, 3, 3, 3)),
            rho=lambda: torch.ones((1, 3, 3, 3)),
            u_pu=torch.zeros((3, 3, 3, 3)),
            p_pu=torch.zeros((1, 3, 3, 3)),
            rho_pu=torch.ones((1, 3, 3, 3)),
            solid=torch.zeros((3, 3, 3), dtype=torch.bool),
            i=1,
            units=types.SimpleNamespace(convert_time_to_pu=lambda i: float(i), convert_length_to_pu=lambda n: float(n)),
        ),
        solver=types.SimpleNamespace(moving=types.SimpleNamespace(metadata=lambda: {'bodies': []})),
        spec={'shape': [3, 3, 3], 'dx': 1.0},
        quality={'status': 'within-tested-envelope'},
        mean_u=None, mean_p=None, mean_rho=None, samples=0, relative_mass_change=0.0,
        lock=threading.RLock(),
    )
    monkeypatch.undo()
    cap = fields.capture(ses_mov, False)
    assert 'motion' in fields.get(cap['frame'])[1]

    # field_collection guards
    k3 = fields.store(base_arr, dict(meta_c, mean=False))['frame']
    k3_mean = fields.store(base_arr, dict(meta_c, mean=True))['frame']
    with pytest.raises(ValueError, match='3D frames'):
        fc.FieldCollection([key_m], 'speed')
    with pytest.raises(ValueError, match='mix mean and instantaneous'):
        fc.FieldCollection([k3, k3_mean], 'speed')
    col = fc.FieldCollection([k3], 'speed')
    with pytest.raises(ValueError, match='Stride must be 1..16'):
        col.isosurface(0.0, 99)

    vmap = {(0.0, 0.0, 0.0): 0, (1.0, 0.0, 0.0): 1, (1.0, 1.0, 0.0): 2}
    classes = {'fluid': [(0, 1, 2)], 'solid': [], 'invalid': [], 'no_data': []}
    sample_fn = lambda pts: (np.array([0.0, 1.0, 1.0][:len(pts)]), np.ones(len(pts), bool), None, np.zeros(len(pts), int))
    with pytest.raises(ValueError, match='100000 segments'):
        fc._plane_finish(vmap, classes, [0.5] * 100001, sample_fn, np.zeros(3), np.eye(3), 1.0, col.rows)

    fake_rec_ses = types.SimpleNamespace(
        spec={'shape': [4, 4, 4], 'dx': 1.0},
        fields=lambda: base_arr,
        flow=types.SimpleNamespace(
            i=0,
            f=torch.ones((19, 4, 4, 4)),
            rho=lambda: torch.ones((1, 4, 4, 4)),
            u_pu=torch.zeros((3, 4, 4, 4)),
            p_pu=torch.zeros((1, 4, 4, 4)),
            rho_pu=torch.ones((1, 4, 4, 4)),
            solid=torch.zeros((4, 4, 4), dtype=torch.bool),
            units=types.SimpleNamespace(convert_time_to_pu=lambda n: float(n), convert_length_to_pu=lambda n: float(n)),
        ),
        solver=types.SimpleNamespace(),
        quality={},
    )
    with pytest.raises(ValueError, match='2 GiB uncompressed budget'):
        recording._save_frame(fake_rec_ses, tmp_path, {'shape': [4, 4, 4]}, 0, 2 * 1024 ** 3, lambda _n: None)
    with pytest.raises(ValueError, match='Recording steps must be 1..100000'):
        recording.record(fake_rec_ses, 0, 1, tmp_path / 'r1', lambda _n: None)
    with pytest.raises(ValueError, match='Frame interval must be positive'):
        recording.record(fake_rec_ses, 10, 0, tmp_path / 'r2', lambda _n: None)
    with pytest.raises(ValueError, match='1000 frame budget'):
        recording.record(fake_rec_ses, 2000, 1, tmp_path / 'r3', lambda _n: None)
    with pytest.raises(ValueError, match='16 MiB'):
        recording.read_manifest(_sparse_file(tmp_path / 'big_m.json', 16 * 1024 ** 2 + 1))
    m_small = tmp_path / 'm_small.json'
    m_small.write_text(json.dumps({'case': {'dx': 1.0}, 'frames': [{'file': 'a.npz', 'time': 1.0}]}))
    with pytest.raises(ValueError, match='Frame index outside recording'):
        recording.load_frame(m_small, 5)


def test_remaining_modules_line_coverage(tmp_path, monkeypatch):
    from hawa import (
        flow_statistics as fs,
        native_data as nd,
        neutral,
        neutral_external as ne,
        openfoam as of,
        plugin,
        refinement as ref,
        roughness,
        stationary_loads as sl,
        sweep_executor as se,
        walls,
    )

    # flow_statistics guards
    with pytest.raises(ValueError, match='four finite increasing samples'):
        fs.summarize([0.0, 2.0, 1.0, 3.0], np.zeros((4, 1, 3)), np.zeros((4, 1)))
    m_inc = tmp_path / 'fs_m.json'
    fs_frames = []
    case_fs = {'shape': [4, 4, 4], 'dx': 1.0}
    for idx in range(4):
        f_fs = tmp_path / f'fs_f{idx}.npz'
        np.savez_compressed(f_fs, velocity=np.zeros((3, 4, 4, 4)), pressure=np.zeros((4, 4, 4)), density=np.ones((4, 4, 4)), metadata=np.array(json.dumps({'case': case_fs, 'time': float(idx + 1) if idx > 0 else 9.0, 'quality': {'finite': True, 'positive_density': True}})))
        fs_frames.append({'file': f'fs_f{idx}.npz', 'time': float(idx + 1)})
    m_inc.write_text(json.dumps({'case': case_fs, 'frames': fs_frames, 'complete': False}))
    with pytest.raises(ValueError, match='completed recording'):
        fs.analyze(m_inc, [[1.0, 1.0, 1.0]])
    m_inc.write_text(json.dumps({'case': case_fs, 'frames': fs_frames, 'complete': True}))
    with pytest.raises(ValueError, match='1..200 finite lattice-coordinate probes'):
        fs.analyze(m_inc, [[1.0, 1.0]])
    with pytest.raises(ValueError, match='Invalid statistics time window'):
        fs.analyze(m_inc, [[1.0, 1.0, 1.0]], start_time=-1.0)
    with pytest.raises(ValueError, match='frame provenance mismatch'):
        fs.analyze(m_inc, [[1.0, 1.0, 1.0]])
    np.savez_compressed(tmp_path / 'fs_f0.npz', velocity=np.zeros((3, 4, 4, 4)), pressure=np.zeros((4, 4, 4)), density=np.ones((4, 4, 4)), metadata=np.array(json.dumps({'case': case_fs, 'time': 1.0, 'quality': {'finite': True, 'positive_density': True}})))
    seq = iter(['s1', 's2', 's3'])
    monkeypatch.setattr(fs, 'digest', lambda _p: next(seq, 's4'))
    with pytest.raises(ValueError, match='Recording frame changed during statistics|Recording changed during statistics'):
        fs.analyze(m_inc, [[1.0, 1.0, 1.0]])
    seq2 = iter(['root1', 'f0', 'f0', 'f1', 'f1', 'f2', 'f2', 'f3', 'f3', 'root2'])
    monkeypatch.setattr(fs, 'digest', lambda _p: next(seq2))
    with pytest.raises(ValueError, match='Recording changed during statistics'):
        fs.analyze(m_inc, [[1.0, 1.0, 1.0]])

    # native_data guards
    with pytest.raises(ValueError, match='Native data context requires'):
        nd._validate_context('bad')
    with pytest.raises(ValueError, match='stationary native 3D cases'):
        nd.validate_case('bad')
    base_nd = {'shape': [4, 4, 4], 'dx': 1.0, 'speed': 1.0, 'viscosity': 0.05, 'density': 1.2}
    meta_nd = {
        'schema': nd.SCHEMA,
        'artifact_id': 'art-1',
        'case': base_nd,
        'case_hash': plugin.case_key(base_nd),
        'iteration': 0,
        'local_time': 0.0,
        'time_origin': 1.0,
        'absolute_time': 1.0,
        'source_state': 'paused',
        'source_session': 'ses-1',
        'quality': {
            'policy': 'hawa-low-mach-v1',
            'status': 'within-tested-envelope',
            'time_seconds': 0.0,
            'iteration': 0,
            'peak_sampled_lattice_mach': 0.05,
        },
        'native_settings': {'save_means': True},
        'attribution': {},
        'population_storage': 'f',
        'hawa_version': '0.5.0',
        'samples': 0,
        'initial_mass': 64.0,
    }
    pops = np.ones((19, 4, 4, 4), dtype=np.float32) / 19.0
    means_ok = {}
    with pytest.raises(ValueError, match='time does not match'):
        nd.validate_payload(pops, meta_nd, means_ok)
    with pytest.raises(ValueError, match='Invalid native data quality history'):
        nd.validate_payload(pops, dict(meta_nd, time_origin=0.0, absolute_time=0.0, quality='bad'), means_ok)
    with pytest.raises(ValueError, match='Invalid native data quality history'):
        nd.validate_payload(pops, dict(meta_nd, time_origin=0.0, absolute_time=0.0, quality=dict(meta_nd['quality'], time_seconds='bad')), means_ok)

    # neutral & neutral_external guards
    with pytest.raises(ValueError, match='Unknown neutral mode'):
        neutral.validate({'collision': neutral.MODEL, 'neutral_precursor': {'schema': 1, 'experimental': True, 'mode': 'bogus'}})
    with pytest.raises(ValueError, match='requires BoundarySeries v2'):
        neutral.validate({'collision': neutral.MODEL, 'neutral_precursor': {'schema': 1, 'experimental': True, 'mode': 'external'}, 'boundary_field': {'schema': 'v1'}})
    with pytest.raises(ValueError, match='Unknown neutral parameters'):
        neutral.validate({'collision': neutral.MODEL, 'neutral_precursor': {'schema': 1, 'experimental': True, 'mode': 'precursor', 'extra_bad': 1}})
    with pytest.raises(ValueError, match='Invalid Cs'):
        neutral.ShiftedRegularizedSGS(1, cs=0.9)

    cs_ok = [{'type': 'open'}, {'type': 'open'}, {'type': 'open'}, {'type': 'open'}, {'type': 'wall', 'profile': 'log'}, {'type': 'slip'}]
    nspec = {'shape': [4, 4, 4], 'dx': 1.0, 'speed': 1.0, 'mach': 0.05, 'boundary_method': ne.METHOD, 'neutral_precursor': {'mode': 'external', 'roughness_length_m': 0.01, 'wall_sample_index': 1}, 'solid_halo': [-1]}
    with pytest.raises(ValueError, match='Invalid solid halo indices'):
        ne._validate_external_halo(nspec, cs_ok, np.array([4, 4, 4]))
    nspec_mismatch = dict(nspec, solid=[0], solid_halo=[])
    with pytest.raises(ValueError, match='Halo interior does not match'):
        ne._validate_external_halo(nspec_mismatch, cs_ok, np.array([4, 4, 4]))
    sol_bldg = int(np.ravel_multi_index((1, 1, 1), (4, 4, 4)))
    nspec_bldg = dict(nspec, solid=[sol_bldg], solid_halo=[int(np.ravel_multi_index((2, 2, 2), (6, 6, 6)))])
    with pytest.raises(ValueError, match='sample lies inside a building'):
        ne._validate_external_halo(nspec_bldg, cs_ok, np.array([4, 4, 4]))
    cs_per = [{'type': 'periodic'}, {'type': 'periodic'}, {'type': 'open'}, {'type': 'open'}, {'type': 'wall', 'profile': 'log'}, {'type': 'slip'}]
    nspec_seam = dict(nspec, solid=[0], solid_halo=[int(np.ravel_multi_index((1, 1, 1), (6, 6, 6)))])
    with pytest.raises(ValueError, match='clear periodic seams'):
        ne._validate_external_halo(nspec_seam, cs_per, np.array([4, 4, 4]))

    with pytest.raises(ValueError, match='requires ' + ne.METHOD):
        ne._validate_external_spec({'shape': [4, 4, 4], 'dx': 1.0, 'boundary_method': 'wrong'})

    # openfoam guards
    with pytest.raises(ValueError, match='3-integer shape'):
        of.bundle_from_hawa_spec('id', 'd', {'shape': [4, 4], 'dx': 1.0, 'boundary_set': {'schema': 1}}, [], [], {'vertices_m': [], 'triangles': []})
    with pytest.raises(ValueError, match='missing cell count'):
        of.parse_check_mesh('cells: 8\n', (0, 0, 0), (1, 1, 1))
    with pytest.raises(ValueError, match='Malformed OpenFOAM vector'):
        of.parse_probes_vector('badtime (1 2 3)\n', 1)
    with pytest.raises(ValueError, match='non-finite vector'):
        of.parse_probes_vector('0.5 (1 bad 3)\n', 1)
    with pytest.raises(ValueError, match='non-finite vector'):
        of.parse_probes_vector('0.5 (1 nan 3)\n', 1)
    with pytest.raises(ValueError, match='non-finite bounds'):
        of._interp_grid_point(np.zeros((2, 2, 2)), np.zeros((2, 2)), [np.array([0.0, np.nan]), np.array([0.0, 1.0])], None, 2, [0.5, 0.5])
    with pytest.raises(ValueError, match='dimensions must match'):
        of.sample_regular_grid(np.zeros((1, 2)), np.zeros((2,)), [np.array([0.0, 1.0])], [])
    with pytest.raises(ValueError, match='dimensions must match'):
        of.sample_regular_grid(np.zeros((2, 2, 2)), np.zeros((2, 2)), [np.array([0.0, 1.0])], [])
    monkeypatch.setattr(of, 'validate_bundle', lambda _b: None)
    with pytest.raises(ValueError, match='tolerances must be finite'):
        of.compare_probe_results({}, {}, {}, velocity_tol=0.1, pressure_tol=-1.0)
    monkeypatch.undo()

    # plugin guards
    with pytest.raises(ValueError, match='cannot be combined'):
        plugin._check_example_case({'example': 'tgv2d-bgk', 'neutral_precursor': {}})
    with pytest.raises(ValueError, match='physical 3D case'):
        plugin._check_example_case({'example': 'tgv2d-bgk', 'moving_bodies': [{}]})
    with pytest.raises(ValueError, match='Moving fields require instantaneous snapshots'):
        plugin.Session.fields(types.SimpleNamespace(solver=types.SimpleNamespace(moving=True)), mean=True)
    with pytest.raises(FileNotFoundError, match='Checkpoint file not found'):
        plugin._dispatch_load(types.SimpleNamespace(pause=lambda: None), {'path': str(tmp_path / 'nope.npz')})
    with pytest.raises(ValueError, match='Unknown query operation'):
        plugin._dispatch_query_op('bogus_q', {})
    with pytest.raises(ValueError, match='Unknown stateless operation'):
        plugin._dispatch_stateless('bogus_s', {})

    # refinement, roughness, stationary_loads, sweep_executor, walls
    st3 = lt.D3Q19()
    st2 = lt.D2Q9()
    mk = lambda st_obj, col_name, tau=0.8, sol=False, res=(10, 10, 10): types.SimpleNamespace(
        flow=types.SimpleNamespace(
            stencil=st_obj, resolution=res,
            context=types.SimpleNamespace(device=torch.device('cpu'), convert_to_tensor=lambda a: torch.tensor(a, dtype=torch.float32)),
            solid=torch.ones(res, dtype=torch.bool) if sol else torch.zeros(res, dtype=torch.bool),
        ),
        collision=type(col_name, (), {'tau': tau})(),
    )
    fine_k = lambda tau=1.1, sol=False: mk(st3, 'BGKCollision', tau=tau, sol=sol, res=(9, 9, 9))
    with pytest.raises(ValueError, match='Matching stencils required'):
        ref.RefinedStepper(mk(st3, 'BGKCollision'), mk(st2, 'BGKCollision', res=(9, 9, 9)), [2, 2, 2], [6, 6, 6])
    with pytest.raises(ValueError, match='BGK only'):
        ref.RefinedStepper(mk(st3, 'TRTCollision'), fine_k(), [2, 2, 2], [6, 6, 6])
    with pytest.raises(ValueError, match='2\\*tau_coarse - 0.5'):
        ref.RefinedStepper(mk(st3, 'BGKCollision', tau=0.8), fine_k(tau=2.0), [2, 2, 2], [6, 6, 6])
    with pytest.raises(ValueError, match='stay in fluid'):
        ref.RefinedStepper(mk(st3, 'BGKCollision', tau=0.8), fine_k(tau=1.1, sol=True), [2, 2, 2], [6, 6, 6])

    with pytest.raises(ValueError, match='schema 1 on Z-'):
        roughness.grid({'shape': [4, 4, 4], 'dx': 1.0, 'neutral_precursor': {'roughness_length_m': 0.01}, 'wall_roughness': {'schema': 9}})
    with pytest.raises(ValueError, match='0 < z0 < dx/2'):
        roughness.grid({'shape': [4, 4, 4], 'dx': 1.0, 'neutral_precursor': {'roughness_length_m': 0.01}, 'wall_roughness': {'schema': 1, 'face': 'z-', 'length_m': [0.9] * 16}})
    with pytest.raises(ValueError, match='requires Neutral Flow'):
        roughness.apply({'shape': [4, 4, 4], 'dx': 1.0}, [])
    monkeypatch.setattr(plugin, 'check_case', lambda _s: None)
    with pytest.raises(ValueError, match='1..100 roughness regions'):
        roughness.apply({'shape': [4, 4, 4], 'dx': 1.0, 'neutral_precursor': {'roughness_length_m': 0.01}}, [])
    with pytest.raises(ValueError, match='finite lattice XY'):
        roughness.apply({'shape': [4, 4, 4], 'dx': 1.0, 'neutral_precursor': {'roughness_length_m': 0.01}}, [{'points': [[0.0, 0.0]], 'length_m': 0.01}])
    monkeypatch.undo()

    with pytest.raises(ValueError, match='fluid padding'):
        sl._validate_body_ownership([4, 4, 4], [int(np.ravel_multi_index((1, 1, 1), (4, 4, 4)))], ['wall', 'open', 'open', 'open', 'open', 'open'], {'b1': [int(np.ravel_multi_index((1, 1, 1), (4, 4, 4)))]})
    with pytest.raises(ValueError, match='legacy X inlet/outlet'):
        sl.validate_case({'shape': [4, 4, 4], 'collision': 'bgk', 'dx': 1.0, 'speed': 1.0, 'viscosity': 0.05, 'density': 1.2, 'boundaries': ['open', 'outlet', 'wall', 'wall', 'wall', 'wall']}, {'b1': [0]})

    with pytest.raises(ValueError, match='vertices_m and triangles'):
        se._geometry_hash('bad')
    with pytest.raises(ValueError, match='bounded nonempty triangle mesh'):
        se._geometry_hash({'vertices_m': 'bad', 'triangles': []})
    req_w = types.SimpleNamespace(window=types.SimpleNamespace(start_s=0.0, end_s=1.0, minimum_samples=2))
    with pytest.raises(ValueError, match='timestep must be finite and positive'):
        se._prepare_window({'steps': 10, 'probes': []}, req_w, {'dx': 1.0, 'speed': 0.0})
    req_inf = types.SimpleNamespace(window=types.SimpleNamespace(start_s=1e308, end_s=1e308, minimum_samples=2))
    with pytest.raises(ValueError, match='exact source steps'):
        se._prepare_window({'steps': 10, 'probes': []}, req_inf, {'dx': 1e-10, 'speed': 1.0, 'mach': 0.05})
    assert se._budget({}) is None

    flow_w = types.SimpleNamespace(
        stencil=st3,
        resolution=(4, 4, 4),
        spec={'boundaries': ['wall'] * 6},
        solid=torch.zeros((4, 4, 4), dtype=torch.bool),
    )
    with pytest.raises(ValueError, match='fluid flat index, fraction'):
        walls._validate_wall_links(flow_w, [1, 2, 3])
    idx_w = int(np.ravel_multi_index((2, 2, 2), (4, 4, 4)))
    with pytest.raises(ValueError, match='Duplicate wall links'):
        walls._validate_wall_links(flow_w, [[1, idx_w, 0.5], [1, idx_w, 0.5]])
    with pytest.raises(ValueError, match='fluid into solid'):
        walls._validate_wall_links(flow_w, [[1, idx_w, 0.5]])


def test_neutral_external_plugin_and_contours_budgets(tmp_path, monkeypatch):
    from hawa import field_collection as fc, fields, neutral_external as ne, plugin

    def mk_bset(conds):
        names = ('x-', 'x+', 'y-', 'y+', 'z-', 'z+')
        return {'schema': 1, 'patches': [{'id': f, 'face': f, 'condition': c} for f, c in zip(names, conds)]}

    base_ne = {
        'shape': [4, 4, 4], 'dx': 1.0, 'speed': 1.0, 'mach': 0.05,
        'boundary_method': ne.METHOD,
        'neutral_precursor': {'mode': 'external', 'roughness_length_m': 0.01},
    }
    horiz_bad = [{'type': 'slip'}, {'type': 'open'}, {'type': 'open'}, {'type': 'open'}, {'type': 'wall'}, {'type': 'slip'}]
    with pytest.raises(ValueError, match='Horizontal faces require'):
        ne._validate_external_spec(dict(base_ne, boundary_set=mk_bset(horiz_bad)))
    per_bad = [{'type': 'periodic'}, {'type': 'open'}, {'type': 'open'}, {'type': 'open'}, {'type': 'wall'}, {'type': 'slip'}]
    with pytest.raises(ValueError, match='Periodic faces must be paired'):
        ne._validate_external_spec(dict(base_ne, boundary_set=mk_bset(per_bad)))
    no_open = [{'type': 'velocity', 'velocity': [0.5, 0.0, 0.0]}] * 4 + [{'type': 'wall'}, {'type': 'slip'}]
    with pytest.raises(ValueError, match='open pressure reference'):
        ne._validate_external_spec(dict(base_ne, boundary_set=mk_bset(no_open)))
    mapped_partial = [{'type': 'velocity', 'profile': 'mapped'}, {'type': 'open'}, {'type': 'open'}, {'type': 'open'}, {'type': 'wall'}, {'type': 'slip'}]
    with pytest.raises(ValueError, match='face/geometry contract'):
        ne._validate_external_spec(dict(base_ne, boundary_set=mk_bset(mapped_partial), boundary_field={'schema': 'hawa-boundary-series-2', 'faces': ['x-', 'x+'], 'geometry_sha256': 'x'}))
    from hawa import boundary_series as bs
    m_spec = dict(base_ne, boundary_set=mk_bset(mapped_partial))
    with pytest.raises(ValueError, match='every active exterior face'):
        ne._validate_external_spec(dict(m_spec, boundary_field={'schema': 'hawa-boundary-series-2', 'faces': bs.active_faces(m_spec), 'geometry_sha256': bs.geometry_key(m_spec)}))

    # plugin checkpoint/reset/load optional extension lines
    st3 = lt.D3Q19()
    spec_p = {'shape': [4, 4, 4], 'dx': 1.0, 'speed': 1.0, 'mach': 0.05, 'viscosity': 0.05, 'density': 1.2}
    ses_p = types.SimpleNamespace(
        spec=spec_p,
        initial_f=torch.zeros((19, 4, 4, 4)),
        initial_wall_velocity=None,
        initial_mass=64.0,
        lock=threading.RLock(),
        pause=lambda: None,
        status=lambda: {'state': 'ready'},
        flow=types.SimpleNamespace(
            stencil=st3, resolution=(4, 4, 4), f=torch.ones((19, 4, 4, 4)), i=0,
            context=types.SimpleNamespace(convert_to_tensor=lambda a: torch.tensor(a, dtype=torch.float32)),
        ),
        solver=types.SimpleNamespace(
            general_boundary=types.SimpleNamespace(reset=lambda: None),
            external_links=types.SimpleNamespace(reset=lambda: None),
        ),
    )
    import hawa.quality as _q
    monkeypatch.setattr(_q, 'assess', lambda _s: {'status': 'within-tested-envelope'})
    assert plugin._dispatch_reset(ses_p)['state'] == 'ready'

    pops = np.ones((19, 4, 4, 4), dtype=np.float32) / 19.0
    chk_p = tmp_path / 'chk.npz'
    np.savez_compressed(chk_p, populations=pops, iteration=np.array(0), spec=np.array(plugin.canonical(spec_p)), population_storage=np.array('g=f-w'))
    with np.load(chk_p, allow_pickle=False) as d, pytest.raises(ValueError, match='population storage'):
        plugin._validate_load_checkpoint(ses_p, d)
    np.savez_compressed(chk_p, populations=pops, iteration=np.array(0), spec=np.array(plugin.canonical(spec_p)), quality=np.array(json.dumps({'policy': 'hawa-low-mach-v1', 'status': 'bad', 'peak_sampled_lattice_mach': 0.05})))
    with np.load(chk_p, allow_pickle=False) as d, pytest.raises(ValueError, match='quality history is invalid'):
        plugin._validate_load_checkpoint(ses_p, d)
    np.savez_compressed(chk_p, populations=pops, iteration=np.array(0), spec=np.array(plugin.canonical(spec_p)), quality=np.array(json.dumps({'policy': 'hawa-low-mach-v1', 'status': 'warning', 'peak_sampled_lattice_mach': True})))
    with np.load(chk_p, allow_pickle=False) as d, pytest.raises(ValueError, match='quality history is invalid'):
        plugin._validate_load_checkpoint(ses_p, d)

    np.savez_compressed(chk_p, populations=pops, iteration=np.array(0), spec=np.array(plugin.canonical(spec_p)), quality=np.array(json.dumps({'policy': 'hawa-low-mach-v1', 'status': 'within-tested-envelope', 'peak_sampled_lattice_mach': 0.05, 'iteration': 0, 'time_seconds': 0.0, 'finite': True, 'positive_density': True})))
    assert plugin._dispatch_load(ses_p, {'path': str(chk_p)})['state'] == 'ready'

    # fields.contours max segments (100000) & field_collection plane emit vertex limit (> 100000)
    big_pts = np.zeros((100 * 100, 3))
    big_vals = np.tile([0.0, 1.0], 5000)
    big_val = np.ones(10000, bool)
    with pytest.raises(ValueError, match='100000 segment budget'):
        fields.contours(big_pts, big_vals, big_val, [100, 100], [0.5, 0.25, 0.75, 0.1, 0.9, 0.2])

    # Trigger emit > 100000 vertices cleanly using a 200x200x... Wait: >100000 vertices in fc.FieldCollection.plane:
    # A 100x100 plane with 2 triangles per quad has 2*99*99 = 19,602 triangles, giving >39,000 unique grid vertices if clipped cleanly across 3 domains,
    # or monkeypatch _plane_partition/_plane_clip_row to emit unique vertices quickly without allocating huge grids.
    k_3d = fields.store(
        {'velocity': np.zeros((3, 3, 3, 3)), 'pressure': np.zeros((3, 3, 3)), 'density': np.ones((3, 3, 3))},
        {'case': {'shape': [3, 3, 3], 'dx': 1.0}, 'mean': False},
    )['frame']
    col_big = fc.FieldCollection([k_3d], 'speed')
    counter = [0]

    def fake_poly(_p, _o, _b, _dx, _r):
        counter[0] += 1
        base = float(counter[0])
        return [[base, 0.0, 0.0], [base + 0.1, 0.0, 0.0], [base, 0.1, 0.0]], []

    monkeypatch.setattr(fc, '_plane_partition', fake_poly)
    monkeypatch.setattr(
        fc,
        '_plane_clip_row',
        lambda frag, *_a: [
            ([[frag[0][0] + k * 0.01, 0.0, 0.0], [frag[0][0] + k * 0.01 + 0.005, 0.0, 0.0], [frag[0][0] + k * 0.01, 0.005, 0.0]], 'fluid')
            for k in range(6)
        ],
    )
    pts_plane = np.zeros((100 * 100, 3))
    with pytest.raises(ValueError, match='100000 vertices'):
        col_big.plane(pts_plane, [100, 100], [])

