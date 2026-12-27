def validate_submission(request: Any) -> None:
    if not isinstance(request, dict) or set(request) != _KEYS:
        raise ValueError('Stationary study fields do not match the contract')
    if request['kind'] != 'stationary_study' or request['device'] != 'cpu':
        raise ValueError('Stationary studies require explicit CPU')
    case = request['case']
    if not isinstance(case, dict) or case.get('solid', []) != []:
        raise ValueError('Stationary study requires an empty-solid base case')
    allowed = {'shape', 'dx', 'spacing', 'speed', 'viscosity', 'density', 'mach', 'collision', 'boundaries', 'solid', 'origin', 'basis', 'initial_velocity', 'memory_limit_mb', 'reference_pressure'}
    if set(case) - allowed or case.get('collision', 'bgk') != 'bgk':
        raise ValueError('Stationary study supports physical uniform BGK cases only')
    for key in ('dx', 'speed', 'viscosity', 'density'):
        _number(case.get(key), key, True)
    _domain(dict(shape=case.get('shape'), dx=case.get('dx'), origin_world_m=case.get('origin', [0.0, 0.0, 0.0])))
    if case.get('basis', np.eye(3).tolist()) != np.eye(3).tolist():
        raise ValueError('Stationary study requires a world-axis-aligned domain')
    spacing = case.get('spacing', case['dx'])
    if _number(spacing, 'spacing', True) != case['dx']:
        raise ValueError('Stationary study case spacing must equal dx in world metres')
    geometry = request['geometry']
    _geometry_hash(geometry)
    if len(geometry['vertices_m']) > 26000 or len(geometry['triangles']) > 52000:
        raise ValueError('Stationary voxelization mesh budget exceeded')
    _validate_study_params(request)
    check_case(case)
