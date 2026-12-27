def _prepare(entry: Any) -> Dict[str, Any]:
    if not isinstance(entry, dict) or set(entry) != _KEYS:
        raise ValueError('Prepared candidate fields do not match the executor contract')
    
    value = deepcopy(entry)
    candidate = validate_candidates([value['candidate']])[0]
    spec = value['spec']
    
    if value['dtype'] != 'float32':
        raise ValueError('CPU Session sweeps currently support dtype=float32 only')
    
    validate_case(spec, value['body_indices'], 'cpu')
    check_case(spec)
    req = validate_request(value['request'])
    
    origin, basis = world_basis(value['origin_world_m'], value['basis'])
    
    _check_entry_contract(value, candidate, spec, req, origin, basis)
    
    _prepare_window(value, req, spec)
    value['origin_world_m'], value['basis'] = origin.tolist(), basis.tolist()
    
    return value
