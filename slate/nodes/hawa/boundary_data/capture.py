def capture(manifest: Any, spec: Dict[str, Any], path: Any, checkpoint: Any = None, start_time: float = 0.0, end_time: Optional[float] = None) -> Dict[str, Any]:
    if spec.get('neutral_precursor', {}).get('mode') == 'external':
        from hawa.boundary_series import capture as capture_v2
        return capture_v2(manifest, spec, path, checkpoint or (lambda _n: None), start_time, end_time)
    if start_time != 0.0 or end_time is not None:
        raise ValueError('Time-window selection requires BoundarySeries v2 neutral external mode')
    if checkpoint is None:
        checkpoint = lambda _n: None
    from hawa.admission import check_capture_budget, validate_new_output_file
    from hawa.recording import read_manifest
    from hawa.plugin import check_case
    path = validate_new_output_file(path)
    check_capture_budget(spec, 64)
    check_case(spec)
    root, source, _ = read_manifest(manifest)
    if not source.get('complete'):
        raise ValueError('Parent recording must be complete')
    entries = source['frames']
    n = spec['shape']
    if len(entries) < 2 or len(entries) * 3 * n[1] * n[2] * 4 > MAX_BYTES // 2:
        raise ValueError('Boundary capture requires 2..1000 frames within 32 MiB velocity budget')
    origin, basis, dx = geometry(spec)
    indices = np.array([(0, y, z) for y in range(n[1]) for z in range(n[2])])
    world = origin + indices @ basis * dx
    source_hash = digest(root)
    velocities, times, hashes, q = _sample_inlet_frames(entries, root, source, world, basis, n, checkpoint)
    if digest(root) != source_hash:
        raise ValueError('Parent recording changed during capture')
    times = np.asarray(times)
    offset = float(times[0])
    times -= offset
    meta = {'schema': SCHEMA, 'grid': grid_key(spec), 'units': 'm/s; seconds; metres', 'interpolation': 'trilinear space, linear time; no extrapolation', 'boundary': 'X- equilibrium velocity, legacy Hawa formulation', 'source': {'manifest_sha256': source_hash, 'frame_sha256': hashes, 'case': source['case'], 'time_offset_seconds': offset}, 'quality': q}
    checkpoint(len(entries))
    p = Path(path)
    with p.open('xb') as f:
        try:
            np.savez_compressed(f, times=times, velocity=np.asarray(velocities, np.float32), metadata=np.array(json.dumps(meta)))
        except BaseException:
            f.close()
            p.unlink(missing_ok=True)
            raise
    try:
        return attach(path, spec)
    except BaseException:
        p.unlink(missing_ok=True)
        raise
