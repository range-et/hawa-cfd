def validate_case(spec: Any, body_indices: Any, device: str = 'cpu') -> np.ndarray:
    if device != 'cpu':
        raise ValueError('Stationary measurements require explicit cpu')
    
    forbidden = ('example', 'wall_links', 'moving_bodies', 'boundary_set', 'neutral_precursor', 'boundary_field', 'refinement', 'refinement_patch', 'patch')
    if not isinstance(spec, dict) or any(k in spec for k in forbidden) or spec.get('collision') != 'bgk':
        raise ValueError('Only physical uniform BGK full-way stationary cases are supported')
    
    shape = spec.get('shape')
    if not (isinstance(shape, list) and len(shape) == 3 and all(type(n) is int and n >= 4 for n in shape)):
        raise ValueError('Measurement grid requires 3 dimensions and at most {} cells'.format(MAX_GRID_CELLS))
    if math.prod(shape) > MAX_GRID_CELLS:
        raise ValueError('Measurement grid requires 3 dimensions and at most {} cells'.format(MAX_GRID_CELLS))
    
    for key in ('dx', 'speed', 'viscosity', 'density'):
        val = spec.get(key)
        if not (type(val) in (int, float) and math.isfinite(val) and val > 0):
            raise ValueError('Measurement case requires positive finite ' + key)
    
    boundaries = spec.get('boundaries')
    if not (isinstance(boundaries, list) and len(boundaries) == 6):
        raise ValueError('Use legacy X inlet/outlet boundaries')
    if boundaries[:2] != ['inlet', 'outlet']:
        raise ValueError('Use legacy X inlet/outlet boundaries')
    for pair in (boundaries[2:4], boundaries[4:6]):
        if any(face not in ('wall', 'slip', 'periodic') for face in pair):
            raise ValueError('Use paired periodic or wall/slip transverse boundaries')
        if 'periodic' in pair and pair != ['periodic', 'periodic']:
            raise ValueError('Use paired periodic or wall/slip transverse boundaries')
    
    solid = spec.get('solid')
    count = math.prod(shape)
    if not (isinstance(solid, list) and solid and all(type(i) is int for i in solid) and len(set(solid)) == len(solid) and all(0 <= i < count for i in solid)):
        raise ValueError('Case solid indices must be unique, nonempty and inside the grid')
    
    return _validate_body_ownership(shape, solid, boundaries, body_indices)
