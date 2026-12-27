def read(path: Any, expected_hash: Any = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    path = Path(path)
    if expected_hash is not None and digest(path) != expected_hash:
        raise ValueError('Boundary file changed; import again')
    if path.stat().st_size > SERIES_MAX_BYTES:
        raise ValueError('Boundary series exceeds 256 MiB budget')
    with zipfile.ZipFile(path) as z:
        if sum(v.file_size for v in z.infolist()) > SERIES_MAX_BYTES:
            raise ValueError('Expanded boundary series exceeds 256 MiB')
    names = ('times', 'indices', 'solid', 'velocity', 'pressure', 'initial_velocity', 'initial_pressure', 'world_m', 'strain_rate', 'initial_strain_rate', 'initial_wall_velocity')
    with np.load(path, allow_pickle=False) as z:
        meta = json.loads(str(z['metadata']))
        arrays = {name: z[name] for name in names if name in z}
    if meta.get('schema') != SCHEMA:
        raise ValueError('Unsupported boundary schema')
    if not set(names[:8]).issubset(arrays):
        raise ValueError('Boundary series is missing required arrays')
    _validate_read_arrays(arrays, meta)
    if not numerical_quality(meta.get('quality', {})):
        raise ValueError('Source numerical quality does not permit transfer')
    source = meta.get('source', {})
    if not isinstance(source.get('case'), dict) or not isinstance(source.get('frame_sha256'), list) or len(source['frame_sha256']) != len(arrays['times']):
        raise ValueError('Boundary source provenance is incomplete')
    for k in ('absolute_start_seconds', 'time_offset_seconds'):
        v = source.get(k)
        if not isinstance(v, (float, int)) or not np.isfinite(v) or v < 0:
            raise ValueError('Boundary source clock must be finite and nonnegative')
    return arrays, meta
