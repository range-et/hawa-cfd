"""Tests for headless STL/OBJ mesh import, mesh-to-tensor export, and hawa-case CLI (#143)."""
from __future__ import annotations

import json
import runpy
import struct
import sys
from pathlib import Path

import numpy as np
import pytest

from hawa import case_cli, mesh_io
from hawa.mesh_io import _dedup_triangles, load_mesh, load_obj, load_stl, mesh_to_tensors
from hawa.mesh_voxel import voxelize_mesh


def _box_mesh(low=(1.25, 1.25, 1.25), high=(3.25, 3.25, 3.25)):
    x0, y0, z0 = low
    x1, y1, z1 = high
    vertices = [
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
    ]
    triangles = [
        [0, 3, 2], [0, 2, 1],
        [4, 5, 6], [4, 6, 7],
        [0, 1, 5], [0, 5, 4],
        [2, 3, 7], [2, 7, 6],
        [0, 4, 7], [0, 7, 3],
        [1, 2, 6], [1, 6, 5],
    ]
    return {'vertices_m': vertices, 'triangles': triangles}


def _write_binary_stl(path: Path, mesh: dict) -> Path:
    verts = mesh['vertices_m']
    tris = mesh['triangles']
    chunks = [b'hawa-test-binary-stl'.ljust(80, b'\x00'), struct.pack('<I', len(tris))]
    for a, b, c in tris:
        va, vb, vc = verts[a], verts[b], verts[c]
        chunks.append(struct.pack('<3f3f3f3fH', 0.0, 0.0, 0.0, *va, *vb, *vc, 0))
    path.write_bytes(b''.join(chunks))
    return path


def _write_ascii_stl(path: Path, mesh: dict) -> Path:
    verts = mesh['vertices_m']
    tris = mesh['triangles']
    lines = ['solid box']
    for a, b, c in tris:
        lines.append('  facet normal 0 0 0')
        lines.append('    outer loop')
        for idx in (a, b, c):
            vx, vy, vz = verts[idx]
            lines.append(f'      vertex {vx} {vy} {vz}')
        lines.append('    endloop')
        lines.append('  endfacet')
    lines.append('endsolid box')
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return path


def _write_quad_obj(path: Path, mesh: dict) -> Path:
    verts = mesh['vertices_m']
    lines = ['# box with quads, texture/normal slashes, and negative indices']
    for vx, vy, vz in verts:
        lines.append(f'v {vx} {vy} {vz}')
    lines.append('vt 0.0 0.0')
    lines.append('vn 0.0 0.0 1.0')
    # 6 outward-oriented quads (same topology as _box_mesh)
    lines.extend([
        'f 1/1/1 4/1/1 3/1/1 2/1/1',
        'f 5//1 6//1 7//1 8//1',
        'f 1 2 6 5',
        'f 3 4 8 7',
        'f -8 -4 -1 -5',  # negative indices for face [0, 4, 7, 3]
        'f 2 3 7 6',
    ])
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return path


def _base_spec():
    return {
        'shape': [10, 10, 10],
        'dx': 0.5,
        'origin_world_m': [0.0, 0.0, 0.0],
        'speed': 1.0,
        'viscosity': 0.05,
        'density': 1.225,
        'mach': 0.05,
        'collision': 'bgk',
        'boundaries': ['inlet', 'outlet', 'wall', 'wall', 'wall', 'wall'],
    }


def test_binary_ascii_stl_and_obj_roundtrip_and_voxelize_parity(tmp_path):
    mesh = _box_mesh()
    domain = {'shape': [10, 10, 10], 'dx': 0.5, 'origin_world_m': [0.0, 0.0, 0.0]}
    expected_solid = voxelize_mesh(mesh, domain)

    bin_stl = _write_binary_stl(tmp_path / 'box_bin.stl', mesh)
    asc_stl = _write_ascii_stl(tmp_path / 'box_asc.STL', mesh)
    obj_file = _write_quad_obj(tmp_path / 'box.obj', mesh)

    for path in (bin_stl, asc_stl, obj_file):
        loaded = load_mesh(path)
        assert len(loaded['vertices_m']) == 8
        assert len(loaded['triangles']) == 12
        assert voxelize_mesh(loaded, domain) == expected_solid

    tensors = mesh_to_tensors(bin_stl, domain, curved_walls=True)
    assert tensors['shape'] == [10, 10, 10]
    assert tensors['solid'] == expected_solid
    assert tensors['solid_mask'].shape == (10, 10, 10)
    assert int(tensors['solid_mask'].sum()) == len(expected_solid)
    assert tensors['wall_links'] is not None and len(tensors['wall_links']) > 0

    # Dict input without curved walls
    tensors_dict = mesh_to_tensors(mesh, domain, curved_walls=False)
    assert tensors_dict['wall_links'] is None
    assert tensors_dict['solid'] == expected_solid


