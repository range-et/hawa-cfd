def sponge_damping_profile(shape: Any, thickness: Any, sigma_max: Any, open_faces: Any) -> np.ndarray:
    if not isinstance(shape, (list, tuple)) or len(shape) != 3:
        raise ValueError('shape must be 3 ints >= 4')
    dims = []
    for dim in shape:
        if isinstance(dim, bool) or not isinstance(dim, int) or dim < 4:
            raise ValueError('shape must be 3 ints >= 4')
        dims.append(dim)
    if (
        isinstance(thickness, bool)
        or not isinstance(thickness, int)
        or thickness < 1
        or isinstance(sigma_max, bool)
        or not isinstance(sigma_max, (int, float))
        or not math.isfinite(float(sigma_max))
        or float(sigma_max) <= 0.0
        or float(sigma_max) > 1.0
    ):
        raise ValueError('thickness >= 1 and 0 < sigma_max <= 1 required')
    valid_faces = {'x-', 'x+', 'y-', 'y+', 'z-', 'z+'}
    if not isinstance(open_faces, (list, tuple, set)):
        raise ValueError('open_faces must contain valid face names')
    faces = list(open_faces)
    for face in faces:
        if not isinstance(face, str) or face not in valid_faces:
            raise ValueError('open_faces must contain valid face names')
    sigma = np.zeros(tuple(dims), dtype=np.float64)
    axis_map = {'x': 0, 'y': 1, 'z': 2}
    smax = float(sigma_max)
    for face in faces:
        axis = axis_map[face[0]]
        high = face[1] == '+'
        n_ax = dims[axis]
        width = min(int(thickness), n_ax)
        ramp = np.zeros(n_ax, dtype=np.float64)
        for k in range(width):
            d = (width - k) / float(width)
            idx = (n_ax - 1 - k) if high else k
            ramp[idx] = smax * (d * d)
        bshape = [1, 1, 1]
        bshape[axis] = n_ax
        sigma = np.maximum(sigma, ramp.reshape(bshape))
    return sigma
