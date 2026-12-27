def attach(path: Any, spec: Dict[str, Any]) -> Dict[str, Any]:
    from hawa import boundary_series
    from hawa.plugin import check_case

    if file_schema(path) == boundary_series.SCHEMA:
        return boundary_series.attach(path, spec)

    sha = digest(path)
    times, velocity, meta = read(path, sha, allow_wall_zero=bool(spec.get('boundary_set')))

    if grid_key(spec) != meta['grid']:
        raise ValueError('Boundary dataset belongs to a different child grid')

    maximum = float(np.linalg.norm(velocity, axis=1).max()) * spec.get('mach', 0.05) / spec['speed']
    if maximum > 0.15:
        raise ValueError('Imported velocity exceeds child lattice Mach 0.15; revise physical scaling')

    result = copy.deepcopy(spec)
    if result.get('boundary_set'):
        patches = result['boundary_set'].get('patches', [])
        inlet = next((p for p in patches if p.get('face') == 'x-'), None)
        if inlet is None or inlet.get('condition', {}).get('type') != 'velocity':
            raise ValueError('BoundarySeries v1 attaches only to a velocity X- patch')
        inlet['condition']['profile'] = 'mapped'

    result['boundary_field'] = {
        'path': str(Path(path).resolve()),
        'sha256': sha,
        'end_time': float(times[-1]),
        'grid': meta['grid']
    }

    check_case(result)
    return {
        'case': result,
        'report': {
            'frames': len(times),
            'duration_seconds': float(times[-1]),
            'max_imported_lattice_mach': maximum,
            'source': meta['source'],
            'quality': meta['quality']
        }
    }
