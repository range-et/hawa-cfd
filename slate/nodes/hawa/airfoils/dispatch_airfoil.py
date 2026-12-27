def dispatch_airfoil(request: Dict[str, Any]) -> Dict[str, Any]:
    action = request.get('action')
    if action == 'naca':
        return naca(request['code'], request.get('count', 161), request.get('closed', True))
    elif action == 'import':
        return read_airfoil(request['path'])
    elif action == 'polar':
        return read_polar(request['path'], request.get('reynolds'), request.get('mach'))
    elif action == 'operating_point':
        return operating_point(request['polar'], request['alpha'])
    elif action == 'wing':
        filtered = {k: v for k, v in request.items() if k not in ('op', 'action')}
        return wing_analysis(**filtered)
    else:
        raise ValueError('Unknown airfoil operation')
