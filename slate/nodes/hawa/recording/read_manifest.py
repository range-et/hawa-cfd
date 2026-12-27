def read_manifest(manifest: Any) -> Tuple[Path, Dict[str, Any], float]:
    path = Path(manifest).resolve()
    if path.stat().st_size > 16 * 1024 ** 2:
        raise ValueError('Recording manifest exceeds 16 MiB')
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or not isinstance(data.get('case'), dict):
        raise ValueError('Recording requires case metadata')
    frames = data.get('frames')
    if not isinstance(frames, list) or not (1 <= len(frames) <= 1000):
        raise ValueError('Recording requires 1..1000 frames')
    previous = -float('inf')
    for entry in frames:
        if not isinstance(entry, dict) or 'file' not in entry or not isinstance(entry['file'], str):
            raise ValueError('Recording frame requires a filename')
        target = (path.parent / entry['file']).resolve()
        if target.parent != path.parent:
            raise ValueError('Frame path must stay in the recording directory')
        time = entry.get('time')
        if not isinstance(time, (int, float)) or isinstance(time, bool) or not np.isfinite(time) or time <= previous:
            raise ValueError('Recording times must be finite and increase')
        previous = time
    dx = data['case'].get('physical_dx', data['case'].get('dx', 1.0))
    if not isinstance(dx, (int, float)) or isinstance(dx, bool) or not np.isfinite(dx) or dx <= 0:
        raise ValueError('Recording spacing must be finite and positive')
    return path, data, float(dx)
