def apply(spec: Dict[str, Any], regions: Any) -> Dict[str, Any]:
    from hawa.plugin import check_case
    check_case(spec)
    if not spec.get('neutral_precursor'):
        raise ValueError('Planar wall roughness currently requires Neutral Flow')
    if not isinstance(regions, list) or not (1 <= len(regions) <= 100):
        raise ValueError('Provide 1..100 roughness regions')
    result = copy.deepcopy(spec)
    values = grid(spec)
    x, y = np.indices(values.shape)
    covered = []
    for region in regions:
        points = np.asarray(region.get('polygon'), float)
        length = region.get('length_m')
        if not (points.ndim == 2 and points.shape[1] == 2 and 3 <= len(points) <= 1000 and np.isfinite(points).all()):
            raise ValueError('Roughness polygon needs finite lattice XY coordinates')
        if not (type(length) in (int, float) and np.isfinite(length) and 0 < length < spec['dx'] / 2.0):
            raise ValueError('Require roughness 0 < z0 < dx/2 in metres')
        mask = np.zeros_like(values, dtype=bool)
        for a, b in zip(points, np.roll(points, -1, axis=0)):
            if a[1] == b[1]:
                continue
            mask ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
        if not mask.any():
            raise ValueError('Roughness region contains no ground column; enlarge it or refine the domain')
        values[mask] = length
        covered.append(int(mask.sum()))
    result['wall_roughness'] = dict(schema=1, face='z-', length_m=values.ravel().tolist(), region_order='last region wins')
    check_case(result)
    return dict(case=result, report=dict(covered_columns=covered, minimum_z0_m=float(values.min()), maximum_z0_m=float(values.max()), limits='Planar equilibrium wall law; local separation and waves are not modelled'))
