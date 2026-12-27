def _validate_external_halo(spec: Dict[str, Any], cs: Any, n: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    shape = tuple(n)
    solid = np.zeros(shape, bool)
    solid.flat[spec.get('solid', [])] = True
    hn = tuple(n + 2)
    halo = np.zeros(hn, bool)

    if spec.get('solid') and 'solid_halo' not in spec:
        raise ValueError('Buildings require a classified one-cell solid_halo from full closed geometry')

    hi = spec.get('solid_halo', [])
    if not isinstance(hi, list) or any(type(i) is not int or i < 0 or i >= np.prod(hn) for i in hi):
        raise ValueError('Invalid solid halo indices')

    halo.flat[hi] = True
    if not np.array_equal(halo[1:-1, 1:-1, 1:-1], solid):
        raise ValueError('Halo interior does not match solid occupancy')

    sample = spec['neutral_precursor'].get('wall_sample_index', 0)
    if np.any((~solid[:, :, 0]) & solid[:, :, sample]):
        raise ValueError('Rough-wall sample lies inside a building; lower sample height or refine geometry')

    for a in range(2):
        if cs[2 * a]['type'] == 'periodic' and np.any(np.take(solid, [0, -1], axis=a)):
            raise ValueError('Buildings must clear periodic seams')

    return solid, halo
