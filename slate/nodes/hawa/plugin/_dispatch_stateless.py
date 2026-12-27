def _dispatch_stateless(op: str, request: Any) -> Any:
    if op in ('data', 'statistics', 'wall_roughness', 'boundary', 'recording', 'field', 'airfoil'):
        return _dispatch_query_op(op, request)
    if op.startswith('evaluate_'):
        import hawa.jobs as _jobs
        return _jobs.dispatch_job(request)
    if op == 'info':
        return {
            'python': sys.version,
            'numpy': np.__version__,
            'torch': torch.__version__,
            'pid': os.getpid(),
            'engine': lt.__version__,
            'mps': torch.backends.mps.is_available(),
            'cuda': torch.cuda.is_available()
        }
    if op == 'check':
        return check_case(request['case'])
    if op == 'evaluate':
        import hawa.optimization as _opt
        session = Session(request['case'], request.get('device', 'auto'))
        try:
            result = _opt.evaluate(
                session,
                request.get('steps', 200),
                request.get('window', 20),
                float(request['reference_volume'])
            )
            with REGISTRY_LOCK:
                SESSIONS[session.id] = session
            result['status'] = session.status()
            return result
        except Exception:
            raise
    if op == 'create':
        session = Session(request['case'], request.get('device', 'auto'))
        with REGISTRY_LOCK:
            SESSIONS[session.id] = session
        return session.status()
    raise ValueError(f"Unknown stateless operation: {op}")
