def finite_vectors(values: Any, count: int) -> np.ndarray:
    raw = np.asarray(values, dtype=object)
    if raw.shape != (count, 3):
        raise ValueError('Require finite numeric vectors without coercion')
    if any(isinstance(v, (bool, np.bool_)) or not isinstance(v, numbers.Real) for v in raw.flat):
        raise ValueError('Require finite numeric vectors without coercion')
    array = np.asarray(raw, dtype=float)
    if not np.isfinite(array).all():
        raise ValueError('Require finite numeric vectors')
    return array
