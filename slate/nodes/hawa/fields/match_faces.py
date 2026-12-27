def match_faces(axes: List[np.ndarray], values: np.ndarray, corners: np.ndarray, corner_valid: np.ndarray) -> np.ndarray:
    import itertools
    lo = np.array([a[0] for a in axes], float)
    hi = np.array([a[-1] for a in axes], float)
    points = np.stack(np.meshgrid(*axes, indexing='ij'), -1)
    out = values.copy()
    
    for axis in range(3):
        others = [a for a in range(3) if a != axis]
        for sides in itertools.product((0, 1), repeat=2):
            edge = (CUBE[:, others[0]] == sides[0]) & (CUBE[:, others[1]] == sides[1])
            if corner_valid[edge].all():
                index = [slice(None)] * 3
                index[others[0]] = -sides[0]
                index[others[1]] = -sides[1]
                out[tuple(index)] = tetra_value(lo, hi, corners, points[tuple(index)].reshape(-1, 3)).reshape(out[tuple(index)].shape)
    
    for axis in range(3):
        for side in (0, 1):
            face = CUBE[:, axis] == side
            if corner_valid[face].all():
                index = [slice(None)] * 3
                index[axis] = -side
                out[tuple(index)] = tetra_value(lo, hi, corners, points[tuple(index)].reshape(-1, 3)).reshape(out[tuple(index)].shape)
    
    return out
