def _validate_external_spec(spec: Dict[str, Any]) -> Tuple[Any, np.ndarray, Tuple[int, ...], np.ndarray, np.ndarray]:
    if spec.get('boundary_method') != METHOD:
        raise ValueError('External neutral flow requires ' + METHOD)
    cs = conditions(spec)
    n = np.array(spec['shape'])
    shape = tuple(int(v) for v in n)
    if cs[4]['type'] != 'wall' or cs[5]['type'] not in ('slip', 'velocity', 'open'):
        raise ValueError('External neutral flow requires rough Z- wall and a slip/velocity/open Z+ face')
    for c in cs[:4]:
        if c['type'] not in ('velocity', 'open', 'periodic'):
            raise ValueError('Horizontal faces require velocity/open/periodic')
    for a in range(2):
        if (cs[2 * a]['type'] == 'periodic') != (cs[2 * a + 1]['type'] == 'periodic'):
            raise ValueError('Periodic faces must be paired')
    if not any(c['type'] == 'open' for c in cs):
        raise ValueError('External neutral flow needs an open pressure reference')
    if np.linalg.norm(cs[4].get('velocity', [0.0, 0.0, 0.0])) > 0:
        raise ValueError('Neutral ground must be stationary')
    for cond in cs:
        if cond.get('profile', 'uniform') not in ('uniform', 'neutral', 'mapped'):
            raise ValueError('External neutral boundaries support uniform, neutral or attached v2 profiles')
        if abs(cond.get('pressure_pa', 0.0) / spec.get('density', 1.225) * (spec.get('mach', 0.05) / spec['speed']) ** 2) > 0.02:
            raise ValueError('Exterior pressure exceeds 2% density budget')
    solid, halo = _validate_external_halo(spec, cs, n)
    for a in range(6):
        for b in range(a + 1, 6):
            if a // 2 != b // 2 and cs[a]['type'] == cs[b]['type'] == 'velocity' and not (cs[a].get('profile') == cs[b].get('profile') == 'mapped'):
                if not (np.allclose(cs[a].get('velocity', [0.0, 0.0, 0.0]), cs[b].get('velocity', [0.0, 0.0, 0.0])) and cs[a].get('profile', 'uniform') == cs[b].get('profile', 'uniform')):
                    raise ValueError('Adjacent prescribed faces require matching exterior data')
    if any(c.get('profile') == 'mapped' for c in cs):
        import hawa.boundary_series as _bs
        ref = spec.get('boundary_field', {})
        if ref.get('faces') != _bs.active_faces(spec) or ref.get('geometry_sha256') != _bs.geometry_key(spec):
            raise ValueError('Mapped field face/geometry contract does not match child')
        if any(c['type'] in ('open', 'velocity') and c.get('profile') != 'mapped' for c in cs):
            raise ValueError('V2 requires data on every active exterior face')
    for c in cs:
        if c.get('profile') != 'mapped':
            v = np.asarray(c.get('velocity', [0.0, 0.0, 0.0]), dtype=float)
            if c.get('profile') == 'neutral':
                v = neutral_profile(n[2] * spec['dx'], v, spec['neutral_precursor']['reference_height_m'], spec['neutral_precursor']['roughness_length_m'])
            if np.linalg.norm(v) * spec.get('mach', 0.05) / spec['speed'] > 0.1:
                raise ValueError('Exterior data exceeds lattice Mach 0.10 budget')
    return cs, n, shape, solid, halo
