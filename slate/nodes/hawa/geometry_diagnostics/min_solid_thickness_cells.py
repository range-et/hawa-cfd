def min_solid_thickness_cells(solid: np.ndarray) -> int:
    if not isinstance(solid, np.ndarray) or solid.ndim != 3 or solid.dtype != bool:
        raise ValueError('solid must be a 3D boolean array')
    if not np.any(solid):
        return 0
    best = max(solid.shape)
    for axis in range(3):
        moved = np.moveaxis(solid, axis, -1).reshape(-1, solid.shape[axis])
        padded = np.pad(moved, ((0, 0), (1, 1)), constant_values=False)
        starts = np.flatnonzero(padded[:, 1:-1] & ~padded[:, :-2])
        ends = np.flatnonzero(padded[:, 1:-1] & ~padded[:, 2:])
        best = min(best, int((ends - starts + 1).min()))
    return best
