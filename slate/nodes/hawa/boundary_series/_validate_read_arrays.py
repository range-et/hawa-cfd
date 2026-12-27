def _validate_read_arrays(arrays: Dict[str, Any], meta: Dict[str, Any]) -> None:
    import math
    g_meta = meta.get('grid', {})
    n = g_meta.get('shape', [])
    if len(n) != 3 or any(type(v) is not int or v < 3 for v in n) or math.prod(n) > 2000000:
        raise ValueError('Invalid boundary grid')
    times = arrays['times']
    if not (times.ndim == 1 and 2 <= len(times) <= 1000 and np.isfinite(times).all() and times[0] == 0 and not np.any(np.diff(times) <= 0)):
        raise ValueError('Boundary times must start at zero and strictly increase; 2..1000 frames')
    indices = arrays['indices']
    m = len(indices)
    if not (indices.shape == (m, 3) and np.issubdtype(indices.dtype, np.integer) and not np.any(indices < 0) and not np.any(indices >= n)):
        raise ValueError('Invalid boundary indices')
    faces = meta.get('faces', [])
    if not (faces and len(set(faces)) == len(faces) and all(f in FACES for f in faces)):
        raise ValueError('Invalid mapped faces')
    pseudo = dict(shape=n, dx=g_meta.get('dx_m', 0), origin=g_meta.get('origin_m'), basis=g_meta.get('basis'))
    expected, _ = layout(pseudo, faces)
    if not np.array_equal(indices, expected):
        raise ValueError('Boundary indices must exactly cover the selected faces')
    shapes = dict(solid=(m,), velocity=(len(times), 3, m), pressure=(len(times), m),
                  initial_velocity=(3, *n), initial_pressure=tuple(n), world_m=(m, 3))
    if 'strain_rate' in arrays or 'initial_strain_rate' in arrays:
        shapes.update(strain_rate=(len(times), 3, 3, m), initial_strain_rate=(3, 3, *n))
    if 'initial_wall_velocity' in arrays:
        shapes['initial_wall_velocity'] = (3, *n[:2])
    for name, shape in shapes.items():
        if name not in arrays or arrays[name].shape != shape or not np.isfinite(arrays[name]).all():
            raise ValueError('Invalid boundary ' + name + ' shape or values')
    if arrays['solid'].dtype != bool:
        raise ValueError('Boundary solid mask must be boolean')
    o, b, dx = geometry(pseudo)
    if not np.allclose(arrays['world_m'], o + indices @ b * dx, rtol=0, atol=1e-9 * max(1.0, dx)):
        raise ValueError('Boundary world coordinates do not match grid')
