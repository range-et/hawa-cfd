def _validate_edge_compatibility(spec: Dict[str, Any], cs: List[Dict[str, Any]], owner: np.ndarray) -> None:
    shape = tuple(spec['shape'])
    for face, c in enumerate(cs):
        if c['type'] not in ('velocity', 'wall', 'open'):
            continue
        if c.get('profile') == 'mapped':
            from hawa.boundary_data import read
            _, values, _ = read(spec['boundary_field']['path'], spec['boundary_field']['sha256'], allow_wall_zero=True)
            if np.any(values[:, 0, owner[0] == face] < 0):
                raise ValueError('Mapped fluid inflow cannot reverse; open series are not supported')
        else:
            values = velocity_plane(spec, face, c)[None]
        tangents = [a for a in range(3) if a != face // 2]
        for other, wall in enumerate(cs):
            if other // 2 == face // 2 or wall['type'] not in ('wall', 'slip'):
                continue
            edge = [slice(None)] * 4
            edge[2 + tangents.index(other // 2)] = -1 if other % 2 else 0
            v = values[tuple(edge)]
            expected = np.asarray(wall.get('velocity', [0.0, 0.0, 0.0]))[None, :, None]
            tol = 5e-6 * spec['speed'] if c.get('profile') == 'mapped' else 1e-8
            if wall['type'] == 'wall' and not np.allclose(v, expected, atol=tol, rtol=0):
                raise ValueError('Velocity must match the wall at shared edge nodes; use a compatible profile')
            if wall['type'] == 'slip' and np.any(np.abs(v[:, other // 2]) > tol):
                raise ValueError('Velocity must have zero normal component at a slip edge')
