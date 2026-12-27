def resolve_solver_defaults(dx: Any, speed: Any, viscosity: Any, has_solid: Any = False, requested_collision: Any = 'auto', mach: Any = None) -> Dict[str, Any]:
    for val in (dx, speed, viscosity):
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)) or float(val) <= 0.0:
            raise ValueError('dx, speed, and viscosity must be positive finite numbers')
    if mach is not None:
        if isinstance(mach, bool) or not isinstance(mach, (int, float)) or not math.isfinite(float(mach)) or not (0.0 < float(mach) <= 0.2):
            raise ValueError('mach must be in (0, 0.2]')
    if not isinstance(has_solid, bool):
        raise ValueError('has_solid must be a bool')
    if not isinstance(requested_collision, str):
        raise ValueError('Unsupported collision model')
    req = requested_collision.strip().lower()
    valid_explicit = ('bgk', 'trt', 'regularized', 'smagorinsky', 'smagorinsky-v1')
    if req != 'auto' and req not in valid_explicit:
        raise ValueError('Unsupported collision model')
    re_cell = float(speed) * float(dx) / float(viscosity)
    eff_mach = 0.05 if mach is None else float(mach)
    tau_est = 0.5 + (math.sqrt(3.0) * eff_mach) / max(re_cell, 1e-12)
    if req == 'auto':
        if re_cell <= 20.0:
            chosen = 'regularized'
            reason = 'Auto selected regularized LBM for well-resolved flow.'
        else:
            chosen = 'smagorinsky-v1'
            reason = 'Auto selected Smagorinsky SGS for high-Re flow.'
    else:
        chosen = req
        reason = 'Manual override selected ' + chosen + '.'
    return {
        'collision': chosen,
        'mach': eff_mach,
        're_cell': float(re_cell),
        'tau_est': float(tau_est),
        'auto_selected': (req == 'auto'),
        'curved_walls_recommended': bool(has_solid),
        'reason': reason,
    }
