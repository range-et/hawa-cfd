def drone_part_example_spec(dx_m: Any = 0.02, speed_m_s: Any = 8.0) -> Dict[str, Any]:
    # Validate inputs
    for name, val in [('dx_m', dx_m), ('speed_m_s', speed_m_s)]:
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            raise ValueError('dx_m and speed_m_s must be positive finite numbers')
        if not (val > 0 and math.isfinite(val)):
            raise ValueError('dx_m and speed_m_s must be positive finite numbers')
    
    # Compute shape
    dims = [0.8, 0.4, 0.4]
    shape = [max(8, int(round(s / float(dx_m))) + 1) for s in dims]
    
    return {
        'name': 'drone-arm-onboarding',
        'shape': shape,
        'dx': float(dx_m),
        'origin_world_m': [-0.2, -0.2, -0.2],
        'speed': float(speed_m_s),
        'viscosity': 0.01,
        'density': 1.225,
        'mach': 0.05,
        'collision': 'regularized',
        'boundaries': ['inlet', 'outlet', 'slip', 'slip', 'slip', 'slip'],
        'vector_slice': {'axis': 1, 'index': shape[1] // 2, 'stride': 2, 'projection': 'in-plane'},
        'limits': 'Stationary single-part airframe demo at synthetic eddy viscosity; no spinning rotors or validated thrust prediction.'
    }
