def validate_bodies(spec: Dict[str, Any]) -> None:
    bodies = spec.get('moving_bodies', [])
    if not isinstance(bodies, list) or not (1 <= len(bodies) <= 4):
        raise ValueError('Use one to four moving bodies')
    if spec.get('collision', 'bgk') != 'bgk' or spec.get('wall_links') or 'refinement_lower' in spec:
        raise ValueError('Moving bodies require uniform BGK without stationary curved links or refinement')
    if np.prod(spec['shape']) > 150000:
        raise ValueError('Experimental moving domains are limited to 150000 cells')
    ids = set()
    for idx, body in enumerate(bodies):
        check(Body, body, f'Moving body {idx + 1}')
        if body['id'] in ids:
            raise ValueError('Body IDs must be unique')
        ids.add(body['id'])
        g = body['geometry']
        if g['type'] == 'sdf':
            grid = np.asarray(g['values']).reshape(g['shape'])
            if not np.any(grid < 0.0):
                raise ValueError('SDF requires a resolved interior')
            if any(np.any(np.take(grid, side, axis=axis) <= 0.0) for axis in range(3) for side in (0, -1)):
                raise ValueError('SDF needs a positive exterior padding layer')
        if (spec['speed'] + speed_bound(body)) * spec.get('mach', 0.05) / spec['speed'] > 0.15:
            raise ValueError('Inlet plus maximum wall speed exceeds lattice Mach 0.15; reduce lattice Mach or motion speed')
