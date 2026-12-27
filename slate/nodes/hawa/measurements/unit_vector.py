def unit_vector(value: Any) -> np.ndarray:
    v = finite_vectors([value], 1)[0]
    if not np.isclose(np.linalg.norm(v), 1.0, rtol=0.0, atol=1e-10):
        raise ValueError('Axis must be a unit vector')
    return np.asarray(v, dtype=float)
