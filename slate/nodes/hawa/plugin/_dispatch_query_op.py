def _dispatch_query_op(op: str, request: Any) -> Any:
    if op == 'data':
        import hawa.native_data as _nd
        return _nd.save(SESSIONS[request['session']], request)
    elif op == 'statistics':
        import hawa.flow_statistics as _fs
        return _fs.analyze(request['manifest'], request['points'], request.get('start_time', 0.0), request.get('end_time'))
    elif op == 'wall_roughness':
        import hawa.roughness as _r
        return _r.apply(request['case'], request['regions'])
    elif op == 'boundary':
        import hawa.boundary_data as _bd
        if request['action'] == 'capture':
            return _bd.capture(request['manifest'], request['case'], request['path'], start_time=request.get('start_time', 0.0), end_time=request.get('end_time'))
        elif request['action'] == 'attach':
            return _bd.attach(request['path'], request['case'])
        else:
            raise ValueError('Boundary action must be capture or attach')
    elif op == 'recording':
        import hawa.recording as _rec
        if request['action'] == 'load':
            return _rec.load_frame(request['manifest'], request['index'])
        else:
            raise ValueError('Recording action must be load')
    elif op == 'field':
        import hawa.fields as _f
        return _f.dispatch_field(request, SESSIONS[request['session']] if request.get('session') else None)
    elif op == 'airfoil':
        import hawa.airfoils as _a
        return _a.dispatch_airfoil(request)
    else:
        raise ValueError('Unknown query operation: ' + op)
