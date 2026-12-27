def _segment_triangle_crossings(p0: np.ndarray, direction: np.ndarray, v0: np.ndarray, v1: np.ndarray, v2: np.ndarray, eps: float = 1e-12) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    edge1 = v1 - v0
    edge2 = v2 - v0
    normal_norm = float(np.linalg.norm(np.cross(edge1, edge2)))
    if normal_norm == 0.0:
        n = len(direction)
        return np.zeros(n, dtype=bool), np.zeros(n, dtype=float), np.zeros(n, dtype=np.int8)
    pvec = np.cross(direction, edge2)
    det = np.einsum('ij,j->i', pvec, edge1)
    scale = np.linalg.norm(direction, axis=1) * normal_norm
    valid = np.abs(det) > eps * scale
    if not np.any(valid):
        return valid, np.zeros(len(det), dtype=float), np.zeros(len(det), dtype=np.int8)
    safe_det = np.where(valid, det, 1.0)
    tvec = p0 - v0
    u = np.einsum('ij,ij->i', tvec, pvec) / safe_det
    qvec = np.cross(tvec, edge1)
    v = np.einsum('ij,ij->i', direction, qvec) / safe_det
    t = np.einsum('ij,j->i', qvec, edge2) / safe_det
    tol = 1e-11
    hits = valid & (u >= -tol) & (v >= -tol) & (u + v <= 1.0 + tol) & (t >= -tol) & (t <= 1.0 + tol)
    signs = np.where(det > 0.0, 1, -1).astype(np.int8)
    return hits, t, signs
