def dispatch(request: Any) -> Any:
    op = request['op']
    if op in ('data', 'statistics', 'wall_roughness', 'boundary', 'recording', 'field', 'airfoil', 'info', 'check', 'evaluate', 'create') or op.startswith('evaluate_'):
        return _dispatch_stateless(op, request)
    with REGISTRY_LOCK:
        if op in ('close', 'close_async') and request['session'] not in SESSIONS:
            return {'closed': True}
        session = SESSIONS[request['session']]
    if op in ('pause_async', 'close_async', 'reset_async'):
        return _dispatch_async_control(session, op)
    if op == 'start':
        session.start(request['steps'])
        return session.status()
    if op == 'pause':
        session.pause()
        return session.status()
    if op == 'step':
        session.pause()
        session.advance(int(request['steps']))
        return session.status()
    if op == 'reset':
        return _dispatch_reset(session)
    if op == 'close':
        return _dispatch_close(session)
    if op == 'body_loads':
        with session.lock:
            if not hasattr(session.solver, 'moving'):
                raise ValueError('This session has no moving bodies')
            moving = session.solver.moving
            return {
                **moving.metadata(),
                'history': list(moving.history),
                'case': session.spec,
                'time': session.flow.units.convert_time_to_pu(session.flow.i)
            }
    if op == 'status':
        return session.status()
    if op == 'sample':
        if len(request['points']) > 10000:
            raise ValueError('Limit each sampling request to 10000 points')
        return {'values': sample_arrays(session.fields(request.get('mean', False)), request['points'])}
    if op == 'slice':
        return _dispatch_slice(session, request)
    if op == 'streamlines':
        return _dispatch_streamlines(session, request)
    if op == 'save':
        return _dispatch_save(session, request)
    if op == 'load':
        return _dispatch_load(session, request)
    if op == 'export':
        return _dispatch_export(session, request)
    raise ValueError('Unknown Hawa operation: ' + op)
