def _check_example_case(spec: Any) -> Dict[str, Any]:
    if 'neutral_precursor' in spec:
        raise ValueError('Neutral precursor cannot be combined with an archived example')
    if spec.get('moving_bodies'):
        raise ValueError('Moving bodies require a physical 3D case')
    from hawa.cases import CASES, example_size
    from hawa.admission import check_example_budget
    n = example_size(spec['example'], spec.get('size'))
    dimension = 3 if CASES[spec['example']][0] == 'tgv3d' else 2
    estimated = n ** dimension * (27 if dimension == 3 else 9) * 4 * 10 / 1024 ** 2
    limit_mb = check_example_budget(estimated, spec)
    return {
        'valid': True,
        'case_hash': _case_key(spec),
        'example': spec['example'],
        'estimated_peak_mb': estimated,
        'memory_limit_mb': limit_mb
    }
