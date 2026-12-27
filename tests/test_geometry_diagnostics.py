"""Tests for advisory thin-feature D3Q19 crossing link diagnostics (#79)."""
from __future__ import annotations

import math

import numpy as np
import pytest

from hawa.geometry_diagnostics import (
    D3Q19_HALF_OFFSETS,
    _resolve_solid_mask,
    _segment_hits_triangle,
    count_fluid_crossing_links,
    diagnose_body_resolution,
    min_solid_thickness_cells,
)
from hawa.mesh_voxel import voxelize_mesh

BOX_FACES = [
    [0, 3, 2], [0, 2, 1],
    [4, 5, 6], [4, 6, 7],
    [0, 1, 5], [0, 5, 4],
    [2, 3, 7], [2, 7, 6],
    [0, 4, 7], [0, 7, 3],
    [1, 2, 6], [1, 6, 5],
]


def _rotated_plate(thickness_dx: float, angle_deg: float, center=(9.5, 9.5, 5.0), width=6.0, height=4.0):
    hx, hy, hz = 0.5 * thickness_dx, 0.5 * width, 0.5 * height
    local = np.array([
        [-hx, -hy, -hz],
        [hx, -hy, -hz],
        [hx, hy, -hz],
        [-hx, hy, -hz],
        [-hx, -hy, hz],
        [hx, -hy, hz],
        [hx, hy, hz],
        [-hx, hy, hz],
    ], dtype=float)
    theta = math.radians(angle_deg)
    c, s = math.cos(theta), math.sin(theta)
    rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    verts = local @ rot.T + np.asarray(center, dtype=float)
    return {"vertices_m": verts.tolist(), "triangles": BOX_FACES}


def _brute_force_crossing_links(geometry, domain, solid_mask):
    """Exact full-grid D3Q19 link-triangle reference without AABB pruning."""
    shape = domain["shape"]
    dx = domain["dx"]
    origin = np.asarray(domain["origin_world_m"], dtype=float)
    nx, ny, nz = shape
    verts = np.asarray(geometry["vertices_m"], dtype=float)
    faces = np.asarray(geometry["triangles"], dtype=int)
    fluid = ~solid_mask
    links = []
    for ox, oy, oz in D3Q19_HALF_OFFSETS:
        ix0, ix1 = max(0, -ox), min(nx, nx - ox)
        iy0, iy1 = max(0, -oy), min(ny, ny - oy)
        iz0, iz1 = max(0, -oz), min(nz, nz - oz)
        sub = fluid[ix0:ix1, iy0:iy1, iz0:iz1] & fluid[ix0 + ox:ix1 + ox, iy0 + oy:iy1 + oy, iz0 + oz:iz1 + oz]
        ii, jj, kk = np.nonzero(sub)
        ai, aj, ak = ii + ix0, jj + iy0, kk + iz0
        p0 = origin + np.column_stack((ai, aj, ak)) * dx
        d = np.broadcast_to(np.array([ox * dx, oy * dx, oz * dx]), p0.shape)
        fa = (ai * ny + aj) * nz + ak
        fb = ((ai + ox) * ny + (aj + oy)) * nz + (ak + oz)
        links.append((p0, d, fa, fb))
    crossed = set()
    for face in faces:
        v0, v1, v2 = verts[face]
        for p0, d, fa, fb in links:
            hits = _segment_hits_triangle(p0, d, v0, v1, v2)
            for a_idx, b_idx in zip(fa[hits].tolist(), fb[hits].tolist()):
                crossed.add((a_idx, b_idx))
    return len(crossed)


