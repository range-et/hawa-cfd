def capture(session: Any, request: Dict[str, Any]) -> Tuple[Any, Dict[str, Any]]:
    import hawa.fields as _fields
    import uuid
    import json
    import math
    import numpy as np

    with session.lock:
        if request['session'] != session.id:
            raise ValueError('Export session identity mismatch')
        identity = dict(case_hash=session.key, iteration=session.flow.i, state=session.state)
        if request.get('expected') is not None and request['expected'] != identity:
            raise ValueError('Export source changed; refresh the completed result before exporting')

        spec = session.spec
        dx = float(session.flow.units.convert_length_to_pu(1))
        origin, basis, dx = geometry({**spec, 'dx': dx, 'spacing': spec.get('spacing', spec.get('dx', 1.0))})
        local_time = float(session.flow.units.convert_time_to_pu(session.flow.i))
        time_origin = float(spec.get('time_origin_seconds', 0.0))
        if not math.isfinite(local_time) or local_time < 0 or not math.isfinite(time_origin) or time_origin < 0:
            raise ValueError('Capture times must be finite and nonnegative')

        meta = _build_capture_meta(session, request, spec, origin, basis, dx, local_time, time_origin)
        table = request['table']

        if table == 'loads':
            data = _capture_load_history(session, spec, meta, time_origin)
        else:
            data = session.fields()
            _fields.validate(data, {'case': spec})
            shape = data['pressure'].shape
            rows = int(np.prod(shape)) if table == 'fields' else len(request['points'])
            if table == 'fields' and rows > MAX_ROWS:
                raise ValueError('CSV export exceeds 250000 cells; use NPZ or a smaller case')
            meta.update(shape=list(shape), rows=rows)
            if table == 'probes':
                meta.update(schema='hawa-probe-csv-1', columns=PROBE_HEADER, sampling='fluid-only trilinear interpolation at requested lattice points', validity='existing halfway-fluid sampling rule; invalid quantities are empty', two_dimensional='third lattice coordinate is projected to zero for sampling, as in sample_arrays')

        detached = json.loads(json.dumps({'metadata': meta, 'history': data if table == 'loads' else None}, allow_nan=False))
        return detached['history'] if table == 'loads' else data, detached['metadata']
