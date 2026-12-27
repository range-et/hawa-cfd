def _validate_profile(p: Dict[str, Any], spec: Dict[str, Any], c: Dict[str, Any]) -> None:
    profile = c.get('profile', 'uniform')
    if profile not in ('uniform', 'parabolic', 'mapped', 'neutral') or (
        profile != 'uniform' and c['type'] != 'velocity' and not (
            profile in ('neutral', 'mapped') and c['type'] == 'open' and spec.get('neutral_precursor')
        )
    ):
        raise ValueError('Only velocity supports parabolic or mapped profiles')
    if profile == 'neutral' and not spec.get('neutral_precursor'):
        raise ValueError('Neutral profile requires the neutral model contract')
    if profile == 'parabolic':
        a = c.get('profile_axis')
        if type(a) is not int or a not in (0, 1, 2) or a == FACES.index(p['face']) // 2:
            raise ValueError('Parabolic profile requires a tangential profile_axis')
    if profile == 'mapped':
        ref = spec.get('boundary_field', {})
        if ref.get('schema') == 'hawa-boundary-series-2':
            if not spec.get('neutral_precursor') or p['face'] not in ref.get('faces', []):
                raise ValueError('Mapped v2 face is not present in the attached field')
        elif p['face'] != 'x-' or not ref:
            raise ValueError('Mapped v1 data requires an attached X- field')
