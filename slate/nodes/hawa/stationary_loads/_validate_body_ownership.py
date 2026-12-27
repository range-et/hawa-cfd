def _validate_body_ownership(shape: List[int], solid: List[int], boundaries: List[str], body_indices: Any) -> np.ndarray:
    if not isinstance(body_indices, dict) or not (1 <= len(body_indices) <= 4):
        raise ValueError('Provide 1..4 named body index sets')
    
    owner = np.zeros(shape, dtype=np.int8)
    count = math.prod(shape)
    
    for number, (body_id, indices) in enumerate(body_indices.items(), 1):
        if not (isinstance(body_id, str) and body_id and 
                isinstance(indices, list) and indices and 
                all(type(i) is int and 0 <= i < count for i in indices) and 
                len(set(indices)) == len(indices)):
            raise ValueError('Body IDs and solid index sets must be nonempty, unique and valid')
        
        coords = np.asarray(np.unravel_index(indices, shape)).T
        if np.any(coords == 0) or np.any(coords == np.asarray(shape) - 1):
            raise ValueError('Bodies need one clear node layer at every domain face')
        
        flat = owner.reshape(-1)
        if np.any(flat[indices]):
            raise ValueError('Body solid sets overlap')
        flat[indices] = number
    
    if set(np.flatnonzero(owner)) != set(solid):
        raise ValueError('Body union must equal the case obstacle set')
    
    boundary_nodes = np.zeros(shape, dtype=bool)
    for face, kind in enumerate(boundaries):
        if kind in ('wall', 'slip'):
            axis, side = face // 2, (-1 if face % 2 else 0)
            if axis == 0:
                boundary_nodes[side, :, :] = True
            elif axis == 1:
                boundary_nodes[:, side, :] = True
            else:
                boundary_nodes[:, :, side] = True
    
    for e in lt.D3Q19().e:
        if not any(e):
            continue
        offset = tuple(int(v) for v in e)
        if np.any((owner > 0) & np.roll(boundary_nodes, offset, (0, 1, 2))):
            raise ValueError('Bodies require fluid padding, not wall/slip boundary nodes')
        neighbour = np.roll(owner, offset, (0, 1, 2))
        if np.any((owner > 0) & (neighbour > 0) & (owner != neighbour)):
            raise ValueError('Differently named bodies touch along a D3Q19 link')
    
    return owner
