def validate_refinement_regions(coarse_shape: Any, regions: Any, max_levels: Any = 3) -> Dict[str, Any]:
    if not (isinstance(coarse_shape, (list, tuple)) and len(coarse_shape) == 3 and all(type(v) is int and v >= 8 for v in coarse_shape)):
        raise ValueError('coarse_shape must be 3 ints >= 8')
    if not (type(max_levels) is int and 1 <= max_levels <= 4):
        raise ValueError('max_levels must be in [1, 4]')
    if not (isinstance(regions, list) and len(regions) > 0):
        raise ValueError('Invalid refinement region specification')
    
    parsed = [_validate_single_region(r, coarse_shape, max_levels) for r in regions]
    
    ids = [r['id'] for r in parsed]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate refinement region id')
    
    level_groups = {}
    for r in parsed:
        level_groups.setdefault(r['level'], []).append(r)
    
    for level, group in level_groups.items():
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                if all(a['lower'][k] < b['upper'][k] and b['lower'][k] < a['upper'][k] for k in range(3)):
                    raise ValueError('Overlapping refinement regions at the same level')
    
    for r in parsed:
        if r['level'] > 1:
            parent_level = r['level'] - 1
            found = False
            for p in parsed:
                if p['level'] == parent_level:
                    if all(p['lower'][k] + 1 <= r['lower'][k] and r['upper'][k] <= p['upper'][k] - 1 for k in range(3)):
                        found = True
                        break
            if not found:
                raise ValueError('Nested refinement region must sit inside a parent region with 1-cell margin')
    
    total_fine_cells = sum(math.prod((r['upper'][k] - r['lower'][k]) * (2 ** r['level']) for k in range(3)) for r in parsed)
    
    return {
        'region_count': len(parsed),
        'max_level_used': max(r['level'] for r in parsed),
        'total_fine_cells': int(total_fine_cells)
    }
