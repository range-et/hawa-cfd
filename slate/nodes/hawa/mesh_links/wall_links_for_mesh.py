def wall_links_for_mesh(
    geometry: Any,
    domain: Any,
    solid: Any = None,
    checkpoint: Any = None,
) -> List[List[Any]]:
    shape, dx, origin = _domain(domain)
    vertices, faces = _validate_mesh(geometry, shape, dx, origin)
    if solid is None:
        solid_list = voxelize_mesh(geometry, domain, checkpoint=checkpoint)
    else:
        n_total = int(np.prod(shape))
        if not isinstance(solid, (list, tuple, set, np.ndarray)) or len(solid) == 0:
            raise ValueError('solid must be a nonempty collection of flat lattice indices')
        if any(isinstance(s, bool) or not isinstance(s, (int, np.integer)) for s in solid):
            raise ValueError('solid indices must be integers')
        solid_list = sorted({int(s) for s in solid})
        if solid_list[0] < 0 or solid_list[-1] >= n_total:
            raise ValueError('solid indices out of domain bounds')
    occupied = set(solid_list)
    ny, nz = shape[1], shape[2]
    dirs: List[int] = []
    fluid_indices: List[int] = []
    starts_list: List[np.ndarray] = []
    segments_list: List[np.ndarray] = []
    for site in solid_list:
        if checkpoint is not None:
            checkpoint(0)
        cx = site // (ny * nz)
        cy = (site // nz) % ny
        cz = site % nz
        if cx < 2 or cx >= shape[0] - 2 or cy < 2 or cy >= ny - 2 or cz < 2 or cz >= nz - 2:
            raise ValueError('Curved walls require two-cell domain clearance')
        for dir_offset, e in enumerate(_D3Q19_DIRECTIONS):
            fx, fy, fz = cx - int(e[0]), cy - int(e[1]), cz - int(e[2])
            f_idx = (fx * ny + fy) * nz + fz
            if f_idx in occupied:
                continue
            dirs.append(dir_offset + 1)
            fluid_indices.append(f_idx)
            starts_list.append(origin + np.array([fx, fy, fz], dtype=float) * dx)
            segments_list.append(e.astype(float) * dx)
    starts = np.asarray(starts_list, dtype=float)
    segments = np.asarray(segments_list, dtype=float)
    fractions = _link_fractions(vertices, faces, starts, segments, checkpoint=checkpoint)
    if not np.all(np.isfinite(fractions)) or np.any(fractions <= 0.0):
        raise ValueError(
            'Cannot resolve a wall intersection. Refine the mesh/grid or shift the domain origin slightly.'
        )
    return [
        [d, idx, float(q)]
        for d, idx, q in zip(dirs, fluid_indices, fractions)
    ]
