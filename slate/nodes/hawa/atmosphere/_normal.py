def _normal(value: Any) -> np.ndarray:
    n = np.asarray(value, dtype=float)
    if n.shape != (3,):
        raise ValueError('Surface normal must be a finite unit vector')
    if not np.all(np.isfinite(n)):
        raise ValueError('Surface normal must be a finite unit vector')
    if not np.isclose(np.linalg.norm(n), 1.0, rtol=0, atol=1e-10):
        raise ValueError('Surface normal must be a finite unit vector')
    return n
