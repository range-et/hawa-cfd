def _capture_load_history(session: Any, spec: Dict[str, Any], meta: Any, time_origin: float) -> List[Dict[str, Any]]:
    moving = getattr(session.solver, 'moving', None)
    if moving is None:
        raise ValueError('Load CSV requires a moving-body session')
    history = list(moving.history)
    if not history:
        raise ValueError('No load samples; advance the moving-body session at least one step')
    if not 1 <= len(history) <= 10000 or not 1 <= len(spec.get('moving_bodies', [])) <= 4:
        raise ValueError('Load history exceeds 10000 samples or has invalid body count')
    if any(not isinstance(record, dict) or not {'time', 'loads'}.issubset(record) for record in history):
        raise ValueError('Load history records require time and loads')
    first, last = history[0]['time'], history[-1]['time']
    if any(type(t) not in (int, float) or not math.isfinite(t) or t <= 0 for t in (first, last)):
        raise ValueError('Load history endpoints must be finite positive times')
    dt = float(moving.dt)
    if not math.isfinite(dt) or dt <= 0:
        raise ValueError('Load history requires a positive finite time step')
    truncated = first > dt * (1 + 1e-9)
    meta.update({
        'schema': 'hawa-load-csv-1', 'columns': LOAD_HEADER, 'rows': len(history) * len(spec['moving_bodies']),
        'units': {**meta['units'], 'force': 'N', 'torque': 'N*m', 'power': 'W'},
        'sampling': 'retained step-end load history', 'validity': 'complete finite load sample; not physical qualification',
        'body_id_encoding': 'JSON string; decode each body_id cell with json.loads',
        'force_axes': 'domain; force on body by fluid', 'torque_reference': 'instantaneous moving pivot',
        'power_sign': 'signed fluid work on body', 'pivot_source': 'prescribed motion at row local_time',
        'history': {
            'samples': len(history), 'capacity': 10000, 'dt': dt, 'local_start': first, 'local_end': last,
            'absolute_start': time_origin + first, 'absolute_end': time_origin + last,
            'starts_after_initial_step': truncated, 'truncated': truncated,
            'truncation_basis': 'retained start is later than first step; earlier samples not supplied',
            'coverage': 'retained history only; may be truncated, reset or restored'
        }
    })
    return history
