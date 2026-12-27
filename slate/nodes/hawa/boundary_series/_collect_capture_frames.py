def _collect_capture_frames(entries: List[Dict[str, Any]], root: Any, recording: Dict[str, Any], spec: Dict[str, Any], basis: np.ndarray, world: np.ndarray, solid: np.ndarray, initial_world: np.ndarray, child_solid: np.ndarray, checkpoint: Any) -> Dict[str, Any]:
    from hawa.fields import read_frame
    hashes, velocities, pressures, strains, times, qualities, sampling, stress_sources = [], [], [], [], [], [], [], set()
    initial_wall = None
    for i, entry in enumerate(entries):
        checkpoint(i)
        frame_path = root.parent / entry['file']
        before = digest(frame_path)
        arrays, meta = read_frame(frame_path)
        if meta['case'] != recording['case'] or not np.isclose(meta['time'], entry['time'], rtol=0, atol=1e-10):
            raise ValueError('Recording frame provenance does not match manifest')
        if not numerical_quality(meta.get('quality', {})):
            raise ValueError('Parent numerical quality does not permit transfer; re-record with diagnostics')
        v, p, report, strain = sample_parent(arrays, meta['case'], world, solid, checkpoint, True)
        strains.append(np.einsum('ia,nab,jb->ijn', basis, strain, basis))
        stress_sources.add('kinetic' if 'strain_rate' in arrays else 'finite-difference')
        velocities.append((v @ basis.T).T)
        pressures.append(p)
        times.append(meta['time'])
        sampling.append(report)
        qualities.append(meta['quality'])
        if i == 0:
            n = spec['shape']
            v0, p0, initial_report, strain0 = sample_parent(arrays, meta['case'], initial_world, child_solid.ravel(), checkpoint, True)
            initial_strain = np.einsum('ia,nab,jb->ijn', basis, strain0, basis).reshape(3, 3, *n)
            initial_velocity = (v0 @ basis.T).T.reshape(3, *n)
            initial_pressure = p0.reshape(n)
            initial_wall = sample_wall_history(arrays, meta['case'], spec, checkpoint)
        if before != digest(frame_path):
            raise ValueError('Parent frame changed during capture')
        hashes.append(before)
    return dict(hashes=hashes, velocities=velocities, pressures=pressures, strains=strains, times=times, qualities=qualities, sampling=sampling, stress_sources=stress_sources, initial_report=initial_report, initial_strain=initial_strain, initial_velocity=initial_velocity, initial_pressure=initial_pressure, initial_wall=initial_wall)
