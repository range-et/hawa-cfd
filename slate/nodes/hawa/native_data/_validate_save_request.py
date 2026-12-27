def _validate_save_request(request: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    allowed = {'op', 'action', 'session', 'path', 'expected', 'native_settings', 'attribution'}
    if set(request) - allowed or request.get('op') != 'data' or request.get('action') != 'save' or not isinstance(request.get('path'), str) or not request['path'].strip():
        raise ValueError('Native data save requires a path and supported options')
    request = _freeze_json(request)
    expected = request.get('expected')
    if not isinstance(expected, dict) or set(expected) != {'case_hash', 'iteration', 'state'} or \
       not isinstance(expected['case_hash'], str) or not expected['case_hash'] or \
       type(expected['iteration']) is not int or expected['iteration'] < 0 or \
       expected['state'] not in ('ready', 'paused', 'completed'):
        raise ValueError('Native save requires an exact stopped source stamp')
    return request, _validate_context(request.get('attribution', {}))
