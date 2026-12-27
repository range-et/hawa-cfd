def _validate_wall_links(flow: Any, links: Any) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    data = np.asarray(links, float)
    if data.ndim != 2 or data.shape[1] != 3 or not np.isfinite(data).all():
        raise ValueError('Wall links need [direction, fluid flat index, fraction]')
    
    direction = data[:, 0].astype(int)
    index = data[:, 1].astype(int)
    distance = data[:, 2]
    
    q = flow.stencil.q
    shape = flow.resolution
    n_total = int(np.prod(shape))
    
    # Check integer columns and ranges
    if np.any(data[:, :2] != data[:, :2].astype(int)) or \
       np.any(direction < 1) or np.any(direction >= q) or \
       np.any(index < 0) or np.any(index >= n_total) or \
       np.any(distance <= 0.0) or np.any(distance > 1.0):
        raise ValueError('Invalid interpolated wall link')
    
    # Check duplicates
    pairs = list(zip(direction, index))
    if len(pairs) != len(set(pairs)):
        raise ValueError('Duplicate wall links')
    
    coords = np.array(np.unravel_index(index, shape)).T
    e = np.asarray(flow.stencil.e)[direction]
    behind = coords - e
    ahead = coords + e
    
    boundaries = getattr(flow, 'spec', {}).get('boundaries', ['wall'] * 6)
    for axis in range(3):
        if (behind[:, axis] < 0).any() or (behind[:, axis] >= shape[axis]).any() or \
           (ahead[:, axis] < 0).any() or (ahead[:, axis] >= shape[axis]).any():
            if boundaries[2*axis:2*axis+2] != ['periodic', 'periodic']:
                raise ValueError('Wall links require one-cell fluid padding')
            behind[:, axis] %= shape[axis]
            ahead[:, axis] %= shape[axis]
    
    solid = flow.solid.detach().cpu().numpy() if hasattr(flow.solid, 'detach') else np.asarray(flow.solid)
    if np.any(solid[tuple(coords.T)]) or not np.all(solid[tuple(ahead.T)]):
        raise ValueError('Wall links must point from fluid into solid')
    
    fallback_mask = (distance < 0.5) & solid[tuple(behind.T)]
    
    return direction, index, distance, e, behind, fallback_mask
