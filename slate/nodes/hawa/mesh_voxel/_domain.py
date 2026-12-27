def _domain(domain: Any) -> Tuple[List[int], float, np.ndarray]:
    if not isinstance(domain, dict) or set(domain) != {'shape', 'dx', 'origin_world_m'}:
        raise ValueError('domain requires shape, dx and origin_world_m only')
    
    shape = domain['shape']
    if not (isinstance(shape, list) and len(shape) == 3 and all(isinstance(v, int) and v >= 4 for v in shape)):
        raise ValueError('domain requires three dimensions and at most {} cells'.format(MAX_GRID_CELLS))
    if math.prod(shape) > MAX_GRID_CELLS:
        raise ValueError('domain requires three dimensions and at most {} cells'.format(MAX_GRID_CELLS))
    
    dx = _number(domain['dx'], 'dx', True)
    
    if not (isinstance(domain['origin_world_m'], list) and len(domain['origin_world_m']) == 3):
        raise ValueError('domain requires three dimensions and at most {} cells'.format(MAX_GRID_CELLS))
    
    origin = np.array([_number(v, 'origin_world_m') for v in domain['origin_world_m']])
    upper = origin + (np.array(shape) - 1) * dx
    
    if not np.isfinite(upper).all() or np.any(upper <= origin):
        raise ValueError('domain extents overflow or collapse')
    
    return shape, dx, origin
