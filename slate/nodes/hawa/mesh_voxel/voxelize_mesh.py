def voxelize_mesh(geometry: Any, domain: Any, checkpoint: Any = None) -> List[int]:
    shape, dx, origin = _domain(domain)
    vertices, faces = _validate_mesh(geometry, shape, dx, origin)
    ys = origin[1] + np.arange(shape[1]) * dx
    zs = origin[2] + np.arange(shape[2]) * dx
    eps = dx * 1e-8
    pairs = [(j, k) for j in range(shape[1]) for k in range(shape[2])
             if vertices[:, 1].min() - eps <= ys[j] <= vertices[:, 1].max() + eps
             and vertices[:, 2].min() - eps <= zs[k] <= vertices[:, 2].max() + eps]
    if not pairs:
        raise ValueError('mesh is unresolved on this grid')
    intersections = _cast_x_rays(vertices, faces, pairs, ys, zs, dx, checkpoint)
    mask = np.zeros(shape, dtype=bool)
    xs = origin[0] + np.arange(shape[0]) * dx
    for (j, k), crossings in zip(pairs, intersections):
        if not crossings:
            continue
        crossings.sort()
        winding = 0
        last = None
        groups = []
        i = 0
        while i < len(crossings):
            group = [crossings[i]]
            i += 1
            while i < len(crossings) and abs(crossings[i][0] - group[-1][0]) <= eps:
                group.append(crossings[i])
                i += 1
            groups.append(group)
        for group in groups:
            x = group[0][0]
            sign = sum(s for _, s in group)
            if winding:
                mask[:, j, k] |= (xs >= last - eps) & (xs <= x + eps)
            mask[:, j, k] |= np.abs(xs - x) <= eps
            winding -= int(np.sign(sign))
            last = x
        if winding:
            raise ValueError('mesh ray did not close; repair geometry before voxelization')
    solid = np.flatnonzero(mask).tolist()
    if not solid:
        raise ValueError('mesh is unresolved on this grid')
    return solid
