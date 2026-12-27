def tetra_value(lo: np.ndarray, hi: np.ndarray, corners: np.ndarray, points: np.ndarray) -> np.ndarray:
    t = np.clip((points - lo) / (hi - lo), 0, 1)
    rows = np.arange(len(t))
    bits = np.zeros(t.shape, int)
    value = previous = corners[0]
    for axis in np.argsort(-t, axis=1, kind='stable').T:
        bits[rows, axis] = 1
        current = corners[CORNER[tuple(bits.T)]]
        value = value + t[rows, axis] * (current - previous)
        previous = current
    return value
