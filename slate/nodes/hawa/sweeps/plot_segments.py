def plot_segments(records: Any, kind: str = 'cl_alpha') -> List[List[Dict[str, Any]]]:
    if kind not in ('cl_alpha', 'cd_alpha', 'cl_cd'):
        raise ValueError('Plot must be cl_alpha, cd_alpha or cl_cd')
    
    segments: List[List[Dict[str, Any]]] = []
    segment: List[Dict[str, Any]] = []
    
    for record in records:
        candidate = record['candidate']
        usable = record['state'] == 'completed'
        result = record.get('result')
        
        if usable:
            try:
                Candidate.model_validate(candidate)
                if not (isinstance(record['generation'], int) and record['generation'] >= 0):
                    raise ValueError('Invalid record generation')
                state, _ = _completed_result(result, candidate, record['generation'])
                usable = state == 'completed'
            except (ValueError, TypeError, KeyError):
                usable = False
        
        if not usable:
            if segment:
                segments.append(segment)
                segment = []
            continue
        
        coefficient = result['coefficients']
        x = coefficient['CD'] if kind == 'cl_cd' else candidate['angle_deg']
        y = coefficient['CD'] if kind == 'cd_alpha' else coefficient['CL']
        segment.append(dict(x=x, y=y, candidate=deepcopy(candidate), identity=deepcopy(result['identity'])))
    
    if segment:
        segments.append(segment)
    
    return segments
