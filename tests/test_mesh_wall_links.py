"""Tests for headless sub-grid Bouzidi wall link-fraction generation (#140)."""
from __future__ import annotations

import math
import numpy as np
import pytest
import lettuce as lt

from hawa.mesh_links import (
    _D3Q19_DIRECTIONS,
    _link_fractions,
    wall_links_for_mesh,
)
from hawa.mesh_voxel import voxelize_mesh
from hawa.neutral import validate as validate_neutral
from hawa.plugin import Session


def _box_mesh(low, high):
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


def _icosphere_mesh(center, radius, subdivisions=2):
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    verts = np.array([
        [-1, phi, 0], [1, phi, 0], [-1, -phi, 0], [1, -phi, 0],
        [0, -1, phi], [0, 1, phi], [0, -1, -phi], [0, 1, -phi],
        [phi, 0, -1], [phi, 0, 1], [-phi, 0, -1], [-phi, 0, 1],
    ], dtype=float)
    verts /= np.linalg.norm(verts, axis=1, keepdims=True)
    faces = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]
    verts_list = verts.tolist()
    for _ in range(subdivisions):
        mid_cache = {}
        new_faces = []

        def midpoint(i, j):
            key = (min(i, j), max(i, j))
            if key not in mid_cache:
                v = np.array(verts_list[i]) + np.array(verts_list[j])
                v /= np.linalg.norm(v)
                mid_cache[key] = len(verts_list)
                verts_list.append(v.tolist())
            return mid_cache[key]

        for a, b, c in faces:
            ab = midpoint(a, b)
            bc = midpoint(b, c)
            ca = midpoint(c, a)
            new_faces.extend([(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)])
        faces = new_faces

    arr = np.asarray(verts_list, dtype=float) * radius + np.asarray(center, dtype=float)
    return {'vertices_m': arr.tolist(), 'triangles': [list(f) for f in faces]}


def _cylinder_mesh(cx, cy, z0, z1, radius, n_theta=32):
    angles = np.linspace(0.0, 2.0 * math.pi, n_theta, endpoint=False)
    bottom_ring = [[cx + radius * math.cos(a), cy + radius * math.sin(a), z0] for a in angles]
    top_ring = [[cx + radius * math.cos(a), cy + radius * math.sin(a), z1] for a in angles]
    vertices = bottom_ring + top_ring + [[cx, cy, z0], [cx, cy, z1]]
    bot_c = 2 * n_theta
    top_c = 2 * n_theta + 1
    triangles = []
    for i in range(n_theta):
        j = (i + 1) % n_theta
        # Side quads (outward normal)
        triangles.append([i, j, n_theta + j])
        triangles.append([i, n_theta + j, n_theta + i])
        # Bottom cap (normal -Z)
        triangles.append([bot_c, j, i])
        # Top cap (normal +Z)
        triangles.append([top_c, n_theta + i, n_theta + j])
    return {'vertices_m': vertices, 'triangles': triangles}


def _extruded_polygon_mesh(poly_xy, z0, z1):
    """Build a closed manifold prism from a CCW 2D polygon (for L-shape tests)."""
    n = len(poly_xy)
    vertices = [[x, y, z0] for x, y in poly_xy] + [[x, y, z1] for x, y in poly_xy]
    triangles = []
    # Side walls (outward normals)
    for i in range(n):
        j = (i + 1) % n
        triangles.append([i, j, n + j])
        triangles.append([i, n + j, n + i])
    # Ear-clipping triangulation for arbitrary simple CCW polygon (L-shape)
    idxs = list(range(n))
    pts = np.asarray(poly_xy, dtype=float)
    cap_tris = []
    while len(idxs) > 3:
        clipped = False
        for k in range(len(idxs)):
            ia = idxs[(k - 1) % len(idxs)]
            ib = idxs[k]
            ic = idxs[(k + 1) % len(idxs)]
            a, b, c = pts[ia], pts[ib], pts[ic]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 0:
                continue
            inside = False
            for other in idxs:
                if other in (ia, ib, ic):
                    continue
                p = pts[other]
                c1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
                c2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0])
                c3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
                if c1 >= 0 and c2 >= 0 and c3 >= 0:
                    inside = True
                    break
            if not inside:
                cap_tris.append((ia, ib, ic))
                idxs.pop(k)
                clipped = True
                break
        assert clipped
    cap_tris.append(tuple(idxs))
    for ia, ib, ic in cap_tris:
        triangles.append([ia, ic, ib])
        triangles.append([n + ia, n + ib, n + ic])
    return {'vertices_m': vertices, 'triangles': triangles}


