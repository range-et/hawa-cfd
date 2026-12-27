def _build_capture_meta(session: Any, request: Dict[str, Any], spec: Dict[str, Any], origin: np.ndarray, basis: np.ndarray, dx: float, local_time: float, time_origin: float) -> Dict[str, Any]:
    normalized = 'example' in spec
    units = {
        'position': 'normalized length' if normalized else 'm',
        'velocity': 'normalized velocity' if normalized else 'm/s',
        'pressure': 'normalized pressure' if normalized else 'Pa',
        'density': 'normalized density' if normalized else 'kg/m^3',
        'time': 'normalized time' if normalized else 's'
    }
    table = request['table']
    return {
        'schema': MARKER,
        'table': table,
        'columns': HEADER,
        'units': units,
        'unit_system': 'benchmark-normalized' if normalized else 'SI',
        'session': session.id,
        'case_hash': session.key,
        'case': spec,
        'hawa_version': __version__,
        'backend': session.backend.info(),
        'iteration': session.flow.i,
        'local_time': local_time,
        'time_origin': time_origin,
        'absolute_time': time_origin + local_time,
        'source_state': session.state,
        'artifact_id': str(uuid.uuid4()),
        'attribution': request['attribution'],
        'attribution_authority': 'caller-declared; not solver identity',
        'quality': session.quality,
        'quality_scope': 'capture only; not historical load samples',
        'sampling': 'instantaneous lattice nodes',
        'origin': origin.tolist(),
        'basis': basis.tolist(),
        'dx': dx,
        'velocity_axes': 'domain; world vector = domain vector @ basis',
        'pressure_reference': 'solver gauge pressure relative to rest density; no coefficient conversion',
        'reference_quantities': {
            'density': spec.get('density', None if normalized else 1.225),
            'speed': spec.get('speed'),
            'reference_pressure': spec.get('reference_pressure', 0.0),
            'area': None,
            'length': None,
            'coefficients': 'not computed'
        },
        'validity': 'valid = not (solid or boundary_node); invalid quantities are empty',
        'precision': 'Python float round-trip decimal; float32 values promoted exactly'
    }
