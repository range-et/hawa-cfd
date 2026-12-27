def _link_fractions(
    vertices: np.ndarray,
    faces: np.ndarray,
    starts: np.ndarray,
    segments: np.ndarray,
    checkpoint: Any = None,
) -> np.ndarray:
    bins, grid_origin, inv_cell, pad, max_cell, seg_len = _bin_segments(starts, segments)
    nearest = np.full(len(starts), np.inf, dtype=float)
    for face in faces:
        if checkpoint is not None:
            checkpoint(0)
        a, b, c = vertices[face[0]], vertices[face[1]], vertices[face[2]]
        tmin = np.minimum(np.minimum(a, b), c) - pad
        tmax = np.maximum(np.maximum(a, b), c) + pad
        lo = np.floor((tmin - grid_origin) * inv_cell).astype(int)
        hi = np.floor((tmax - grid_origin) * inv_cell).astype(int)
        if np.any(hi < 0) or np.any(lo > max_cell):
            continue
        lo = np.maximum(lo, 0)
        hi = np.minimum(hi, max_cell)
        cand_set = set()
        for ix in range(int(lo[0]), int(hi[0]) + 1):
            for iy in range(int(lo[1]), int(hi[1]) + 1):
                for iz in range(int(lo[2]), int(hi[2]) + 1):
                    bucket = bins.get((ix, iy, iz))
                    if bucket is not None:
                        cand_set.update(bucket)
        if not cand_set:
            continue
        cand = np.fromiter(cand_set, dtype=int)
        e1 = b - a
        e2 = c - a
        seg = segments[cand]
        h = np.cross(seg, e2)
        det = np.einsum('ij,j->i', h, e1)
        scale = float(np.linalg.norm(e1) * np.linalg.norm(e2)) * seg_len[cand]
        valid = np.abs(det) > 1e-12 * scale
        if not np.any(valid):
            continue
        cand_v = cand[valid]
        inv = 1.0 / det[valid]
        s = starts[cand_v] - a
        u = inv * np.einsum('ij,ij->i', s, h[valid])
        q_vec = np.cross(s, e1)
        v = inv * np.einsum('ij,ij->i', seg[valid], q_vec)
        t = inv * np.einsum('ij,j->i', q_vec, e2)
        hit = (u >= -1e-8) & (v >= -1e-8) & (u + v <= 1.0 + 1e-8) & (t >= -1e-8) & (t <= 1.0 + 1e-8)
        if np.any(hit):
            idx = cand_v[hit]
            nearest[idx] = np.minimum(nearest[idx], np.clip(t[hit], 0.0, 1.0))
    return nearest
