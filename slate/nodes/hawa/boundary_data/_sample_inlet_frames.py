def _sample_inlet_frames(entries: List[Dict[str, Any]], root: Path, source: Dict[str, Any], world: np.ndarray, basis: np.ndarray, n: List[int], checkpoint: Any) -> Tuple[List[np.ndarray], List[float], List[str], Dict[str, Any]]:
    from hawa.fields import read_frame
    from hawa.plugin import sample_arrays

    velocities, times, hashes, q = [], [], [], {}
    for i, entry in enumerate(entries):
        checkpoint(i)
        frame_path = root.parent / entry['file']
        arrays, meta = read_frame(frame_path)
        q = meta.get('quality', {})
        if q.get('transfer_scope') == 'experimental-neutral-nesting':
            raise ValueError('Neutral parent requires an explicitly enabled neutral child and BoundarySeries v2')
        if not q.get('transfer_eligible') or q.get('policy') != 'hawa-low-mach-v1':
            raise ValueError('Parent recording quality does not permit transfer; re-record with diagnostics')
        parent = meta['case']
        if parent != source['case'] or not np.isclose(meta['time'], entry['time']):
            raise ValueError('Recording frame provenance does not match manifest')
        po, pb, pdx = geometry(parent)
        points = (world - po) @ pb.T / pdx
        points[np.abs(points) < 1e-10] = 0
        values = []
        for start in range(0, len(points), 1024):
            checkpoint(i)
            values.extend(sample_arrays(arrays, points[start:start+1024]))
        if any(v is None for v in values):
            raise ValueError('Child inlet has missing or solid parent coverage')
        velocity = np.array([v['velocity'] for v in values]) @ pb @ basis.T
        velocities.append(velocity.T.reshape(3, n[1], n[2]))
        times.append(float(meta['time']))
        hashes.append(digest(frame_path))
    return velocities, times, hashes, q
