def adapt_case_to_lbm(case: Any, method: Any = 'lbm-bgk', mach: Any = 0.05) -> Dict[str, Any]:
    # Validate physical case
    c = validate_physical_case(case)
    
    # Validate method (wired via Session and make_v06_session)
    method_to_collision = {
        'lbm-bgk': 'bgk',
        'lbm-trt': 'trt',
        'lbm-regularized': 'regularized',
        'lbm-mrt': 'mrt-v1',
        'lbm-vandriest': 'vandriest-v1',
    }
    if method not in method_to_collision:
        raise ValueError('Unsupported LBM method')
    
    # Validate mach
    if isinstance(mach, bool) or not isinstance(mach, (int, float)):
        raise ValueError('mach must be in (0, 0.2]')
    if not (0.0 < mach <= 0.2) or not math.isfinite(mach):
        raise ValueError('mach must be in (0, 0.2]')
    
    # Reject any enabled physics flag that this stationary LBM adapter cannot describe
    physics_flags = c.get('physics_flags', {})
    for flag in sorted(physics_flags.keys()):
        if physics_flags.get(flag, False):
            raise ValueError(f'Unsupported LBM physics: {flag}')
    
    # Reject pressure in boundaries
    if 'pressure' in c['boundaries']:
        raise ValueError('Use outlet or boundary_set for pressure faces in LBM')
    
    # Compute shape
    shape = [max(4, int(round(s / c['domain']['dx_m'])) + 1) for s in c['domain']['size_m']]
    
    collision = method_to_collision[method]
    
    return {
        'method': method,
        'collision': collision,
        'shape': shape,
        'dx': float(c['domain']['dx_m']),
        'origin_world_m': list(c['domain']['origin_m']),
        'speed': float(c['fluid']['speed_m_s']),
        'viscosity': float(c['fluid']['viscosity_m2_s']),
        'density': float(c['fluid']['density_kg_m3']),
        'mach': float(mach),
        'boundaries': list(c['boundaries']),
        'probes_m': list(c.get('probes_m', []))
    }
