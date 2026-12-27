def _check_case_boundaries(spec: Any, shape: Any, speed: float, mach: float, neutral: bool) -> bool:
    from hawa.boundary_data import grid_key as _grid_key
    import hawa.boundary_data as _bd

    general = _check_boundary_faces(spec, speed, mach, neutral)
    boundaries = spec.get('boundaries', ['inlet', 'outlet', 'periodic', 'periodic', 'wall', 'slip'])
    solid = spec.get('solid', [])
    if solid:
        if not all(isinstance(i, int) and 0 <= i < math.prod(shape) for i in solid):
            raise ValueError('Solid indices are outside the lattice')
        if not general:
            ix = np.asarray(solid) // (shape[1] * shape[2])
            if np.any((ix == 0) | (ix == shape[0] - 1)):
                raise ValueError('Obstacles intersect the inlet or outlet; enlarge the domain')
    if spec.get('moving_bodies'):
        from hawa.motion import validate_bodies
        validate_bodies(spec)
    if spec.get('boundary_field'):
        if spec.get('moving_bodies') or spec.get('refinement_lower'):
            raise ValueError('Boundary fields currently support stationary uniform grids only')
        if not general and boundaries[2:] != ['periodic'] * 4:
            raise ValueError('Mapped inlet MVP requires periodic transverse faces; wall/open-edge intersections are not yet supported')
        if not general and any(int(link[1]) // (shape[1] * shape[2]) == 0 for link in spec.get('wall_links', [])):
            raise ValueError('Curved wall overlaps the legacy mapped inlet; add clearance')
        ref = spec['boundary_field']
        if not (ref.get('grid') == _grid_key(spec) and isinstance(ref.get('sha256'), str) and len(ref['sha256']) == 64):
            raise ValueError('Import boundary data for this child grid before solving')
        if not (math.isfinite(ref.get('end_time', float('nan'))) and ref['end_time'] > 0):
            raise ValueError('Boundary field requires positive finite time coverage')
    return general
