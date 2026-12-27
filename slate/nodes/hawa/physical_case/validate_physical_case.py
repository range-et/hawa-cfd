def validate_physical_case(case: Any) -> Dict[str, Any]:
    if not isinstance(case, dict) or case.get('schema') != 'hawa-physical-case-1':
        raise ValueError('Expected hawa-physical-case-1 dict')
    
    allowed_keys = {'schema', 'name', 'domain', 'fluid', 'boundaries', 'probes_m', 'physics_flags'}
    unknown_keys = set(case.keys()) - allowed_keys
    if unknown_keys:
        raise ValueError('Unknown physical case keys')
    
    # Validate domain
    d = case.get('domain', {})
    if not isinstance(d, dict) or set(d.keys()) != {'origin_m', 'size_m', 'dx_m'}:
        raise ValueError('Invalid physical domain')
    dx = d['dx_m']
    if isinstance(dx, bool) or not isinstance(dx, (int, float)) or not math.isfinite(dx) or dx <= 0:
        raise ValueError('Invalid physical domain')
    d_out = {
        'origin_m': _check_vec3(d['origin_m'], False, 'Invalid physical domain'),
        'size_m': _check_vec3(d['size_m'], True, 'Invalid physical domain'),
        'dx_m': float(dx),
    }

    # Validate fluid
    f = case.get('fluid', {})
    if not isinstance(f, dict) or set(f.keys()) != {'density_kg_m3', 'viscosity_m2_s', 'speed_m_s'}:
        raise ValueError('Invalid fluid properties')
    f_out = {}
    for key in f:
        val = f[key]
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val <= 0:
            raise ValueError('Invalid fluid properties')
        f_out[key] = float(val)

    # Validate boundaries
    b = case.get('boundaries', [])
    valid_boundaries = {'inlet', 'outlet', 'wall', 'slip', 'periodic', 'pressure'}
    if not isinstance(b, list) or len(b) != 6 or not all(isinstance(x, str) and x in valid_boundaries for x in b):
        raise ValueError('Six valid boundary face types required')

    # Validate probes_m
    p = case.get('probes_m', [])
    if not isinstance(p, list):
        raise ValueError('probes_m must be finite 3D coordinates')
    p_out = [_check_vec3(probe, False, 'probes_m must be finite 3D coordinates') for probe in p]

    # Validate physics_flags
    pf = case.get('physics_flags', {})
    if not isinstance(pf, dict) or not all(isinstance(v, bool) for v in pf.values()):
        raise ValueError('physics_flags must map names to booleans')

    # Build normalized copy with defaults
    return {
        'schema': case['schema'],
        'name': case.get('name', ''),
        'domain': d_out,
        'fluid': f_out,
        'boundaries': list(b),
        'probes_m': p_out,
        'physics_flags': dict(pf),
    }
