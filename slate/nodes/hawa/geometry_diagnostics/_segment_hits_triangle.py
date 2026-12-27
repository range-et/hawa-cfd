def _segment_hits_triangle(p0: np.ndarray, direction: np.ndarray, v0: np.ndarray, v1: np.ndarray, v2: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    return _segment_triangle_crossings(p0, direction, v0, v1, v2, eps)[0]
