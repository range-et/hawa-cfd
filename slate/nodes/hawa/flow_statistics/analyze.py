def analyze(manifest: Any, points: Any, start_time: Any = 0.0, end_time: Any = None, checkpoint: Any = None) -> Dict[str, Any]:
    from hawa.plugin import sample_arrays
    if checkpoint is None:
        checkpoint = lambda _n: None
    root, data, _ = read_manifest(manifest)
    before = digest(root)
    if not data.get('complete'):
        raise ValueError('Statistics require a completed recording')
    points = np.asarray(points, float)
    if points.ndim != 2 or points.shape[1] != 3 or not 1 <= len(points) <= 200 or not np.isfinite(points).all():
        raise ValueError('Use 1..200 finite lattice-coordinate probes')
    if not np.isfinite(start_time) or start_time < 0 or (end_time is not None and (not np.isfinite(end_time) or end_time <= start_time)):
        raise ValueError('Invalid statistics time window')
    entries = [e for e in data['frames'] if e['time'] >= start_time - 1e-10 and (end_time is None or e['time'] <= end_time + 1e-10)]
    u, p, times, hashes, quality = [], [], [], [], []
    for i, entry in enumerate(entries):
        checkpoint(i)
        path = root.parent / entry['file']
        sha = digest(path)
        arrays, meta = read_frame(path)
        if meta['case'] != data['case'] or meta['time'] != entry['time']:
            raise ValueError('Statistics frame provenance mismatch')
        values = sample_arrays(arrays, points)
        if any(v is None for v in values):
            raise ValueError('Statistics probes require fluid coverage in every frame')
        u.append([v['velocity'] for v in values])
        p.append([v['pressure'] for v in values])
        times.append(meta['time'])
        quality.append(meta.get('quality', {}))
        if sha != digest(path):
            raise ValueError('Recording frame changed during statistics')
        hashes.append(sha)
    if len(times) < 4:
        raise ValueError('Statistics window requires at least four frames')
    if before != digest(root):
        raise ValueError('Recording changed during statistics')
    result = summarize(times, u, p)
    result.update(
        case=data['case'],
        start_time=times[0],
        end_time=times[-1],
        absolute_start_seconds=times[0] + data['case'].get('time_origin_seconds', 0.0),
        source=dict(manifest_sha256=before, frame_sha256=hashes),
        numerical_statuses=sorted(set(q.get('status', 'unchecked') for q in quality)),
        physical_model_statuses=sorted(set(q.get('physical_model_status', 'not-assessed') for q in quality))
    )
    return result
