def bundle_from_hawa_spec(
    case_id: str,
    description: str,
    spec: Any,
    probes: Any,
    pressure_pairs: Any,
    mesh: Any,
    dimensions: int = 2,
    domain_origin_m: Any = (0.0, 0.0, 0.0),
    provenance: Any = None
) -> Dict[str, Any]:
    if not isinstance(spec, dict):
        raise ValueError('Hawa spec must be a dictionary')
    for key in _UNSUPPORTED_SPEC_KEYS:
        if spec.get(key):
            raise ValueError('Unsupported Hawa feature for OpenFOAM handoff: ' + key)
    collision = spec.get('collision', 'bgk')
    if collision not in ('bgk', 'trt', 'regularized'):
        raise ValueError('OpenFOAM handoff supports laminar collision models only (bgk, trt, regularized)')
    bset = spec.get('boundary_set')
    if not isinstance(bset, dict) or bset.get('schema') != 1:
        raise ValueError('Hawa spec must provide a schema 1 boundary_set')
    shape = spec.get('shape')
    if not isinstance(shape, (list, tuple)) or len(shape) != 3:
        raise ValueError('Hawa spec requires a 3-integer shape with at least 3 nodes per axis')
    for n in shape:
        if type(n) is not int or n < 3:
            raise ValueError('Hawa spec requires a 3-integer shape with at least 3 nodes per axis')
    dx = spec.get('dx')
    if not isinstance(dx, (int, float)) or type(dx) is bool or not math.isfinite(dx) or dx <= 0:
        raise ValueError('Hawa spec requires a finite positive dx')
    patches = _hawa_spec_patches(bset)
    size = [float((shape[i] - 1) * dx) for i in range(3)]
    payload = {
        'schema': SCHEMA,
        'case_id': case_id,
        'description': description,
        'dimensions': dimensions,
        'domain_origin_m': [float(v) for v in domain_origin_m],
        'domain_size_m': size,
        'density_kg_m3': float(spec.get('density', 1.225)),
        'kinematic_viscosity_m2_s': float(spec['viscosity']),
        'reference_speed_m_s': float(spec['speed']),
        'reference_length_m': float(size[1]),
        'initial_velocity_m_s': [float(v) for v in spec.get('initial_velocity', [0.0, 0.0, 0.0])],
        'pressure_reference_pa': 0.0,
        'boundaries': patches,
        'probes': probes,
        'pressure_pairs': pressure_pairs,
        'mesh': mesh,
        'provenance': dict(provenance or {})
    }
    validate_bundle(payload)
    return payload
