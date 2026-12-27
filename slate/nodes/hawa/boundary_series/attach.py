def attach(path: Any, spec: Dict[str, Any]) -> Dict[str, Any]:
    from hawa.plugin import check_case
    sha = digest(path)
    arrays, meta = read(path, sha)
    maximum = validate_attachment(spec, arrays, meta)
    result = copy.deepcopy(spec)
    for patch in result['boundary_set']['patches']:
        if patch['face'] in meta['faces']:
            patch['condition']['profile'] = 'mapped'
    result['boundary_field'] = dict(
        schema=SCHEMA,
        path=str(Path(path).resolve()),
        sha256=sha,
        grid=meta['grid'],
        end_time=float(arrays['times'][-1]),
        faces=meta['faces'],
        geometry_sha256=meta['child_geometry_sha256']
    )
    result['time_origin_seconds'] = meta['source']['absolute_start_seconds']
    check_case(result)
    return dict(
        case=result,
        report=dict(
            schema=SCHEMA,
            frames=len(arrays['times']),
            duration_seconds=float(arrays['times'][-1]),
            max_imported_lattice_mach=maximum,
            faces=meta['faces'],
            source=meta['source'],
            quality=meta['quality'],
            sampling=meta['sampling'],
            initialization='mapped velocity/pressure; regularized strain reconstruction',
            qualification='Experimental nesting; numerical health is not atmospheric validation'
        )
    )
