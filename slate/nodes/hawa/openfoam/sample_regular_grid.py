def sample_regular_grid(velocity: Any, pressure: Any, axes: Any, probe_locations: Any, solid: Any = None) -> List[Tuple[List[float], float]]:
    u = np.asarray(velocity, float)
    p = np.asarray(pressure, float)
    ndim = p.ndim
    if ndim not in (2, 3):
        raise ValueError('Velocity, pressure, and axes dimensions must match (2D or 3D)')
    if u.shape != (ndim, *p.shape):
        raise ValueError('Velocity, pressure, and axes dimensions must match (2D or 3D)')
    if len(axes) != ndim:
        raise ValueError('Velocity, pressure, and axes dimensions must match (2D or 3D)')
    
    axis_arrays = [np.asarray(a, float) for a in axes]
    for a, n in zip(axis_arrays, p.shape):
        if a.shape != (n,) or n < 2 or not np.all(np.diff(a) > 0.0):
            raise ValueError('Grid axes must be strictly increasing 1D arrays matching field shape')
    
    solid_mask = None if solid is None else np.asarray(solid, bool)
    if solid_mask is not None and solid_mask.shape != p.shape:
        raise ValueError('Solid mask shape must match pressure field shape')
    
    return [_interp_grid_point(u, p, axis_arrays, solid_mask, ndim, loc) for loc in probe_locations]
