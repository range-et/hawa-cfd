def validate_attachment(spec: Dict[str, Any], arrays: Dict[str, Any], meta: Dict[str, Any]) -> float:
    if grid_key(spec) != meta['grid']:
        raise ValueError('Boundary dataset belongs to a different child grid')
    if geometry_key(spec) != meta.get('child_geometry_sha256'):
        raise ValueError('Child solid/halo geometry changed; capture boundary data again')
    if active_faces(spec) != meta['faces']:
        raise ValueError('Exterior face layout changed; capture boundary data again')
    if 'initial_wall_velocity' in arrays:
        c = spec['neutral_precursor']
        model = dict(sample_height_m=(c.get('wall_sample_index', 0) + 0.5) * spec['dx'],
                     filter_seconds=c.get('wall_filter_seconds', 0.0))
        if meta.get('initial_wall_model') != model:
            raise ValueError('Wall sampling/filter changed; capture boundary data again')
    speed = max(float(np.linalg.norm(arrays['velocity'], axis=1).max()),
                float(np.linalg.norm(arrays['initial_velocity'], axis=0).max()))
    maximum = speed * spec.get('mach', 0.05) / spec['speed']
    if maximum > 0.1:
        raise ValueError('Imported velocity exceeds child lattice Mach 0.10 budget')
    pressure = max(float(np.abs(arrays['pressure']).max()),
                   float(np.abs(arrays['initial_pressure']).max()))
    if pressure / spec.get('density', 1.225) * (spec.get('mach', 0.05) / spec['speed']) ** 2 > 0.02:
        raise ValueError('Imported pressure exceeds 2% density budget; move the child inlet downstream or increase Start time (T0) past the parent startup transient')
    return maximum
