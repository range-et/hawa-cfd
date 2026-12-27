def estimate_case_budget(spec: Dict[str, Any]) -> Dict[str, Any]:
    shape = spec['shape']
    if len(shape) != 3 or any(type(n) is not int or n < 4 for n in shape):
        raise ValueError('A 3D domain requires three integer resolutions >= 4')
    if math.prod(shape) > 2_000_000:
        raise ValueError('This release limits dense grids to two million cells')
    
    neutral = 'neutral_precursor' in spec
    estimated = math.prod(shape) * 19 * 4 * (24 if spec.get('moving_bodies') or neutral else 10)
    
    if spec.get('boundary_field'):
        schema = spec['boundary_field'].get('schema')
        estimated += (512 if schema == 'hawa-boundary-series-2' else 64) * 1024 ** 2
    
    boundary_preparation = 0
    if neutral and spec['neutral_precursor'].get('mode') == 'external':
        faces = conditions(spec)
        interior = math.prod(
            n - sum(faces[2 * a + i]['type'] in ('open', 'velocity') for i in (0, 1))
            for a, n in enumerate(shape)
        )
        boundary_preparation = (math.prod(shape) - interior) * 32 * 1024
        estimated += boundary_preparation
    
    budget = check_case_budget(estimated, spec, neutral)
    return dict(valid=True, **budget, estimated_boundary_preparation_mb=boundary_preparation / 1024 ** 2)
