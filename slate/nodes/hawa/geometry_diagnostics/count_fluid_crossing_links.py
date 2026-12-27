def count_fluid_crossing_links(geometry: Any, domain: Any, solid_mask: Any = None) -> int:
    shape, dx, origin = _domain(domain)
    vertices, faces = _validate_mesh(geometry, shape, dx, origin)
    verts_lu = (vertices - origin) / dx
    fluid = ~_resolve_solid_mask(solid_mask, shape)
    nx, ny, nz = shape
    upper = np.array([nx - 2, ny - 2, nz - 2], dtype=int)
    link_state: Dict[Tuple[int, int], Tuple[float, float, int]] = {}
    for face in faces:
        tri = verts_lu[face]
        lo = np.maximum(1, np.floor(tri.min(0)).astype(int) - 1)
        hi = np.minimum(upper, np.ceil(tri.max(0)).astype(int) + 1)
        ix0, ix1 = int(lo[0]), int(hi[0]) + 1
        iy0, iy1 = int(lo[1]), int(hi[1]) + 1
        iz0, iz1 = int(lo[2]), int(hi[2]) + 1
        for ox, oy, oz in D3Q19_HALF_OFFSETS:
            sub = fluid[ix0:ix1, iy0:iy1, iz0:iz1] & fluid[ix0 + ox:ix1 + ox, iy0 + oy:iy1 + oy, iz0 + oz:iz1 + oz]
            ii, jj, kk = np.nonzero(sub)
            if not len(ii):
                continue
            ai, aj, ak = ii + ix0, jj + iy0, kk + iz0
            p0 = np.column_stack((ai, aj, ak)).astype(float)
            dir_vec = np.broadcast_to(np.array([float(ox), float(oy), float(oz)]), p0.shape)
            hits, t_vals, signs = _segment_triangle_crossings(p0, dir_vec, tri[0], tri[1], tri[2])
            if not np.any(hits):
                continue
            flat_a = (ai[hits] * ny + aj[hits]) * nz + ak[hits]
            flat_b = ((ai[hits] + ox) * ny + (aj[hits] + oy)) * nz + (ak[hits] + oz)
            for fa, fb, tv, sv in zip(flat_a.tolist(), flat_b.tolist(), t_vals[hits].tolist(), signs[hits].tolist()):
                bit = 1 if sv > 0 else 2
                prev = link_state.get((fa, fb))
                if prev is None:
                    link_state[(fa, fb)] = (tv, tv, bit)
                else:
                    link_state[(fa, fb)] = (tv if tv < prev[0] else prev[0], tv if tv > prev[1] else prev[1], prev[2] | bit)
    return sum(1 for lo_t, hi_t, mask in link_state.values() if _link_has_interior_crossing(lo_t, hi_t, mask))