def _wind_spec(domain, solid, wall_links):
    return {
        'shape': domain['shape'],
        'dx': domain['dx'],
        'origin_world_m': domain['origin_world_m'],
        'speed': 1.0,
        'viscosity': 0.05,
        'density': 1.225,
        'mach': 0.05,
        'collision': 'bgk',
        'boundaries': ['inlet', 'outlet', 'wall', 'wall', 'wall', 'wall'],
        'solid': solid,
        'wall_links': wall_links,
    }


def test_d3q19_directions_match_lettuce():
    np.testing.assert_array_equal(_D3Q19_DIRECTIONS, np.asarray(lt.D3Q19().e[1:], dtype=int))


@pytest.mark.parametrize('offset,expected_q', [(0.25, 0.5), (0.375, 0.75), (0.125, 0.25)])
def test_axis_aligned_box_exact_subgrid_fractions(offset, expected_q):
    domain = {'shape': [10, 10, 10], 'dx': 0.5, 'origin_world_m': [0.0, 0.0, 0.0]}
    # Solid nodes sit at indices 3..6 (world 1.5..3.0); fluid neighbors at 2 (1.0) and 7 (3.5).
    # Box face at 1.0 + offset (and 3.5 - offset) gives exact q = offset / 0.5 on axis-aligned links.
    mesh = _box_mesh([1.0 + offset] * 3, [3.5 - offset] * 3)
    links = wall_links_for_mesh(mesh, domain)
    assert len(links) > 0
    axial = [q for d, _, q in links if d in (1, 2, 3, 4, 5, 6)]
    assert len(axial) == 6 * 16
    np.testing.assert_allclose(axial, expected_q, atol=1e-12)


def test_rotated_box_matches_exact_analytic_plane_distance():
    domain = {'shape': [12, 12, 12], 'dx': 0.5, 'origin_world_m': [0.0, 0.0, 0.0]}
    center = np.array([2.75, 2.75, 2.75])
    half = np.array([0.85, 0.85, 0.85])
    box = _box_mesh((-half).tolist(), half.tolist())
    angle = math.radians(30.0)
    rot = np.array([
        [math.cos(angle), -math.sin(angle), 0.0],
        [math.sin(angle), math.cos(angle), 0.0],
        [0.0, 0.0, 1.0],
    ])
    verts = (np.asarray(box['vertices_m']) @ rot.T + center).tolist()
    mesh = {'vertices_m': verts, 'triangles': box['triangles']}
    solid = voxelize_mesh(mesh, domain)
    links = wall_links_for_mesh(mesh, domain, solid=solid)
    assert len(links) > 0
    # Transform each link start/segment into box local frame and compare slab intersection
    shape = domain['shape']
    dx = domain['dx']
    origin = np.asarray(domain['origin_world_m'])
    for d, f_idx, q in links:
        fc = np.array(np.unravel_index(f_idx, shape), dtype=float)
        start_w = origin + fc * dx
        seg_w = _D3Q19_DIRECTIONS[d - 1].astype(float) * dx
        s_loc = (start_w - center) @ rot
        d_loc = seg_w @ rot
        # Ray-AABB intersection in local frame
        tmin, tmax = -np.inf, np.inf
        for a in range(3):
            if abs(d_loc[a]) < 1e-14:
                assert -half[a] - 1e-12 <= s_loc[a] <= half[a] + 1e-12
            else:
                t1 = (-half[a] - s_loc[a]) / d_loc[a]
                t2 = (half[a] - s_loc[a]) / d_loc[a]
                tmin = max(tmin, min(t1, t2))
                tmax = min(tmax, max(t1, t2))
        assert tmin <= tmax + 1e-10
        assert q == pytest.approx(tmin, abs=1e-11)


