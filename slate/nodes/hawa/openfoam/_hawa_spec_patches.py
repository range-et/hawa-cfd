def _hawa_spec_patches(bset: Dict[str, Any]) -> List[Dict[str, Any]]:
    result = []
    for patch in bset.get('patches', []):
        cond = patch.get('condition', {})
        ctype = cond.get('type')
        if ctype == 'open':
            raise ValueError('Open boundary faces are deferred; use velocity, pressure, wall, slip, or periodic')
        profile = cond.get('profile')
        if profile in ('mapped', 'neutral'):
            raise ValueError('Mapped and neutral velocity profiles are unsupported in OpenFOAM handoff')
        cleaned = {'type': ctype, 'profile': cond.get('profile', 'uniform')}
        if 'velocity' in cond:
            cleaned['velocity'] = [float(v) for v in cond['velocity']]
        if 'pressure_pa' in cond:
            cleaned['pressure_pa'] = float(cond['pressure_pa'])
        if 'profile_axis' in cond:
            cleaned['profile_axis'] = int(cond['profile_axis'])
        result.append({'id': patch['id'], 'face': patch['face'], 'condition': cleaned})
    return result
