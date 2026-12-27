def _validate_patch(p: Any, spec: Dict[str, Any], seen_faces: Set[str], seen_names: Set[str]) -> Tuple[str, str, Dict[str, Any]]:
    if not isinstance(p, dict):
        raise ValueError('Patch requires a name and an oriented face')
    if p.get('face') not in FACES:
        raise ValueError('Patch requires a name and an oriented face')
    if not isinstance(p.get('id'), str) or not p['id']:
        raise ValueError('Patch requires a name and an oriented face')
    if p['face'] in seen_faces or p['id'] in seen_names:
        raise ValueError('Duplicate patch name or face')
    c = copy.deepcopy(p.get('condition', {}))
    if not isinstance(c, dict):
        raise ValueError('Patch condition must be an object')
    bc_type = c.get('type')
    if bc_type not in ('velocity', 'pressure', 'open', 'wall', 'slip', 'periodic'):
        raise ValueError('Unsupported boundary condition')
    backflow = c.get('backflow_mode', 'velocity')
    if backflow not in ('velocity', 'pressure'):
        raise ValueError('Backflow mode must be velocity or pressure on an open face')
    if backflow != 'velocity' and bc_type != 'open':
        raise ValueError('Backflow mode must be velocity or pressure on an open face')
    axis = FACES.index(p['face']) // 2
    outward = 1 if FACES.index(p['face']) % 2 else -1
    if bc_type in ('velocity', 'wall', 'open'):
        v = np.asarray(c.get('velocity', [0.0, 0.0, 0.0]), dtype=float)
        if v.shape != (3,) or not np.all(np.isfinite(v)):
            raise ValueError('Boundary velocity requires three finite m/s components')
        if bc_type == 'wall' and abs(v[axis]) > 1e-12:
            raise ValueError('A fixed domain wall cannot have normal velocity')
        if bc_type == 'open' and v[axis] * outward > 1e-12:
            raise ValueError('Open exterior velocity must be incoming or tangential')
        if bc_type == 'open' and backflow == 'pressure' and abs(v[axis]) > 1e-12:
            raise ValueError('Pressure backflow derives normal velocity; prescribe only tangential exterior velocity')
        c['velocity'] = v.tolist()
    if bc_type in ('open', 'pressure'):
        pvalue = c.get('pressure_pa', 0.0)
        if not isinstance(pvalue, (int, float)) or not np.isfinite(pvalue):
            raise ValueError('Pressure must be finite gauge Pa')
        c['pressure_pa'] = float(pvalue)
    _validate_profile(p, spec, c)
    return (p['face'], p['id'], c)
