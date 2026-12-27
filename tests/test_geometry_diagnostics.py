"""Tests for advisory thin-feature D3Q19 crossing link diagnostics (#79)."""
from __future__ import annotations

import math

import numpy as np
import pytest

from hawa.geometry_diagnostics import (
    D3Q19_HALF_OFFSETS,
    _link_has_interior_crossing,
    _resolve_solid_mask,
    _segment_hits_triangle,
    _segment_triangle_crossings,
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
    link_state = {}
    for face in faces:
        v0, v1, v2 = verts[face]
        for p0, d, fa, fb in links:
            hits, t_vals, signs = _segment_triangle_crossings(p0, d, v0, v1, v2)
            for a_idx, b_idx, tv, sv in zip(fa[hits].tolist(), fb[hits].tolist(), t_vals[hits].tolist(), signs[hits].tolist()):
                bit = 1 if sv > 0 else 2
                prev = link_state.get((a_idx, b_idx))
                if prev is None:
                    link_state[(a_idx, b_idx)] = (tv, tv, bit)
                else:
                    link_state[(a_idx, b_idx)] = (min(prev[0], tv), max(prev[1], tv), prev[2] | bit)
    return sum(1 for lo_t, hi_t, mask in link_state.values() if _link_has_interior_crossing(lo_t, hi_t, mask))


@pytest.mark.parametrize("thickness", [0.3, 0.9, 1.0, 1.5])
@pytest.mark.parametrize("angle", [0, 30, 45])
def test_thin_rotated_plate_fixtures_match_brute_force_and_remain_advisory(thickness, angle):
    domain = {"shape": [20, 20, 11], "dx": 1.0, "origin_world_m": [0.0, 0.0, 0.0]}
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


def test_edge_grazing_box_and_scale_invariance():
    # Half-integer box [2.5, 5.5]^3: diagonal fluid links graze edges at t=0.5 without entering the solid.
    vs = [
        [2.5, 2.5, 2.5], [5.5, 2.5, 2.5], [5.5, 5.5, 2.5], [2.5, 5.5, 2.5],
        [2.5, 2.5, 5.5], [5.5, 2.5, 5.5], [5.5, 5.5, 5.5], [2.5, 5.5, 5.5],
    ]
    box_geom = {"vertices_m": vs, "triangles": BOX_FACES}
    box_dom = {"shape": [9, 9, 9], "dx": 1.0, "origin_world_m": [0.0, 0.0, 0.0]}
    box_solid = voxelize_mesh(box_geom, box_dom)
    assert count_fluid_crossing_links(box_geom, box_dom, box_solid) == 0
    box_report = diagnose_body_resolution(box_geom, box_dom, box_solid)
    assert box_report["has_thin_feature_leak"] is False
    assert box_report["hint"] == ""
    assert count_fluid_crossing_links(box_geom, box_dom) > 0

    # Scaling mesh and lattice together by 1e-6 must preserve crossing counts identically.
    unit_dom = {"shape": [20, 20, 11], "dx": 1.0, "origin_world_m": [0.0, 0.0, 0.0]}
    unit_geom = _rotated_plate(1.0, 45.0, center=(10.0, 10.0, 5.0), width=6.0, height=4.0)
    unit_solid = voxelize_mesh(unit_geom, unit_dom)
    unit_crossings = count_fluid_crossing_links(unit_geom, unit_dom, unit_solid)
    assert unit_crossings > 0

    scale = 1e-6
    micro_dom = {"shape": [20, 20, 11], "dx": scale, "origin_world_m": [0.0, 0.0, 0.0]}
    micro_geom = {
        "vertices_m": (np.asarray(unit_geom["vertices_m"], dtype=float) * scale).tolist(),
        "triangles": BOX_FACES,
    }
    micro_solid = voxelize_mesh(micro_geom, micro_dom)
    assert micro_solid == unit_solid
    assert count_fluid_crossing_links(micro_geom, micro_dom, micro_solid) == unit_crossings
    # Direct scale-invariant check on _segment_hits_triangle at 1e-6 scale and multi-scale batch.
    v0 = np.array([-1.0, -1.0, 0.0]) * scale
    v1 = np.array([1.0, -1.0, 0.0]) * scale
    v2 = np.array([0.0, 1.0, 0.0]) * scale
    p0 = np.array([[0.0, 0.0, -1.0], [0.0, 0.0, -1.0]]) * scale
    d = np.array([[0.0, 0.0, 2.0], [1e4, 0.0, 0.0]]) * scale
    assert _segment_hits_triangle(p0, d, v0, v1, v2).tolist() == [True, False]
    # Small-area triangle (0 < |det| < 1) preserves positive vs negative crossing signs.
    sv0, sv1, sv2 = np.array([-0.1, -0.1, 0.0]), np.array([0.1, -0.1, 0.0]), np.array([0.0, 0.1, 0.0])
    sh, st, ss = _segment_triangle_crossings(
        np.array([[0.0, 0.0, -0.5], [0.0, 0.0, 0.5]]),
        np.array([[0.0, 0.0, 1.0], [0.0, 0.0, -1.0]]),
        sv0, sv1, sv2,
    )
    assert sh.tolist() == [True, True] and int(ss[0]) == -int(ss[1]) and int(ss[0]) in (-1, 1)

    # Shifted non-zero domain origin must produce identical crossing counts.
    shift = np.array([5.0, -3.0, 2.0])
    shift_dom = {"shape": [20, 20, 11], "dx": 1.0, "origin_world_m": shift.tolist()}
    shift_geom = {"vertices_m": (np.asarray(unit_geom["vertices_m"]) + shift).tolist(), "triangles": BOX_FACES}
    shift_solid = voxelize_mesh(shift_geom, shift_dom)
    assert shift_solid == unit_solid
    assert count_fluid_crossing_links(shift_geom, shift_dom, shift_solid) == unit_crossings
    # Single-cell solid cube with zero crossings must NOT trigger solid_cells == 0 leak flag.
    one_dom = {"shape": [7, 7, 7], "dx": 1.0, "origin_world_m": [0.0, 0.0, 0.0]}
    one_geom = _rotated_plate(1.0, 0.0, center=(3.0, 3.0, 3.0), width=1.0, height=1.0)
    one_solid = voxelize_mesh(one_geom, one_dom)
    assert len(one_solid) == 1
    one_rep = diagnose_body_resolution(one_geom, one_dom, one_solid)
    assert one_rep["solid_cells"] == 1 and one_rep["crossing_links"] == 0 and one_rep["has_thin_feature_leak"] is False


def test_geometry_diagnostics_guards_and_edge_cases():
    v0 = np.array([-1.0, -1.0, 0.0])
    v1 = np.array([1.0, -1.0, 0.0])
    v2 = np.array([0.0, 1.0, 0.0])
    p0 = np.array([[0.0, 0.0, 1.0]])
    d = np.array([[1.0, 0.0, 0.0]])
    assert _segment_hits_triangle(p0, d, v0, v1, v2).tolist() == [False]
    # Degenerate zero-area triangle never reports hits.
    assert _segment_hits_triangle(np.array([[0.0, 0.0, -1.0]]), np.array([[0.0, 0.0, 2.0]]), v0, v0, v0).tolist() == [False]
    # Skinny triangle accepts perpendicular interior hit regardless of vertex cycling.
    skinny = [
        np.array([2.0, 2.0 - 1e-12, 3.25]),
        np.array([6.0, 6.0 - 1e-12, 3.25]),
        np.array([6.0, 6.0 + 1e-12, 3.25]),
    ]
    for k in range(3):
        a, b, c = skinny[k], skinny[(k + 1) % 3], skinny[(k + 2) % 3]
        sh, st, _ = _segment_triangle_crossings(np.array([[5.0, 5.0, 3.0]]), np.array([[0.0, 0.0, 1.0]]), a, b, c)
        assert sh.tolist() == [True] and float(st[0]) == pytest.approx(0.25)

    # _link_has_interior_crossing O(1) state edge cases (empty, face, single graze, dual-t nonconvex crossing).
    assert _link_has_interior_crossing(0.0, 0.0, 0) is False
    assert _link_has_interior_crossing(0.5, 0.5, 1) is True
    assert _link_has_interior_crossing(0.5, 0.5, 2) is True
    assert _link_has_interior_crossing(0.5, 0.5, 3) is False
    assert _link_has_interior_crossing(0.25, 0.75, 3) is True

    # _resolve_solid_mask valid and all invalid input paths.
    assert int(_resolve_solid_mask(None, [2, 2, 2]).sum()) == 0
    arr = np.zeros((2, 2, 2), dtype=bool)
    arr[1, 0, 1] = True
    assert _resolve_solid_mask(arr, [2, 2, 2]) is arr
    assert int(_resolve_solid_mask([0, 7], [2, 2, 2]).sum()) == 2
    assert int(_resolve_solid_mask([], [2, 2, 2]).sum()) == 0
    for bad_mask in (
        np.zeros((2, 2, 2), dtype=int),
        np.zeros((2, 2, 3), dtype=bool),
        (0, 1),
        123,
        [True],
        ["0"],
        [1.5],
        [-1],
        [8],
        [99],
    ):
        with pytest.raises(ValueError, match="solid_mask"):
            _resolve_solid_mask(bad_mask, [2, 2, 2])

    # min_solid_thickness_cells valid and all invalid input paths.
    assert min_solid_thickness_cells(np.zeros((4, 4, 4), dtype=bool)) == 0
    cube = np.zeros((6, 6, 6), dtype=bool)
    cube[1:4, 2:5, 1:5] = True
    assert min_solid_thickness_cells(cube) == 3
    for bad_solid in (
        [[[True]]],
        np.zeros((4, 4), dtype=bool),
        np.zeros((4, 4, 4), dtype=int),
    ):
        with pytest.raises(ValueError, match="3D boolean"):
            min_solid_thickness_cells(bad_solid)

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