def test_sphere_links_match_analytic_and_run_in_session():
    domain = {'shape': [14, 14, 14], 'dx': 0.5, 'origin_world_m': [0.0, 0.0, 0.0]}
    center = np.array([3.2, 3.3, 3.1])
    radius = 1.15
    mesh = _icosphere_mesh(center, radius, subdivisions=3)
    solid = voxelize_mesh(mesh, domain)
    links = wall_links_for_mesh(mesh, domain, solid=solid)
    assert len(links) > 0
    shape = domain['shape']
    dx = domain['dx']
    origin = np.asarray(domain['origin_world_m'])
    max_radial_err = 0.0
    max_normal_q_err = 0.0
    for d, f_idx, q in links:
        fc = np.array(np.unravel_index(f_idx, shape), dtype=float)
        p = origin + fc * dx - center
        v = _D3Q19_DIRECTIONS[d - 1].astype(float) * dx
        hit = p + q * v
        max_radial_err = max(max_radial_err, abs(float(np.linalg.norm(hit)) - radius))
        a = float(np.dot(v, v))
        b = 2.0 * float(np.dot(p, v))
        c = float(np.dot(p, p) - radius * radius)
        disc = max(b * b - 4.0 * a * c, 0.0)
        q_exact = (-b - math.sqrt(disc)) / (2.0 * a)
        hit_exact = p + q_exact * v
        cos_inc = abs(float(np.dot(hit_exact, v))) / (radius * math.sqrt(a))
        if cos_inc > 0.5:
            max_normal_q_err = max(max_normal_q_err, abs(q - q_exact))
    # Subdiv-3 icosphere surface sagitta is < 0.01 * radius; for cos_inc > 0.5, dq <= sagitta / (dx * cos_inc)
    assert max_radial_err < 0.01 * radius
    assert max_normal_q_err < 0.025
    # Must validate and step cleanly in a real Hawa Session
    s = Session(_wind_spec(domain, solid, links), 'cpu')
    s.advance(2)
    assert len(s.solver.wall_history) == 2


def test_cylinder_links_match_analytic_and_step():
    domain = {'shape': [14, 14, 12], 'dx': 0.5, 'origin_world_m': [0.0, 0.0, 0.0]}
    cx, cy, r = 3.25, 3.25, 1.1
    mesh = _cylinder_mesh(cx, cy, 1.25, 4.25, r, n_theta=48)
    solid = voxelize_mesh(mesh, domain)
    links = wall_links_for_mesh(mesh, domain, solid=solid)
    assert len(links) > 0
    # Check strictly horizontal (dz=0) links in middle Z slice against exact circle
    shape = domain['shape']
    dx = domain['dx']
    origin = np.asarray(domain['origin_world_m'])
    checked = 0
    for d, f_idx, q in links:
        fc = np.array(np.unravel_index(f_idx, shape), dtype=float)
        e = _D3Q19_DIRECTIONS[d - 1]
        if e[2] != 0 or not (2.0 <= origin[2] + fc[2] * dx <= 3.5):
            continue
        p = origin[:2] + fc[:2] * dx - np.array([cx, cy])
        v = e[:2].astype(float) * dx
        a = float(np.dot(v, v))
        b = 2.0 * float(np.dot(p, v))
        c = float(np.dot(p, p) - r * r)
        q_exact = (-b - math.sqrt(max(b * b - 4.0 * a * c, 0.0))) / (2.0 * a)
        assert abs(q - q_exact) < 0.01
        checked += 1
    assert checked > 20
    s = Session(_wind_spec(domain, solid, links), 'cpu')
    s.advance(2)
    assert np.all(np.isfinite(s.flow.f.cpu().numpy()))


def test_concave_l_shape_triggers_wall_fallback_links():
    domain = {'shape': [12, 12, 10], 'dx': 0.5, 'origin_world_m': [0.0, 0.0, 0.0]}
    # L-shape with inner corner at (2.7, 2.7) so fluid node (2.5, 2.5) has q < 0.5
    # and a solid arm behind a diagonal/axial link in the concave notch.
    poly = [
        (1.3, 1.3), (3.7, 1.3), (3.7, 2.3),
        (2.3, 2.3), (2.3, 3.7), (1.3, 3.7),
    ]
    mesh = _extruded_polygon_mesh(poly, 1.25, 3.25)
    solid = voxelize_mesh(mesh, domain)
    links = wall_links_for_mesh(mesh, domain, solid=solid)
    assert len(links) > 0
    s = Session(_wind_spec(domain, solid, links), 'cpu')
    assert s.solver.wall_fallback_links > 0
    s.advance(2)
    assert np.all(np.isfinite(s.flow.f.cpu().numpy()))


