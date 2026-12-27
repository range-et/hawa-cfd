def _segment_hits_triangle(p0: np.ndarray, direction: np.ndarray, v0: np.ndarray, v1: np.ndarray, v2: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    edge1 = v1 - v0
    edge2 = v2 - v0
    pvec = np.cross(direction, edge2)
    det = np.einsum('ij,j->i', pvec, edge1)
    valid = np.abs(det) > eps
    if not np.any(valid):
        return valid
    safe_det = np.where(valid, det, 1.0)
    tvec = p0 - v0
    u = np.einsum('ij,ij->i', tvec, pvec) / safe_det
    qvec = np.cross(tvec, edge1)
    v = np.einsum('ij,ij->i', direction, qvec) / safe_det
    t = np.einsum('ij,j->i', qvec, edge2) / safe_det
    tol = 1e-11
    return valid & (u >= -tol) & (v >= -tol) & (u + v <= 1.0 + tol) & (t >= -tol) & (t <= 1.0 + tol)
