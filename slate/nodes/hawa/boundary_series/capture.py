def capture(manifest: Any, spec: Dict[str, Any], path: Any, checkpoint: Any = None, start_time: Any = 0.0, end_time: Any = None) -> Dict[str, Any]:
    from hawa.plugin import check_case
    if checkpoint is None:
        checkpoint = lambda _n: None
    path = validate_new_output_file(path)
    check_capture_budget(spec, 512)
    check_case(spec)
    faces = active_faces(spec)
    indices, solid = layout(spec, faces)
    root, recording, _ = read_manifest(manifest)
    if not recording.get('complete'):
        raise ValueError('Parent recording must be complete')
    if not np.isfinite(start_time) or start_time < 0 or (end_time is not None and (not np.isfinite(end_time) or end_time <= start_time)):
        raise ValueError('Invalid capture time window')
    entries = [e for e in recording['frames'] if e['time'] >= start_time - 1e-10 and (end_time is None or e['time'] <= end_time + 1e-10)]
    n = spec['shape']
    m = len(indices)
    if not 2 <= len(entries) <= 1000:
        raise ValueError('Capture window needs 2..1000 recorded frames')
    if len(entries) * 13 * m * 4 + np.prod(n) * 13 * 4 + indices.nbytes * 4 > SERIES_MAX_BYTES // 2:
        raise ValueError('Boundary capture exceeds 128 MiB array budget; shorten the window or reduce frame cadence')
    origin, basis, dx = geometry(spec)
    world = origin + indices @ basis * dx
    initial_world = origin + np.indices(n).reshape(3, -1).T @ basis * dx
    child_solid = solid_mask(spec)
    source_hash = digest(root)
    collected = _collect_capture_frames(entries, root, recording, spec, basis, world, solid, initial_world, child_solid, checkpoint)
    if digest(root) != source_hash:
        raise ValueError('Parent recording changed during capture')
    meta = _capture_metadata(spec, recording, faces, collected['times'], source_hash, collected['hashes'], collected['qualities'], collected['sampling'], collected['initial_report'], collected['stress_sources'], collected['initial_wall'])
    rel_times = np.asarray(collected['times']) - float(collected['times'][0])
    checkpoint(len(entries))
    p_out = Path(path)
    wall_kw = {'initial_wall_velocity': collected['initial_wall'].astype(np.float32)} if collected['initial_wall'] is not None else {}
    with p_out.open('xb') as f:
        try:
            np.savez_compressed(f,
                times=rel_times,
                indices=indices,
                solid=solid,
                velocity=np.asarray(collected['velocities'], np.float32),
                pressure=np.asarray(collected['pressures'], np.float32),
                initial_velocity=collected['initial_velocity'].astype(np.float32),
                initial_pressure=collected['initial_pressure'].astype(np.float32),
                strain_rate=np.asarray(collected['strains'], np.float32),
                initial_strain_rate=collected['initial_strain'].astype(np.float32),
                world_m=world,
                metadata=np.array(json.dumps(meta)),
                **wall_kw)
        except BaseException:
            f.close()
            p_out.unlink(missing_ok=True)
            raise
    try:
        return attach(p_out, spec)
    except BaseException:
        p_out.unlink(missing_ok=True)
        raise