def test_neutral_external_mode_explicitly_rejects_wall_links():
    domain = {'shape': [12, 12, 10], 'dx': 0.5, 'origin_world_m': [0.0, 0.0, 0.0]}
    mesh = _box_mesh([1.5, 1.5, 1.5], [3.5, 3.5, 3.5])
    solid = voxelize_mesh(mesh, domain)
    links = wall_links_for_mesh(mesh, domain, solid=solid)
    spec = {
        'shape': domain['shape'],
        'dx': domain['dx'],
        'speed': 5.0,
        'viscosity': 1.5e-5,
        'density': 1.225,
        'mach': 0.05,
        'collision': 'shifted-regularized-sgs-v1',
        'boundaries': ['velocity', 'open', 'periodic', 'periodic', 'wall', 'slip'],
        'solid': solid,
        'wall_links': links,
        'neutral_precursor': {
            'schema': 1,
            'experimental': True,
            'mode': 'external',
            'reference_height_m': 2.0,
            'roughness_length_m': 0.05,
        },
    }
    with pytest.raises(ValueError, match='does not support wall_links'):
        validate_neutral(spec)


def test_wall_links_validation_errors_and_checkpoint():
    domain = {'shape': [10, 10, 10], 'dx': 0.5, 'origin_world_m': [0.0, 0.0, 0.0]}
    mesh = _box_mesh([1.25, 1.25, 1.25], [3.25, 3.25, 3.25])

    # Checkpoint is invoked
    ticks = []
    links = wall_links_for_mesh(mesh, domain, checkpoint=lambda n: ticks.append(n))
    assert len(links) > 0 and len(ticks) > 0

    # Invalid solid argument types and values
    with pytest.raises(ValueError, match='nonempty collection'):
        wall_links_for_mesh(mesh, domain, solid=[])
    with pytest.raises(ValueError, match='nonempty collection'):
        wall_links_for_mesh(mesh, domain, solid='bad')
    with pytest.raises(ValueError, match='must be integers'):
        wall_links_for_mesh(mesh, domain, solid=[True])
    with pytest.raises(ValueError, match='must be integers'):
        wall_links_for_mesh(mesh, domain, solid=[3.5])
    with pytest.raises(ValueError, match='out of domain bounds'):
        wall_links_for_mesh(mesh, domain, solid=[-1])
    with pytest.raises(ValueError, match='out of domain bounds'):
        wall_links_for_mesh(mesh, domain, solid=[1000])

    # Two-cell clearance violation on supplied solid
    with pytest.raises(ValueError, match='two-cell domain clearance'):
        wall_links_for_mesh(mesh, domain, solid=[int(np.ravel_multi_index((1, 5, 5), (10, 10, 10)))])

    # Unresolvable intersection (solid site strictly outside the mesh)
    outside_site = int(np.ravel_multi_index((7, 7, 7), (10, 10, 10)))
    with pytest.raises(ValueError, match='Cannot resolve a wall intersection'):
        wall_links_for_mesh(mesh, domain, solid=[outside_site])


def test_link_fractions_no_candidates_empty_bin_and_coplanar_ray():
    verts = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    faces = np.array([[0, 1, 2]])
    # Far-away segments -> hi < 0 and lo > max_cell fast skips
    far_lo = _link_fractions(verts, faces, np.array([[5.0, 5.0, 5.0]]), np.array([[1.0, 0.0, 0.0]]))
    assert np.isinf(far_lo[0])
    far_hi = _link_fractions(verts, faces, np.array([[-5.0, -5.0, -5.0]]), np.array([[1.0, 0.0, 0.0]]))
    assert np.isinf(far_hi[0])
    # Two separated segments create an empty interior bin at (2, 2, 0) where the triangle sits -> not cand_set
    tri_mid = np.array([[2.2, 2.2, 0.0], [2.8, 2.2, 0.0], [2.2, 2.8, 0.0]])
    sep_starts = np.array([[0.0, 0.0, 0.0], [5.0, 5.0, 0.0]])
    sep_segs = np.array([[1.0, 0.0, 0.0], [1.0, 0.0, 0.0]])
    empty_bin = _link_fractions(tri_mid, faces, sep_starts, sep_segs)
    assert np.all(np.isinf(empty_bin))
    # Coplanar segment overlapping AABB -> det == 0 (not np.any(valid))
    coplanar = _link_fractions(verts, faces, np.array([[0.1, 0.1, 0.0]]), np.array([[0.5, 0.0, 0.0]]))
    assert np.isinf(coplanar[0])
