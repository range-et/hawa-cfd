def submerged_rudder_example_spec(dx_m: Any = 0.05, speed_m_s: Any = 2.0) -> Dict[str, Any]:
    # Validate inputs
    for name, val in [('dx_m', dx_m), ('speed_m_s', speed_m_s)]:
        if isinstance(val, bool) or not isinstance(val, (int, float)) or val <= 0 or not math.isfinite(val):
            raise ValueError('dx_m and speed_m_s must be positive finite numbers')
    
    # Compute shape
    shape = [max(8, int(round(s / float(dx_m))) + 1) for s in (2.0, 1.0, 0.8)]
    
    return {
        'name': 'submerged-rudder-onboarding',
        'shape': shape,
        'dx': float(dx_m),
        'origin_world_m': [-0.5, -0.5, -0.4],
        'speed': float(speed_m_s),
        'viscosity': 0.005,
        'density': 998.0,
        'mach': 0.05,
        'collision': 'regularized',
        'boundaries': ['inlet', 'outlet', 'slip', 'slip', 'slip', 'slip'],
        'vector_slice': {
            'axis': 2,
            'index': shape[2] // 2,
            'stride': 2,
            'projection': 'in-plane'
        },
        'limits': 'Fully submerged single-phase water fin demo at synthetic viscosity; no free surface, waves, or cavitation.'
    }
