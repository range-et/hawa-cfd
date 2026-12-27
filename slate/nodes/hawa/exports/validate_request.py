def validate_request(request: Any) -> Dict[str, Any]:
    if not isinstance(request, dict):
        raise ValueError('CSV export requires format=csv and a nonempty path; unsupported options')
    allowed = {'op', 'session', 'path', 'format', 'request_id', 'revision', 'table', 'points', 'expected', 'attribution'}
    if set(request.keys()) - allowed:
        raise ValueError('CSV export requires format=csv and a nonempty path; unsupported options')
    if request.get('format') != 'csv':
        raise ValueError('CSV export requires format=csv and a nonempty path; unsupported options')
    path = request.get('path')
    if not isinstance(path, str) or not path.strip():
        raise ValueError('CSV export requires format=csv and a nonempty path; unsupported options')
    if request.get('op') != 'export':
        raise ValueError('CSV export requires op=export and a session ID')
    session = request.get('session')
    if not isinstance(session, str) or not session:
        raise ValueError('CSV export requires op=export and a session ID')
    table = request.get('table', 'fields')
    if table not in ('fields', 'probes', 'loads'):
        raise ValueError('CSV table must be fields, probes or loads')
    if 'request_id' in request:
        rid = request['request_id']
        if not isinstance(rid, str) or not rid:
            raise ValueError('request_id must be a nonempty string')
    if 'revision' in request:
        rev = request['revision']
        if not (type(rev) is int and rev >= 0) and rev is not None:
            raise ValueError('revision must be a nonnegative integer or null')
    if 'expected' in request:
        exp = request['expected']
        if not isinstance(exp, dict) or set(exp.keys()) != {'case_hash', 'iteration', 'state'}:
            raise ValueError('expected requires case_hash, nonnegative integer iteration and state')
        if not isinstance(exp['case_hash'], str) or not exp['case_hash']:
            raise ValueError('expected requires case_hash, nonnegative integer iteration and state')
        if not (type(exp['iteration']) is int and exp['iteration'] >= 0):
            raise ValueError('expected requires case_hash, nonnegative integer iteration and state')
        if not isinstance(exp['state'], str) or not exp['state']:
            raise ValueError('expected requires case_hash, nonnegative integer iteration and state')
    attr = request.get('attribution', {})
    if not isinstance(attr, dict) or not set(attr.keys()).issubset({'case_id', 'revision', 'generation', 'version'}):
        raise ValueError('attribution accepts only case_id, revision, generation and version')
    for key, val in attr.items():
        if key == 'case_id':
            if not isinstance(val, str) or not val:
                raise ValueError('Invalid attribution ' + key)
        else:
            if not (type(val) is int and val >= 0):
                raise ValueError('Invalid attribution ' + key)
    points = request.get('points')
    if table == 'probes':
        if points is None or not isinstance(points, list) or not (1 <= len(points) <= 10000):
            raise ValueError('Probes require 1..10000 finite three-coordinate lattice points')
        for pt in points:
            if not isinstance(pt, list) or len(pt) != 3:
                raise ValueError('Probes require 1..10000 finite three-coordinate lattice points')
            for v in pt:
                if type(v) not in (int, float) or not math.isfinite(v):
                    raise ValueError('Probes require 1..10000 finite three-coordinate lattice points')
    elif points is not None:
        raise ValueError('points is supported only for probe CSV')
    return json.loads(json.dumps({**request, 'table': table, 'attribution': attr}, allow_nan=False))
