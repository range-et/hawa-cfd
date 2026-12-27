def _validate_single_region(region: Any, coarse_shape: Any, max_levels: int) -> Dict[str, Any]:
    if not isinstance(region, dict) or set(region) != {'id', 'level', 'lower', 'upper'}:
        raise ValueError('Invalid refinement region specification')
    
    if not isinstance(region['id'], str) or not region['id'].strip():
        raise ValueError('Invalid refinement region specification')
    
    if type(region['level']) is not int or not (1 <= region['level'] <= max_levels):
        raise ValueError('Invalid refinement region specification')
    
    lower = region['lower']
    upper = region['upper']
    
    for arr in (lower, upper):
        if not isinstance(arr, (list, tuple)) or isinstance(arr, bool):
            raise ValueError('Invalid refinement region specification')
        if len(arr) != 3:
            raise ValueError('Invalid refinement region specification')
        for val in arr:
            if type(val) is not int or isinstance(val, bool):
                raise ValueError('Invalid refinement region specification')
    
    for a in range(3):
        if not (2 <= lower[a] < upper[a] <= coarse_shape[a] - 2):
            raise ValueError('Invalid refinement region specification')
        if upper[a] - lower[a] < 2:
            raise ValueError('Invalid refinement region specification')
    
    return {
        'id': region['id'],
        'level': region['level'],
        'lower': list(region['lower']),
        'upper': list(region['upper'])
    }
