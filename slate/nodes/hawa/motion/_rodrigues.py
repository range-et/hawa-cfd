def _rodrigues(axis: np.ndarray, angle: float) -> np.ndarray:
    if angle == 0.0:
        return np.eye(3)
    x, y, z = axis
    K = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])
    return np.eye(3) + math.sin(angle) * K + (1.0 - math.cos(angle)) * (K @ K)