def test_mesh_io_error_and_limit_paths(tmp_path, monkeypatch):
    # _dedup_triangles guards
    with pytest.raises(ValueError, match='no triangles'):
        _dedup_triangles(np.zeros((0, 3, 3)))
    with pytest.raises(ValueError, match='finite'):
        _dedup_triangles(np.array([[[0.0, 0.0, np.nan], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]]))
    monkeypatch.setattr(mesh_io, 'MAX_TRIANGLES', 1)
    with pytest.raises(ValueError, match='maximum triangle count'):
        _dedup_triangles(np.zeros((2, 3, 3)))
    monkeypatch.setattr(mesh_io, 'MAX_TRIANGLES', 52000)
    monkeypatch.setattr(mesh_io, 'MAX_VERTICES', 2)
    with pytest.raises(ValueError, match='maximum vertex count'):
        _dedup_triangles(np.array([[[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]]))
    monkeypatch.setattr(mesh_io, 'MAX_VERTICES', 26000)

    # Unsupported extension & missing files
    with pytest.raises(ValueError, match='Unsupported mesh format'):
        load_mesh(tmp_path / 'part.step')
    with pytest.raises(FileNotFoundError):
        load_stl(tmp_path / 'missing.stl')
    with pytest.raises(FileNotFoundError):
        load_obj(tmp_path / 'missing.obj')

    # Oversized files
    small = tmp_path / 'small.stl'
    small.write_bytes(b'x' * 20)
    monkeypatch.setattr(mesh_io, 'MAX_MESH_BYTES', 10)
    with pytest.raises(ValueError, match='maximum size'):
        load_stl(small)
    with pytest.raises(ValueError, match='maximum size'):
        load_obj(small)
    monkeypatch.setattr(mesh_io, 'MAX_MESH_BYTES', 64 * 1024 * 1024)

    # Binary STL triangle cap
    bin_over = _write_binary_stl(tmp_path / 'over.stl', _box_mesh())
    monkeypatch.setattr(mesh_io, 'MAX_TRIANGLES', 4)
    with pytest.raises(ValueError, match='maximum triangle count'):
        load_stl(bin_over)
    monkeypatch.setattr(mesh_io, 'MAX_TRIANGLES', 52000)

    # Truncated non-UTF8 binary STL
    bad_bin = tmp_path / 'bad_bin.stl'
    bad_bin.write_bytes(b'\xff' * 90)
    with pytest.raises(ValueError, match='Invalid or truncated binary STL'):
        load_stl(bad_bin)

    # Invalid ASCII STL coordinate & incomplete/empty ASCII STL
    bad_asc = tmp_path / 'bad_asc.stl'
    bad_asc.write_text('solid x\nvertex a b c\nendsolid x\n', encoding='utf-8')
    with pytest.raises(ValueError, match='Invalid ASCII STL vertex'):
        load_stl(bad_asc)
    empty_asc = tmp_path / 'empty_asc.stl'
    empty_asc.write_text('solid x\nendsolid x\n', encoding='utf-8')
    with pytest.raises(ValueError, match='Invalid or empty ASCII STL'):
        load_stl(empty_asc)

    # ASCII STL triangle cap enforced during parse loop
    asc_over = _write_ascii_stl(tmp_path / 'asc_over.stl', _box_mesh())
    monkeypatch.setattr(mesh_io, 'MAX_TRIANGLES', 4)
    with pytest.raises(ValueError, match='maximum triangle count'):
        load_stl(asc_over)
    monkeypatch.setattr(mesh_io, 'MAX_TRIANGLES', 52000)

    # OBJ error cases
    for name, content, pattern in [
        ('short_v.obj', 'v 1 2\n', 'requires 3 coordinates'),
        ('bad_v.obj', 'v 1 x 3\n', 'Invalid OBJ vertex'),
        ('nan_v.obj', 'v 1 nan 3\n', 'must be finite'),
        ('short_f.obj', 'v 0 0 0\nv 1 0 0\nf 1 2\n', 'at least 3 vertices'),
        ('bad_f.obj', 'v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 x 3\n', 'Invalid OBJ face index'),
        ('oob_f.obj', 'v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 9\n', 'out of range'),
        ('empty.obj', '# empty\n', 'no mesh geometry'),
    ]:
        p = tmp_path / name
        p.write_text(content, encoding='utf-8')
        with pytest.raises(ValueError, match=pattern):
            load_obj(p)

    # OBJ vertex & triangle caps
    tri_obj = tmp_path / 'tri.obj'
    tri_obj.write_text('v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n', encoding='utf-8')
    monkeypatch.setattr(mesh_io, 'MAX_VERTICES', 2)
    with pytest.raises(ValueError, match='maximum vertex count'):
        load_obj(tri_obj)
    monkeypatch.setattr(mesh_io, 'MAX_VERTICES', 26000)
    monkeypatch.setattr(mesh_io, 'MAX_TRIANGLES', 0)
    with pytest.raises(ValueError, match='maximum triangle count'):
        load_obj(tri_obj)
    monkeypatch.setattr(mesh_io, 'MAX_TRIANGLES', 52000)


def test_case_cli_voxelize_subcommand(tmp_path, capsys):
    stl = _write_binary_stl(tmp_path / 'box.stl', _box_mesh())
    out_plain = tmp_path / 'out_plain'
    rc = case_cli.main([
        'voxelize', '--mesh', str(stl), '--shape', '10', '10', '10',
        '--dx', '0.5', '--origin', '0', '0', '0', '--output', str(out_plain),
    ])
    assert rc == 0
    capsys.readouterr()
    meta = json.loads((out_plain / 'metadata.json').read_text(encoding='utf-8'))
    assert meta['solid_count'] > 0 and meta['curved_walls'] is False and meta['wall_link_count'] == 0
    with np.load(out_plain / 'tensors.npz', allow_pickle=False) as data:
        assert set(data.files) == {'solid_mask', 'solid_indices'}
        assert data['solid_mask'].shape == (10, 10, 10)

    out_curved = tmp_path / 'out_curved'
    rc2 = case_cli.main([
        'voxelize', '--mesh', str(stl), '--shape', '10', '10', '10',
        '--dx', '0.5', '--curved-walls', '--output', str(out_curved),
    ])
    assert rc2 == 0
    meta2 = json.loads(capsys.readouterr().out)
    assert meta2['curved_walls'] is True and meta2['wall_link_count'] > 0
    with np.load(out_curved / 'tensors.npz', allow_pickle=False) as data:
        assert set(data.files) == {'solid_mask', 'solid_indices', 'wall_links'}
        assert data['wall_links'].shape == (meta2['wall_link_count'], 3)


def test_case_cli_run_subcommand_plain_and_curved_mesh(tmp_path, capsys):
    spec_path = tmp_path / 'case.json'
    spec_path.write_text(json.dumps(_base_spec()), encoding='utf-8')
    stl = _write_binary_stl(tmp_path / 'box.stl', _box_mesh())

    out_dir = tmp_path / 'run_curved'
    rc = case_cli.main([
        'run', '--spec', str(spec_path), '--mesh', str(stl), '--curved-walls',
        '--device', 'cpu', '--steps', '2', '--output', str(out_dir),
    ])
    assert rc == 0
    report = json.loads((out_dir / 'report.json').read_text(encoding='utf-8'))
    assert report['passed'] is True
    assert report['iteration'] == 2
    assert len(report['case_hash']) == 64
    assert json.loads(capsys.readouterr().out)['case_hash'] == report['case_hash']
    with np.load(out_dir / 'fields.npz', allow_pickle=False) as data:
        assert set(data.files) == {'velocity', 'pressure', 'density', 'solid', 'iteration'}
        assert int(data['iteration']) == 2
        assert data['solid'].shape == (10, 10, 10)
        assert bool(data['solid'].any())

    # Plain run without mesh
    out_plain = tmp_path / 'run_plain'
    assert case_cli.main([
        'run', '--spec', str(spec_path), '--device', 'cpu', '--steps', '0', '--output', str(out_plain),
    ]) == 0

    # Replacing mesh without --curved-walls clears stale wall_links from spec
    stale_spec = _base_spec()
    stale_spec['wall_links'] = [[1, 0, 0.5]]
    stale_path = tmp_path / 'stale.json'
    stale_path.write_text(json.dumps(stale_spec), encoding='utf-8')
    out_replaced = tmp_path / 'run_replaced'
    assert case_cli.main([
        'run', '--spec', str(stale_path), '--mesh', str(stl),
        '--device', 'cpu', '--steps', '1', '--output', str(out_replaced),
    ]) == 0

    # Example spec (TaylorGreenVortex has no flow.solid attribute)
    ex_spec = tmp_path / 'example.json'
    ex_spec.write_text(json.dumps({'example': 'tgv2d-bgk', 'size': 8}), encoding='utf-8')
    out_ex = tmp_path / 'run_example'
    assert case_cli.main([
        'run', '--spec', str(ex_spec), '--device', 'cpu', '--steps', '1', '--output', str(out_ex),
    ]) == 0
    with np.load(out_ex / 'fields.npz', allow_pickle=False) as data:
        assert data['solid'].shape == (8, 8) and not bool(data['solid'].any())


def test_case_cli_run_rejected_and_error_paths_and_entrypoint(tmp_path, monkeypatch):
    # Missing spec
    with pytest.raises(FileNotFoundError):
        case_cli.main(['run', '--spec', str(tmp_path / 'nope.json')])

    # Oversized spec
    spec_path = tmp_path / 'case.json'
    spec_path.write_text(json.dumps(_base_spec()), encoding='utf-8')
    monkeypatch.setattr(case_cli, 'MAX_SPEC_BYTES', 5)
    with pytest.raises(ValueError, match='maximum size'):
        case_cli.main(['run', '--spec', str(spec_path)])
    monkeypatch.setattr(case_cli, 'MAX_SPEC_BYTES', 16 * 1024 * 1024)

    # Non-dict JSON
    arr_spec = tmp_path / 'arr.json'
    arr_spec.write_text('[1, 2, 3]', encoding='utf-8')
    with pytest.raises(ValueError, match='JSON object'):
        case_cli.main(['run', '--spec', str(arr_spec)])

    # Missing shape/dx with --mesh
    incomplete = tmp_path / 'inc.json'
    incomplete.write_text('{"speed": 1.0}', encoding='utf-8')
    stl = _write_binary_stl(tmp_path / 'box.stl', _box_mesh())
    with pytest.raises(ValueError, match='requires shape and dx'):
        case_cli.main(['run', '--spec', str(incomplete), '--mesh', str(stl)])

    # Rejected quality returns exit code 1 and still releases Session
    released = []

    class FakeSession:
        def __init__(self, spec, device):
            self.key = 'deadbeef'
            self.quality = {'status': 'rejected'}
            self.backend = type('B', (), {'info': lambda self: {'device': 'cpu'}})()
            import torch
            self.flow = type('F', (), {
                'i': 0,
                'u_pu': torch.zeros((3, 2, 2, 2)),
                'p_pu': torch.zeros((1, 2, 2, 2)),
                'rho_pu': torch.ones((1, 2, 2, 2)),
                'solid': torch.zeros((2, 2, 2), dtype=torch.bool),
            })()

        def advance(self, steps):
            self.flow.i += steps

        def release(self):
            released.append(True)

    monkeypatch.setattr(case_cli, 'Session', FakeSession)
    rc = case_cli.main([
        'run', '--spec', str(spec_path), '--device', 'cpu', '--steps', '1',
        '--output', str(tmp_path / 'rej'),
    ])
    assert rc == 1 and released == [True]

    # __main__ entrypoint guard
    monkeypatch.setattr(sys, 'argv', [
        'hawa-case', 'voxelize', '--mesh', str(stl), '--shape', '10', '10', '10',
        '--dx', '0.5', '--output', str(tmp_path / 'ep'),
    ])
    with pytest.warns(RuntimeWarning, match='found in sys.modules'):
        with pytest.raises(SystemExit) as exc:
            runpy.run_module('hawa.case_cli', run_name='__main__')
    assert exc.value.code == 0