@pytest.mark.parametrize("thickness", [0.3, 0.9, 1.0, 1.5])
@pytest.mark.parametrize("angle", [0, 30, 45])
def test_thin_rotated_plate_fixtures_match_brute_force_and_remain_advisory(thickness, angle):
    domain = {"shape": [20, 20, 11], "dx": 1.0, "origin_world_m": [0.0, 0.0, 0.0]}
    # Center on a node plane at 0 deg so 1.0 / 1.5 dx aligned plates sit cleanly on solid planes;
    # 0.3 dx centered between planes misses all nodes to exercise unresolved thin-plate leaks too.
    center = (9.5, 9.5, 5.0) if (thickness == 0.3 and angle == 0) else (10.0, 10.0, 5.0)
    geom = _rotated_plate(thickness, angle, center=center, width=6.0, height=4.0)
    try:
        solid_indices = voxelize_mesh(geom, domain)
    except ValueError:
        solid_indices = []
    solid = _resolve_solid_mask(solid_indices, domain["shape"])

    fast_count = count_fluid_crossing_links(geom, domain, solid)
    brute_count = _brute_force_crossing_links(geom, domain, solid)
    assert fast_count == brute_count

    report = diagnose_body_resolution(geom, domain, solid_indices)
    assert report["advisory_only"] is True
    assert report["crossing_links"] == fast_count
    assert report["solid_cells"] == int(solid.sum())

    if angle == 0 and thickness >= 0.9:
        assert fast_count == 0
        assert report["has_thin_feature_leak"] is False
        assert report["hint"] == ""
    elif angle == 45 and thickness == 1.5:
        # Normal gap across diagonal D3Q19 links is at most sqrt(2) < 1.5 dx.
        assert fast_count == 0
        assert report["has_thin_feature_leak"] is False
        assert report["hint"] == ""
    elif angle in (30, 45) and thickness <= 1.0:
        assert fast_count > 0
        assert report["has_thin_feature_leak"] is True
        assert "reduce cell size" in report["hint"]
    elif thickness == 0.3 and angle == 0:
        assert fast_count > 0
        assert report["solid_cells"] == 0
        assert report["min_thickness_cells"] == 0
        assert report["has_thin_feature_leak"] is True
        assert "reduce cell size" in report["hint"]


def test_geometry_diagnostics_guards_and_edge_cases():
    v0 = np.array([-1.0, -1.0, 0.0])
    v1 = np.array([1.0, -1.0, 0.0])
    v2 = np.array([0.0, 1.0, 0.0])
    p0 = np.array([[0.0, 0.0, 1.0]])
    d = np.array([[1.0, 0.0, 0.0]])
    assert _segment_hits_triangle(p0, d, v0, v1, v2).tolist() == [False]

    assert int(_resolve_solid_mask(None, [2, 2, 2]).sum()) == 0
    arr = np.zeros((2, 2, 2), dtype=bool)
    arr[1, 0, 1] = True
    assert _resolve_solid_mask(arr, [2, 2, 2]) is arr
    assert int(_resolve_solid_mask([0, 7], [2, 2, 2]).sum()) == 2
    assert int(_resolve_solid_mask([], [2, 2, 2]).sum()) == 0
    with pytest.raises(ValueError, match="solid_mask"):
        _resolve_solid_mask(np.zeros((2, 2, 2), dtype=int), [2, 2, 2])
    with pytest.raises(ValueError, match="solid_mask"):
        _resolve_solid_mask([99], [2, 2, 2])

    assert min_solid_thickness_cells(np.zeros((4, 4, 4), dtype=bool)) == 0
    cube = np.zeros((6, 6, 6), dtype=bool)
    cube[1:4, 2:5, 1:5] = True
    assert min_solid_thickness_cells(cube) == 3
    with pytest.raises(ValueError, match="3D boolean"):
        min_solid_thickness_cells(np.zeros((4, 4), dtype=bool))

    # Thick axis-aligned box shows zero crossing links and zero false diagnostic.
    domain = {"shape": [10, 10, 10], "dx": 1.0, "origin_world_m": [0.0, 0.0, 0.0]}
    thick_geom = _rotated_plate(3.0, 0.0, center=(4.5, 4.5, 4.5), width=3.0, height=3.0)
    thick_solid = voxelize_mesh(thick_geom, domain)
    thick_report = diagnose_body_resolution(thick_geom, domain, thick_solid)
    assert thick_report["crossing_links"] == 0
    assert thick_report["min_thickness_cells"] >= 3
    assert thick_report["has_thin_feature_leak"] is False
    assert thick_report["hint"] == ""
    assert count_fluid_crossing_links(thick_geom, domain, np.ones((10, 10, 10), dtype=bool)) == 0
